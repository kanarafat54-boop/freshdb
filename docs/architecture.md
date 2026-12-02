# FreshDB architecture direction

## Purpose

FreshDB is the proposed independent database technology of Fresh Tech. This document records the intended ownership boundary and research questions; it is not a claim that an engine has been implemented.

## Reference platform versus owned technology

PostgreSQL 17 is used initially as a disposable local reference database. It helps establish development workflows, SQL migration discipline, and operational test practices. It remains a separate upstream project and is not the FreshDB engine.

FreshDB's own architecture must be specified and implemented in this repository. The design may learn from public research and existing systems, but must respect their licenses and document borrowed components and compatibility boundaries.

## Candidate subsystems

1. Data model and type system.
2. Query language, parser, planner, and execution interface.
3. Storage format, page layout, and buffer/cache management.
4. Indexing and query optimization.
5. Transactions, concurrency control, and crash recovery.
6. Constraints, integrity, and schema evolution.
7. Authentication, authorization, encryption, and auditability.
8. Replication, backup, restore, and high availability.
9. Observability, administration, and client drivers.

## Design gates

Before engine implementation, publish an architecture specification that answers: target workloads; consistency guarantees; transaction semantics; durability model; supported data types; query surface; storage layout; concurrency strategy; failure model; security boundaries; compatibility goals; and measurable performance targets.

Before any production consideration, require independent review, fault-injection tests, backup/restore drills, security testing, workload benchmarks, migration rehearsal, and a documented rollback path.

## Current decision

Phase 0 uses PostgreSQL only as a local development/reference service. No production connection string, production dataset, or production migration belongs in this repository.
