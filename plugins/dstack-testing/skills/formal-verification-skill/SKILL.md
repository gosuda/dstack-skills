---
name: formal-verification-skill
description: 'Use when code needs a reusable project local skill that states one property over a stated scope and checks it with a model checker, prover, or code verifier plus a rerun record. Not for proving one change correct today: use proof-driven. Not for modeling state before build: use validation-first-driven. Not for writing a TLA plus spec: use writing-tla-plus-specs. Not for driving the running app: use e2e.'
---

# Formal verification skill

You find the code where a break costs the most and tests reach the least, verify one property of it over a stated scope, and leave a project local skill so the next agent can recheck after changes. The artifact lives in the target repo working tree under skills/verify-<property>/, not in this skill tree. You change only verification files: models, harnesses, property files, and the skill itself. Product code stays untouched except for a temporary break during the can-fail check inside a clean scratch copy or worktree (never overwrite uncommitted product edits), unless the user explicitly asks for a fix. Rollback is restoring verification files from version control. Runs are local only. Wait for explicit approval before any remote, visible, or irreversible act.

Pick the mode from what exists. When no project skill that runs a checker, prover, or code verifier against named code exists, run create. When one exists, run upkeep. Several candidates means ask which one. None in upkeep means stop and run create instead.

## Start from the mode

In create mode, run the next four sections in order (choose the target, let the question choose the tool, write the skill, prove it can fail) and then go straight to "What you hand back". In upkeep mode, skip those four sections, run "Bring it back in line after other changes", and then go to "What you hand back". Create ends with one verified property, a rerunnable skill, and a handoff that states scope and gaps. Upkeep ends with one outcome per check, stated plainly: in sync when no change since the last sync alters what the check describes and the check passes; updated when the code changed, the verification now describes the new code, and the check passes; bug when the verification describes the current code and the code breaks the property; blocked when the check could not be brought back in line or could not run, with the exact why. One check can be both updated and bug.

This step is done when one mode (create, or upkeep on one named project skill) is selected.

## Choose the target from the code

Start from a user named area or bug when one is given. Otherwise survey the repo and pick the strongest promise where a break harms users and tests rarely reach the case, such as step ordering, retries, state machines, parsers, concurrency, or unsafe and numeric edge code. Rank by harm times test gap and take the top one. State the property in one plain sentence and the harm in one plain sentence, both in the code terms a reviewer can open.

This step is done when one property, its harm, and its target files are recorded.

## Let the question choose the tool

Bad event order suits a model checker over a small model of the design. Code behavior for every input, such as memory safety, overflow, or a data structure shape, suits a verifier that runs on the code. When no verifier runs on this language, test the real code with generated inputs, never a hand model of a function. A property that must hold at every size, where a bound is not enough, needs a proof. Prefer a tool the repo developers can install and run, and record the tool plus its version plus why it fits the question.

This step is done when the tool, its version, the scope, and the bounds and assumptions are written down before any model text exists.

## Write a skill the next agent can run cold

Write the project skill with frontmatter that names the area and when to use it, using the repo real commands, paths, and nouns with no placeholders. The body holds the property and the harm as plain sentences, the coverage record listing each file and function each check covers, the sync commit where the verification last matched the code, the exact rerun command with the pinned tool version, the bounds and assumptions beside each claim, how to tell a real bug from a modeling error by replaying steps against the real code, and the update rule that moves the sync commit forward only after confirming the verification describes the new commit. Keep one indivisible code step as one verification step with names from this repo. Keep each check cheap enough to run on every relevant change: one command and a short run the next agent will actually use.

This step is done when the next agent can tell whether a change touches covered code, run the check, tell a modeling error from a real bug, and update the sync record.

## Prove it can fail before handoff

Follow the generated skill once on a scratch change that breaks the property in a clean scratch copy or temporary worktree of the real code (never mutate dirty product files). It must catch the break. Then remove the scratch copy or drop only that scratch change and confirm the check returns to its prior state on the clean working tree. A skill that was never run is a draft. Never weaken the property or the model to make it pass. When the current code already breaks the property, report it with the counterexample told as steps in the code words. Do not change product code to quiet the check.

This step is done when a fail on a broken variant was observed and the clean tree state is confirmed.

## Bring it back in line after other changes

Upkeep covers the changes that skipped the skill: merges, edits made without it, and accumulated change. Never shape an update by what makes the check pass.

Run each check once before changing anything and record the result. A pass means the old description still holds, not that the code is correct. A failure can be verification change or a bug; do not decide which yet. Read every change to covered files from the sync commit to the current commit with its messages. Track code that moved: a renamed, split, or relocated covered function is still covered, as is new code that writes the same guarded state. Judge each change against the model or code, never against the message alone: no effect such as formatting or paths outside the description; description stale when a step split or merged, a branch was added or removed, a check moved, a new path reaches guarded state, or a value range changed; promise changed on purpose only with evidence in a doc comment, test, changelog, or commit message, in which case the property may change with old plus new wording recorded; promise possibly broken when no such evidence exists, in which case a later failure is a bug candidate. Update from the code before rerunning. Keep bounds unless the change makes them wrong; a reduced bound is reported as such.

Rerun and judge each result. A pass must still show it can fail: break the new code in a clean scratch copy or temporary worktree the way the property guards against, confirm the check catches it, then remove the scratch copy or drop only that break. A fail is replayed step by step against the real code: a step that cannot happen in the code means the verification is wrong, so fix the verification and say what was wrong; steps that can all happen mean a bug, so name the introducing commit, tell the counterexample in the code words, state the harm in one sentence, and place a cheap repro under skills/verify-<property>/ when one exists without editing product code. Then update the skill coverage, commands, bounds, assumptions, and sync commit to the commit checked. Leave the sync commit unmoved for blocked checks and say so. Follow the skill once as the next agent would so its steps still run.

This step is done when every check has an outcome, the sync record is current or explicitly blocked, and the report says which failures were verification change and which were code bugs. A check that passed before the update and fails after means the old pass was on a stale description; say so.

## What you hand back

The artifact paths, the property and harm, the tool with version and reason, the bounds and what is left out, the break used to show the check can fail, per check outcomes with commits read and verification changes with reasons, each bug with steps, harm, and introducing commit, and the coverage that remains open.
