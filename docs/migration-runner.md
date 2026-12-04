# FreshDB reference migration runner

**Status:** Initial Phase 2 implementation for the disposable PostgreSQL reference environment. This is development tooling, not part of the native FreshDB engine.

## Requirements

- Python 3.10 or newer (standard library only).
- PostgreSQL client `psql` available on `PATH`.
- The disposable Compose PostgreSQL service running.

## Apply migrations

From the repository root:

    cp -n .env.example .env
    set -a
    . ./.env
    set +a
    python3 scripts/migrate.py

The runner reads `POSTGRES_HOST` (default `127.0.0.1`), `POSTGRES_PORT` (default `54329`), `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD`. Standard libpq variables (`PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGPASSWORD`) take precedence.

## Validate migration history

    set -a
    . ./.env
    set +a
    python3 scripts/migrate.py --check

This verifies the migration directory against the database history and reports pending migrations without applying them. It creates the history table if it does not already exist.

## Migration naming and rules

Use `NNNN_lowercase_description.sql`, where the numeric prefix is at least four digits. Migrations are applied in ascending numeric order. Versions must be unique. Applied migration files are immutable: the runner stores a SHA-256 checksum and refuses to run if an applied file changes or disappears. New migrations must have a version greater than every applied version.

Each migration and its history row are executed in one PostgreSQL transaction using `psql --single-transaction`. Do not include explicit `BEGIN`, `COMMIT`, or `ROLLBACK` statements in migration files. Keep migrations as plain SQL and review destructive statements before committing them.

The `public.freshdb_schema_migrations` table records version, migration ID, filename, checksum, applied status and timestamp. The sample `freshdb_reference.migration_probe` table exists only to exercise the disposable reference workflow.

## Tests

    python3 -m unittest discover -s tests -v

The unit suite tests deterministic ordering, naming validation, duplicate versions, checksums, historical immutability and missing/out-of-order migration detection. The GitHub Actions integration job additionally applies the fixture against a fresh PostgreSQL container and verifies the result.

## Safety boundary

Never point this runner at Fresh Web Lite production or another shared database. It is designed for the isolated FreshDB reference Compose service. Backup/restore verification and production-grade migration locking are separate work packages and are not claimed by this initial implementation.
