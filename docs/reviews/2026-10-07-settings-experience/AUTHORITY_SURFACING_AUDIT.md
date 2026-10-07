# Saqr UI authority and academic surfacing audit

**Status:** Read-only analysis, 7 October 2026. This supersedes the earlier Settings/Technical studio sketch as the basis for deciding what to build. It approves and changes no product behavior, proposal, assessment or export.
**Code baseline:** `b556242` in the active Saqr repository.
**Authorities checked:** [Master Proposal v1.1](../../reference/SAQR_MASTER_PROPOSAL_V1_1_2026-10-06.md), [implementation status](../../implementation-status.md), [assessment boundaries](../../assessment-boundaries.md), [architecture](../../architecture.md), [runbook](../../runbook.md), [API](../../../backend/src/saqr/api/app.py), [case schema](../../../backend/src/saqr/contracts/schemas.py), [buyer UI](../../../web/src/cases/workspace.js), [new request form](../../../web/src/requests/form.js), and the evaluation manifests.

## The fundamental test

An authority-bearing UI must answer **who can decide, what exactly is permitted, when the permission is valid, what action the system took, which evidence supported it, and how to stop or correct it**. A control is real only if a server-side rule enforces it and the record survives a restart. A displayed setting that lacks enforcement or provenance gives false confidence.

This leads to three distinct surfaces, not two generic Settings pages:

1. **Buyer case authority:** business scope and permitted sourcing actions for one case; current state, exceptions and final human decision.
2. **Operator and data stewardship:** delivery/recovery, access and data-use decisions, model/provider status and release gates. Privileged actions require server-enforced identity and roles before multi-user or live deployment.
3. **Research and professor evidence:** the same case and system shown with methods, versions, baselines, results and limitations. Viewing an experiment is different from changing a frozen protocol or approving a release.

Personal display choices belong in ordinary Settings. Case mandate, evidence permissions, recovery and experiment protocols do not.

## Role and authority map

| Human role in the approved proposal | Decision it owns | Current UI/API truth | What the interface must eventually make explicit |
|---|---|---|---|
| Buyer | Request scope, mandatory criteria, routine communication mandate, exceptions and commercial decision. | Requirement review/correction, reply review, sandbox message and stop are visible. The new-case payload omits `mandate` and `completion`, so API defaults are saved without a buyer-facing mandate review. No durable buyer award/decline/override outcome endpoint was found. | Review and version the mandate **before Continue sourcing**: allowed actions, named recipients, follow-up/negotiation bounds and completion criteria. Show the effective rule beside each proposed action; record final buyer outcome separately from Saqr's recommendation. |
| Operator | Pause incidents, reconcile uncertain actions, recover state, monitor failures. | Outbox/recovery and case activity exist. The worker runs recovery; `POST /api/recovery/run` is callable without an identity layer. No operator queue or protected console exists. | Exception queue with intent/provider IDs, status, reason, exact allowed next step and audit. A protected pause/reconcile/resume path is needed before a live operator console. |
| Data owner | Case/source access, reuse permission, retention/deletion and training permission. | Evidence stores `confidentiality` and reuse filters permit only `reusable` claims. The browser evidence form omits that field, so its new claims use the `case` default. No data-owner identity, retention or training-consent workflow exists. | Source permission and confidentiality decision at capture; visible reuse/recheck trail; later retention/deletion/training decisions with server enforcement. Never infer training permission from ordinary case access. |
| Release owner | Promote a tested environment/model and retain rollback. | Local runbook and version records exist; no authenticated release service or UI. | Read-only release evidence first; a protected promotion record only when deployment environments, tests and roles exist. |
| Researcher/professor | Inspect method, evidence, reproducibility and limitations; faculty govern assessment acceptance. | Methods/results are files, largely outside the buyer UI. Fixture results exist; authentic held-out controller and reuse studies have not run. | A research evidence view that names source, version, dataset type, split, status, metric definition, failures and exact missing gate. It must never imply faculty approval or that the professor can change buyer authority. |

## Capability-to-UI inventory

