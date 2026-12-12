---
name: practice-sql
description: 'Use when writing, reviewing, or refactoring SQL, PostgreSQL schema, or migration files. Not for ORM models and query builders inside an application.'
---

# SQL practice

This skill lists only the PostgreSQL 15 to 19 changes and the migration traps an agent would miss, plus the tools to pick, and it changes no server or pin.

## Before you write

Grounded on 2026-12-12 against PostgreSQL 19.0, sqlfluff 4.6.0, squawk 2.75.0, Atlas CLI 1.4.0, and pgTAP 1.3.4.

Read the project's pins before touching anything: `SELECT version();` on the target server, the migration directory, `schema.hcl`, the image tag in `compose.yaml` or `Dockerfile`, and the `Makefile` or `Justfile` targets that wrap the database. The project's server version wins, and a pin is never raised unasked. When the server predates a form below, use the older form and say which version the newer one needs. Edit only the SQL, migration, and configuration files the task names. Nothing here authorizes a write to a server the user did not name.

## Picks for new code

| Job | Pick | Replaces | Why |
|---|---|---|---|
| Formatter and linter | `sqlfluff` with `--dialect postgres` | `pgFormatter`, review by eye | one dialect-aware config formats and lints; MIT |
| Migration linter | `squawk` on `migrations/*.sql` | reading the diff by hand | names the hazard per rule; Apache-2.0 OR MIT |
| Schema plan | `atlas schema diff` and `atlas migrate lint` | hand-written SQL diff | renders the plan before apply and lints 50+ analyzers; `--dev-url` points at an empty scratch database |
| Test runner | `pgTAP` with `pg_prove` | `pg_regress` expected output | `throws_ok` and `col_type_is` assert invariants, not pinned output; `finish()` without a matching `plan` fails the run |
| Property and fuzz | `sqlsmith` | example-only SQL suites | random queries find crashes; run it as an underprivileged role, since some generated functions have side effects such as `pg_terminate_backend` |
| Error channel | `RAISE ... USING ERRCODE` with `psql -v ON_ERROR_STOP=1` | `RAISE EXCEPTION 'text'` | machine-readable SQLSTATE and a script that stops at the first error |

Picks apply to new code and new projects. In an existing project, follow its choice and say so once; never migrate unless asked.

## What changed

