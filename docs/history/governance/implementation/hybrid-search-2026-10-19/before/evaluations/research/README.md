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
