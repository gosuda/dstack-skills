# DStack Performance

DStack workflows for measured performance: hardware kernels, profilers, byte budgets, and optimization proof. Install it with `claude plugin install dstack-performance@dstack` in Claude Code or `codex plugin add dstack-performance@dstack` in Codex; Claude Code invokes its skills as `/dstack-performance:<slug>`. Read a skill's SKILL.md before you recommend it.

## Routes

- One named path and one measured fix: `/skill:optimize`; a whole subsystem driven to a measured floor: `/skill:optimize-extremely`; shrinking a first screen's transfer bytes without visual or behavioral change: `/skill:first-load-byte-reduction` (user only).
- No benchmark yet: `/skill:fastopt` turns suspected hot paths into hypotheses and benchmark designs and proposes complexity-neutral cold cuts without changing code. Tools: `/skill:heaptrack`, `/skill:simd-intrinsics`, `/skill:cpu-kernel-authoring` (user only).
