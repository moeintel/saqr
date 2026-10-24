# TinyBERT · approved offline candidate · 20 October 2026

The user approved the bounded additional local model candidate. BM25 stays default, reranking stays off and all live operations stay disabled. Neither model is promoted. MiniLM's existing manifest, files and example remain unchanged.

## Exact change

The existing reranker contract accepts `Xenova/ms-marco-TinyBERT-L-2-v2` as well as MiniLM and requires matching model/repository lineage. `config/reranking-tinybert.example.json` pins immutable revision `b76bb5e1fefd66aa36cd108622d768e86c015ff1`, the six previously reviewed file hashes and existing dependency versions. Its top-level mode is BM25 and reranking is off. Files were copied from the separately verified review folder into a read-only folder under the existing local reranker root. No new downloads, dependencies, driver, service, migration or runtime configuration changes were needed.

## Engineering evidence

881 backend tests, 70 focused reranking tests and 498 scoped frontend tests passed. Frontend check/build passed. The shared checkout passed check/build with 517 tests passing and one dated preservation assertion rejecting newer approved backend bytes; see `SHARED_CHECKS.json`. The other agent’s historical test/approval record was preserved.

- Actual 80-pair mixed private/public flow: 228.9 ms warm stage p95; 240.7 ms checkpoint; 315.8 ms complete leased step. No fallback across 42 collection runs; all 80 pairs were recorded as known in ten batches per action.
- Public 10k/100k-window probes: 116.4/212.8 ms warm checkpoint p95. They used 40/31 scoring pairs and repeated fixture vectors; real private topology and neural corpus-build costs are not proved. Peak process RSS about 1.07 GB includes fixture construction and both local models.
- First conformance load: 1,485 ms. Ten later fresh process starts: 70–90 ms. OS caches were uncontrolled. Preserve the first outlier and do not claim a cold target-host guarantee.
- Actual full-array input/output parity, Unicode/tail identifier/negation preservation and oversized-input rejection passed. A separate ONNX/tokenizer reference uses the same graph; this is plumbing proof, not model-quality proof.
- A small complete durable flow reached atomic Qualification handoff while leaving qualification unknown. Disabled startup/API health and candidate-example validation passed with all optional model imports and sockets blocked.
- The two-query authored ranking fixture regressed against unchanged hybrid: macro nDCG difference about −0.022. It has no independent labels, and no tuning/promotion followed. Both development and held-out synthetic reports retain their missing-quality gates.

The actual TinyBERT native-permission race also passed: revocation immediately after inference stopped the next dispatch/publication and preserved known usage; no ranking or handoff was published. See `NATIVE_ACCESS_RACE.json`.

## Reproduce

Run from `backend` with the already reviewed `SAQR_RERANKER_ROOT` and `SAQR_EMBEDDING_ROOT`. Nothing provisions or downloads missing models.

```sh
uv run --offline python ../docs/governance/implementation/reranking-tinybert-2026-10-20/conformance_probe.py
uv run --offline python ../docs/governance/implementation/reranking-tinybert-2026-10-20/durable_mixed_probe.py --manifest ../config/reranking-tinybert.example.json
uv run --offline python ../docs/governance/implementation/reranking-tinybert-2026-10-20/durable_action_probe.py
uv run --offline python ../docs/governance/implementation/reranking-tinybert-2026-10-20/startup_input_probe.py
uv run --offline python ../docs/governance/implementation/reranking-tinybert-2026-10-20/no_optional_probe.py
uv run --offline python ../docs/governance/implementation/reranking-tinybert-2026-10-20/access_race_probe.py
uv run --offline python ../evaluations/research/reranking_scale.py --embedding-manifest ../config/retrieval.example.json --reranking-manifest ../config/reranking-tinybert.example.json --output ../docs/governance/implementation/reranking-tinybert-2026-10-20/PUBLIC_SCALE.json --sizes 10000 100000 --repeats 20
```

Use this candidate conformance probe for TinyBERT. Earlier dated MiniLM probes use an independent FastEmbed reference that does not catalogue TinyBERT; their original results remain history.

## Still required

Independent blinded real sourcing judgments, 20 development / 30 held-out grouped families, around 100 suppliers, matched source/passage/order controls and critical evidence are not supplied. Target-host cold behavior, realistic private topology, concurrent load, full costs, model validation and deployment/release rehearsal remain gates. Reports cannot change configuration. Current proposal status, buyer authority and all source/evidence/qualification controls remain unchanged.

The full raw public-scale report is preserved outside Git; its digest/location are in `PUBLIC_SCALE.json`. Repeated synthetic source/score/window arrays are replaced by per-sample counts/digests. All 42 samples, timing, pair usage, fallback and limit fields remain. Passing TAP details are similarly summarized; original raw transcript digests are in `FULL_LOG_HASHES.json`.