| Area | Stale form | Current form | Since |
|---|---|---|---|
| Time-ordered UUID keys | `gen_random_uuid()` | `uuidv7()`; random keys scatter btree inserts and bloat the index | 18 |
| Generated columns | `STORED` by habit | leave the default `VIRTUAL`; a virtual column may use only built-in functions and types | 18 |
| NULL as a value in a unique key | plain `UNIQUE` | `UNIQUE NULLS NOT DISTINCT` | 15 |
| Range rule | an overlap check in the application | temporal `PRIMARY KEY`, `UNIQUE`, or `FOREIGN KEY` over the range | 18 |
| Adding `NOT NULL` to a large table | recreating the table | `ALTER TABLE ... SET NOT NULL` after a valid `CHECK` proves non-null; the scan is skipped | none |
| Adding a constraint to a large table | `ADD CONSTRAINT` in one step | `ADD CONSTRAINT ... NOT VALID`, then `VALIDATE CONSTRAINT`; the one-step form scans the table while every write waits | none |
| Get-or-create | read, insert, handle the duplicate; or `DO NOTHING` plus a second `SELECT` | `INSERT ... ON CONFLICT (key) DO SELECT ... RETURNING *`; a `RETURNING` clause is required | 19 |
| Sync with delete and insert loops | separate `DELETE` and `INSERT` loops | one `MERGE` with `WHEN NOT MATCHED BY SOURCE` | 15 for `MERGE`, 17 for `BY SOURCE` |
| Rows touched by `MERGE` | a query after the fact | `RETURNING` on `MERGE` with `merge_action()` | 17 |
| Old and new values | a read before and after the write | `RETURNING WITH (OLD AS o, NEW AS n) col` | 18 |
| Unnesting JSON | application loops | `JSON_TABLE()` | 17 |
| Building JSON | string assembly | SQL/JSON constructors | 16 |
| Exporting JSON | concatenating text | `COPY (query) TO ... (FORMAT json, FORCE_ARRAY)`; `FORMAT json` is output only | 19 |
| Index on a live table | `CREATE INDEX` | `CREATE INDEX CONCURRENTLY` outside a transaction block; a failed build leaves an `INVALID` index to drop or rebuild with `REINDEX INDEX CONCURRENTLY` | none |
| Reversed column order | a duplicate index | trust skip scans on multicolumn btrees | 18 |
| Bloat | `VACUUM FULL` or `CLUSTER` | `REPACK (CONCURRENTLY)`, which is not MVCC-safe; transactions holding an older snapshot see an empty table, and the full form cannot run inside a transaction block | 19 |
| Partitioned table index | one index covering every read | build per partition, then attach to the parent; concurrent builds on partitioned tables are unsupported | none |
| Choosing an index | index the slow query seems to want | `EXPLAIN (ANALYZE, BUFFERS, WAL)` first; `WAL` needs `ANALYZE`; `IO` is the 19 option | 13 for `WAL`, 19 for `IO` |
| Plans on write paths | plain `EXPLAIN ANALYZE` | `ANALYZE` runs the statement, so wrap it in `BEGIN ... ROLLBACK` or run it on a restored copy | none |
| Lock waits | inferred from slowness | check the log: `log_lock_waits` is on by default | 19 |
| Migration locks | no timeouts | open each migration with `SET lock_timeout = '2s'; SET statement_timeout = '30s';` and run scripts with `psql -X -v ON_ERROR_STOP=1 -1` | none |
| String literals | backslash escapes | write literals plainly and dollar-quote bodies; `standard_conforming_strings` is forced on, and `E'...'` is for intended escapes only | 19 |
| Password hashes | `md5` | SCRAM-SHA-256; 18 deprecates `md5` and 19 warns on its use | 18, 19 |
| JIT | a copied old `postgresql.conf` | JIT stays off unless large analytical queries prove the need; 19 disables it by default | 19 |
| Standby reads | a retry loop on a lagging standby | `WAIT FOR LSN 'lsn'` with `standby_replay`; it reports the outcome instead of raising when `NO_THROW` is set | 19 |
| Lock table size | an old install's default | `max_locks_per_transaction` defaults to 128 | 19 |

A conflict target is required for `DO UPDATE` and `DO SELECT`, but optional for `DO NOTHING`. `DO UPDATE` is deterministic: affecting one existing row twice raises a cardinality violation. `COPY ... FORMAT json` writes SQL `NULL` and the JSON literal `null` the same way, so export through `jsonb` columns only where that ambiguity is acceptable.

## Check the work

Run each command under `timeout`, using the project's own targets when a `Makefile` or `Justfile` has them.

```sh
timeout 120 sqlfluff lint --dialect postgres .
timeout 60 squawk migrations/*.sql
timeout 120 atlas migrate lint --dir file://migrations --dev-url "docker://postgres/19/dev"
timeout 300 pg_prove -d "$DATABASE_URL" t/*.sql
```

Enable these squawk rules first, passed by name to `--include`: `prefer-identity`, `prefer-text-field`, `ban-char-field`, `prefer-timestamptz`, `prefer-bigint-over-int`, `constraint-missing-not-valid`, `require-concurrent-index-creation`, `require-concurrent-index-deletion`, `require-concurrent-reindex`, `require-lock-timeout`, `require-statement-timeout`, `adding-not-nullable-field`, `changing-column-type`, `renaming-column`, `ban-drop-column`, `ban-drop-table`, and `transaction-nesting`.

## Keep this skill current

These facts age. When the grounding date is more than 90 days old, or a command here fails as written, open the release pages listed in references/versions-and-sources.md, correct the facts, and update the grounding date.
