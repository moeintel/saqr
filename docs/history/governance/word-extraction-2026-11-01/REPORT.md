# Word extraction and source-location repair · 1 November 2026

## Scope

New Word uploads now join formatting runs within paragraphs and retain paragraph, cell, tab and line-break boundaries. Word headers, footers, footnotes and endnotes with extracted text are labelled separately. The walker is iterative, so deeply nested markup does not exhaust Python recursion. Existing stored extraction and citations remain exact. Images, comments, tracked changes, document rendering and physical pagination are not guaranteed by text extraction; review the original. A single Word text unit is not presented as physical page one in the document review or the Brief source inspector. PDF source pages remain labelled as pages.

The original parser and changed representations are retained with hashes under `before/`. Historical tests read the exact former parser for their dated source cutoffs; the live parser remains the subject of current behavior tests. No historical lock or approved proposal was rewritten. The shared native Brief guide, used by About, Settings and AI Project, now explains the same Word text boundaries and original-file review requirement. Its predecessor is preserved alongside the parser and other changed representations.

## Checks and boundaries

Synthetic Word tests cover split runs, tabs, line breaks, table cells, nested text, separately stored text parts and deeply nested markup. Existing Office archive-size guards and document-coverage regressions passed. The web check, 1,051 tests and build passed after routing dated source-cutoff tests to the preserved parser. A private user-supplied document was processed only in a separate loopback, model-disabled local case; its bytes and content are not included in repository history or this checkpoint.

This repair does not implement multi-batch model preparation, Research above its 40-condition limit, image or layout interpretation, or autonomous end-to-end supplier research. It does not authorize external model dispatch, live collection, messages, purchases or deployment.
