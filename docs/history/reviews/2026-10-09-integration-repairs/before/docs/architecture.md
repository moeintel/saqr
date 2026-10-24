# Saqr architecture in plain language

## Mental model

```text
Buyer request
  → five specialist sourcing roles
  → one durable sourcing case
  → evidence and current state
  → language/model capabilities when needed
  → ACC when context needs intervention
  → deterministic authority and commercial controls
  → controlled actions
  → decision-ready or explicitly incomplete package
  → buyer makes the commercial decision
```

## Important modules

### Durable workflow

- **Input:** requests, supplier events, quotations, corrections and authorized actions.
- **Output:** current case state, stable event/action records, decisions and recoverable waiting work.
- **Failure:** process exit, duplicate event or uncertain send.
- **Handling:** SQLite persistence, idempotency keys, transactional outbox and reconcile-before-retry.
- **Demo:** load the replay, restart the API, reopen the same case, then run `saqr-worker --once`.

### Evidence record

- **Input:** a claim, original passage, source, supplier, scope, time, validity and version.
- **Output:** an inspectable claim that stays distinct as supplier-stated, supported, contradicted, superseded or unresolved.
- **Failure:** stale, conflicting or missing support.
- **Handling:** preserve the record, show its status, block silent confirmation, and ask for retrieval or clarification.
- **Demo:** open Supplier A's lead-time claim and compare its first statement with the later MOQ condition.

### Adaptive Context Controller

The ACC is a bounded traffic controller. It does not perform sourcing or grant authority. The builder assembles current evidence, assessment detects a specific context defect, and the controller chooses exactly one response: continue, retrieve/re-ground, reconstruct, revise, clarify, escalate or stop. The workflow still checks versions, mandate and limits before acting.

### Model Service

Agents call one replaceable interface when language reasoning is needed. Provider credentials and protocol code stay under `model_service/`. The default fails honestly when no runtime model is configured. Commercial arithmetic, mandatory gates and permissions remain deterministic. K2 is a preferred candidate family; it is not claimed as the active runtime model.

## Five role handoffs

| Role | Receives | Produces | Authority limit |
|---|---|---|---|
| Sourcing Brief Agent | Buyer request and documents | Structured requirements and unknowns | Cannot change the buyer request. |
| Market Research Agent | Brief and permitted sources | Candidate suppliers and source records | Cannot treat discovery as qualification. |
| Qualification Agent | Requirements and evidence | Gate results and qualified/unknown state | Cannot turn unknown into pass. |
| Outreach & Negotiation Agent | Authorized mandate and supplier thread | RFQs, clarifications and bounded revisions | Cannot commit, purchase or exceed limits. |
| Commercial Intelligence Agent | Current requirements, quotes and evidence | Comparable table and recommendation/incomplete package | Cannot let price override a mandatory gate or make the award. |

## Approved experience upgrade — 6 October 2026

Four views share the same case: Case desk, Suppliers, Evidence and Decision. Two shared components provide narrative generation and canonical Mira/Rami presence. Assistant appearance does not change business roles, memory or permissions.

Migration `002_drafts_and_runs.sql` adds durable narrative drafts and run state to the existing database. Each draft records input versions, sources, parent accepted wording and actual provider identity. Apply rejects changed context and never edits requirements, quotations or passages. Decision packages also record a material-input fingerprint so changed evidence invalidates them.

`CaseFlow.advance` connects the existing roles, performs deterministic gates, stages permitted routine correspondence and records waiting or buyer-intervention states. The existing worker resumes queued, interrupted and due work. Supplier callbacks and reviewed revisions are saved together. A lease prevents concurrent workers advancing the same run; stable outbound intents prevent duplicate dispatch. Stop cancels pending outbox, message and action records.

One configured model behind Model Service writes prose in five supported surfaces. Calculation, authority, freshness checks and transitions remain explicit code. Discovery requires permitted sources; the current mailbox writes only to the filesystem. Identity, roles and case grants are enforced in Business Controls before protected API data is read or changed. This local implementation does not configure an external identity provider, live supplier operation or research results.

## Identity and case-access boundary

Saqr uses OIDC authorization code with PKCE, state and nonce for shared identity. The provider ID/access token is validated during the callback and is not stored in a browser cookie. Saqr issues a new opaque session identifier, stores its hash and session state in SQLite, and binds unsafe requests to a CSRF token. Production serves no protected API data when OIDC configuration is incomplete.

Workspace roles grant responsibilities; a separate case grant limits records. The repository is scoped before portfolio counts, suppliers, quotations, evidence, activity and case documents are assembled. The unrestricted repository remains an internal worker/workflow boundary, while API calls pass both the role check and case grant. Workspace administration alone grants neither case visibility nor commercial authority.

## Settings and operating configuration boundary

Migration `005_settings.sql` separates personal display preferences from shared operating configuration. Personal preferences belong to one authenticated principal. The browser imports legacy local preferences once, then uses the server record; signed-out local state remains only a fallback. Resetting preferences never deletes a sourcing case, evidence, authority or research record.

Operating configuration is a versioned server record. Workspace Administrator may create a draft, Operator may run deterministic validation, and Release Owner may activate a validated version. These roles remain separate from case grants and buyer commercial authority. Browser-visible configuration accepts only typed, secret-free fields. Live search and mailbox activation fail validation until the P4 provider, permission, recipient and contact-budget gates are satisfied.

The desktop Settings Center combines **My workspace**, **Administration** and **Academic** under one route. Legacy System Record and Research Evidence links redirect to the corresponding workspace. Administration reports identity readiness, people and roles, case grants within the caller's own case scope, integration status without credentials, recovery state, release gates and access decisions.

