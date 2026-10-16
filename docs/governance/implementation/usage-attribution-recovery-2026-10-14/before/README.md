# Saqr

**Autonomous Sourcing Intelligence**

Formal research title: **Autonomous Supply Market Research and Commercial Sourcing**

Private product repository: **MoeIntel/saqr**

Saqr is a buyer-controlled sourcing workspace. It turns a purchasing request into a versioned brief, supplier evidence, quotations, mandatory-gate comparison and a decision-ready package. The buyer retains commercial authority.

## Current truth

- **Implemented and locally tested:** buyer workspace, SQLite case state, five sourcing roles, evidence and quotation versions, mandatory gates, sandbox correspondence, outbox recovery, seven ACC responses, decision package, Model Service boundary, server-enforced identity/role/case access, per-person preferences, versioned operating configuration, and the permission-gated academic run registry.
- **Evaluated on labelled development fixtures:** software behavior, recovery, queue drain, and small NLP baselines.
- **Selected first authentic category:** event photography services in Abu Dhabi, UAE. Live discovery and supplier contact remain disabled pending the approved P4 provider, access, retention and mailbox gates.
- **Pending external inputs:** authentic permitted event-photography documents, independent label reviewers, live search and mailbox credentials, a runtime model endpoint, deployment access and faculty confirmation of reuse/team details.
- **Excluded from this Fall build:** K2 SFT, DPO, LoRA, learned ACC, live supplier contact and purchasing actions.

## Run locally

1. Prepare the development environment once:

   ```bash
   just setup
   ```

2. Start the API, buyer workspace and durable-workflow worker together:

   ```bash
   just dev
   ```

