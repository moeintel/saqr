# Saqr backend

The backend owns durable sourcing cases, native access/authority, evidence, commercial checks, controlled actions and model accounting. The API and worker share SQLite state and the same validated application version.

## Setup and configuration

Run `just setup` from the repository root. It runs `uv sync --all-extras` in `backend/`, installing the development and optional retrieval dependencies from the project/lock. It does not provision model artifacts. Python must be ≥3.12, and its actual SQLite binding must be ≥3.51.3 with FTS5; a recent Python version alone does not guarantee that SQLite requirement. The 24 October documentation audit used Python 3.14.3, SQLite 3.51.3, Node.js 22.22.3 and npm 10.9.8. The web package has no npm dependencies; its check/test/build scripts use Node.js directly.

Check the selected Python binding without opening runtime data:

```sh
cd backend
uv run python -c 'import sqlite3; print(sqlite3.sqlite_version); assert sqlite3.sqlite_version_info >= (3, 51, 3); sqlite3.connect(":memory:").execute("CREATE VIRTUAL TABLE probe USING fts5(content)")'
```

The root [`.env.example`](../.env.example) lists supported process inputs. In a new checkout, copy it to the ignored root `.env` only when that file does not already exist, then configure the required values privately. `just` loads that root file. Direct `uv run` and CLI commands use their process environment. Compose can read `.env` for interpolation, but the checked-in services do not pass those variables into containers; container configuration needs explicit reviewed wiring. Explicit relative path values resolve from the process working directory, so retain the repository-root working directory used by the launcher.

| Inputs | Meaning and boundary |
|---|---|
| `SAQR_DATABASE_PATH`, `SAQR_DOCUMENT_PATH`, `SAQR_MAILBOX_PATH`, `SAQR_WEB_PATH` | Local store, source-document, sandbox mailbox and served web paths. |
| `SAQR_ENV`, `SAQR_AUTH_MODE`, `SAQR_LOCAL_ORIGIN` | Environment and development/local/OIDC mode. Local login requires the configured HTTP loopback origin; shared production uses OIDC. |
| `SAQR_OIDC_*`, `SAQR_BOOTSTRAP_ADMIN_SUBJECT`, `SAQR_SESSION_MINUTES`, `SAQR_COOKIE_SECURE` | OIDC/session settings. Active versioned session settings take precedence over the environment default. Admin bootstrap does not grant case access. Keep secrets private. |
| `SAQR_MODEL_BASE_URL`, `SAQR_MODEL_API_KEY`, `SAQR_MODEL_ID`, `SAQR_MODEL_INPUT_AED_PER_MILLION`, `SAQR_MODEL_OUTPUT_AED_PER_MILLION` | External model configuration and known AED prices per million tokens. Blank prices mean unknown; zero requires a confirmed free quota. Configuration grants no dispatch or data permission. |
| `SAQR_EMBEDDING_ROOT`, `SAQR_RERANKER_ROOT` | Already provisioned, reviewed local artifact roots. Startup and queries do not download models. |

Category, jurisdiction and language defaults come from [`config/current-scope.json`](../config/current-scope.json); active native configuration supplies the reviewed operating scope. They are not environment overrides. Use the [runbook](../docs/runbook.md) for activation, identity, stopping and recovery.

## Bounded local goal-first activation

For the OS owner of an existing private local store, `saqr-account activate-goal-first --username moe --database /absolute/private/saqr.db --enabled true --expected-config-id <current-id> --reason <reviewed-reason>` changes only the entry flag through versioned draft, validation and activation. It requires the current schema, a drained instance with no active/uncertain capacity or writer leases, and the local account's existing Operator and Release Owner responsibilities. Every live source, mailbox and external-action gate must remain disabled. It grants no Workspace Administrator role, case access, data approval, allowance or dispatch resume. Use `--enabled false` for the same bounded entry rollback. General configuration changes retain their existing Workspace Administrator path. The [runbook](../docs/runbook.md) owns backup, restore and restart ordering.

## Entry points

| Entry point | What it runs |
|---|---|
| `saqr-api` | Authenticated API and local web assets |
| `saqr-worker` | Ordinary case recovery and sandbox outbox processing |
| `saqr-worker --mode research --queued` | Previously authorized queued research; not a new Start or new allowance |
| `saqr-worker --mode collection --queued` or `--mode collection --job-id <id>` | Explicit finite public collection; no case model/mailbox construction |
| `saqr-worker --mode retrieval --queued` or `--mode retrieval --job-id <id>` | Explicit finite local embedding build; no case model/mailbox construction |
| `saqr-account` | OS-owner local account/configuration operations; not a blanket role or case-grant bootstrap |

Do not start these commands against a real instance merely to follow a documentation example. Inspect current services and the exact reviewed job/configuration first. `just dev` supervises API and ordinary case worker. Compose starts those two services by default and also defines explicit optional research, collection and retrieval profiles; see the [container guide](../deploy/README.md) and [worker modes](../docs/runbook.md#worker-modes).

## Current implementation and limits

Use the [architecture](../docs/architecture.md) for current behavior, [implementation status](../docs/implementation-status.md) for measured evidence and approved local-trial settings, and [runbook](../docs/runbook.md) for operation. Keep trial results in the status page and its exact dated evidence.

Market Research keeps private case/directory context local. Generic AI writing and specialist chat can include broader case material. The shared Model Service provider-data guard is implemented: recorded-data requests require current native Data Owner approval for the exact case-source digest, receiving service, task and finite expiry, with processing terms confirmed. Redaction alone does not replace that permission; constructed fixtures retain their explicit exception. See the current operating runbook. Model Service remains the only provider/model boundary; commercial arithmetic, permissions, budgets, source validity and buyer authority remain in native code.

## API contracts

For a non-production fixture instance, `GET /openapi.json` generates routes and component schemas directly from the installed application; `/docs` and `/redoc` open that JSON reference. Production disables those API-reference URLs and the schema. Published project documents remain available through the authenticated `/api/documentation/` routes. Request contracts live in [`src/saqr/contracts/`](src/saqr/contracts/); route behavior and response construction live in [`src/saqr/api/app.py`](src/saqr/api/app.py). Some responses are constructed dictionaries rather than complete typed response models, so consult their handlers as well. Server-side identity, role/case checks and CSRF protection still govern API actions; a schema is not execution permission.

## Tests

```sh
uv run pytest
```

These checks use controlled test state. They are not independent sourcing-quality or production-availability evidence. See `pyproject.toml` for installed commands and dependency ranges, and `uv.lock` for resolved versions; do not provision a model during startup or a query.

The [previous backend guide](../docs/archive/2026-10-23-before-whole-system-cleanup/backend/README.md) preserves earlier protocol and trial details byte-for-byte. Current implementations and exact dated review receipts take precedence over historical pending labels.
