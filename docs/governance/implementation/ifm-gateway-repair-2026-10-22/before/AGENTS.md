# Saqr working rules

## Product authority

This repository is the active source for **Saqr — Autonomous Sourcing Intelligence**.

The formal research title remains **Autonomous Supply Market Research and Commercial Sourcing**. Saqr is the whole product. The five specialist roles remain. Their current names are Sourcing Brief Agent, Market Research Agent, Qualification Agent, Outreach & Negotiation Agent and Commercial Intelligence Agent.

The active Master Proposal is `docs/reference/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.md`. Its SHA-256 is recorded in `docs/governance/reference-v2.5/SOURCE_LOCK.json`. Master v2.4 is archived at `docs/reference/archive/v2.4/`; v2.3 is archived at `docs/reference/archive/v2.3/`; v2.2 is archived at `docs/reference/archive/v2.2/`; v2.1 is archived at `docs/reference/archive/v2.1/`; v2.0 is archived at `docs/reference/archive/v2.0/`; v1.10 remains archived at `docs/reference/archive/v1.10/`. Original versioned sources and locks remain preserved. The approved Master keeps reranking marked as planned; separate implementation work does not automatically revise that proposal status. The brand authority is `brand/BRAND_LOCK.json`.

## Architecture diagram style · locked 21 October 2026

- All new or revised Saqr architecture explanations and diagrams must follow `docs/design/architecture-style/STYLE_LOCK.json` and its hash-pinned `reference.svg` / `reference.png`. Human guide: `docs/design/architecture-style/index.html`.
- Use one centered vertical flow, short numbered stages, aligned boxes, consistent typography/padding/connectors, and a clear result. Use parallel branches where meaningful; keep technical depth below the main map. Preserve actual loops, optional activity, failure states and current/proposed distinctions rather than hiding them for appearance.
- Keep the approved Commercial Centre language: cream `#f3f0e8`, ivory `#fbf9f4`, navy `#173b57`, burgundy `#742d3e`, charcoal/muted text, fine grey rules and restrained gold. System sans-serif text, small monospace metadata, tight corners, flat surfaces and only restrained channel tints.
- Preserve editable HTML/SVG and prior versions; inspect the rendered preview for clipping, glyphs, connectors and readability. Adapt the composition to the actual architecture without copying the sample Market Research content or implying unimplemented concurrency.
- This lock approves presentation only. Do not redraw existing diagrams without a separate request, change app branding/themes, revise locked proposals, implement the illustrated research plan, or treat this as PDF-export/runtime authority. Apply the style in future architecture work; product changes still follow the explicit approval rule below.

## Course context confirmed by the user · 21 October 2026

Moe and Professor Manzoor plan to test Saqr on **two GPUs as part of the AI in Production class**. Treat this as planned class work, not as an irrelevant future option merely because the current IFM API works. GPU models/memory, topology, model, engine, specific experiments and schedule are not yet specified; no execution or performance result is established. Distinguish this class experiment from any decision to operate a multi-GPU production service. Keep the Master unchanged unless the user separately approves a proposal revision.

## Explicit approval before change

Obtain the user's explicit approval before changing the Saqr idea, proposal, scope, research questions, methods, assessments, product behavior, architecture, code, design, branding, navigation, exports or governance.

Before applying a change:

1. Show the conceptual before/after and a concrete wording, design, behavior or code diff.
2. List every affected representation and distinguish required synchronization from optional work.
3. Preserve the previous version and wait for explicit approval of that bounded change.
4. Apply only the approved change. Report any newly discovered change instead of silently bundling it.
5. Verify the final diff against the approval and record the approved scope and exclusions.

Read-only inspection and separate review artifacts may proceed without changing the product.

## Coding behavior

Keep implementation lean, explicit and boring.

1. Solve only the approved current requirement and reuse existing code first.
2. Make the smallest safe change. Do not add layers, services, routers, factories or frameworks unless required, baring in mind to keep it scalable without naive hardcoding.
3. Keep business logic deterministic where possible. Use a model only for language or reasoning work.
4. Keep K2 behind `model_service`; do not spread provider-specific logic through the application.
5. Do not build future-phase features. Leave a clean interface instead of unused infrastructure.
6. Add focused tests for changed behavior. Do not refactor unrelated working code.
7. Keep code and labels readable for a non-specialist without weakening the implementation.
8. List future improvements separately and do not implement them without approval.
9. Save important context wisely

Before coding, inspect the relevant files and state what exists and the smallest planned change.

## Interface copy

Put routine explanations in subtle contextual help available on hover and keyboard focus. Keep the main screen concise. Errors, required decisions and current state remain visible.

## Product boundaries

- Preserve one durable sourcing case, evidence and current state, five specialist roles, the shared Model Service, ACC interventions when needed, deterministic commercial controls, controlled actions and buyer authority.
- K2 is the preferred candidate model family behind the replaceable Model Service. One validated runtime model is the initial implementation. More complex model routing is future work only when measured need justifies it.
- SFT, DPO, LoRA, model specialization and learned ACC remain later capstone work.
- Phone and tablet layout work is deferred until the user explicitly reopens it. The current product target is desktop.
- Never commit `.env`, API keys, SQLite databases, mailbox contents or other runtime data.

## Required verification

Run the focused changed tests plus these repository checks when applicable:

```bash
cd backend && uv run pytest
cd ../web && npm run check && npm test && npm run build
```

Passing checks do not establish production readiness, research results, live supplier authority or faculty approval.

## Market Research implementation invariants · final audit, 18 October 2026

1. Keep collection and case research separate. Collection runs an explicit finite job, never a model or mailbox. Fixture collection and page reads require injected offline loaders; retired discovery clients and credentials cannot activate network search.
2. A collection job is complete only when every admitted item is inspected. Check that before reporting exhausted allowances. Failed, discarded, interrupted or late work remains explained and partial; usage and deadlines never reset implicitly.
3. Indexed pages must still have a current check under their reviewed source profile before readiness or handoff. Treat a fresh page read as new case evidence, keep its exact source permission/version, and reuse a canonical company ID only when the fresh structured identity matches.
4. Preserve unknown source observation dates. Evidence creation time is not a source date. Undated/stale replies cannot close current questions; historical answers remain inspectable and show that review is needed. Combined regulated purposes must satisfy every applicable source-role rule and keep the short freshness limit. Pending work under an old source-policy version stops before execution and needs a newly reviewed investigation.
5. Synchronize current behavior in `docs/architecture.md`, the affected research/team views of `five-agents-concepts.html`, the Settings explanation and the current implementation review. Preserve locked reference bytes, the other eight concept views, buyer authority and the five existing roles. Final audit evidence is in `docs/governance/implementation/market-research-final-audit-2026-10-18/`.

## Automatic discovery invariants · 18 October 2026

1. Automatic jobs accept recipe/limits, never operator-selected archive files. Preserve legacy fixture/history records; no live manual archive fallback, retired discovery client or hidden provider.
2. Keep every metadata, robots, archive and current-site attempt inside the finite job/window ledger. Known usage survives cancellation; uncertain reservations, frozen releases and sampled coverage survive restart.
3. Bind each snapshot to its actual reviewed source profile and current admission. Archive dates remain historical; suffixes and configured scope are hints, never service-area proof or supplier authority.
4. Keep source-policy v5, complete final review, case access and atomic specialist handoffs. Collection opens no model, private case or mailbox; queue mode creates no recurring jobs.
5. Keep checked-in and runtime live controls disabled during this implementation. Independent live acquisition, labels, full costs, model validation and target deployment rehearsal remain release gates. Evidence: `docs/governance/implementation/automatic-wider-web-discovery-2026-10-18/`.

## Automatic discovery cleanup invariants

- Fence saved live manual-archive jobs at resume and execution; retaining their history does not authorize running them.
- Respect the narrower of explicit job and recipe domain/page limits. Queue workers skip future-due work; retries retain status, headers, charges and the original deadline.
- Keep generated selection and usage inspectable. Disposable caches may self-recover under current quota; canonical evidence and receipts must remain intact.
- Current architecture/release checklist: `docs/reviews/2026-10-18-automatic-wider-web-discovery-implementation/index.html`. Earlier plans and review pages are dated history. Verified precursor-preview backup is recorded in `docs/governance/implementation/automatic-discovery-cleanup-2026-10-18/RESIDUAL_FILES.json`.