| Capability and current technical truth | Surface now | What is missing for full authority / academic inspection |
|---|---|---|
| **Intake and case versioning.** The model or deterministic fallback proposes an editable brief; the buyer confirms before case creation. Requirements and corrections are versioned. | Strong buyer path in new request and Case desk. | Effective mandate and completion criteria are not part of intake review; changes to them have no dedicated versioned UI/API path. `MandateInput` defaults to six actions, two follow-ups, two negotiation rounds, empty recipient list and `operating_budget="0"`. The budget field is stored but no enforcement use was found. Do not present it as a working budget switch. |
| **Scope and sources.** One category, UAE, English and one sandbox mailbox are the declared first implementation. Search defaults to `DisabledSearchAdapter`; replay is a fixture. | Category/jurisdiction can be edited in intake; regional scenario is labelled illustrative. | Entering another jurisdiction is not evidence of validated sourcing there. Show supported environment, permitted sources and a clear `not configured` state; do not put a cosmetic live-search toggle in Settings. |
| **Five roles and durable run.** Logical roles participate in one saved case; they are not five separate servers/models or a high-throughput fleet. | Recorded workflow stages and direct link from Case desk. | Show exact role handoff, input version, output/action, waiting reason and failure. Avoid simulated “agents working” when the run has no saved step. |
| **Evidence and supplier knowledge.** Claims retain original passage, status, version, validity and access label. Reuse is candidate-only and rechecked. | Evidence register/source inspector; permitted knowledge under Evidence. | Browser cannot choose access/reuse label or record data-owner permission. Cross-case knowledge has no global governance view; authentic chronological benefit is untested. |
| **Supplier communication.** RFQs, clarification and bounded follow-ups use durable outbox and per-supplier thread. Current mailbox writes files only. | Supplier thread, manual sandbox message, reply/quote review. | Before any live send, the buyer needs explicit recipient and mandate review, while the operator needs uncertain-send reconciliation. The empty `allowed_recipients` default does not restrict a recipient by name in `validate_action`; it is safe only within the current sandbox boundary. |
| **ACC.** Context builder, assessor, seven bounded responses and intervention records exist. ACC cannot execute or authorize a purchase. | Case desk link and intervention disclosure. | A diagnostic view should connect defect → evidence/version → selected response → recheck → outcome and call/cost. Four-arm superiority is protocol only, so no performance score should appear as achieved. |
| **Comparison and commercial decision.** Mandatory gates, unknowns, revisions, stale package detection and buyer-authority warning exist. | Strong Decision tab and source links. | Record a distinct human decision/hold/override with reason and version if the product needs an auditable final outcome. Do not relabel a generated recommendation as an award. |
| **Model and cost.** Replaceable Model Service, provider/prompt versions, latency, token units, cost and errors are recorded per call. Runtime model may be unavailable; K2 is a preferred candidate. | Health footer and draft attribution/details. | No consolidated case/system model-call ledger or cost explanation. Data should be read-only and distinguish recorded cost, unavailable cost and estimated cost; no provider credential editor in the browser. |
| **Operations.** Actions, audit log, case run, outbox, duplicate handling and recovery exist; local replay tested 25 cases. | Case activity summary; runbook in files. | No operator exception queue, central monitoring, live supplier wait/availability data, protected recovery action or deployment release gate. Local replay metrics must not be shown as production throughput. |
| **Academic evaluation.** NLP fixture runner and system replay have actual saved outputs; ACC four-arm and chronological reuse studies have protocols only. Separate Fall contributions and later capstone are defined. | Repository documents, no integrated research view. | Show study questions, baseline fairness, dataset provenance/split, result files and failures, plus `fixture / authentic / planned` labels. K2 SFT/DPO and any trained model remain later capstone work, not hidden admin features. |

## Cross-cutting blocker: “admin” is not a role yet

The API defines no login, principal, role or case-access dependency. The current local single-user service has many write routes and an unauthenticated recovery route. Its existing case response includes full supplier messages and evidence, so hiding fields in a professor browser page would not protect them. A professor-facing view needs a permitted, redacted server projection or explicitly shareable replay data. Hiding operator buttons in the browser would not enforce authority. A real admin control surface needs server-side identity, case permissions, protected mutations, access audit, secret separation and environment boundaries first. The controlled proposal explicitly names buyer, data owner, operator and release owner as different humans before a pilot.

## Academic evidence contract for every technical screen

Every claim should display six pieces of context:

1. **Claim and status:** implemented local behavior, measured fixture/replay result, planned protocol, or blocked dependency.
2. **Source:** case/source IDs, code or result artifact, with exact version/hash where possible.
3. **Method:** input population, baseline, held constants, metric definition and run command.
4. **Limit:** what the result does not establish (for example, supplier wait, live price savings, ACC advantage or generalization).
5. **Independence:** Applied NLP, AI in Production and later individual capstone contribution/attribution kept distinct; faculty requirements and project research choices separately labelled.
6. **Reproducibility and access:** permitted shareable inputs and redactions, frozen splits/protocols, execution environment and failures retained.

The UI should display negative findings such as the current lexical retrieval beating the concept proxy on fixtures. Editable study controls must not silently rewrite a frozen protocol or overwrite a result. A professor walkthrough should move from one authentic case **if permission exists**, otherwise an explicitly labelled development replay, to the source trace, system failure/recovery and the exact evaluation artifact.

## Recommended order for design work (no implementation authorization)

1. **Define the authority contract before navigation.** Draw the lifecycle and who may create, change, stop or review each object. Resolve mandate defaults, recipient semantics, completion thresholds, data-use labels and final buyer outcome. This is the smallest route to real UI authority.
2. **Surface case truth in the buyer path.** A case-level Authority sheet plus clear action-specific permission and current evidence/version. Keep the existing four case views; decide placement after the contract is agreed. Show `unknown`, `not configured` and `sandbox` states plainly.
3. **Build the evidence ledger for academic review.** Link one case trace to methods, fixed baselines, result artifacts and limitations. It may be read-only now; avoid invented live metrics or an experiment switchboard.
4. **Design protected operations as a separate phase.** Inventory outbox/uncertain sends, recovery, model calls and release evidence, then add server-enforced roles before giving a UI power to reconcile, retry, change source access or promote a release.
5. **Only then finalize personal Settings and navigation.** Appearance, motion and assistant presentation already exist. Their page layout is secondary to the authority and evidence model.

## Decisions still open

- Should the first Saqr use be strictly single-user local until a real identity layer exists, or is multi-user access now a requirement? This changes the design of every admin control.
- Who may grant source reuse and who may view quotation passages in a professor demonstration? The current code has an access label but no human data-owner workflow.
- Is recording the buyer's final hold/selection/override inside Saqr required for the first implementation? The current product stops at a decision-ready recommendation.
- Which authentic, shareable case can anchor the academic walkthrough? Without permission, the UI must use labelled replay and state that applied validation remains pending.

These are scope decisions, not missing UI copy. `AGENTS.md` requires a bounded before/after approval before any resulting product change.
