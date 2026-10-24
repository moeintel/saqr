# Saqr implementation status

> Current Market Research implementation: automatic trusted-hub and wider-web acquisition from an approved recipe, finite collection jobs, dated public index and current evidence gates. Authority: Master Proposal v1.10 / Research core v1.5 (18 October 2026). [Implementation and live-release gates](reviews/2026-10-18-automatic-wider-web-discovery-implementation/index.html). Live operations remain disabled. Earlier dated sections record their historical baseline.


Updated: 10 October 2026<br>
Controlled source: `docs/reference/SAQR_MASTER_PROPOSAL_V1_6_2026-10-10.md`<br>
Verified SHA-256: `64b34ed5aef87267a3992d3a0f27231f9a43c62cc6aab495856442ee4f6ac8a3`

## Three states that must remain separate

1. **LOCAL APPLICATION IMPLEMENTED:** the buyer-controlled workflow and replay/sandbox paths operate locally. The full first-implementation sourcing scope is incomplete without permitted live discovery, a controlled real mailbox and authentic cases. External deployment remains unverified.
2. **EXPERIMENTS COMPLETED WITH CREDIBLE EVIDENCE:** not complete. Fixture experiments ran; authentic grouped data, independent labels, runtime model access and full controller trials are missing.
3. **ASSESSMENT PACKAGE READY AGAINST AVAILABLE OFFICIAL REQUIREMENTS:** working drafts and reproducibility evidence are prepared. Final PDFs, collaborator/team facts, faculty reuse conditions, authentic results and later milestone instructions remain pending.

## Independent AI project workspace — 8 October 2026

The user-requested complete project presentation is copied into `web/src/ai-project/`. It retains all five current tabs, original document headers and formatting, Explore indexes, illustrations, fonts, course and project details, source files, PDFs and PowerPoint. The main sourcing rail exposes **AI project** below Settings Center; Settings has the same entry in its sidebar. The return link preserves the originating destination or Settings page, and refresh/history retain the selected document tab.

Saqr serves this workspace through its existing server without running or reading StudyBook. The snapshot registry records 159 imported files: 154 retain exact source bytes; five JavaScript files change local URL locations only. The complete Master Proposal matches Saqr's controlled reference byte-for-byte. This is a versioned copy; later approved revisions require local synchronization and a new hash record. It adds no new research results, faculty approval, live sourcing permission or document-editing capability.

Verification passed 71 backend tests and 38 web tests, module syntax checks and the static build. All five tabs passed desktop checks at 1319 × 1100, 1440 × 900 and 1920 × 1080. The original 55/12/9/2/8-page counts, Explore navigation, history, refresh, both entry paths and exact return context were preserved. All 59 rendered local destinations returned HTTP 200; the five PDFs and PowerPoint response hashes match the source exports. The browser reported successful download starts but did not expose a native saved-file event. All 311 prior files outside the seven approved integration/documentation paths retain their predecessor bytes. The verification record is `docs/governance/implementation/ai-project-copy-2026-10-08/RECORD.json`.

## P4 category gate — 8 October 2026

The first authentic category is **event photography services in Abu Dhabi, UAE**. This records the approved category and geography only. Local operating configuration version 2 was drafted, validated and activated through the controlled Settings lifecycle; version 1 remains superseded in the runtime record. Live discovery, supplier website access, mailbox activity and supplier contact remain disabled. P4 is still blocked pending an approved provider or source set, automated-access decision, snapshot-retention decision, authorized mailbox and recipients, polling or webhook permission, and contact budget.

Verification passed 71 backend tests, including a focused check of the runtime and new-case authority defaults, plus the unchanged 26 web behavior tests, syntax checks and static build. The locked Master Proposal SHA-256 remains unchanged.

## Identity and access P1 — 7 October 2026

The approved P1 in `docs/reviews/2026-10-07-settings-production-completion/PLAN.html` is implemented. All protected API routes now require either the loopback-only development identity or a valid opaque server session created after OIDC authorization-code login with PKCE, state and nonce validation. Production fails closed when OIDC configuration is incomplete. Provider tokens are validated and discarded; only the opaque Saqr session identifier is stored in an HttpOnly cookie.

