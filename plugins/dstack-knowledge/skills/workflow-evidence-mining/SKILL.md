---
name: workflow-evidence-mining
description: 'Use when mining authorized chat or workflow history for repeated processes (mode: replay-verified) or workflow preferences (mode: preferences). Produces a report in chat with no source or remote changes.'
disable-model-invocation: true
---

# Mining workflows and preferences from history

Turn authorized workflow or chat history into a verified workflow or preference profile in chat only. Read only history the user authorizes, and perform zero file, VCS, credential, paid, published, deployed, or remote mutation.

Choose the mode from the request:

- `mode: replay-verified` (default): extract a process that succeeded independently at least three times, test it for contradictions, and replay it on a fresh instance.
- `mode: preferences`: mine recent authorized chat sessions for recurring workflow preferences and propose named workflow artifacts where evidence is strong.

## Mining replay-verified workflows (`mode: replay-verified`)

Pin and record two bounds before extraction begins: the authorized workflow-history corpus and the pass cap (maximum extraction-replay cycles before declaring insufficient evidence).

Work candidates in order:

1. Hunt the authorized history for repeated processes with at least three independent high-confidence success instances, listing each candidate with its supporting instances.
2. Extract each candidate's recurring steps, inputs, outputs, decision points, and stop conditions.
3. Search the corpus for instances contradicting any step or decision point; reconcile revisions where coherent, or kill the candidate on structural contradiction.
4. Replay each survivor on a fresh instance from the corpus and confirm it reproduces the success path; failed replay kills the workflow.

Stop classes: `contradicted` (irreconcilable contradiction), `insufficient` (fewer than three independent high-confidence successes), `blocked` (pass cap reached before any survivor), or `extracted` (survived three successes plus fresh replay).

Hand back the mined workflow (steps, inputs, outputs, decision points, stop conditions), supporting instances, contradiction-test results, replay result, and terminal classification.

## Mining workflow preferences from chats (`mode: preferences`)

Require a readable chat history source or path, plus optional filters (time window, topic filter, named agent or session identifier). If no readable chat source exists, report the exact error and stop without proceeding.

1. Enumerate chat sessions matching the scope and extract recurring intent patterns, explicit preference statements, tool-use frequencies, and rejected suggestions. If none turn up, report zero preferences found and never fabricate patterns.
2. Classify every extracted signal into `Automation`, `Prompting`, `Tooling`, `Routing`, or `Escalation`, then synthesize a preference profile flagging low-confidence signals and excluding uncorroborated single-instance claims. List explicit gaps if synthesis is partial.
3. For high-confidence preferences only, propose named workflow artifacts specifying `trigger`, `inputs`, `steps`, and `done criterion`; omit proposals when evidence is weak rather than inventing them.

Hand back in order: extracted preference signals with source citations, synthesized preference profile with confidence ratings, and proposed workflow artifacts (when supported).
