# Saqr implementation status

Updated: 6 October 2026<br>
Controlled source: `PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V1_1_2026-10-06.md`<br>
Verified SHA-256: `60db9f3c802be73ececc0089ff2c5b404ad3e1ce73fcc0bdc6521ab1e9eeef2a`

## Three states that must remain separate

1. **APPLICATION IMPLEMENTED:** complete for the approved local initial product, with controlled replay/search/mailbox and no external sends. Live providers and external deployment remain unverified.
2. **EXPERIMENTS COMPLETED WITH CREDIBLE EVIDENCE:** not complete. Fixture experiments ran; authentic grouped data, independent labels, runtime model access and full controller trials are missing.
3. **ASSESSMENT PACKAGE READY AGAINST AVAILABLE OFFICIAL REQUIREMENTS:** working drafts and reproducibility evidence are prepared. Final PDFs, collaborator/team facts, faculty reuse conditions, authentic results and later milestone instructions remain pending.

## Capability map

| Master Proposal source | Current requirement | Implementing files | Verification/result | External blocker or limit |
|---|---|---|---|---|
| §§1–3 | Request-to-decision sourcing workflow | `workflows/case_flow.py`, API, buyer workspace | Development chair case reaches a supported decision-ready package. | No live supplier pilot authorized. |
| §2 | One initial category, jurisdiction, language and mailbox | `config/current-scope.json`, request form, sandbox mailbox | UAE/en defaults; category configurable; local mailbox writes files. | Real category/corpus and mailbox credential pending. |
| §§3,5 | Five approved specialist roles | `agents/*.py` | Inputs/outputs/authority expressed in role modules and integrated workflow. | Runtime model not configured. |
| §4 | Versioned evidence and source traceability | migration, `repository.py`, evidence drawer | Source passage, scope, dates, version and status are visible. | Authentic records/permissions pending. |
| §4 | Supplier/pricing knowledge reuse with access/freshness checks | `evidence/reuse.py`, Knowledge tab | Security test excludes case-confidential evidence; stale reusable record is flagged and request-condition recheck required. | Authentic chronological corpus pending. |
| §§3–5 | Requirement and quotation versions | repository, requirement editor, supplier workbench | API tests preserve requirement v1/v2 and five quote revisions; a new version returns the case to active work and marks the prior decision package stale. | None for local operation. |
| §§3–5 | Mandatory gates before price; missing remains unknown | comparison agent, gate matcher | Unit/security tests; Supplier C delivery is unknown, cheap failing supplier is not recommended. | Currency/tax conversion beyond explicitly supplied same-currency terms is not configured. |
| §§3,5,8 | Buyer mandate and hard authority boundary | `controls/mandate.py`, message API | Purchase/award/payment/signing/change requirement blocked; stop tested. | Production identity/authentication not implemented. |
| §§5,8 | Durable actions, events and recovery | migrations, `actions.py`, `outbox.py`, `recovery.py`, worker | Duplicate events ignored; restart, backup, rollback and reconcile-before-retry tested. | External provider reconciliation semantics unverified. |
| §5 | ACC builder/assessment/controller/interventions separation | `context/*.py` | All seven responses covered; interventions persist. | Four-arm model comparison not run. |
| §5 | Replaceable Model Service | `model_service/` | Missing provider and malformed output fail honestly in tests. | Model endpoint/key/validated model ID absent; K2 is not claimed active. |
| §§4–5 | Search, mailbox and document adapters | `integrations/` | Replay search, sandbox mailbox, TXT/MD/JSON/CSV/PDF/DOCX parsers; unsupported files are retained with recoverable status. | Permitted web search, live mailbox and OCR unavailable. |
| §§5,8 | Operational records and health | audit log, action/intervention/model-call tables, `/api/health` | Local audit/activity view and structured replay result. | Central metrics/tracing/alerts and production uptime not deployed. |
| §§1–5,10 | Premium buyer workspace | `web/src/` | Request, correction, suppliers, evidence drawer, conversations, comparison, knowledge and activity; desktop/mobile browser verification recorded below. | No external user/beta feedback. |
| §6 | NLP retrieval/extraction comparisons | `evaluations/nlp/` | Runner produced actual fixture metrics and negative retrieval finding. | Authentic data, embedding model and independent ground truth missing. |
| §6 | Four controller variants | `evaluations/acc/variants.json` | Protocol/configuration prepared only. | Authentic cases, frozen protocol, model access and budget missing. |
| §§6,8 | Production replay and recovery evidence | `evaluations/system/` | 25 local cases, queue 25→0, restart/backup/rollback success; processing metrics recorded. | Supplier wait, external load, provider cost and availability unmeasured. |
| §7 | Applied NLP package | `docs/assessments/applied_nlp/` | Five-heading proposal draft, methods, data card, checklist and defense material. | Final PDF, team, authentic results and reviewers pending. |
| §7 | AI in Production package | `docs/assessments/ai_in_production/` | Eleven-section draft, measured replay, checklist and defense material. | External deployment/beta, team and later detailed milestone instructions pending. |
| §7 and capstone boundary | Keep K2 SFT/DPO for later capstone | Model boundary and `assessment-boundaries.md` | No training folders/pipelines or learned ACC created. | Starting checkpoint, compute, training permission and review capacity deliberately deferred. |
| §§8–9 | Deployment and operating instructions | `deploy/`, `docs/runbook.md` | Local Docker configuration plus backup/recovery/rollback procedure. | Production auth, TLS, secret store, managed database and hosting access absent. |

## Latest verification record

| Check | Command | Result |
|---|---|---|
| Python syntax/package | `cd SAQR/backend && uv sync --all-extras && uv run python -m compileall -q src` | Passed after fixing package README and one syntax defect. |
| Backend behavior | `cd SAQR/backend && .venv/bin/pytest -q` | Passed: 26 tests. One dependency deprecation warning from FastAPI/Starlette's test client remains. |
| Web syntax/build | `cd SAQR/web && npm run check && npm run build` | Passed. |
| NLP development run | `PYTHONPATH=backend/src backend/.venv/bin/python evaluations/nlp/run.py` | Completed; output in `evaluations/nlp/results/`. |
| Production local replay | `PYTHONPATH=backend/src backend/.venv/bin/python evaluations/system/run.py` | Completed; output in `evaluations/system/results/`. |
| Browser journey | Local API plus real desktop/phone browser inspection | Passed: request creation, requirement correction, quotation history, evidence drawer, incomplete comparison, ACC clarification, keyboard tab movement and 390×844 phone layout. Phone document width stayed inside the viewport; horizontal tab scrolling is intentional. |
| Parent project preservation | `cd STUDYBOOK/APP && npm run check:projects && npm run check` | Passed, including the locked Saqr v1.1 diff, project exports and 5,238 release assertions. |
| Source lock | SHA-256 against `SOURCE_LOCK.json` | Passed after implementation: `60db9f3c802be73ececc0089ff2c5b404ad3e1ce73fcc0bdc6521ab1e9eeef2a`. |

## Exact external inputs still needed

1. Permitted authentic requests, quotations and messages with data-use/access decisions, plus independent reviewers.
2. A permitted search/source provider and configured mailbox with test recipients.
3. Runtime model endpoint, API key, model identifier and experiment budget; K2 checkpoint/access if it is the evaluated family.
4. External deployment environment, authentication/secret-management choice and beta/pilot authorization.
5. Confirmed collaborators, AI-assistance disclosure format, cross-course reuse rules and detailed instructions for later Production milestones.