Search `backend/src`, `web/src`, active configuration and the current architecture first. Treat `docs/governance/**/before`, old source locks, dated prior reviews and legacy evaluation fixtures as historical evidence, never active implementation instructions.

## Internal supplier directory · approved 19 October 2026

- All 157 preparation fields live in eight explicit contracts and `config/internal-directory-template.json`; migration 024 is additive. Keep original case evidence/quotes and private directory data separate from public collection.
- Resolve preparation references and current real principal/case grants. Human owner/group/approval labels grant no authority. Supporting source-case access and every current destination-case viewer must permit reuse. Check permissions and scope before BM25 limits.
- Preserve unknown dates, exact decimal strings, immutable record identity, optimistic versions and archived history. Directory content is historical starting material; explicit case identity links leave qualification unknown. Changed dependencies/access stop research reuse and late output.
- The existing Suppliers and Evidence & knowledge screens host all eight sections. No spreadsheet upload wizard, vector retrieval or new role was approved by the directory scope. The subsequent index-first approval below governs current research order. Keep all live controls disabled. Current architecture/field guide: `docs/reviews/2026-10-19-internal-supplier-directory/index.html`; evidence: `docs/governance/implementation/internal-supplier-directory-2026-10-19/`.


## Internal directory audit invariants · 19 October 2026

- Case-only directory scope cannot cross its bound case, including through a supporting record. Template Case Reference and access metadata must agree. Original native source links cannot be stripped; native text, dates, company identity and fixture class are rechecked on reuse.
- Activated supersession survives replacement edits/archival through version history. Do not resurrect old knowledge. Replacements retain supplier binding and cannot cycle. Keep historical records inspectable.
- Use reviewed research scope for internal retrieval and source rechecks. Apply original source-case access before historical retrieval limits. A returned record/document count is not a distinct-supplier count. No matches means the permitted collection did not answer the request.
- Fence stale directory UI replies and serialize writes. Preserve errors/drafts, canonical cross-owner references and existing case qualification/freshness on reviewed identity links.
- Mandatory index-first order and coverage receipts were subsequently approved; apply the current index-first invariants below. That directory approval excluded vectors and reranking; the later bounded approvals below supersede those exclusions. Live operations remain disabled. Evidence: `docs/governance/implementation/internal-directory-audit-2026-10-19/`.


## Index-first research invariants · approved 19 October 2026

1. Supplier discovery confirms the scope, then executes the local saved/private/public checkpoint before discovery planning. Durable receipts live in `research_actions`; a model cannot supply execution authority. Unconfirmed manual queries are exploratory. Old order-less investigations retain evidence/usage but cannot dispatch or hand over as current.
2. Keep results/zero distinct from disabled/denied/failed/out-of-scope. Preserve bounded pool hits, BM25 ranks/query terms, original dates, context cutoffs and conservative supplier counts. Permission/scope rules run before limits. Case and collection data remain separate; no matches never proves no suppliers exist.
3. Bind every condition assessment and final review to confirmed scope, settled receipt, current sources/access and actual corpus revisions. Recheck before reservation/dispatch/settlement/handoff. Derived serial/FTS/profile-display writes are not source changes; native evidence edits and access changes are. Preserve cumulative usage and final-review allowance.
4. Buyer gaps need clarification; supplier-only facts need existing controlled questions; public coverage gaps need separately reviewed finite collection. Only a case-authorized Operator may use the collection endpoint. Job/private-link creation is atomic/idempotent. No private text enters shared collection. Explicit return re-queries; job completion never grants readiness, mail or qualification.
5. Keep all live controls disabled, keyword BM25 only, five roles, buyer authority and source-policy v5. Current review: `docs/reviews/2026-10-19-index-first-research-implementation/index.html`; evidence: `docs/governance/implementation/index-first-research-2026-10-19/`. Preserve locked bytes and the other eight concept views. Real retrieval labels/acquisition costs, model and target deployment validation remain release gates.


## Index-first follow-up audit invariants · 19 October 2026

- Recheck every supported condition under its own purpose/date policy as time passes; current evidence elsewhere cannot mask expired support.
- Before readiness or handoff, every candidate retains a saved question for every supplier-only condition, linked by exact stable `requirement_key` (or the brief key without `req:`). No automatic message is authorized.
- Reused Start keys preserve the complete confirmed scope, operator and brief/version; different named canonical purchases are outside the public pilot, never searched-zero. Case/whitespace normalization does not widen scope.
- That index-first approval introduced no vectors/reranking; later bounded approvals are below. Keep live controls disabled and preserve unrelated local work when committing the approved directory/index-first prerequisites and audit fixes. Evidence: `docs/governance/implementation/index-first-audit-2026-10-19/`.


## Hybrid retrieval invariants · approved 19 October 2026

This approval supersedes earlier vector exclusions only for the bounded local hybrid experiment. BM25 remains the default until independent evidence and a separate approval promote hybrid. Keep all live controls disabled. This hybrid baseline adds no reranker, new provider, hosted vector service or training; the optional reranking approval is below.

1. Resolve current native actor/case/record/source permissions, data class and reviewed scope before loading/scoring vectors or taking top-k. Private and public vector rows stay in separate native-FK tables. Saved-case reuse is not a new vector pool. Source/admission races stop work; missing/partial/stale/corrupt/over-budget caches fall back per pool with explicit reason.
2. One immutable reviewed local encoder manifest fixes weights, tokenizer, dependency versions, projection, pooling and window rules. No startup/query provisioning or download. Retain exact source offsets and full-tail query bounds. Cache changes have their own revision and never change source dates/corpus authority.
3. Build jobs are explicit and finite: authenticated Operator plus underlying native rights, frozen source/config/access selection, original deadline, per-batch reservations and known usage, per-source atomic publication. Unknown/late work cannot silently retry, reset allowances or publish. Retrieval worker branches before CaseFlow/mailbox/model construction; queued mode creates no recurring jobs.
4. Keep channel ranks separate, fixed RRF60, 20 candidates/channel, eight documents/records per pool, six tool sources, five default model passages and 25 KiB prompt. Preserve the exact winning windows on common delivery; model context gets compact receipts rather than raw rank lists/vectors. Existing freshness, all-condition coverage, supplier questions and complete final review still govern handoff.
5. Test against stronger lexical and equal-window controls using independently judged grouped dev/test families. Never treat unjudged as irrelevant or a synthetic result as sourcing-quality proof. No automatic promotion. Current review: `docs/reviews/2026-10-19-hybrid-search-implementation/index.html`; evidence: `docs/governance/implementation/hybrid-search-2026-10-19/`. Preserve locked bytes, unrelated drafts and the other eight concept views.


## Hybrid follow-up audit invariants · 19 October 2026

- Permission exceptions stop research; never convert revoked access or mismatched lexical/native eligibility into operational BM25 fallback. Recheck rights, lease and original deadline immediately before encoder dispatch.
- Explicit builds certify every exact tokenizer window, vector digest and ordered source publication seal. Legacy unsealed rows require an explicit finite rebuild. Never re-tokenize the whole source inventory during a query.
- Resolve native permissions before each bounded read-only memory-cache lookup. Bind reuse to database identity, manifest/publication revision and native content/access revisions; keep it below 256 MiB per database and configured limits. Cache no query/source text. BM25 receipts ignore vector-only maintenance.
- Synthetic public scale timings meet the local checkpoint bound after the repair; they do not prove private topology, real neural build cost, independent relevance or target deployment. BM25 remains default, no promotion, reranking off, all live controls disabled; the optional reranking implementation is below. Evidence: `docs/governance/implementation/hybrid-search-audit-2026-10-19/`.

<!-- reranking-implementation-2026-10-19:start -->
## Local reranking invariants · approved implementation, 19 October 2026

This explicit approval supersedes earlier reranking exclusions only for the bounded offline implementation. Keep BM25 default, `retrieval.reranking.mode=off`, no automatic promotion and every live control disabled. It does not revise locked proposal bytes or authorize training, hosted services, acquisition, correspondence or purchases.