Roles and case grants are separate. A role grants a responsibility, while `case_access` limits which cases it can reach. Portfolio counts, supplier rows, quotation rows, evidence, activity, documents and mutations are built through a case-scoped repository. Workspace Administrator does not inherit case, recovery or commercial authority. Recovery requires Operator and is limited to that operator's granted cases. Unsafe requests require a session-bound CSRF token. Denied access and protected writes are recorded in a separate access audit.

The browser checks the session before loading sourcing records. Local use is labelled **Development identity · loopback only**. Production shows a sign-in gate or an identity-configuration gate before requesting case data. The public health route now exposes readiness only; runtime model, mailbox and scope details moved to an authenticated route.

Verification passed 64 backend tests and the unchanged 24 web behavior tests plus syntax and static build. Focused security coverage proves fail-closed production, cross-case row and count isolation, CSRF enforcement, administrator separation, case-scoped recovery, logout revocation, hashed OIDC state with nonce/PKCE and denial auditing. This does not configure an external identity provider, deploy Saqr, grant live supplier contact or satisfy P4–P6.

## Settings Center and versioned configuration P2 — 8 October 2026

The approved P2 uses one desktop Settings Center with **My workspace**, **Administration** and **Academic** workspaces. Personal appearance, reading scale, motion, Mira/Rami choice and start destination are saved per authenticated principal. Existing browser keys are imported once; a signed-out browser retains only a local fallback. Reset restores personal defaults and cannot remove cases, evidence, authority or research records.

Administration is permission aware. Workspace Administrator manages roles and can draft configuration without inheriting case visibility, recovery access or commercial authority. Case grants can be changed only for cases the administrator is separately permitted to see. Operator validates a draft; Release Owner activates it. Every configuration version preserves its reason, actor, timestamps and validation result. Browser-visible configuration excludes unknown fields and secret values. Enabled search or mailbox settings remain invalid until the P4 external gates are satisfied.

The Administration view reports integration state without credential contents, durable operations and recovery status, release gates and recent access decisions. Legacy `?view=system` and `?view=research` links map to the matching Settings workspace. Isolated desktop browser acceptance covered saved personal preferences, all three workspaces, draft → validate → activate, legacy direct links, zero horizontal overflow and zero console warnings/errors. Phone and tablet remain deferred.

## Settings experience redesign — 8 October 2026

The separately approved redesign replaces the three broad Settings tabs with one contextual desktop shell and fifteen direct-linkable pages under **My workspace**, **Administration**, and **Research & evidence**. The sourcing rail returns outside Settings. Settings search filters capabilities; Back to sourcing preserves the originating case or destination. Existing `personal`, `administration`, and `academic` route keys and legacy links remain compatible.

Personal pages show real layout samples, companion portraits, reading size and device motion state. Saves report pending, success or failure inline. Reset, membership and configuration changes are reviewed; one role or case grant changes per operation. Configuration preparation, Operator validation and Release Owner activation remain separate. Retention values are recorded policy, not evidence of automated deletion. Connections expose credential presence only.

Operations presents the existing permitted case trace, with saved actions, ACC interventions, outbox, model measurements and activity. Unknown measurements remain unknown. Buyer-only trace access does not expose administration. Research pages preserve the exact locked question, five specialist responsibilities, seven ACC responses, separate course contributions, negative fixture finding, zero-model-call local replay and unrun four-variant protocol. The Master Proposal entry is lock metadata only; existing allowlisted methods/results routes remain authenticated.

All mutation acceptance used an isolated temporary database and synthetic identities. Fifteen loaded pages passed at 1280 × 800, 1440 × 900 and 1920 × 1080 without horizontal overflow or missing images. Browser acceptance covered saved preferences, failures, reviewed reset, access changes and last-administrator denial, configuration lifecycle, academic permission/reviewer/frozen-run lifecycle, seed zero, immutable negative-result hashing, recovery, legacy links, keyboard focus and guarded Back/Forward. Unsaved input is retained in a stable native dialog with an in-app discard decision. Background polling does not replace Settings or open dialogs.

Verification passed 71 backend tests and 34 web tests, module syntax checks and the static build. All 218 protected files match the predecessor bytes; the original sourcing CSS is an unchanged prefix. The protected-source manifest and approved change set are retained in `docs/governance/implementation/settings-experience-v2-2026-10-08/`. Backend APIs, schemas, research artifacts, brand/assets and other chat work remain unchanged. Production setup, live suppliers, authentic academic data and completed research remain separate gates; phone/tablet design remains deferred.

