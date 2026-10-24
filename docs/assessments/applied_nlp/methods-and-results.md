# Applied NLP methods and evidence status

Current software successor · 24 October 2026. Current-source offer/message summaries now retain exact recorded terms, source excerpts, unknowns and revisions. The controller reuses the native date-only/invalid-expiry rule. Shared model-data permission is enforced before external transport and publication. These are engineering changes; they add no independent relevance, extraction or buyer-benefit result. See the [execution evidence](../../reviews/2026-10-24-course-runtime-completion/index.html).

The adopted study uses the existing four-way native retrieval comparison (BM25, hybrid, hybrid + TinyBERT, hybrid + larger MiniLM), frozen supplier recall@8/nDCG@8 and matched lexical controls. `evaluations/nlp/condition_study.py` adds the offline same-model direct/grounded condition comparison through the existing Model Service. Equal source prefixes, schema/output/time budgets and independent one-to-one semantic judgments isolate the treatment. Family F1, false critical claims and separate citation checks follow `evaluations/nlp/protocol.json`. Zero-gold assertions and failures cannot earn a pass.

The configured model is `IFM/K2-Horizon-375B-A23B`; exact served revision/attestation, real permitted inventory, extraction target and independent reviewer remain pending. No real capture or independent result has run. The two final comparison tables therefore have no observed values yet. Abu Jafar deferred historical files and independent review until later.

## Historical development fixtures: methods, results and error analysis

These are the small authored fixture methods, not the current application retrieval implementation. Saqr separately implements a pinned local encoder, hybrid retrieval and local reranking. Their engineering/trial execution does not provide independent NLP ground truth. See the [current implementation status](../../implementation-status.md) and [independent-data workstream](../../reviews/2026-10-23-course-plan-self-audit/plan.html).

## Reproduce

The historical runner is `evaluations/nlp/run.py`; its published output is `evaluations/nlp/results/development_results.json`. Follow the [evaluation guide](../../../evaluations/nlp/README.md#historical-fixture-runner) for reproduction. The default command overwrites that published result, so use the repository tests for routine verification or an isolated fixture copy for a new run.

## Methods

| Comparison | Fixture implementation | Final credible study requirement |
|---|---|---|
| Lexical retrieval | Token-overlap ranking. | Freeze tokenization and evaluate grouped held-out cases. |
| Semantic proxy | Transparent sourcing-concept normalization. | Evaluate a frozen embedding model or justify retaining the proxy. |
| Hybrid retrieval | Equal lexical/concept score. | Tune only on development data, then freeze. |
| Direct extraction | Regex-like values without passage constraint; intentionally simple. | Add a fair direct model baseline if runtime access is available. |
| Evidence-constrained extraction | Values require an exact retained passage and explicit condition handling. | Run with the same base model/data as the direct baseline where applicable. |

## Actual development-fixture results

| Method | Metric | Result |
|---|---|---:|
| Lexical | Recall@3 | 0.9167 |
| Lexical | Mean reciprocal rank | 1.0000 |
| Concept proxy | Recall@3 | 0.7917 |
| Concept proxy | Mean reciprocal rank | 0.7500 |
| Hybrid | Recall@3 | 0.7917 |
| Hybrid | Mean reciprocal rank | 0.8750 |
| Direct extraction | Field accuracy | 0.8000 |
| Direct extraction | Unsupported conclusions | 4 |
| Direct extraction | Source-support rate | 0.0000 |
| Evidence-constrained extraction | Field accuracy | 0.9500 |
| Evidence-constrained extraction | Unsupported conclusions | 0 |
| Evidence-constrained extraction | Source-support rate | 1.0000 |

These are actual runner outputs on five extraction examples, six passages and four queries labelled `development_fixture`. They are engineering checks, not independently reviewed research evidence.

## What the errors show

1. **The semantic proxy is weak.** It grouped broad concepts but lost exact ranking signals; lexical retrieval won this tiny set. The result argues for a proper frozen embedding baseline and better query/document diversity. It does not justify claiming hybrid superiority.
2. **Direct extraction invented zero.** When delivery was missing, the direct baseline produced `0`, demonstrating the exact commercial error Saqr must prevent.
3. **Historic price is dangerous.** Passage-aware rules rejected a value explicitly marked as historic and not current.
4. **Conditional lead time must be relational.** The 10-day/500-unit statement cannot confirm lead time for 200 units.
5. **The evidence rule can lower recall.** The constrained extractor missed the alternative phrase “AED 950 freight,” producing one field error. The next development step is broader reviewed patterns or a grounded model, not relaxing the support requirement.

## Historical fixture follow-ups (not the adopted study)

- Remove exact-passage retention.
- Remove explicit condition handling.
- Remove concept normalization from hybrid retrieval.
- The current adopted study already retains both existing rerankers; this older fixture runner does not implement them.

Final held-out cases have not been created or consumed.
