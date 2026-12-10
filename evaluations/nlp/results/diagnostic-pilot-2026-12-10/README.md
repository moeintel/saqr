# Completed diagnostic pilot · 10 December 2026

This folder preserves one completed local CPU run on the existing authored fixtures. It is not the original R6 study, held-out evaluation, independent human review or native operational qualification. All original labels and saved rule predictions are unchanged. No alternative gold was assigned.

`result.json` contains all 40 rankings, 10 quotation outputs, 30 paired query differences, aggregate arithmetic, AI review and dispatch events. `events.jsonl` is the original append-only event file. `review.json`, the original prompt/response, validation and disagreements preserve all 140 source-linked AI decisions. Dated preparation fields in the frozen protocol and pre-run review records describe their event time; this run receipt does not rewrite them.

| Method | Document Recall@3 | Binary nDCG@3 | Full-ranking MRR |
|---|---:|---:|---:|
| BM25 | 0.6000 | 0.5631 | 0.5500 |
| Hybrid | 0.8000 | 0.6893 | 0.6843 |
| Hybrid + TinyBERT | 1.0000 | 1.0000 | 1.0000 |
| Hybrid + MiniLM | 0.9000 | 0.9000 | 0.9250 |

Quotation exact accuracy is 16/20 versus 19/20; correct nulls are 4/8 versus 8/8. The two retained reference disputes concern query-1/exhibition relevance and the applicability of the 500-unit threshold in quotation e4. Exact scalar agreement does not resolve that condition-scope problem. `INTERPRETATION.json` records negative examples and the weak lexical baseline limitation.

The assistant was OpenAI Codex in the same chat that assisted the protocol, implementation and report. It saw labels and historical predictions, was neither blinded nor independent, and its exact served model revision was unavailable. The 10 photography queries/documents and five furniture quotations are exposed synthetic development examples. They do not support population inference, real-supplier accuracy or a confidence-based model-superiority claim.

## Inspect without inference

Read the JSON and compare SHA-256 values in `MANIFEST.json`. Fixture sources and pinned model manifests remain at the paths recorded in the protocol. The result includes the complete per-query rankings, so every reported metric can be recomputed without model weights. Do not rerun a closed allowance.

## Reproduce in a disposable checkout

Follow `backend/README.md` for the Python/SQLite prerequisites and dependencies. Obtain model files separately from the exact Hugging Face revisions linked in the three manifests; verify every expected file hash. The encoder parent contains `minilm-l6-v2-d1395466`; the reranker parent contains `tinybert-rerank-b76bb5e1` and `minilm-rerank-a0914435`. No model files or private runtime are bundled here. Downloading/provisioning is a separate setup step, never a pilot fallback.

In a disposable checkout with the exact source identity, use an absolute new private output directory outside Git and pass this published `review.json` as an absolute path. A separate finite execution authorization is required in the Saqr workspace. This example grants none:

```sh
PYTHONPATH=.:backend/src backend/.venv/bin/python -m evaluations.nlp.diagnostic_pilot run \
  --review /absolute/checkout/evaluations/nlp/results/diagnostic-pilot-2026-12-10/review.json \
  --output-dir /absolute/private/new-anlp-run \
  --embedding-root /absolute/local/encoder-parent \
  --reranker-root /absolute/local/reranker-parent --seconds 600
```

One pass used 20 encoded texts, 200 reranker pairs and 10 rule outputs; it completed in 1.3104 seconds against a 600-second fence, with no retries, external calls or downloads. This is a batch elapsed time, not p95 latency. Local compute and assistant costs are unmeasured. The receipt provides no runtime promotion, live-case, collection, sending or further inference authority.
