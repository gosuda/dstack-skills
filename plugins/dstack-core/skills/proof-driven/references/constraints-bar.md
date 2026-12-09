# Constraints bar specification

Write the quality bar down as measurable checks in one canonical `CONSTRAINTS.md` at the repo root, then enforce it with non-interactive checks and baseline comparison. Any scripts you add later are convenience wrappers that must mirror `CONSTRAINTS.md`; on drift, the file wins.

## Canonical CONSTRAINTS.md sections

`CONSTRAINTS.md` carries four sections:

1. Floor: always enforced without setup. Require no new suppression comments, no unimplemented stubs, no skipped or deleted tests without a reason in the commit message, no secrets in source, and that `CONSTRAINTS.md` itself is never weakened to make a change pass.
2. Enforced table: one row per dimension carrying `Dimension`, `Rule`, `Checked by`, and `Runs at`. Every row names the command producing the verdict; a dimension with a number and no command is an aspiration, not a constraint.
3. Measured table: today value and direction for ratchets.
4. Exceptions table: `ID`, `Rule`, `Path`, `Reason`, `Owner`, and `Expires`.

Point the project instructions at the file with one line: read `CONSTRAINTS.md` before writing code and do not weaken it to make a change pass. The bar is written when every number has a stated reason and every enforced row names its check command.

## CLI requirements for Checked by commands

Every `Checked by` CLI command must satisfy four rules:

- Run non-interactively with parseable output.
- Distinguish empty matches from tool errors by exit code.
- Preflight tool presence via `command -v` with portable fallbacks.
- Probe read-only before any mutation.

## Dimension selection and starting thresholds

Reuse the project's existing configuration and de facto checkers: types, lint, coverage on changed lines, secrets scanning with redaction, code and dependency security scanning, page performance against a running URL, bundle budgets, accessibility scanning, architecture boundary checks, and mutation on touched files where budget allows. Wire the project's own scripts so checks reproduce without an agent: a fast check after an edit, a task check when done, and a full check in CI.

Lighthouse and axe need a running URL against a preview deploy or started local server; when the project has no URL to hit, drop the dimension rather than inventing an unrunnable check. Scope expensive checks to the diff: read coverage from the already-written suite output intersected with the diff instead of running the suite twice. Each chosen dimension ends with a runnable mechanism or is explicitly dropped as inapplicable.

State each starting number together with its reason:

| Dimension | Starting threshold | Reason |
|---|---|---|
| Changed-line coverage | At least 80 percent | High enough to force a test and low enough to allow a config line |
| Project coverage | Hold today's value | Prevents overall suite erosion without forcing arbitrary rewrites |
| Mutation score | At least 60 percent | Practical starting floor on touched files |
| Dependency security | Zero high or above | Blocks known critical and high vulnerabilities |
| Web performance | LCP at most 2500ms, CLS at most 0.1 | Core Web Vitals good thresholds |
| Accessibility | Zero critical or serious axe violations | Eliminates high-impact accessibility barriers |
| Exception lifetime | 90 days | Forces tracked review and prevents permanent waivers |
| Ratchet tolerance | 0.5 percent | Allows tiny measurement noise while blocking regression |

## Validating against both guards and circularity

Re-run every `Checked by` command on the delivered change and compare against the captured baseline: tightening is silent, loosening is a violation. Watch the diff for the five cheap roads to green: a moved threshold, an eased test, a silenced checker (including `istanbul ignore`, `Stryker disable`, `nosemgrep`, and `gitleaks:allow`), unfinished work standing in for implementation (a stub, an empty catch, a TODO), and a new exceptions row. Compare `CONSTRAINTS.md` against its branch-point state; loosening must be loud. Adapt `references/floor-guard.md` rather than inventing a second floor checker.

Rank checks by circularity:

1. External checks encode outside facts (strongest).
2. Project checks encode human-owned rules.
3. The project's own test suite is the only genuinely circular kind.

Keep at least one external check in the bar.

A constraint that cannot be re-measured after the change is unverified: do not treat the change as clean, report that the guard could not run, and hold the change for a human. Fix failing constraints in code, not in `CONSTRAINTS.md`; relaxing a threshold is a separate human decision recorded as a tracked exception with an owner and expiry.

## Handoff, verification, and escalation

Deliver only the verified subset of changes for which every constraint holds and revert the rest; never claim completion for work that was not checked. Hand back `CONSTRAINTS.md` naming each invariant with its check and baseline value, the verified local code change, and a check-run report stating which constraints passed, which baseline-guard violations were flagged (none on success), and any constraint that could not be checked and why.

The record verifies when `CONSTRAINTS.md` exists, every number has a stated reason, every enforced row names its check, exceptions carry owner and expiry, project instructions point at the file, and a trial run on the current branch produces no unexpected failures. When checks outgrow a shell script, escalate from written-only to scripted checks in the edit hook and CI, then to a dedicated runner; a first run may be floor-only with no installs.
