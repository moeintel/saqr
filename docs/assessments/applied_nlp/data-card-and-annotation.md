# Data card and condition annotation guide

Actual historical files and independent reviewer participation were deferred by Moe on 24 October 2026. The following is an adopted protocol, not a collected dataset or reviewer commitment.

## Sources and scope

Combine permitted historical requests/quotations and public supplier service pages/catalogues. Record original document identity, revision, date (including unknown), source class, permission basis and allowed receiving model IDs. Confidential data require source-specific permission for the model provider. Private inputs, captures, gold, reviews and reports stay outside every Git checkout. Declaration fields do not certify permissions.

The R6 Scholar benchmark covers English-language robot-arm sourcing for delivery and commissioning in Abu Dhabi across the directory and public index. Each frozen snapshot must carry the same native case and index scope. Saved-case retrieval belongs to runtime research and requires separate verification. Report quotations outside the study scope separately.

## Inventory and split

The retrieval target is 50 independent request families: 20 development/30 held out, two grouped paraphrases each, about 100 labelled suppliers across two pools. These are targets, not collected counts. The extraction family target must follow the permitted inventory and annotation pilot; it does not inherit retrieval counts or the Production study’s 40 episodes.

Group families, quotation/reply chains, document revisions and near duplicates before splitting. Keep only the complete decision-time message prefix; future replies cannot leak into earlier cases. Separate supplier/template overlap where practicable and disclose residual overlap. Code catches repeated identities and exact page hashes across splits; humans must identify paraphrases/near duplicates.

## Independent annotation

1. Name the primary annotator and independent reviewer/custodian, record access, and pilot a frozen guide. No generation model supplies its own gold.
2. Label every eligible supplier for retrieval with human relevance grades 0..3. Unjudged is unknown; it cannot become irrelevant. Directory Needs review status is not a relevance label.
3. Label atomic material quotation conditions from sources before reading outputs: document/revision, affected term/item, value/unit/currency/operator, polarity and every applicability qualifier. Preserve unknowns and supersession boundaries. Exact restatements count once; distinct qualifications remain distinct.
4. Review each anonymous candidate with one-to-one semantic matches to gold, explicit reasons, false-critical-claim and citation decisions. Wrong attachment, negation or qualifier is one FP and one FN. Define permitted decimal/unit equivalence; do not invent conversions. Missing direct-arm citations alone do not change semantic correctness.
5. Retain independent pre-adjudication judgments and all adjudication decisions. Seal exact data, guide, gold, development result, model revision/attestation, implementation and target before held-out capture. Keep the capture/arm key with the custodian. Citation style may partially reveal treatment; disclose this limitation.

The executable projection uses native `CommercialOffer.conditions`/`OfferCondition`. Its F1 concerns material condition clauses; it is not a score for every price field, brief extraction or product readiness. Gold requires exact source-page excerpts and stable affected-term labels. Annotation correctness and independence remain human responsibilities.

## Empty and failed cases

Missing labels are not an empty-gold case. Positive gold with empty/invalid/failed output retains every false negative. Zero-gold cases earn no F1 credit; any asserted material condition fails the separate safety gate. Retain failed output/accounting and review its errors; failure cannot become a successful empty answer.

## Separate synthetic diagnostic pilot

For the [AI-reviewed diagnostic pilot](../../../evaluations/nlp/diagnostic_pilot_protocol.json), use the exact hashed photography fixture (10 documents, 10 queries) and only the extraction subset of the unchanged NLP development fixture (five examples, four fields each). Keep the two task domains separate. These are exposed author-constructed examples; no independent families or held-out split is established.

Retain original author-created labels as the primary reference. The OpenAI Codex assistant may audit all 100 query/document relevance pairs and all 40 predicted field slots across the two rule methods, with source-linked reasons. Disclose that the same assistant helps with protocol, code and writing, has seen labels/historical results, is unblinded, and has no attested model revision in this session. No independent-human or inter-rater-reliability claim follows. Record disagreements before fresh neural scoring; any alternate labels are frozen/versioned and reported only as a secondary sensitivity analysis. Never overwrite originals or exclude disputed cases. The independent human/custody requirements above continue to govern the original R6 study.