3. Open [http://127.0.0.1:4310](http://127.0.0.1:4310). Choose **Load labelled development replay** for the worked chair case. Every supplier and quotation in it is visibly labelled fixture data. Press `Ctrl+C` in the development terminal to stop both services, or use `just stop` from another terminal. Use `just status` for a read-only process and health check.

   Local development uses one clearly labelled loopback identity with local responsibilities and case grants. It is unavailable through a non-loopback host. Production mode fails closed until OIDC issuer, client, redirect and secret settings are supplied; Saqr stores only an opaque session cookie and keeps provider tokens out of the browser.

   **Settings Center** saves per-person **Precision**, **Editorial** or **Command**, **Light** or **Dark**, reading scale, motion, Mira/Rami choice and start destination. Administration separates membership, case grants, configuration draft/validation/activation, integration status, recovery and audit. Academic registers exact dataset snapshots, permission decisions, reviewer assignments and frozen allowlisted local runs while keeping capstone training disabled. The regional sourcing map remains deep navy in every profile so routes, specialist roles and buyer gates keep one stable operating language.

Runtime state is stored under `var/`. Use `saqr-worker --once` for one recovery cycle. `just dev` loads the ignored root `.env`; direct backend commands do not. See the runbook for permitted model configuration.

## Buyer journey

1. **Sourcing desk:** supervise recorded cases or the labelled ten-case scenario from the regional command field. Select a region, specialist or case state to see its exact operating context; no missing location or progress is inferred.
2. **Case desk:** inspect the current request, one next action, the five-role run and current supplier position. Expand the brief, history and activity only when needed.
3. **Suppliers:** inspect latest terms first, see recorded changes from the preceding quotation, keep missing conditions explicit and retain the correspondence thread. Supplier replies resume an existing run.
4. **Evidence and Decision:** inspect source passage, scope, date and version beside the work. Mandatory gates precede deterministic totals; changed inputs make prior comparisons historical until refreshed. The buyer makes the commercial decision.
5. **Writing in context:** brief, RFQ, assessment, clarification and decision text share Generate/Regenerate → edit → save/apply/discard. Apply changes wording only. Mira/Rami is a compact appearance choice with the same case and permissions.

The worker coordinates permitted sandbox messages, waits durably and limits follow-ups. Missing permitted search results block honestly. K2 stays behind the shared Model Service; unconfigured generation preserves saved text and reports the missing connection. Replay verification does not establish live K2 quality or production readiness.

## Code map

| Area | Responsibility |
|---|---|
| `web/src/` | Buyer workspace: requests, cases, evidence, revisions and comparison. |
| `backend/src/saqr/domain/` | Sourcing meanings and deterministic commercial values. |
| `backend/src/saqr/evidence/` | Source-backed claims, controlled knowledge reuse and academic run records. |
| `backend/src/saqr/workflows/` | Case sequence, durable actions, outbox and restart recovery. |
| `backend/src/saqr/agents/` | The five approved sourcing business roles. |
| `backend/src/saqr/language/` | Requirement extraction, retrieval and condition matching. |
| `backend/src/saqr/context/` | Context builder, assessment, ACC decision and intervention record. |
| `backend/src/saqr/model_service/` | Replaceable runtime model interface and provider adapter. |
| `backend/src/saqr/controls/` | Identity, roles, case access, buyer mandate, authority and hard gates. |
| `evaluations/` | Reproducible Fall experiment and replay runners. |
| `docs/assessments/` | Distinct Applied NLP and AI in Production packages. |

## Verification and evaluation

```bash
cd backend && uv run pytest
cd ../web && npm run check && npm test && npm run build
cd .. && PYTHONPATH=backend/src backend/.venv/bin/python evaluations/nlp/run.py
PYTHONPATH=backend/src backend/.venv/bin/python evaluations/system/run.py
```

See [implementation-status.md](docs/implementation-status.md), [architecture.md](docs/architecture.md), [runbook.md](docs/runbook.md), and [repository authority](docs/REPOSITORY_AUTHORITY.md) for the requirement map, mental model, recovery steps and controlled sources.


## Approved direct specialist and research experience — 9 October 2026

Current authority: `docs/reference/SAQR_MASTER_PROPOSAL_V1_7_2026-10-12.md` (locked v1.7). All five specialists share direct-use and coordinated-flow workspaces within one saved case. Existing appearance settings apply.

The Market Research loop persists one paid request per checkpoint, structured Model Service decisions, bounded search/read/map tools, source references, coverage, gaps and a case-lifetime usage ledger. Pause/resume and restart preserve spending; uncertain requests are retained without automatic repetition. A changed brief prevents a current handoff from earlier findings. An unconnected source reports that no search ran. This does not change research questions or establish live quality or production readiness.

The approved Market Research method now uses permitted earlier records as dated leads, exact sources per claim and saved supplier questions with explicit answer-evidence links. Read the written concept and text visual in **Settings Center → Research & evidence → Architecture & agents → Market Research Agent**. The other four roles have reserved explanation slots.

### Market Research core · 10 October 2026

Master v1.7 and `docs/reference/SAQR_MARKET_RESEARCH_CORE_V1_2_2026-10-12.md` lock the approved component design: adaptive research, relevant saved-passage retrieval, controlled selected-source reading, evidence-based findings, finite usage, the 14-group menu and Marketing & Media first pilot. The approved local component is implemented and tested with hypothetical sources; live search quality and category coverage remain unvalidated. The inline Settings explanation and research-page guide match this boundary. Operating scope, old case labels and external activation are preserved. Conversation-led area review and location-independent overviews are implemented. Prior exports retain their approved versions pending design approval for re-export.

## Lean Market Research implementation · 12 October 2026

Research → draft → check → release. The existing planner uses focused context and explicit evidence-linked updates; code retains unchanged work and reuses the finish draft. A fresh same-model review covers every final material statement in bounded batches. Readiness, saving and handoff require current complete review plus existing gates. Room for final review is counted before discovery; one substantive ACC repair is permitted before a complete re-review. Unknown or interrupted work remains provisional.

Current component authority: `docs/reference/SAQR_MARKET_RESEARCH_CORE_V1_2_2026-10-12.md`. Approval and preserved baseline: `docs/governance/implementation/research-quality-2026-10-12/APPROVED_SCOPE.json`. Fixture tests establish control behavior only; measured quality parity and token savings require the frozen baseline/lean development comparison in `evaluations/research/`.

## Usage Analyst · 14 October 2026

Open **Usage Analyst**, directly below Settings, as a peer workspace with the main Command/Cases/Suppliers sidebar. Read recorded input/output tokens, failed attempts, explicit retries and coverage across your accessible cases. Filter by case, agent, category, task, model, date, outcome or usage completeness; inspect a call and its saved retry lineage. App totals cover every selected retained record, independently of paginated details. Existing portraits, role symbols and appearance preferences apply.

The shared Model Service records an attempt before dispatch, preserves returned usage even when output is truncated or rejected, and retains missing usage as unknown. Reasoning and cache counts remain subsets. Existing saved research actions are imported once; reserved/charged estimates never become measured tokens. Older discarded counts and missing historical attribution cannot be reconstructed. Local replay and proven not-sent records are excluded from live-call totals.

The view performs local database reads, with no model call or paid dependency. Summary CSV contains counts and coverage only. Existing case grants, research quality gates, request limits and budget reconciliation policies remain in force. No automatic retries or sixth specialist are introduced.

The canonical Usage Analyst route is `?view=usage`. Earlier Settings usage links open the same workspace, including case context. Existing navigation guards and browser Back/Forward apply; this navigation change does not add a saved starting-workspace preference.
