# Reranking performance repair · 20 October 2026

The same-weight loader repair is verified. Long-passage MiniLM latency is **not resolved**. BM25 stays default, reranking stays off and live operations stay disabled.

## What changed

The existing six-file MiniLM artifact is loaded directly through the existing ONNX Runtime. Actual inference receives the exact arrays checked for the full pair. Batch/byte/token bounds and finite float32 output shape are explicit. Model setup checks its remaining allowance. Two CPU threads, all permissions, work receipts, publication deadlines and delivery limits remain unchanged.

`SCORER_CONFORMANCE.json` proves raw-score parity against a separate original FastEmbed session. `DURABLE_ACTION_CONFORMANCE.json` proves a small actual SQL-backed flow through final review and atomic handoff, with qualification unknown. `NO_OPTIONAL_RUNTIME.json` blocks all four optional model imports and network during API initialization/health.

## Results and limits

- Backend: 876 passed. Focused reranking: 65 passed. Scoped frontend: 498 passed; check/build passed.
- Shared checkout: frontend check/build passed; 517 tests passed and one concurrent historical-checksum assertion failed. The asserted workflow is unchanged by this task and already differs in merged base PR75. That separate test/approval record is preserved; see `SHARED_CHECKS.json`. All 95 backend source files match the fully tested isolated checkout.
- Direct checked MiniLM prototype: 1,056.1 ms p95 for 80 diverse 320-token passages, 20 samples.
- Actual mixed private/public action: 1,121.8 ms warm p95. All 42 pool runs correctly restored base output after their allowance; known work remained recorded.
- TinyBERT raw prototype: about 100 ms. Reproducible prototype including exact-input checks: 139.6 ms p95. This family is **not accepted by application contracts**, not provisioned into the runtime model root and not integrated or promoted. Explicit bounded approval is pending.
- Quantized/fused MiniLM and smaller batches did not fix the target. Their artifacts remain outside the runtime model root.

These authored fixtures prove execution and fallback behavior. They do not prove sourcing quality, target deployment, cold filesystem behavior or full cost. The complete sourcing case and live language-model latency are excluded from these timing probes.

## Reproduce without network

Run the three named probes with the backend environment and already reviewed local artifacts. All inference sockets are blocked. Only temporary fixture databases are written; runtime databases are never used.

```sh
uv run --offline python ../docs/governance/implementation/reranking-performance-2026-10-20/no_optional_probe.py
uv run --offline python ../docs/governance/implementation/reranking-performance-2026-10-20/conformance_probe.py
uv run --offline python ../docs/governance/implementation/reranking-performance-2026-10-20/durable_action_probe.py
uv run --offline python ../docs/governance/implementation/reranking-performance-2026-10-20/durable_mixed_probe.py
```

Set `SAQR_RERANKER_ROOT` and `SAQR_EMBEDDING_ROOT` to already provisioned reviewed local roots for the model probes. Nothing downloads missing artifacts.

`scorer_timing_probe.py` is an independent review tool. Supply `--config`, `--folder` and `--output` explicitly. It hash-checks the local files and package versions, consumes exact full pairs and measures 20 runs of 80 diverse 320-token passages using batches of eight and two CPU threads. It can test a proposed artifact without accepting that family in the application. No report changes application configuration.

## Still required

Current MiniLM latency misses the promotion targets. The separate smaller-family proposal requires explicit approval before application integration. Any approved candidate still needs full native-flow timings, independent blinded grouped dev/test relevance, critical-evidence challenges and target-host cost/deployment validation. Promotion and live release require separate decisions. No engineering test grants supplier, source or purchase authority.

Full raw transcripts remain in the external review backup; `FULL_LOG_HASHES.json` records their original digests. Committed check transcripts omit passing TAP case details and normalize trailing whitespace. Counts and the remaining shared-checkout failure are retained.
