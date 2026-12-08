# Lean research development comparison

Use **baseline → lean on the same frozen evidence → independent review → compare**. This offline harness checks and aggregates saved traces. It starts no model or tool requests, so it cannot spend money or send messages.

1. Use the existing 8–12-case development slice, not the formal held-out set. Preserve the pre-change baseline from `docs/governance/implementation/research-quality-2026-10-12/before/`. Execute both versions only in a permitted replay/sandbox with the same task, exact model, tools, frozen permitted evidence and total operating allowance. Include every request, including review and repair. Do not give lean extra evidence or budget.
2. Review final outputs independently of the generation/review model. Record reviewer ID, final-result hash and counts for supported/total claims, covered/total mandatory conditions, identity errors, false readiness and clarity (1–5). Inspect all material claims and preserve the rubric and evidence for the labels. A model's own supported verdict is not a human quality label.
3. Export paired traces in the JSON shape below. Keep reported tokens separate from estimates. Unknown prices stay null. Only genuinely hypothetical fixtures use `fixture: true`; they may contain fewer cases and prove the harness only.
4. Run `python evaluations/research/run.py --input /absolute/path/paired-traces.json --output /absolute/path/comparison.json`. Inspect per-case results, support/coverage/identity/readiness regressions, clarity, complete request cost and time before judging efficiency.

Each pair contains `case_id`, `frozen_evidence`, `baseline` and `lean`. Each run contains:

```json
{
  "task": "same exact task and mandatory conditions",
  "model": {"provider": "record actual provider", "id": "record actual model", "version": "record actual version"},
  "tools": {"discovery": "same adapter/version", "reader": "same adapter/version"},
  "total_allowance": {"requests": 12, "model_units": 100000, "seconds": 300},
  "evidence_hash": "SHA-256 of canonical frozen_evidence JSON using run.digest",
  "source_permission_reviewed": true,
  "result": {"status": "partial", "findings": []},
  "labels": {
    "reviewer_id": "independent reviewer", "independent": true,
    "reviewed_result_hash": "run.digest(result)",
    "supported_claims": 0, "total_claims": 0,
    "covered_mandatory": 0, "total_mandatory": 1,
    "identity_errors": 0, "false_ready": 0, "clarity_1_to_5": 3
  },
  "actions": [{"kind": "model", "usage_state": "reported", "input_tokens": 100, "output_tokens": 20, "cost_aed": null}],
  "elapsed_seconds": 1
}
```

Canonical hashes use UTF-8 JSON with sorted keys, compact separators and `ensure_ascii=False`. Keep frozen evidence and final output with the review package; hashes alone do not establish provenance or correctness. The harness checks equality and label bindings, not semantic truth or how the recorded run was executed. No reviewed real development comparison has been run by this implementation. Token savings, quality parity and live readiness remain unestablished. A small development slice cannot establish general quality parity.

The formal ACC study remains **20 held-out cases × 4 variants × 3 repeats = 240 runs**. Its variants and budget fairness rules are unchanged. This development comparison is separate from that study, provider selection, training and any paid live pilot.


## Owned supplier-index retrieval comparison

`index_benchmark.py` compares BM25, locally supplied dense embeddings, reciprocal rank fusion and an optional bounded reranker on the same frozen corpus. It never downloads models or contacts suppliers. `supplier-index-fixture.json` has author-constructed synthetic labels, not independent pilot labels. Model files remain outside the repository; the implementation record contains pinned revisions and file hashes.

Use `--embedding-path /absolute/local/model` and optionally `--reranker-path /absolute/local/model` in an isolated environment with `fastembed==0.9.0`. Without those options, the script runs the lexical and scale fixtures only. The 10,000-passage latency workload is reported separately from the equal-corpus relevance comparison. Record hardware, cold start, RAM and full refresh/query/review effort. Do not infer market completeness or live suitability from fixture recall.

