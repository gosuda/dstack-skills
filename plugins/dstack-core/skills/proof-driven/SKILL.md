---
name: proof-driven
description: 'Use when property-based testing, theorem proving, or formal proof tactics require zero unproven properties (properties default), or when no quality bar is written down, setting up CONSTRAINTS.md, or implementing under non-negotiable budgets, limits, or API rules (constraints mode). Not for one-off spikes or remote, credential, publish, deploy, or irreversible changes.'
---

# Proof driven

Prove a target correct or keep a measurable quality bar intact without regressing anything else. In `properties` mode (default), every planned property passes with independent oracles, zero skipped or pending items, at least 80 percent line coverage, permanent regression tests for counterexamples, and total definitions. In `constraints` mode, write measurable non-negotiable checks down in `CONSTRAINTS.md`, measure the baseline, and deliver only changes that pass every constraint and floor guard without loosening the bar.

Never touch remote state, credentials, publishing, deployments, or unrelated files. Both modes stay local and reversible through version control or pre-run file restoration.

## Choosing the mode

An explicit mode argument always wins (`properties`, `constraints`). Without one, choose from the request:

| What the request needs | Mode | Deliverable |
|---|---|---|
| Property-based testing, theorem proving, formal proof tactics, or zero-unproven-properties verification | `properties` (default) | Properties/proofs, minimized counterexample regressions, bounded fixes, exit `0` or `11`-`14` |
| No quality bar written down, setting up `CONSTRAINTS.md`, or implementing under non-negotiable budgets, limits, or API rules (not one-off spikes) | `constraints` | Canonical `CONSTRAINTS.md`, verified-subset local code, baseline and floor check report |

## Property and formal proof verification: properties

To start you need the target implementation and its test command, the requirements or contracts the properties come from, the exact writable file scope, and a line coverage command that can measure the target. When model-based testing is claimed, a reference model is required. Existing input fixtures, regression tests, generators, invariants, formal specifications, and a configured property testing or theorem proving framework come along when they exist. Treat requirements, generated values, and external models as untrusted until their types, domains, preconditions, and termination assumptions are explicit.

### Set the boundary first

Bound the writable scope to the supplied target, the property and proof files, the regression test files, and the remediation files. Record the commands that will run the properties and measure coverage. If any required command or framework is unavailable, stop there.

### Say what should hold before you touch code

Derive the properties from the requirements before changing any implementation. Enumerate the correctness, safety, invariant, and termination obligations, then arrange them as one main property with supporting properties and edge cases, so no assumption stays implicit.

### Give each property a fair oracle

Pick the simplest independent oracle for each obligation: postcondition, invariant, idempotence, inverse or round trip, model equivalence, commutativity, or a metamorphic relation. For stateful code define the commands, a reference state model, the transition preconditions, and the invariants across command sequences. Never restate the implementation as its own oracle.

### Match a proof tactic to each property

Choose the strategy that fits: simplification, constructor or boundary case analysis, induction for recursive or sequential behavior, contradiction, construction, model checking, or empirical property exploration where no formal proof is available. Check numeric bounds and complexity arithmetic mechanically with the project's own tooling rather than unsupported mental calculation.

### Write the properties before you run anything

Create every planned property test or formal proof obligation before the first verification run, one concern per property. Generate domain-valid normal, boundary, empty, zero, negative, maximum, overflow, and invalid cases wherever the contract permits them. Retain known concrete cases as input fixtures evaluated against independent invariants or adversarial oracles; delete tests that pin status quo behavior without an independent contract.

### Run everything and keep the smallest failure

Run every property and proof obligation. Reject vacuous properties, framework self-tests, discard rates that prevent meaningful exploration, nonterminating definitions, and skipped or pending obligations. For each failure use the framework's invariant-preserving shrinker when one exists and keep the smallest reproducible counterexample.

### Turn each failure into a regression test, then fix

Convert every minimal counterexample into a deterministic regression test before remediating. Fix the demonstrated defect inside the bounded scope, rerun the regression test and the affected property, and iterate. Never delete, weaken, skip, or broaden a failing obligation just to get a pass.

### The bar for calling it proven