## Academic configuration and run registry P3 — 8 October 2026

Migration `006_academic_registry.sql` and `AcademicRegistry` implement the approved academic control path without changing the locked proposal. Researcher registers an exact allowlisted dataset snapshot and declared use; Data Owner separately permits or restricts it. Reviewer assignments accept only an active principal with the Reviewer role. Academic runs are versioned records with draft, validation, frozen inputs, queue state and an immutable allowlisted result hash.

Applied NLP cannot freeze without a permitted matching dataset snapshot and at least one matching reviewer assignment. Only `nlp_development_fixture`, `production_local_replay` and `acc_protocol_check` can be queued. The existing negative NLP result remains negative. The Production replay remains a technical check. The ACC record remains inconclusive and says that the experiment has not run. K2 SFT/DPO, LoRA, learned ACC and other capstone training are not available jobs.

Verification passed 70 backend tests and 25 web tests plus syntax and static build. Focused coverage proves permission separation, role-checked reviewer assignment, invalid-freeze recovery, held-constant dataset hash and seed, allowlisted queueing, immutable result hashing, preserved negative/inconclusive outcomes and rejected capstone jobs. The isolated desktop browser completed request → permit → assign reviewer → draft → freeze → queue → register result with no horizontal overflow and no console warnings/errors.

## Regional Command and portfolio Unit A — 7 October 2026

The approved Unit A in `docs/reviews/2026-10-07-command-implementation/PROPOSAL.html` is implemented. Saqr now opens on a desktop **Command** workspace and provides five portfolio destinations: Command, Cases, Suppliers, Quotations, and Evidence & knowledge. They are read-only projections over the existing case, supplier, quotation, evidence and audit records; this unit adds no database migration, supplier master, inference route or model call.

Recorded records remain the default. The ten-case regional field is available only as a labelled fixture view. A case that needs buyer attention remains independently classifiable by its execution state, so an unresolved question can require the buyer while the case is still not started. Current quotation counts remain separate from quotation-revision counts. Supplier, reply, evidence and search results carry exact existing case destinations and retain their source context; local search is deterministic and does not run market discovery.

The right rail shows all five approved specialist roles without claiming that a role is executing unless a saved record confirms it. The map retains the dark operational field across Precision, Editorial and Command styles, each with light and dark chrome. Motion follows the browser preference and operating-system reduced-motion setting. The nine approved falcon source frames remain unchanged.

Acceptance passed with 56 backend tests and 23 web tests plus syntax and static build. Isolated Codex-browser inspection covered 1280×800, 1440×900 and 1920×1080, all six appearance pairs, keyboard map selection, Back/Forward state, recorded/fixture boundaries, quotation revisions, search destinations, polling failure retention, reduced motion, scan motion and one full falcon interval. The engineering fixture used 100 cases, 1,000 suppliers, 2,000 quotation revisions and 10,000 audit events: portfolio summary p95 was 127.93 ms and local search p95 was 495.36 ms against the approved 500 ms target. Phone and tablet work remains deferred. Live discovery, supplier contact, shared identity/access, hosting and an authentic pilot remain Units B and C, not delivered capability.

### Polling stability correction

The approved follow-up removes timestamp-only workspace rebuilds. Saqr still checks for recorded changes every three seconds, but Command, Settings and the portfolio destinations now re-render only when business data or an error state changes. This preserves focus, scroll position and motion continuity during an unchanged poll. A focused web regression test distinguishes volatile `as_of` timestamps from material sourcing changes; the complete web suite now contains 24 passing tests.

### Regional falcon layer · Version 13

The approved display revision scales the existing Al-Hurr presence from 118×126 to 354×378 pixels, exactly 300% in each dimension. The presence is now an independent layer above the deep-navy map field and below its heading, controls, routes, map and status. It fades in when Command is entered or refreshed, plays the nine existing frames once over 8.5 seconds, then disappears. Background polling does not restart it. Reduced motion shows one quiet mid-wing frame once for 2.8 seconds. No falcon asset, sourcing state, polling behavior or non-desktop layout changed.

The approved Version 13.1 placement follow-up anchors the same 354×378 layer in the map panel's upper-left beneath the Emirate coverage heading. Restrained tonal blending and a diagonal mask soften it into the navy field while preserving the heading and controls above it. Size, frames, one-shot trigger, reduced-motion path and sourcing behavior remain unchanged.

