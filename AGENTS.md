# Saqr working rules

## Read current sources first

This repository is the active source for **Saqr — Autonomous Sourcing Intelligence**. The formal research title remains **Autonomous Supply Market Research and Commercial Sourcing**.

Use the five main documents linked from [README](README.md):

1. [Master v2.7](docs/reference/SAQR_MASTER_PROPOSAL_V2_7_2026-10-24.md): approved scope and single active AI in Production proposal; submission and faculty acceptance unconfirmed.
2. [Implementation status](docs/implementation-status.md): built, measured and missing work.
3. [Architecture](docs/architecture.md): current implementation, explained against code/configuration.
4. [Runbook](docs/runbook.md): controlled operation, stopping, recovery and upgrade.
5. [Course map](course-map.html): 98 preserved topics and choices, with dated four-part component coverage audited on 24 October and the earlier percentage baseline preserved in History; the existing 30-task plan and exact execution edition track work.

[Repository authority](docs/REPOSITORY_AUTHORITY.md) explains precedence. Applied NLP has its own adopted [proposal](docs/assessments/applied_nlp/proposal-draft.md) and [protocol](evaluations/nlp/protocol.json); it is a separate assessed language/data study. The former eleven-section Production draft is frozen history, not a second current proposal.

Search `backend/src`, `web/src`, active configuration and current architecture first. `.ignore` excludes history/obsolete editions from ordinary ripgrep searches, not Git. For provenance use `rg --no-ignore --hidden` with an explicit history path. A newer date or old “current” heading does not establish authority.

## Naming and preserved authority

Use **Abu Jafar**, **Prof. Manzoor** and **Prof. Artem** in current and future writing. Preserve locked sources, dated approvals and historical quotations exactly. Naming does not imply faculty approval.

The active Master lock is `docs/governance/reference-v2.7/SOURCE_LOCK.json`. Brand authority is `brand/BRAND_LOCK.json`. Original sources, older proposals, protocols, exports and locks remain exact. Preserve an approved source and its lock rather than rewriting history; a proposal revision needs separate approval.

All movable old records live in [History](docs/history/README.md). Five directory aliases preserve original governance/review/archive lookup paths without duplicate bodies. Protected originals and app-bound reader assets retain required paths. Current guides may cite a specific immutable plan or execution edition in History without making the whole archive current.

## Explicit approval before change

Obtain explicit user approval before changing the idea, proposal, scope, questions, methods, assessments, behavior, architecture, code, design, branding, navigation, exports or governance.

1. Show conceptual before/after and a concrete wording, design, behavior or code diff.
2. List every affected representation; distinguish required synchronization from optional work.
3. Preserve the previous version and wait for approval of that bounded change.
4. Apply only approved scope. Report newly discovered changes before bundling them.
5. Verify the final diff against approval and record scope and exclusions.

Read-only inspection and separate review artifacts may proceed. Existing explicit authorization persists; do not ask again for the same approved action. Design work uses editable previews; generate PDFs only after the current design is approved.

## Product and coding boundaries

Preserve one durable sourcing case, evidence and current state, five specialist roles, shared Model Service, ACC interventions when needed, deterministic commercial controls, controlled actions and buyer authority. The roles are Sourcing Brief Agent, Market Research Agent, Qualification Agent, Outreach & Negotiation Agent and Commercial Intelligence Agent.

1. Inspect relevant files and state what exists and the smallest planned change before coding. Reuse existing code; keep it lean, explicit and boring. Avoid unnecessary layers, future features, unrelated refactors and naive hardcoding.
2. Keep business logic deterministic where possible; use models for language/reasoning. Keep K2 and provider-specific logic behind replaceable `model_service`. One validated runtime model is the initial implementation; more routing needs measured justification.
3. Add focused tests for changed behavior. Keep code/copy readable for a non-specialist. Record important context wisely; list future improvements separately without implementing them.
4. SFT, DPO, LoRA, model specialization and learned ACC remain later capstone work. Desktop is the target; phone/tablet work remains deferred.
5. Never commit `.env`, keys, SQLite databases, mailbox contents or other private runtime data. Do not copy those into documentation checkpoints.

Put routine interface explanations in contextual help available on hover and keyboard focus. Keep errors, required decisions and current state visible.

## Current evidence and operating authority

The latest Saved-only functional trial passed complete current review of **26/26 statements** and returned **Partial**, with two public proposals and two local leads. It proves no independent quality, qualification, five suitable suppliers or available handover. Update status once and link exact dated evidence rather than appending the trial narrative everywhere.

The controlled local upgrade reached migration `030_runtime_controls`, operating configuration 11 and verified restore/restart. Local dispatch resumed under explicit approval; live collection, supplier messages and purchases remain disabled. The provider model listing proves reachability only. Shared provider-data permission is implemented; actual terms, exact current source permission and served revision remain separate gates. Current native state governs operation.

