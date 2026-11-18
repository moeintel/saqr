# Autonomous Supply Market Research and Commercial Sourcing

Applied NLP · Applied NLP study: supplier retrieval and quotation conditions

Mohammad Abu Jafar · Professor Artem Shelmanov

## Motivation and objectives

I will evaluate and complete Saqr’s existing component for matching procurement requests to supplier evidence and reading quotation conditions. The initial retrieval study uses English-language R6 Scholar robot-arm sourcing requests and supplier evidence for Abu Dhabi. A quotation may promise commissioning within 42 days of purchase order receipt. The interpretation must retain that trigger.

The study asks whether meaning-based search and reranking improve supplier retrieval, and whether requiring supporting passages improves quotation interpretation. It reuses the sourcing application rather than building a separate system for a fixed dataset.

## Expected impact

A buyer should be able to enter a new request, inspect supplier evidence and see current quotation terms with unresolved questions. The experiments assess retrieval and interpretation. Supplier qualification, availability and purchasing decisions remain separate.

## Proposed approach and data

BM25 provides word search. The existing sentence-transformers/all-MiniLM-L6-v2 encoder adds meaning-based search, and Xenova/ms-marco-TinyBERT-L-2-v2 reorders the retrieved passages. TinyBERT already runs locally. The existing offline comparison also retains Xenova/ms-marco-MiniLM-L-6-v2 as a larger reranker; this is distinct from the MiniLM encoder.

The local configuration names IFM/K2-Horizon-375B-A23B; its exact served revision must be recorded before experiments. I will reuse Saqr’s request and quotation contracts. Code copies explicit commercial tables and checks arithmetic; K2 reviews ambiguities and extracts terms from prose. Table parsing will not be presented as model extraction.

Data will combine permitted R6 Scholar requests and quotations with public supplier documentation and catalogues. The NLP dataset is separate from the Production episodes. Historical quotation cases must match the declared study scope or be reported separately. Sources retain their dates, origins and use restrictions. Directory records provide starting evidence, not relevance labels. Confidential records require permission for the receiving model provider.

The retrieval target remains 50 independently judged request families: 20 development and 30 held out, with two grouped paraphrases each. This does not mean that 50 historical quotation cases are available. Reviewers will label supplier relevance and quotation conditions before seeing system outputs. Related cases, threads and revisions stay together; future replies remain hidden at earlier decision points. Actual source counts, extraction sample size and reviewer participation must be recorded before test execution.

## Evaluation

Three measures answer the study questions. Supplier recall@8 measures how many independently labelled relevant suppliers appear within the first eight retrieved source records in each collection. Duplicate records do not earn extra supplier credit. The denominator is the relevant suppliers in that frozen, permitted collection, not all suppliers in the market.

nDCG@8 measures whether suppliers with higher human relevance grades appear earlier, using grades from zero to three and the same record cutoff. I will compare BM25, hybrid search, hybrid plus TinyBERT and hybrid plus the larger MiniLM reranker, retaining the matched word-search controls. The existing gates require at least 0.05 additional recall for hybrid and 0.03 additional nDCG for reranking, with the paired 95% interval above zero and the existing evidence and non-regression checks.

Critical-condition F1 measures whether extracted values retain their units, currency and qualifying conditions. Direct and source-constrained K2 methods receive the same quotation or message prefix, model and limits. Human reviewers judge both against the source; a missing citation alone does not make a correct direct extraction wrong. Citation accuracy is checked separately. The proposed practical threshold is a 0.05 increase in family-averaged F1 without more false critical claims.

Cases are not selected because a method succeeds or because five relevant suppliers exist. No-match cases, missing judgments, failures and unknowns remain visible. Results and uncertainty are grouped by request family; paraphrases are not independent cases. Historical and independently written public-source requests are reported separately. Cost, latency and error examples support the three main measures. A negative result is retained; no experiment automatically changes the application.

## Expected deliverables

I will deliver the reusable request-to-evidence and quotation component, permitted data and split manifests, annotation guide, frozen settings, two comparison tables and error analysis. An unseen-request demonstration will replace the input and document collection without hard-coded supplier answers. Live correspondence, GPU serving and new model training remain separate work.
