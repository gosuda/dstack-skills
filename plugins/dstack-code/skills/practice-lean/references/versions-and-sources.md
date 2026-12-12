# Lean versions and sources

Grounded on 2026-12-12.

## Versions

| Item | Version | Released | Supported until | Source |
|---|---|---|---|---|
| Lean (no LTS line) | `4.36.0` | 2026-11-16 | no published end of support | `leanprover/lean4` releases |
| Lean previous stable | `4.35.0` | 2026-10-12 | no published end of support | Lean release notes |
| Lean patch release | `4.34.1` | 2026-09-24 | no published end of support | Lean release notes index |
| Lean next release (pre-release, do not pin) | `4.37.0-rc2` | 2026-12-02 | not applicable | `leanprover/lean4` releases |
| Mathlib | `v4.36.0` (pins `leanprover/lean4:v4.36.0`) | 2026-11-16 | no published end of support | `leanprover-community/mathlib4` releases |
| Batteries | `v4.36.0` | 2026-11-16 | no published end of support | `leanprover-community/batteries` releases |
| Aesop | none (taken by git revision) | none | no published end of support | `leanprover-community/aesop` releases |
| Elan | `v4.5.0` | 2026-11-30 | no published end of support | `leanprover/elan` releases |
| Lake, `lean`, `leanc`, `leanmake`, `leanchecker` | `4.36.0` | 2026-11-16 | no published end of support | Lean reference, Build Tools |
| `leanfmt` | `v1.0.3` | 2026-12-07 | no published end of support | `duckki/leanfmt` releases |
| `lean-fmt` | `v4.36.0-fmt.2` (marked Pre-release) | 2026-11-23 | no published end of support | `jcreinhold/lean-fmt` releases |

`endoflife.date` returns 404 for `lean` and `lean4`, so no support date exists. Lean releases monthly and each Mathlib tag matches one Lean version.

## Maintenance checks for picks

- `leanfmt` `v1.0.3` (2026-12-07): active; parses with Lean's parser, default line width 90, verifies token preservation, comments, parsing, and idempotence before rewriting; release note states Mathlib validation passed with post-format builds. `lake exe fmt --check -r <Pkg>` prints `needs formatting: PATH` and exits nonzero on needed changes.
- `lean-fmt` `v4.36.0-fmt.2` (2026-11-23): marked Pre-release on GitHub; README states output will change before 1.0. Keep only where a project already uses it.
- Lake formatter and coverage: the `4.36.0` Lake CLI reference and release notes list neither a formatter command nor a line-coverage command.
- Bundled toolchain extras: external checkers `lean4lean`, `nanoda`, `con-leche`, and `con-ron` ship in the toolchain since `4.35.0` (`lake check --paranoid`), `lake comparator` ships since `4.35.0`, `lake cache get --package <name>` since `4.34.0`, partial Git clones for dependencies since `4.35.0`, `lake samply <exe> -- [samply-args] -- <exe-args>` since `4.36.0` (`samply` installed separately), and `lean-beam` (CLI and MCP server for the language server) in Linux and macOS toolchains since `4.36.0`.

## Linter option defaults

| Linter option | Default | Catches |
|---|---|---|
| `linter.unusedVariables` | on (unconfirmed on 2026-12-12) | a binder that is never referenced |
| `linter.deprecated` | on (unconfirmed on 2026-12-12) | a use of a `@[deprecated]` constant |
| `linter.deprecated.syntax` | on (unconfirmed on 2026-12-12) | a use of deprecated syntax, such as `mvcgen` |
| `linter.unnecessaryRwa` | on, linter since `4.35.0` (unconfirmed on 2026-12-12) | an `rwa` where `rw` alone closes the goal |
| `linter.all` | off | sets every linter at once; overrides defaults but not an explicit value |
| `linter.extra` | off | enables extra linters, which run only through `lake lint` |

## Sources

- https://lean-lang.org/doc/reference/latest/releases/v4.36.0/
- https://lean-lang.org/doc/reference/latest/releases/v4.35.0/
- https://lean-lang.org/doc/reference/latest/releases/v4.34.0/
- https://lean-lang.org/doc/reference/latest/The--vcgen--tactic/
- https://lean-lang.org/doc/reference/latest/Axioms/
- https://lean-lang.org/doc/reference/latest/Build-Tools-and-Distribution/
- https://lean-lang.org/doc/reference/latest/Build-Tools-and-Distribution/Lake/
- https://lean-lang.org/doc/reference/latest/Build-Tools-and-Distribution/Managing-Toolchains-with-Elan/
- https://lean-lang.org/doc/reference/latest/Linters-and-Code-Quality/
- https://lean-lang.org/doc/reference/latest/Linters-and-Code-Quality/Linting-Workflows/
- https://lean-lang.org/doc/reference/latest/Linters-and-Code-Quality/Linters-and-Warnings/
- https://github.com/leanprover/lean4/releases
- https://github.com/leanprover/lean4/releases/tag/v4.36.0
- https://github.com/leanprover/lean4/releases/tag/v4.34.1
- https://github.com/leanprover/lean4/security/advisories
- https://github.com/leanprover/elan/releases
- https://github.com/leanprover-community/mathlib4/releases
- https://raw.githubusercontent.com/leanprover-community/mathlib4/v4.36.0/lean-toolchain
- https://github.com/leanprover-community/batteries/releases
- https://github.com/leanprover-community/batteries/releases/tag/v4.36.0
- https://github.com/leanprover-community/aesop/releases
- https://github.com/duckki/leanfmt/releases
- https://raw.githubusercontent.com/duckki/leanfmt/main/README.md
- https://github.com/jcreinhold/lean-fmt
- https://github.com/jcreinhold/lean-fmt/releases
- https://endoflife.date/api/v1/products/lean/
- https://endoflife.date/api/v1/products/lean4/
- https://raw.githubusercontent.com/leanprover/lean4/v4.36.0/src/Lean/Linter/UnusedVariables.lean
- https://raw.githubusercontent.com/leanprover/lean4/v4.36.0/src/Lean/Linter/Deprecated.lean
- https://raw.githubusercontent.com/leanprover/lean4/v4.36.0/src/Lean/Elab/DeprecatedSyntax.lean
- https://raw.githubusercontent.com/leanprover/lean4/v4.36.0/src/Lean/Elab/Tactic/Rwa.lean
