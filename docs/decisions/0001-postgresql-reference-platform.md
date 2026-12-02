# ADR 0001: PostgreSQL as the initial reference platform

- Status: Accepted for Phase 0 only
- Decision: Use a disposable local PostgreSQL 17 container to establish repeatable database development, migration, and integrity-testing workflows.
- Context: FreshDB is intended to become an independently designed database technology. Building an engine before defining requirements and operational safety would create avoidable risk.
- Consequences: We gain a familiar reference environment quickly, but must clearly distinguish PostgreSQL from FreshDB. This decision does not commit FreshDB to PostgreSQL internals, compatibility, or permanent dependency.
- Safety: The container is local-only, uses synthetic data, and has no production credentials or network exposure beyond loopback.
