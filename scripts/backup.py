#!/usr/bin/env python3
"""Create a custom-format backup of the disposable FreshDB reference database."""
from __future__ import annotations
import argparse, hashlib, json, os, subprocess, sys, tempfile
from datetime import datetime, timezone
from pathlib import Path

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

def run(command: list[str], env: dict[str, str]) -> str:
    result = subprocess.run(command, env=env, text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip() or f"{command[0]} failed")
    return result.stdout.strip()

def create_backup(output_dir: Path) -> tuple[Path, Path]:
    env = connection_environment()
    output_dir.mkdir(parents=True, exist_ok=True)
    archive = output_dir / "freshdb_reference.dump"
    manifest = output_dir / "freshdb_reference.dump.json"
    with tempfile.NamedTemporaryFile(prefix="freshdb-", suffix=".dump", dir=output_dir, delete=False) as handle:
        temporary = Path(handle.name)
    try:
        run(["pg_dump", "--format=custom", "--no-owner", "--no-acl", "--file", str(temporary)], env)
        checksum = sha256_file(temporary)
        temporary.replace(archive)
    finally:
        temporary.unlink(missing_ok=True)
    metadata = {"format":"postgresql-custom","database":env["PGDATABASE"],"created_at":datetime.now(timezone.utc).isoformat(),"archive":archive.name,"sha256":checksum}
    manifest.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return archive, manifest

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("backups"))
    args = parser.parse_args(argv)
    try:
        archive, manifest = create_backup(args.output_dir)
        print(f"Backup created: {archive}")
        print(f"SHA-256: {sha256_file(archive)}")
        print(f"Manifest: {manifest}")
        return 0
    except (OSError, RuntimeError) as exc:
        print(f"FreshDB backup error: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__": raise SystemExit(main())
