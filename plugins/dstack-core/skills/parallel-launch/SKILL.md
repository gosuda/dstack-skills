---
name: parallel-launch
description: 'Use when work splits into independent sub-tasks or cross-domain research, or decomposes across phased waves (audits, migrations, research sweeps, or scale one context cannot hold), or the user says orchestrate, fan out, workflowz, workflow DAG, or orchestrate max. Not for durable scope ownership with per-scope review: use partition-scopes-to-subagents.'
---

# Parallel launch

Split independent concerns or large phased workflows across concurrent agents, run each wave with disjoint write ownership, and stitch the checked results into one verified outcome. Every write stays local and reversible inside the named local targets, with prior content or an exact undo recorded before mutation and zero remote, credential, publish, deploy, or irreversible work.

With fewer than two independent concerns, a quick lookup, or a single edit, work inline instead of splitting.

## 1. Check the dispatch gate and scout inline

Before starting any lane, verify the work does not identify, locate, or profile a private person through deanonymization, triangulation, family matching, pretexting, sockpuppet operations, person-to-person targeting timelines, or inferring a real person from a handle, avatar, topic, or filename (public availability is not permission; private person means anyone other than a public official or public figure acting in that role). Refuse any matching person-level lane, explain why, and offer a public-role or aggregate form instead; re-run this check on `continue`, `more`, or `orchestrate` follow-ups.

Gather the request, acceptance criteria, and any existing evidence ledger path. Scout inline until the full target list, diff scope, and call sites are named; never spawn workers while scouting.

This step is done when the dispatch gate clears and every independent concern or phased wave is listed.

## 2. Partition into disjoint batches and waves

A concern earns its own agent only when it shares no mutable target, shared type/API, migration, lockfile, snapshot, or environment singleton with any concurrent lane. Shared files (manifests, configs, indexes) stay with the parent orchestrator only. Place dependent work into ordered waves so later waves consume earlier evidence.

1. Record every batch's named local targets and capture prior content or an exact undo before any mutation.
2. Give every batch a shared context (`# Goal`, `# Constraints`, `# Contract`), a success-threshold circuit breaker, a liveness interval, and a cut rule.
3. Give each agent one self-contained brief (`# Target`, `# Change`, `# Acceptance`) with complete context, bounded writable paths, and a result file path under the repository (never relying on shared memory or pasted blobs). Workers skip repo-wide formatters, linters, and full suites; the parent runs the shared proof pass once after each wave.

Cap each concurrent wave at 3 to 5 lanes unless the request names a width or sets a standing session width (`orchestrate max`, `max width`, or `workflowz max` dispatches one worker per disjoint write scope up to the harness concurrent-agent limit until `normal width` or context compaction; announce active standing width once, keeping quick lookups inline).

This step is done when every path in the current wave has at most one writer and each brief is self-contained.

## 3. Dispatch, verify, and integrate

Detect the host fan-out primitive using `references/host-materialization.md` when running a multi-phase workflow DAG or `workflowz` run, then launch the wave concurrently and stay idle until every lane returns or is probed and cut at its liveness interval. A bare `continue`, `orchestrate`, or `orchestrate more` resumes from the evidence ledger and dispatches the next ready wave.

After each wave finishes, inspect the actual working tree (not only reported paths) for unauthorized edits or file collisions, reject and re-cut any lane that wrote outside its declared target set, keep evidence files from successful lanes even if the wave failed, and run the parent proof pass before starting the next phase.

For final integration, merge non-conflicting results, reconcile overlaps against the request (reporting trade-offs openly rather than picking silently), and have an independent reviewer check coverage, consistency, evidence support, specification compliance, and code quality against the original request and acceptance criteria.

## When something goes wrong

- Unsafe split, hidden dependency, or two workers touching one file: stop before dispatch or stop the wave and repartition serially, returning `blocked` with conflicting targets if unresolvable.
- Missing evidence at liveness interval: probe once; if the probe fails, retry once when scope is sound, or cut the lane, record the cut, and complete inline or return `blocked`.
- Batch falls below its success-threshold circuit breaker: stop the workflow and rediagnose instead of advancing phases.
- Coverage cap drops units: state what was dropped and why before acting on partial evidence.
- Conflicting results or failed review: never claim completion; return `non-converged` with failed criteria, usable partial results, and targeted follow-up.
- Unauthorized or partial mutation: stop dispatching, restore changed local targets from captured prior content or exact undo, and report restoration status.

## What you hand back

One reviewed composition (or per-phase workflow closure report) mapping each concern or phase to its result, contradictions resolved, proof pass outcome, and review passage. On failure, return usable partial results, `blocked` or `non-converged`, the exact gap or error, restoration status, and one targeted follow-up.

## Reach for more only when

| File | Load when |
|---|---|
| `references/host-materialization.md` | Running a phased workflow DAG or `workflowz` wave and selecting Claude Code, oh-my-pi, or generic subagent fan-out |
