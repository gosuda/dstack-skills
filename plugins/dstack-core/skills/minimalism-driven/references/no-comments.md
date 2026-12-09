# Comment removal protocol

Remove the dependence on comments, then remove the comments. Preserve the knowledge and behavior that still matter so nothing remains that the code or its documentation does not already carry. A comment describing a hidden decision moves into the module, its contract, its test, or its design record before the comment text goes.

## Target boundary and authority

Require the target files, directory, or code surface to be named before starting.

- Implementation requests authorize reversible local changes to target code and to callers, tests, and documentation needed to preserve contracts.
- Audit-only or plan-only requests authorize findings and proposed edits only, never source changes.
- Honor explicit user exclusions, leave generated or managed sources unedited (point at their authoring source instead), and make no publishing, credential, user-data deletion, or unapproved public compatibility changes.

## Covering the targets

Read the repository instructions and the relevant code, including surrounding control flow and consumers. Learn the languages, documentation conventions, and documentation consumers from the repository itself. Record unreadable files, generated sources, and uncertain spans as coverage gaps by name rather than treating them as silent exclusions. Coverage is complete when every target is accounted for or gapped by name.

## Counting every comment

Inventory comments with a language-aware method that keeps comment tokens and source spans intact. Because a bare syntax tree may silently drop comments, lexical analysis carries this step. Distinguish comments from strings, regular expressions, raw literals, template contents, and embedded languages by their lexical state; a text search may surface candidates but never decides what gets deleted.

Record each comment with its location, attached code, and purpose, including documentation comments and commented-out code. Treat docstrings and other runtime-visible documentation by their real language semantics (including introspection surfaces such as `__doc__`), not as disposable comment tokens. Where no reliable tool exists for a language, read its lexical forms by hand. Leave uncertain spans untouched and report the exact gap. Never run a naive strip. The inventory is complete when every real comment in reachable scope is recorded and every uncertain span is gapped.

## Keeping what the law and the tools require

Preserve license, copyright, attribution, and other required legal notices. Preserve directives consumed by compilers, interpreters, build tools, formatters, linters, coverage tools, documentation generators, and code generators, including placement-sensitive annotations and delimiters. Identify the consumer before judging any directive obsolete.

An ordinary explanation of a business rule is not automatically a legal notice; carry the rule itself into the implementation, its invariants, its tests, or its documentation. Never weaken or disable a lint, and never drop a proof or check, to hit a line-count or percentage goal. This step is complete when every legal and mechanical comment is identified with its consumer and excluded from removal.

## Moving meaning before deleting words

Read what each remaining comment compensates for, then take the smallest action that preserves it:

- Delete with no destination (record as no-information with a one-line justification) only comments carrying zero information beyond their attached code: empty comments, repeated punctuation or whitespace ornament, narration restating code token for token with no reason, constraint, history, or contract, and genuinely dead commented-out code holding no design knowledge worth keeping.
- Relocate every other removable comment before removing its source text: make intent visible through precise names, direct control flow, existing domain types, or a named constant, extracting a function only when it gives a real operation a useful boundary.
- Express a required behavioral constraint as an invariant in code where that preserves the contract, or add or update a focused test, without adding runtime assertions, allocations, or abstractions merely to replace prose.
- Move irreducible design rationale, specification references, and incident knowledge into the repository's existing design-record or technical-documentation home, keeping the decision, its reason, and its link to the affected code.
- Resolve an actionable TODO inside authorized scope, or record its useful obligation in the existing issue or task record before removing the marker; never open a remote issue without approval and never silently erase unfinished work.
- Correct a misleading comment only by establishing actual behavior and intended contract first; never change working behavior to match an unsupported comment.
- Never keep a comment solely for its category, length, or obscurity.

This step is complete when every removable comment is deleted under the no-information exception with justification, or relocated to its destination and then removed.

## Treating public documentation as a contract

Before relocating API documentation, identify the documentation generator, packaged output, symbol association, examples, links, and any runtime documentation consumers. Relocate content only when those consumers can still discover and use equivalent documentation, updating navigation, cross-references, generation inputs, and affected examples together. Keep mechanically required attachment comments when the established documentation system needs them. Where equivalent discoverability or compatibility cannot be kept, retain the affected documentation and name the exact constraint. Never turn comment removal into an unapproved documentation-system migration.

## Clearing what remains

Delete every remaining removable comment in scope. Retain only:

- Explicit user exclusions: an instruction to keep a comment category (such as contract comments) keeps that category rewritten to its contract content, with the exclusion named in the report.
- Legal or mechanical necessities identified with their consumer.
- Comments whose useful contract cannot yet be preserved safely.
- The narrow evidence floor: a minimum `SAFETY` comment where an actual unsafe block would otherwise fail `undocumented_unsafe_blocks`, a necessary public rustdoc or module invariant with no equivalent type or contract home yet, and a load-bearing clause identifier, evidence row, or measured fact its consumer still needs.

Give each retained exception a specific reason tied to a consumer, an invariant, a compatibility mechanism, or an approval. Vague helpfulness, bare design-decision claims, blanket permission for documentation comments, and invented lint requirements do not qualify. No-information deletions stand as completed removals with their justifications and need no destination.

## Checking the result honestly

Re-inventory the final source with the same language-aware method. Recheck affected behavior, directive consumers, and documentation discovery wherever they changed using the repository's existing checks rather than inventing a parallel verification system. A lower comment count alone proves nothing about correctness. Where verification is prohibited or unavailable, state the unproved claims and the precise restriction instead of calling them verified.

## Recovery and failure handling

- Unreadable target or uncertain syntax: finish reachable files independently, preserve uncertain spans, and report the uncovered scope without claiming complete removal.
- Unknown directive consumer: investigate its configuration and use before deleting the directive; keep it if necessity cannot be established safely.
- Useful knowledge with no safe replacement: retain the comment and name the missing invariant, documentation home, compatibility mechanism, or approval.
- Edit or verification failure: repair the source; when recovery means undoing your own edit, preserve unrelated and intervening user changes and never restore an entire stale file over them.
- Required change crosses a public contract boundary: request approval for the exact change before crossing that boundary.
- Prohibited or unavailable verification: state the unproved claims and the precise restriction without labeling them verified.

## What to hand back

Return the implemented change, or the requested read-only proposal, containing target coverage and uncovered files or spans, structural changes and knowledge destinations, no-information deletions with one-line justifications, retained comments with their legal, mechanical, contractual, or explicit-exclusion reasons, and verification evidence with any remaining blocker. No persistent ledger and no per-comment approval round is required for authorized local implementation; audit-only scope, explicit exclusions, and compatibility boundaries keep their approval gates.
