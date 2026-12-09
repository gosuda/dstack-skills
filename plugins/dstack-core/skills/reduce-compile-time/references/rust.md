# Rust compile-time optimization

Profile before changing configuration, apply one change at a time against a baseline `cargo build --timings` report, and keep only measured wins. Edit only `Cargo.toml` and `.cargo/config.toml` (version control as rollback); report `rustup component add` and system package install commands for the user rather than executing them.

## Baseline profiling

Run `cargo build --timings` (add `--release` when release builds are slow) and read the HTML report under `target/cargo-timings/` for long serial chains, dominating crates, and proc-macro crates blocking downstream work. If Cargo is too old for `--timings`, record the toolchain version and fall back to per-crate timings from `cargo build -vv`. Run `cargo llvm-lines --release` to locate monomorphization-heavy functions, and inspect the dependency graph with `cargo tree` and `cargo tree -d`.

## Caching repeated builds with sccache

```bash
export RUSTC_WRAPPER=sccache
sccache --show-stats
```

```toml
# .cargo/config.toml
[build]
rustc-wrapper = "sccache"
```

For CI, configure the S3 backend via `SCCACHE_BUCKET` and `SCCACHE_REGION`. Verify hits on a rebuild with `sccache --show-stats`; on zero hits, verify `RUSTC_WRAPPER` / `rustc-wrapper` placement and cache directory writability.

## Cranelift backend for nightly dev builds

When nightly is allowed, Cranelift compiles dev builds faster than LLVM while producing slower code, so keep release builds on LLVM:

```toml
# .cargo/config.toml (nightly only)
[unstable]
codegen-backend = true

[profile.dev]
codegen-backend = "cranelift"
```

Report `rustup component add rustc-codegen-cranelift-preview` for the user to install. Keep any crate using unsupported intrinsics or SIMD paths on LLVM.

## Workspace splitting and dependency cleanup

Break circular dependencies first (extracting shared types into a common crate when a split hits a cycle), move proc macros into their own crate, and isolate frequently edited code so edits invalidate fewer downstream crates.

## LTO and codegen-units per profile

Use `lto = false` and `codegen-units = 16` for fast dev iteration; use `lto = "thin"` for most release builds, reserving `lto = true` (fat) and `codegen-units = 1` for workloads where runtime impact is measured to matter:

```toml
[profile.release]
lto = "thin"

[profile.dev]
codegen-units = 16
```

## Faster linker (mold or lld)

When linking dominates incremental builds, select `mold` (fastest on Linux) or `lld` through the clang driver:

```toml
# .cargo/config.toml
[target.x86_64-unknown-linux-gnu]
linker = "clang"
rustflags = ["-C", "link-arg=-fuse-ld=mold"]
```

Substitute `-fuse-ld=lld` when targeting `lld`, and report the system package install command rather than running it.

## Debug info and incremental flags

- `debug = 1` (or `debug = "line-tables-only"`) in `[profile.dev]` emits line tables only.
- `split-debuginfo = "unpacked"` shrinks linker input on supported platforms.
- `CARGO_INCREMENTAL=0` can beat incremental tracking on clean CI builds.

Re-measure after every single edit against the baseline report and revert any configuration that fails to reduce build time.