The approved Version 13.2 motion follow-up restores the smaller Version 12 cadence: a 420 ms entrance delay followed by the same compact nine-pose movement window of approximately 1.81 seconds. The animation still runs for one iteration only and remains hidden afterward; its 354×378 size, integrated upper-left placement and reduced-motion path remain unchanged.

The approved Version 13.3 landing treatment replaces that nine-pose movement with twenty newly generated, transparent Al-Hurr frames derived from the approved master. The frames are normalized to one 1199×1312 canvas and delivered as optimized WebP assets. A 220 ms delay leads into a 3.8-second one-shot approach, bank and climb: the full wing cycle completes during the visible pass, then the Falcon exits toward the upper-right and disappears. It retains the 354×378 presentation layer behind the heading and operating objects, never restarts during polling, and keeps the existing static reduced-motion alternative.

The approved Version 13.4 departure extension preserves those first twenty assets and adds eight transparent exit poses. Frames 21–28 complete a second wingbeat during the existing upper-right departure window, so Al-Hurr no longer holds one pose while leaving the field. The total 3.8-second duration, 220 ms delay, 354×378 layer, one-shot trigger, polling boundary and reduced-motion frame remain unchanged. Static checks, 26 web tests, the production build, 71 backend tests, asset hashes and a separate-browser motion inspection all passed.

## Local authority and evidence experience — 7 October 2026

The approved first unit of `docs/reviews/2026-10-07-settings-experience/AUTHORITY_UI_CHANGESET.md` is implemented. Intake now has a separate **Set case authority** step. The browser submits the exact mandate and completion rule the buyer reviews, and the API rejects omitted authority, unknown actions and purchase authority. Case desk shows the saved rule and an amendment form; each amendment has a reason and immutable version history. A changed mandate or completion rule invalidates earlier comparisons and queued sandbox sends through the existing context check. The buyer still controls all awards and commitments.

The pre-merge audit added the authority version to the context check after version 1: restoring earlier rule values cannot revive older work, including after restart. Its regression test failed before the fix and passed afterward. The final gates passed 52 backend tests and 21 web tests, plus syntax/build, the proposal lock and all 20 brand hashes.

**System Record** is a read-only operating trace of recorded runs, role actions, ACC interventions, outbox state, model calls and audit events. **Research Evidence** separates the two Fall assessments from the later individual capstone. It links allowlisted source artifacts and their hashes, including the negative NLP development result, the 25-case local Production replay with zero model calls, and the unrun ACC protocol. P1 protects both with authenticated roles and case grants; P2 presents them inside the permission-aware Settings Center; P3 adds separate dataset permission, reviewer and frozen-run records. External identity-provider configuration, live supplier contact, a final award record and capstone experiments remain separate work. The dated record for the original delivery is `docs/governance/implementation/SAQR_AUTHORITY_EVIDENCE_2026-10-07.json`.

## Approved capability surfacing and review correction — 7 October 2026

The saved-case view now opens first; the ten-case regional scenario remains explicitly illustrative. Case desk provides direct links and counts for recorded agent work, ACC interventions, activity/recovery and permitted reusable knowledge. The Evidence summary also links to permitted knowledge. Browser attachment controls advertise all six text-extractable formats supported by the parser: TXT, MD, JSON, CSV, PDF and DOCX.

The direct quotation API now requires source evidence in the same case/supplier. Neither it nor a later supplier reply clears an earlier inbound message awaiting review. The buyer can review that exact message with a recorded note, optionally capturing its quotation terms as a new revision linked to the original passage in the same transaction; other replies stay pending. The existing reply-plus-quote form still links its captured quote to the original passage. An API quote without evidence now returns 422, so clients using that route must supply a source link.

This is local workflow and discoverability work. Search is still disabled by default, mailbox delivery is still a local sandbox, and the labelled replay is still fixture data. No authentic supplier contact, live market result, independent reviewer judgment, chronological reuse result or completed ACC comparative study is claimed. Completing those approved recommendations depends on permitted real sources, an authorized mailbox and genuine cases; none were supplied for this pass. The locked proposal, brand, assessment packages and exports were not edited.

The bounded approval, baseline and verification are recorded in `docs/governance/implementation/SAQR_CAPABILITY_SURFACING_2026-10-07.json`. A separate Version 12 brand motion commit (`33d627f`) landed in the shared branch during this pass and was not part of this capability change.

