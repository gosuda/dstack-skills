---
name: todos
description: 'Use when a message contains `TODO ADD: <requirement>`, tasks are too vague, read as headings, or need to be sophisticated, or the user asks to update todos, resync the task list, say what to do next, or reconcile plan-and-tree drift. Modes: add (on `TODO ADD:`), enhance, and update. Not for executing implementation work or marking todos complete without proof.'
---

# Todos

Manage requirements and task lists in three modes: `add` records a single `TODO ADD:` requirement in both the native todo tracker and one durable requirement source; `enhance` turns a coarse task list into atomic, dependency-ordered, verifiable tasks inside the session; `update` reconciles a task list with codebase proof and names the single next action. None of these modes executes implementation work, retitles unrelated todos, or mutates remote state.

## Choose the mode and write boundary

| Mode | Trigger | Write boundary |
|---|---|---|
| `add` | Message contains `TODO ADD: <requirement>` (or explicit `add` mode) | Local reversible write to one native todo (`op: append`) and one durable source (owning plan/spec or `.outline/requirements/todo-add.md`); rollback via version control or undo; never executes the requirement |
| `enhance` | Tasks are vague, read as headings, or user asks to sophisticate the todos | Session-only; zero file, VCS, or remote writes; writes only through a live todo tracker with `op: init` (or replies in chat leaving the tracker unchanged) |
| `update` | User asks to update todos, resync the task list, say what to do next, or plan and tree drifted | Local reversible writes through the todo tool only (`op: init` when replacing); rollback via undo; zero file edits, VCS changes, remote mutation, or implementation |

When a request does not distinguish `add`, `enhance`, or `update`, ask which mode applies before changing anything.

## Mode: add

Use the current durable plan or specification as the single requirement source when one clearly owns the work. If none exists, create or update `.outline/requirements/todo-add.md`. Never scatter the requirement across multiple documents. The durable source and the native todo must contain the same requirement in the same turn. If invoked for `add` without a `TODO ADD:` prefix or with an empty requirement, return `Refused` (write nothing and name the rule).

Follow this strict 8-step order, because the recovery rule depends on it:

1. Parse the text after the first `TODO ADD:` as one requirement. Reject an empty requirement.
2. Compare it semantically with the current durable source and the native todo list.
3. If it is already present in both, return `Duplicate: no change` and stop.
4. If it conflicts with an existing requirement, write nothing. Ask one question that presents the two incompatible forms and wait.
5. Assign the todo phase by the work's owning module or domain, not by wording or chronology.
6. Append the native todo first, with a backlink or stable reference to the requirement source. Call the todo tool with `op: append`, `phase` set to the phase name, and `items` holding the single requirement.
7. Update the durable requirement source with the same normalized requirement and the native todo identifier.
8. Verify both sides resolve to the same text and ownership.

Refusals that hold for the whole `add` flow: no empty requirement, no durable-source write when native todo creation failed, no silent removal of a retained todo on partial failure, and no write while a conflict is unresolved.

If native todo creation fails, do not touch the durable source. If the durable-source write fails after native todo creation, retain the native todo, mark it `requirement-source-write-failed`, and warn with the exact failed path and the recovery action. Do not claim success. Never silently remove the retained todo.

Return `Added`, `Duplicate`, `Conflict`, `Partial failure`, or `Refused`, plus the requirement-source path and native todo identifier when they exist. `Refused` covers a message without `TODO ADD:` and an empty requirement; it writes nothing and names the rule. Adding a requirement records it and never executes it.

## Mode: enhance

The full current task list must be present in context; without it, stop and say a task list is required. Nothing leaves this session as a file, version control, or remote change.

Classify each item into exactly one diagnosis bucket:

| Bucket | Meaning |
|---|---|
| `atomic` | One behavior, executable as written |
| `compound` | Hides two or more separable pieces of work |
| `vague` | Names an area, not a change |
| `unordered` | Correct, but placed where its dependencies are unmet |
| `unverifiable` | Executable, but nobody can tell when it is done |

Split, order, then pin the finish line:

1. Split every `compound` item into `atomic` tasks. A task is atomic when it names one behavior and can be executed without a further design decision. Length is not the test: a one-line task that still forces a choice between two approaches is `compound`. Stop when no task hides more than one decision.
2. Draw the real dependency edges. B depends on A only when B cannot function without the output of A, not merely because A feels earlier. Mark genuinely independent tasks as parallel. Introduce a phase only where a real barrier exists, never to make the list look organized.
3. Give every task one observable acceptance test: a command, an output, or a state someone can check. Stop when zero items remain `vague` or `unverifiable` and every task carries exactly one criterion.

If the list is empty, the finish condition holds vacuously; report that. If any task remains unclassified, `unverifiable`, or `compound` after one pass, do not claim success: report the remaining items by class, discard the rewritten list, and present the diagnostic with the original list unchanged.

When all items converge and a live todo tracker holds the list, write the rewritten list back through the todo tool with `op: init` and a list whose entries each carry `phase` and `items`. Otherwise present the rewritten list in the reply and report that the tracker was left unchanged.

## Mode: update

Gather the three sources first: the current task list and the codebase state (file reads plus test or command output) are required; conversation context about design decisions is the optional third source for spotting overtaken items. Never mark an item complete without proof: test output, a command result, or a `path:line` reference. Someone saying an item is done is the claim under test, not proof. If codebase state cannot be fully determined, return a partial result with explicit gaps rather than pretending the list is clean.

Classify each existing item into exactly one of five states:

| State | Meaning |
|---|---|
| `landed` | Done, with proof |
| `still-open` | Unchanged, still required |
| `overtaken` | A design change made it unnecessary |
| `blocked` | Cannot proceed until something external clears |
| `newly-discovered` | Not on the list, found during the work |

Classify, prove, and write back in order:

1. Read the current task list.
2. Inspect the codebase: read changed files, run targeted tests or commands, and check `path:line` references to determine what actually landed for every item.
3. Read conversation context for design changes that may have overtaken items.
4. Assign each item its single state from the table above (`landed`, `still-open`, `overtaken`, `blocked`, or `newly-discovered`).
5. Keep every `landed` claim attached to its proof (the test, command output, or `path:line`). An unproven completion stays `still-open`; record the proof gap in the report.
6. Write the reconciled list back through the todo tool. If the tool replaces rather than patches the list, capture item identity, text, completion, and in-progress state before replacement and preserve those states in the reconciled list. Restore state using the tool's current identifiers or matching contract, not stale display text or assumed ordering. Retagging does not reopen completed work. When the tool replaces the list, write it with `op: init` and a list whose entries each carry `phase` and `items`.
7. Drop each `overtaken` item with a one-line reason recorded in the report, never silently.
8. Name exactly one next action: the first `still-open` item whose blockers are all clear, stated as a concrete action rather than a heading. When two items tie, pick the one that unblocks more of the remaining list. When every remaining item is blocked, name the one blocker that has to clear first, one answer rather than a list.
9. Emit the delta only: what changed classification, and why.

If the todo tool fails, do not fabricate a list state; report the error and leave the list unchanged. The delta report lists `Completed`, `Still open`, `Overtaken`, `Blocked`, and `New`; every `landed` item cites its proof, exactly one next action or one blocker is named, and zero stale items remain.
