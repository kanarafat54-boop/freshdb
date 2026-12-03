# CI validation and troubleshooting

## What the workflow proves

The `FreshDB Foundation Validation` workflow has two jobs:

1. **Validate Compose configuration** copies the safe local template to `.env`, reports the Docker/Compose versions, and runs `docker compose config --quiet`.
2. **PostgreSQL reference smoke test** runs only after configuration validation succeeds. It reports Docker daemon information, starts the disposable PostgreSQL 17 service, checks readiness, executes a trivial SQL query, and removes the disposable service and volume.

This validates only the local PostgreSQL reference harness. It does not test or certify the future FreshDB engine.

## Local reproduction

From the repository root, using a Docker-capable machine:

```bash
cp .env.example .env
docker --version
docker compose version
docker compose config --quiet
docker compose up -d --wait postgres
docker compose exec -T postgres pg_isready -U freshdb_dev -d freshdb_dev
docker compose exec -T postgres psql -U freshdb_dev -d freshdb_dev -v ON_ERROR_STOP=1 -c 'SELECT 1 AS freshdb_reference_check;'
docker compose down -v
```

The final command deletes the disposable local database volume. Run it only when you intend to erase that local test data. Do not point this workflow at production services or production credentials.

## Failure diagnosis

For a failed Actions run, inspect the run's jobs and each job's steps before changing application configuration.

- If a job has executed steps, use the first failing step and its logs to identify the failure.
- If a job has no executed steps and no runner was assigned, the available run metadata does not establish that repository commands failed. Treat it as a runner/provisioning or pre-step failure until logs or a later run provide evidence.
- If Compose validation fails after steps begin, reproduce the exact commands locally and inspect the rendered Compose configuration without publishing secrets.
- If the PostgreSQL job fails, distinguish Docker daemon startup, image pull, container health, readiness, and SQL execution failures.

## Recorded investigation (2026-12-03)

The two available failed runs were:

- Run `46840816530`: its only job reported failure, but the job metadata contained no executed steps and `runner_id: 0`.
- Run `46841221107`: the Compose validation job reported failure with no executed steps and `runner_id: 0`; the dependent PostgreSQL job was skipped.

The connector could not retrieve either job's log archive (the log download endpoint returned `BlobNotFound`). Therefore the exact failure cause is **unverified**. The available evidence does not justify blaming `docker-compose.yml`, the environment template, or the SQL smoke test.

The workflow now reports Docker/Compose versions, and the PostgreSQL job reports daemon information before starting containers. A new successful run is required to establish whether the workflow executes correctly on a provisioned runner.
