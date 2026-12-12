---
name: practice-zig
description: 'Use when writing, reviewing, or refactoring Zig code against the current stable toolchain. Not for C or C++ sources.'
---

# Zig practice

This skill changes how an agent writes Zig for the 0.17 toolchain: the `Init`, `Io`, unmanaged container, and builtin forms that replaced the 0.14 APIs, and the gates that prove the result.

## Before you write

Grounded on 2026-12-12 against Zig 0.17.1.

Read `build.zig`, `build.zig.zon`, and `src/root.zig` first. The `.minimum_zig_version` field and the pinned toolchain win over this skill. Never raise a pin unless asked.

- Run `zig version`. Keep ZLS on the release for the same Zig minor, and upgrade both together: the 0.17.0 maker and configurer split broke the old ZLS integration.
- `.fingerprint` identifies the package; never edit it by hand.
- `zig fetch --save <url>` records a dependency in `build.zig.zon`; `zig build --fetch` resolves the tree before an offline build.
- The `zig init` template ships a `std.testing.fuzz` case driven by `std.testing.Smith`.

## Picks for new code

| Job | Pick | Replaces | Why |
|---|---|---|---|
| Linter | Compiler diagnostics from `zig build` and `zig ast-check`, with matching ZLS | `zlint`, `ziglint`, `zigvet` | `zlint`'s latest release declares a 0.16 minimum; `ziglint` and `zigvet` ship 0.17 releases with low adoption. |
| Property testing | `std.testing.fuzz` with `std.testing.Smith` | `minish`, `zigcheck` | The init template teaches it; the others show little adoption. |
| CLI parsing | `zig-clap` 0.13.0 | hand-rolled argument loops | The standard library ships no parser; 0.13.0 targets Zig 0.17. |
| C interop | The official ZSF `translate-c` package | `@cImport`, `b.addTranslateC` | `@cImport` was removed and `addTranslateC` is deprecated in 0.17. |

Picks apply to new code and new projects. In an existing project, follow its choice and say so once; never migrate unless asked.

## What changed

