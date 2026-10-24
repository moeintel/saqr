# Saqr architecture

Current account · 23 October 2026. Proposal: [Master v2.6](reference/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md). Implementation evidence: [current status](implementation-status.md). This describes existing behavior and explicitly marks planned work.

## One case, five roles, buyer authority

1. **Understand the request.** The buyer confirms the purchasing need, requirements, limits and authority. Saqr saves their versions in one case.
2. **Find and check evidence.** Research searches permitted saved, private-directory and public sources. Private source text stays local. Public collection, when separately admitted, is finite and accounted for.
3. **Qualify and request missing terms.** Current evidence supports each condition or leaves it unknown. Controlled drafts and sandbox messages ask for missing supplier facts; live correspondence is not currently enabled.
4. **Compare supported offers.** Deterministic code checks mandatory conditions before price/preferences and produces a supported or explicitly incomplete decision package. Changed requirements, sources or rights invalidate dependent results.
5. **Return control to the buyer.** The buyer decides. The workflow records what happened, unresolved work and any safe recovery. It cannot award, sign, pay or purchase on the buyer's behalf.

Evidence gaps return to research or controlled questions. Buyer ambiguity returns to the buyer. A changed source or authority stops affected work. Recovery rechecks current state; it does not replay uncertain effects blindly.

## Execution ownership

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

The five roles are logical responsibilities, not five independently deployed model servers. Current workers do not prove simultaneous five-agent execution. The checked-in Compose file starts the API and case worker only; complete target-host research supervision remains planned.

## Source and privacy boundary

Native actor, case, record, source and current-viewer permissions are checked before bounded retrieval or scoring. Search similarity cannot establish service area, capability, availability or qualification. Unknown dates stay unknown; historical records remain inspectable and do not become fresh because they were indexed again.

The local trial uses saved-case, directory and public pools, local hybrid retrieval and TinyBERT under explicit recorded-data approval. Checked-in examples remain BM25/off. In Market Research, private records and their derived names, notes and histories stay local; only the typed request and permitted public passages enter the external model. This is a Research-specific boundary. Generic AI writing and specialist chat can construct broader case context. There is no established shared code check of which data each model provider may receive. Being allowed to open a case does not itself approve sending its contents to a provider. Follow Master §10: use only permitted constructed or appropriately redacted inputs until the data owner approves the data, use and receiving provider. No hosted vector service, new model download or training is implied.

Drafts use the declared strict records-v2 wire. Reviews use exact short aliases mapped back to native identifiers. Model Service validates complete canonical contracts; native evidence checks determine support and completion. The model does not grant access, authorize spending, invent missing facts or choose native readiness. These protocol details belong in the current implementation code and its [exact review](reviews/2026-10-23-draft-records/index.html), not repeated trial narratives in every guide.

## Actions, accounting and failure

Actions and model calls retain original identity, version, allowance, deadline and known/uncertain usage. Proven-unsent work is distinct from an unknown remote outcome. No automatic allowance reset or blind retry is permitted. Outbox reconciliation precedes another send. A process health response is not a readiness guarantee or remote cancellation proof.

## What the current evidence proves

The last Saved-only test completed review of 26/26 material statements and returned Partial: two public proposals, two local leads and no available handover. Existing offline tests cover commercial gates, versions, access, recovery and sandbox behavior. Neither result establishes independent sourcing quality, five suitable suppliers, a live complete buyer journey or production availability.

## Planned additions to this architecture

The [audited course plan](reviews/2026-10-23-course-plan-self-audit/plan.html) keeps existing interfaces and adds specific missing behavior: language/source acceptance checks and independent data; joined full-case timing/cost; shared admission limits; readiness and drain; versioned target-host restore/recovery; runnable matched experimental arms; independent retrieval evaluation; and a separately bounded two-GPU class comparison. A plan or proposal is not implementation permission for every future slice.

Do not add a new role, router, service, ledger or framework unless a reviewed requirement cannot be met in the existing owner. Learned ACC and model tuning remain later work. Live supplier communication and wider deployment have separate gates.

## Preserved detail

The [previous architecture source](archive/2026-10-23-before-whole-system-cleanup/docs/architecture.md) is preserved exactly. Its dated trials and superseded limits are history. The [governance records](governance/implementation/) retain the original approvals, failures and native evidence. All new diagrams follow the [locked presentation style](design/architecture-style/index.html).
