# Mode evidence

Apply the shared evidence rules in `SKILL.md`, then follow the routed mode below.

## environment

- Required: the session transcript or host-specific session store record, inspected directly when diagnosing observable agent-environment friction without inventing telemetry.
- Optional: environment context, used only if supplied. Never infer it.
- Friction types: tool-failure, slow-retry, missing-context, state-loss, navigation-overhead, unclear-feedback.
- The ranked friction candidates are the verdict; no separate breakdown is needed. A verdict is a judgment with evidence, never a score.
- No artifact supplied: report "No session artifact supplied." and stop.
- No friction observed: report "No environment friction detected." with zero candidates. Do not fabricate candidates.
- Skill check: add one skill verdict row per skill the session invoked (runs, keep, fix, or unclear, evidence). Count runs from skill invocations in the transcript, never from the agent's own report.

## engineering

- Required: the period, resolved to explicit start and end dates. No period means no gathering and no file.
- Primary sources: the local repository for commits, pull requests, and CI runs; connected trackers for issues and tickets; repository review logs over tracker-exported review data. A secondary source covering the same activity is cited as corroboration only.
- Breakdowns per team or contributor: commit count, PR count, review participation, issue resolution, CI pass or fail rate, plus reverted commits and 48-hour follow-up fix clusters as rework hotspots, each with its source attribution.
- Habits carry evidence citations; inferences are labeled as inferences.
- Every unreachable source is a named gap with its reason, and every finding it would have supported stays unevidenced.

## learning

- Required: the milestone definition and at least one progress artifact (exercises, notes, project artifacts, session records). Absent or thin evidence stops the run with the gap named.
- Classify each milestone criterion as met, partially met, or unmet, citing the artifact behind the call.
- Gaps state expected versus observed. Strategies and resources are judged effective or not only on the supplied evidence.
- Adjustments say what to continue, change, drop, and add, each with its motivating evidence; if no existing plan exists, build the first one from the milestone and evidence alone.
- The next milestone is specific and measurable with explicit success criteria.
- Conflicting evidence surfaces both readings and asks for the specific clarification. Scope beyond the milestone stops with a recommendation for a separate retro.

## next-cycle

- Required: the cycle objective and the final artifact. Either missing stops the run as blocked.
- Optional, cited when present: QA output, user complaints, screenshots, transcripts, diffs, planning notes.
- Separate working assets (contracts, schemas, tests, services, vocabulary, examples that earned reuse) from misleading progress (scaffolds, panels, abstractions that only looked productive). Failed paths are recorded in the report as negative corpus, not deleted.
- Escalate specifics to the pattern class before writing the lesson; specifics stay as evidence. A lesson that fixes one reported case is reworked or dropped.
- Each anti-pattern names a concrete failure mode and the gate that catches it. Repeated or high-impact failures get hard gates, not advice.
- Vague direction becomes architecture vocabulary a fresh reader can use.
- Ends with an explicit keep, iterate, or restart decision; a restart carries the lessons and leaves the failed code behind.
- Provenance stays in the memo. Shipped artifacts must not describe their development history.
