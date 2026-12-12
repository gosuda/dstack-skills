# Tauri versions and sources

Grounded on 2026-12-12.

## Versions

Rust toolchain rows live in `practice-rust`; Node.js, TypeScript, Biome, Vitest, and pnpm rows live in `practice-typescript`.

| Item | Version | Released | Supported until | Source |
|---|---|---|---|---|
| Tauri (`tauri` crate) | 2.13.0 | 2026-11-28 | none published, rolling minors | Tauri release overview, crates.io |
| Tauri CLI (`tauri-cli`, `@tauri-apps/cli`) | 2.13.0 | 2026-11-28 | same as core | Tauri release overview, crates.io, npm |
| `@tauri-apps/api` | 2.13.0 | 2026-11-28 | same as core | Tauri release overview, npm |
| Tauri MSRV floor | 1.92 | 2025-12-11 | superseded, use current stable | Tauri 2.13.0 changelog, endoflife.date rust |
| `tauri-plugin-updater` | 2.14.1 | 2026-10-28 | none published | Tauri release overview |
| `tauri-plugin-opener` | 2.7.3 | unconfirmed on 2026-12-12 | none published | Tauri release overview |
| `tauri-plugin-store` | 2.5.1 | unconfirmed on 2026-12-12 | none published | Tauri release overview |
| `tauri-plugin-shell` | 2.6.0 | unconfirmed on 2026-12-12 | none published | crates.io API |
| `tauri-plugin-dialog` | 2.9.0 | unconfirmed on 2026-12-12 | none published | crates.io API |
| `tauri-plugin-fs` | 2.8.0 | unconfirmed on 2026-12-12 | none published | crates.io API |
| `tauri-plugin-http` | 2.10.0 | unconfirmed on 2026-12-12 | none published | crates.io API |
| `tauri-plugin-process` | 2.4.0 | unconfirmed on 2026-12-12 | none published | crates.io API |
| `tauri-plugin-notification` | 2.8.1 | unconfirmed on 2026-12-12 | none published | crates.io API |
| `tauri-plugin-clipboard-manager` | 2.5.0 | unconfirmed on 2026-12-12 | none published | crates.io API |
| `@wdio/tauri-service` | 1.5.1 | unconfirmed on 2026-12-12 | unconfirmed on 2026-12-12 | npm registry |
| `tauri-driver` (rival) | 2.2.0 | unconfirmed on 2026-12-12 | unconfirmed on 2026-12-12 | crates.io API |
| `tauri-specta` (unpicked) | 1.0.2 stable; 2.x release candidates only | unconfirmed on 2026-12-12 | unconfirmed on 2026-12-12 | crates.io API |

The updater serves signed updates from static JSON or a dynamic server with `{{current_version}}`, `{{target}}`, `{{arch}}` endpoint variables.

## Maintenance check

Checked 2026-12-12: core, CLI, and `@tauri-apps/api` share one version and release date. `tauri-specta` 2.x stays unpicked until it leaves release candidates. Recheck `@wdio/tauri-service` and the plugin versions above, which carry no release date here.

## Sources

- https://v2.tauri.app/start/
- https://v2.tauri.app/start/migrate/from-tauri-1/
- https://v2.tauri.app/release/
- https://v2.tauri.app/release/core/
- https://v2.tauri.app/release/opener/all-versions/
- https://v2.tauri.app/reference/cli/
- https://v2.tauri.app/reference/javascript/opener/
- https://v2.tauri.app/develop/calling-rust/
- https://v2.tauri.app/develop/calling-frontend/
- https://v2.tauri.app/develop/configuration-files/
- https://v2.tauri.app/develop/tests/
- https://v2.tauri.app/develop/tests/mocking/
- https://v2.tauri.app/develop/tests/webdriver/
- https://v2.tauri.app/develop/tests/webdriver/manual-setup/
- https://v2.tauri.app/security/capabilities/
- https://v2.tauri.app/security/permissions/
- https://v2.tauri.app/security/csp/
- https://v2.tauri.app/plugin/updater/
- https://v2.tauri.app/plugin/opener/
- https://v2.tauri.app/plugin/shell/
- https://docs.rs/tauri/latest/tauri/test/index.html
- https://crates.io/api/v1/crates/tauri
- https://crates.io/api/v1/crates/tauri-cli
- https://crates.io/api/v1/crates/tauri-specta
- https://registry.npmjs.org/@tauri-apps/api/latest
- https://registry.npmjs.org/@tauri-apps/cli/latest
- https://registry.npmjs.org/@wdio/tauri-service/latest
- https://registry.npmjs.org/vitest/latest
- https://registry.npmjs.org/@biomejs/biome/latest
- https://registry.npmjs.org/pnpm/latest
- https://registry.npmjs.org/typescript
- https://endoflife.date/api/v1/products/rust/
- https://endoflife.date/api/v1/products/nodejs/
- https://nexte.st/docs/running/
- https://doc.rust-lang.org/cargo/commands/cargo-test.html