1. Keep one reviewed local-only scorer behind `model_service`, exact artifact/package hashes, two CPU threads and no query/startup downloads. Off/configuration/health must not load the scorer. Preserve existing off-default v2 receipt hashes.
2. Resolve current native rights before candidate text. Keep 20 sources per collection, two exact anchors per source, 80 pairs per action, batches of eight and unchanged eight/six/five delivery caps. Retain full query/tokenizer parity; overflow falls back without hidden truncation. Raw logits are ordering signals, never probabilities or qualification.
3. Shadow leaves base IDs/order/passages/context authoritative. Applied application output is fixture-only; real frozen evaluation preserves native classes/rights/dates in private disposable copies. A degraded hybrid path skips reranking. Operational scorer failures restore a whole collection; permission/config/source/case/lease changes stop work using fresh authoritative guards outside read snapshots.
4. Reserve/checkpoint work in the existing action ledger; preserve known/uncertain counts through failure, restart and late settlement. Never replay uncertain work. The one-second stage fence is inside the existing five-second query deadline, checked again at publication. Synchronous inference can overrun; discard late scores, retain actual usage and do not claim hard cancellation. Redact deep private score/window references when rights change.
5. Separate engineering proof from benefit. Independent blinded dev/test labels, matched passage/order controls, both-pool critical-evidence challenges, target latency/full costs and deployment remain gates. The original MiniLM long-passage timing probe fails promotion targets; the approved TinyBERT offline candidate has separate local measurements below. No report changes configuration. Review: `docs/reviews/2026-10-19-reranking-implementation/index.html`; evidence: `docs/governance/implementation/reranking-2026-10-19/`. Update only four research/team views; preserve the other eight and unrelated drafts.
- Reranking follow-up audit: cap each SQLite guard/checkpoint lock wait at the narrower of 50 ms and remaining stage time; on a blocked completion preserve the original dispatched/uncertain reservation. Before any ranking/diagnostic publication, recheck every private candidate and native dependency for time-only expiry using a fresh snapshot. Freeze implementation digests with held-out calibration. Evidence: `docs/governance/implementation/reranking-audit-2026-10-19/`.

- Performance repair, 20 October: keep direct, file-verified ONNX CPU inference behind `model_service`. Feed the exact checked full token arrays to the session; preserve two threads, eight-pair batches, all candidate/time/evidence limits and strict finite float32 output. The original MiniLM artifact remains pinned. The subsequent approved offline candidate is recorded below; neither model is a new active/default model. Current repair evidence: `docs/governance/implementation/reranking-performance-2026-10-20/`.
- Approved TinyBERT offline candidate, 20 October: accept `Xenova/ms-marco-TinyBERT-L-2-v2` only through a reviewed manifest matching its repository. Separate `config/reranking-tinybert.example.json` stays BM25/off; original MiniLM example and digest stay intact. Reuse the same direct local scorer, two threads and unchanged limits. Native mixed-pool timing met the local warm gates, but an initial setup outlier and authored ranking regression remain recorded. Independent sourcing quality, target-host cold behavior and full costs are unproven. No promotion/live activation. Current candidate evidence: `docs/governance/implementation/reranking-tinybert-2026-10-20/`.

- TinyBERT follow-up audit, 20 October: frozen evaluation must recheck every private scoring candidate and its dependencies for time-only expiry in a fresh native snapshot before diagnostic/result publication, including unselected records. Cap its SQLite waits at 50 ms or remaining stage time and propagate the deadline into batch reservations. The shared snapshot test retains its original baseline and exact named successor versions; exclude only generated `__pycache__/*.pyc`, never arbitrary source drift. Evidence: `docs/governance/implementation/reranking-tinybert-audit-2026-10-20/`. BM25/default-off/live-disabled and all source/qualification controls remain unchanged.


Offline Dubai event-photography benchmark tools, 20 October: preserve native source classes/rights/dates in private copies; independent unknowns are never negative labels; current document-cutoff scores remain unchanged alongside distinct-supplier and exact-evidence diagnostics. Blinded pack custody and manual conflict resolution remain inspectable. Isolate timing methods and retain first-load, fallback, failure and total-deadline evidence. Preparation is not app import or source authority, and reports cannot promote. Current tools/data gaps: `docs/reviews/2026-10-20-dubai-photography-benchmark-tools/index.html`. BM25 default, reranking off, all live controls disabled.

- Four-way benchmark approval, 20 October: compare existing BM25, hybrid, hybrid + TinyBERT and hybrid + MiniLM offline. Keep exact common native candidates/passages, both immutable scorer protocols, development-selected candidate (including none), held-out custody and separate timing identities. Retain no-reranker and matched lexical controls; reports grant no authority or promotion. BM25 default, reranking off, live controls disabled. Current tools review and evidence: `docs/reviews/2026-10-20-dubai-photography-benchmark-tools/index.html#four-way`, `docs/governance/implementation/four-way-benchmark-2026-10-20/`.

- Four-way follow-up audit, 20 October: encode each query once across permitted collections; exact requested warm executions plus one complete first pass; one original five-second deadline for the whole isolated query and the original total worker/job deadline. Native snapshot copies use the existing finite read-only backup. Reject malformed/ambiguous labels and non-native evidence spans; fresh guards bind case/scope/brief/class/configuration as well as access and corpus revisions. Preserve failures, known/uncertain scoring usage and exact sample identity. Earlier calibrations require a new development freeze. BM25 default, reranking off, all live controls disabled. Evidence: `docs/governance/implementation/four-way-benchmark-audit-2026-10-20/`. Four-way calibration v2 binds the candidate choice and both native protocols with an integrity digest; older freezes are history and require a new development freeze.

<!-- reranking-implementation-2026-10-19:end -->

## Local username login · approved 20 October 2026

- Keep explicit local mode loopback-only and single-process, no email, no development fallback and no local production hosting. Preserve OIDC/development modes and native account, session, CSRF, role, case and directory access boundaries.
- Private OS-owner TTY setup/reset only; no password arguments, environment, logs, chat or browser storage. Keep Argon2id 64 MiB/t3/p1, bounded hashes/attempts/contexts, exact Origin/Host/peer, one-use pre-login CSRF and password-safe errors. Reset/version recheck fences stale login publication and revokes old sessions.
- First account is Buyer only; no old-case transfer or copied administration/Operator roles. Database and backups remain private OS files, not encrypted by app login.
- The approved finite ERP batch is 616 Suppliers + 616 Evidence + 1,182 Contacts, owner-only, Needs review/Unreviewed. Native atomic import/replay, source hash, non-bank projection, excluded employees and unknown dates/service areas are mandatory. Require real local setup and first personal sign-in before import. Current actual state: `docs/reviews/2026-10-20-local-username-login-implementation/index.html`.
- Preserve BM25 default, reranking off, live controls disabled, locked reference bytes, unrelated drafts and the other eight concept views. Evidence: `docs/governance/implementation/local-username-login-2026-10-20/`.

- Local-login/import follow-up audit: bind both reviewed workbook and cleaned-bundle digests plus complete counts; reject aliased/symlink/Git output paths, and permit a repository runtime DB only when ignored/untracked. Require the frozen real personal session/version at native batch admission and commit; time-only expiry stops publication. Replay validates exact native supporting links, never rewrites edited records, and recovers post-commit receipt failures honestly. Refuse getpass echo fallback. Preserve the actual 616 Needs review and all disabled live/retrieval controls. Evidence: `docs/governance/implementation/local-login-audit-2026-10-20/`.

## Supplier page invariants · approved 20 October 2026

- Suppliers defaults to its recorded Directory; case suppliers/counts/filters belong to Used in cases. Keep directory, Knowledge and case/fixture state distinct; preserve native auth, late-response fences and unsaved edits.
- Compute dynamic supplier/Needs review totals only from currently permitted active supplier records, before query/review/page limits, in the existing native read. Missing status is unknown. Loading/denied/failed states never become a successful zero; clear sensitive counts/details on failure.
- Supplier browsing alone uses literal saved-value matching over the approved field allowlist. Hidden notes/field names do not create hits; research BM25, other record types and native research serialization are unchanged. Privacy badges derive from native ownership/scope/grants.
- Preserve all 157 fields/eight contracts, source notes, history, per-case qualification and the actual private records. No automatic review/approval, new sharing, schema, retrieval promotion or live activity. BM25 default, reranking off, live disabled. Evidence: `docs/governance/implementation/suppliers-page-2026-10-20/`.

