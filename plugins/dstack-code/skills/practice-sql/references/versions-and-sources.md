# SQL versions and sources

Grounded on 2026-12-12.

## PostgreSQL support

PostgreSQL ships one major about once a year, and each major gets five years of fixes. It has no LTS channel. Minor upgrades need only a binary swap; major upgrades need `pg_upgrade` or a dump and restore. The project's pinned major plus the current minor is the maintained target.

| Line | Latest minor | Major released | Supported until |
|---|---|---|---|
| 19 | 19.0 | 2026-11-19 | 2031-11-19 |
| 18 | 18.7 | 2025-09-25 | 2030-11-14 |
| 17 | 17.12 | 2024-09-26 | 2029-11-08 |
| 16 | 16.16 | 2023-09-14 | 2028-11-09 |
| 15 | 15.20 | 2022-10-13 | 2027-11-11 |
| 14 and older | final minors | see policy | unsupported |

## Dated versions

| Item | Version | Released | Supported until | Source |
|---|---|---|---|---|
| PostgreSQL server | 19.0 | 2026-11-19 | 2031-11-19 | https://www.postgresql.org/about/news/postgresql-19-released-3449/ |
| SQL standard | SQL:2023 | 2023 | current revision | https://www.postgresql.org/docs/19/features.html |
| psql, pg_dump, pgbench | 19.0 | 2026-11-19 | with the server | https://www.postgresql.org/docs/19/app-psql.html |
| sqlfluff | 4.6.0 | 2026-12-03 | monthly releases | https://pypi.org/project/sqlfluff/ |
| squawk | 2.75.0 | 2026-12-07 | tagged releases | https://www.npmjs.com/package/squawk-cli |
| Atlas CLI | 1.4.0 | 2026-11-17 | two most recent minors | https://github.com/ariga/atlas/releases |
| pgTAP | 1.3.4 | 2025-10-04 | tagged releases | https://github.com/theory/pgtap/releases |
| sqlsmith | 1.5 | 2026-05-15 | unconfirmed on 2026-12-12 | https://github.com/anse1/sqlsmith/releases |

## Pick maintenance

Before each refresh, check each pick for archive status, open advisories, and release cadence, then record the date of the check. The picks are `sqlfluff`, `squawk`, Atlas, `pgTAP`, and `sqlsmith`.

- `sqlfluff` 4.6.0: an OSV batch query on PyPI returned no advisories on 2026-12-12. It needs Python 3.10 or newer and ships under MIT. Install with `pip install sqlfluff`; add the `[rs]` extra for the Rust-backed parser and lexer.
- `squawk` 2.75.0: an OSV batch query for `squawk-cli` on npm returned no advisories on 2026-12-12. Install with `npm install -g squawk-cli`, `pip install squawk-cli`, a release binary, or `ghcr.io/sbdchd/squawk:latest`.
- Atlas 1.4.0: the community binaries carry Apache 2.0, while the default binaries ship under the Atlas MSA. The project supports only the two most recent CLI minors. The `docker://postgres/19/dev` dev URL needs Docker.
- `pgTAP` 1.3.4: `pg_prove` ships in the `TAP::Parser::SourceHandler::pgTAP` CPAN distribution. Install the extension with `CREATE EXTENSION IF NOT EXISTS pgtap;`.
- `sqlsmith` 1.5: GPL-3.0. Use it after schema changes and extension installs; crashes and backend disconnects in its progress log are the findings.
- `pgxnclient` was dropped as a pick: its last release, 1.3.2, shipped on 2021-08-30.

## Sources

- https://www.postgresql.org/support/versioning/
- https://endoflife.date/api/v1/products/postgresql/
- https://www.postgresql.org/docs/release/10.0/
- https://www.postgresql.org/docs/release/15.0/
- https://www.postgresql.org/docs/release/16.0/
- https://www.postgresql.org/docs/release/17.0/
- https://www.postgresql.org/docs/release/18.0/
- https://www.postgresql.org/docs/release/19.0/
- https://www.postgresql.org/docs/19/ddl-generated-columns.html
- https://www.postgresql.org/docs/19/ddl-identity-columns.html
- https://www.postgresql.org/docs/19/datatype-character.html
- https://www.postgresql.org/docs/19/datatype-datetime.html
- https://www.postgresql.org/docs/19/datatype-json.html
- https://www.postgresql.org/docs/19/datatype-money.html
- https://www.postgresql.org/docs/19/datatype-numeric.html
- https://www.postgresql.org/docs/19/functions-uuid.html
- https://www.postgresql.org/docs/19/sql-insert.html
- https://www.postgresql.org/docs/19/sql-merge.html
- https://www.postgresql.org/docs/19/sql-select.html
- https://www.postgresql.org/docs/19/sql-copy.html
- https://www.postgresql.org/docs/19/sql-createtable.html
- https://www.postgresql.org/docs/19/sql-altertable.html
- https://www.postgresql.org/docs/19/sql-createindex.html
- https://www.postgresql.org/docs/19/sql-explain.html
- https://www.postgresql.org/docs/19/sql-repack.html
- https://www.postgresql.org/docs/19/sql-syntax-lexical.html
- https://www.postgresql.org/docs/19/sql-wait.html
- https://www.postgresql.org/docs/19/app-psql.html
- https://www.postgresql.org/docs/19/app-pgdump.html
- https://www.postgresql.org/docs/19/pgbench.html
- https://www.postgresql.org/docs/19/pgstatstatements.html
- https://squawkhq.com/docs/rules
- https://squawkhq.com/docs/cli
- https://github.com/sqlfluff/sqlfluff/blob/main/CHANGELOG.md
- https://pypi.org/pypi/sqlfluff/json
- https://registry.npmjs.org/squawk-cli
- https://github.com/ariga/atlas
- https://pgtap.org/documentation.html
- https://github.com/theory/pgtap/releases/tag/v1.3.4
- https://github.com/anse1/sqlsmith
- https://api.osv.dev/v1/querybatch
