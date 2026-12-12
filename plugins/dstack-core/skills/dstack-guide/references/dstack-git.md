# DStack Git

Git workflows for commits, branches, GitHub pull requests, GitLab merge requests, review feedback, and issues. Install it with `claude plugin install dstack-git@dstack` in Claude Code or `codex plugin add dstack-git@dstack` in Codex; Claude Code invokes its skills as `/dstack-git:<slug>`. Read a skill's SKILL.md before you recommend it.

## Routes

- Pick the publish target first. A feature branch with a pull request: core `/skill:commit-push-pr`. The checked-out branch with no pull request (including the default branch when named): `/skill:commit-push-current` (user only). One issue or pull request per logical change: `/skill:atomic-issues-prs` (user only).
- Watching, feedback, and conflicts: `/skill:watch-and-repair-pr` watches one open PR or MR on its own branch (iteratively or in `continuous` mode, carrying a standing review grant for comments, PR CIs, and conflicts), while core `/skill:autowatch` handles end-to-end requests, repo-wide open PRs, and Main CI (1:1 `ci-fix/` PRs). For one pass over PR/MR threads, comments, review bodies, or URLs, use core `/skill:resolve-pr-comments`; for local feedback, audit-tool batches, or mode-driven PR/MR triage (`summary`, `interactive`, `autonomous`), use core `/skill:resolve` (both support single targets or `parallel:open` / `parallel:merged` via core `/skill:grill-core`). Use core `/skill:review-fix-loop` to repeat rounds until green, core `/skill:ci-fix` for red CI only, and core `/skill:resolve-merge-conflicts` for stopped git merge, rebase, cherry-pick, or stash-pop conflicts.
- Local branches and checkouts: `/skill:worktree` for an isolated worktree, `/skill:git-branchless` (user only) for stacks and fixups, `/skill:git-cleanup` (user only) for stale branches and worktrees.
- Issues: `/skill:propose-issue` (user only) files one, `/skill:triage` (user only) moves incoming issues and pull requests through states.
- The author's pull request lane: `/skill:atomic-issues-prs`, core `/skill:commit-push-pr`, core `/skill:resolve-pr-comments`, core `/skill:resolve-merge-conflicts`, `/skill:gate-and-merge`, then `/skill:post-merge-cleanup`, with core `/skill:ci-fix` whenever checks go red.