## Capability map

| Master Proposal source | Current requirement | Implementing files | Verification/result | External blocker or limit |
|---|---|---|---|---|
| §§1–3 | Request-to-decision sourcing workflow | `workflows/case_flow.py`, API, buyer workspace | Development chair case reaches a supported decision-ready package. | No live supplier pilot authorized. |
| §2 | One initial category, jurisdiction, language and mailbox | `config/current-scope.json`, request form, sandbox mailbox | Event photography services / Abu Dhabi, UAE / en defaults; category remains configurable; local mailbox writes files. | Authentic permitted corpus, provider decision and mailbox credential pending. |
| §§3,5 | Five approved specialist roles | `agents/*.py` | Inputs/outputs/authority expressed in role modules and integrated workflow. | Runtime model not configured. |
| §4 | Versioned evidence and source traceability | migration, `repository.py`, evidence drawer | Source passage, scope, dates, version and status are visible. | Authentic records/permissions pending. |
| §4 | Supplier/pricing knowledge reuse with access/freshness checks | `evidence/reuse.py`, Evidence view | Security test excludes case-confidential evidence; stale reusable record is flagged and request-condition recheck required. | Authentic chronological corpus pending. |
| §§3–5 | Requirement and quotation versions | repository, requirement editor, supplier workbench | API tests preserve requirement v1/v2 and five quote revisions; a new version returns the case to active work and marks the prior decision package stale. | None for local operation. |
| §§3–5 | Mandatory gates before price; missing remains unknown | comparison agent, gate matcher | Unit/security tests; Supplier C delivery is unknown, cheap failing supplier is not recommended. | Currency/tax conversion beyond explicitly supplied same-currency terms is not configured. |
| §§3,5,8 | Buyer mandate and hard authority boundary | `controls/mandate.py`, `controls/identity.py`, `controls/access.py`, message API | Purchase/award/payment/signing/change requirement blocked; OIDC/session, role and case denial paths tested. | External OIDC tenant and production deployment remain unconfigured. |
| §§5,8 | Durable actions, events and recovery | migrations, `actions.py`, `outbox.py`, `recovery.py`, worker | Duplicate events ignored; restart, backup, rollback and reconcile-before-retry tested. | External provider reconciliation semantics unverified. |
| §5 | ACC builder/assessment/controller/interventions separation | `context/*.py` | All seven responses covered; interventions persist. | Four-arm model comparison not run. |
| §5 | Replaceable Model Service | `model_service/` | Missing provider, slow intake response and malformed output fail honestly in tests. Two isolated end-to-end intake calls returned validated briefs from the configured IFM/K2 endpoint with explicit JSON mode and intake-only low reasoning. | The two outputs varied in extracted requirement and question counts; authentic-case quality and broader provider availability remain unproven. |
| §§4–5 | Search, mailbox and document adapters | `integrations/` | Replay search, sandbox mailbox, TXT/MD/JSON/CSV/PDF/DOCX parsers; unsupported files are retained with recoverable status. | Permitted web search, live mailbox and OCR unavailable. |
| §§5,8 | Operational records and health | audit log, access audit, action/intervention/model-call tables, `/api/health`, protected `/api/runtime-status` | Local audit/activity view, access denials and structured replay result. | Central metrics/tracing/alerts and production uptime not deployed. |
| §§1–5,10 | Premium buyer workspace | `web/src/` | Attention-ordered sourcing desk; persistent five-stage journey; connected buyer-outcome, supplier-field and commercial-outcome flow; one buyer station; four case views; latest-first supplier terms and deltas; shared source inspector; recorded-state replay; version-bound prose drafts; contextual Mira/Rami presence. | No external user/beta feedback. |
| §6 | NLP retrieval/extraction comparisons | `evaluations/nlp/` | Runner produced actual fixture metrics and negative retrieval finding. | Authentic data, embedding model and independent ground truth missing. |
| §6 | Four controller variants | `evaluations/acc/variants.json` | Protocol/configuration prepared only. | Authentic cases, frozen protocol, model access and budget missing. |
| §§6–7 | Controlled academic records | migration 006, `evidence/academic.py`, Settings Center Academic | Dataset permission, Reviewer assignment and allowlisted run lifecycle tested; result hashes and negative/inconclusive outcomes preserved. | Authentic permitted datasets, independent external reviewers and completed ACC experiment remain missing. |
| §§6,8 | Production replay and recovery evidence | `evaluations/system/` | 25 local cases, queue 25→0, restart/backup/rollback success; processing metrics recorded. | Supplier wait, external load, provider cost and availability unmeasured. |
| §7 | Applied NLP package | `docs/assessments/applied_nlp/` | Five-heading proposal draft, methods, data card, checklist and defense material. | Final PDF, team, authentic results and reviewers pending. |
| §7 | AI in Production package | `docs/assessments/ai_in_production/` | Eleven-section draft, measured replay, checklist and defense material. | External deployment/beta, team and later detailed milestone instructions pending. |
| §7 and capstone boundary | Keep K2 SFT/DPO for later capstone | Model boundary and `assessment-boundaries.md` | No training folders/pipelines or learned ACC created. | Starting checkpoint, compute, training permission and review capacity deliberately deferred. |
| §§8–9 | Deployment and operating instructions | `deploy/`, identity/access controls, `docs/runbook.md` | Local Docker configuration, fail-closed OIDC boundary and backup/recovery/rollback procedure. | OIDC tenant values, TLS, secret store, managed database and hosting access absent. |

