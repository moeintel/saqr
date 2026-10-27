# Saqr operating and recovery runbook

Current source account · 24 October 2026. [Status](implementation-status.md) reports measured evidence; [Master v2.9](reference/SAQR_MASTER_PROPOSAL_V2_9_2026-10-26.md) defines the approved proposal. This guide does not authorize a new live action or trial.

## Inspect before starting

1. Check existing API/worker services and the approved instance/configuration. Do not restart a working trial or create duplicate workers.
2. Use `just status` for the development launcher. It reports only its API/case-worker processes and API health; it is not a complete research-service monitor.
3. Inspect protected runtime status through an authenticated session for configured identity, model and action state. Do not print secrets or private records.

## Development launcher

AI Project includes Five agents and Course map as native sections alongside its existing documents. They reuse the current guide and published course records without starting operational work or changing recorded choices. The standalone `/course-map.html` remains on the same origin; it no longer needs a separate preview server. Published source links require the existing authenticated session. Legacy `/proposal-pdfs/`, `/PROJECTS/`, `/COURSES/` and `/web/src/` paths redirect to their existing files. In non-production, `/docs` and `/redoc` open the generated `/openapi.json` reference under the unchanged content policy. Published PDF/PPT, legacy image, legacy mind-map data and unchanged JavaScript module paths are relative aliases to originals in `docs/exports/`, `brand/` and the explicitly published historical sources; keep every target named by `backend/src/saqr/api/documentation-files.json` alongside `web/src` or `web/dist` when packaging. Existing running services pick up backend route changes only at their next separately authorized restart.

From the repository root, `just setup` prepares the environment and `just dev` starts API plus ordinary case worker. It loads the ignored root `.env`; direct backend commands do not. Open `http://127.0.0.1:4310`.

`GET /api/health` reports API health and identity configuration. It does not prove model availability, research-worker capacity, source readiness, durable drain or production readiness. The launcher must say API health passed, not that the whole system is ready.

`Ctrl+C` in that launcher or `just stop` stops its two managed services. It does not supervise other separately launched worker modes or prove cancellation of an already dispatched remote request.

## Worker modes

| Mode | Responsibility | Operating boundary |
|---|---|---|
| Default case worker | Durable case recovery and sandbox outbox | Reconcile uncertain effects before another delivery |
| Research `--mode research --queued` | Resume saved authorized research | Existing parent/version/rights/deadline/allowance; no new recurring job |
| Collection `--mode collection` with exactly one of `--queued` or `--job-id <id>` | Explicit finite permitted public acquisition | No model/private case/mailbox; original finite job bounds |
| Retrieval `--mode retrieval` with exactly one of `--queued` or `--job-id <id>` | Explicit finite encoder/cache work | Reviewed local artifacts, native rights, sealed publication and cumulative usage |

The CLI's explicit-job and queue flags determine admission; review `worker.py` before changing service wiring. Compose starts API and case worker by default; explicit research, collection and retrieval profiles reuse the same selected image. Local readiness/drain and isolated failure/restore checks exist in source. An actual built image and target-host supervision/resource rehearsal are still release gates.

## Interface and guide navigation · 27 October

The sidebar action is **New sourcing case**. Legacy specialist lobbies keep a compact composer mounted; **Start a task** focuses that field without expanding the panel. Submitting still uses the existing direct-entry case and current AI-setup checks. Opening/focusing a field sends nothing. Cases, case-linked suppliers, quotations and evidence share compact dashboards and one-line records; full values remain available through accessible labels, hover text and the selected record. Saved search retains its separate result-only mode. The private supplier directory retains its current access, review, source and pagination controls.

About, Settings and AI Project render the same combined specialist explanation and complete architecture. They remain read-only. The existing desktop minimum is 1200 CSS pixels; this update does not reopen phone/tablet work.

## Goal-first workspace · activated locally 27 October

The new entry is controlled by `goal_first_entry` in the existing versioned operating configuration, with checked-in default **false**. The local instance is on migration **034**, configuration **12**, with entry active after the separately approved 27 October backup, restore rehearsal and restart; [exact rollout](history/governance/implementation/goal-first-local-2026-10-27/LOCAL-ROLLOUT-REPORT.md). Settings → Scope & policy can prepare that field for the normal review/validation/Release Owner activation path. Editing source, passing tests or checking provider reachability cannot activate it. Existing cases keep their stored mode; disabling new entry does not hide saved new-mode cases.