Migration `006_academic_registry.sql` adds controlled dataset snapshots, reviewer assignments and versioned academic runs. A researcher may register only an allowlisted local source and its exact SHA-256; a Data Owner separately permits or restricts the declared use. Only an active principal with the Reviewer role can be assigned. Run inputs remain drafts until deterministic validation freezes the job key, dataset hash, reviewer assignments and random seed. Only the three local evaluation jobs in `AcademicRegistry` can be queued, and each completed record points to a pre-existing allowlisted artifact with its SHA-256 and honest outcome. The negative NLP result and inconclusive ACC protocol remain negative and inconclusive. K2 SFT/DPO, LoRA, learned ACC and other capstone training jobs are absent from the allowlist and remain disabled.

## Buyer workspace projection — 6 October 2026

The default browser route is a sourcing desk derived from the existing durable records. `GET /api/cases` now returns current requirement facts, the nullable run summary, the latest decision summary with exact staleness, the latest audit event and inbound replies needing review. This is a read-only projection: it introduces no priority table, score, workflow state or migration.

Inside a case, work state and commercial decision readiness are displayed separately. The next-action label is derived from open buyer questions, reviewed replies, run state and the current decision package. Commercial eligibility and totals still come only from the backend comparison. If the package is stale or a supplier is ineligible, the primary cell says **Not comparable**; an older quoted amount can appear only as subordinate historical context with its recorded quantity.

The five roles use the saved `case_runs` snapshot. Polling highlights a newly observed stage, inbound reply or quotation once, preserves open sections and scroll position, and pauses visual replacement while the buyer has unsaved text. The workflow never supplies unrecorded progress, concurrency, ETA or hidden reasoning. Reduced motion affects presentation only.

Mira and Rami are compact contextual companions embedded beside work. All generation controls still use the shared Model Service and retain per-draft provider identity. The visible K2 label says the IFM K2 Horizon family is a candidate and remains unconnected unless runtime health or a recorded draft proves otherwise.

## Integrated case experience — 6 October 2026

The case workspace now keeps one visible sourcing journey: Define, Explore, Qualify, Engage and Decide. A saved artifact activates its stage; it does not establish completion. Completion ticks require a brief without open buyer questions, a recorded completed research step, current resolved mandatory checks, actual supplier communication, or a current ready decision package. A manually uploaded quotation cannot complete research, qualification or outreach. Opening a view does not advance the journey.

The Case desk presents one connected case-in-motion surface. It links the buyer outcome, the supplier field and the commercial outcome while preserving the existing supplier, evidence and decision views. The buyer station holds one next commercial action, separate work and decision states, comparable-offer and unresolved-condition counts, and the existing Mira/Rami companion. It does not add a score, hidden workflow state or commercial authority.

Recorded-journey replay animates only stages backed by the case record. Live polling still highlights a newly observed saved change once. Reduced-motion preference disables the replay. The same deterministic gates, Model Service boundary, ACC boundary, supplier permissions and buyer authority remain unchanged.

## AI-guided request intake — 6 October 2026

The buyer now starts with the desired outcome in natural language and may attach an existing brief. `POST /api/intake/interpret` sends that text through the shared Model Service and asks for an editable title, category, jurisdiction, structured requirements and only questions that can change supplier qualification or commercial comparison. The request is treated as untrusted data, and the prompt forbids invented budgets, dates, evidence, suppliers, permissions and completed actions.

Model output is validated against the intake contract before it reaches the review screen. Duplicate keys and empty known requirements are rejected. The intake call has a 15-second request limit; an unavailable, slow or malformed model produces a clearly labelled deterministic baseline with general sourcing questions. No case exists at this stage.

The buyer edits the proposed brief and chooses which questions to answer. An answer becomes a structured requirement using the question's saved key, label, operator and unit. An unanswered question stays explicit. Only **Confirm brief & create case** writes requirement version 1 and opens the existing case desk. The intake never adds a supplier, sends a message, creates an outbox intent or grants commercial authority.


## Supplied-offer repair — 9 October 2026

For an explicit grouped PDF table, code copies service fields, priced parents, included components, totals and supplier clauses. The shared Model Service reviews the current requirements and open buyer questions, selecting saved source passages for up to four commercial questions with a bounded response; it does not regenerate the full price table. Other text offers retain the source-validated model extraction path. Missing facts and implied tax bases remain unresolved.

Source validation binds quantities, durations, units, rates and totals to their respective table cells, retains the supplier clause wording and requires complete rows, charges and conditions. Buyer charging interpretations remain reviewable, with their original extraction preserved. Recording and rebuilding a comparison both check retained source evidence. The commercial-control revision invalidates packages built under earlier controls without rewriting quotations.

The PDF reader honours the crop box, rectangular clipping state and invisible-text rendering mode. It excludes this offer's clipped duplicate terms and stops condition capture before signature fields. This is a text-bearing PDF parser, not a general visual/OCR solution for arbitrary PDF graphics.

Configured model failures retain their actual model identity, latency, available token usage and error separately from any labelled local-table fallback. A truncated or malformed answer cannot be presented as a successful model result. Unknown measurements remain null.


## Approved direct specialist and research experience — 9 October 2026

Current authority: `docs/reference/SAQR_MASTER_PROPOSAL_V1_3_2026-10-09.md` (locked v1.3). All five specialists share direct-use and coordinated-flow workspaces within one saved case. Existing appearance settings apply.

The Market Research loop persists one paid request per checkpoint, structured Model Service decisions, bounded search/read/map tools, source references, coverage, gaps and a case-lifetime usage ledger. Pause/resume and restart preserve spending; uncertain requests are retained without automatic repetition. A changed brief prevents a current handoff from earlier findings. An unconnected source reports that no search ran. This does not change research questions or establish live quality or production readiness.
