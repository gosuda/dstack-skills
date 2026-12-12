# Bash concurrency
Grounded on 2026-12-12.

Bash has no threads. Concurrency means pipelines, background jobs, process substitution, and coprocesses, all as separate processes with no shared variables. Findings below were reproduced on bash 5.3.

| Hazard | Unsafe form | Safe form | Detector |
|---|---|---|---|
| Pipeline stages cannot return variables | Setting a variable inside `cmd \| while read` and reading it after | Restructure around process substitution or redirection: `while read -r l; do ...; done < <(cmd)` | reproduced on bash 5.3 on 2026-12-12 |
| Lost job status | `job & wait` returns zero even when the job failed | Wait on the pid: `job & pid=$!; wait "$pid"` | reproduced on bash 5.3 on 2026-12-12 |
| Unbounded parallel jobs | Starting N background jobs and one `wait` | Bound the fan-out with a counter, calling `wait -n` before each start once the limit is reached, then drain the rest after the loop | <https://tiswww.case.edu/php/chet/bash/NEWS> |
| Wrong stage blamed for a pipeline failure | Reading `$?` after a pipeline, which reports only the last stage | Read `${PIPESTATUS[@]}` immediately, or set `pipefail` so the pipeline reports the rightmost nonzero status | <https://tiswww.case.edu/php/chet/bash/bashref.html> |

Each pipeline stage runs in a subshell: assignments and `cd` inside it vanish when the stage ends.

```bash
x=0
echo hi | { read -r got; x=1; }
echo "got=[$got] x=$x"   # got=[] x=0
```

Bounded parallelism keeps at most four jobs running and surfaces the first failure.

```bash
active=0
for f in *.log; do
    process "$f" &
    active=$((active + 1))
    if ((active >= 4)); then
        wait -n || exit 1
        active=$((active - 1))
    fi
done
while ((active > 0)); do
    wait -n || exit 1
    active=$((active - 1))
done
```

## Sources

- Pipeline subshell variable loss and `wait` pid semantics: reproduced on bash 5.3 on 2026-12-12
- `wait -n` returning terminated jobs and process substitutions: <https://tiswww.case.edu/php/chet/bash/NEWS>
- `PIPESTATUS`, `pipefail` (rightmost nonzero status), and `wait -n`: <https://tiswww.case.edu/php/chet/bash/bashref.html>
