---
name: breaking-driven
description: 'Use when bloated code needs clean re-derivation ("this module is bloated", "break it and rebuild", rederive mode), replacing a committed greenfield attempt with a clean pad of verified requirements (reset mode), or diagnosing one troubled subsystem ("greenfield this", "rescue this codebase", or a dark, red, blue, or brown field) to land one corrective action (rescue mode). Not for rebuilding from primitives: use from-first-principle. Not for specs, untracked data without VCS rollback, or remote or irreversible changes.'
---

# Breaking-driven development

Replace a broken or overgrown codebase state instead of patching around it: cleanly re-derive a bloated module from its consumer contract (`rederive`, default), replace a committed greenfield attempt with a clean pad of verified requirements (`reset`), or diagnose one troubled subsystem by field color and land its first reversible local action (`rescue`).

It works only where version control can undo it: every mutation stays local inside VCS-tracked targets (or undo-recoverable edits), and nothing is pushed anywhere. There is no remote mutation in this skill. In `rederive`, every deleted path is tracked and its exact set is shown before deletion, and target paths must have no uncommitted changes before the first deletion (if they do, stop and report those paths, because reverting to the last green commit would also discard them).

## Choose the mode

| Mode | Trigger | Scope and gate |
|---|---|---|
| `rederive` (default) | Bloated module needs demolition and contract re-derivation ("this module is bloated", "break it and rebuild") | Follow `Name the target` through `What you hand back` below |
| `reset` | Explicit human request to replace a committed greenfield attempt with a clean pad of proven requirements | Clean working tree plus committed VCS attempt required; load `references/reset-and-rescue.md` |
| `rescue` | "greenfield this", "rescue this codebase", a named field (`red`, `dark`, `blue`, `brown`), or subsystem diagnosis | One subsystem per run; read-only diagnosis, then one local action; load `references/reset-and-rescue.md` |

When the request is ambiguous across `rederive`, `reset`, and `rescue`, stop and clarify before touching files. Sections `Name the target` through `What you hand back` below govern `rederive`.

## Name the target

A named path goes straight to work. A blank invocation or explicit repo-wide wording is the only license to survey: rank candidates by bloat signal, size, duplication, indirection depth, and branch density, then work the list in order, one target committed before the next begins. Anything identifiable scopes to itself. Each invocation is one run with no standing cadence; a recurring sweep needs a cadence request in that invocation. Escalating a named grievance into a whole-tree campaign is this skill's worst failure, and trigger phrasing alone never distinguishes a single target from a sweep.

## Separate interior from boundary

Inventory the target's consumers and mark each surface as one of:

*   Interior: every caller is in-tree, nothing persisted or shipped.
*   Boundary: public API, wire or on-disk format, config running in someone else's deployment, plugin point, anything a version was promised against.

Interior is a conclusion, not a default: every consumer channel static analysis cannot resolve (reflection, string dispatch, generated code, external integrations, operator runbooks) carries boundary class until evidence or an explicit yes moves it. An empty grep over dynamic dispatch is not evidence; unresolved means boundary. Nothing below proceeds on an unclassified surface.

## Write the contract, then look away

State what the target owes its callers, sourced from call-site usage, existing tests, and the public signature (never from the target's own internals), and build the replacement from that statement alone. Reaching into the old structure for the contract is how the accretion reproduces itself; state the contract, then look away.

## Walk every old behavior

Go through the old implementation function by function, branch by branch within a single function, and for each behavior name where it lives in the replacement or classify it. Read for behavior rather than structure: branches, guards, early returns, side effects, ordering guarantees, error and failure semantics, state transitions. This audit is the only backstop in the method (nothing executable proves the replacement equivalent), so a behavior never read is a feature deleted by accident, and the walk is exhaustive, not impressionistic. Classify each behavior with a one-line reason as one of:

*   Essential: fold it into the replacement.
*   Residue: cut it.

Performance characteristics are out of scope; benchmark separately when the target is hot. Nothing is cut or kept without its classification.

## Ask before touching the boundary

Present every boundary surface and get an explicit answer before touching it. Interior surfaces need no ask; demolish them. Each boundary surface carries a recorded answer:

*   Yes: cut it.
*   No: keep it permanently. It is contract, not residue.

Cut none on silence or after a no. A general instruction such as no defer or do all of it is never a recorded answer for a boundary surface. Each boundary surface needs its own yes or no after it has been presented with its class. This is the one place the skill stops, and stopping is the design, not hedging.

## Demolish, test, commit

Delete the old implementation and every surface reachable only from it. Do not write an adapter from the new shape back to the old: that resurrects the demolished structure under a new name. Run the repo's existing test suite, and cover every behavior classified essential that had no test. Commit this target atomically before starting the next. A search for every symbol classified residue must return nothing (no unused imports, deps, types, or files survive), while surfaces kept essential or refused at the boundary gate keep their identifiers: they are the contract, not leftovers. Half-demolished is the forbidden state: finish a target or revert it via version control to the last green commit, never ship the middle.

## When it goes wrong

- Residue remains (exit 1): symbols, imports, config keys, or doc references classified residue still resolve. Delete them; do not ship until the search is empty.
- Verifier red (exit 2): the repo's own tests or build fail against the replacement. Fix the replacement or revert the target; never ship red.
- Campaign stalled mid-target (exit 3): a target is half old, half new. Finish it or revert it to the last green commit; never ship the middle.
- Divergence unclassified (exit 4): old behavior neither folded in as essential nor cut as residue. Complete the walk before proceeding.
- Boundary cut without an answer (exit 5): a published surface was destroyed on silence or after a no. Restore it from version control and settle the question.
- Scope exceeded (exit 6): a repo-wide sweep ran off a named target. Revert the untargeted work.
- A half-demolished target is never left in the tree. Revert to the last green commit rather than widen scope or invent evidence, and never swallow a verifier failure or pretend the work is done when it is not.

## What you hand back

Each target produces a clean demolition: consumer contract restated, replacement derived from it, every old behavior classified essential or residue, residue deleted, essential behaviors tested, target committed atomically with the verifier green. A repo-wide campaign produces one such commit per target in ranked order.

## Reach for more only when

| File | Load when |
|---|---|
| `references/reset-and-rescue.md` | Replacing a committed greenfield attempt (`reset` mode) or diagnosing and fixing one troubled subsystem by field color (`rescue` mode) |
