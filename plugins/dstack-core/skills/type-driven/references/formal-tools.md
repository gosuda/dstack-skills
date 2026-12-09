# Formal and dependent verification tools

Choose between compile-time dependent or refinement type systems (for `types` mode) and protocol or state-machine specification tools (for `state-machine` mode). When a design meets the high-risk threshold for a TLA+, Quint, or Alloy model check, `writing-tla-plus-specs` owns specification authoring and checker execution.

## Dependent type systems and refinement tools

| Tool | Strength | Status |
|---|---|---|
| Idris 2 | Dependent types, totality checking, proof terms | Academic, niche production use |
| F* | Refinement types, effects, proof automation | Research (Microsoft), used in Project Everest |
| Agda | Dependently typed, cubical type theory | Academic |
| Refined (Haskell) | Refinement predicates checked at construction | Production-ready |

Practical guidance:

- Idris 2: A practical learning path for dependent types. For functions checked as total, the totality checker verifies they cover all inputs. Proof terms enable machine-checked correctness.
- F*: Used to verify real cryptographic code (HACL*, EverCrypt). Refinement types add predicates to existing types without full dependent type overhead.
- Agda: Theoretical foundation includes cubical type theory. Primarily academic but influences practical language design.
- Refined (Haskell): Pragmatic predicates checked at construction. `Refined Positive Int` checks the value when built, with Template Haskell support for compile-time literals.

## State-machine and protocol specification tools

Grounded: 2026-08-26

| Tool | Strength | Use when | Status |
|---|---|---|---|
| Quint 0.33.x | TLA+-inspired typed specification language with a built-in simulator and REPL | Distributed protocols, consensus | Production (Aztec governance verified Aug 2025) |
| TLA+ | Temporal logic, exhaustive state exploration | Concurrent algorithms, deployment coordination | Mature, Hillel Wayne's teaching resources |
| Alloy 6.2.x | Relational logic, SAT solving | Domain modeling, "graph-like" problems | Mature, lower learning curve than TLA+ |
| XState 5.33.x | Actor-centric, visual editor (Stately Studio) | UI state machines, workflows, React/Vue/Svelte | Production, mature ecosystem |

Practical guidance:

- Quint: Modern syntax (TypeScript-like) with built-in simulation and REPL runs; simulation exercises finite traces, and exhaustive temporal guarantees still require a TLA+ model checker. Preferred for teams new to formal methods.
- TLA+: Standard for distributed systems verification (AWS, Azure). Steep learning curve, but the strongest option for temporal properties.
- Alloy 6: Best for domain modeling and constraint satisfaction. Lightweight: specs can be written in hours, not weeks.
- XState v5: Not formal verification, but provides visual state machine editing plus runtime guards. Actor model enables concurrent state management and integrates with React, Vue, and Svelte.