No embedding/reranking model is promoted by the initial refactor. Promotion requires independently reviewed cases, source/condition fidelity and a bounded runtime/dependency approval. The formal ACC held-out protocol is unchanged.

`acquisition_fixture.py --output /absolute/path/comparison.json` runs both collection routes against author-created public-page and archive fixtures. Run it from the backend environment (`uv run python ../evaluations/research/acquisition_fixture.py ...`). It compares hub-only documents with the added archive route, reports novel URLs and cumulative resource use, and checks original archive dates. It performs no network access and cannot establish independent supplier usefulness.


Automatic wider-web discovery has a separate offline engineering comparison:

```bash
uv run --directory backend python ../evaluations/research/automatic_discovery_fixture.py
```

It reuses the injected synthetic integration corpus and production selector, blocks live sockets, and writes `docs/governance/implementation/automatic-wider-web-discovery-2026-10-18/EVALUATION.json`. Hubs-only, archive-only and combined runs share the 500-request / 128 MiB envelope. The three authored labels prove acquisition composition only; they are not independent real supplier labels, market precision/recall, endpoint compatibility or affordable live operating cost. The real equal-budget comparison remains a separately permitted release gate. The older acquisition fixture is preserved as a historical parser/route regression; operators do not supply archive files for new automatic jobs.


## Optional hybrid experiment (current, 19 October 2026)

`hybrid_search.py` uses the actual native indexes, finite cache builder, exact cosine/RRF and passage selector. No network, language-model call, reranker or runtime database modification. Install `uv sync --extra dev --extra retrieval` in backend first and provision the exact [reviewed manifest](../../config/retrieval.example.json) locally. Keep mode BM25 in the application.

1. Prepare a permitted frozen copy using `hybrid_label_schema.json`: public documents and/or native directory template fields, independent blinded supplier grades 0–3 in each pool, exact evidence excerpts, family/near-duplicate groups and dev/test splits. Keep private snapshots/reports outside Git. Missing judgments remain unjudged. Target 20 dev and 30 held-out families, two paraphrases each, about 100 suppliers. Neither current fixture meets that target.
2. Freeze development calibration: `uv run --directory backend --extra retrieval python ../evaluations/research/hybrid_search.py INPUT.json --manifest ../config/retrieval.example.json --calibrate --output CALIBRATION.json`. This uses only dev queries/labels for floor selection. Do not edit the floor after looking at test results.
3. Run held-out comparison: same command with `--calibration CALIBRATION.json --output REPORT.json`. The frozen corpus and manifest hashes must match. Reports retain A old lexical, B deeper/common lexical, equal-token-window lexical, vector-only, hybrid/common and hybrid/old-context results under the same result/context limits. Source cutoffs are documents/records before supplier grouping, separately per pool.
4. Review family-clustered confidence, recall/precision/nDCG, unjudged candidates, context excerpt retention, missing collection coverage, build/rebuild resources and unknown costs. A report cannot promote hybrid. Final model grounding, exact-ID/name challenge results, independent source access/acquisition and full target-scale p95/cost still require separate evidence. Runtime remains BM25 with all live controls disabled.

`hybrid-search-fixture.json` is a deliberately tiny synthetic smoke/control dataset. Its real-encoder report under governance establishes execution only. It includes no private directory quality labels. Do not cite it as a market research result or use its calibrated floor as a production value. Historical `index_benchmark.py` experiments (including reranker candidates) remain dated research; they are not imported by the application hybrid path.