| Stale form | Current form | Since |
|---|---|---|
| `pub fn main() !void` that reads argument or environment globals | `pub fn main(init: std.process.Init) !void`; `init.gpa`, `init.arena`, `init.io`, `init.minimal.args`. `Init.Minimal` gives raw args and environment only. `iterate()` on args does not compile on Windows or WASI; use `iterateAllocator(gpa)` | 0.16 |
| Blocking or nondeterministic call with no `Io` parameter | Pass one `Io` value into every such function; tests use `std.testing.io` | 0.16 |
| `std.io.getStdOut().writer().print(...)`, `std.io.bufferedWriter` | `Io.File.Writer` with `io` and a buffer; print through `&writer.interface`; call `flush()` | 0.15 |
| `file.writer(&buf)` | `file.writer(io, &buf)`, then `.interface` | 0.16 |
| `std.fs.File`, `std.fs.Dir`, `std.fs.path` | `std.Io.File`, `std.Io.Dir`, `std.Io.Dir.path`; `std.fs.path` is deprecated | 0.16 |
| `dir.readFileAlloc(gpa, path, max)` | `dir.readFileAlloc(io, path, gpa, limit)` | 0.16 |
| `std.fs.getAppDataDir` | Removed; no std replacement | 0.16 |
| Managed `std.ArrayList` or `std.array_list.Managed` | `std.ArrayList(T) = .empty`; pass `gpa` to each call; `defer list.deinit(gpa)`; `Managed` is deprecated | 0.17.1 std source |
| `getLast`, `getLastOrNull` | `last()` returns `?T`; `lastPtr()` returns `?*T` | 0.17.1 std source |
| `std.mem.indexOf`, `BoundedArray`, `containsAtLeastScalar(T, slice, count, value)` | `std.mem.find`, `findScalar`; `BoundedArray` is removed; `containsAtLeastScalar(T, list, element, minimum)` with swapped arguments | 0.17 |
| `std.heap.stackFallback`, `StackFallbackAllocator` | `std.heap.BufferFirstAllocator` over a caller buffer | 0.17.1 std source |
| `std.heap.DebugAllocator`, `ThreadSafeAllocator` | `SafeAllocator`; `DebugAllocator` is deprecated; `ThreadSafeAllocator` is removed; `ArenaAllocator` is thread safe and lock free | 0.17.1 std source |
| Generic `DoublyLinkedList(T)` | Non-generic; embed `std.DoublyLinkedList.Node` and recover the owner with `@fieldParentPtr` | 0.17.1 std source |
| `errdefer \|err\| ...` with a capture | `errdefer` with no capture; wrap the call in a function with `catch` and log there | 0.17 |
| `@Type(...)` | `@Int`, `@Struct`, `@Enum`, `@Union`, `@Tuple`, `@Pointer`, `@Fn`, `@EnumLiteral` | 0.16 |
| `@bitCast` on an `extern struct` or `extern union` | `@ptrCast` to an aligned pointer | 0.17 |
| `void{}`, `i0` | `{}`, `u0` | 0.17 |
| `std.math.divCeil(a, b) catch unreachable` | `@divCeil`, `@divTrunc`, `@divFloor`, `@divExact` | 0.17 |
| `usingnamespace` | Explicit declarations and re-exports | 0.15 |
| `std.builtin`, `std.lang.OptimizeMode` with `Debug`, `ReleaseSafe` | `std.lang`; `std.lang.Optimize` with `debug`, `safe`, `fast`, `small` | 0.17 |
| `std.meta.fieldInfo`, `fieldNames`, `fieldTypes` | `@typeInfo` | 0.17 |
| `std.fmt.allocPrint` | `allocator.print` on `mem.Allocator` | 0.17 |
| `std.zon.parse.fromSlice` with the old shape | `fromSlice(T, .{ .gpa = gpa, .arena = arena, .source = s, .diagnostics = &d })` | 0.17 |
| `switch` on an error set with an out-of-set prong, or with every capture discarded | Out-of-set prongs with `=> comptime unreachable` are allowed; a prong capture cannot be discarded in every prong | 0.16 |
| `{}` to call a format method; old `FormatOptions` on non-numbers | `{f}` calls `format(self, *std.Io.Writer)`; `{t}` prints names, `{b64}` base64, `{q}` double-quoted escapes | 0.17.1 std source |
| `async`, `await` keywords; `std.Thread.Pool` | `io.async` with a held `Future(T)`; settle each task with `await` or `cancel`, since `cancel` also releases it; group siblings with `Group`; use `Queue(T)`, `Select`, or `Batch` for producer and consumer or wait-any work. Cancellation arrives as `error.Canceled`: propagate it, rearm with `io.recancel`, or shield with `io.swapCancelProtection` | 0.16 |
| `@cImport`, `b.addTranslateC` | ZSF `translate-c` package: `zig fetch --save git+https://codeberg.org/ziglang/translate-c#zig-0.17.x`, then `Translator.init` and wire `translator.mod` into the module | 0.17 |
| `findProgram` at configure time for a vendored tool | `findProgramLazy` at make time; only `findProgram` poisons the configure cache | 0.17 |
| `error.SkipZigTest` inside a fuzz case | Discards that input; the fuzzer keeps running | 0.17.1 std source |

## Check the work

Run the project's own steps when they exist. Otherwise run each line under `timeout`.

- `timeout 120 zig fmt --check src build.zig build.zig.zon`
- `timeout 120 zig ast-check src/root.zig`
- `timeout 600 zig build`
- `timeout 600 zig build test`
- `timeout 900 zig build test --fuzz=10K -Doptimize=fast`

Notes: `--fuzz` with no limit runs forever and turns on the web interface, so a gate always passes a limit; the `K`, `M`, and `G` suffixes scale it. Fuzzing is not implemented on Windows or on 32-bit targets. `zig build test --test-timeout 500ms` bounds each test block (0.16). Failing tests print reference traces; add `-freference-trace` for more detail.

## Keep this skill current

These facts age. When the grounding date is more than 90 days old, or a command here fails as written, open the release pages listed in references/versions-and-sources.md, correct the facts, and update the grounding date.
