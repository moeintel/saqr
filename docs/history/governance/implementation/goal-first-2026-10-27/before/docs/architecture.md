# Saqr architecture

Current source account · 24 October 2026. Proposal: [Master v2.9](reference/SAQR_MASTER_PROPOSAL_V2_9_2026-10-26.md). Implementation evidence: [current status](implementation-status.md). This describes existing behavior and explicitly marks planned work.

## One case, five roles, buyer authority

1. **Understand the request.** The buyer confirms the purchasing need, requirements, limits and authority. Saqr saves their versions in one case.
2. **Find and check evidence.** Research searches permitted saved, private-directory and public sources. Private source text stays local. Public collection, when separately admitted, is finite and accounted for.
3. **Qualify and request missing terms.** Current evidence supports each condition or leaves it unknown. Controlled drafts and sandbox messages ask for missing supplier facts; live correspondence is not currently enabled.
4. **Compare supported offers.** Deterministic code checks mandatory conditions before price/preferences and produces a supported or explicitly incomplete decision package. Changed requirements, sources or rights invalidate dependent results.
5. **Return control to the buyer.** The buyer decides. The workflow records what happened, unresolved work and any safe recovery. It cannot award, sign, pay or purchase on the buyer's behalf.

Evidence gaps return to research or controlled questions. Buyer ambiguity returns to the buyer. A changed source or authority stops affected work. Recovery rechecks current state; it does not replay uncertain effects blindly.

The Desk map uses the workspace palette and a faint border, with Recent activity and Current cases below it. Its canvas grows through 150% zoom to keep the whole map visible; higher zoom retains panning. Compact and expanded views share the camera and use the saved agent portraits for recorded assignments, without implying that a specialist is currently executing.

The 27 October browser-comment update keeps a compact direct-entry composer mounted in each specialist lobby. Start focuses that same field without unfolding or replacing it; typed drafts stay in place. The body is inset to 94% beneath the masthead. The sidebar uses “New sourcing case.” Portfolio dashboards place recorded metrics above one compact filter row, with full-value accessible labels and single-line records. Saved search retains its direct-child host and existing result-only mode. The supplier directory separately shows permitted total, needs-review, filtered and loaded counts; none is qualification.

Within the selected workspace, record sections, filters, research evidence and recovery controls remain visible under headings. Tabs organise distinct views; content does not require an expand/collapse step. Case and agent lists show every already-loaded permitted record, with search retained. Portfolio rows open a selected-record section after the list; selecting the same record keeps its contents and drafts in place. Reads retain their access checks and reject stale responses. Source links scroll to the visible section without remounting edited forms. About, Settings and AI Project share the current `agents/guide-view.js` renderer; the original guide alias remains frozen history.

The project tabs share one full-width header. Project Proposal, Applied NLP and the Supporting Appendix use fixed A4 reading pages with the same typography, margins and folios; each reader opens its own contents index on direct entry. These UI projections preserve the approved document wording and existing PDF exports.

**AI Project → SAQR’s Agents** presents the shared five-agent guide inside the project workspace. Its portrait badges sit in the project header, replacing the general introduction on this panel; each badge opens the explanation and architecture together and retains keyboard focus. **AI Project → Course map** mounts a static reading bundle built from the original table, stylesheet and topic identities, with the original artwork. This course view opens without a session; workspace and documentation APIs retain their sign-in controls. The build reproduces the bundle from the preserved source files, retaining all 98 topics, recorded choices, named coverage parts, evidence notes and column-width controls. Course map uses the full reading width without a right document index; its native reader uses the app’s body and heading sizes while preserving the original table layout. Its compact topic selector and Previous/Next controls replace the separate week-number strip; concept images sit below their titles. The original 98-topic order, table and note bodies, and week links within the table remain unchanged. Direct project routes and browser history keep both sections inside AI Project. The original About → Five agents route (`?view=about&section=agents`) and standalone `/course-map.html` remain available. The team and each specialist now use one shared combined explanation and architecture layout in About, Settings and AI Project. The shared renderer composes the same role content and complete vertical map; project navigation and its existing A4 reader remain in place. Earlier explanation/architecture URLs still resolve to the selected role. Settings reuses the same renderer while retaining its existing research permissions. All six maps follow the [locked architecture composition](design/architecture-style/index.html): one vertical flow, large headings, selective borders, meaningful branches and visible return routes. Technical component names have plain explanations. The original [standalone five-agent predecessor](history/prototypes/five-agents-concepts.html) is preserved history; the native guide is the current explanation. [Approval and verification](governance/implementation/native-five-agent-guide-2026-10-24/APPROVAL.json).

