# Saqr operating and recovery runbook

> Current Market Research implementation: automatic trusted-hub and wider-web acquisition from an approved recipe, finite collection jobs, dated public index and current evidence gates. Authority: Master Proposal v1.10 / Research core v1.5 (18 October 2026). [Implementation and live-release gates](reviews/2026-10-18-automatic-wider-web-discovery-implementation/index.html). Live operations remain disabled. Earlier dated sections record their historical baseline.


## Normal start

1. From the repository root, run `cd backend && uv sync --all-extras`.
2. `uv run saqr-api`
3. In a second terminal, use `uv run saqr-worker --once` for one recovery cycle, or `uv run saqr-worker` for local polling.
4. Check `GET /api/health` for service and identity readiness. After the labelled loopback development identity is active, the protected `/api/runtime-status` reports the expected external-action status `disabled` and mailbox `sandbox`.

## Identity and session operation

- Development defaults to `SAQR_AUTH_MODE=development` and accepts only `127.0.0.1`, `localhost` and the test host. The UI labels this identity. Do not bind this mode to a shared network interface.
- Production uses `SAQR_ENV=production` and `SAQR_AUTH_MODE=oidc`. Set `SAQR_OIDC_ISSUER`, `SAQR_OIDC_CLIENT_ID`, `SAQR_OIDC_CLIENT_SECRET` and `SAQR_OIDC_REDIRECT_URI` through managed environment injection. Set `SAQR_COOKIE_SECURE=true` behind HTTPS. Do not put these values in Git or browser configuration.
- `SAQR_BOOTSTRAP_ADMIN_SUBJECT` may assign Workspace Administrator to one exact OIDC subject during initial setup. That role manages membership only and receives no case or commercial authority. Remove the bootstrap setting after controlled membership is established.
- A logout revokes the server session. Role removal or principal disablement takes effect on the next request. Case access must be granted explicitly. Inspect `access_audit` for denied requests and protected writes; do not copy tokens or secret values into incident notes.

## Case authority and local evidence

1. In **New sourcing request**, review the proposed brief, then set the six routine-action permissions, sandbox recipient rule, per-supplier limits and completion thresholds. **Confirm brief and authority** saves version 1; it does not send a message. Use **Continue sourcing** when ready for bounded local work.
2. In Case desk, open **Case Authority** to inspect the effective rule. **Amend authority for future work** requires a reason and current version. If another edit won the race, reload the case before trying again. An amendment returns the case to active work, makes old comparisons and drafts stale, and causes queued sends with an old context to be cancelled at dispatch. Restoring earlier rule values does not revive those records; prepare current work under the new authority version.
3. Open **Settings Center → Administration** for the scoped System Record, roles, visible case grants, operating configuration, integration status, recovery state and access decisions. No secret value is shown or accepted there. “Not measured” is not zero; no action listed means none is saved.
4. Open **Settings Center → Academic** for source-linked development results, controlled local run records and the separate NLP, Production and later-capstone boundaries. The replay is illustrative. Do not share the local owner application or unrestricted case data as a professor export.
5. Use **Settings Center → My workspace** for personal display, reading, motion, assistant and start choices. They belong to the authenticated person and do not change a case mandate, operator authority, provider or experiment protocol.

## Settings Center operation

Settings has eighteen task pages grouped into **Personal**, **Workspace**, and **Research**. The outer workspace navigation remains mounted; Settings keeps its own local page navigation. Search finds Settings capabilities; **Back to sourcing** returns to the originating destination or case. Direct links use `?view=settings&workspace=<personal|administration|academic>&section=<page>`. Legacy System links open **Operations & trace** with the same `case_id`; legacy research and section-anchor links retain their destination.

