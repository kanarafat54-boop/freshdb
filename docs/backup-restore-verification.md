# FreshDB reference backup and restore verification

**Status:** Initial backup tooling for the disposable PostgreSQL reference environment. It is not a production backup service and does not back up Fresh Web Lite or any shared database.

## Create a backup

With the disposable Compose PostgreSQL service running and the .env values loaded:

    set -a
    . ./.env
    set +a
    python3 scripts/backup.py --output-dir /tmp/freshdb-backups

The script creates a PostgreSQL custom-format archive and a JSON manifest containing the source database name, timestamp, archive filename, format and SHA-256 checksum. Credentials and connection passwords are not written to the manifest.

## Verify a restore

    python3 scripts/restore_verify.py --archive /tmp/freshdb-backups/freshdb_reference.dump --manifest /tmp/freshdb-backups/freshdb_reference.dump.json --target-db freshdb_restore_verify

The verifier checks the manifest and checksum, validates archive readability, creates a new database whose name must begin with freshdb_restore_, restores into it, and checks for the expected reference migration-history and fixture tables. It then removes only the temporary database it created. If the target name already exists, createdb fails and no existing database is dropped.

## Safety and limitations

- Only use the disposable FreshDB reference database configured through the local environment.
- The restore target is constrained to the freshdb_restore_ prefix and must differ from the configured source database.
- The manifest is an integrity aid, not a cryptographic signature or proof of off-site retention.
- This workflow does not configure scheduled backups, object storage, encryption-at-rest policy, point-in-time recovery, retention, disaster recovery, or production service-level objectives.
- Do not connect this tooling to Fresh Web Lite production, the existing Neon project, or any shared/customer database.
- CI creates a backup and restores it into a temporary isolated database as a repeatable recovery smoke test.
