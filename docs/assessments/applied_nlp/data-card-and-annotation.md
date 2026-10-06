# Data card and annotation guide

## Current dataset

`evaluations/nlp/data/development_fixture.json` contains author-created examples for runner verification. It has no supplier confidentiality risk and no claim to market authenticity. Review status is `author_created_not_independently_reviewed`.

## Intended authentic corpus

- Buyer requests and specifications with permission.
- Supplier quotations and revisions with permission and protected access.
- Replayed supplier messages derived from permitted records.
- Public product/compliance material with source and licence recorded.

Do not ingest employer or supplier-confidential material without explicit permission. Preserve original files, hashes, source, date, scope and access label.

## Grouped splits

Group by sourcing case and supplier identity before splitting. All revisions and near duplicates from one thread stay in one split. Use development for method changes, validation for selection/thresholds, and a sealed test set once. Chronological knowledge-reuse evaluation is separate.

## Annotation units

| Label | Definition |
|---|---|
| Requirement | Buyer condition with value, unit, operator and mandatory/preference status. |
| Quotation field | Currency, unit price, quantity, delivery, tax, validity, MOQ or other declared term. |
| Condition | Clause that limits when a value applies. |
| Evidence span | Smallest passage that supports the labelled claim. |
| Relation | Link from condition to affected value/requirement. |
| Unsupported | A proposed conclusion with no sufficient passage. |
| Unknown | Material value absent or explicitly unresolved. |

## Review procedure

1. Annotator A labels from the written guide without seeing model output where feasible.
2. Annotator B independently reviews a defined sample and all ambiguous/conditional cases.
3. Disagreements are recorded by label and adjudicated; the original labels remain traceable.
4. Model-assisted labels remain `candidate` until a human reviewer marks them accepted.
5. Freeze guide version, data manifest and hashes before final evaluation.

## Quality gates

Record field/span agreement, disagreement categories, missing labels and group leakage checks. Reviewer identities/capacity and authentic corpus permissions are still unconfirmed.