## Latest verification record

| Check | Command | Result |
|---|---|---|
| Python syntax/package | `cd backend && uv sync --all-extras && uv run python -m compileall -q src` | Passed after fixing package README and one syntax defect. |
| Backend behavior | `uv run --project backend pytest -q` | Passed: 70 tests, including prior workflow/authority/recovery coverage plus identity, case isolation, CSRF, OIDC, per-person preferences, membership separation, versioned configuration, P4 adapter-gate checks and the academic registry lifecycle. One dependency deprecation warning from FastAPI/Starlette's test client remains. |
| Web behavior/syntax/build | `cd web && npm run check && npm test && npm run build` | Passed: syntax, 25 focused Node tests and static build. Settings coverage distinguishes personal, Administration and Academic responsibilities and renders immutable result hashes; existing intake, authority, commercial, journey, portfolio and evidence tests continue to pass. |
| NLP development run | `PYTHONPATH=backend/src backend/.venv/bin/python evaluations/nlp/run.py` | Completed; output in `evaluations/nlp/results/`. |
| Production local replay | `PYTHONPATH=backend/src backend/.venv/bin/python evaluations/system/run.py` | Completed; output in `evaluations/system/results/`. |
| Browser journey | Isolated local API/database plus Codex in-app browser inspection | Unit A passed at 1280×800, 1440×900 and 1920×1080: exact Command geometry, all five roles, map keyboard selection, saved search/filter state, supplier and quotation drill-down, Back/Forward, six appearance pairs, reduced motion, polling recovery and honest recorded/fixture empty states. Phone and tablet verification is deferred by instruction. |
| P3 desktop browser | Isolated local API/database plus Codex in-app browser inspection | Dataset request, Data Owner permission, Reviewer assignment, draft, freeze, queue and immutable negative result completed at 1707×960 with zero horizontal overflow and zero console warnings/errors. |
| Historical parent preservation | Pre-migration StudyBook checks | Passed before separation, including the locked Saqr v1.1 diff, project exports and 5,238 release assertions. |
| Source lock | SHA-256 against `SOURCE_LOCK.json` | Passed after implementation: `7eed261c75522d85d129a44ef3325640e297006a9d2e6b848f3a2a7d9ff51836`. |

## Exact external inputs still needed

1. Permitted authentic requests, quotations and messages with data-use/access decisions, plus independent reviewers.
2. Permitted owned-index source profiles and archive inputs, finite operating allowances and reviewed activation; a separately permitted mailbox with test recipients for correspondence.
3. Validated runtime model availability, structured-output quality and experiment budget; K2 checkpoint/access if it is the evaluated family.
4. External deployment environment, OIDC provider/tenant values, initial administrator subject, managed secret handling and beta/pilot authorization.
5. Confirmed collaborators, AI-assistance disclosure format, cross-course reuse rules and detailed instructions for later Production milestones.

## Approved upgrade verification — 6 October 2026

The three-pass upgrade applies the separate approved experience proposal. The Master Proposal, source locks, assessment packages, StudyBook representation and existing brand assets remain unchanged. Its implementation record is retained in `docs/governance/implementation/SAQR_UX_UPGRADE_2026-10-06.json`; the historical screenshots remain frozen in the academic repository.

