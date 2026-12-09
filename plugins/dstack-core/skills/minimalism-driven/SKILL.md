---
name: minimalism-driven
description: 'Use when writing or restructuring code, before adding a helper, wrapper, config key, or dependency, asking for minimal or DRY code (code default), checking whether work exceeds the ask or is already done (read-only scope mode), or removing source comments by replacing them with clear code or reachable docs (comments mode). Not for performance tuning: use optimize.'
---

# Minimalism driven

Build the smallest code that fully satisfies the ask, stop scope growth before unnecessary work begins, and replace dependence on comments with clear code or reachable documentation. Every helper, wrapper, config key, branch, dependency, action, or comment must earn its place with a concrete reason, and broken structure gets replaced in clean form rather than patched around.

## Choosing the mode

An explicit mode argument always wins (`code`, `scope`, `comments`). Without one, choose from the request:

| What the request needs | Mode | Authority |
|---|---|---|
| Writing or restructuring code, weighing a helper, wrapper, config key, or dependency, or asking for minimal or DRY code | `code` (default) | Reversible local edits inside requested scope |
| Work threatens to grow past the ask, the task may already be done, or scoping the minimum work without executing yet | `scope` | Strictly read-only classification |
| Clearing source comments by replacing them with clear code or reachable documentation | `comments` | Reversible local edits on implementation; read-only findings on audit or plan |

Performance tuning is out of scope here: use `optimize`. Scope classification changes nothing and runs no build or repair: building behavior belongs to `tests-practices` and defect repair belongs to `grill-core`.

## Code minimalism: code

### Authority and inputs

Make reversible local edits inside the requested scope only, with no remote mutation. Each invocation is one run with no standing cadence; a recurring sweep needs a cadence request in that invocation. Rollback is version control or undo. Get human approval before removing a live or consumer-facing surface, discarding stored data or history, or taking any irreversible, remote, or paid action.

Your change replaces broken structure with its clean re-derived form: absorb special cases, delete the obsolete mechanism, and migrate every in-scope dependent in the same change. Adjacent improvements stay out of the change set; mention one separately only when it materially affects the requested work.

Start from the requested behavior, the local code surface to change, and any explicit constraints or acceptance criteria, using nearby implementations and call sites as evidence for reuse decisions. If missing input would force you to guess behavior, stop instead of inventing it.

### Working through code minimalism

1. Bound the requested behavior, the affected files, and the acceptance criteria before editing. The bound is set when all three are stated and nothing required remains unknown.
2. Search the affected code and its call sites for an existing implementation or convention that already satisfies the ask, and reuse it before creating a second form. Record the reuse-or-create decision and the candidates considered.
3. Try deletion first, then clean replacement of broken structure. Add new code only when neither can produce the required behavior. Replace broken structure in scope by default (absorb special cases, delete the obsolete mechanism, migrate every in-scope consumer in the same change), and patch around it only when replacement would exceed disclosed scope or need withheld approval. Leave contract-compliant structure alone.
4. Before keeping any helper, wrapper, config key, dependency, branch, or other new surface, state its concrete necessity in one sentence. Drop anything whose removal leaves the requested outcome unchanged.
5. Keep each retained addition sufficient, not merely short: use clear names, handle required error paths, and encode or state assumptions anywhere the code would otherwise permit a silent gap. Intent stays in the code itself, not in explanatory comments.
6. Verify with the narrowest available check that actually exercises the changed behavior (compilation alone proves nothing about behavior), then inspect the final change set. Work is done when every addition still has its concrete necessity, intent and failure behavior remain obvious, broken structure is replaced rather than worked around, every in-scope dependent resolves to the replacement, the check passes, and the resulting scope matches the ask.

### Stop conditions and handoff

- Required behavior or acceptance criteria unknowable from the request and local evidence: make no speculative edit and return `blocked: missing contract` with the exact missing fact.
- Neither deletion, reuse, nor modification can satisfy the ask without breaking required behavior: keep the smallest necessary addition and name the constraint forcing it, or return `blocked: necessity unproven` when that constraint cannot be established.
- Changed behavior fails its check: restore touched files to pre-edit contents or leave failing edits clearly identified as a partial result, and return `non-converged: verification failed` with the failed check and observed output.
- Completion needs unrelated files, remote mutation, credentials, publishing, deployment, or an unauthorized dependency: never do that work; return `blocked: scope expansion required` with the exact boundary.
- Approval withheld or work exceeds disclosed scope: stop further edits and return `blocked` naming the gated surface or extra path. Never cut on silence and never widen scope implicitly.

Never claim completion while a required check fails or evidence is missing. Hand back the completed local code change plus a concise report covering implemented behavior, changed files, concrete necessity for each new surface, verification run and outcome, and any adjacent blocked work.

## Minimum scope classification: scope

### Authority and inputs

Strictly read-only. Make no file, version control, credential, paid, published, deployed, or remote change of any kind. Work only from the request, existing evidence of current state, binding environmental limits or authoritative policies, and existing measurements. Do not run new checks or mutations under this read-only authority.

Where the request is ambiguous and inputs cannot resolve it, bind the smallest interpretation consistent with stated intent and record that choice openly without widening the contract. A later user message repeating the request with a wider target or broader scope replaces the contract: restate the outcome and minimum proof for the new target, then classify again.

### Paring the work down

1. Write the outcome and the minimum evidence that would prove it before admitting any work. The contract exists once both are stated in writing.
2. List only candidate actions that could close a stated outcome or proof gap. Admit nothing merely for being useful, conventional, safer, cleaner, or more thorough.
3. Run the delete test on each candidate: if deleting it leaves the outcome unmet or unproven, admit only its smallest reliable form; otherwise reject it. Every candidate ends with an admit-or-reject decision and its test result.
4. Admit a limit, threshold, retry, budget, abstraction, artifact, check, process, or follow-up only when its necessity comes from the request, environment, authoritative policy, or measured evidence. Every admitted action names its source.
5. Classify admitted and rejected candidates without executing anything or changing state. Never widen scope or invent evidence to cover a missing input.
6. Stop as soon as the admitted actions and minimum proof satisfy the contract, adding no speculative follow-up work.

### Failure rules and handoff

Reject any candidate with no necessity source and name the missing request, environmental limit, policy, or evidence. If available evidence cannot prove the contract, return `blocked` naming the exact unproven part and missing evidence, and run no new check under read-only authority. If a candidate slips in that fails the delete test, remove it and recompute the minimum set. A partial classification is acceptable only with unresolved items named, and succeeds only when outcome and proof were written first, every admitted action fails the delete test, and classification stops at the minimum sufficient set.

Hand back a scope decision ordered by the steps that produced it: outcome, minimum proof, admitted actions (each with the contract gap it closes and necessity source), rejected candidates (each with its delete-test result), and status `sufficient`, `already done`, or `blocked`.

## Comment removal: comments

Load `references/no-comments.md` whenever `comments` mode runs.

Work reversibly and locally across target files, callers, tests, and documentation needed to preserve contracts when implementing; emit findings and proposed edits without changing sources on audit-only or plan-only requests. Honor explicit user exclusions, leave generated or managed sources unedited, preserve legal notices, required tool directives, and public documentation contracts without an equivalent home, relocate meaning before deleting comments, keep only the narrow evidence floor (`SAFETY`, required public doc/module invariants, and load-bearing clause IDs, evidence rows, or measured facts), and re-inventory the final source with the same language-aware lexical method.

## Reach for more only when

| File | Load when |
|---|---|
| `references/no-comments.md` | Running `comments` mode to inventory, relocate, and remove source comments safely |
