# Specialized diagnosis paths

Load this when the failure matches one of five specific shapes: a flaky test, an order-dependent suite failure (polluter), a concurrency race, an evaluated metric regression, or a multi-finding review or verifier batch.

Pick one path only when the symptom matches. These paths add evidence requirements without adding any retry, round, or attempt cap. Keep going while current evidence can distinguish competing causes, and stop with a named `blocked`, `hypothesis-refuted`, `outside-cause`, or `non-converged` result when it cannot.

## Flake: verdict changes with no code explanation

A flaky test is a symptom whose verdict depends on something other than the behavior it claims to guard.

1. Run the failing test or the smallest reproducible test set on the declared base and the candidate branch under comparable environment, load, and commands. Record the declared sample count plus `failed/samples` for both. Use the repository's own test command, never a broader suite, a wider timeout, or a retry policy.
2. Compare the first divergent evidence between base and branch. Name the dependency: timing, file order, shared state, network, clock, resource limit, process lifetime, or another concrete cause. Flaky alone is not a cause.
3. Compare the observed metric with comparable recent green evidence when it exists. Record the revision, command, environment, and metric source. When CI or historical evidence is unavailable, state the gap.
4. Force the suspected cause with a test-only probe: inject the delay, pin the order, freeze the clock, or exhaust the named resource. The probe must fail before the repair and pass after it. If the forced probe cannot reproduce the claimed failure, classify the hypothesis as `hypothesis-refuted`.
5. Repair the code or the test isolation. A wider timeout, retry, weaker assertion, or skip is a gate relaxation, not a root-cause repair. When a test-only change is proposed, measure `P(fail | regression)` before and after under the same forced regression; a lower probability means the test got weaker and needs an explicit owner decision.
6. A rerun supports an `outside-cause` classification only when comparable base and branch evidence plus the external load or provider failure are recorded. A rerun is evidence, never a green result by itself.
7. Report:

```text
FLAKE:
test:
base evidence:
branch evidence:
first divergence:
named cause:
forced probe:
P(fail | regression) before/after:
routing: fix here | outside-cause | owner decision required
```

## Polluter: order-dependent suite failure

A polluter is an earlier test or fixture that leaves state the victim depends on.

1. Establish that the victim passes alone and fails after the recorded preceding files from the failing shard or local execution order.
2. Preserve the exact preceding file order and record each reproduction command, sample count, and result.
3. Partition the preceding files into independent groups. Test each group with the victim and keep the smallest group that preserves the failure. Continue until one polluter or one inseparable group remains, and record every partition and result. A convenient count is never a reason to stop.
4. Read the polluter for state that survives its scope: environment variables, current directory, process exit state, module caches, mocks or spies, servers, watchers, shared temporary paths, home directory state, or global timers.
5. Repair the polluter at the creation site with restoration, isolation, private temporary state, or explicit ownership. Never add victim-local setup that hides the leak from later tests.
6. Report:

```text
POLLUTER:
source:
leaked state:
victim:
reproduction order:
partition evidence:
repair:
verification:
```

## Race: uncontrolled ordering of shared state

A race exists when two actors touch shared state and no mechanism enforces the ordering the invariant needs.

1. Log a monotonic timestamp, actor identity, operation, and relevant state value at every read and write in the suspected path.
2. Force the suspected interleaving with a test-only pause, await, or release hook. The failure must become reproducible under that interleaving. If it does not, classify the hypothesis as `hypothesis-refuted` and locate the actual window.
3. Drive enough concurrent actors to exercise the forced window and assert the invariant: exactly one winner, all writes preserved, a file or row intact, or a lock released with its owner recorded. Record the actor count and the complete result.
4. Repair with an atomic primitive, compare and swap, conditional update, owner token lock, or another mechanism that enforces the invariant. A smaller check-then-act window is not a repair.
5. Remove the probe only after the regression test still fails without the repair and passes with it. Report both forced and ordinary verification.

## Evaluated metric regression: bisect inputs, not commits

Use this path when a judged, scored, or otherwise measured output regressed between two revisions.

1. Enumerate the distinct revisions and the actual inputs that produce the evaluated output. Collapse revisions whose expanded prompt or input bytes are identical; a template edit that renders identical bytes is not a distinct candidate.
2. Run the deterministic or cheapest scorer first. Cache results by `(revision, case, scorer-version)` in the declared local evidence location, keeping cache hits visibly separate from new measurements.
3. Use the cheap score to narrow the first bad revision. Run the expensive or paid scorer only where cheap evidence cannot distinguish the reported regression.
4. Never retry a paid case after a launch or evaluator failure. Record the launch failure or missing result as `unrun`, never as a second sample or a passing score.
5. Report:

```text
EVALUATION REGRESSION:
good revision:
bad revision:
distinct input hashes:
first bad revision:
cheap scores:
expensive scores:
cached results:
unrun cases:
prompt/input diff:
terminal status:
```

## Findings batch: several findings from one review or verifier run

1. Judge every finding against the current code as `valid`, `invalid`, or `tradeoff`, with one line of evidence. Decline invalid findings; never fix them.
2. Group the valid findings by shared root cause: findings whose fixes all follow from correcting one wrong assumption or missing invariant form one group. A finding that shares no cause with another is a group of one.
3. Run the core procedure (reproduce, name the core fault, repair at the root, pin it) once per group of two or more, and once per single finding whose cause is unknown.
4. A single finding with a known, local cause, such as a wrong sentence, a wrong constant, or a missing check at one call site, gets a direct fix plus a regression test where behavior changed. Prose and documentation fixes need no test.
5. Return one verdict per finding, the groups with their root cause lines, and the list of changed files, so the caller can re-review exactly those files.