1. **My workspace:** Appearance shows layout samples and Light/Dark choices. Reading & companion controls text size, motion and Mira/Rami. Profile & defaults sets the starting destination and reviews preference reset. Saves are per person; errors retain the previous saved choice.
2. **People & access:** Inspect a member, change one responsibility or one visible case grant, then review before applying. Workspace Administrator does not inherit case visibility, recovery or commercial authority. The server prevents removal of the last administrator.
3. **Operating configuration:** Prepare the existing fields and a reason, review the before/after, and create a draft. Operator validates it; Release Owner activates a validated version. Failed validation retains the draft and exact errors. Retention values record policy; they do not establish automated deletion.
4. **Connections and release:** Inspect Model Service, discovery and mailbox status without secret entry. The saved operating record remains event photography services in Abu Dhabi, UAE; the separately selected supplier-index development pilot is event photography serving Dubai in English. Neither silently changes older cases. Search and mailbox remain externally gated. Release & audit shows version history, release requirements and access decisions.
5. **Operations & trace:** Choose a permitted case to inspect saved specialist actions, ACC interventions, outbox, model measurements and activity. Missing measurements remain unknown. Operator reviews recovery before running it. Buyer trace access does not grant administration access.

Research overview, Architecture & agents, Data & reviewers, Experiment registry, Results & limitations and Source library expose the existing academic controls and source-linked evidence. The architecture is a read-only logical explanation. The Master Proposal is a citation with its full lock hash; methods/results use existing authenticated allowlisted artifact routes. No professor publication service is implied.

Forms open on demand. Escape or deliberate navigation with unsaved input offers **Keep editing** or **Discard edits** inside the dialog; saved records remain intact. Back/Forward restores the current URL if navigation is blocked. Unchanged polling preserves page, field values, focus and open dialogs. Refresh records deliberately reloads the current server snapshot after the same unsaved-edit guard.

## Academic registry operation

### Complete AI project documents

Open **AI project** directly below Settings Center in the sourcing navigation, or **AI project · All five tabs** inside Settings. The local workspace retains the original five document tabs, headers, Explore navigation, source links, illustrations and PDF/PowerPoint downloads. **← Saqr** returns to the originating destination, case or Settings page. Refresh and browser history retain the selected project tab.

The workspace runs on the same Saqr server at `/src/ai-project/index.html`. No StudyBook server is required. This is a controlled snapshot; it does not synchronize later StudyBook changes automatically or introduce document editing. Source copies and their hashes are recorded in `docs/governance/implementation/ai-project-copy-2026-10-08/SNAPSHOT.json`. Existing research permissions and registry controls remain in Settings.

### Registry controls

1. **Register a snapshot:** Researcher selects an allowlisted local source and records its name, permission basis and intended use. Saqr stores the exact SHA-256; file presence alone grants no permission.
2. **Decide permission:** Data Owner permits or restricts that declared use. A changed purpose requires a new recorded decision.
3. **Assign review:** Researcher assigns an active principal who already holds the Reviewer role. Applied NLP cannot freeze without a permitted snapshot and a matching active reviewer assignment.
4. **Freeze and queue:** Researcher creates a draft with an allowlisted job, objective, limitations and random seed. Freeze records the held-constant manifest; queue accepts only a valid frozen run.
5. **Register the result:** Attach only the matching allowlisted local artifact. Saqr records its full SHA-256 and preserves negative, technical-check or inconclusive outcomes. The ACC protocol record explicitly states that the comparison has not run. Capstone K2 SFT/DPO training remains disabled.

Migration `006_academic_registry.sql` is additive and forward-only. Include the database in the coordinated backup before first upgraded start. Do not copy runtime academic records into Git.

Migration 003 adds `authority_versions` and backfills version 1 from each existing case's effective mandate and completion rule. Its history explicitly marks those rows as migrated, because prior buyer confirmation was not recorded. Before starting upgraded API and worker processes, make the coordinated database/documents/mailbox backup described below. This migration has no down migration; use that backup for a coordinated data rollback.

## Backup and restore

