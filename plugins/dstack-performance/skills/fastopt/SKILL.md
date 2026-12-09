---
name: fastopt
description: 'Use when a suspected hot path or named code region needs read-only optimization hypotheses, benchmark designs, and complexity-neutral cold simplifications without waiting for benchmarks or changing code. Not for a single measured fix: use optimize. Not for measured-floor campaigns: use optimize-extremely.'
---

# Fastopt

Your job is to turn suspected hot paths or a named code region into labeled optimization hypotheses, falsifiable benchmark designs, and (when analyzing hot and cold paths together) complexity-neutral cold simplifications while refusing complexity theater. This skill is read-only: no file, VCS, credential, paid, published, deployed, or remote change. Everything leaves as chat output, and you make no speed claim. A single measured fix belongs to `optimize`, and a full measured campaign belongs to `optimize-extremely`; naming a peer never runs it. A path that stays blocked is reported as blocked with its reason, never reshaped into success.

## Name and bound the paths

Work only on the suspected paths, file, function, call site, or named code region the user supplies, plus the workload or input shape that makes a path potentially hot. Do not widen to unrelated code or drift into a repository-wide survey. Prior measurements, profiling traces, or environment constraints are welcome when offered; absent measurements mean unmeasured, never evidence of slowness. If the target path or region is missing or ambiguous, ask the user to name it and stop rather than guess or analyze from memory.

## Read each path before theorizing

Read the source and surrounding call graph read-only, and record the call frequency, loop depth, allocation density, branches, and I/O or syscall blocking that plausibly dominate cost. Every named path gets read and its cost-plausible elements recorded before any hypothesis is written. If a path in a hot-and-cold region sweep cannot be classified from available evidence, label it unclassified and exclude it from simplification proposals.

## Label every cost a hypothesis, never a finding

Each hot-path observation carries its assumed workload, its assumed dominant operation, its basis, and its assumed magnitude rank, with no speed claim attached. Anything unmeasured is marked unmeasured; do not infer slowness from absence of data.

## Design the benchmark that could settle it

Every hypothesis gets a benchmark design naming the metric, baseline (explicitly unmeasured when absent, never invented), variant, workload generator, warm-up, repetition count, noise controls, and falsification condition under which the hypothesis is rejected. Keep any implied change scoped to the named path; do not propose edits outside it or assume a fix is correct. If a hypothesis cannot be tested without mutating code, state the minimal mutation that would unblock measurement and the reason it blocks, then stop before performing it.

## Propose only complexity-neutral cold simplifications

When evaluating cold paths in a named region, accept a cold candidate only if the change adds no new abstraction, wrapper, configuration flag, caching layer, or indirection: the result must be no more complex than the original. For example, removing a redundant intermediate collection qualifies when removal preserves behavior, reduces allocations, and adds no branch, wrapper, cache, flag, or indirection. State each accepted candidate's specific simplification and why it adds no complexity; treat it as a proposal only, with no edit and no measured-savings claim.

Refuse complexity theater: reject any proposed optimization that introduces a new abstraction, wrapper, flag, caching layer, or indirection whose complexity cost exceeds the gain it claims, recording both the complexity cost and the claimed gain as refused rather than valid.

## What you hand back

A chat report with, per suspected hot path, one labeled hypothesis (workload, dominant operation, basis, magnitude rank, no speed claim) and one benchmark design (metric, baseline status, variant, workload generator, warm-up, repetitions, noise controls, falsification condition); plus, when cold-path analysis applies, complexity-neutral cold simplification proposals, explicit complexity-theater refusals (cost and claimed gain), and unclassified paths marked excluded. Blocked paths are reported as blocked with the reason. No mutation, no speed claim.
