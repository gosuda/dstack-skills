---
name: why
description: 'Use when the user asks why code, a design choice, a data-backed threshold, or a regression works a certain way and wants cited decisions and tradeoffs from commits, pull requests, issues, and design records. Not for tracing current runtime control flow or changing files.'
---

# Why a decision exists

Answer from the historical record, not by guessing from current code alone. Trace the commits, pull requests, issues, design records, and postmortems that introduced the target and each later change, cite what the authors actually wrote, mark your own inferences explicitly, and state what the record leaves unanswered.

This skill is read-only. It makes no file, VCS, credential, paid, published, deployed, or remote mutations. Local repository history inspection and read-only lookups against existing pull requests, issues, or project documents are the only actions. Wait for explicit approval before any remote mutation, remote fetch or unshallow, or any visible or irreversible act.

## Pin down the target

Confirm the specific file, symbol, configuration key, threshold, or behavior the user asked about.

- If the name matches more than one candidate, ask once which one they mean and wait. Do not trace several candidates at once.
- If the target does not exist in the repository or its history, stop and report `no-evidence`, naming exactly what you searched.

This step is done when one unambiguous target in the repository or its history is confirmed, or the run stops with `no-evidence`.

## Trace the historical record

Gather the full decision trail before synthesizing:

1. Find the commit that introduced the target and every later commit that changed its behavior, value, or contract (`git log -S`, `git log -G`, `git log -L`, `git log --follow`, `git blame`, and merge commits).
2. Read full commit messages, linked pull request or merge request descriptions and review discussions, referenced issues, ADRs, RFCs, postmortems, benchmarks, and changelogs. Use read-only hosting CLI commands (`gh` or `glab`) when the local commit message references a PR or issue and network access is available.
3. Follow the timeline in order so you capture both the original rationale and any later reversal, narrowing, or workaround.

This step is done when the introducing commit, every subsequent change to the target, and every reachable linked record are collected in chronological order, or the exact boundary where the trail stops is recorded.

## Separate record, inference, and silence

Keep three categories distinct in the answer:

- Cited record: what the authors actually wrote, anchored to concrete identifiers (commit SHA, PR or issue number, document path, or date), naming the decision, tradeoffs, and any data or incident behind it.
- Inferences: conclusions you draw from a diff, surrounding code, or timing when the authors did not state the reason directly. Label every such claim explicitly as an inference.
- Unanswered by the record: questions the trail does not settle, such as a squash commit with an empty body, an unrecorded threshold choice, or an inaccessible external ticket. State the gap plainly instead of reconstructing a plausible story.

This step is done when every claim is placed into cited record with concrete identifiers, labeled inference, or unanswered gaps.

## When the trail runs out

If the repository is a shallow clone, the target arrived in a single squashed import with no rationale, or linked discussions cannot be reached, report whatever citations you verified, name the exact boundary where the trail stopped, and close with `inconclusive`.

## What you hand back

A chat report in chronological order covering the introducing decision, each subsequent turning point, cited tradeoffs and evidence, labeled inferences, and explicit gaps in the record. Close with `done`, `no-evidence`, or `inconclusive`.
