# Abstraction critique, boundary specs, and complexity ranking

Reads with the shared words from `../SKILL.md`: module, interface, implementation, depth, seam, adapter. All three modes here (`classify`, `boundary-spec`, and `complexity`) are strictly read-only and deliver results solely in chat: zero file edits, zero VCS changes, and zero credential, paid, published, deployed, or remote mutations. If any edit or mutation is attempted, stop and report `read-only-breach`, retaining zero partial mutation.

## Classify abstractions (`classify` mode)

Sort every abstraction in scope into `useful`, `bad`, `busy`, or `unclassified`, then keep at most one shallow level whose payoff over inline raw code is largest.

### Gather inputs before judging

Ask for an explicit list of abstractions (wrappers, helpers, interfaces, layers, adapters) or a scope (file, module, function set) you can enumerate yourself. If the input gives neither, stop and ask for one rather than guessing which wrappers count.

For each abstraction you also need two facts: whose code uses it (the immediate consumer when nobody says otherwise), and what the wrapped operation actually is. When the underlying operation is unknowable, do not invent a raw form: mark that abstraction `unclassified` and carry no recommendation.

### Compare cooked against raw, same caller, same task

For every abstraction in scope, write both forms for the identical task and identical caller: the raw form (what the caller writes without the abstraction) and the cooked form (what the caller writes with it). A mismatch in caller or task makes the comparison invalid.

Classify each abstraction by whether the cooked form is genuinely easier (fewer concepts, less ceremony, fewer places to get wrong):

| Class | Meaning |
|---|---|
| `useful` | The cooked form is easier than the raw form |
| `bad` | The cooked form is harder: more indirection, more concepts, or more ceremony than going inline |
| `busy` | The cooked form is neither easier nor harder; it relocates complexity without reducing what the caller must get right |
| `unclassified` | No concrete raw form could be written because the wrapped operation is unknown |

### Keep one shallow level, never a stack

From the `useful` pile, keep exactly one: the abstraction whose cooked-form advantage over its raw form is largest. If nothing is `useful`, state that plainly and select nothing; that is a valid result, not a failure. Where two abstractions sit between the same caller and the same raw operation, keep only the stronger one; stacked layers sharing a caller and an operation never both survive.

### Hand back in chat (`classify`)

Emit a table with one row per abstraction (name, raw-form summary, cooked-form summary, and class), followed by the single kept level with its cooked-versus-raw justification, or the explicit statement that no level was selected because nothing was useful.

## Specify a collapsed boundary (`boundary-spec` mode)

Design a boundary that collapses a complex raw surface into one simpler interface and documents where the raw surface still shows through. This stops at a chat-only specification; nothing gets implemented.

### Required inputs

| Input | Why it matters |
|---|---|
| `Target problem` | The concrete complexity, repetition, or leak the abstraction must address |
| `Raw form` | The current unabstracted surface the user works with directly |
| `Failure modes` | The ways the raw form breaks, surprises, or requires expert knowledge |

All three inputs are required. Without them there is nothing to design against; stop and ask for the missing inputs.

### Map the raw surface and test the 3-constraint collapse

List every operation, concept, and escape hatch the user touches today, plus every supplied failure mode. If the raw form has no meaningful complexity, say so and stop: no problem means no specification.

Propose one boundary that meets all three collapse constraints:

1. It collapses at least two raw-form concepts into one interface operation.
2. It exposes every escape hatch the raw form offers, either as a direct pass-through or as a named override.
3. It introduces no concept that does not already exist in the raw form.

If no boundary can meet all three without leaking the very problem it exists to hide, report which leak breaks the boundary and write no specification.

### Classify escape hatches and inventory leaks

For every point where the user must reach past the abstraction, classify the hatch as exactly one of: `sealed`, `exposed as configuration`, or `documented as known seam`. Leave none unclassified.

Every point where the abstraction can break, surprise, or demand raw-form knowledge is a leak. For each leak, state the trade-off: what the abstraction gains by leaking here, and what the user must still understand. An abstraction with no documented leaks is an abstraction you have not examined closely enough.

### Hand back in chat (`boundary-spec`)

Deliver a complete specification containing: abstraction name, boundary definition, table comparing raw-form concepts to abstraction concepts, escape-hatch mapping, leak inventory with trade-offs, and a usage contract stating when to use the abstraction, when to bypass it, and what raw-form knowledge the user still needs.

All-or-nothing rule: a failed step means no specification at all; partial results are never delivered as artifacts.

## Rank complexity qualitatively (`complexity` mode)

Name what makes a region of code hard to live with before anyone reaches for a number. Read only the named code region or design surface.

### Enumerate across the 7 lenses before any metric

No metric input is accepted before the qualitative ranking is settled. Inspect the target for complexity sources across these 7 lenses (weighting toward a user-named concern when requested):

1. Coupling that blocks independent change
2. Hidden state that must be tracked by hand
3. Leaky abstractions
4. Special-case proliferation
5. Accidental concurrency
6. Premature generality
7. Indirection that exceeds the complexity it hides

You are done enumerating when every candidate source is named with where it lives and the cognitive or maintenance effort it forces.

### Rank by effort with root-cause tie-breaking

Rank candidates by the real cognitive or maintenance effort they force, never by a numeric metric. Break ties by root cause: a source that produces other sources ranks above a symptom it creates.

Only after the qualitative ranking is settled may you optionally attach a metric as a confirmation-only footnote. Metrics confirm; they never discover, reorder, or lead the ranking. If no metric is available, the ranking stands on qualitative evidence alone.

### Failure recovery (`complexity`)

- `metrics-first`: if a numeric metric is introduced before the ranking settles, discard it, return to ranking, and re-rank qualitatively.
- `symptom-as-root`: if a ranked source is itself produced by a deeper source, demote it, promote the deeper source, and re-rank.
- `unbounded-scope`: if the region cannot be read in one pass, narrow to a named sub-region and state the narrowing; never widen scope to force a result.
- `read-only-breach`: if any edit or mutation is attempted, stop and report the read-only breach with zero partial mutation retained.

### Hand back in chat (`complexity`)

Emit a ranked complexity-source report: ordered root causes, each naming its location, the effort it forces, and whether a deeper source produces it. Any metric appears only as a confirmation footnote after the ranking.