Browser verification uses isolated SQLite and mailbox paths. It covers continued sourcing, durable waiting, a reviewed reply/quotation revision, source inspection, unavailable generation, and successful draft edit/save/reopen/apply using an explicitly labelled development replay. Quantity correction changes current facts and blocks stale Apply while retaining accepted prose. Replay is not configured in the user's normal runtime.

The five role modules now participate in the case run. Narrative generation uses Model Service; live source collection needs a permitted adapter, and extracted requirements/quotation fields need user review. Provider quality, authentic supplier operation, production authentication/deployment and academic results remain unverified. Earlier fixture evaluation outputs are preserved; they are not presented as a fresh evaluation of this upgrade.

## Buyer workspace v2 verification — 6 October 2026

The approved five-pass buyer-workspace plan is applied without a migration, orchestration change or new business module. The case-list endpoint gained an additive read summary; the browser derives queue order and labels without persisting scores. The implementation record is retained in `docs/governance/implementation/SAQR_BUYER_WORKSPACE_V2_2026-10-06.json`.

Browser writes used an isolated temporary SQLite database, document path and sandbox mailbox on port 4312. The existing user case was not changed. Source locks, the Master Proposal and locked Saqr/Mira/Rami brand bytes are checked separately from implementation files. Passing UI checks does not establish live provider readiness, authentic sourcing quality, external user acceptance or academic evidence.

## Buyer workspace completion pass — 6 October 2026

The approved presentation-only completion pass is applied to the supplier, evidence, decision, workflow and controlled-writing surfaces. It does not change an API, database, specialist-agent responsibility, workflow rule, deterministic commercial gate, ACC behavior or buyer authority. The source views now keep recorded quotations, mandatory conditions, unresolved terms, evidence state and the next permitted buyer action in the primary reading path.

Browser verification passed at 1440×900, 1024×768 and 390×844 without page-wide overflow. The phone decision matrix uses intentional local horizontal scrolling. Keyboard tab navigation, supplier selection, K2 writing disclosures, reduced-motion control, browser Back, evidence source open/close and return focus all passed. No application runtime error remained. The source build completed with 24 files; the pre-existing generated `web/dist` directory was restored afterward so generated output did not enter this bounded source change.

## Integrated case experience verification — 6 October 2026

The approved integrated-experience change adds the persistent Define → Explore → Qualify → Engage → Decide journey, the case-in-motion surface and one buyer station. These are read-only projections of existing case artifacts and existing actions. No database migration, backend service, agent name, business rule, supplier permission, ACC behavior, Model Service boundary or buyer-authority rule changed.

The pre-change archive remains frozen in the academic repository; the bounded approval and result are retained in `docs/governance/implementation/SAQR_INTEGRATED_CASE_EXPERIENCE_2026-10-06.json`. Browser checks cover the journey rail, journey-to-view navigation, truthful recorded-stage replay, current-title consistency, buyer-station hierarchy, desktop/tablet composition and the phone flow. The phone journey and commercial tables use intentional local horizontal scrolling. No browser warning or error was recorded.

## AI-guided request intake verification — 6 October 2026

The approved intake replaces the five-field case-creation form with one natural-language request, an editable proposed brief and explicit buyer confirmation. The model remains behind the shared Model Service. The deterministic fallback is labelled, buyer answers become structured requirements, unanswered conditions remain open, and no case is written before confirmation.

Browser QA used an isolated SQLite database, document directory and sandbox mailbox on port 4313. The photographer scenario created requirement version 1 with three mandatory conditions and one unresolved buyer question. Supplier, message and outbox counts remained zero. The empty-request guard, edit-and-return path, dialog reset, loading state, fallback attribution, confirmation and post-create case desk were exercised with normal controls. Desktop visual checks covered the composer, dense review state and confirmation footer without horizontal overflow. Phone-specific layout work and verification are deferred by the user's instruction of 6 October 2026.

The first IFM/K2 intake QA call exceeded the original 15-second limit, so Saqr displayed the transparent deterministic fallback and recorded the failed call without exposing the credential. A later direct endpoint check succeeded, but the first approved JSON repair still exhausted its output budget on the detailed nested transport schema. The approved compatibility amendment now uses the provider's explicit JSON mode, a 2,048-token cap, intake-only low reasoning, a shallow transport shape, exact `IntakeProposal` validation and a 30-second intake timeout. The deterministic baseline remains local and available only as the labelled fallback.

