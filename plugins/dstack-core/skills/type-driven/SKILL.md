---
name: type-driven
description: 'Use when modeling domains to make invalid states unbuildable (types default), enforcing PRE/POST/INV boundary contracts or moving guards (boundary mode), or specifying lifecycle/protocol state machines and temporal properties (state-machine mode). Not for TypeScript-specific type shaping or tsc error repair: use typescript-best-practices. Not for authoring TLA+/Alloy specs: use writing-tla-plus-specs. Not for remote or irreversible changes.'
---

# Making invalid states unbuildable

Domain mistakes should fail at compile time or at an explicit boundary, not inside core state. This skill models domains so invalid states cannot be constructed (`types` default), enforces explicit PRE/POST/INV guarantees at API and integration boundaries (`boundary`), and proves lifecycle or protocol designs with explicit state machines and temporal properties (`state-machine`).

TypeScript-specific type shaping, strict compiler flags, and `tsc` or inference repair belong to `typescript-best-practices`, while `boundary` and `state-machine` modes still apply to TypeScript systems. Authoring and model-checking a TLA+ or Alloy spec belongs to `writing-tla-plus-specs`.

## Choosing the mode

An explicit mode argument always wins (`types`, `boundary`, `state-machine`). Without one, choose from the request:

| What the request needs | Mode | Core invariant |
|---|---|---|
| Modeling a domain, making invalid states unrepresentable, or parsing instead of validating without temporal properties | `types` (default) | Parse once at untrusted edges; match sum types exhaustively |
| Crossing a public API boundary, guarding complex invariants, hardening untrusted seams, or moving an enforcement point | `boundary` | Enforce PRE/POST/INV at strongest layer; prove with compile + selective fault tests |
| Protocols, workflows, concurrency, or lifecycle-heavy state needing states, transitions, and temporal properties | `state-machine` | Stay out if stateless; specify `STATE MACHINE:`, transitions, and invariants |

## Authority and touch boundaries

Work reversibly and locally only: domain types, boundary contracts, state-machine specs, implementations, public signatures, callers, and tests inside the named target. Rollback is version control or deleting the added files. Never mutate remotes, credentials, uploads, or paid services, and never change files outside the named target.

## Domain modeling: types

Skip this mode and report when the target language lacks sum types (ADTs, sealed hierarchies, or an equivalent).

1. State the domain in one paragraph. List all valid states, all invalid states, and every operation with preconditions and postconditions, marking partial operations as partial.
2. Design types first, before bodies. For each invalid state, choose a compiler-enforced shape (ADTs, phantom types, branded types, newtype wrappers, sealed hierarchies, or opaque types). Leave bodies unwritten until all types compile and every invalid state is unrepresentable.
3. Parse at every untrusted edge. External data, deserialization, FFI, and user input each get a `parse` constructor returning the new type. Never return `bool` and defer validity to callers, leaving no scattered post-hoc validation outside the parse layer.
4. Encode state machine transitions as exhaustive `match`/`switch`/`visit` over the sum type. Treat incomplete-arm warnings as failures. Add the missing variant to the type; never add a wildcard arm to silence the checker, and never add runtime guards to cover a type-design failure.
5. Run the language strict type checker and exhaustiveness check, then the full target build. If an illegal state remains representable, fix the type design rather than the implementation. Complete or remove every hole (`todo!()`, `any` casts, `TODO()`, `...` bodies, and equivalents in `references/patterns.md`) before finishing.

Finished `types` work means every algebraic constructor is present, invalid states are unconstructible, matches are exhaustive, boundaries parse, and the target build passes. Load `references/patterns.md` for per-language algebraic types, check commands, and hole markers, `references/type-examples.md` for worked boundary constructors, and `references/formal-tools.md` for dependent or refinement type systems.

## Boundary contracts: boundary

Start from the operation requirements or specification, the target source file or module holding the boundary, invariant, or untrusted seam, and any existing tests that must keep passing. If a required specification fact is missing, stop and report it; never invent contracts or widen scope.

### Name boundary contracts before coding

Extract PRE, POST, and INV conditions from the requirements where cross-module boundaries, public APIs, or non-obvious invariants depend on them. Assign IDs plus one-line descriptions (for example `PRE-1: amount > 0`, `POST-1: balance == old(balance) - amount`, `INV-1: balance >= 0`) only when downstream specs, tests, or callers need stable trace handles; omit ID ceremony for local or self-evident checks. Never introduce extra indirection or alter production shapes merely to match a contract template, and drop any contract that merely restates the implementation (`ensures(result == x - y)` on subtraction is contract fatigue). Load `references/contract-examples.md` for annotation shapes and `references/contract-libraries.md` for target-stack libraries.

### Enforce each contract at the strongest layer

Enforce every contract at the strongest layer that can hold it, ordered `static > test > debug > runtime`:

1. Static types or `static_assert`: size, alignment, null and type safety, and exhaustiveness. Never add a runtime contract for a property the static checker can verify.
2. Test assertions: expensive `O(n)+` properties.
3. Debug-only checks: internal invariants.
4. Active runtime guards: public API input, and always external or untrusted input. Every runtime contract you add must actually run: never ship one compiled out or disabled, and never disable one to make a build pass.

When the surface is an HTTP API returning errors, or when relocating a guard or narrowing an adapter, load `references/boundary-contracts.md` and apply its HTTP error envelope contract and full 7-point enforcement-point-move checklist before writing code.

### Prove the boundary two ways