## Shared operation and source controls

Migration 030 adds a durable deployment state, immutable policy/state history, per-operation ownership, future timing spans, finite provider-data approvals and explicit controller-study episodes. Current local defaults are one active item per account, two shared, ten pending per account, 1,000/2,000 admitted model attempts and 1,000,000/2,000,000 conservative input/output work units per rolling 24 hours. These are engineering limits, not measured capacity or a spending grant. Existing exact case AED reservations remain authoritative; team membership is not invented.

The Model Service claims case money and capacity together before transport. Collection and local cache batches claim the same active capacity and native pending-job limit. Native actor/case/source rights, current configuration/policy and original source/job limits still apply. No network call holds the admission transaction. A complete reply can release active execution while unreported tokens retain the conservative work allowance and uncertain case charge. A lost process leaves uncertain work; owner-file exit proof and explicit reviewed reconciliation are required. No reconciliation automatically releases case money.

A durable drain closes new work across the API and all worker modes. State changes have their own compare-and-set version; in-flight publication stays bound to the unchanged policy/configuration. OS shutdown has a finite process exit limit and retains uncertain dispatch/receipts. This does not cancel a remote provider. Authenticated readiness checks store, identity, process ownership, accounting and local admission without probing a provider; remote readiness stays unknown.

General external model requests additionally require a current Data Owner approval naming the receiving service, task, exact current case-source digest and finite expiry. Native access is rechecked before transport and publication; public/private source rules remain additional requirements. Direct intake remains available when pre-case external processing has no recorded permission. No real Data Owner approval or provider-terms acceptance was invented during implementation.

Case AI setup is checked locally before a conversation attempt is created. The shared model-price, case-permission, budget and admission controls supply a case-specific status; “Provider set up” alone never means a case can send. The composer keeps blocked wording editable and exposes the current blockers together. A Data Owner can review the receiving service, use and current source snapshot in the case’s AI setup dialog; saving a permission uses the existing native endpoint and rejects changed reviewed data/service. It neither resumes dispatch nor sends the draft. Final transport/publication checks remain authoritative; provider availability is not probed by reading status.

Commercial Intelligence exposes a deterministic digest of current recorded offers, every stored term/unknown, exact source excerpts, revisions and incoming-message review states. It is rebuilt under native access on read, keeps interpretations separate from source text and confers no commercial readiness. Usage Analyst joins case reservations once and reports only observed future timing; overlapping stages and unknown full-system costs stay explicit.

The explicitly invoked study runner executes four policies over common native tools and the accounted Model Service: fixed order, agent-selected tools, full context refresh and selective ACC repair. Native drafting remains proposed and unsent. Recorded episodes require exact approved dataset bytes containing the frozen case input digest, a current independent reviewer and native case access. Steps, model calls and original elapsed time are finite; interrupted episodes are retained rather than replayed. Execution completion does not assign a task-quality score or prove ACC benefit.

The [execution successor](reviews/2026-10-24-course-runtime-completion/index.html) contains the bounded engineering evidence at its original pre-upgrade snapshot. The later controlled local upgrade verified backup/restore, migrated to `030_runtime_controls` and restarted the API, research and retrieval services. Local dispatch resumed under explicit approval; collection and case-delivery workers stayed stopped, with live collection, supplier messages and purchases disabled. [Sanitized local-instance record](governance/implementation/summary-guide-publication-2026-10-24/LOCAL_INSTANCE_STATUS.json). This does not establish target-host deployment or independent quality.

## Execution ownership

App document navigation uses an explicit list of published repository files. The course map and source links resolve through authenticated, read-only `/api/documentation/` responses on the app's own origin. Legacy PDF/project paths redirect to the existing web URLs. Duplicate PDF/PPT, legacy image, legacy mind-map data and unchanged JavaScript module bodies use relative file aliases to preserved originals in `docs/exports/`, `brand/` and the explicitly published historical sources. The same finite publication list serves those exact URLs, including range and conditional requests, before the static mounts; arbitrary outbound symlinks remain rejected. Source and built web trees require those canonical files alongside them. Private runtime folders and directory browsing are not published; historical bodies and export bytes remain unchanged.

