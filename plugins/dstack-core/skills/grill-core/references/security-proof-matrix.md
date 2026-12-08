# Security repair proof matrix

Load this when the repair addresses an authorization condition, an untrusted-input boundary, a cryptographic property, or a security regression.

Add this 7-row proof matrix to the repair report:

| Kind | Required observation |
|---|---|
| `control` | A benign harness reaches the changed component and succeeds on baseline and repaired states. |
| `exploit` | The original security assertion fails on the vulnerable baseline and succeeds after repair. |
| `variant` | An independent root-cause variant fails on the vulnerable baseline and succeeds after repair. |
| `behavior` | Unaffected deterministic behavior remains byte-identical or contract-identical. |
| `regression` | The targeted non-security regression check succeeds on both states. |
| `security` | An adjacent security check succeeds on both states. |
| `suite` | The applicable repository suite, sanitizer, or deterministic fuzz or property run succeeds after repair. |

## Execution protocol

1. Pin the baseline and repaired states.
2. Run each exploit and variant harness against both states with identical assertions and no revision labels or forwarded credentials.
3. Print and flush `FIX_PROOF_REACHED` immediately before the assertion on both states. An unmarked failure is setup or reachability evidence, not vulnerability reproduction.
4. Run `control` before interpreting dependent rows.
5. Omitted rows need an explicit reason; missing evidence is not a pass.
6. Label every row `source`, `build`, or `runtime`, and never report source or build evidence as runtime proof.
7. Classify the result `proved`, `proved-with-gaps`, `needs-repair`, `regression`, or `blocked`. The last four are not completion. A revised patch requires fresh pinned evidence while preserving the earlier result.
