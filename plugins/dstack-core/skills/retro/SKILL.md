---
name: retro
description: 'Use when a finished session, period, milestone, or cycle needs an evidence-backed look-back, or an existing system needs its unexplained rationale recovered. Not for saving learnings into docs: use compound.'
---

# Look back with evidence

A retro explains finished work: what helped, what hurt, and what to keep. It never saves learnings itself. Findings that deserve to live on become pointers to compound, which owns capture. It never writes docs/solutions/, CONCEPTS.md, or rationale topic files.

This skill is read-only, except for one file write and only when the user explicitly asks for a file report. No version control, credential, paid, published, deployed, or remote mutation follows from running it. If the user wants the report as a file, write it to the path they name. When they ask for a file but name no path, use `reports/retro-<mode>-<slug>.md`. The file format follows the request: markdown by default, and HTML when the request asks for HTML, carrying the same content as the chat report; an HTML file without a named path goes to `reports/retro-<mode>-<slug>.html`. Otherwise the report stays in chat.

## Run one mode at a time

Pick exactly one mode from the request and stay inside it. A request that names no mode gets one clarifying question covering the five modes and what each needs, not five reports. One request needs no question: a request to check, evaluate, or review how skills behaved in a session (a skill check) is environment mode.

| Mode | What it examines | What you need before starting |
|---|---|---|
| environment | A finished session, for agent-environment friction | The session transcript or state record, with observable agent-environment interaction in it |
| engineering | A named period, from repository and tracker telemetry | The period resolved to an explicit start and end date |
| learning | A milestone, from progress evidence | The milestone definition and at least one progress artifact such as exercises, notes, project artifacts, or session records |
| next-cycle | A finished cycle, distilled into lessons, anti-patterns, gates, and a decision | The cycle objective and the final artifact |
| rationale | An existing system, for unexplained why knowledge | The target path and a fixed pass scope: the whole system or one named subsystem, never widened mid-pass |

How each mode gathers evidence, which sources outrank which, and how findings are prioritized lives in `references/mode-evidence.md`. Follow it for the routed mode and ignore the other four.

## Gather only what the mode needs

Do not start gathering until the mode and its required scope are settled. Missing required scope stops the run before any finding is drafted, and nothing is written. Confirm you are read-only unless a file report was requested.

Cite every source you consult and record every unavailable source as a gap with its reason. Never infer an environment, invent telemetry, or treat code as proof of motive.

The shared evidence rules apply to every mode. Each finding carries a source, a standing, and a severity.

| Standing | Meaning |
|---|---|
| confirmed | The evidence states it |
| inferred | Reasonably derived and labeled as such |
| unverified | No traceable support; downgraded priority and lives under Gaps |

| Severity | Meaning |
|---|---|
| high | Blocks progress or understanding of critical behavior |
| medium | Degrades efficiency or correctness |
| low | Minor friction |

Rank by severity first, evidence strength second. Merge duplicates instead of listing near copies. Findings with no traceable evidence are dropped, or kept under Gaps as unverified. No numeric scores or invented metrics.

## Turn specifics into patterns before recommending

Cluster individual complaints and incidents upward into the shared pattern. The pattern becomes the finding and the specifics stay as evidence. A recommendation that fixes only the reported case is rework waiting to happen, so escalate it to the class or drop it. Each surviving recommendation names the concrete change, the cost or friction it removes, and the evidence behind it, ordered by severity then evidence strength.

Build the routed mode's verdict from those pattern findings using the mode-specific evidence sources, search and trust rules, and verdict requirements in `references/mode-evidence.md`.

Emit the report in chat following `templates/retro-report.md`, keeping only the routed mode's section and deleting the other four. Write the file only when asked; any file write matches the chat report. A fresh reader should be able to tell what to preserve, discard, and check first without reading the source session. Every finding cites traceable evidence with an honest standing, recommendations are ranked, and unavailable sources and unverified items appear as gaps, never filled by invention.

## Stop honestly when the run cannot proceed

Missing required scope stops the run before gathering, with what is missing stated. An unavailable source becomes a named gap; continue on what is evidenced and never fabricate activity, issues, or rationale. Ambiguous or conflicting evidence marks the finding unverified or records both sides. Ask for the specific missing fact, never a generic explanation, and "nobody remembers" is a complete answer. Scope widening mid-run stops the run: report the widening and recommend a separate retro for the added scope. A guessed entry discovered late is demoted to unverified and the report corrected before finishing. Rollback, if a file was written, is deleting that file; nothing else was mutated.

## Boundaries

Retro is the sole retrospective entry point, with no aliases and no cycle execution; cycle build and versioning stay with the work owners. Compound owns capture jobs, including solution-doc refresh and rationale topic-file capture; retro recommends capture pointers and never writes those surfaces.

## What you hand back

A report with the scope, sources consulted, sources unavailable, the routed mode's required sections, ranked recommendations, explicit gaps, and capture pointers naming the owning skill per pointer. File form goes to the user named path, or to `reports/retro-<mode>-<slug>.md` when a file was asked for without a path, with the `.html` extension instead when the request asks for HTML.

## Reach for more only when

| File | Load when |
|---|---|
| `references/mode-evidence.md` | Gathering evidence or building the verdict for the single routed mode (`environment`, `engineering`, `learning`, `next-cycle`, or `rationale`) |
| `templates/retro-report.md` | Formatting the final report for the routed mode |
