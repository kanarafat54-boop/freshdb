# FreshDB

**Fresh Tech's independent database engineering initiative.**

FreshDB is intended to become a database technology designed and owned by Fresh Tech. PostgreSQL is our initial reference platform and development harness; it is not FreshDB's proprietary engine, and this repository does not claim otherwise.

Our long-term research direction includes a FreshDB data model, query interface, transaction and consistency model, storage engine, indexing, security model, replication, observability, and operational tooling. Each capability must be specified, implemented, tested, and benchmarked before it is described as production-ready.

## Engineering principles

- **Own the design:** document FreshDB's architecture and decisions in this repository.
- **Prove, don't claim:** publish reproducible tests, benchmarks, compatibility results, and known limitations.
- **Safety first:** development environments are isolated; production data and credentials are out of scope.
- **Incremental independence:** use proven open-source components as reference points while building original components deliberately.
- **Portable by default:** support local Docker and GitHub Codespaces without requiring paid services.

## Phase 0: safe engineering foundation

1. Establish architecture, security, migration, and recovery documentation.
2. Run an isolated PostgreSQL reference instance with Docker Compose.
3. Define migration conventions and automated integrity checks.
4. Map the existing Fresh Web Lite database only from verified, read-only evidence.
5. Write a FreshDB engine specification before implementing engine components.

## First independent engine experiment

The experimental native storage prototype is in engine/prototype/. It writes its own checksummed append-only database file and can replay records after reopening. It is an early correctness experiment, not a production engine and not a PostgreSQL replacement. See docs/engine-prototype-v0.1.md for the file format, recovery rules, tests, and limitations.

## Quick start: reference PostgreSQL environment

    cp .env.example .env
    docker compose up -d postgres
    docker compose ps

The local reference database listens on localhost:54329. The default development credentials in .env.example are for disposable local use only. Change them for any shared environment. Never use production credentials here.

Stop the service with docker compose down. To remove the disposable local database volume as well, use docker compose down -v only when you intentionally want to erase local development data.

## Run the native prototype tests

    python3 -m unittest discover -s tests -v

## Repository map

- docs/ — architecture, security, migration and recovery decisions.
- database/migrations/ — versioned SQL changes for the isolated reference database.
- database/seeds/ — synthetic development data only.
- database/tests/ — schema and integrity checks.
- engine/prototype/ — independent experimental storage implementation.
- engine/ — future FreshDB engine specifications and implementations.
- scripts/ — repeatable local engineering utilities.

## Current status

FreshDB has a validated PostgreSQL reference workflow and an experimental independent append-only storage prototype. The prototype is not production-ready and does not yet implement transactions, SQL, indexes, or a database server. No Fresh Web Lite production database has been modified or connected to this repository.

## Direction

**FreshDB: designed by Fresh Tech, built with evidence, evolved toward independence.**
