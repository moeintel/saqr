# Saqr working rules

## Product authority

This repository is the active source for **Saqr — Autonomous Sourcing Intelligence**.

The formal research title remains **Autonomous Supply Market Research and Commercial Sourcing**. Saqr is the whole product. The five specialist roles remain. Their current names are Sourcing Brief Agent, Market Research Agent, Qualification Agent, Outreach & Negotiation Agent and Commercial Intelligence Agent.

The current locked proposal is `docs/reference/SAQR_MASTER_PROPOSAL_V1_10_2026-10-18.md`. Its SHA-256 is recorded in `docs/governance/reference-v1.10/SOURCE_LOCK.json`. The brand authority is `brand/BRAND_LOCK.json`.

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
