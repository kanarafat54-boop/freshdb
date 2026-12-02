# FreshDB Engine Specification — Research Baseline v0.1

- Status: Proposed research baseline; not an implementation contract.
- Owner: Fresh Tech.
- Scope: Define a credible path from reference-platform engineering to an independently implemented database engine.
- Date: 2026-12-02.

## 1. Product intent

FreshDB is intended to become a database technology designed, implemented, tested, and controlled by Fresh Tech. Its differentiator must come from demonstrable architecture and operational capabilities, not a new name placed on an existing database.

The initial product hypothesis is a dependable data foundation for Fresh Tech applications: transactional application records, flexible structured content, event-oriented workloads, and later search/AI retrieval. These are workload hypotheses to validate against real measurements, not promises that every workload belongs in one engine.

## 2. Explicit non-goals for the first engine milestone

- Do not attempt global distributed consensus, multi-region active-active writes, or automatic sharding in the first prototype.
- Do not claim PostgreSQL wire-protocol or SQL compatibility until conformance tests demonstrate it.
- Do not implement a full SQL standard before a useful, testable subset exists.
- Do not store Fresh Web Lite production data in an experimental engine.
- Do not optimize from synthetic headline benchmarks alone.
- Do not copy proprietary code, undocumented formats, or incompatible licenses.

## 3. Proposed delivery sequence

### Stage A — requirements and workload evidence

Capture representative, anonymized workload shapes from Fresh Web Lite: read/write ratios, transaction sizes, indexes, row sizes, JSON usage, event rates, query latency distributions, concurrency, and retention needs. Use aggregate metadata and synthetic fixtures; never export user records or secrets into the research repository.

### Stage B — engine architecture decisions

Resolve the decisions below with written architecture decision records (ADRs), threat models, and reproducible experiments. Do not treat the options listed as settled choices.

### Stage C — minimal independent storage prototype

Build a small, single-node, embedded prototype with a documented on-disk format, crash-recoverable write path, integrity checks, and deterministic tests. The prototype must create, read, update, delete, close, reopen, and recover data after simulated interruption.

### Stage D — transaction and query layers

Add isolation semantics, constraints, indexes, a narrow query API, and explainable query plans. Define and test transaction guarantees before broadening the query surface.

### Stage E — service and compatibility layer

Only after the embedded core is stable, add network service interfaces, authentication, authorization, observability, backup/restore, client libraries, and any compatibility protocol that is justified by adoption needs.

### Stage F — replication and scale

Research replication, consensus, partitioning, and multi-node recovery separately. Distributed operation is a later engineering program, not a Phase 0 assumption.

## 4. Initial architectural hypotheses to test

| Concern | Candidate approaches | Evidence required before decision |
|---|---|---|
| Implementation language | Rust; alternatively Go or C++ | Memory-safety needs, ecosystem maturity, profiling, portability, contributor capacity |
| Storage layout | Page-oriented row store; log-structured storage; hybrid | Write amplification, random reads, compaction cost, recovery time, storage footprint |
| Durability | Append-only write-ahead log plus checkpoints | Crash-injection tests, fsync behavior, recovery correctness, durability/latency trade-offs |
| Concurrency | MVCC with a clearly defined isolation level | Anomaly tests, contention benchmarks, vacuum/garbage-collection behavior |
| Primary index | B+tree or another measured structure | Point/range lookup, update cost, page splits, cache behavior |
| Query interface | Small relational query subset and typed API | Parser correctness, planner simplicity, developer ergonomics, compatibility cost |
| Flexible values | Explicit JSON/document type with validation | Indexing behavior, schema evolution, query predictability |
| Search/vector | Optional index modules, not mandatory core semantics | Recall/latency benchmarks and operational cost on representative workloads |
| Replication | Deferred until single-node correctness is proven | Failure model, consistency model, recovery and failover tests |

## 5. Minimum correctness contract for a prototype

A prototype must state which of these it supports and test each supported property:

1. Atomicity: a transaction is fully applied or not applied.
2. Consistency: declared constraints remain true after committed operations.
3. Isolation: concurrent operations follow a documented isolation model; unsupported anomalies are explicitly listed.
4. Durability: acknowledged commits survive the documented failure model.
5. Recovery: restart reconstructs a valid state from durable records.
6. Integrity: checksums or equivalent mechanisms detect relevant corruption.
7. Determinism: tests can reproduce operation sequences and recovery outcomes.

No ACID claim is allowed until the corresponding tests pass and the failure assumptions are published.

## 6. Security requirements

- Treat all database inputs as untrusted.
- Separate authentication from authorization; enforce least privilege.
- Protect secrets and encryption keys outside the data files and repository.
- Define tenant isolation before any multi-tenant service is offered.
- Audit privileged operations and security-sensitive configuration changes.
- Specify encryption at rest and in transit before production use.
- Fuzz parsers, protocol boundaries, serialization, and recovery code.
- Keep a documented vulnerability response and supported-version policy.

## 7. Performance and reliability measurement

Every benchmark must publish hardware/compute profile, software version, configuration, dataset generator and seed, warm/cold cache state, concurrency, operation mix, latency percentiles (p50/p95/p99), throughput, CPU, memory, storage I/O, and correctness checks. Compare equivalent durability and consistency settings. Report regressions and failed runs; never select only favorable measurements.

Initial benchmark families to evaluate: point reads, range scans, inserts, updates, deletes, mixed transactional workloads, index build/update, restart recovery, and backup/restore. TPC-style workloads may inform later evaluation, subject to dataset and benchmark licensing.

## 8. Open decisions and acceptance gates

The first implementation issue must not be opened until the team has recorded: target workload profile; language choice; initial file/page format; WAL and checkpoint protocol; concurrency model; first supported types; minimal API; corruption/failure model; test strategy; and explicit prototype exit criteria.

The prototype is not eligible for production use until external review, security testing, fault injection, sustained workload tests, restore drills, migration rehearsals, and rollback procedures have passed.

## 9. Current status

No independent FreshDB engine code exists yet. This document is a research baseline. PostgreSQL is used only as a separate reference platform in Phase 0. Neon is currently an existing connected project whose default branch contains Neon Auth objects; it is not yet designated as FreshDB development infrastructure.
