# Zig versions and sources

Grounded on 2026-12-12.

## Versions

| Item | Version | Released | Supported until | Source |
|---|---|---|---|---|
| Zig | `0.17.1` | 2026-11-02 | No EOL published | https://ziglang.org/download/ |
| Zig LTS line | None exists | Not applicable | Download page shows stable and master only; endoflife.date lists no Zig record | https://ziglang.org/download/ |
| LLVM bundled | `22.1.8` | 2026-10-01 | Ships with Zig 0.17.0 | https://ziglang.org/download/0.17.0/release-notes.html |
| musl bundled | `1.2.5` | 2026-10-01 | Ships with Zig 0.17.0 | https://ziglang.org/download/0.17.0/release-notes.html |
| glibc bundled | `2.44` | 2026-10-01 | Ships with Zig 0.17.0 | https://ziglang.org/download/0.17.0/release-notes.html |
| ZLS | `0.17.0` | 2026-10-19 | Follows the Zig minor; tracks master on its default branch | https://zigtools.org/zls/releases/0.17.0/ |
| zig-clap | `0.13.0` | 2026-11-26 | Follows the Zig minor; active, over 1.6k stars, no published advisories | https://github.com/Hejsil/zig-clap/releases |

The 0.17.0 toolchain bundles LLVM 22.1.8, musl 1.2.5, glibc 2.44, Linux 7.2 headers, macOS 27.0 headers, NetBSD 11.0 libc, and OpenBSD 7.9 libc. Zig 0.16.0 shipped 2026-04-13.

## Maintenance checks for picks

- ZLS: the 0.17.0 release matches Zig 0.17.0; the default branch targets Zig master, so pin the release.
- `zlint` (`DonIsaac/zlint`): latest release `v0.10.0` declares `.minimum_zig_version = "0.16.0"` and predates Zig 0.17.0. Only the unreleased `main` branch targets 0.17, so it is not a gate yet.
- `baskingspot/ziglint` and `kmoneil/zigvet`: ship 0.17 releases with low adoption.
- `ikskuh/zig-args` (formerly `MasterQ32/zig-args`): last pushed 2026-10-02, no release.
- `karlseguin/http.zig` and `karlseguin/log.zig`: active without tagged releases; `std.http` and `std.log` cover the plain cases.
- `mattnite/gyro` no longer resolves; `nektro/zigmod` is a third-party manager outside the first-party path.
- `minish` `v0.5.0` and `zigcheck` `v0.6.1`: little adoption; they stay out of the default stack.
- Advisories: no advisories were published for ZLS or zig-clap when checked.

## Facts checked on 2026-12-12

- `zig build` runs `build.zig` as a separate configurer process from the maker, so editing `build.zig` does not rebuild the maker.
- `zig build test --fuzz=<limit>` is the bounded form; the maker source at 0.17.1 accepts a `K`, `M`, or `G` suffix on the limit.
- `zig build --fetch` resolves the dependency tree before a build; `zig fetch --save <url>` records a dependency.
- `std.testing.fuzz` and `std.testing.Smith` are the supported entry for property style tests.
- `zig build test --test-timeout 500ms` sets a per-test timeout since 0.16.
- The 0.17.0 maker and configurer split broke the old ZLS integration.

## Sources

- https://ziglang.org/download/
- https://ziglang.org/download/index.json
- https://ziglang.org/download/0.17.0/release-notes.html
- https://ziglang.org/download/0.16.0/release-notes.html
- https://ziglang.org/download/0.15.1/release-notes.html
- https://ziglang.org/documentation/0.17.1/
- https://ziglang.org/documentation/0.17.1/std/sources.tar
- https://ziglang.org/documentation/master/build.html
- https://codeberg.org/ziglang/zig/raw/tag/0.17.1/src/main.zig
- https://codeberg.org/ziglang/zig/raw/tag/0.17.1/src/fmt.zig
- https://codeberg.org/ziglang/zig/raw/tag/0.17.1/lib/init/build.zig
- https://codeberg.org/ziglang/zig/raw/tag/0.17.1/lib/init/build.zig.zon
- https://codeberg.org/ziglang/zig/raw/tag/0.17.1/lib/init/src/main.zig
- https://codeberg.org/ziglang/zig/raw/tag/0.17.1/lib/std/fs.zig
- https://codeberg.org/ziglang/zig/raw/tag/0.16.0/lib/std/fs.zig
- https://codeberg.org/ziglang/zig/raw/tag/0.17.1/lib/std/mem.zig
- https://codeberg.org/ziglang/zig/raw/tag/0.17.1/lib/std/lang.zig
- https://codeberg.org/ziglang/zig/raw/tag/0.17.1/lib/std/array_list.zig
- https://codeberg.org/ziglang/zig/raw/tag/0.17.1/lib/std/json.zig
- https://codeberg.org/ziglang/zig/raw/tag/0.17.1/lib/std/process/Args.zig
- https://codeberg.org/ziglang/zig/raw/tag/0.17.1/lib/compiler/Maker.zig
- https://codeberg.org/ziglang/zig/raw/tag/0.17.1/lib/compiler/Maker/Fuzz.zig
- https://codeberg.org/ziglang/zig/raw/tag/0.17.1/lib/compiler/test_runner.zig
- https://codeberg.org/ziglang/translate-c
- https://github.com/zigtools/zls
- https://github.com/zigtools/zls/releases
- https://github.com/zigtools/zls/security/advisories
- https://zigtools.org/zls/releases/0.17.0/
- https://github.com/DonIsaac/zlint
- https://github.com/DonIsaac/zlint/releases
- https://github.com/Hejsil/zig-clap
- https://github.com/Hejsil/zig-clap/releases
- https://github.com/Hejsil/zig-clap/security/advisories
- https://github.com/ikskuh/zig-args
- https://github.com/baskingspot/ziglint
- https://github.com/kmoneil/zigvet
- https://endoflife.date/api/v1/products/zig/
- https://endoflife.date/api/v1/products/