Scale probe: `uv run --directory backend --extra retrieval python ../evaluations/research/hybrid_scale.py --manifest ../config/retrieval.example.json --output SCALE.json`. It defaults to 10k/50k/100k windows and three warm samples, executes the actual public permission/search checkpoint with a real query encoder/tokenizer, and deliberately substitutes repeated fixture document vectors. It is not a neural build-cost or private-topology quality proof. The follow-up audit uses `--repeats 20`: public warm checkpoint p95 26.4 / 73.9 / 149.3 ms at 10k/50k/100k windows; cold 88.5 / 323.7 / 652.3 ms. It uses a preloaded query encoder and repeated synthetic document vectors. The multi-size process RSS includes fixture construction and is not query-only RAM. Current native permission resolution always precedes bounded memory-cache reuse; cold loads verify build-certified publication seals. See `docs/governance/implementation/hybrid-search-audit-2026-10-19/SCALE_PROBE_WARM.json`; the previous failed probe remains dated evidence. Real neural build costs, private topology, cold-model startup and target deployment must be measured separately. BM25 remains default.

Add `--fresh-query-encoder` to include fresh artifact verification and encoder initialization at each checkpoint. The audited 100k-window run (20 samples) recorded 835.2 ms first checkpoint and 278.9 ms warm p95, with all hybrid/no fallback. Its process RSS peaked near 1.02 GB including setup; this is not query-only RAM or cold filesystem/deployment proof. See `docs/governance/implementation/hybrid-search-audit-2026-10-19/SCALE_100K_FRESH_ENCODER.json`.

<!-- reranking-implementation-2026-10-19:start -->
## Role-contract binding candidate · 8 December 2026

The native evaluator's implementation digest now includes the exact active `backend/src/saqr/contracts/agent_roles.json` bytes alongside its existing Python, migration and project/dependency locks. The four-way comparison uses that same digest. A missing contract fails identity construction; changed bytes invalidate held-out calibration. Preserve earlier reports and calibrations as dated history. A fresh development freeze requires separately authorized, permitted inputs and custody; this candidate runs no study and grants no model provisioning, runtime promotion or source access. Independent labels, target measurements and complete study admission remain open. See [the independent NLP tools](../nlp/README.md#implementation-binding-candidate--8-december-2026).

## Native-preserving reranking comparison · current offline implementation

The historical `index_benchmark.py` and unreranked hybrid comparison remain separate baselines. `reranking.py` runs the approved native-preserving five-arm comparison against a **permitted, checkpointed frozen SQLite backup**. It clones privately, does not migrate/activate/build/relabel the original, blocks sockets and makes no language-model calls. Both native indexes, candidate preparation, scorer and delivery functions are reused. Private inputs, snapshots, calibration files and reports stay outside Git.

1. Provision the exact reviewed local scorer outside Git under `SAQR_RERANKER_ROOT/<manifest-id>` using [reranking.example.json](../../config/reranking.example.json); retain BM25/off in the application. The existing retrieval optional packages suffice. Use the native [label schema](reranking_label_schema.json), original source IDs/classes/rights/dates and exact condition-linked evidence. Supply independent blinded grades 0–3 in both pools; group families/paraphrases/near duplicates within dev/test splits. Target 20 dev/30 held-out families, two paraphrases each and around 100 suppliers. Unknown judgments are not negatives. A permitted source without a mapping is an input error, not an invented label.
2. On development queries, compare A current BM25/legacy; B BM25 depth20/common exact passages; C matched B+scorer; D hybrid/common; E matched D+scorer. Development-only F ordering-only and G passage-only isolate effects using the primary base. Choose/freeze `primary_base` as BM25 or hybrid before held-out analysis. Existing native vector caches and a reviewed embedding manifest are required for D/E; the harness never starts a build or treats unavailable hybrid as successful.
3. Freeze calibration, then test using the command pattern below. The full label protocol/snapshot, source/access database bytes, manifests, similarity floor and fixed limits must match. The executor selects only the requested split. Human blinding/provenance must still be independently verified; a metadata flag is not proof. Report files never promote a configuration.
4. Review paired family-clustered ranking gain, per-pool recall/precision non-inferiority, candidate ceilings, document cutoff and supplier grouping, six-tool/five-context losses, exact evidence, every fallback/unjudged/missed supplier and critical identity/negation/authority/freshness cases. Review actual CPU/pair tokens, cold/warm/lock/overrun times, infrastructure cost and target deployment separately. No independent real comparison has been supplied; the retained synthetic real-model report proves execution only.