First, compile with the type checker, static analysis, and full build with all contracts active; fix the contract or implementation on failure, proving static contracts here. Second, prove runtime guards and test-checked invariants with selective boundary, security, protocol, or integration violation tests covering distinct plausible faults at the real owner or cross-module seam that fail explicitly on bad input or state. Never write one mechanical test per clause and never invent test-only production seams. If a violation test does not fire, re-select the layer or strengthen the check; never delete the test to get green.

Hand back local code with each needed contract enforced at its strongest verification layer and active at runtime where required, selective boundary violation tests covering distinct plausible faults at the real owner or cross-module seam, and explicit boundary failures on invalid input or state.

## State machine and temporal specification: state-machine

Stay out when the work is stateless. A stateless endpoint, pure data transformation, simple CRUD without lifecycle, configuration parse, or stateless batch process returns unaltered with no state machine modeling applied. Domain modeling without temporal behavior uses `types` mode; obligation and permission contracts use `boundary` mode.

A requirements or design document is required to start; the current codebase helps when present.

### The specification pass

1. Confirm the work is state-heavy. If stateless, return it unaltered and stop.
2. Extract every named state, state variable, action, guard, and side effect from the requirements. Catch each temporal property in its own terms: "always eventually", "never", "until", "leads-to".
3. Choose one mechanism level with a reason, defaulting to the strongest the language supports:

   | Level | Mechanism | Use for |
   |---|---|---|
   | Typestate | Generic type params, phantom data | Protocol APIs, builder patterns, Rust FFI |
   | Statecharts | Nested states, parallel regions | Game state, multi-modal UI, XState |
   | Flat FSM | Enum plus match/switch | Order lifecycle, connection management |
   | Actor model | Independent entities, message passing | Distributed systems, Erlang/Elixir |

4. Write the state machine specification in this shape:

   ```text
   STATE MACHINE: <Name>
     STATES: S1 | S2 | S3
     VARIABLES: var1: type, var2: type
     INIT: var1 = val, state = S1
     ACTION name(args): PRE: guard -> POST: new_state, effects
     INVARIANT: condition_that_always_holds
   ```

5. Rank every invariant by enforcement strength, strongest first: type system, then state machine, then contract, then runtime check last.
6. Push every invariant the type system can express into types: typestate, sealed classes, or discriminated unions making invalid states unrepresentable.
7. Model what types cannot express as an explicit state machine with states and transitions. High-risk designs (distributed consensus, lock-free concurrency, protocols with liveness or safety guarantees, or multi-party state coordination) also require a TLA+ or Alloy spec plus a model-checker run (spec authoring and checker execution belong to `writing-tla-plus-specs`). Below that threshold, the state machine spec and tests suffice with no model checker involved.
8. Check every transition: invariants hold after each action, matching over states is exhaustive. Block on any violation.
9. Map each temporal property to an assertion, test, or model-checker run, testing every transition and giving every invariant a verification point. Retryable state-changing operations must carry an idempotency key derived from the intent, never from a fresh UUID, timestamp, or regenerated value: claim the key atomically (check-then-act is a race), fail loudly when the same key arrives with a different payload, record intent before calling out, retain the key longer than the longest retry path including replays, and document the operation as unsafe to retry when no key can be honored.
10. Implement against the spec: one authoritative definition per state and transition, one invariant check per concern, state kept beside the behavior it governs.

Load `references/state-machine-approaches.md` for language mechanisms, `references/state-machine-examples.md` for explicit transition patterns, `references/formal-tools.md` for TLA+, Quint, Alloy, and XState tradeoffs, and `references/event-sourcing.md` for event-sourced aggregates.

### Exit codes and blocking gates

| Exit code | Meaning | Required action |
|---|---|---|
| `0` | Success | Hand back spec, implementation with assertions for all transitions and invariants, transition/state tests, TLA+/Alloy model if high-risk, and `0` |
| `11` | High-risk checker unavailable | Stop with blocked verdict when TLA+ or Alloy checker cannot install or run; absence below threshold blocks nothing |
| `12` | Spec syntax or type error | Report first error location; implementation waits |
| `13` | Violated invariant | Report violating state or transition; never mask or suppress |
| `14` | Test failure | Report failing test; required tests gate completion |
| `15` | Implementation/spec drift | Report mismatched function or type; finalization waits |

When any gate fails, report the highest verification gate that passed with its exit code and evidence; never claim done while a blocking gate is red. If the state space proves undecidable or the checker never terminates, stop and report the open temporal properties with no coverage.

## Reach for more only when

| File | Load when |
|---|---|
| `references/patterns.md` | Looking up per-language algebraic types, strict type-check commands, or hole markers in `types` mode |
| `references/type-examples.md` | Writing worked `parse` constructors in a target language |
| `references/boundary-contracts.md` | Enforcing an HTTP error envelope, relocating a guard or narrowing an adapter, or auditing selective violation tests in `boundary` mode |
| `references/contract-examples.md` | Writing language-specific PRE, POST, and INV annotations or runtime assertions |
| `references/contract-libraries.md` | Choosing a contract enforcement library or idiom for a target language |
| `references/state-machine-approaches.md` | Choosing a state-machine mechanism (`typestate`, enum/ADT, sealed class, or actor) in `state-machine` mode |
| `references/state-machine-examples.md` | Writing explicit state-transition implementations in a target language |
| `references/event-sourcing.md` | Guarding commands and emitting immutable events in an event-sourced aggregate |
| `references/formal-tools.md` | Choosing dependent/refinement type tools or comparing Quint, TLA+, Alloy, and XState |