1. Stop the API and worker so the backup is easy to reason about.
2. Use SQLite’s backup API for a consistent database snapshot, including committed WAL data. Save documents, mailbox, outbox and model-usage receipt files in the same coordinated restricted backup after writers stop. Do not copy only the main `.db` while a WAL is active.
3. Restore the coordinated files into an isolated target with all external actions disabled. Apply migrations twice, run integrity and foreign-key checks, verify saved case/evidence/usage records, then rehearse recovery and authenticated roles before deployment.
4. Keep the failed database until the cause and affected actions are understood.

## Failure handling

| Symptom | Meaning | Response |
|---|---|---|
| Document status starts with `unsupported:` | Original file was saved but the parser does not support its type. | Convert through an approved path or add a reviewed parser; do not invent extracted text. |
| Model service unavailable/malformed | No valid structured model result exists. | Keep the case recoverable, retain the error, and retry only after configuration or provider repair. |
| Outbox item is `uncertain` | The provider outcome is not known. | Reconcile provider/sandbox state before retry; never send again blindly. |
| Case is `needs_buyer` | A deadline, authority exception or material ambiguity requires buyer input. | Resolve or explicitly leave incomplete. |
| Comparison is `incomplete` | Too few fully supported comparable offers exist. | Inspect listed unknowns; do not fill missing charges with zero. |

## Rollback

Code rollback uses the prior tested Git revision. Data migrations are forward-only in this initial build, so restore the coordinated backup when database rollback is required. Run the integration, recovery and security tests before resuming actions.

## External action boundary

This repository keeps live collection, public reading and external actions disabled. Local owned-index search and injected replay fixtures are available under their permissions; a filesystem sandbox mailbox is separate from live correspondence. Do not add real mailbox/search credentials or contact suppliers without explicit authorization and a destination/mandate review.

## Upgraded workflow and drafting

Use **Continue sourcing** after reviewing the brief and mandate. Keep `saqr-worker` running for queued changes, expired leases and follow-up deadlines. API restart preserves records but does not replace the polling worker. Supplier replies resume an existing run. A raw reply stays **needs review** until the buyer checks that exact message and records a review note in Suppliers; a later quotation does not clear an earlier reply. If it contains quote terms, select **Capture quotation terms from this reply** while reviewing it. Saqr links the new revision to that retained original passage. Empty fields remain unknown. Routine follow-ups are checked after 24 hours and bounded by the mandate.

Generation records its request before calling the model. Failure retains accepted wording. Save preserves edits; Apply accepts prose only; Discard preserves history. Changed requirements, terms, evidence or accepted wording require regeneration. Recovery marks interrupted generation failed after five minutes and never automatically charges for a retry.

## Buyer workspace operation

The root route opens **Command** in **Recorded** mode. The five portfolio destinations are **Command**, **Cases**, **Suppliers**, **Quotations**, and **Evidence & knowledge**. They read existing records and do not create a sourcing action. **Scenario** switches to ten labelled fixture cases without writing them to the saved queue. Case links preserve `case`, `view`, selected `supplier`, search and portfolio filters in the URL, so browser Back/Forward returns to the previous workspace.

Select a specialist to expand its workspace inside Command. **Your work with this agent** lists each linked case once; conversations, sources and saved outputs remain inside that case. **Use an existing case** opens a compact picker for cases not already in the list. Lists show five records before **Show more**. **Full agents view** restores the complete board without discarding the open case or unsent message; **Your work** returns to that specialist’s case list. Figures inspect in a small anchored panel. Opening saved work makes no AI request.

**Start a task** opens below the specialist header. New agent tasks receive a concise display title alongside the first successful reply or research intake, with no additional model request. Original messages and explicit or existing titles are retained. A disconnected or failed model request leaves the saved initial title available until a valid title can be saved.

Use portfolio search for saved cases, suppliers, quotations and permitted observations. It is deterministic local retrieval: it does not call the model, discover a market or prove that a live market was searched. Filters use recorded jurisdiction, workflow and execution facts. **Needs buyer** is an independent attention condition, so the same case may also be **Not started**, **Waiting** or another recorded execution state. Current quotation counts describe the newest quotation per supplier; quotation-revision counts include retained history.

