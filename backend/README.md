# Saqr backend

The backend owns durable sourcing cases, native access/authority, evidence, commercial checks, controlled actions and model accounting. The API and worker share SQLite state and the same validated application version.

## Entry points

| Entry point | What it runs |
|---|---|
| `saqr-api` | Authenticated API and local web assets |
| `saqr-worker` | Ordinary case recovery and sandbox outbox processing |
| `saqr-worker --mode research --queued` | Previously authorized queued research; not a new Start or new allowance |
| `saqr-worker --mode collection` | Explicit finite public collection; no case model/mailbox construction |
| `saqr-worker --mode retrieval` | Explicit finite local embedding build; no case model/mailbox construction |
| `saqr-account` | OS-owner local account/configuration operations; not a blanket role or case-grant bootstrap |

Do not start these commands against a real instance merely to follow a documentation example. Inspect current services and the exact reviewed job/configuration first. `just dev` and the checked-in Compose file supervise only API and ordinary case worker.

## Current implementation and limits

See the [architecture](../docs/architecture.md), [current status](../docs/implementation-status.md) and [operating runbook](../docs/runbook.md). The latest Saved-only real-model test reviewed 26/26 material statements and returned Partial; it did not qualify suppliers or enable handover. Hybrid/TinyBERT are enabled only under the separate local trial approval. Example defaults stay BM25/off.

Market Research keeps private case/directory context local. Generic AI writing and specialist chat can include broader case material. The shared Model Service provider-data guard is implemented: recorded-data requests require current native Data Owner approval for the exact case-source digest, receiving service, task and finite expiry, with processing terms confirmed. Redaction alone does not replace that permission; constructed fixtures retain their explicit exception. See the current operating runbook. Model Service remains the only provider/model boundary; commercial arithmetic, permissions, budgets, source validity and buyer authority remain in native code.

## Tests

```sh
uv run pytest
```

These checks use controlled test state. They are not independent sourcing-quality or production-availability evidence. See `pyproject.toml` for installed commands and pinned dependency declarations; do not provision a model during startup or a query.

The [previous backend guide](../docs/archive/2026-10-23-before-whole-system-cleanup/backend/README.md) preserves earlier protocol and trial details byte-for-byte. Current implementations and exact dated review receipts take precedence over historical pending labels.