- Suppliers follow-up audit: accepted navigation discards directory drafts only after all guards pass; pending native writes block navigation. Keep access/reference warnings visible. Supplier browsing exposes original ERP supplier number as display provenance, with Supplier ID/reference fallback, never a new identity. Show complete saved categories split only on semicolons/newlines; preserve comma-containing labels. Allow 25/50/100 rows. Validate allowlisted server sorting and apply permissions/filtering before deterministic global sort, missing-last and bounded pagination. Preserve native non-browse serialization and research BM25. Evidence: `docs/governance/implementation/suppliers-page-audit-2026-10-20/`.


## Explicit local Market Research activation · approved 21 October 2026

- Moe explicitly instructed Market Research, vectors and reranking to be switched on and tested end to end, then approved continued repairs and audits. This supersedes earlier off/default/live-disabled instructions only for the local Market Research trial. Checked-in example defaults remain BM25/off. Supplier mail, purchases, private data sharing, locked proposal changes and the other eight concept views remain excluded.
- Typed `recorded_data_approval` notes activate recorded-data hybrid and applied TinyBERT separately. Keep real pinned artifacts, native access before scoring, sealed vector coverage, finite jobs and all evidence/handover checks. Activation is not independent quality promotion.
- Local OS-owner activation uses `saqr-account activate-research` with a private config, expected active version and explicit reason; only retrieval/index changes are admitted. No broad role bootstrap or copied case/directory grants. Preserve the 616 Needs review records unchanged.
- IFM K2 sampling/schema handling stays behind Model Service. IFM K2 alone exposes bounded 32768 output/reasoning tokens, 60 seconds and matching final-review reservations through Model Service; generic providers/replay retain their original bounds. Typed actions, verified exact quote references, compatible condition/owner schemas and keyed complete review decode into the unchanged native contracts. Reject duplicate/non-finite JSON. Proven unsent requests charge zero; uncertain work remains retained. No hidden retry or usage reset. User confirms a free university/API quota; this does not price local infrastructure or prove production readiness.
- Current selector is `cc-catalogue-v3`: oversized sampled blocks are skipped before admission without raising download caps; robots captures are not supplier leads. Preserve all real trial failures and cumulative window usage. Current status/evidence: `docs/reviews/2026-10-21-market-research-activation/index.html` and `docs/governance/implementation/market-research-activation-2026-10-21/`.

## Unified Market Research v2 · approved 21 October 2026

- This approval supersedes earlier manual collection/build/return behavior only for the bounded one-Start workflow. Keep hybrid and local TinyBERT active under the current runtime approval; no independent promotion claim. The 616 ERP suppliers remain owner-only and Needs review. Supplier messaging and purchases stay disabled.
- Default all permitted source lanes; enforce Saved/Public/This case/Private-only exclusions before native retrieval, scoring, cache admission and context. First-class saved-case retrieval uses the full eligible native corpus before top-k, additive Evidence-FK vectors and derived FTS. Preserve original evidence, unknown dates, supersession, source permissions and every current destination viewer’s reuse rights.
- Private directory/case data and all derived names, notes, questions and histories stay local. The external model receives the typed requirement and permitted public evidence only; empty public context stays empty. Compose private rows deterministically and combine locally into the five-part report. Local relevance, office city and similarity never establish service area, capability, confidence or qualification.
- Freeze initial case/actor/brief/source-mode/config/profile/recipe/model/pricing/allowance authority. Existing finite children and ledgers carry acquisition/build/re-query; retain known/uncertain work, parent cancellation and original clipped deadlines. No manual archive lists, discovery provider, hidden search scraper or recurring job. Ordinary unreadable pages settle once; quarantine changed hubs without widening other permissions.
- Three-pool admission starts at 10 saved / 15 private / 15 public sources, deterministic redistribution up to 20 each, 40 total/80 pairs. Preserve exact anchors, existing query/scorer/context bounds and whole-pool fallback. Recheck saved-case native eligibility as well as private dependencies before publication. No startup/query model download or provisioning.
- Required sync: current architecture/README/runbook/Settings help/current v2 review and exactly four research/team concept views. Preserve the other eight, locked Master v2.5 and unrelated shared work. Current guide and audit: `docs/reviews/2026-10-21-unified-market-research-v2/index.html`, `docs/governance/implementation/unified-research-v2-2026-10-21/`.

- Final v2 audit: automatic private research admits blank import shells only with a saved service clue; substantive service descriptions stay eligible for semantic matching. Office-city/control/placeholder words are not service evidence. Use the canonical confirmed purchase for the initial query, retain literal identity browsing for all 616, and version the checkpoint matching policy. All unified fresh HTTP work stays in the finite collection ledger; the model cannot dispatch direct reads outside it. Parent coordinator leases serialize API/recovery paths, while existing action/child leases and atomic idempotent admission remain independent. Current private acceptance returns two photography leads with genuine local hybrid/TinyBERT execution; source/area/availability/qualification remain unknown.

- Audited v2 privacy/source-mode follow-up: every newly started real research purpose, including Company and Overview, uses the local-only private-context boundary. Older real investigations stop before any dispatch reservation until a fresh Start. Public/private/current-case selections filter native reads before retrieval; saved/private/current-case modes cannot issue fresh HTTP. All unified fresh reads remain finite collection work. Fixture histories remain unchanged.

## Four public-validation finding repairs · approved 21 October 2026

- Recheck exact native public content/profile/admission/expiry before recovering stale case flags. Never clear genuinely superseded/denied/stale evidence or manufacture dates.
- Report one row per conservative supplier identity/name, retaining shared and multiple evidence references. Directory links are evidence, never company websites; unknown websites stay empty. Directory labels and category/address clues cannot close company-specific conditions. Current source changes invalidate earlier coverage/review.
- Current selector is `cc-catalogue-v4`: at most three robots redirect hops, every dispatched hop in the original ledger, source admission and public DNS/TLS checked per request. Bind final policy to the original origin; block failed chains, loops, private targets, downgrades and narrow-source escapes. Preserve limits/uncertain charges and every old job.
- Use configured service/profile priorities before broad photography navigation. No real acquisition was run for this repair; the existing window remains 310/310. Keep 616 suppliers private/unchanged/Needs review, hybrid/TinyBERT active, and no crawling/messages/purchases. Proof and remaining gates: `docs/governance/implementation/public-findings-fix-2026-10-21/`.


## Public evidence rules and bounded correction · approved 21 October 2026

- Derive the model-facing public condition/source eligibility groups from the same native role/date/purpose function used for acceptance. Keep the full goal and existing 25 KiB limit; remove duplicated metadata only. Eligibility is not proof of text support or qualification.
- A fresh unified Start freezes `public-evidence-correction-v1`. Only a known received typed evidence-role failure can queue one counted correction per investigation. Preserve the rejected proposal in the native action ledger and withhold it from routine API/model context. External feedback contains only public condition keys/source IDs, never private text, rejected reasoning or native bindings.
- Atomically admit correction with the existing budget/action lease, original authorization/deadline, final-review reserve and native case/source/model/search bindings. Correction may finish or clarify, never dispatch tools. Timeouts, uncertainty, restart after dispatch, access/brief/source/config changes and a second bad answer cannot replay or widen work. Preserve all charges and ACC intervention on exhausted validation failure.
- The real public window is 370/370 after the separately approved original/awake tests. This repair authorizes no crawling, external model call, supplier messages or purchases. Keep all 616 suppliers owner-only/unchanged/Needs review, hybrid/TinyBERT active, locked Master unchanged and other eight concept views exact. Saved-response replay plus an authored correction proves engineering handling only. Review and evidence: `docs/reviews/2026-10-21-unified-market-research-v2/index.html#evidence-correction-2026-10-21`, `docs/governance/implementation/evidence-correction-2026-10-21/`.

## Four report-quality repairs · approved 21 October 2026