The Command map and role rail summarize the same portfolio projection. A lit role marker shows recorded case assignment or state; it does not claim autonomous work is currently running unless the saved run confirms execution. **UAE-wide** remains unmapped until the buyer narrows it to an emirate. Select an emirate with mouse or keyboard to filter the field. The activity stream is a bounded read of saved audit events.

The Case desk record links open saved agent stages, ACC interventions, case activity/recovery and permitted reusable knowledge directly. Evidence also links to permitted knowledge. A count of zero means no such record is saved; it does not mean Saqr checked a live market. Request attachments and Evidence uploads accept TXT, MD, JSON, CSV, PDF and DOCX. Image-only documents need a readable text version; unsupported files remain recorded with their recoverable status.

Direct API quotation entry requires a retained `source_evidence_id` from the same case and supplier. It does not mark any inbound reply reviewed. The visible supplier reply form captures the original passage and an optional source-linked quote together; the later review form can capture a quote from an already saved raw reply in one recorded action. A separate quote button was not added. Review a raw message with its own note only after handling its claims and terms.

Settings provides three per-person styles — **Precision**, **Editorial** and **Command** — with **Light** or **Dark** chrome. The regional map remains dark in every combination so its operational encoding stays consistent. On page entry or refresh, the large Al-Hurr presence enters from above-left, banks behind the Emirate coverage heading and climbs toward the upper-right. The first twenty poses preserve the approved arrival; eight added departure poses keep the wings moving through the exit. The 28-frame, 3.8-second pass runs once after a 220 ms delay; background polling does not restart it. **Reduce motion** follows both the saved preference and the operating-system preference; it shows one mid-wing frame once and removes the scan and decorative transitions without pausing or altering a durable sourcing run. The workflow expands to the five exact roles and shows only the recorded run snapshot and supplier waits.

Use the source arrow beside a gate, quotation or evidence item to open the shared inspector. On a large screen it appears at the right; on a narrow screen it is a dialog. Closing it returns keyboard focus to the source control. An ineligible or stale offer must read **Not comparable** in the main amount cell; inspect any subordinate quoted amount only as historical or conditional context.

Polling checks for recorded changes every three seconds. A timestamp-only response does not rebuild the workspace; the visible page updates only when sourcing data or an error state changes. If a form contains unsaved edits, the page retains them and offers an explicit refresh. A failed case-list refresh keeps the last loaded cases and displays the error; it must not be interpreted as an empty queue.

## Optional model configuration

The normal runtime has no model connection by default. Set the permitted endpoint's `SAQR_MODEL_BASE_URL`, `SAQR_MODEL_API_KEY` and `SAQR_MODEL_ID`; the base URL follows the existing OpenAI-compatible adapter. Verify a sourced output and inspect **Generation details** before claiming validated K2 operation. Provider attribution is recorded per result; tests show **Development replay**.

`.env` is not loaded automatically. To use a locally maintained trusted `.env`, start from `SAQR` so its relative paths resolve correctly:

```bash
set -a
source .env
set +a
backend/.venv/bin/saqr-api
```

Use the same environment and working directory for `backend/.venv/bin/saqr-worker`. Keep keys outside version control. This upgrade adds no live search or mailbox adapter.

## Upgrade records

Migration 002 is additive. Back up SQLite with its backup API, or stop both processes before copying database, documents and mailbox together. Validation may import the API and apply migration 002 before activation; label such a backup pre-activation, not pre-migration. The approval, baseline commit, source hashes and verification are retained in `governance/implementation/SAQR_UX_UPGRADE_2026-10-06.json`.

## Market Research local component · v1.6