The separately approved local trial uses hybrid retrieval and TinyBERT. Checked-in examples remain BM25/off; no automatic promotion follows from a report. Older default-off instructions and completed trial allowances apply only to their original scope. Latest explicit bounded approval supersedes earlier defaults only within its scope.

Abu Jafar and Prof. Manzoor plan two-GPU AI in Production class work. Two A100 GPUs, 80 GB each, are confirmed for planning; actual access, interconnect, model/engine, schedule and finite experiment allowance remain open. This is not an executed study or permission to operate a multi-GPU production service. The study runner exists; actual 240 main runs, independent labels, full costs and target-host validation remain pending.

## Durable controls remain binding

The complete previous [instruction journal](docs/history/instructions/AGENTS_2026-10-24.md) is preserved byte-for-byte. **All durable privacy, source, permission, accounting, recovery and buyer-authority invariants in its relevant sections remain binding. Read those sections before changing that area.** Its dated Start/Continue commands, trial counts, deadlines, failed/pending states and spending limits grant no new execution authority.

| Area | Permanent controls retained from the journal |
|---|---|
| Collection and research | Separate finite collection from case research; collection opens no model/private case/mailbox. Every job is complete only when every admitted item is inspected. Preserve usage/deadlines/failures and reviewed source-policy v5. Source profiles, currentness, exact evidence and canonical identity checks govern reuse. Evidence creation time is not a source date. Unknown dates remain unknown; suffix/scope hints do not qualify suppliers. |
| Access and directory | Resolve native actor/case/record/source rights, source-case access, destination viewers and scope before reads, limits, scoring and publication. Labels grant no authority. Preserve 157 fields/eight contracts, immutable identities, exact decimals, optimistic versions, supporting links, supersession/history and private/public separation. Recheck late output and time-only expiry. |
| Retrieval and scoring | Mandatory index-first checkpoint and bound receipts before planning. Keep disabled/denied/failed distinct from zero; document count is not supplier count. Exact immutable local artifacts, finite jobs, sealed windows, permissions before vectors/caches, fixed candidate/passage/byte limits, original leases/deadlines and known/uncertain reservations remain mandatory. Shadow/applied boundaries, whole-pool fallback and current rights guards survive failure. No query/startup downloads, hidden provider, implicit retry or promotion. |
| Evidence and completion | Preserve exact quotations, native references, requirement keys, all-condition coverage and supplier-only questions. Every material statement needs complete current source review; every substantive correction needs full re-review. Reject malformed/duplicate/unknown/missing records and IDs; no guessed references, imported verdicts, fuzzy repair, hidden truncation or count-based readiness. Native evidence and outcome authority govern Partial/readiness/handoff. |
| Identity, actions and evaluation | Preserve loopback-only local login, private TTY setup/reset, password/session/CSRF/role boundaries, owner-only ERP import/replay proofs and directory/case separation. Keep shared admission/drain, provider-data permission, case measurements, accounting and recovery guards. Buyer authority remains final; no message, purchase, sharing, live acquisition, model/GPU study or deployment follows from a test or old approval. Independent labels, frozen dev/test custody, matched controls, failures, full costs and target evidence remain release gates. |

The journal contains the exact implementation limits, schema/transport successors, cache/lock bounds and original exception scopes. Consult the relevant named section plus current architecture/runbook; this compact summary does not relax them. Historical assessment scores, fixtures, authored labels and software tests are never independent research evidence. Preserve original unknown usage and owner-exit proof; never reset an allowance or reopen uncertain work implicitly.

## Architecture presentation

All new/revised architecture explanations follow `docs/design/architecture-style/STYLE_LOCK.json` and hash-pinned `reference.svg` / `reference.png`; human guide: `docs/design/architecture-style/index.html`.

Use a centered vertical flow, short numbered stages, aligned boxes, readable headings, consistent spacing/connectors and a clear result. Show meaningful branches, actual loops, optional work, failures and current/proposed distinctions. Keep deeper technical detail below the main map. Preserve editable sources and prior editions; inspect rendered glyphs, clipping and connectors.

Use Commercial Centre cream `#f3f0e8`, ivory `#fbf9f4`, navy `#173b57`, burgundy `#742d3e`, charcoal/muted text, fine grey rules and restrained gold. System sans-serif, small monospace metadata, tight corners and flat surfaces. No sample branding, implied concurrency, unrelated redraw, theme or runtime authority follows from this style lock. Native About → Five agents and Settings share the current guide; the standalone predecessor is History.

## Synchronization and checks

After an approved behavior change, synchronize affected architecture/status/runbook, Settings and affected native research/team guide views. Preserve unrelated views, saved choices and locked bytes. Change proposal projections only after separately approved canonical proposal revision. The separately authorized 24 October navigation repair restores read-only document/PDF links and same-origin course-map access; it grants no export regeneration, service restart or live-action authority.

Run focused changed tests plus applicable repository checks:

```bash
cd backend && uv run pytest
cd ../web && npm run check && npm test && npm run build
```

Passing checks establish software behavior only, not production readiness, research results, live supplier authority or faculty approval.