- Derive unified overall goal coverage from individual tracked conditions; a model cannot override unresolved components. Preserve the full request and separate complete final review/qualification gates.
- Support up to the existing forty research conditions in candidate question packs. Prepare missing unsent drafts from exact confirmed keys/values/units, preserve existing questions, and reject overflow without truncation. Aggregate goal creates no duplicate question. Every supplier-only component still needs an exact link before handover. Ambiguous short aliases cannot close another native condition; canonical keys participate in new unified saved-question identity so equal wording cannot merge distinct links. Keep existing history.
- Display effective fresh collection separately from historical caps. Disabled saved/private/case lanes show zero. Active public limits use current native authority/scope and narrower case/window budgets, including uncertain bytes/attempts; unavailable/expired/finished states grant nothing. Dispatch controls remain unchanged.
- Unified findings preserve exact single-source quotations and separate unreviewed model interpretations. Every interpretation requires its own complete text-support review item; a supported quote cannot clear unsupported narrative. Review protocol v3-source-attribution invalidates older reviews. Preserve original decisions/history; do not claim deterministic semantic proof.
- The prior one-call real correction succeeded; these report repairs replay that answer offline. Keep 616 suppliers private/unchanged/Needs review, hybrid/TinyBERT active, public window 370/370, no crawling/messages/purchases, locked proposal and other eight concepts unchanged. Current guide/proof: `docs/reviews/2026-10-21-unified-market-research-v2/index.html#report-issues-fixed-2026-10-21`, `docs/governance/implementation/report-issues-fix-2026-10-21/`.

## Requirement screening · approved 21 October 2026

- Fresh unified supplier research freezes `requirement-screen-v1` and all native rule semantics. Old authorizations/children retain history but cannot execute under new screening authority; require a fresh confirmed Start.
- Apply one native evidence-bound selection before both BM25 and vector top-k. Reuse the existing comparator only after exact subject/context, type/unit and source/date checks. Unknown/conflicting/incomparable facts stay eligible; preferences never exclude. Item/offer facts cannot reject an entire company.
- Keep screening receipts and actual private values local and bounded. Changed access/corpus/configuration or expired support blocks publication/handover. Incomplete screening discards all partial exclusions, preserves permitted baseline discovery and blocks screened readiness; permission errors stop, never BM25 fallback.
- Preserve the active approved local hybrid/TinyBERT trial, all existing deadlines/allowances, source-policy v5, complete final review, linked draft questions and selected handover. No new all-facts-known gate or supplier qualification. No new crawl/model API call/message/purchase is authorized by this implementation.
- Existing directory/preparation contracts and the 616 owner-only Needs review sources stay unchanged. Public fact prose lacks unit/subject bindings and grants no exclusion authority. Current review: `docs/reviews/2026-10-21-requirement-screening-implementation/index.html`; evidence: `docs/governance/implementation/requirement-screening-2026-10-21/`. Keep the eight other concept views and locked proposal/brand bytes intact.


## Complete report review · approved repair, 22 October 2026

- Fresh unified authorization freezes complete-report-review-v1. Older runs remain history and cannot dispatch under it; review protocol v4-report-consistency invalidates prior review authority.
- Every unified model finish, including Partial/no candidates, enters complete public text-support review within the existing original action/token/cost/deadline limits. No external review of private-only results. Joint candidate/linked-condition items retain exact own-source support, full context, six-item batches/25 KiB, current native guards and one existing bounded repair cycle. No semantic truth guarantee or automatic retry/promotion.
- A reviewed Partial result stays Partial. One read-only report projection supplies candidate-area and requirement status; incomplete/stale/rejected review keeps model proposals visibly provisional. Deterministic recommendation uses saved counts, target, gaps and review state; native stop reasons remain visible. Preserve exact quotes, original model history and buyer-selected handover gates.
- Setup help follows source mode and edited allowances; scoped keyboard-scrollable report tables preserve readable columns. No ERP/configuration mutation, crawling, external model call, messages or purchases in this repair. Keep 616 private/Needs review, approved hybrid/TinyBERT, locked bytes, eight other concept views and unrelated work. Review: docs/reviews/2026-10-22-report-consistency/index.html; evidence: docs/governance/implementation/report-consistency-2026-10-22/.


## Market Research validation repairs · approved 22 October 2026

- Initial clarification is source-free. Save proposed fields separately in `intake_proposal`; only explicit confirmed Start changes the operational scope and re-queries native sources. A revised draft keeps old findings scoped and blocks handover until a fresh investigation. Never clear access/freshness invalidation to make a draft pass.
- New explicit buyer messages clear prior retry lineage; same-task Continue retains native validation and all action/usage history. Decode exact keyed review v4 and supported v3 through the same complete item-ID/evidence validation. No format compatibility path grants truth, source permission or readiness.
- Final public validation was one finite 60-attempt/32-MiB/15-minute job, retaining prior window usage. It reached 19 current pages and one new company, but zero archive rows/blocks. No further acquisition is approved by the repairs. Private ERP facts and grants stay unchanged; hybrid/TinyBERT remain the separately approved local trial. No messages or purchases.
- Real-run failures and benchmark limitations remain inspectable. A publisher-domain group is not a verified distinct supplier; authored requests and missing human grades do not establish quality. Moe is the confirmed human reviewer. Current review: `docs/reviews/2026-10-22-market-validation/index.html`; evidence: `docs/governance/implementation/market-validation-repairs-2026-10-22/`.

- Additional approved validation repair, 22 October: label directory-sourced claims as `directory_lead` when applying the decision, matching the existing refresh rule before the complete-review fingerprint freezes. Preserve original failed reviews and require a fresh confirmed Start; no fingerprint rewrite, qualification, new collection, private-data edit, supplier message or purchase. Regression checks fingerprint stability across refresh.

The fresh real-model saved-source run decoded and settled all 21 v4 review items. One judgment was rejected; the existing correction request then exceeded its 25,000-byte input limit. The report stays provisional and handover stays blocked. Correction-prompt packing and public-only feedback are a separately proposed follow-up, not silently included in this repair.


## Bounded final-review correction · approved 22 October 2026

This supersedes the earlier proposed status only for the approved correction repair. In the correction phase, exact same-source contained passages share one retained enclosing passage. Every required quote stays present; required quote references, including middle-of-page anchors, retain their exact source/text mapping. Distinct sources and merely overlapping text are never joined. Ordinary retrieval stays unchanged. More than five unique required passages or a complete envelope over 25,000 UTF-8 bytes stops before dispatch; no lossy clipping or partial feedback is sent.

`public-review-feedback-v1` is reconstructed from the complete current native review and its exact public-only item projection. It includes every failed public item or blocks the whole correction. Current item IDs, public references, verdicts and fixed rejection wording are allowed; raw reviewer prose, private/saved-case sources and histories remain excluded. Unsourced prose is not disclosed. Native permission, source, model, scope, usage and original-deadline guards remain authoritative. Explicit `ResearchContextLimit` failures remain distinguishable from source/state/permission failures, without exposing private exception values. One existing substantive repair and complete re-review remain required; no automatic qualification or retry.

The actual saved case now constructs a 24,932-byte correction request with its required evidence and failed public item, compared with the earlier 29,306-byte rejected request. This is offline preparation in a private native copy, not a new model result. The original test deadline expired at 10:32 Dubai time on 22 October. It has not been extended or reset; another real-model validation needs separately authorized bounded saved-only work. All 616 suppliers remain private and unchanged, local hybrid/TinyBERT remain on, and no crawling, messages or purchases are authorized. Current guide: `docs/reviews/2026-10-22-market-validation/index.html#correction-packing`; exact approval and evidence: `docs/governance/implementation/market-correction-packing-2026-10-22/`.


## Fresh saved-only validation · 22 October 2026

The approved fresh saved-only test ran on 22 October. Local screening, hybrid search and TinyBERT executed, but synthesis did not pass: the first model response invented saved-finding IDs; the explicit continuation timed out at 60 seconds. Four new actions brought the retained case total from 13 to 17 under the approved ceiling of 32. The fresh deadline remained 11:03:55 Dubai time; no time was added. The report is Blocked and provisional. Complete final review and the repaired correction step were not reached.

The invented-ID response was rejected by the existing native check. Continue retained its validation error locally, but the public privacy projection set previous_validation_error to null. A narrowly allowlisted public syntax-feedback packet and a finding-ID response constraint are proposed, not implemented. The timeout remains an operational model failure; no longer timeout, hidden replay or allowance reset is approved.