```bash
uv run --directory backend --extra retrieval python ../evaluations/research/reranking.py --snapshot /private/frozen.db --case-id CASE --actor OPERATOR --labels /private/labels-dev.json --manifest ../config/reranking.example.json --embedding-manifest ../config/retrieval.example.json --floor 0.1 --calibrate --output /private/calibration.json
uv run --directory backend --extra retrieval python ../evaluations/research/reranking.py --snapshot /private/frozen.db --case-id CASE --actor OPERATOR --labels /private/labels-test.json --manifest ../config/reranking.example.json --embedding-manifest ../config/retrieval.example.json --floor 0.1 --calibration /private/calibration.json --output /private/report.json
```

The two label files must be identical except top-level `split` (`dev` then `test`); they contain the same fixed complete grouped protocol. `0.1` is an example existing vector floor, not a production recommendation: select it using development evidence and freeze it. Omit the embedding manifest/floor to evaluate BM25 arms only; hybrid is reported unavailable. The CLI rejects an in-repository report unless both its provenance declares synthetic data and its original native case is a development fixture. Real records are never converted to fixtures to obtain application output.

Actual local scale command: `uv run --directory backend --extra retrieval python ../evaluations/research/reranking_scale.py --embedding-manifest ../config/retrieval.example.json --reranking-manifest ../config/reranking.example.json --sizes 10000 50000 100000 --repeats 20 --output /private/scale.json`. It scores actual CPU pairs; document vectors remain repeated synthetic fixtures. The final follow-up public probe has warm checkpoint p95 597.9 / 648.1 / 637.3 ms at 10k/50k/100k windows with no fallbacks across 63 searches. Added-stage p95 576.5 / 565.5 / 454.1 ms still misses the 250 ms target, and 100k cold took 1,135.2 ms. Short two-pool/80-pair timing (72.6 ms p95) does not clear those gates. The earlier failure remains dated evidence. Costs remain unpriced, not zero. See [implementation evidence and release gates](../../docs/reviews/2026-10-19-reranking-implementation/index.html#tests). BM25 stays default, reranking off, live operations disabled.

Follow-up audit: calibration now includes `scoring_protocol.implementation_digest` for the exact evaluation/retrieval/delivery/native-store implementation. A code change requires a new development freeze before held-out use; earlier calibration files are historical. Focused checks use `uv run --directory backend pytest -c pyproject.toml ../tests/integration/test_reranking.py ../tests/security/test_reranking_access.py ../tests/unit/test_reranking_contracts.py ../tests/unit/test_reranking_evaluation.py`. Final audit and fresh actual-model measurements: `docs/governance/implementation/reranking-audit-2026-10-19/`.

The final `docs/governance/implementation/reranking-audit-2026-10-19/durable_mixed_probe.py` is runnable with the backend environment and both provisioned model roots. It builds actual fixture vectors and measures twenty warm leased searches plus a first search, including two collections, native permissions, actual scoring and durable reservations/batch writes. Warm leased-step p95 **1,214.7 ms**, all **42/42 pool rankings fallback**: a failed performance gate. Up to 80 pairs are prepared; late work may stop before all are dispatched. It preserves known/uncertain counts; no promotion or live operation. The fixture query encoder is already loaded for builds. Full report: `DURABLE_MIXED_PERFORMANCE.json` in that audit folder.

The 20 October repair uses direct local ONNX inference and validates its actual full arrays, input/output types and raw scores. Historical conformance scripts now use a separate FastEmbed reference session for parity, without rewriting their retained result logs. The current `reranking-performance-2026-10-20/conformance_probe.py` accepts `--manifest` and `--output-dir`; its durable mixed-pool probe accepts `--manifest` and `--output`. All reports remain synthetic engineering evidence. Re-freeze development calibration after implementation changes. Alternative graph/8-bit artifacts remain unintegrated outside application model roots. The subsequent approved full-precision TinyBERT candidate is described below; neither family has been promoted.
The approved TinyBERT candidate uses `config/reranking-tinybert.example.json` without changing defaults or the MiniLM example. Current probes are in `docs/governance/implementation/reranking-tinybert-2026-10-20/`. Its conformance reference is an independent ONNX session/tokenizer on the same pinned graph, not FastEmbed (which does not catalogue this TinyBERT candidate) or a quality oracle. Use the existing five matched native arms and re-freeze development calibration after implementation changes. The authored fixture regressed against unreranked hybrid; it is not independently judged and cannot select/promote a model. The native mixed-pool warm timing passed locally; retain the initial cold setup outlier and public-scale substitutions. Keep independent 20-dev/30-held-out grouped families, source/critical-evidence review, target-host latency/full cost and separate promotion/live approval as unmet gates.

The TinyBERT audit fixes frozen evaluation time-only candidate/dependency expiry outside stale snapshots and bounds guard/checkpoint SQLite waits. Development calibration must be re-frozen because the implementation digest changes; the new authored dev/test reports are engineering evidence only and still show regression/missing independent labels. Use probes in `docs/governance/implementation/reranking-tinybert-audit-2026-10-20/`. The shared snapshot baseline remains immutable; exact reviewed successors and generated-cache exclusions live in the audit receipt/test helper. No blanket source exemption, rebaselining from the live tree, quality promotion or live activation is allowed.

<!-- reranking-implementation-2026-10-19:end -->

## R6 Scholar benchmark · 17 November 2026

`benchmark.py init --workspace /private/r6-nlp` creates empty R6 Scholar templates. Use the same check, snapshot, blinded review and four-way comparison commands below. The R6 label scope is bound into the development freeze. Both the case and the index must use Research Robotics, Abu Dhabi and English, and the index purchase must be `R6 Scholar robot arms`. Use an approved frozen snapshot and register permissions and independent judgments before evaluation. The metadata-only inventory command below describes the historical photography pilot.

## Historical Dubai photography benchmark tools · approved 20 October 2026

Use `benchmark.py` for **init → check → labels → explicit native snapshot → reviews → apply-reviews**. All preparation/intake/review/real reports live outside every Git checkout. Files are created without overwriting existing data. These commands start no application, crawl, model download, import or supplier contact. Native records/source profiles and actual case grants must already support reuse; template names/permissions grant nothing. The current inventory is a local owner metadata review, not a case-reuse authorization.

`benchmark-templates/intake.json` is empty; `field-guide.json` gives every input header, null/grade/date semantics and row shapes; `protocol.json` records the future freeze, custody, targets and operating assumptions. No initial supplier, human grade or configuration is invented. `labels` compiles a **draft**, leaves unknown grades absent and provenance false, and must be checked against native source IDs. `reviews` randomizes every eligible supplier for each request using original native sources, without methods/ranks/scores or existing grades. Keep the separate custodian key private. `apply-reviews` binds request/source hashes, requires reviewer/date/reason for grades, validates exact evidence and refuses conflicting ratings. Retain both original reviews and a human adjudication. A declared independence flag is never verification.

The current `reranking.py` evaluator retains its original A–E arms and adds **W_window_lexical**, using the same reviewed encoder token windows on the native permitted inventory. It does not import real evidence through the older fixture harness. Paired reports include D versus B and W, E versus D and the secondary C versus B; no post-test winner selection. Existing document-cutoff metrics stay intact. New diagnostics expose duplicate supplier slots, fully judged eligible denominators, tool/context losses and missing exact critical facts. No matches never means no suppliers exist. Missing native caches remain unavailable, not successful hybrid. Existing explicit finite `EmbeddingBuilds` work must prepare reviewed caches before the final freeze; no benchmark query builds them.

```bash
uv run python ../evaluations/research/benchmark.py init --study dubai-photography --workspace /private/benchmark
uv run python ../evaluations/research/benchmark.py check --intake /private/benchmark/intake.json --output /private/benchmark/gaps.json
uv run python ../evaluations/research/benchmark.py labels --intake /private/benchmark/intake.json --output /private/benchmark/labels-draft.json
uv run python ../evaluations/research/benchmark.py inventory --database /path/to/current.db --output /private/inventory.json
uv run python ../evaluations/research/benchmark.py snapshot --database /path/to/current.db --output /private/frozen.db
uv run python ../evaluations/research/benchmark.py reviews --snapshot /private/frozen.db --labels /private/benchmark/labels-draft.json --case-id CASE --actor OPERATOR --workspace /private/review
uv run python ../evaluations/research/benchmark.py apply-reviews --reviews /private/review/review-pack.json --key /private/review/custodian-key.json --labels /private/benchmark/labels-draft.json --output /private/labels-reviewed.json
```

Use the native calibration/test commands above with the pinned `config/reranking-tinybert.example.json` and the same final snapshot. The custodian holds the full sealed label package: calibration currently hashes all label bytes but executes only development requests. A checksum is not proof that developers never saw test answers. Changes to code/corpus/config/labels invalidate calibration. Original source dates/unknowns and real/fixture classes cannot be relabelled to make the comparison work. A stopped/unconfirmed case or nonexistent source mapping needs review first.

Separate timing, using **development requests only**, existing native cache and already provisioned model roots:

```bash
uv run python ../evaluations/research/benchmark_timing.py --snapshot /private/frozen.db --labels /private/labels-dev.json --case-id CASE --actor OPERATOR --manifest ../config/reranking-tinybert.example.json --embedding-manifest ../config/retrieval.example.json --floor REVIEWED_DEV_FLOOR --executions 200 --fresh-processes 10 --seconds 600 --output /private/timing.json
```

One process executes one arm. Fixed randomized process order, unchanged two-thread models, explicit first pass, same native copy/cache across repeated warm passes, raw per-query samples and setup/full harness wall times are retained. Whole-pool fallbacks/unavailable attempts and process timeouts remain visible; uncertain interrupted work is not retried. Missing or failed samples cannot pass latency. A fresh process is not necessarily a cold machine. This is search/passage-delivery timing, not complete application saved-action latency; target concurrency/deployment, full source acquisition, reviewer effort and infrastructure costs remain separate. The report never promotes anything.

The current app has only demo directory/public-index data, one historical proposal with a photography line item and one incomplete photography request. Those are leads, not a ready real benchmark. See [current implementation and exact missing data](../../docs/reviews/2026-10-20-dubai-photography-benchmark-tools/index.html). BM25 default, reranking off, live operations disabled. Formal ACC protocol and locked Master status remain unchanged.

## Four-way Dubai photography comparison · 20 October 2026

Use `benchmark_compare.py` for the approved **BM25, hybrid without reranking, hybrid + TinyBERT-L2 and hybrid + MiniLM-L6** comparison. Both existing pinned manifests and the native evaluator are reused. BM25 in the four-way table is the matched B arm with common exact passages; A remains the unchanged operational BM25 reference in each native report. W (equal-window lexical) and C (BM25 + scorer) remain controls. Eight results are documents/records, not necessarily eight suppliers.

```bash
uv run --directory backend --offline python ../evaluations/research/benchmark_compare.py --snapshot /private/frozen.db --labels /private/labels-dev.json --case-id CASE --actor OPERATOR --tinybert-manifest ../config/reranking-tinybert.example.json --minilm-manifest ../config/reranking.example.json --embedding-manifest ../config/retrieval.example.json --floor REVIEWED_DEV_FLOOR --output /private/four-way-dev.json
```

Review development results and explicitly choose `none`, `tinybert` or `minilm`. Re-run the command with `--calibrate --preferred-candidate CHOICE` and a new output `/private/four-way-calibration.json`. Then use the same snapshot, mappings, original classes/dates/rights, exact query wording, both scorer manifests, encoder/floor and implementation with test labels and `--calibration /private/four-way-calibration.json`. Do not supply a new candidate choice on the test run. Both models are reported; the primary confirmatory candidate is frozen on development data. Hashes bind inputs but cannot verify human custody, independence or absence of test-answer exposure.

The coordinator rejects swapped models, mismatched tokenizer/package/input limits, different source/candidate/prepared-pair hashes, changed base delivery and changed snapshot/label/model/code identity. Exact result rows remain private. Missing comparisons, fallbacks and unjudged suppliers stay visible. The model-neutral single-scorer comparison is named `reranker_vs_hybrid`; reports record the exact manifest digest. MiniLM's previous CPU timing failure and TinyBERT's authored quality regression remain historical evidence, not reasons to drop either arm or alter its labels.

For isolated four-arm timing, use the existing timing command with TinyBERT as `--manifest` and add `--minilm-manifest ../config/reranking.example.json`. All four arms use separate processes in seeded order, 200 warm executions plus ten fresh-process starts each by default, within the original finite total allowance. Input/code hashes are checked before/after processes; TinyBERT and MiniLM summaries never merge. Reports checkpoint atomically outside Git with mode 0600. Partial coverage, late/failed/fallback work cannot enter clean latency summaries. Model load, first pass and harness/process wall time remain separate. Both rerankers retain the same one-second cooperative scoring fence and five-second query deadline; slow MiniLM scores are discarded and count as fallback, not successful quality improvement. Fresh processes do not prove cold target-host or concurrency performance.

A completed execution is not a quality pass. Existing targets remain +0.05 hybrid recall gain versus matched lexical controls and +0.03 reranking nDCG gain, with paired-family uncertainty, both-pool non-regression and exact critical evidence. The paired MiniLM-minus-TinyBERT report is descriptive; never select a new winner after viewing test results. Independent judgments, around 100 suppliers, 20 development/30 held-out families, target latency and full costs remain required. Keeping no reranker is a valid outcome. **BM25 remains default, reranking remains off and live operations remain disabled.**

### Four-way follow-up audit corrections

The current timer runs exactly `--executions` warmed requests after one complete first pass over development queries; it no longer rounds up to extra full passes. Both the worker and parent verify the exact query/pass sequence. The two permitted collections share one fresh query encoding. Current native rights and time-based eligibility are rechecked around dispatch; source-policy, publication seals and cache rules still apply. Candidate fingerprints reuse passage preparation, avoiding an extra tokenizer pass.

The original five-second deadline covers the whole isolated timed request, including both collection searches, encoding, scoring and delivery. The original total job deadline is forwarded to each worker, including setup and its read-only copy. The optional scoring stage keeps its existing one-second fence and pair limits. Synchronous calls cannot be hard-cancelled at those internal fences: discard late output, retain failed query times and known/uncertain scoring usage, and report incomplete execution. The parent can stop its own subprocess at the total job deadline; no uncertain work is automatically replayed. A directly invoked worker also obeys its finite `--seconds` allowance. Snapshot copying uses the existing at-most-30-second read-only backup allowance rather than an unbounded SQLite backup loop. Complete harness/process time remains separate from search/delivery time.

Native labels must be finite, typed and internally consistent: no duplicate JSON keys, string-valued boolean flags, unmapped supplier/pool IDs, duplicate condition evidence or invented excerpts. An exact evidence excerpt must occur in its permitted original native source. A source excluded by current rights/scope is an input/authority stop, not a retrieval false negative. Unknown grades and unknown dates remain unknown. These checks establish input fidelity, not independent human judgment or source truth.

Fresh frozen guards now include case status/scope, active brief version, real/fixture class and active configuration. Changes stop diagnostic publication even when corpus revisions alone do not change. The evaluation implementation digest has changed: **re-freeze development calibration before held-out use**. Old reports and calibrations remain dated history. BM25 default, reranking off and all live operations disabled; no new model, dependency, service or runtime setting.

The four-way freeze now uses `four-way-calibration-v2`: an integrity digest covers the frozen input identity, both scorer protocols and the explicit development candidate decision. Changed choices/protocols and older unbound calibrations are rejected before held-out model execution. A checksum detects accidental edits; it does not authenticate the custodian or prove independent review.

### Authored completion exercise · 20 October 2026

This is an optional **synthetic engineering exercise**, not the real Dubai benchmark. `synthetic_completion.py` has no ERP/runtime-database argument: it creates a fresh private workspace, ten authored requests (five development, five procedural test), twenty fictional suppliers, exact native source mappings, fixture-only cases/permissions and finite local vector-build receipts. It refuses an existing workspace or any output inside a Git checkout. It blocks network access and reads only the already provisioned, exact reviewed encoder; no download. Preparation has an original 120-second allowance and preserves partial artifacts if it fails.

From the repository root, after explicitly setting the existing `SAQR_EMBEDDING_ROOT` to the provisioned local artifact directory:

```bash
PYTHONPATH=backend/src backend/.venv/bin/python evaluations/research/synthetic_completion.py --workspace /absolute/private/fresh-exercise
```

The resulting `execution-pack.json` supplies the native actor/case/floor and frozen snapshot for the existing `benchmark_compare.py` and `benchmark_timing.py` commands above. Set `SAQR_RERANKER_ROOT` to the already provisioned pinned TinyBERT/MiniLM directory; never use unreviewed alternate weights. Compare development arms, freeze both protocols with candidate `none`, then exercise the authored test split. Time the four arms separately with the existing 200 warm requests / ten fresh starts / finite 600-second job. Partial, late, uncertain or fallback outcomes remain explicit.

Grades come from the scenario author and both splits are known to that author. They prove neither independent relevance nor held-out generalization. Twenty fictional suppliers / ten authored families do not satisfy the real ~100-supplier / 50-family or Master study requirements. Real-model local scoring is separate from validating the main language model. No ERP supplier is edited, shared, qualified or marked reviewed. **BM25 default, reranking off, live disabled.**

The completion self-audit extended the frozen implementation digest to native access rules and encoder/build code. A change in any of those dependencies requires fresh development calibration and timing. The authored v1 reports remain superseded history; v2 results use the corrected fingerprint. The actual permission/ranking algorithms and thresholds are unchanged.

### Completion follow-up audit · 21 October 2026

The approved local completion exercise is engineering evidence only. The owner CLI now rejects multiply linked databases, non-regular/aliased/broken-symlink SQLite sidecars before opening them. Operator inspection/grant/revoke perform a read-only current-schema preflight and recheck it in the native role/audit transaction; they never migrate foreign/older/newer databases. Init/reset retain their existing explicit setup behavior; no real role was assigned.

Synthetic preparation rechecks its original 120-second allowance after model setup, snapshot return, label writes and success-manifest publication. Late success manifests are removed while partial inputs and known native build receipts remain inspectable; synchronous work is not claimed hard-cancelled. Frozen comparisons bind the complete local Saqr Python tree, evaluation Python files, migration SQL and dependency/project locks. New modules are included automatically; no models are loaded by fingerprinting. Earlier freezes are superseded, never silently reused. Keyword and vector inventory now both treat a future check as needing refresh, including after clock rollback.

The current audit, exact scope and verification are at `docs/governance/implementation/completion-audit-2026-10-21/`; the [single completion register](../../docs/reviews/2026-10-20-saqr-completion-plan/index.html#audit-2026-10-21) keeps authored execution separate from real evidence gates. BM25 remains default, reranking off and all live controls disabled. The actual 616 remain private/Needs review; no credentials, grants, source approvals, model calls, contacts or purchases changed.
