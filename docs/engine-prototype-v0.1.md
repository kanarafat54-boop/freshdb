# FreshDB Native Storage Prototype v0.1

- Status: experimental implementation; not production-ready.
- Scope: first independent storage component, separate from PostgreSQL.
- Implementation language: Python for a readable correctness prototype only. This does not settle the implementation language for the eventual native engine.
- Data model: string keys and JSON-serializable values.
- Process model: one process per database file; threads within that process are serialized by a lock.

## On-disk format

A database file begins with the eight-byte magic header FRESHDB1. Each subsequent frame is:

1. Four-byte unsigned big-endian payload length.
2. UTF-8 canonical JSON operation payload.
3. 32-byte SHA-256 checksum of the payload.

Each operation carries a contiguous sequence number, an operation (put or delete), and a non-empty string key. A put also carries a JSON value. The append log is the entire storage representation in this prototype; there are no separate pages, indexes, checkpoints, or compaction yet.

## Write and recovery behavior

- Validate and encode the operation before writing.
- Append one complete frame, flush it, and call fsync.
- Publish the mutation in memory only after the write and sync calls return.
- On open, replay complete frames in sequence order.
- A partial final frame is treated as an interrupted append and truncated to the last valid frame boundary.
- A complete frame with a bad checksum, invalid header, malformed payload, invalid operation, or sequence gap raises a corruption error. It is never silently skipped.
- A successful read reflects the latest replayed operation for that key.

## Prototype test contract

The tests cover create/write/read, close/reopen recovery, updates, deletes, deterministic item ordering, torn-tail recovery, checksum corruption detection, invalid headers, invalid values, invalid keys, and closed-handle behavior.

## Explicit limitations

This prototype does not yet provide transactions, multi-key atomicity, MVCC, concurrent multi-process access, a page cache, secondary indexes, SQL, query planning, authentication, encryption, replication, online backup, compaction, or a formal power-loss guarantee across every filesystem and storage device. The SHA-256 frame checksum detects accidental corruption; it is not an authenticity mechanism.

Do not use this prototype for production, customer data, or Fresh Web Lite migration. PostgreSQL remains a separate reference environment.

## Next engineering gates

1. Run the unit suite on the supported CI environment.
2. Add deterministic fault-injection tests around frame writes and recovery.
3. Specify checkpointing and log compaction without weakening recovery guarantees.
4. Benchmark against a simple baseline using published hardware, data shape, seeds, latency percentiles, and correctness checks.
5. Evaluate Rust, Go, and Python implementation trade-offs before committing to a production engine language.