| Owner | Responsibility | Main source |
|---|---|---|
| API | Authenticated reads and commands; native permission/version checks | `backend/src/saqr/api/app.py` |
| Case workflow | Five-role sequence, drafts, conditions, comparison, durable waits and recovery | `workflows/case_flow.py`, `actions.py`, `recovery.py`, `outbox.py` |
| Research workflow | Confirmed request, permitted sources, finite work, report, complete current review and controlled handover | `workflows/market_research.py`, `unified_research.py`, `research_*` |
| Worker | Separate case, research, collection and retrieval modes; collection/retrieval branch before case/model/mailbox construction | `backend/src/saqr/worker.py` |
| SQLite and source files | Cases, versions, evidence, actions, usage, access, directory and source/vector records | `storage/`, migrations, private `var/` |
| Model Service | K2/IFM adapter, exact typed outputs, local encoders/scorers and model accounting | `model_service/` |
| Commercial controls | Mandatory conditions, exact decimal arithmetic, comparable terms, authority and budgets | `agents/`, `controls/`, `language/` |
| ACC | Assess current context, select the smallest justified response, record the intervention | `context/` |

Qualification, commercial comparison and ACC choices are deterministic native code. Outreach dispatch uses authoritative requirement templates; generated prose is not silently sent. Research and language interpretation call Model Service where their contracts permit it.

The five roles are logical responsibilities, not five independently deployed model servers. Current workers do not prove simultaneous five-agent execution. Compose starts the API and case worker by default, with explicit optional research/collection/retrieval profiles sharing the same pinned image. Actual target-host supervision remains unvalidated.

## Source and privacy boundary

Native actor, case, record, source and current-viewer permissions are checked before bounded retrieval or scoring. Search similarity cannot establish service area, capability, availability or qualification. Unknown dates stay unknown; historical records remain inspectable and do not become fresh because they were indexed again.

The local trial uses saved-case, directory and public pools, local hybrid retrieval and TinyBERT under explicit recorded-data approval. Checked-in examples remain BM25/off. In Market Research, private records and their derived names, notes and histories stay local; only the typed request and permitted public passages enter the external model. Generic AI writing and specialist chat can construct broader case context. The shared provider-data guard now checks the exact current case-source digest, task and receiving service across external Model Service calls; this is additional to Research's narrower private-context boundary. Being allowed to open a case does not approve sending its contents to a provider. Follow Master §9 and Appendix F and obtain the current native Data Owner approval before dependent recorded-data calls. No hosted vector service, new model download or training is implied.

Drafts use the declared strict records-v2 wire. Reviews use exact short aliases mapped back to native identifiers. Model Service validates complete canonical contracts; native evidence checks determine support and completion. The model does not grant access, authorize spending, invent missing facts or choose native readiness. These protocol details belong in the current implementation code and its [exact review](reviews/2026-10-23-draft-records/index.html), not repeated trial narratives in every guide.

## Actions, accounting and failure

Actions and model calls retain original identity, version, allowance, deadline and known/uncertain usage. Proven-unsent work is distinct from an unknown remote outcome. No automatic allowance reset or blind retry is permitted. Outbox reconciliation precedes another send. A process health response is not a readiness guarantee or remote cancellation proof.

## What the current evidence proves

The last Saved-only test completed review of 26/26 material statements and returned Partial: two public proposals, two local leads and no available handover. Existing offline tests cover commercial gates, versions, access, recovery and sandbox behavior. Neither result establishes independent sourcing quality, five suitable suppliers, a live complete buyer journey or production availability.

## Planned additions to this architecture

The [audited course plan](reviews/2026-10-23-course-plan-self-audit/plan.html) keeps existing interfaces and tracks implementation plus remaining evidence for: language/source acceptance checks and independent data; joined full-case timing/cost; shared admission limits; readiness and drain; versioned target-host restore/recovery; runnable matched experimental arms; independent retrieval evaluation; and a separately bounded two-GPU class comparison. A plan or proposal is not implementation permission for every future slice.

Do not add a new role, router, service, ledger or framework unless a reviewed requirement cannot be met in the existing owner. Learned ACC and model tuning remain later work. Live supplier communication and wider deployment have separate gates.

## Preserved detail

The [previous architecture source](archive/2026-10-23-before-whole-system-cleanup/docs/architecture.md) is preserved exactly. Its dated trials and superseded limits are history. The [governance records](governance/implementation/) retain the original approvals, failures and native evidence. All new diagrams follow the [locked presentation style](design/architecture-style/index.html).