All 2,414 private directory records remain unchanged; the 616 suppliers remain Needs review. Owner reads and 616 other-principal denials passed. Two observed model requests contained no private supplier sources or matching private supplier names. No fresh collection requests, supplier messages or purchases occurred. Hybrid and TinyBERT remain on under the existing local trial. Current measured result: `docs/reviews/2026-10-22-market-validation/index.html#fresh-saved-test`; sanitized evidence and exact successor scope: `docs/governance/implementation/fresh-saved-validation-2026-10-22/`. This validation changes no application code, scope, permissions, model timeout or locked proposal.


## Finding identity and public-safe syntax feedback · approved repair, 22 October 2026

The approved finding-ID and public-safe syntax-feedback repair is implemented and checked offline. New findings use an empty item_id; replacements must copy an exact public finding ID supplied in that request. Both the response schema and native acceptance enforce that set. A guessed, private or currently unsupplied ID cannot overwrite a finding.

The fixed public-action-feedback-v1 packet contains only a version, unknown_finding_id code and fixed advice. It is reconstructed from the latest matching failed native planning action with a known received response, reported usage and the same case, run, brief, scope, sources, model binding and original deadline. Raw errors, rejected prose, native IDs and private data remain withheld. Timeouts, uncertain/partial usage, stale sources, changed state and unknown or mixed failures yield no packet. Reading feedback starts no retry or new allowance.

All 23 focused regressions passed. The actual saved response still fails on its invented IDs; an explicitly authored copy changing only those finding IDs to empty strings passes native decision validation in a private disposable copy. Complete review and sourcing quality remain unproven by that replay. The earlier bounded review-correction request remains complete at 24,971 bytes within 25,000; original quotes and references are retained.

No new real model call or collection ran for this repair. The actual case remains Blocked at 17 retained actions; no old failed response, deadline, uncertainty or review was rewritten. All 616 suppliers remain private and Needs review, all 2,414 directory records stay unchanged, hybrid/TinyBERT remain on under the existing trial, and supplier messages and purchases remain disabled. Current guide: `docs/reviews/2026-10-22-market-validation/index.html#finding-identity-feedback`; exact approval, preserved predecessors and proof: `docs/governance/implementation/finding-identity-feedback-2026-10-22/`. Preserve the other eight concept views, locked references and unrelated shared work.


## Complete long-source review · approved 22 October 2026

- Fresh confirmed Start freezes complete-report-review-v2-long-source and review protocol v5. Keep short-source direct review; only oversized required contexts use complete exact source scans and final joint adjudication. Preserve original items, quotes, dates, permissions, source hashes and previous runs. Missing or uncertain scans cannot complete review; overflow/unresolved context forces unclear. Text support never establishes independent truth, supplier absence or qualification.
- Keep ≤six original items, ≤1,000-byte native blocks, overlapping windows targeted at 16,000 raw bytes, ≤four distinct selected blocks per item/window across both relations, and the unchanged 25,000-byte prompt limit. Validate exact IDs/offsets/full source coverage, including tails and all joint dependencies. Budget the maximum distinct final block union and full observation overhead; deduplicate only exact repeated source metadata/text, never omit challenges or introduce hidden reducer rounds.
- Plan actual direct/scan/final request/schema/output/time allowances before review dispatch and retain the original limits, deadline, leases and known/uncertain ledger usage. Current source/access/model/case/config changes stop publication; late work stays in history. An interrupted request pauses without automatic replay. Capacity, source/access/state and model failures remain distinct; do not advise narrowing a goal merely because a saved source is long. A permitted refresh with as-yet-unsettled stale evidence may use an explicit numeric closing estimate only; it clears no expiry/access flags and grants no review authority. Replan the actual resulting draft before review dispatch.
- Preserve the existing one correction plus complete re-review only when affordable. Exact current public scan blocks may enter correction through native refs; raw scanner/reviewer prose and private/saved-case/derived data stay excluded. Existing five required passage/25,000-byte correction bounds remain. Each explicit sourced resolution retains its full own dependencies; no unrelated global-resolution context is attached to every batch.
- Keep 616 suppliers owner-only/Needs review and all 2,414 directory records unchanged, hybrid/TinyBERT active under the existing local trial, locked bytes and other eight concepts exact. This repair includes offline tests/docs and grants no new model call, crawling, messages, purchases or allowance increase. Current guide: docs/reviews/2026-10-22-long-source-review/index.html; exact evidence: docs/governance/implementation/long-source-review-2026-10-22/.


## Scan response and received-validation repair · approved 22 October 2026

Current scan wire v2 uses one `selections` list with at most four distinct supplied blocks per item/window, each labelled support, challenge or both. Native support/challenge arrays stay stored separately. Explicit both retains the same exact block in both roles; duplicate IDs within a relation and more than four distinct IDs remain invalid. Schema and decoder reject excess picks without clipping. Joint-review capacity accounts for both complete relation lists and the same worst-case distinct text union.

Fresh Start freezes `complete-report-review-v3-scan-selections`, review protocol v6 and full-source plan v2. Prior versions/runs remain history, not silently migrated authority. All exact source/date/access/coverage/fingerprint/lease/deadline, one-correction and 25,000-byte controls remain. A received invalid model response is labelled as response validation, with source-scan stage where applicable; reported usage is saved and incomplete usage remains conservatively counted. Provider/permission/state failures and no-send handling remain separate. No automatic retry or allowance increase.

The real Saved-only test settled 31 of 33 items then correctly rejected a five-block scan. Its 30/32 actions, failed response and expired deadline stay unchanged. The repaired offline planner covers the same 33 items in nine calls; its maximum complete request is 24,674 bytes including both-relation overhead. Exact saved replay still rejects five selections; an explicitly authored four-selection overflow control proves engineering handling only. Sourcing quality and fresh real-model completion remain unproven; the possible false rejection of an open coverage label is excluded from this repair.

Keep all 616 suppliers and 2,414 directory records owner-only, unchanged and Needs review; hybrid/TinyBERT stay active under the local trial. No new model call, crawling, supplier messages, purchases, private sharing or locked proposal revision. Synchronize exactly four research/team concept views; preserve the other eight. Current guide: `docs/reviews/2026-10-22-scan-response-repair/index.html`; approval, predecessor bytes and verification: `docs/governance/implementation/scan-response-repair-2026-10-22/`.


## Open coverage review wording · approved 22 October 2026

Coverage review items now contain a complete status-qualified statement instead of a bare area label. Open records unresolved relevant requirements without claiming supplier fit or supplier absence; needs_supplier records unconfirmed supplier-only facts without promising availability/fit; investigated records examined sources without claiming every requirement is met or suppliers are qualified. Area labels remain exact and quoted, including Unicode and escaped quotes/newlines. Status, requirement keys and own evidence refs are unchanged; every material row remains reviewed.

One shared guidance string reaches direct review, source scans and final joint adjudication: evaluate the stated research progress, not an implied promise of fit. Unknowns do not by themselves refute an open gap; no status gets automatic support. Existing unsupported/contradicted/unclear verdict handling, partial/readiness/handover guards, one affordable correction, source-policy/access/date checks and finite usage/deadline limits remain unchanged. No reviewer verdict is rewritten or deterministically upgraded.

Fresh Start freezes review protocol v7 and `complete-report-review-v4-coverage-status`; scan wire/plan v2 remain unchanged. Historical IDs, verdicts, sources and the real 30-action failed run remain preserved. New statement text has a distinct native item ID. An offline current-policy copy retains all 33 original items: 32 exact and only the coverage item clarified, with its original status/keys/refs. The full nine-call plan has a largest complete prompt of 24,924 bytes, within 25,000. This is engineering proof, not a new real-model semantic result or independent supplier-quality evidence.

All 616 private Needs review suppliers and 2,414 directory records remain unchanged and owner-only; hybrid/TinyBERT stay active. No new model call, crawling, messages, purchases, private sharing, allowance increase or locked proposal revision. Exactly four research/team concept views are synchronized; the other eight and unrelated concurrent work stay preserved. Current guide: `docs/reviews/2026-10-22-open-coverage-review/index.html`; approval, predecessors, scope and checks: `docs/governance/implementation/open-coverage-repair-2026-10-22/`.


## Market Research completion repair · approved 22 October 2026

This is the current successor to the open-coverage checkpoint. The subsequent real Saved-only test received nine model responses, settled all 28 material items (21 supported, seven unclear), and stopped before correction dispatch. The scan-format and open-coverage repairs worked on that response; the whole agent did not pass. The complete actual output stays in a private local artifact. The historical 41/52 actions, quotes, verdicts, original deadline and cumulative charges remain unchanged.

