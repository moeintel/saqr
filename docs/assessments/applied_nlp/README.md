# Applied NLP package

**Course project:** Evidence-Grounded Supplier Discovery and Quotation Understanding  
**Working proposal revised:** 17 November 2026. The study uses English-language R6 Scholar sourcing for Abu Dhabi.

The study reuses Saqr for new requests. Its three main measures are supplier recall@8, nDCG@8 and family-macro critical-condition F1. [The active proposal](proposal-draft.md) uses the five required headings; [the protocol](../../../evaluations/nlp/protocol.json) defines the frozen cutoffs and gates.

1. Retrieval uses the existing four-way BM25, hybrid, hybrid + TinyBERT and hybrid + larger MiniLM comparison, with its matched lexical controls. Choose the reranker, including none, on development only.
2. The offline condition study compares direct and source-constrained interpretation with identical documents, schema and finite budgets through the existing accounted Model Service. It changes no runtime extractor.
3. The configured model is `IFM/K2-Horizon-375B-A23B`. Its exact served revision and deployment attestation remain required before real capture.
4. The two existing A4 PDFs preserve the October edition. The Markdown proposal and editable Saqr reader carry the R6 revision. Submission and faculty acceptance remain unconfirmed.
5. Actual historical files and independent reviewer participation are deferred by Abu Jafar. No independent quality result is available.

The [data card](data-card-and-annotation.md), [methods](methods-and-results.md), [checklist](requirements-checklist.md), [demo](demo-script.md) and [presentation](presentation-outline.md) describe the same study. Old `evaluations/nlp/run.py` outputs remain historical authored fixtures, not a neural comparison.

## Submission for Prof. Artem · separate paper edition

The [9 December identity successor](submission-2026-12-09/report.json) follows the same four-page main-report brief and shows Mohammad Abu Jafar, Professor Artem Shelmanov and Applied Natural Language Processing. The native **Fall 2026 Project → Assignments → ANLP Submission** reader provides the paper and a separate **What to submit** guide. The [8 December paper/PDF](final-report-2026-12-08/SOURCE.json) remains preserved. Its source/evidence record distinguishes review/adoption and PDF-export status. The existing proposal, frozen study protocol and current master remain unchanged. This report uses only verified saved evidence: historical author-labelled fixtures, not independent R6 or neural/K2 study results.

The main report contains four A4 pages, followed by one references page and one optional reproduction appendix. The exact assessed code commit is pinned separately from report publication. Rebuild or check the HTML reader with `python3 docs/assessments/applied_nlp/submission-2026-12-09/build.py [--check]`. No PDF, faculty acceptance, late-submission permission, grader access or new experiment is established by this reader.

## Smaller AI-reviewed diagnostic pilot

The separate [diagnostic pilot protocol](../../../evaluations/nlp/diagnostic_pilot_protocol.json) defines a bounded study using only the existing 10-document/10-query synthetic photography corpus and five synthetic quotation examples. It permits disclosed, unblinded AI assistance in label/output auditing, with original author labels retained as the primary reference. Its proposed local comparison uses the actual pinned MiniLM encoder and both pinned rerankers, plus the existing two rule extractors. Execution and results require separate exact receipts.

This pilot does not complete or replace the preserved R6 protocol, independent human review, held-out study or same-model K2 comparison. All inputs are exposed development fixtures. Existing reports/PDFs remain exact; any later report successor must disclose the changed evidence scope and AI roles.

The separate [pilot methods and evidence limits](diagnostic-pilot-methods.md) holds the diagnostic methodology. The historical `methods-and-results.md` stays byte-exact for its preserved source-map and academic receipts.

## Selected completed ANLP submission · 14 December 2026

The native **Fall 2026 → Assignments → ANLP Submission** now selects the separately published [10 December completed report](submission-2026-12-10/report.json) and its exact existing PDF. Its assessed code/evidence is commit `e8246ef005244aa53c71869aec85ac23cbd1661e`; report publication is `d0bf508e74baab3157defae6126010f4e7a808bf`. The [saved diagnostic](../../../evaluations/nlp/results/diagnostic-pilot-2026-12-10/README.md) already completed one authorized local-model pass: top-three document recovery 6/10 BM25, 8/10 hybrid, 10/10 TinyBERT and 9/10 MiniLM. The two quotation rules remain 16/20 and 19/20 field agreement. The earlier 9 December reader and all PDFs remain exact predecessors.

These are exposed synthetic diagnostic results with unblinded, shared-role AI review and two retained reference disputes. They do not close the independent R6/K2 study or the master. Dated preparation/pending wording elsewhere describes its original event time and does not override this completed receipt. This synchronization performs no new model run and grants no execution allowance. [Native publication binding](submission-2026-12-10/NATIVE_PUBLICATION.json).