1. Open Market Research directly from Command or in an existing case. Start with what is known; **Understand my request** uses one counted Model Service request and saves the conversation in the same case. With no model connection, set the goal directly.
2. Answer only material questions and review purpose, category, specific purchase, service area and allowance. Date, budget and final deliverables may remain open for discovery. The Command region is a suggestion; a different confirmed case area requires explicit research-only review. An overview or company investigation may omit the area.
3. **Start research** checks the case and cumulative allowance before each action. Selected pages use the controlled HTTPX/Trafilatura reader; keyword passage ranking uses SQLite FTS5/BM25 in the existing database. Migration `011_research_passages.sql` is additive. Keep the coordinated backup before upgrading; a rollback requiring database downgrade uses that backup.
4. Review source-linked findings, requirement evidence, limits and questions with owners. Supplier statements and search excerpts are labelled. Selected candidates and questions can hand over to the existing specialists without sending messages. Revising a researched goal makes earlier findings review-only until fresh research runs; waiting after clarification or completion does not spend remaining research time.
5. Interpretation, planning, searching and reading share the saved case ledger. Pauses, failures, retries and fresh plans do not reset usage. Review uncertain outcomes explicitly. Missing AED prices remain unknown. The seven-request photography example uses fixtures and establishes local workflow behavior only.

The earlier external discovery adapters are retired. Executable Tavily/Brave clients are removed; legacy credentials cannot activate discovery. Owned-index source permissions, reviewed real cases, agreed quality/time/cost targets and reviewed pilot activation remain release gates. The 14 research categories are a menu, not validated coverage. No live mailbox, external spending or supplier contact was activated by this development.

## Final audit operating notes · 18 October 2026

- Use the source observation date when recording evidence. Leave it blank if unknown; the database records save time separately. An undated, stale or wrong-purpose reply cannot close a current research question.
- Treat `needs_review` answers as historical information until suitable current evidence is linked. Viewing them does not rewrite the original stored resolution.
- A collection job is `completed` only when all admitted queue items are inspected. Failed/discarded work stays `partial`; retry only eligible safe work after review. Finishing exactly at the request limit is valid completion.
- A fresh page read cannot inherit an old company's canonical ID merely because its URL matches. Current source permission and the full evidence review still apply.
- Before live operation, confirm older private evidence dates against original sources, complete the independent quality/cost/deployment checks, and obtain the explicit pilot and correspondence releases described in the [current implementation reference](reviews/2026-10-18-market-research-refactor-implementation/index.html).

### Automatic wider-web discovery · approved implementation, 18 October 2026

**Status:** Engineering implemented against injected offline inputs; live acquisition feasibility, independent supplier quality and full operating cost remain unmeasured. Live controls stay disabled. This successor records the approved implementation; prior locked references and exports remain intact.

1. **Review and start:** An Operator chooses the existing event-photography / Dubai / English recipe, a permitted versioned source and finite known-price limits. No archive filename, offset, range or manifest is entered. Starting a buyer investigation never silently starts collection. A Release Owner must separately activate a validated configuration before any real traffic.
2. **Find leads through two routes:** The same finite worker follows admitted observed links from reviewed hubs and venues, and fetches the Common Crawl release catalogue. It freezes a bounded recent candidate list, probes supported catalogues and seeks small byte windows in the sorted CDXJ jump index. An unavailable announced catalogue falls back only within that frozen list. Bounded stratified suffix sampling includes 20% keyword-free candidate capacity for neutral brands; a domain ending, language or configured scope is only a hint.
3. **Inspect and check:** Bounded compressed catalogue blocks produce internal immutable capture records. Selected WARC ranges are decoded in supervised child processes with byte, record, time and monitored memory cutoffs. Target, date and available payload-digest headers must match; archive SHA-1 metadata and our compressed SHA-256 are distinct. Archive text keeps its capture date and remains a lead. Admitted current originals receive robots checks, public-address validation and their own check dates. Exact retained passages may support later service-area interpretation; scope hints do not prove coverage.
4. **Save and account:** Additive migration 023 retains the existing database, queue and index. Every actual metadata, robots, archive and current-page attempt receives a durable reservation and receipt under the same job and maintenance window. Uncertain requests keep reservations. Known received usage settles even after cancellation. Publication, descendants and checkpoint commit atomically only under current source/configuration/lease controls. A capped immutable range cache never re-dates current pages; historical and current snapshots stay separate. Read-only selection details, failures and cutoffs are inspectable. Queue mode creates no recurring jobs and opens no case model or mailbox.
5. **Use and hand over:** Local FTS5/BM25 searches permitted public passages; source-policy v5 fences older pending research. Collection provenance and admission bindings enter the existing review fingerprint. Market Research supplies potential suppliers, exact dated passages, limitations and unresolved questions under the same complete final-review and atomic handoff checks. It grants no qualification, contact, price or purchase authority.

