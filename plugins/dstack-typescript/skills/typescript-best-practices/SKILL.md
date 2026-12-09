---
name: typescript-best-practices
description: 'Use when TypeScript needs shaping toward narrow types, unions, exhaustive variants, and strict flags, or when fixing tsc errors, failing inference, and generic, mapped, or branded type mechanisms. Not for non-TS domains, cross-module boundary contracts, or temporal state machines: use type-driven.'
---

# TypeScript best practices

You shape TypeScript source so invalid states cannot be represented and repair concrete type or inference failures cleanly. Non-TS domain modeling, cross-module boundary contracts (`boundary` mode), and temporal state machines (`state-machine` mode) belong to `type-driven`. Load `references/type-repair.md` when fixing concrete `tsc` errors, broken inference, generic/mapped/branded type mechanisms, or writing `// @ts-expect-error` type tests without modifying `tsconfig.json`; stay on the proactive shaping path below when tightening types, unions, boundaries, and strict compiler flags.

This stays local and reversible: you touch only the in-scope TypeScript files, type tests, and (in shaping mode) the named `tsconfig.json`, rolled back through version control. You never touch remote state.

Limits that hold for every pass:

- No new `any`, `!` non-null assertions, or `as unknown as` double assertions.
- Never widen a type to silence an error (no `object`, `{}`, or loosened constraints).
- No invented strict flags beyond the TypeScript 7 set named below.
- No blanket ban on branded types or `as`: use an opaque type where domain identity is enforced, and `as` only where narrowing is insufficient, stating the reason each time.
- No unvalidated external shape shipped or re-exported without a validating boundary.

## Read the scope first

Read every in-scope file before changing any of them. You are done with this step when all of them have been read. For error or inference repair, follow `references/type-repair.md` from baseline capture through `// @ts-expect-error` type tests.

## Turn on the strict set

In proactive shaping mode, check the project `tsconfig.json` for this exact set and apply what is missing:

- `noUncheckedIndexedAccess`
- `exactOptionalPropertyTypes`
- `noImplicitOverride`
- `noFallthroughCasesInSwitch`
- `noPropertyAccessFromIndexSignature`
- `noImplicitReturns`
- `allowUnreachableCode: false`
- `verbatimModuleSyntax`
- `erasableSyntaxOnly`
- `isolatedDeclarations`

Use only these flags. If a check fails for a missing flag, apply the named flag, with version control as rollback.

## Shape the types toward narrow and explicit

Keep `unknown` only while genuinely opaque, and narrow it at trust boundaries with guards, predicates, or an explicit cast where narrowing is available. Model state machines and mutually exclusive variants as discriminated unions. Mark properties `readonly` where reassignment is forbidden. Add an opaque type for domain identity only where the invariant it models is real and enforced. Flag `import type` deep imports bypassing a module's public entry point alongside value deep imports, since type-only bypasses still couple callers to internal refactors.

## Validate every boundary and match the runtime

Put a validating parser (Zod 4, Valibot, or ArkType through the Standard Schema interface) on every trust boundary where untrusted external input enters. Never widen or re-export an unvalidated external shape past that boundary. Set module resolution to `NodeNext` for Node.js targets and `ESNext` with a bundler for SPAs.

## Prove it with the compiler

Run `tsc --noEmit` and confirm it passes with zero new `any`, `!`, or `as unknown as`. Confirm every discriminated union is exhaustively checked through compiler `switch` and match checks, adding a final branch that narrows the unknown variant to `never` where the language lacks built-in exhaustiveness.

When this step fails, report the cause plainly and stop rather than working around it:

- A type that cannot be narrowed: report it and stop without widening scope or adding a placeholder cast.
- A domain with no natural discriminant: propose a tag field, and stop if the domain does not support one.
- A validation library that is unavailable: state the missing constraint and stop rather than shipping unvalidated shapes.

## What you hand back

For proactive shaping: the shaped source and `tsconfig.json`, with a clean `tsc --noEmit` run proving illegal states unrepresentable, variants exhaustive, boundaries validated, and none of the refused constructs introduced. For concrete type repair: modified source and type-test files with positive and `// @ts-expect-error` cases plus the ordered baseline/final `tsc` report from `references/type-repair.md`.
