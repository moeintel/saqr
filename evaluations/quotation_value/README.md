# Product quotation-value review preparation

**Draft only: not approved, not frozen and no execution authority.** This offline tool prepares review artifacts; it acquires no source, parses no document, constructs no provider and makes no model/HTTP call. It opens no native store. Its default source and reviewer inventories are empty. The product's three-known / six-unseen-pilot / sixty-fresh-main proposal is separate from frozen Applied NLP and Production studies; those assets are not changed.

The proposed thresholds in `protocol.json` are not an approved analysis protocol. This tool does not calculate a passing score or certify reference completeness, human identity, independence or blinding. A name, declared human provenance or completed form cannot establish those facts. Summary output always says `independent_quality: NOT_ESTABLISHED` and `product_gate_verdict: NOT_EVALUATED`. External source permissions, human commitments/custody, baseline competence, analysis approval and fresh finite execution authority remain separate prerequisites.

## Offline steps

Use explicit new private paths outside Git. Each write refuses overwrite. Do not share the custodian key or its folder with reviewers; distribute only the anonymous packet and blank review form through an authorized channel.

```sh
python -m evaluations.quotation_value.review draft --output /private/product-review/draft.json
python -m evaluations.quotation_value.review bind --input /private/product-review/completed-draft.json --output /private/product-review/bound-draft.json
python -m evaluations.quotation_value.review pack --manifest /private/product-review/bound-draft.json --outputs /private/product-review/native-outputs.json --output-dir /private/product-review/new-pack
python -m evaluations.quotation_value.review check --pack /private/product-review/new-pack/review-pack.json --key /private/product-review/new-pack/custodian-key.json
python -m evaluations.quotation_value.review summary --pack /private/product-review/new-pack/review-pack.json --key /private/product-review/new-pack/custodian-key.json --review /private/product-review/judged.json --output /private/product-review/counts.json
```

`bind` records a digest of a versioned **draft** manifest, not an approved freeze. A successor version names its predecessor digest. Bindings are integrity checks relative to a retained custodian key, not signatures or proof that the custodian is independent. Preserve originals and earlier versions separately. Source and output bytes are checked again during packet verification and summary.

## Explicit inputs

Each source declares `id`, `stage` (`development`, `pilot`, `main`), `original_sha256`, absolute local `original_path`, `url` or null, `origin` (`authored_fixture`, `public`, `permitted_recorded`), `permission_basis`, `template_family`, `original_page_count`, `pages`, `reference_facts`, `critical_fact_ids`, `question_criteria` and `coverage_note`. Originals are bounded at 64 MiB; provided text at 2 MiB and 200 pages. Bounds reject rather than truncate. No file is downloaded or read beyond the explicit originals and JSON packets.

Pages retain the supplied native `page`, `text` and any row/geometry fields unchanged. Every declared page must appear exactly once. The tool does **not** establish that this representation recovered all text/images from the original; native ingestion/original-image review remains necessary. Every reference fact and question criterion has `id`, `text` and `source: {page, excerpt}` with an exact substring on that provided page. `critical_fact_ids` identifies which missing facts require explicit critical-omission records. A complete declaration is not proof that every material original fact was labelled. References and baseline outputs must remain outside AI inputs.

Reviewer declarations use `id`, `declared_kind` (`human`, `assistant`, `unknown`), `role` and `evidence_note`. Keep real original human judgments and later adjudication separately; this tool never invents or verifies a person's participation.

Output packets use `schema_version: quotation-value-outputs-v1`, the bound `manifest_digest`, and `records`. Each record contains unique `id`, `source_id`, `arm` (`ai`, `fallback`), `status` (`completed`, `failed`, `unsupported`, `unstarted`), complete retained `native_output` and `failure_reason`. Both arms are required for every source, including failures. Missing rejected bodies remain null and can receive `unmeasurable` judgments rather than fabricated raw accuracy. The tool does not normalize, repair or extract claims from native outputs.

The review template requires every fact and question criterion to receive an outcome/reason for every output, explicit missing critical facts, additional factual-claim findings and a whole-output note covering extra claims and question usefulness. Reviewers must inspect all output claims, including ones outside the reference checklist. Counts do not certify that they did so. Anonymous IDs and shuffled ordering withhold arm labels; style, citations or embedded native metadata can still reveal treatment.

## Selection and provenance limits

The contamination ledger preserves the original three inspected development quotations and earlier failed/exposed candidates from the historical public-download manifest. It grants no renewed acquisition, reuse or provider-processing permission. Declared known/exposed matches are rejected as unseen; hashes, declared IDs and exact URLs cannot prove the absence of near duplicates or undeclared prior exposure. Maintain a complete prior-use and supplier/template ledger with independent custody before selecting an unseen set. No source is selected automatically.

A useful product comparison needs a separately approved competent baseline and full-claim scoring guide. The native explicit-table AI route shares deterministic financial facts and adds questions; paired financial equality is common-code preservation, not an AI advantage. Predeclare materiality/usefulness review and all fact/critical-error matching before outputs. Do not substitute the frozen NLP condition-only F1 scorer for whole-product evaluation. Main-stage selection and execution require their separate post-pilot go/no-go.
