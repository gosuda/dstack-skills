---
name: differential-testing
description: 'Use when one implementation must be checked against a reference (an older version, a port, an upstream tool, a second engine) by running both over a corpus and classifying every difference. Spends a stated budget and stops when it is spent. Not for relations inside one implementation: use metamorphic-testing. Not for fixing the differences found: use fix.'
---

# Differential testing

When a second implementation of the same behavior exists, it is an oracle: feed both the same input, and any difference in what they produce is a question someone must answer. You pin both sides, decide exactly what counts as the same, run a corpus through both, and sort every difference by cause. The result is a count you can defend, never a claim of parity wider than the corpus.

You write the comparison harness, the corpus list, and result files. Neither implementation changes: a difference is a finding, never a patch. Everything is local and reversible.

## What you need before starting

| Input | Requirement |
|---|---|
| The subject | The implementation under test, at a named commit and build. |
| The reference | The implementation trusted as the oracle, at a named version, and why it is trusted. |
| A corpus | Real inputs both sides should handle. With none, build one from the project's own test inputs and examples, and say so. |
| Known divergences | Differences the project has already decided to keep, when a record of them exists. |

## The budget

Agents overrun this work by growing the corpus and chasing every difference. A budget the user states replaces the matching default. Write the budget down before the first comparison, count every unit as it is spent, and never raise a line yourself.

| Line | Default | One unit is |
|---|---|---|
| Corpus inputs | 500 | One input run through both sides |
| Clusters triaged | 5 | One group of differences with a shared cause, explained |
| Minimization attempts | 3 per cluster | One try to shrink a differing input while the difference stays |

When a line is spent with work outstanding, stop and report `budget-spent`: the inputs compared, the clusters explained, and the clusters left, each with one sample input.

## Pin both sides

Record for each side the version or commit, the build command, and the flags used for every run. Then prove each binary is the build you think it is: rebuild it from its pinned source with the recorded flags, or check a build identity that carries the commit, and record the path of the executable each run invokes. A stale binary gives a confident, wrong result, and it is the most common false finding in this work. This step is done when both sides are pinned and proven fresh.

## Define what counts as the same

Write the comparison contract before the first run.

1. The surface: which outputs are compared, such as standard output, the exit status, written files, and the class of an error.
2. The normalization: the differences that carry no meaning and are removed before comparing, such as absolute paths, timestamps, and the order of an unordered set. Each rule names the meaningless difference it removes. A rule that could hide a real difference is not normalization.
3. The treatment of failure. When one side crashes, hangs, or rejects an input the other accepts, that is a difference. When both reject the input, compare the rejections on the same surface, error class included; rejections that agree are reported in their own column. No input is ever skipped in silence.

Then prove the comparator: hand it one stored output pair with a single compared field altered and confirm it reports a mismatch, and hand it an identical pair and confirm a match. A comparator that has never reported a difference has proven nothing.

## Run the corpus

Run every input through both sides under the same conditions, each with a timeout, and store both raw outputs before normalizing. First run each side twice on a sample of up to 20 inputs; the repeats count against the corpus budget: a side that disagrees with itself is nondeterministic, and its noise must be explained or normalized before any cross-side difference means anything.

## Cluster and classify the differences

Group the differing inputs by what differs (the field and the error class), as a first sorting. A cluster gets one cause only for the inputs the same evidence explains; split the rest into their own clusters, and keep unexplained inputs as untriaged with a sample. Take clusters largest first, up to the triage budget. For each, shrink one input while the same difference stays, keep the smallest input found, then classify the cluster by cause.

| Class | Meaning |
|---|---|
| Subject defect | The reference is right and the subject is wrong |
| Reference defect | The subject is right by the specification and the reference is wrong |
| Known divergence | The project already decided to differ here, and the record says so |
| Unspecified behavior | The specification allows both outputs |
| Harness artifact | The difference comes from the comparison itself: a missing normalization, an environment leak |

Decide between subject and reference from the specification or the documented behavior, never from which side you expected to be right. With no specification to cite, the class is `undecided` and goes to the user.

## What you hand back

The budget, allowed against spent. Both pins with the freshness proof. The comparison contract and the comparator's mismatch proof. The counts: inputs compared, identical accepted outputs, agreeing rejections, and differences, which include unequal rejections. The three add up to the inputs compared. One row per triaged cluster: its size, the minimized input, both outputs, its class, and the evidence for the class. The clusters not triaged, each with a sample. One overall result: `no-difference-found`, `differences-found`, or `budget-spent`. State the agreement as "identical on N of M corpus inputs" and never as parity.
