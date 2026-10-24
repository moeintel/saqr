# Saqr operating and recovery runbook

Current account · 23 October 2026. [Status](implementation-status.md) reports measured evidence; [Master v2.6](reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md) defines the approved proposal. This guide does not authorize a new live action or trial.

## Inspect before starting

1. Check existing API/worker services and the approved instance/configuration. Do not restart a working trial or create duplicate workers.
2. Use `just status` for the development launcher. It reports only its API/case-worker processes and API health; it is not a complete research-service monitor.
3. Inspect protected runtime status through an authenticated session for configured identity, model and action state. Do not print secrets or private records.

## Development launcher

From the repository root, `just setup` prepares the environment and `just dev` starts API plus ordinary case worker. It loads the ignored root `.env`; direct backend commands do not. Open `http://127.0.0.1:4310`.

`GET /api/health` reports API health and identity configuration. It does not prove model availability, research-worker capacity, source readiness, durable drain or production readiness. The launcher must say API health passed, not that the whole system is ready.

`Ctrl+C` in that launcher or `just stop` stops its two managed services. It does not supervise other separately launched worker modes or prove cancellation of an already dispatched remote request.

## Worker modes

| Mode | Responsibility | Operating boundary |
|---|---|---|
| Default case worker | Durable case recovery and sandbox outbox | Reconcile uncertain effects before another delivery |
| Research `--mode research --queued` | Resume saved authorized research | Existing parent/version/rights/deadline/allowance; no new recurring job |
| Collection `--mode collection` | Explicit finite permitted public acquisition | No model/private case/mailbox; original finite job bounds |
| Retrieval `--mode retrieval` | Explicit finite encoder/cache work | Reviewed local artifacts, native rights, sealed publication and cumulative usage |

The CLI's explicit-job and queue flags determine admission; review `worker.py` before changing service wiring. The checked-in Compose file currently starts only API and case worker. Complete target-host supervision, readiness/drain and resource rehearsal are planned B03/B04 work, not established deployment behavior.

## Identity and configuration

- **Local username mode:** loopback-only, single process, existing personal account/session. OS-owner TTY setup/reset only; never enter passwords in command arguments, environment, chat or logs. No copied case/Operator grants.
- **Development mode:** clearly labelled loopback identity for development fixtures. It is not the local personal-login mode and cannot be used for shared hosting.
- **Production/OIDC path:** configured issuer/client/redirect/secret, secure cookie and target HTTPS are required. Native role and case grants remain separate. Target-host operation is unproven.
- **Configuration:** use reviewed versioned activation. Do not copy a private config into Git, widen access, or infer live state from `config/current-scope.json`.

## Confidential data and model services

Permission to open a case does not approve sending its contents to an external model service. Market Research has a local-only private-context boundary; generic AI writing/chat can include case evidence in provider requests. Until the data owner approves and code checks which data may be sent, for what use and to which service, use only permitted constructed or appropriately redacted inputs, as Master §10 requires. The common check before a provider call, including limiting the fields sent, is still missing.

## Backup and recovery

1. Coordinate all writers for the affected instance: API, case/research/collection/retrieval workers and any authorized job. Record active/uncertain work before stopping. A graceful drain is still planned; stopping a process does not cancel remote work.
2. Use SQLite's backup API for a consistent database snapshot including WAL state. Preserve documents, receipts, sandbox mailbox/outbox and the exact code/configuration in a restricted coordinated backup. Do not copy only the main database while WAL writers are active.
3. Restore into an isolated target with external effects disabled. Verify integrity/foreign keys, versions, evidence, access, usage and known/uncertain actions. Forward-only migrations require the coordinated backup for data rollback.
4. Reconcile any uncertain provider effect before retry. Recheck current source, access, scope, model/configuration, parent deadline and allowance before resuming. Failed/unknown work retains its original accounting.

Target-host restore and rollback rehearsal is still pending; existing local fixture checks do not establish it.

## Failure handling

| Symptom | Meaning and next action |
|---|---|
| Unsupported document | Original stays saved; use an approved parser path. Do not invent text. |
| Malformed/incomplete model reply | Preserve exact error/usage; only the current explicitly eligible bounded correction may run. No JSON patching or hidden retry. |
| Uncertain remote outcome | Keep full allowance and reconcile actual outcome before another dispatch. |
| Changed source, permission, brief or configuration | Stop affected work and require a current reviewed action. |
| Partial research or incomplete comparison | Report missing conditions/coverage; do not infer suitability or missing cost as zero. |

## Offline verification

```sh
cd backend && uv run pytest
cd ../web && npm run check && npm test && npm run build
```

The small authored NLP runner is `evaluations/nlp/run.py`; the structured zero-model replay is `evaluations/system/run.py`. Their results are fixtures, not independent quality or target-host evidence. `evaluations/acc/variants.json` declares a study; it is not the executable four-arm runner.

No supplier messaging, purchases, new collection or real-model/GPU experiment follows from this guide. Completed trial allowances and deadlines are historical authority. The [previous runbook](archive/2026-10-23-before-whole-system-cleanup/docs/runbook.md) and original approvals remain exact and inspectable.