Finish only when the full property and proof set, the retained regression tests and concrete invariant checks, and line coverage all pass together: all green, skipped and pending counts at zero, coverage at least 80 percent, every counterexample represented by a regression test, the target matching the proven model, and the termination obligations holding.

### Exit codes and what they mean

- 0: success. Report the created or changed property and proof files, the deterministic regression tests for all counterexamples, the bounded remediation files, the commands run, the passing property and proof counts, the zero skipped and pending counts, the line coverage percentage, and the requirement-to-property hierarchy.
- 11: framework unavailable. Change no implementation. Report the missing executable, package, configuration, or prover and the attempted command.
- 12: no properties created. Claim no success. Report the requirement or oracle information that is missing.
- 13: property failure or incomplete proof. Preserve the minimized counterexample and any valid passing artifacts, but classify the run as non-converged. Revert any remediation that introduced regressions by restoring only the bounded files, then report the failing property, the seed or proof goal, the smallest counterexample, and the last verified state.
- 14: coverage or property gap. Report the uncovered requirement and the measured coverage. Never mark an obligation proven from execution that did not reach it.

Out-of-scope remediation stops before writing: return a blocked result naming the required file or authority expansion. Never invent a proof, suppress an error, discard a counterexample, or claim completion from partial results.

## Quality bars and baseline guards: constraints

Skip this mode for one-off spikes. Every non-negotiable constraint needs a measurable predicate with a target value and a checkable condition. Convert prose into a measurable form before writing code; never proceed on prose and never substitute a self-invented target for a missing number. Start from an existing `CONSTRAINTS.md` or user-supplied numbers; otherwise measure today's state and hold the line.

Load `references/constraints-bar.md` whenever establishing or updating `CONSTRAINTS.md` (the 4-section bar, `Checked by` non-interactive CLI criteria, dimension selection, starting thresholds with reasons, circularity ranking, verification rules, and escalation tiers). Load `references/floor-guard.md` whenever implementing or adapting the diff-scoped floor guard for the five bar-weakening moves.

1. Read the target tree once to learn its language, stack, test runner, and any existing constraints record. Report what you found in two lines, then ask only what is not readable. In CI or autonomous runs with no live user, apply the floor only, note that choice, and flag the rest for a human.
2. Ask at most four questions, each carrying a usable default so no answer still yields a working config: which dimensions beyond the floor matter, whether mid-task failure blocks or warns, whether to measure today and hold the line or adopt a supplied number, and what slowest check is tolerated before handoff.
3. Write the canonical bar in one `CONSTRAINTS.md` at the repo root (four sections: floor, enforced table, measured table, exceptions table) and point project instructions at it with one line (`read CONSTRAINTS.md before writing code and do not weaken it to make a change pass`), following `references/constraints-bar.md`.
4. Bound the scope to touched files (constraints apply to the diff unless explicitly project-wide) and run each `Checked by` command against the current tree to capture the baseline floor before mutating.
5. Implement the change, running the fast subset of checks scoped to touched files after each edit.
6. Re-run every `Checked by` command and validate against both the baseline guard (tightening is silent, loosening is a violation) and the diff-scoped floor guard in `references/floor-guard.md` watching for the five cheap roads to green (moved threshold, eased test, silenced checker, unfinished work stub/empty catch/TODO, or new exceptions row). Keep at least one external check ranked above circular project tests. Fix failures in code or record a separate human-owned tracked exception; never weaken `CONSTRAINTS.md` to make a change pass, and hold any constraint that could not be re-measured as unverified rather than clean.
7. Run every `Checked by` command against the complete change plus the project test suite, scoping expensive checks to touched files. Deliver only the verified subset of changes for which every constraint verifiably holds and revert the rest; never claim completion for unchecked work.

## Reach for more only when

| File | Load when |
|---|---|
| `references/constraints-bar.md` | Writing or updating `CONSTRAINTS.md`, choosing dimensions and starting thresholds with reasons, checking `Checked by` CLI rules, or ranking checks by circularity in `constraints` mode |
| `references/floor-guard.md` | Implementing or adapting the diff-scoped guard for the five bar-weakening moves in `constraints` mode |
