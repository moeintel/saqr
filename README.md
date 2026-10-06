# Saqr

**Autonomous Sourcing Intelligence**

Formal research title: **Autonomous Supply Market Research and Commercial Sourcing**

Saqr is a buyer-controlled sourcing workspace. It turns a purchasing request into a versioned brief, supplier evidence, quotations, mandatory-gate comparison and a decision-ready package. The buyer retains commercial authority.

## Current truth

- **Implemented and locally tested:** buyer workspace, SQLite case state, five sourcing roles, evidence and quotation versions, mandatory gates, sandbox correspondence, outbox recovery, seven ACC responses, decision package, Model Service boundary.
- **Evaluated on labelled development fixtures:** software behavior, recovery, queue drain, and small NLP baselines.
- **Pending external inputs:** authentic permitted sourcing documents, independent label reviewers, live search and mailbox credentials, a runtime model endpoint, deployment access and faculty confirmation of reuse/team details.
- **Excluded from this Fall build:** K2 SFT, DPO, LoRA, learned ACC, live supplier contact and purchasing actions.

## Run locally

1. Install and test the backend:

   ```bash
   cd SAQR/backend
   uv sync --all-extras
   uv run pytest
   ```

2. Start the API and buyer workspace:

   ```bash
   uv run saqr-api
   ```

3. Open [http://127.0.0.1:4310](http://127.0.0.1:4310). Choose **Load development replay** for the worked chair case. Every supplier and quotation in it is visibly labelled fixture data.

4. In a second terminal, run one recovery pass when required:

   ```bash
   cd SAQR/backend
   uv run saqr-worker --once
   ```

Runtime state is stored under `SAQR/var/`. Copy `.env.example` to `.env` only when configuring a permitted model endpoint or changing local paths.

## Buyer journey

1. Create a request or load the labelled replay.
2. Inspect and correct the sourcing brief; each correction creates a new version.
3. Review suppliers, quotation revisions, source passages, unknowns and conversations.
4. Run the context check when the next action may be stale, incomplete or outside authority.
5. Open **Comparison** to see mandatory gates first, supported totals, unresolved terms and the recommendation or explicit incomplete result.

## Code map

| Area | Responsibility |
|---|---|
| `web/src/` | Buyer workspace: requests, cases, evidence, revisions and comparison. |
| `backend/src/saqr/domain/` | Sourcing meanings and deterministic commercial values. |
| `backend/src/saqr/evidence/` | Source-backed claims and controlled knowledge reuse. |
| `backend/src/saqr/workflows/` | Case sequence, durable actions, outbox and restart recovery. |
| `backend/src/saqr/agents/` | The five approved sourcing business roles. |
| `backend/src/saqr/language/` | Requirement extraction, retrieval and condition matching. |
| `backend/src/saqr/context/` | Context builder, assessment, ACC decision and intervention record. |
| `backend/src/saqr/model_service/` | Replaceable runtime model interface and provider adapter. |
| `backend/src/saqr/controls/` | Buyer mandate, authority and hard gates. |
| `evaluations/` | Reproducible Fall experiment and replay runners. |
| `docs/assessments/` | Distinct Applied NLP and AI in Production packages. |

## Verification and evaluation

```bash
cd SAQR/backend && uv run pytest
cd ../web && npm run check && npm run build
cd ../.. && PYTHONPATH=backend/src backend/.venv/bin/python evaluations/nlp/run.py
PYTHONPATH=backend/src backend/.venv/bin/python evaluations/system/run.py
```

See [implementation-status.md](docs/implementation-status.md), [architecture.md](docs/architecture.md), and [runbook.md](docs/runbook.md) for the requirement map, mental model and recovery steps.
