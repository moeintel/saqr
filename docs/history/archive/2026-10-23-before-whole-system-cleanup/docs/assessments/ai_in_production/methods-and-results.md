# Production methods and actual local results

## Reproduce

```bash
cd backend
uv run pytest
cd ../..
PYTHONPATH=backend/src backend/.venv/bin/python evaluations/system/run.py
```

Results are written to `evaluations/system/results/local_replay_results.json`.

## What the tests exercise

- Durable case and requirement/quotation versions.
- Mandatory gate, missing-charge and buyer-authority behavior.
- Seven ACC responses and recorded intervention path.
- Delayed supplier event, duplicate-event idempotency and stop.
- Transactional outbox and uncertain-send reconciliation.
- Restart persistence, backup restoration and transaction rollback.
- Cross-case evidence isolation.
- Missing/malformed model and unsupported parser failure.
- Real API routes and local browser assets.

## Actual structured-replay result

Run timestamp: `2026-10-06T00:05:19+00:00`.

| Measure | Result |
|---|---:|
| Cases | 25 |
| Execution | Single-process local |
| Elapsed processing time | 0.5694 s |
| Throughput | 43.9023 cases/s |
| Case latency p50 | 20.6904 ms |
| Case latency p95 | 24.0720 ms |
| Peak resident memory | 53.9375 MB |
| SQLite database size | 655,360 bytes |
| Outbox queue | 25 → 20 → 15 → 10 → 5 → 0 |
| Duplicate events ignored | 25/25 |
| Cases visible after restart | 25/25 |
| Cases visible from copied backup | 25/25 |
| Deliberate transaction rollback | Preserved all cases |
| Runtime model calls/cost | 0 / 0 |

These results are actual local measurements from labelled structured fixtures. They do not measure external provider latency, concurrent multi-process load, GPU inference, availability over time, supplier waiting time or beta-user outcomes.

## Controlled replay and beta procedure

1. Freeze code/config/data versions and the expected event sequence.
2. Replay known structured inputs, including delay, duplicate, malformed, stale and uncertain outcomes.
3. Confirm audit trail, no duplicate external action, recovery and decision correctness.
4. Shadow real permitted cases without sending messages or influencing decisions.
5. Only after authorization, run a limited sandbox/pilot with named recipients, mandate, stop condition and incident owner.

## Full controller study readiness

`evaluations/acc/variants.json` preserves the four arms and controls. The comparison has not run: authentic grouped cases, frozen protocol, runtime model access and approved budget are absent. No ACC-superiority claim is made.

## Revised planned evaluation · 19 October 2026

This paragraph records the revised proposal, not additional measured results. The updated course question is: Can Saqr’s five-agent sourcing service be deployed and operated reliably under increasing workload, delayed supplier replies, changing requirements and process failures, while preserving buyer authority and meeting defined quality, latency, throughput and total cost limits?

Use controlled structured-event replay with a fixed language component to isolate workflow faults, and real model calls to measure model-facing quality, structured-output failures, latency and cost. The revised proposal §§6–10 specify workload/failure/recovery checks, role and buyer-authority boundaries, deployment/release responsibilities and full-cost accounting. The formal ACC question, 40-episode split and 240-main-run design remain unchanged. Authentic access, independent labels, acceptance limits, one validated model and target-host rehearsal remain prerequisites. The 6 October measurements above remain zero-model fixture evidence; no buyer benefit, SAP superiority or live readiness follows from them.
