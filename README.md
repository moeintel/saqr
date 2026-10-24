# Saqr

**A buyer-controlled sourcing workspace.** Saqr turns a purchasing request into a versioned brief, supplier evidence, checked offers and a decision package. The buyer controls commitments. Five specialist roles share one durable case and one Model Service.

## Start here

| Main document | Source | Use |
|---|---|---|
| Main proposal | [docs/reference/SAQR_MASTER_PROPOSAL_V2_7_2026-10-24.md](docs/reference/SAQR_MASTER_PROPOSAL_V2_7_2026-10-24.md) | Approved Saqr scope and intended AI in Production submission. |
| Implementation status | [docs/implementation-status.md](docs/implementation-status.md) | What is built, measured and still missing. |
| Architecture | [docs/architecture.md](docs/architecture.md) | How the current implementation works. |
| Runbook | [docs/runbook.md](docs/runbook.md) | Operate, stop, recover and upgrade within authority. |
| Course map | [course-map.html](course-map.html) | Daily course reading; links to the same approved plan and execution record. |

[Repository authority](docs/REPOSITORY_AUTHORITY.md) explains precedence and maintenance. [History](docs/history/README.md) holds earlier drafts, dated reviews, approvals and evidence. Historical material is excluded from ordinary current-document searches and grants no new execution authority.

## Current position · 24 October 2026

- **Built:** local case workflow, five roles, access controls, evidence/offer versions, deterministic commercial checks, controlled sandbox actions, recovery and replaceable model access. The later course work adds shared work limits, readiness checks and safe stopping, provider-data permission checks, current-source summaries, case timing/accounting and four executable study variants. Local research uses hybrid retrieval and TinyBERT under its separate trial approval. [Software evidence and remaining work](docs/reviews/2026-10-24-course-runtime-completion/index.html).
- **Measured:** one bounded Saved-only research test passed complete current review of 26/26 material statements. It returned **Partial**, with two public proposals and two local leads. Handover was unavailable. [Exact result](docs/governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json). This is functional evidence, not independent supplier-quality evidence.
- **Still missing:** independent language/retrieval labels and full-case acceptance evidence; real team membership and limits; complete source, host and human costs; the exact served model revision and accepted processing terms; actual target-host deployment/recovery and measured study/GPU runs. The study runner exists; its 240 main runs have not been completed. The execution record tracks the same 30 tasks without treating code checks as research results.

The local instance completed its controlled backup, migration to `030_runtime_controls` and restart on 24 October. Local dispatch resumed after explicit approval. **Live collection, supplier messages and purchases remain disabled.** The authenticated provider model listing succeeded; inference quality and the exact served revision remain unverified. [Sanitized local-instance record](docs/governance/implementation/summary-guide-publication-2026-10-24/LOCAL_INSTANCE_STATUS.json).

**About → Five agents** now contains the team and all five specialists, each with Explanation and Architecture views. Settings uses the same guide and the six maps follow the locked architecture style. The Course map tile opens the root [98-topic map](course-map.html); its four-part component percentages were audited against the 24 October implementation. The previous baseline remains in History; actual study execution and independent results remain separate.

The active [Master v2.7](docs/reference/SAQR_MASTER_PROPOSAL_V2_7_2026-10-24.md) is the intended AI in Production submission, not submitted or faculty approved. The eleven-section course companion is frozen in [History](docs/history/course-proposals/ai-in-production/2026-10-24/proposal-draft.md); the [requirements checklist](docs/assessments/ai_in_production/requirements-checklist.md) maps the supplied rubric directly to the Master. Applied NLP has its own dataset and evaluation. Earlier PDFs and PPT keep their previous approved content.

## Local development

Install `just` and `uv` and use Python ≥3.12 whose SQLite binding is ≥3.51.3 with FTS5. See [backend setup and configuration](backend/README.md#setup-and-configuration) for the prerequisite check, environment loading and the Node.js version used for web validation.

```sh
just setup
just dev
```

Open `http://127.0.0.1:4310`. `just dev` starts the API and ordinary case worker; it does **not** supervise research, collection or retrieval worker modes. API health is not complete service readiness. Use the [runbook](docs/runbook.md) for modes, identity and recovery. Do not restart an existing approved local trial to apply documentation.

The checked-in default scope is event photography in Abu Dhabi, English and sandbox correspondence. The separately approved Dubai research pilot is not a change to the academic study scope. Runtime state/configuration is private and is not determined by an old static status string.

## Verify

```sh
cd backend && uv run pytest
cd ../web && npm run check && npm test && npm run build
```

Fixture evaluation tools are described in the runbook. Tests do not establish independent sourcing quality or production readiness. No training, supplier messaging, purchasing or new paid trial follows from a passing check.

## Code owners

`web/src/` owns the buyer interface. Under `backend/src/saqr/`, `workflows/` owns actions and recovery; `storage/` owns durable records; `controls/` owns access, authority and budgets; `model_service/` owns external/local model interfaces; `agents/` and `language/` own commercial and language operations; `context/` owns context assessment and ACC choices. [Detailed boundaries](docs/architecture.md).

The previous README is preserved [byte-for-byte](docs/archive/2026-10-23-before-whole-system-cleanup/README.md). Dated reviews and governance receipts remain historical evidence; their old “current” labels are not new operating instructions.
