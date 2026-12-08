---
name: visual-diff-review
description: 'Use when asked to review a diff as a 7-section visual page, a risk-first PR canvas or localhost HTML review, or a zoomable PR walkthrough map. Not for interactive CLI/chat review walks: use show-review.'
---

# Drawing the change on one page

You render a branch, commit, range, PR, or working tree as a self-contained visual review artifact, touching nothing remote and keeping every write local and reversible (delete or overwrite the generated file). Interactive finding-by-finding walks belong to `show-review`.

Choose the visual artifact that matches the request:

- Default 7-section visual page (`diagrams/visual-diff-review.html`): follow the seven-section workflow below.
- Risk-first `.canvas` artifact (`<pr-identifier>.canvas`) or localhost HTML PR review (`/tmp/pr-review-<number>.html`): load `references/canvas-review.md` and follow its risk-sorting and rendering rules.
- Zoomable four-view D3 PR walkthrough map (`./pr-walkthrough-site/index.html`): load `references/walkthrough-map.md` and follow its graph, timeline, heatmap, and thread-flow rules.

## Building the seven sections, in order

Compare the target against its base (`main` or `master` unless the user names another) and build a single self-contained HTML page at `diagrams/visual-diff-review.html` carrying seven ordered sections (Overview, Before State, After State, Risk Assessment, Coupling Analysis, Merge Recommendation, Evidence Log), where every section cites its evidence or marks gaps explicitly:

1. Resolve the named target to its base and extract the full diff. If the name does not resolve, report the exact name that failed and stop rather than widening scope; if the diff is empty, say no changes were found and stop.
2. Enumerate every affected file and component and classify the change surface. This is the scope everything later cites.
3. For each hunk, describe behavior before and after in concrete terms: what the code did and what it does now.
4. Assess correctness, performance, security, and compatibility, each with evidence from the diff.
5. Name the cross-component dependencies and side-effect surfaces inside the diff.
6. Recommend merge, defer, or reject, grounded in the specific evidence from the earlier sections.
7. State the rollback (delete or re-render the page), write the page to `diagrams/visual-diff-review.html`, and open it or report the path if opening is unavailable. A filesystem error on write ends the run: report the error, roll back any partial file, and do not proceed to open.

## When evidence runs out

A section you cannot support is marked `INSUFFICIENT EVIDENCE` and the review continues; citations are never fabricated. A partially complete page is acceptable only when each incomplete section is labeled that way; silence is not a partial result.
