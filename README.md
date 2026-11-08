# Saqr

**A buyer-controlled sourcing workspace.** Saqr turns a purchasing request into a versioned brief, supplier evidence, checked offers and a decision package. The buyer controls commitments. Four specialist roles preserve five independent capabilities in one durable case and one Model Service. The locked 8 November 2026 master consolidates the approved proposal and includes the supplied architecture diagram.

## Start here

| Main document | Source | Use |
|---|---|---|
| Main proposal | [SAQR08112026.docx](web/src/ai-project/assets/master-2026-11-08/SAQR08112026.docx) and [source lock](docs/governance/master-2026-11-08/SOURCE_LOCK.json) | Active consolidated project proposal and supplied architecture. |
| Implementation status | [docs/implementation-status.md](docs/implementation-status.md) | What is built, measured and still missing. |
| Architecture | [docs/architecture.md](docs/architecture.md) | How the current implementation works. |
| Runbook | [docs/runbook.md](docs/runbook.md) | Operate, stop, recover and upgrade within authority. |
| Course map | [course-map.html](course-map.html) | Daily course reading; links to the same approved plan and execution record. |

[Technical journey mind map](docs/journey-map/index.html) is the professor-facing implementation explainer: four roles, Research and Qualification inside Supplier Intelligence, technical contracts and a source-pinned Master crosswalk. [Editable sources and rebuild instructions](docs/journey-map/README.md). It is derived guidance; the five main documents above retain their authority.

[Repository authority](docs/REPOSITORY_AUTHORITY.md) explains precedence and maintenance. [History](docs/history/README.md) holds earlier drafts, dated reviews, approvals and evidence. Historical material is excluded from ordinary current-document searches and grants no new execution authority.

## Current status

Use [Implementation status](docs/implementation-status.md) for built capabilities, measured results, unresolved evidence and exact dated records. Use [Repository authority](docs/REPOSITORY_AUTHORITY.md) for approved proposal editions and submission status.

Current native state and explicit bounded approval govern operation. Follow the [runbook](docs/runbook.md) before starting, stopping or restarting an existing instance.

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