A local OS owner with explicit rollout approval can use the bounded `saqr-account activate-goal-first` command described in the [backend guide](../backend/README.md#bounded-local-goal-first-activation). It changes only the entry flag, preserving all native roles, grants, source settings and charges. Current Operator and Release Owner responsibilities, current configuration CAS, drained dispatch, no active/uncertain capacity or writer leases, and every live gate disabled are rechecked at activation. This is a narrow local alternative when the account has no general configuration-drafting responsibility; it grants none. It does not resume dispatch.

**Sourcing Brief entry:** every new-case action opens Sourcing Brief directly. Type the first chat message, optionally attach up to eight documents (25 MB each), then press **Send**. That message creates the case within Brief chat. One saved case opens in that same agent. No launch modal or nested specialist dashboard is required. The request and selected files stay mounted when navigating away and back within this browser session. Closing/reloading a tab does not persist unsaved entry content. Missing AI permission opens a compact review choice before preparation; other setup failures remain visible with manual editing available. Brief detail/source/limit editors open inline; save or cancel the current edit before opening another. Proposed requirements still need exact buyer confirmation. Existing setup dialogs and native permission gates remain in force. [UI verification](history/governance/implementation/brief-entry-consistency-2026-10-27/REPORT.md).

The [fresh-chat successor](history/governance/implementation/brief-fresh-chat-2026-10-27/REPORT.md) keeps this in one chat column with the same agent header, portrait and composer as the other specialists. Selecting Brief normally shows its saved-case lobby; New sourcing opens the first-message chat. **Send** always saves the message first; missing AI permission appears as a review card in the chat. Review the exact data/service/task and consent before **Allow and prepare brief** or **Allow and reply**. That explicit action saves a one-hour current-snapshot permission and runs only the named action after native checks. Changed data/service, lost access, unsettled files, pause and capacity holds stop continuation without replay. Preparation is not attempted merely to discover missing local permission. Errors and rejected proposals stay visible; malformed replies are withheld with a plain-language notice and exact details. The work trail shows actual saving, approval, checking, request and saved-result events with elapsed time, without simulated reasoning. An uncertain or failed result never triggers a retry. A **Brief & case details** control opens sources, manual edits and case controls in the same inline region; save/cancel one edit before another. Existing specialist/legacy setup dialogs retain their path. No permission, allowance or live gate is broadened by the combined explicit action.

For a goal-first case:

1. Save the goal and optional files. Wait for every selected upload outcome; retry failed files or explicitly record and continue without them. Preparation cannot race pending inputs. Local working edits remain available with AI unavailable.
2. Review proposed facts and exact source passages. The confirmation card shows additions, changes and removals for the checked set; unchecking a requirement updates the review. A changed saved version requires a fresh review. Unknown values stay null. An answer changes working context; supplier requirements change only after the explicit version-bound confirmation. Purchase budget and operating allowance are separate.
3. Confirm the exact research query, area, saved-source scope and finite limits before record exploration. Saved unambiguous location context prefills the area; conflicting aliases stay blank with a review notice. Purchase-budget display uses the same native context projection and remains separate from operating money or affordability evidence. The native index-first checkpoint precedes planning. Disabled/denied/failed pools remain distinct from zero matches. There is no new public collection in this path.
4. Use Pause/Resume for the case control boundary. Resume preserves the original deadline and usage. Stop is terminal. A pending preparation cannot replay automatically; recovery responsibility plus buyer control and real owner-file exit proof are required to retire unavailable output. Missing proof or unresolved model outcome remains blocked, with usage retained.
5. On conflict, review latest saved state and deliberately rebase retained wording. Reusing a key with different input fails; an uncertain outcome keeps its original key/receipt and accounting. All five specialists return to the same case.

**Controlled rollout procedure for future upgrades:** the 27 October local operation is complete and recorded above. A further run needs current bounded approval and native permissions. coordinate all writers and use the existing native drain; preserve a restricted consistent backup of database/WAL state, documents, receipts, code and configuration; restore into an isolated external-effects-disabled target and verify integrity/foreign keys and all old rows; apply the forward-only migrations 031–034 using the existing migration mechanism. Rehearse legacy/new-mode reads, confirmed requirements, access revocation, expiry, pause/stop, lost wake, owner-exit and uncertain accounting. Then, only under separately bounded operational approval, upgrade/restart the native services. Keep the entry flag false until the reviewed versioned activation and rollback decision are ready. Do not wake historical cases.

**Rollback:** turn off new entry through reviewed configuration, preserving existing new-mode reads and commands. Do not drop new tables, erase cases or run schema down-migrations. Code rollback must still understand saved new-mode data; otherwise drain and restore the coordinated pre-upgrade backup with a compatible code/configuration set, accounting for all later records before discarding any state. Reconcile uncertain effects before any retry. These instructions grant no migration, restart, activation, model-spend, live-source, message, purchase, sharing or deployment authority.

The shared desktop shell and Brief view fit compact Codex panels from 900 CSS pixels without changing saved sidebar preferences. Portfolio rows remain one line. AI Project navigation fits the panel; fixed A4 pages retain their physical typesetting and pan inside the document reader. Phone/tablet work remains deferred. [Exact implementation and checks](history/governance/implementation/goal-first-2026-10-27/FINAL-REPORT.md).

## Identity and configuration

- **Local username mode:** loopback-only, single process, existing personal account/session. OS-owner TTY setup/reset only; never enter passwords in command arguments, environment, chat or logs. No copied case/Operator grants.
- **Development mode:** clearly labelled loopback identity for development fixtures. It is not the local personal-login mode and cannot be used for shared hosting.
- **Production/OIDC path:** configured issuer/client/redirect/secret, secure cookie and target HTTPS are required. Native role and case grants remain separate. Target-host operation is unproven.
- **Configuration:** use reviewed versioned activation. The [backend setup guide](../backend/README.md#setup-and-configuration) owns process inputs, path resolution and environment loading. Do not copy a private config into Git, widen access, or infer live state from `config/current-scope.json`.

## Confidential data and model services

The personal Moe account now holds the existing Data Owner responsibility under the explicit 27 October user instruction. This permits its native research reads and data-owner controls; it grants no dataset/provider approval by itself, assigns no independent Reviewer duty and changes no case or directory grants. Other accounts retain their own role checks.

Permission to open a case does not approve sending its contents to an external model service. Market Research has a local-only private-context boundary; generic AI writing/chat can include case evidence in provider requests. The shared Model Service now requires a current Data Owner record for the exact case-source digest, receiving service and task, with a finite expiry and explicit terms/use statement. Use the native case provider-data endpoint as a Data Owner with current case access. Source, actor, task, recipient and expiry are checked again before dispatch and publication. This records the responsible human’s permission; software does not certify provider terms. The 27 October Brief repair records only a one-hour exact synthetic-example approval under the user’s explicit request; [scope and result](history/governance/implementation/brief-ai-setup-2026-10-27/REPORT.md). It supplies no permission for a real or future case.

In a specialist conversation, use **Review AI setup** to inspect all current local blockers. Known setup failures stop before a new chat turn is saved; the typed draft stays editable. A provider setting alone is shown as **Provider set up**. **Setup checked** means local checks passed, not that a provider was contacted or that a reply is guaranteed.

A Data Owner can approve the current case snapshot for the named receiving service and task in that review. Review actual data and provider terms, enter the reason and choose a finite expiry. The server rejects a changed source snapshot or service. Changed case records, revoked access and expiry require a new review. Saving approval does not send the draft, increase the case allowance or reopen dispatch. Spending remains in Case limits; dispatch remains in Operations. New goal-first Brief contracts use the existing IFM streamed transport and complete local validation; a terminal request-format rejection is retained as a failed attempt, not retried automatically. If prices are missing, an administrator must record verified input/output AED rates using the existing process configuration; never guess prices or substitute zero for unknown. Backend changes require the separately authorized controlled reload above.

New goal-first Brief preparation v4 and advisory v3 use complete declared JSON records and explicitly request terminal streamed usage. The earlier JSON-mode candidate reached its output limit and remains rejected; it is not the current wire. Local complete-schema/native validation remains mandatory. In Usage Analyst, inspect observed input/output totals and the immutable receipt for that exact attempt; a requested usage chunk is not proof that one arrived. A missing chunk or interruption retains unknown usage and its conservative reservation. Earlier unknown attempts require exact provider evidence for reconciliation, never a later request’s totals, a dashboard aggregate, elapsed time or an estimate substituted as observed usage. No malformed answer is patched or silently retried. [JSON/usage repair](history/governance/implementation/brief-json-usage-2026-10-27/REPORT.md).

## Backup and recovery

1. Coordinate all writers for the affected instance: API, case/research/collection/retrieval workers and any authorized job. Record active/uncertain work before stopping. Use the native Release Owner drain control in Settings → Operations. New dispatch closes across processes; stopping a process does not cancel remote work.
2. Use SQLite's backup API for a consistent database snapshot including WAL state. Preserve documents, receipts, sandbox mailbox/outbox and the exact code/configuration in a restricted coordinated backup. Do not copy only the main database while WAL writers are active.
3. Restore into an isolated target with external effects disabled. Verify integrity/foreign keys, versions, evidence, access, usage and known/uncertain actions. Forward-only migrations require the coordinated backup for data rollback.
4. Reconcile any uncertain provider effect before retry. Recheck current source, access, scope, model/configuration, parent deadline and allowance before resuming. Failed/unknown work retains its original accounting.

Target-host restore and rollback rehearsal is still pending; existing local fixture checks do not establish it.

**Agent navigation:** New sourcing opens the first-message composer inside the Brief agent panel. The other four specialists offer their own new-task chat and an existing-case option. First Send uses that specialist’s native direct-agent case contract, retaining its role; it does not redirect to Brief. Existing-case links keep the selected role and case. Brief alone advertises case creation. Saving a task or selecting a case starts no collection, supplier send or purchase; native data, requirements, authority and execution checks remain binding. Your cases returns to Brief’s saved-work list, including a new native goal labelled Request saved before any AI work exists. Agent switching and Back/Forward retain the unsent entry node and selected files. Internal AI setup opens native same-tab Settings or the inline limits editor; opening these controls grants no permission or execution.

**Completed Brief marked interrupted:** current preparation saves its terminal model outcome atomically with the native working result. During normal receipt recovery, an older missing acknowledgement can be corrected only when the saved preparation, exact command/version/success audit and original verified returned receipt match the same case, operation, actor, owner, role and task, and the original execution owner has exited. The correction appends a native audit entry preserving the previous status/error/interruption time. Original quantities, unknown usage, financial reservations, timestamps and receipt files stay intact. Usage Analyst → Inspect call explains this verified correction. This is application completion evidence, not billing evidence, supplier qualification or permission to retry. Pending, stale, failed, mismatched and unproven outcomes retain their existing recovery path. Never repair these labels with blanket SQL updates or invented totals.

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

The small authored NLP runner is `evaluations/nlp/run.py`; the structured zero-model replay is `evaluations/system/run.py`. Their results are fixtures, not independent quality or target-host evidence. `evaluations/acc/variants.json` retains the unrun independent-study declaration. `evaluations/acc/runner.py` supplies four finite native tool policies and a durable episode record. It provisions no model or data. Real cases also require current permitted-data and independent-reviewer records, Model Service data permission and case budget; fixture execution supplies no quality score.

No supplier messaging, purchases, new collection or real-model/GPU experiment follows from this guide. Completed trial allowances and deadlines are historical authority. The [previous runbook](archive/2026-10-23-before-whole-system-cleanup/docs/runbook.md) and original approvals remain exact and inspectable.

## Controlled upgrade for migration 030

The [implementation status](implementation-status.md#local-instance--24-october) records the completed local upgrade and exact dated evidence. Inspect current native state before a new operation; do not repeat migration or restart merely because an older execution record predates that upgrade.

For another separately approved upgrade, inspect the actual current version and follow these steps:

1. Inspect the current actors, native jobs, case charges and receipts. Record the exact old/candidate source and image/configuration identities. Do not infer remote readiness from API health.
2. A Release Owner closes dispatch with `POST /api/settings/runtime-control/drain` and the current state version, or uses the Operations review action once this version is running. For a predecessor without that route, stop every API/case/research/collection/retrieval writer explicitly before migration. OS stop closes dispatch in upgraded processes and exits within the declared limit; keep the instance closed after restart.
3. Verify real prior-owner exit and settle/review native writer leases. Preserve unknown dispatch and charges. Back up the database together with `model-usage-receipts`, owner files, reviewed config and original source files. Never copy/replace a live owner proof or overwrite later usage with an earlier database.
4. Migrate only the stopped instance. Before restarting any writer, the real OS-owner maintenance process must persist the new drain state with `RuntimeControl(database).request_shutdown(execution_owner(database.path))`; do not open the API first to initialize admission. Validate the selected image on its actual host, then inspect authenticated `/api/readiness`, native source controls and receipt recovery. Remote provider readiness still needs its separate permitted check. Reopening requires a current state version, Release Owner permission and no active/uncertain operation or writer lease.
5. Keep dispatch closed if anything is uncertain. Review or stop an interrupted native job before capacity reconciliation. Unreported model completion needs reviewed billing evidence for the exact model-call ID; monetary reconciliation remains the existing separate case process.

Use authenticated `GET /api/runtime-operations` to inspect queued/running/uncertain IDs for currently permitted cases and worker jobs. Permission filtering precedes the 100-row display limit. Capacity reconciliation uses `POST /api/runtime-operations/{id}/reconcile` with a reason and, when model completion is unreported, `completion_evidence_id`. That existing case evidence must be supported billing evidence with value `{"model_call_id":"<exact native call ID>","provider_completed":true}`. It confirms completion, not token totals or price; unknown usage stays reserved and case charges require their own reconciliation. Scoped case recovery cannot change another case's reservation.

For the separately reviewed 27 October IFM Brief timeout, the [Errors contract](https://docs.ifm.ai/docs/errors.md) classifies client disconnection before completion as request_cancelled (499), eligible to retry. The [recovery record](history/governance/implementation/brief-timeout-recovery-2026-10-27/REPORT.md) binds that contract to the exact request/response/fingerprint, reviewed kill-and-reap transport and actual owner exit. This is a documented-contract cancellation inference; no HTTP 499 or zero usage was observed. It uses the existing case-evidence and native recovery checks, preserves all unknown reservations and grants no automatic retry or generalized provider-cancellation assumption. Elapsed time, process exit or dashboard totals alone remain insufficient. New goal-first Brief preparation/advisory requests have a finite 120-second total deadline; earlier attempts and other-role deadlines stay unchanged.

The fixture-only command `PYTHONPATH=backend/src backend/.venv/bin/python scripts/rehearse_course_runtime.py --output /tmp/saqr-rehearsal.json` upgrades a constructed predecessor schema, restores to a new isolated directory and refuses replacing newer accounting history. It also reads the upgraded fixture using exact predecessor source with the model disabled and confirms later calls/charges survive. Its child preparation refuses directories containing existing files. It validates no real target host, container image or released-binary rollback.

Shared admission defaults and immutable policy history are visible in Operations. A policy change is a separate native Release Owner action with an expected version and reason. Pre-case external intake without a data permission is blocked; direct intake remains usable. Real supplier messages, purchases, new collection, confidential/provider processing and GPU runs remain separately controlled.

The four-policy study runner is an explicitly invoked Python tool, not an automatic queue action. Recorded episodes require a permitted Production dataset, an independently assigned current reviewer with native case access, and `dataset_source` naming the exact approved JSON bytes. The manifest's `case_input_digests` list must include the frozen native input digest for the prepared case. An unrelated permitted dataset, changed file, revoked assignment or missing member blocks dispatch. Every arm/repetition uses a fresh matched case; freeze those copies before the study. Native drafts remain proposed and unsent. Execution completion supplies no independent quality score.

## Documentation and historical controls

Use [Repository authority](REPOSITORY_AUTHORITY.md) for the five current documents and [History](history/README.md) for original approvals and evidence. The [preserved instruction journal](history/instructions/AGENTS_2026-10-24.md) retains every durable source, permission, accounting and buyer-authority invariant. Read the relevant sections before changing those areas. Its dated trial commands, action ceilings, deadlines and Start/Continue allowances grant no new execution authority; current native permissions and the latest bounded approval govern operation.
