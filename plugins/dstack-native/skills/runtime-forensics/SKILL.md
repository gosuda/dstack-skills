---
name: runtime-forensics
description: 'Use when a live or reproducible process misbehaves and the cause must be found from debugger, profiler, dump, logs, or process state. Not for repairing the fault once found: use grill-core.'
---

# Runtime forensics

Find why a running or reproducible process misbehaves by observing it with the smallest tool that shows the fault. The deliverable is a cited diagnosis, not a repair. Do not fix unless asked.

## Authority and scope

Work stays local and reversible. Capture artifacts under a temp dir and delete scratch on rollback. Never edit source to repair, never restart services, never touch remote hosts, and never attach to a process you do not own without explicit approval. Ask and wait for explicit approval before any remote act, any visible act such as restarting, signaling, or pausing a shared process, or any irreversible act such as deleting data or killing a production process. Attaching or tracing briefly pauses the target, so name that cost and get explicit approval before attaching to anything shared.

## 1. Bind the failing interval and select the tool

Record the symptom class, the target, and the failing interval before running anything. Target means binary and version, PID or core path, arguments, environment, and workload. Interval means the time window, input, or load where the fault shows, plus one passing comparison when one exists.

Select the smallest tool that can show the class:

| Symptom class | Tool to reach for |
|---|---|
| Spin or high CPU | CPU profiler on the failing workload |
| Growing memory or suspected leak | Heap recorder over the failing interval |
| Crash or abort | Debugger with the core or a live backtrace |
| Hang or deadlock | Debugger thread dump with lock owners |
| Wrong file, socket, or permission behavior | Syscall tracer filtered to the suspect class |
| Memory corruption or data race | Sanitizer instrumented rebuild run |

This step is done when symptom class, target, interval, and selected tool are recorded.

## 2. Capture the live signal

Reproduce or replay the interval under the selected tool and write the artifact to the temp dir. Record the exact command, environment, and workload beside the artifact path. Keep the workload identical between passing and failing runs. For large artifacts, summarize counts and top entries in place and keep the full path for drill down.

This step is done when one artifact exists that covers the failing interval with its command recorded.

## 3. Reduce the artifact to the responsible operation

Rank the artifact and follow the lead to one operation. For a CPU profile read the hot path by self time. For a heap artifact follow the retainer chain to the root that pins the growth. For a hang read thread states and lock owners to the cycle. For a syscall trace read the first failing call with its arguments, return value, and errno. Discard entries outside the failing interval. Name the function or symbol, the file and line when symbols allow, and the resource state behind it such as memory held, thread blocked, descriptor used, or lock waited on.

This step is done when one operation is named with artifact lines that place it inside the failing interval.

## 4. Prove the mechanism with a cheap probe

Confirm the operation causes the symptom with one reversible probe without editing product source. Use a conditional breakpoint hit count, a watchpoint on the suspect address, a dynamic tracepoint counter on the suspect call, or a second narrowed capture with the suspected input removed. Remove every probe after the run. Record the probe, its output, and whether it supports or refutes the operation. If the probe refutes the operation, return to step 3 for the next lead or stop as blocked and report what was ruled out.

This step is done when one probe supports the named operation (or no remaining lead fits and the run stops as blocked), its result is recorded, and all probes are removed.

## 5. Map the finding to source and hand back

Resolve the operation to file, symbol, and the line that allocates, schedules, blocks, or issues the call, using debug info or the matching source revision. Report the captured signal with command and artifact path, the reduced finding with artifact lines, the probe and its verdict, the source location, and any gap such as missing symbols or truncated capture. Name the repair owner when known, for example a defect fix or a performance change, without applying it.

This step is done when the report holds signal, finding, proof, location, and artifact paths, and no probe or scratch remains except the listed artifacts.

## When to stop instead

- Symptom does not reproduce under the tool: report the captures attempted and mutate nothing.
- Evidence fits two causes: report both with their lines and stop as blocked instead of guessing.
- Symbols are missing, permission is denied, or the tool is absent: report the blocker with its remedy and stop.
- A repair is required to proceed: stop and name it without applying it.
