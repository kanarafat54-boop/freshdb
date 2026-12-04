#!/usr/bin/env python3
"""Apply ordered SQL migrations to the disposable FreshDB reference database."""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

MIGRATION_NAME = re.compile(r"^(?P<version>[0-9]{4,})_(?P<slug>[a-z0-9]+(?:_[a-z0-9]+)*)\.sql$")


@dataclass(frozen=True)
class Migration:
    version: int
    migration_id: str
    filename: str
    path: Path
    checksum: str


def discover_migrations(directory: Path) -> list[Migration]:
    if not directory.is_dir():
        raise ValueError(f"Migrations directory does not exist: {directory}")
    migrations: list[Migration] = []
    seen_versions: set[int] = set()
    for path in directory.iterdir():
        if not path.is_file() or path.name == ".gitkeep":
            continue
        if path.suffix != ".sql":
            continue
        match = MIGRATION_NAME.fullmatch(path.name)
        if not match:
            raise ValueError(
                f"Invalid migration filename {path.name!r}; expected NNNN_lowercase_description.sql"
            )
        version = int(match.group("version"))
        if version in seen_versions:
            raise ValueError(f"Duplicate migration version: {version}")
        seen_versions.add(version)
        migrations.append(
            Migration(
                version=version,
                migration_id=path.stem,
                filename=path.name,
                path=path,
                checksum=hashlib.sha256(path.read_bytes()).hexdigest(),
            )
        )
    return sorted(migrations, key=lambda item: item.version)


def validate_history(
    migrations: list[Migration],
    history: list[tuple[int, str, str, str]],
) -> list[Migration]:
    by_version = {migration.version: migration for migration in migrations}
    applied_versions: set[int] = set()
    for version, migration_id, filename, checksum in history:
        if version in applied_versions:
            raise ValueError(f"Database migration history contains duplicate version {version}")
        applied_versions.add(version)
        migration = by_version.get(version)
        if migration is None:
            raise ValueError(
                f"Applied migration {filename!r} (version {version}) is missing from the repository"
            )
        if migration.migration_id != migration_id or migration.filename != filename:
            raise ValueError(f"Migration identity changed for already-applied version {version}")
        if migration.checksum != checksum:
            raise ValueError(
                f"Checksum mismatch for applied migration {filename}; historical migrations are immutable"
            )

    if history:
        highest_applied = max(applied_versions)
        out_of_order = [
            migration.filename
            for migration in migrations
            if migration.version not in applied_versions and migration.version < highest_applied
        ]
        if out_of_order:
            raise ValueError(
                "Pending migration versions must be greater than every applied version: "
                + ", ".join(out_of_order)
            )
    return [migration for migration in migrations if migration.version not in applied_versions]


def connection_environment() -> dict[str, str]:
    env = os.environ.copy()
    env["PGHOST"] = env.get("PGHOST") or env.get("POSTGRES_HOST") or "127.0.0.1"
    env["PGPORT"] = env.get("PGPORT") or env.get("POSTGRES_PORT") or "54329"
    env["PGDATABASE"] = env.get("PGDATABASE") or env.get("POSTGRES_DB") or "freshdb_dev"
    env["PGUSER"] = env.get("PGUSER") or env.get("POSTGRES_USER") or "freshdb_dev"
    password = env.get("PGPASSWORD") or env.get("POSTGRES_PASSWORD")
    if password:
        env["PGPASSWORD"] = password
    return env


def run_psql(*, sql: str | None = None, file: Path | None = None, single_transaction: bool = False) -> str:
    command = ["psql", "-X", "-w", "-v", "ON_ERROR_STOP=1"]
    if single_transaction:
        command.append("--single-transaction")
    if sql is not None:
        command.extend(["-A", "-t", "-F", "\t", "-c", sql])
    elif file is not None:
        command.extend(["-f", str(file)])
    else:
        raise ValueError("Either SQL or a file must be provided")
    result = subprocess.run(command, env=connection_environment(), text=True, capture_output=True)
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip() or "psql returned a non-zero exit status"
        raise RuntimeError(detail)
    return result.stdout.strip()


def ensure_history_table() -> None:
    run_psql(
        sql="""
        CREATE TABLE IF NOT EXISTS public.freshdb_schema_migrations (
            version BIGINT PRIMARY KEY,
            migration_id TEXT NOT NULL UNIQUE,
            filename TEXT NOT NULL UNIQUE,
            checksum CHAR(64) NOT NULL,
            execution_status TEXT NOT NULL CHECK (execution_status = 'applied'),
            applied_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        """
    )


def read_history() -> list[tuple[int, str, str, str]]:
    output = run_psql(
        sql=(
            "SELECT version, migration_id, filename, trim(checksum) "
            "FROM public.freshdb_schema_migrations ORDER BY version;"
        )
    )
    rows: list[tuple[int, str, str, str]] = []
    if not output:
        return rows
    for line in output.splitlines():
        parts = line.split("\t")
        if len(parts) != 4:
            raise RuntimeError("Could not parse migration history returned by PostgreSQL")
        rows.append((int(parts[0]), parts[1], parts[2], parts[3]))
    return rows


def sql_literal(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def apply_migration(migration: Migration) -> None:
    sql = migration.path.read_text(encoding="utf-8")
    tracking_insert = (
        "\nINSERT INTO public.freshdb_schema_migrations "
        "(version, migration_id, filename, checksum, execution_status) VALUES ("
        f"{migration.version}, {sql_literal(migration.migration_id)}, "
        f"{sql_literal(migration.filename)}, {sql_literal(migration.checksum)}, 'applied');\n"
    )
    # The schema change and its history row commit or roll back together.
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".sql", delete=False) as handle:
        temp_path = Path(handle.name)
        handle.write(sql)
        handle.write(tracking_insert)
    try:
        run_psql(file=temp_path, single_transaction=True)
    finally:
        temp_path.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--migrations-dir",
        type=Path,
        default=Path("database/migrations"),
        help="Directory containing ordered SQL migration files",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate migration history and report pending migrations without applying them",
    )
    args = parser.parse_args(argv)

    try:
        migrations = discover_migrations(args.migrations_dir)
        ensure_history_table()
        pending = validate_history(migrations, read_history())
        if args.check:
            print(f"Migration history valid; {len(pending)} pending migration(s).")
            for migration in pending:
                print(f"PENDING {migration.filename} sha256:{migration.checksum}")
            return 0
        if not pending:
            print("FreshDB reference schema is up to date.")
            return 0
        for migration in pending:
            print(f"Applying {migration.filename} ...", flush=True)
            apply_migration(migration)
            print(f"Applied {migration.filename} sha256:{migration.checksum}")
        print(f"Applied {len(pending)} migration(s) successfully.")
        return 0
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"FreshDB migration error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