The approved three-part repair is implemented offline:

1. **Lossless correction capacity.** Required exact anchors first collapse containment/overlap, then merge the cheapest adjacent gaps only within the same original source. Every delivered passage is one contiguous native substring, including intervening text; there is no stitching, cross-source merge or dropped challenge. Native scan offsets are retained and validated, including repeated text. A correction-only public context carries common source metadata and fixed review advice once, maps existing findings to exact quote references and omits brief fields only where their complete value/operator already exists in research conditions. All original requirement attributes remain reconstructible. Correction reply normalization follows the action shape declared in the actual request schema, not one earlier prompt label; strict action parameters and exact quote/source checks remain. The unchanged limits are five passages and 25,000 UTF-8 bytes. Unpackable evidence stops explicitly before dispatch; no hidden truncation, top-up or reducer call.
2. **Uncertainty means uncertainty.** A needs_supplier review item explicitly says the requirement remains unconfirmed and supplier confirmation is needed. Direct, scan and joint review share the same guidance: judge the stated uncertainty and reason, rather than an implied promise of supplier fit. Unsupported reasons, contradictions, wrong ownership or hidden promises still require rejection. No status is automatically supported and no historical verdict is upgraded. Fresh Start freezes review protocol v8 and complete-report-review-v5-condition-status; old runs are not migrated into authority.
3. **Time and failure settlement.** Predispatch context/access/model failures and reservation guards retain the original deadline and cumulative usage, checkpoint the remaining active time from fresh native state and release only their own lease. A concurrent buyer control is not overwritten. A historical context-limit failure has no reliable terminal-time checkpoint. Its raw balance remains inspectable in history, but Start or Review allowance cannot reuse that unverified active time; only explicitly authorized new minutes are usable. No failure time is guessed from the earlier lease-claim timestamp. Capacity errors now say no request was sent and identify correction limits rather than advising a narrower buying goal.

The saved failed draft constructs a **24,602-byte correction in five passages**, retaining all 11 unique selected scan blocks and every required quotation. An explicitly authored current-version/ID adaptation in a disposable native copy keeps all 28 items and every original verdict. Seven needs_supplier item IDs change only because their wording is clarified. A fresh complete review plan has 11 requests, with a largest worst-case prompt of 23,958 bytes. This is engineering proof, not a new real-model answer, independent relevance result or proof that correction will succeed semantically. A corrected draft is replanned and checked against remaining action/time/unit limits before further dispatch; no allowance is raised automatically.

All 616 suppliers remain private, owner-only and Needs review; all 2,414 directory records are unchanged. Hybrid and applied TinyBERT remain active under the existing local trial. This repair grants no model calls, crawling, supplier messages, purchases, private sharing, broader scope or locked Master revision. Exactly four research/team concept views are synchronized; the other eight and unrelated work are preserved. Current guide: `docs/reviews/2026-10-22-research-completion-repair/index.html`. Approval, preserved predecessors and verification: `docs/governance/implementation/research-completion-repair-2026-10-22/`.


## Market Research evidence-role and completion repair · approved 22 October 2026

This is the current successor to the completion repair. The next actual Saved-only test returned its draft and six of 26 review verdicts, then IFM reached its output limit. A retrieval cutoff was also misread as collection exhaustion. Historical responses, verdicts, usage and failures remain unchanged.

- IFM planning keeps high effort; direct review, complete source scans and joint review use the documented low-effort mode in this local trial. Keep 32,768 output tokens, 60 seconds, strict schemas, every material item, native evidence/access checks and cumulative reservation accounting. Other providers retain their existing protocol. Faster effort is an operational experiment, not independent quality promotion or a revision of the locked Master.
- IFM final-answer decoding accepts all three explicit closing tags. An empty content field may use a reasoning field only when exactly one recognized boundary identifies a final answer. Discard reasoning; reject truncation, ambiguous boundaries, arbitrary JSON fragments, duplicate keys, non-finite values and malformed/partial answers. No hidden replay.
- Public execution facts distinguish source mode and result limits from acquisition state. Preserve native receipts; the public projection labels bounded retrieval as result_limit_reached. Saved-only permits no fresh collection. App observations confer no supplier truth or execution authority. The same safe observations reach planning, direct/scan/joint review and correction.
- Named directory suppliers may be retained as leads while company requirements remain unknown. Directory categories/addresses do not prove capability, area or availability; listing URLs are not company websites. Confirmed buyer details define the requested work; public sources need not independently prove that the buyer wants it. An office city is not service coverage. Keep all exact conditions, sources, dates, quotations, supplier questions, contradictory evidence and complete review.
- Output-limit failures have a distinct notice and model_output_limit marker; connection, timeout, input capacity, received validation and no-send paths remain separate. Preserve all usage and original deadlines; incomplete review blocks handover. Fresh Start freezes review protocol v9 and complete-report-review-v6-evidence-roles. Do not migrate old runs into authority or auto-upgrade a verdict.

Required synchronization is the current architecture/authority/READMEs/Settings help/current implementation guide and exactly four research/team concept views. The other eight views, 616 owner-only Needs review suppliers, all 2,414 directory records, locked proposal/brand/style bytes and unrelated work remain unchanged. Hybrid and TinyBERT remain active under the approved local trial.

One fresh Saved-only real-model validation is approved using only the existing 21 remaining actions, at most 19 model requests and 1,750.139912 verified active seconds, preserving all 46 used actions and prior charges. No budget/time increase, crawling, private sharing, supplier messages, purchases, executed handover or hidden retry. A fully reviewed Partial report is a completed research result; it does not certify a supplier shortlist. Failed or incomplete review remains visibly blocked. Current implementation, checks and measured status: `docs/reviews/2026-10-22-agent-completion-repair/index.html`; evidence: `docs/governance/implementation/agent-completion-repair-2026-10-22/`.


Measured outcome of that one approved test: six new actions and four model attempts; cumulative actions 52 of 67. The draft returned two public leads and two local private leads, then review stopped at an output-limit failure after 12 of 33 material items. The native report remains provisional and handover blocked. The earlier 46 actions and charges remain exact; no top-up or hidden retry occurred. Verified terminal time is 1,655.780425 seconds, not the initial 1,750.139912. The one validation has been used; remaining capacity alone does not authorize a new run. All 616 suppliers and 2,414 directory records remain unchanged and owner-only, hybrid/TinyBERT active, and no collection, messages or purchases. Full check totals are 1,390 backend and 609 frontend tests, plus frontend syntax/build. Current measured guide and verification above retain the failure honestly.


## IFM final-answer review phase · approved 22 October 2026

This is the current successor to the evidence-role repair. Low effort still opens the published IFM thinking section; the previous real run reviewed 12 of 33 items, then exhausted 32,768 reasoning/output tokens. That failure and all earlier history remain intact.

- Only IFM research_review requests append an assistant message with empty content and empty reasoning_content, set add_generation_prompt=false and continue_final_message=true. The published IFM template renders a closed empty thinking section before generation. Keep the same exact public prompt, strict keyed schema, 32,768-token output, 60-second timeout and native accounting. Planning, other tasks/models, parsing and evidence rules are unchanged. Endpoint support and semantic quality require real validation; never silently fall back to the old protocol.
- Fresh confirmed Start freezes review v10 and complete-report-review-v7-answer-phase. Older investigations cannot acquire current authority by resuming. Preserve every item, condition, quote, date, source/access check, complete source scan and joint adjudication. No missing item, unclear verdict, changed source or unsafe citation can become a pass.
- The user approved one Saved-only real validation: retain all 52 actions/charges, raise total native ceiling 67→80, at most 28 new actions and 26 model requests. Add exactly three active minutes to the verified 1,655.780425 seconds, yielding 1,835.780425 seconds. Tied ceilings become 3,840,000 model units and 160 tool credits. Apply only through native controls; no SQL reset, new case, further top-up or hidden retry. The existing one substantive correction must be followed by complete re-review within the same allowance.
- Keep all 616 owner-only Needs review suppliers and 2,414 directory records unchanged; hybrid/TinyBERT remain the local approved trial. No crawling, messages, purchases, private sharing, executed handover, routing/model replacement, locked proposal change or Git publishing. Synchronize exactly four research/team concept views; preserve the other eight and unrelated work.

