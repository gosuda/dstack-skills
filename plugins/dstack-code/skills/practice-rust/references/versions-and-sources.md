# Rust versions and sources

Grounded on 2026-12-12.

## Versions

| Item | Version | Released | Supported until | Source |
|---|---|---|---|---|
| Rust stable | 1.100.1 | 2026-11-27 | rolling, unconfirmed on 2026-12-12 | Rust blog 1.100.1 notes, endoflife.date Rust API |
| Edition | 2024, shipped in 1.85.0 | 2025-02-20 | current edition | Edition Guide |
| `cargo`, `rustfmt`, `clippy` | ship with 1.100.1 | 2026-11-27 | with the toolchain | rustup channels page |
| `cargo-nextest` | 0.9.152 | 2026-11-13 | unconfirmed on 2026-12-12 | crates.io API |
| `thiserror` | 2.0.21 | 2026-09-23 | unconfirmed on 2026-12-12 | crates.io API |
| `anyhow` | 1.0.105 | 2026-11-23 | unconfirmed on 2026-12-12 | crates.io API |
| `jiff` | 1.1.1 | 2026-12-09 | unconfirmed on 2026-12-12 | crates.io API |
| `chrono` (rival) | 0.4.46 | 2026-12-10 | unconfirmed on 2026-12-12 | crates.io API |
| `tokio` | 1.54.2 | 2026-12-11 | unconfirmed on 2026-12-12 | crates.io API |
| `async-std` (rival) | 1.13.2 | 2025-08-15 | unconfirmed on 2026-12-12 | crates.io API |
| `serde` / `serde_json` | 1.0.230 / 1.0.157 | 2026-12-08 / 2026-12-07 | unconfirmed on 2026-12-12 | crates.io API |
| `criterion` | 0.8.2 | 2026-02-04 | unconfirmed on 2026-12-12 | crates.io API |
| `divan` (rival) | 0.1.21 | 2025-04-10 | unconfirmed on 2026-12-12 | crates.io API |
| `proptest` | 1.12.0 | 2026-10-10 | unconfirmed on 2026-12-12 | crates.io API |
| `quickcheck` (rival) | 1.1.0 | 2026-02-10 | unconfirmed on 2026-12-12 | crates.io API |
| `insta` | 1.49.0 | 2026-10-03 | unconfirmed on 2026-12-12 | crates.io API |
| `cargo-deny` | 0.22.3 | 2026-12-03 | unconfirmed on 2026-12-12 | crates.io API |

Rust runs a six-week stable train with no LTS line; only current stable is maintained.

## Maintenance check

Checked 2026-12-12: each pick is a final release, none is pre-release or yanked, and the GitHub repos show archived false for `thiserror`, `jiff`, `tokio`, `proptest`, and `nextest`. OSV reports zero advisories against each pinned version. `serde` carries 1.9B downloads and `serde_json` 1.8B; `tokio` 1.3B; `proptest` 284M against `quickcheck` at 85M; `criterion` 373M against `divan` at 12M.

## Sources

- https://blog.rust-lang.org/2026/11/12/Rust-1.100.0/
- https://blog.rust-lang.org/2026/11/27/Rust-1.100.1/
- https://blog.rust-lang.org/2026/10/01/Rust-1.99.0/
- https://blog.rust-lang.org/2026/08/20/Rust-1.98.0/
- https://blog.rust-lang.org/releases/
- https://doc.rust-lang.org/stable/releases.html
- https://doc.rust-lang.org/edition-guide/rust-2024/index.html
- https://doc.rust-lang.org/edition-guide/rust-2024/language.html
- https://doc.rust-lang.org/edition-guide/rust-2024/unsafe-extern.html
- https://doc.rust-lang.org/edition-guide/rust-2024/unsafe-attributes.html
- https://doc.rust-lang.org/edition-guide/rust-2024/gen-keyword.html
- https://doc.rust-lang.org/std/macro.assert_matches.html
- https://doc.rust-lang.org/cargo/
- https://doc.rust-lang.org/clippy/index.html
- https://doc.rust-lang.org/stable/clippy/lints.html
- https://rust-lang.github.io/rustup/concepts/channels.html
- https://endoflife.date/api/v1/products/rust/
- https://api.osv.dev/v1/query
- https://github.com/rust-lang/rustfmt
- https://github.com/rust-lang/rust-clippy
- https://github.com/nextest-rs/nextest
- https://nexte.st/
- https://docs.rs/thiserror/latest/thiserror/
- https://docs.rs/anyhow/latest/anyhow/
- https://docs.rs/jiff/latest/jiff/
- https://github.com/BurntSushi/jiff
- https://docs.rs/criterion/latest/criterion/
- https://github.com/camshaft/bolero
- https://proptest-rs.github.io/proptest/
- https://github.com/dtolnay/thiserror/
- https://github.com/tokio-rs/tokio
- https://github.com/proptest-rs/proptest
