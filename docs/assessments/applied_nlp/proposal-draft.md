# Evidence-Grounded Supplier Discovery and Quotation Understanding

## Motivation and objectives

Procurement requests, quotations and supplier messages express the same commercial fact in different language, and critical conditions are often embedded in prose. “Ten-day delivery” may apply only above a 500-unit MOQ, while a requested quantity is 200. A conventional extraction system can preserve the number and lose the condition, causing a commercially unsafe comparison. This project asks whether evidence-constrained language processing improves sourcing understanding by preserving values, conditions, uncertainty and exact support.

The objectives are to build a grouped sourcing-document corpus and annotation guide; extract request, condition and quotation fields; retrieve passages relevant to a commercial claim; compare simple and stronger grounded baselines; and measure field accuracy, retrieval quality, source support and unsupported conclusions. The contribution is language understanding and grounding, independent of live supplier email and independent of the number of agents or tools in Saqr.

## Expected impact

The immediate benefit is a sourcing record that buyers can challenge: each material field links to the passage that supports it, conditional terms remain conditional, and missing information remains unknown. Better retrieval and extraction should reduce manual document comparison while avoiding false certainty. The research value is a focused evaluation of how grounding changes error type in a realistic applied NLP workflow.

## Proposed approach and data

The study uses permitted request documents, quotations and replayed supplier messages. Records will be grouped by case and supplier before splitting so near-duplicate revisions cannot leak across development, validation and test. Labels cover requirements, quotation fields, conditions, relations, evidence spans and unsupported conclusions. Model-assisted candidate labels may accelerate annotation, but independently reviewed labels are the ground truth.

Retrieval compares lexical ranking with semantic/hybrid ranking. Extraction compares a direct structured baseline with an evidence-constrained method that must retain an exact passage for every material value. Conditions such as MOQ-qualified lead time are represented explicitly. A small classifier or reranker will be added only if enough reviewed labels exist and development results justify it. The fixed replay design keeps the study runnable without live supplier communication.

## Evaluation

Retrieval uses recall@k and mean reciprocal rank, with errors grouped by synonym, condition, revision and distractor. Extraction uses exact field accuracy and precision/recall where span labels support it. Grounding uses source-support rate and the count of unsupported conclusions. Grouped held-out cases stay untouched until the protocol and labels are frozen. Planned ablations remove passage constraints, condition representation and semantic normalization separately.

Development-fixture results currently verify the runner only. They do not support a final research claim because the examples are author-created and not independently reviewed. Authentic-data results, confidence intervals where feasible and a concrete error analysis will replace the fixture-only evidence in the final report.

## Expected deliverables

1. A permission-tracked grouped document corpus and data card.
2. An annotation guide with independent-review and disagreement procedure.
3. Reproducible lexical, semantic/hybrid, direct-extraction and evidence-constrained baselines.
4. Evaluation tables, ablations, error analysis and limitations.
5. A Saqr demonstration showing requirement correction, conditional terms, quotation revision, source inspection and a supported or incomplete comparison.

The operational Saqr application is shared infrastructure with the concurrent AI in Production project. The assessed NLP contribution remains the language pipeline, dataset and evaluation. Cross-course reuse, collaborators and AI assistance will be disclosed under faculty conditions.
