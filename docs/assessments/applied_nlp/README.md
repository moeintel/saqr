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