**Efficient class techniques:** focused collection, deterministic stratified exploration, conservative deduplication, lexical retrieval, source-linked context and restart checkpoints are used. No extra embedding model, vector service, model router or training is promoted without measured benefit.

**Release work still required:** Run the separately permitted catalogue/content acquisition proof on real endpoints; measure useful non-hub current suppliers and complete request/byte/storage/infrastructure cost. Compare hubs-only, archive-only and combined routes against an independently labelled real supplier pool under equal limits. Review robots/source access, unresolved service areas, freshness, identity errors and coverage. Validate one runtime model, target backup restore/migrations, roles, monitoring and operating ownership. Then separately approve a small supervised pilot. Offline comparisons prove engineering paths only; they cannot establish precision, recall or market completeness. Supplier correspondence and commitments retain separate controlled-action gates and buyer authority.

**Approval and evidence:** `docs/governance/implementation/automatic-wider-web-discovery-2026-10-18/APPROVED_SCOPE.json`; current verification and remaining gates are recorded alongside it. Formal research questions, ACC interventions, the 240-run study, five roles, brand and prior operating scope are preserved.

### Disabled-first operation and recovery

The checked-in `config/supplier-index-pilot.example.json` keeps enabled/public_read/collection/live_approved/automatic_discovery.enabled false. No runtime configuration is activated by this change. Review real prices, permission basis, recipe and deny exceptions through existing draft → validate → Release Owner activation before a separate pilot.

Run the existing worker as `uv run --directory backend saqr-worker --mode collection --queued` only in a separately released environment. It processes Operator-approved saved jobs and creates no scheduled jobs; `--job-id` remains available. Offline fixture jobs are exercised through the injected test harness; the recorded queue worker never provides a network fallback for fixtures. Start one finite job from Settings → Connections → Supplier index; inspect generated selection, dates, receipts and cutoffs. Stop is immediate for future publication; received bytes still count. Resume does not clear usage or change the frozen release list. Unknown charges require reconciliation, not an allowance reset.

Before deployment, stop workers and use SQLite's coordinated backup API; restore into an isolated target, apply migrations twice and check foreign-key/integrity results. Rollback application code only with a coordinated compatible backup: migration 023 is additive but an older writer cannot process new automatic job kinds. Keep canonical evidence and request receipts; the bounded derived cache may be discarded. No real database is modified by the repository tests.

Current automatic-source admission is rechecked for indexed current pages, case page reads and final reuse. A changed public-site rule or deny exception invalidates the old admission; it cannot authorize a fresh read or handoff. Historical text remains inspectable as a dated lead under its retained source permission.

## Automatic discovery · final cleanup

The collection queue skips work whose saved due time has not arrived. Live manual-archive jobs are rejected at start, resume and execution; their history and usage remain retained. Explicit job domain/page ceilings can only narrow the frozen recipe. Catalogue services do not count as supplier domains. A rate-limit response retains its status and Retry-After header, receives a known usage receipt, and requires an explicit eligible retry within the original deadline and cumulative allowance. Invalid ranges cannot publish. Corrupt derived cache files are evicted and reacquired under the same budget; lowering the cache quota removes only disposable cached ranges, never canonical evidence or receipts.

Current process/data flow and owner/evidence release checklist: [automatic discovery implementation](reviews/2026-10-18-automatic-wider-web-discovery-implementation/index.html#live). The separate case worker, Model Service, full final review and buyer-controlled commercial actions are unchanged.