Two isolated end-to-end calls through `/api/intake/interpret` then returned `Powered by K2` in 6.586 and 6.874 seconds. Both passed Saqr's exact proposal validation and created zero cases before buyer confirmation. The outputs varied between nine and ten extracted requirements and between zero and five unresolved questions, so this verifies the repaired integration path rather than sourcing quality, stability or academic results. The intake approval, exclusions, preserved baseline and checks are retained in `docs/governance/implementation/SAQR_AI_INTAKE_2026-10-06.json`.

## Standalone repository verification — 6 October 2026

The active product moved from the `AIBrain_2026_Fall/SAQR` subtree to the private `MoeIntel/saqr` repository. The tracked subtree history, local `.env`, runtime case state, controlled proposal copies, governance records, official exports and locked brand assets were preserved. Secrets and runtime data remain ignored.

The standalone checkout passed 44 backend tests, 17 web tests, the static web build, API health and a live K2 intake call that created no case before confirmation. The NLP development-fixture runner completed. The system evaluation runner currently stops because its fixture passes no `subject` to the newer staged-message contract; this is an existing evaluation-fixture defect and was not changed during the repository-only migration.

## Market Research methods — 9 October 2026

Locked reference v1.4 adds the approved five research activities, permitted prior-case leads, distinct claim sources, saved supplier questions and explicitly sourced recorded answers. The architecture UI stores both approved explanations and reserves the other four specialist slots. External search and live delivery remain subject to their existing release controls. See `governance/implementation/market-research-methods-2026-10-09/APPROVED_METHODS.md` and the final audit for this bounded change.

### Market Research core · 10 October 2026

Master v1.6 and `docs/reference/SAQR_MARKET_RESEARCH_CORE_V1_1_2026-10-10.md` lock the approved component design: adaptive research, relevant saved-passage retrieval, controlled selected-source reading, evidence-based findings, finite usage, the 14-group menu and Marketing & Media first pilot. The approved local component is implemented and tested with hypothetical sources; live search quality and category coverage remain unvalidated. The inline Settings explanation and research-page guide match this boundary. Operating scope, old case labels and external activation are preserved. Conversation-led area review and location-independent overviews are implemented. Prior exports retain their approved versions pending design approval for re-export.

### Combined local verification · 10 October 2026

The full suite passes 239 backend and 125 frontend tests, syntax checks and the static build. The hypothetical photography case completes clarification, reviewed goal, discovery, selected-source reading, plan revision, source-linked findings and explicit candidate/question handoff in seven counted requests. A focused market answer has a separate ready outcome from supplier findings. Live discovery remains disabled; no authentic supplier suitability, production readiness or live quality is claimed.

The already-approved Appearance changes from remote main `f0ab636` are combined with the local Research work, preserving both shared-file changes. Main app port 4310 was refreshed; all six existing case IDs and prior connection/scope settings were preserved. Private runtime backup and complete before/final working-file checkpoints are outside Git. The original hypothetical preview on 4326 remains isolated. Research work is uncommitted and no push occurred. See `docs/governance/implementation/market-research-development-2026-10-10/VERIFICATION.json`.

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

Current automatic-source admission is rechecked for indexed current pages, case page reads and final reuse. A changed public-site rule or deny exception invalidates the old admission; it cannot authorize a fresh read or handoff. Historical text remains inspectable as a dated lead under its retained source permission.

## Current implementation entry points · cleanup, 18 October 2026

Use [the current technical architecture and release checklist](reviews/2026-10-18-automatic-wider-web-discovery-implementation/index.html) and [the consolidated five-agent concepts](../five-agents-concepts.html). Earlier dated sections and locked references document their own baseline, including retired manual archive workflows and older source-policy versions. They do not activate a provider or override current source-policy v5.

Only automatic recipe-driven live archive acquisition is supported. Old live manual jobs are fenced at execution and resume. The separate collection worker claims ready saved jobs; job-specific domain/page caps narrow recipe ceilings. Current range errors retain retry headers and durable receipts. Six untracked predecessor preview folders were removed from the active checkout after verified local backup; the preservation manifest is in `governance/implementation/automatic-discovery-cleanup-2026-10-18/RESIDUAL_FILES.json`. Locked proposals, brand, exports, operating scope and the eight unrelated concepts views remain preserved.