Current implementation and measured status: `docs/reviews/2026-10-22-ifm-answer-phase/index.html`; exact scope, predecessor bytes and checks: `docs/governance/implementation/ifm-answer-phase-2026-10-22/`. A fully reviewed Partial report can complete the bounded research task; it is not supplier qualification or independent quality promotion. Incomplete or rejected review stays blocked.


Measured final outcome of the approved answer-phase test: both the first draft request and Moe’s separately approved single continuation timed out at the unchanged 60-second limit, without a usable response or reported provider usage. No review request ran, so the answer-phase repair’s live endpoint compatibility and full completion remain unproven. Do not label this as another observed review-format failure or infer the remote cause from an absent response. The report is Blocked/provisional, with no complete material review or handover.

Two successful local searches and two failed model attempts add four actions, retaining all 52 predecessors exactly: cumulative 56/80. Both uncertain conservative charges remain (134,612 new model units; cumulative 797,845). Native source mode, original fixed deadline and ceiling are unchanged; no further top-up or hidden retry ran. Stored terminal active balance is 1,409.333732 seconds; that balance alone authorizes no new run. The expressly approved continuation has been used and no second continuation is authorized.

Hybrid and applied TinyBERT executed in the private directory and public-index lanes. Four directory records and eight public pages were returned; zero saved-case matches. These are records/pages, not supplier counts. The provisional projection shows two private leads and one public-source lead, without qualified suppliers or synthesized findings. All 616 owner-only Needs review suppliers and 2,414 records are unchanged; 616 owner reads and 616 denials to the other active principal passed. No private source or imported private name reached either model request. No crawling, current-site read, supplier message, purchase or handover occurred. Ordinary services are restored and temporary observation/awake instrumentation removed.

Checks: 40 focused active tests including 16 new regressions; all 1,406 backend tests passed (three existing warnings), and all 609 frontend tests plus check/build passed. Request construction, exact source/item preservation and failure accounting are proven offline; a successful fresh real-model review remains necessary. Current guide and sanitized verification above distinguish implementation from runtime completion; the complete native output and both failure receipts remain in a private local artifact.


## IFM draft deadline and complete condition schema · approved 22 October 2026

Current successor to the answer-phase repair. Isolated public-only diagnosis showed a working connection (1.265 seconds), the exact high-effort draft completing after 125.844 seconds and a low-effort control after 95.968 seconds. Both exceed the former 60-second client cutoff. Remote queue/throughput internals are not observed; shorter effort alone is not a reliable fix. Separate native-copy diagnostic usage remains retained; no diagnostic answer was imported into the case or used as a review verdict.

- Only IFM research_plan drafts, including existing correction drafts, receive a 180-second total timeout. Review and intake remain at 60 seconds, high draft effort/low review effort and 32,768 output tokens remain. Native admission uses the exact request timeout and complete closure sums actual review deadlines plus the draft deadline. Preserve known/uncertain usage, original fresh-test deadline and late-publication guards; no automatic retry or socket-timeout bypass.
- Every RetrievalCondition anyOf branch declares its complete native object. Preserve all six required fields, status/owner pairing, source enum, maximum eight references and nonempty support. Native validation stays strict. The actual high-effort answer omitted required parent fields and remains rejected; no fields, verdicts or supplier fit were invented. Offline validators agreed on 1,056 valid/adversarial condition records. The proposed complete-branch request returned in 21.314 seconds and its exact answer passed native application offline (two public candidates, four findings, 36 material items; full review plans 12 requests, largest 24,313 bytes). This proves draft construction/application, not complete review, independent quality or supplier qualification.
- Fresh confirmed Start freezes complete-report-review-v8-draft-latency. Previous v7 investigations, responses, failures, all 56 used actions and their charges remain history, not migrated authority. The user approved total case ceiling 80→88, at most 32 new actions/30 model requests and exactly 15 extra active minutes. Verified 1,409.333732 seconds become 2,309.333732 seconds; tied ceilings 4,224,000 model units/176 tool credits. Apply through native controls, never SQL. One fresh Saved-only Start sets a fixed deadline; at most one explicit Continue after a model timeout or received response-validation failure may use the same remaining allowance/deadline. The existing one affordable substantive correction requires complete re-review. No further top-up or hidden retry; stop on a second model failure or changed source/access/config/brief.
- Preserve all 616 owner-only Needs review suppliers and 2,414 directory records, hybrid and applied TinyBERT, exact source quotes/dates/permissions and complete review. Only typed buying need and permitted saved public passages reach IFM. No crawling/current-site reads, private sharing, supplier messages, purchases, executed handover, new model/provider, locked Master/brand/style revision or Git publishing. Update exactly four research/team concept views; preserve the other eight and unrelated concurrent work.

Current guide and actual test status: `docs/reviews/2026-10-22-ifm-draft-latency/index.html`; exact scope, predecessors and verification: `docs/governance/implementation/ifm-draft-latency-2026-10-22/`. A completed current review may yield an honest Partial report; failed or incomplete review remains Blocked. Runtime completion and independent sourcing quality remain distinct.


Approved lease addendum: the admitted long draft’s own work lease covers its actual timeout plus 30 seconds settlement slack, capped by the original investigation deadline. Only the matching lease token can be updated. Review/intake retain their existing lease behavior; buyer pause/stop, source/access changes and late-publication checks still stop authority. Three authored native regressions cover long-draft admission, deadline capping and unchanged review leases. This adds no allowance or real model call. Exact supplementary approval: `docs/governance/implementation/ifm-draft-latency-2026-10-22/LEASE_APPROVAL.json`.


Measured final outcome of the one approved v8 Saved-only test: the two native IFM draft attempts timed out at 180.015 and 180.013 seconds without an HTTP response or usable answer. The approved single continuation has been used; execution stopped after the second failure. No review request or correction ran. Complete current review and handover remain blocked. The isolated 21.314-second accepted draft is an engineering canary, not proof of native end-to-end completion or reliable latency. The long-draft lease remained valid through the request; the old 60-second cutoff and 90-second work lease did not cause these two failures. Native request fingerprints match the current configured Model Service binding. Remote queue, prefill, schema-compilation and generation timings are not observed; do not invent a server-side cause.

Two successful local searches plus two model failures add four actions, preserving all 56 predecessors exactly: cumulative 60/88. Both uncertain conservative charges stay counted (137,464 new model units; cumulative 935,309). The fixed fresh-test deadline, 88-action ceiling and all prior usage remain unchanged. Stored terminal active balance is 1,904.364402 seconds; unused capacity does not authorize another test or continuation.

Hybrid and applied TinyBERT executed in the directory and public-index lanes: four directory records and eight public pages returned, with zero saved-case matches. These are records/pages, not distinct suppliers. The provisional projection contains two private leads and one public-source lead, no synthesized findings and no qualified shortlist. Three local vector-maintenance receipts are retained: saved-case and directory builds completed; the public build stopped at a report-policy guard after inspecting 11 of 28 sources and reusing 35 existing windows. Research still used permitted sealed caches with explicit hybrid/applied receipts. This incomplete maintenance job is a separate follow-up finding, not evidence of public corpus exhaustion or the cause of the IFM draft timeout. The retrieval worker predates v8; stale in-memory policy is a plausible explanation that requires verification before another trial. No broader worker restart or code change was silently bundled into this repair.

All 616 private Needs review suppliers and all 2,414 directory records are unchanged. The owner can read all 616; all 616 access attempts by the other active principal were denied. Both external requests passed public-only prompt checks: no private supplier names or source references were transmitted. No crawling/current-site reads, supplier messages, purchases, private sharing or handover occurred. Ordinary API/research services are restored, no research is active, and temporary observation/awake instrumentation is removed. Independent ranking quality and production readiness remain unproven.

Final implementation checks: 34 focused passes including 12 new regressions and all three lease cases; 1,418 backend tests passed with three existing warnings; 609 frontend tests, syntax check and build passed. Documentation and exactly four research/team concept views record the failed native result; the other eight views, locked Master/brand/style bytes and concurrent unrelated work remain preserved. Current measured guide and sanitized verification are the paths above; full output, both failed requests and native receipts remain private local artifacts. No Git publishing was performed.
