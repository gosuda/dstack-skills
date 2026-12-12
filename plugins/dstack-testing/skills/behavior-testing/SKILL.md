---
name: behavior-testing
description: 'Use when a requirement or business rule must become executable scenarios of observable behavior at a public seam, written as given, when, then examples. Spends a stated budget and stops when it is spent. Not for building a feature test-first: use tests-practices. Not for whole-stack user journeys: use e2e. Not for attacking error paths: use tests-adversarial.'
---

# Behavior testing

A behavior test states what the system does for its user, in the user's words, and checks it at the seam the user touches. You turn each rule in a requirement into a few scenarios (a starting state, one action, an observable outcome) and make them executable in the project's own test runner. The scenarios survive any refactor that keeps the behavior, because they never mention how the behavior is built.

You write scenario test files and their input data. Product source stays untouched: a scenario that exposes wrong behavior is a finding, never a patch. Everything is local and reversible, and rollback is deleting the added files.

## What you need before starting

| Input | Requirement |
|---|---|
| The requirement | The rules, acceptance criteria, or worked examples the behavior comes from. With no written source, ask for the rules and stop; never read them off the implementation. |
| The public seam | The API, command, or screen where a user observes the behavior. |
| The test runner | The project's own. Use a Gherkin toolchain only when the project already has one; never install one unasked. |

## The budget

Agents overrun this work by writing a scenario for every thought. A budget the user states replaces the matching default. Write the budget down before the first action, count every unit as it is spent, and never raise a line yourself.

| Line | Default | One unit is |
|---|---|---|
| Rules | 5 | One business rule or acceptance criterion |
| Scenarios | 4 per rule | One given, when, then example |
| Repair attempts | 2 per scenario | One change to a scenario or its data followed by a rerun, a sharpened check included |

When a line is spent with work outstanding, stop and report `budget-spent`: the rules covered, the rules not reached, and the budget that would finish them.

## List the rules

Read the requirement and write each rule as one sentence in the domain's own words, such as "an order over the credit limit is rejected". Rank the rules by what a user loses when one is wrong, take the top of the ranking up to the rule budget, and list the rest as left out. A rule the requirement states in two ways is listed as unclear with both readings; it gets no scenario, and you ask about it in the report. This step is done when every budgeted rule is one sentence a domain expert would sign or is listed as unclear.

## Write the scenarios

Each rule gets its scenarios in this order, stopping at the scenario budget: the main example, each boundary the rule names taken from both sides, and one example the rule rejects.

1. Given: the smallest starting state that makes the rule apply, built through the public seam or a seed step.
2. When: one action. A scenario with two actions is two scenarios.
3. Then: the observable outcome, with the expected value worked out from the requirement by hand. An expected value copied from a run of the code is not a check.

Name each scenario as the behavior it states, in domain language, with no screen, table, or function name in it. State what happens and leave out how the interface gets there: "when the customer pays", never "when the pay button is clicked". This step is done when each clear budgeted rule has its scenarios, each unclear rule lists both readings and has none, and every expected value traces to a line of the requirement.

## Prove each scenario can fail

Run each scenario. Then see its then-check fail once: give the check an outcome the requirement rules out, and confirm it fails for that mismatch. A check that accepts the wrong outcome checks nothing; sharpen it inside the repair budget, or cut it.

## Classify each failure

| Class | Sign | What you do |
|---|---|---|
| Scenario defect | The system matches the requirement and the scenario does not | Repair inside the repair budget |
| Wrong behavior | The system contradicts the requirement | Record the rule, the scenario, the expected and observed outcomes, and keep the scenario as written |

Never weaken a then-check or drop a scenario to reach green.

## What you hand back

The budget, allowed against spent. One row per rule: its sentence, its scenarios with `pass`, `fail`, or `cut` and the reason for each cut, the requirement line behind each expected value, and the fail-once result. The findings of wrong behavior, the unclear rules with both readings, the rules left out, and one overall result: `pass`, `defects-found`, `partial` when a scenario was cut and nothing failed, `budget-spent`, or `blocked` when no rule was clear enough to test.
