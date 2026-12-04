#!/usr/bin/env python3
"""Restore a FreshDB reference backup into a newly-created disposable database."""
from __future__ import annotations
import argparse, hashlib, json, os, re, subprocess, sys
from pathlib import Path

TARGET_PATTERN = re.compile(r"^freshdb_restore_[a-z0-9_]{1,40}$")

def connection_environment() -> dict[str, str]:
    env = os.environ.copy()
    env["PGHOST"] = env.get("PGHOST") or env.get("POSTGRES_HOST") or "127.0.0.1"
    env["PGPORT"] = env.get("PGPORT") or env.get("POSTGRES_PORT") or "54329"
    env["PGDATABASE"] = env.get("PGDATABASE") or env.get("POSTGRES_DB") or "freshdb_dev"
    env["PGUSER"] = env.get("PGUSER") or env.get("POSTGRES_USER") or "freshdb_dev"
    password = env.get("PGPASSWORD") or env.get("POSTGRES_PASSWORD")
    if password: env["PGPASSWORD"] = password
    return env

def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""): digest.update(chunk)
    return digest.hexdigest()

def validate_target_database(target: str, source: str) -> None:
    if not TARGET_PATTERN.fullmatch(target):
        raise ValueError("Target database must use the isolated freshdb_restore_<suffix> name.")
    if target == source: raise ValueError("Restore target must not be the source database.")

def run(command: list[str], env: dict[str, str]) -> str:
    result = subprocess.run(command, env=env, text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip() or f"{command[0]} failed")
    return result.stdout.strip()

def verify_restore(archive: Path, manifest_path: Path, target: str) -> None:
    env = connection_environment()
    source = env["PGDATABASE"]
    validate_target_database(target, source)
    if not archive.is_file() or not manifest_path.is_file():
        raise ValueError("Both the backup archive and its JSON manifest must exist.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("format") != "postgresql-custom": raise ValueError("Unsupported backup format in manifest.")
    if manifest.get("archive") != archive.name: raise ValueError("Manifest archive filename does not match the supplied archive.")
    if manifest.get("database") != source: raise ValueError("Backup source database does not match the configured reference database.")
    if manifest.get("sha256") != sha256_file(archive): raise ValueError("Backup SHA-256 does not match its manifest.")
    run(["pg_restore", "--list", str(archive)], env)
    created = False
    try:
        run(["createdb", "--maintenance-db=postgres", target], env)
        created = True
        restore_env = dict(env)
        restore_env["PGDATABASE"] = target
        run(["pg_restore", "--exit-on-error", "--no-owner", "--no-acl", "--dbname", target, str(archive)], restore_env)
        check = "SELECT (to_regclass('public.freshdb_schema_migrations') IS NOT NULL AND to_regclass('freshdb_reference.migration_probe') IS NOT NULL)::text;"
        result = run(["psql", "-X", "-w", "-A", "-t", "-v", "ON_ERROR_STOP=1", "-c", check], restore_env)
        if result.strip() != "true": raise RuntimeError("Restored database is missing expected FreshDB reference tables.")
        print(f"Restore verified in isolated database: {target}")
    finally:
        if created:
            cleanup_env = dict(env)
            cleanup_env["PGDATABASE"] = "postgres"
            run(["dropdb", "--if-exists", target], cleanup_env)
            print(f"Temporary restore database removed: {target}")

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--target-db", default="freshdb_restore_verify")
    args = parser.parse_args(argv)
    manifest = args.manifest or args.archive.with_name(args.archive.name + ".json")
    try:
        verify_restore(args.archive, manifest, args.target_db)
        return 0
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        print(f"FreshDB restore verification error: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__": raise SystemExit(main())
