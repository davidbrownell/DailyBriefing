# 0003. State store and locking

Status: Accepted · Date: 2026-12-05 · Stories: US-A1, US-M1, US-N5, US-N6

## Context

All state lives in one local store under a single data directory ([architecture §6](../ARCHITECTURE.md#6-state)). The store must:

- Keep every byte on the reader's machine by default, with no server to run (US-M1 AC3).
- Make writes transactional and serialize them across processes, so that a scheduled build and a manual sync running at once cannot corrupt state or lose updates (US-N6).
- Hold structured, queryable data: seen items, domain status, an append-only event log, explanations, and the digest archive.
- Be exportable to a documented format (US-N5).
- Work on Windows, macOS, and Linux hosts (US-N7), under the project's Python 3.15 baseline and strict type checking.

## Options

| Option                                    | Reuse or build | Fit                                                                                                 | Gaps                                                                                                          |
| ----------------------------------------- | -------------- | --------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| SQLite (`sqlite3`)                        | Reuse (stdlib) | No dependency; one file; ACID transactions; cross-process locking with a configurable wait.          | Not safe on network or cloud-synced file systems; schema changes need migrations.                             |
| JSON files + file lock (`filelock`)       | Reuse          | Human-readable files; export is a copy.                                                             | Atomic multi-file writes, crash recovery, and queries must be built; every write rewrites a whole file.       |
| Key-value store (`dbm`, `shelve`)         | Reuse (stdlib) | No dependency.                                                                                      | No cross-process locking or multi-key transactions; on-disk format differs between platforms.                 |
| Embedded document store (TinyDB)          | Reuse          | Simple document API.                                                                                | No cross-process safety or transactions.                                                                      |
| Embedded engine (LMDB, DuckDB)            | Reuse          | Transactional; fast.                                                                                | Native dependency; LMDB has no query language; DuckDB allows one writing process and targets analytics.       |
| Database server (PostgreSQL)              | Reuse          | Full concurrency.                                                                                   | A server to install and run; contradicts local, reader-owned state on small hosts.                            |

## Decision

SQLite through the standard library's `sqlite3`, in one database file. Each write runs in a `BEGIN IMMEDIATE` transaction, which takes the database's write lock at the start rather than at the first write, so concurrent writers wait in turn instead of failing part-way. A writer that cannot get the lock within the configured timeout fails without changing state. The default rollback journal is kept, because write-ahead logging needs shared memory that some hosts' file systems do not provide. No gap requires building a store.

## Consequences

- Locking is SQLite's own; no separate lock file or locking library is needed.
- Readers and writers block one another briefly; acceptable at the scale of one reader's state.
- Each component that keeps state owns its tables; schema versioning is added with the first table that needs to change shape.
- The data directory must be on a local disk, not a network share or cloud-synced folder.
- Export (US-N5) is a query over the same file.
- Revisit if state outgrows a single file, if several hosts must share one store, or if lock waits become noticeable in scheduled runs.
