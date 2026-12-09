# Resetting an attempt or rescuing a subsystem

Run these modes when replacing a committed greenfield attempt with a clean pad (`reset`) or diagnosing one troubled subsystem and landing one reversible local action (`rescue`). Neither mode performs remote mutations, specs, or multi-subsystem sweeps.

## Reset a committed greenfield attempt (`reset` mode)

Replace a greenfield attempt that needs starting over by carrying forward only verified requirements onto a fresh branch. This replaces an attempt and never patches one; rebuilding a design from primitives is out of scope here. Act only on an explicit human request, and change nothing remote.

### Preconditions and proof gate

| Requirement | Rule |
|---|---|
| Committed greenfield attempt | Under version control and committed, with a clean working tree (no uncommitted or untracked work) |
| Verified requirements | Each item proven (tested, accepted, or demonstrated) with a named citation: surviving test, gate result, checked schema, or triggering complaint |

Speculative or unverified scope is not proven and does not travel. If any precondition fails, change nothing at all and tell the human exactly which step is blocked and what they must do.

### Clear the pad in order

1. Confirm the current attempt is committed and recoverable through version control with a clean working tree. If uncommitted or untracked work exists, stop and ask the human to commit or discard it first so the old attempt survives in history before anything else moves.
2. Filter requirements to verified ones only. Carry an item forward only with its named citation attached, discard everything unevidenced, and record each carry and discard decision with its reason in a carry/discard log.
3. Preview the exact set of tracked targets the clearance will delete before touching anything. Open a new branch from the recoverable commit and clear exactly that listed tracked set, nothing else, and never an unspecified reset.
4. Write the new pad using only the proven requirement statements. Do not reintroduce discarded scope.

### Hand back (`reset`)

Deliver the new greenfield attempt on a clean pad carrying only verified requirement statements, the carry/discard log with reasons and citations, and the old attempt still reachable in version control history.

## Rescue one troubled subsystem toward greenfield (`rescue` mode)

Diagnose one troubled subsystem and land its first real corrective action. Read first, mutate once, and report what changed and what comes next. Not for writing specs, remote changes, or anything irreversible.

### Bound the work before touching anything

One invocation covers one subsystem: name it and the paths it covers. A larger repository gets one pass per subsystem, never a single undifferentiated sweep; a second subsystem requires a second invocation. If no identifiable subsystem or region exists, stop, report the blocker, and change nothing.

Diagnosis is strictly read-only: file reads, symbol and path searches, and the project's own verifier for the scoped subsystem. If the user named a field color, treat it as a hypothesis to confirm or refute with evidence, never as authority. If no verifier command was supplied, read it from the project's configuration or task runner; never invent one. State the rollback path (version control or undo) before any mutation.

### Name the field from one-fact evidence

Pick exactly one field, citing exactly one fact. Precedence runs `Red > Dark > Blue > Brown`, and a broken `Blue` setup counts as `Red` until it is green:

| Field | Condition | Required single fact |
|---|---|---|
| `Red` | Verifier fails, regressions are active, CI is red, or the build is broken | The verifier output |
| `Dark` | No tests and no docs, structure unclear, nobody can say what a change would break | Missing-tests-and-docs observation tied to mapped paths |
| `Blue` | Two coexisting implementations of one concern (old/new dirs, migration flags, `v2` suffixes, `TODO-migrate` markers) | The named dual-implementation pair |
| `Brown` | Green and working, but compat shims, legacy patterns, and dead weight remain | The shim and legacy-pattern list |

If the signals support no single field, report observed facts and competing fields, execute no action, and end `blocked`. Never invent evidence. If the user-named field is refuted, report the refuting fact and proceed with the evidence-supported field. When a re-diagnosis assigns no color to any scoped subsystem, the subsystem is already greenfield and needs no action.

### Land one reversible local replacement and verify

Execute exactly one first corrective action for the diagnosed field, making it a scoped clean replacement by default: replace the broken structure rather than patching around it, absorb special cases into the canonical path, migrate all in-scope callers onto the replacement, delete the obsolete mechanism it supersedes, and preserve essential behavior, validation, and proof. Never break live consumers, destroy data, or take a nonreversible step without explicit user approval; when the replacement needs such an act, stop and propose it instead.

At most one edit or one artifact is ever in flight:

| Field | Single corrective action | Verification check |
|---|---|---|
| `Red` | Fix the single highest-priority verifier failure with a replacement that turns that check green (name any flaky check in the report as quarantined, never silently delete it) | Rerun that single failing verifier and confirm green |
| `Dark` | Map the subsystem (structure, entry points, dependencies) and write one newcomer doc as a local artifact where every claim traces to a mapped path | Verify every doc claim traces to a mapped path |
| `Blue` | Record the concern's canonical and legacy paths with remaining callers, then migrate all remaining callers onto the canonical path | Confirm every migrated caller resolves canonically only |
| `Brown` | Add one behavior-pinning characterization test where coverage is thinnest (a failing test refutes the diagnosis) | Confirm the new test passes as written |

If the action fails (verifier stays red, a migrated caller breaks, or the doc or test cannot be validated), revert the touched change to its prior state completely, report the failure, the unchanged field state, and the next action, and end `non-converged`. Never swallow the error or claim success.

### Hand back (`rescue`)

Reply in chat with the field, its one-fact evidence, the action executed, files touched, the rollback path, the verification result, and the next action for that field. `Dark` also leaves the one newcomer-doc artifact. Deliver one diagnosis and one first action per invocation.
