# Saqr Master Proposal

**Autonomous Sourcing Intelligence**

Formal research title: Autonomous Supply Market Research and Commercial Sourcing.

**Reference version:** 2.7 · 24 October 2026.

**Reference control:** Active Master approved by Abu Jafar; v2.6 and all earlier references retain their original source, reader and lock bytes. This successor synchronizes dated facts and current records without changing the research questions, study counts, targets, budgets or release gates.

**Adoption status:** Product reference approved by Abu Jafar. Faculty approval, empirical outcomes and live release are separate. Local hybrid retrieval and TinyBERT reranking are implemented and enabled for the separately approved local trial; independent quality promotion remains pending.

**Record cutoff:** 24 October 2026. Use the [course map](/course-map.html) for the 98-topic reading path, the existing [30-slice plan](/docs/reviews/2026-10-23-course-plan-self-audit/plan.html) for approved work, and its [latest execution record](/docs/reviews/2026-10-24-course-runtime-completion/index.html) plus [implementation status](/docs/implementation-status.md) for progress. The map retains its explicitly dated 23 October four-part percentages; they are not a live completion measure. Current authenticated native records and the latest bounded approval govern operation.

## 1. Product overview and scope

Saqr helps procurement buyers take a purchasing need through supplier research, qualification, correspondence and commercial comparison. Five specialist agents share one saved case, its evidence and the buyer’s instructions.

The buyer can delegate the case or start with a particular task, such as researching a market or analysing an existing offer. Saqr returns a supported shortlist, comparable quotations, checked calculations and a recommendation. Where the evidence or terms remain incomplete, it explains what is missing. Routine supplier exchanges run within the buyer’s mandate; the buyer decides material requirement changes, exceptions and commercial commitments.

**Author and proposed project lead:** Mohammad Abu Jafar, CPA, CFE. The author leads the design, implementation, domain rubric and evaluation. Buyer and data-owner participation, independent review, collaborators, resources and academic supervision remain to be confirmed. Assessment rules govern reused work and AI assistance.

The product serves procurement buyers across the fourteen purchasing categories listed in Technical note A. Category guidance helps identify questions and sources; combined purchases keep one case with explicit conditions for each part. It does not grant access or change requirements.

The first implementation category is Marketing & Media. The semester replay and target-host rehearsal cover **event photography in Abu Dhabi, English documents and one bounded purchase specification per case**. The initial endpoint is quotation readiness and a buyer decision package. Live Outlook correspondence and buyer-approved award/rejection notices are later stages. Autonomous award, signing, purchasing, payment, broad ERP integration and unrestricted negotiation are outside that endpoint. The separately approved Saved-only Dubai research pilot and the adopted Applied NLP Dubai retrieval benchmark do not change the Abu Dhabi/English Production replay scope. They retain their own permissions, protocols and evidence boundaries.

Development has three stages: build the sourcing service; test useful reuse of dated supplier/pricing knowledge; then investigate separately resourced K2 specialization. Stored cases do not train a model automatically. Each stage needs its own outcome, quality and cost evidence.

## 2. Problem Definition

A buyer must keep requirements, supplier evidence, correspondence and offer terms consistent as a sourcing case develops. Repeated follow-up and reconciliation may consume time or leave a decision based on incomplete or outdated information. The size of that problem for Saqr’s intended buyers has not yet been measured.

Deloitte’s 2025 survey of more than 250 chief procurement officers across 40 countries identifies siloed working (57%) and organizational or technology capability for execution (40%) as barriers to value delivery. This supports a broader coordination problem, but does not measure Saqr users’ workload. [[1]](https://www.deloitte.com/us/en/about/press-room/2025-chief-procurement-officer-survey.html)

Existing products already automate substantial parts of sourcing:

| Product | Documented capability | Meaning for Saqr |
| --- | --- | --- |
| SAP Ariba Sourcing Assistant | Buyer-intent understanding, supplier discovery, event creation, bid analysis, policy-based counteroffers and award recommendations through specialist agents. [[2]](https://www.sap.com/use-cases/joule-assistant/sourcing-assistant) | Considerable overlap. These capabilities cannot be presented as missing from SAP. |
| Keelvar Autonomous Sourcing | Intake, supplier selection, event creation, bidding and award under buyer-defined rules. [[3]](https://www.keelvar.com/sourcing-automation) | Delegated sourcing is already a commercial approach. |

Saqr’s value proposition is to let a buyer **delegate a case, enter through any specialist and inspect the basis of the decision**. All three depend on keeping current requirements, evidence, offer versions and authority together. They are properties to test, not proven advantages over existing products.

**Hypothetical example:** A university needs a photography company for its annual commencement. Suppliers submit quotations with different coverage hours, deliverables and extra charges. The buyer must clarify missing terms, track revised offers and compare them against the same requirements.

The buyer baseline will use three permitted completed cases from the twelve development episodes and walkthroughs with two buyers. It will record their actual tools and available functions, manual handoffs, active time, corrections and remaining difficulties. The paired comparison and observation rules are in §9.

The baseline must distinguish gaps in access, configuration, integration or process from missing functionality. A buyer not using a feature does not show that the product lacks it. If no material difficulty is found, the value hypothesis must change. If authentic access is unavailable, the study can report engineering results from constructed/replayed cases, but buyer benefit remains unestablished. A direct SAP trial would require comparable access, tasks, configuration and separate resources; it is not part of this protocol. No cheaper, faster or more accurate claim is made for Saqr.

**Problem statement:** determine the effort and decision risk involved in keeping sourcing information consistent in the intended buyers’ current workflow, then test whether Saqr reduces that effort at acceptable quality and total cost.

## 3. Objectives and research questions

**AI in Production question:** Can Saqr’s five-agent service maintain correct results, buyer authority and acceptable latency, throughput and total cost as workload rises, supplier replies are delayed, requirements change and processes fail?

For this course, I will deploy and evaluate the workflow with persistent case storage, a background worker and one hosted language model. The objectives are to:

- Complete supported sourcing tasks and preserve mandatory conditions; assess buyer effort and corrections in the permitted usability subset.
- Measure model-output errors, latency, token use and cost under declared arrival loads.
- Test recovery from delayed/duplicate events, changed requirements, interruptions and uncertain sends.
- Compare selective context control with strong alternatives, counting assessment and repair costs.
- Deliver a reproducible deployment, monitoring records and a tested backup/rollback procedure.

The semester deliverable is a desktop service supporting delegated cases and direct specialist tasks, with visible evidence, outputs and buyer controls. Supplier exchanges use replayed messages and a sandbox: routine confirmed exchanges follow the mandate automatically, while material uncertainty and authority exceptions are held for review. The current raw-reply-review path is also tested as existing behavior. Live Outlook integration, its complete communication dashboard and decision notices remain later product stages.

The main course result is the measured deployment and operation of this service. ACC is one experiment within it. Later K2 training, broader category validation and retrieval promotion are separate work.

The planned two-GPU class exercise in §6 will test model serving, request batching and memory handling before any corresponding product-hosting decision. Its runs and resources remain separate from the 240-run controller study.

| Academic work | Contribution |
| --- | --- |
| AI in Production · concurrent Fall assessment | Serving, orchestration, persistence, monitoring, security, release/recovery and full operating cost. |
| Applied NLP · concurrent Fall assessment | Retrieval, grounded extraction, quotation-condition interpretation, labels and language error analysis. |
| Later individual capstone | Fresh integrated evaluation, reusable knowledge and separately resourced K2 SFT/DPO specialization, with inherited work attributed. |

**ACC question:** Under the same model, tools, information access and total operating budget, can an Adaptive Context Controller reduce incorrect agent actions caused by outdated, conflicting or unrelated context and improve usable sourcing outcomes compared with strong state-management and retrieval baselines?

**Later specialization question:** Does preference-based adaptation of K2 improve evidence-grounded sourcing decisions beyond supervised fine-tuning, particularly when supplier terms are conditional, revised, conflicting, or incomplete?

The controller study fixes the model. The later model study fixes the controller, assessment, tools and evidence access. Chronological knowledge reuse is a third comparison. Their effects must be reported separately. Structured events and a fixed language component allow independent runtime tests; real model calls are needed for model quality, latency and cost.

The working study titles remain *Adaptive Executive Control for LLM Agents Under Context Interference* and *Preference-Adapted K2 for Evidence-Grounded Autonomous Sourcing*. A quotation revision counts as interference only if it misdirects an action; sourcing results do not establish effectiveness across all agents.

The thirteen-section format, serving depth, sandbox boundary, attribution and dates need faculty agreement. The discussion guide is retained in Technical note F.

## 4. Five agents and buyer control

Procurement buyers and sourcing specialists are the primary users. Operators run the service, reviewers assess evidence/results, and data owners permit use. Suppliers participate through approved correspondence without access to competing offers or internal case records.

| Agent | Designed work | What the buyer sees | What the buyer controls |
| --- | --- | --- | --- |
| Sourcing Brief Agent | Interpret the need and documents; separate must-haves, preferences and unknowns; ask focused questions; prepare and revise the brief. | Original information, proposed requirements, gaps, questions and version changes. | Confirm/edit specifications, quantities, dates and priorities; answer questions; approve scope and mandate changes. |
| Market Research Agent | Review permitted internal/public material; adapt the investigation; retain supplier identity, dated claim evidence, gaps and questions; prepare handoffs. | Candidates and inclusion reasons, sources/passages/dates, coverage, progress, allowance used and next steps. | Set goal, area, depth and allowance; clarify constraints; pause, resume or stop; select findings/candidates for further work. |
| Qualification Agent | Check each mandatory condition; explain pass, fail or unknown; seek missing, conflicting or stale proof and reassess revisions. | Results, supporting evidence, reasons, unresolved checks and changes. | Confirm or explicitly amend conditions, supply/review evidence and request investigation or clarification. The agent cannot waive a condition. |
| Outreach & Negotiation Agent | Send RFQs; monitor replies/attachments; answer confirmed questions; clarify, follow up and negotiate within limits; retain threads and offer revisions. A later extension communicates the buyer-approved final notice. | Conversations, attachments, delivery/waiting state, offers/counteroffers, rounds, next actions, exceptions and uncertain sends. | Set contacts, actions, concessions, deadlines and limits; inspect, pause or stop; resolve exceptions; decide acceptance/award/rejection and approve the exact final notice. |
| Commercial Intelligence Agent | Extract source-linked scope, prices and conditions; check arithmetic, fees, discounts, tax and overlapping charges; compare supported historical prices and declared lifecycle costs; rank eligible offers. | Breakdowns, sources, calculations, exclusions, unknown costs, trade-offs and reasons to approve, negotiate, hold or reject. | Set cost scope, criteria and weights; review/correct interpretations; request clarification or negotiation; make the purchasing decision. |

Every role uses the same case, evidence, Model Service and current requirement/authority versions. A buyer can start from a brief, shortlist, correspondence or offer and continue the relevant work without running all stages. In direct offer analysis, the model structures the source material and code checks quantities, durations, rates and conditions.

The designed communication dashboard covers Saqr-managed threads across cases: replies, overdue work, sync health, current/earlier offers, negotiation limits, next actions and decisions needing attention. The buyer can inspect evidence, amend the mandate and pause or stop work. Routine exchanges need no per-message approval. Unsupported material facts, out-of-limit concessions and commitments return to the buyer.

Award/rejection communication is a separate extension beyond quotation readiness. After the buyer decides, Outreach sends only the approved recipients, wording and attachments, revalidates current approval and records delivery. It does not accept an offer, sign, purchase or pay.

### Worked sourcing method

To demonstrate the method, extend the hypothetical example to a **constructed** request for two photographers for five hours each in Abu Dhabi. These details remain within the event-photography study scope.

1. Brief confirms staffing, hours, location, dates and mandate; missing deliverables stay open for the buyer.
2. Research saves candidate identity, dated passages, apparent fit, coverage gaps and supplier questions. Finding a supplier does not qualify it.
3. Qualification compares current evidence with the must-haves. A mock four-hour offer fails the five-hour requirement; unsupported availability stays unknown.
4. Outreach requests revised coverage and a clear travel charge, follows up and negotiates within the mandate. It saves the intent, checks current evidence/versions/recipients/limits and reconciles uncertain sends before retrying.
5. Commercial Intelligence checks supported revised quantities, rates, extras and stated tax, reassesses eligibility and ranks according to buyer criteria. It returns a recommendation or an explained incomplete outcome.

Each step saves its inputs, interpretation and sources, proposed action, assessment/ACC response, execution check, outcome and cost. Partial terms cannot silently become a complete quotation. The scored example is in §9.

### Historical role implementation snapshot · 19 October 2026

Controlled sandbox RFQs, clarifications, follow-ups and revised-offer requests have durable intents, authority checks and uncertain-send reconciliation. Ordinary specialist chat is advisory; reviewed tools change state. Raw supplier replies need review before their claims or terms drive progression. The buyer workspace exists. Outlook connection, inbox monitoring, automatic reply/attachment interpretation, the complete counteroffer loop, live dashboard and notice controls remain implementation work.

Research first checks saved case material, the private directory and permitted public index. Gaps go to the buyer, supplier or a separately authorized finite collection job as appropriate. Research readiness requires current evidence and a complete final review; collection mechanics and evidence rules are retained in Technical note A.

**Current implementation · 24 October:** source-linked brief, offer and saved-message contracts, current-source buyer summaries and the existing sandbox paths are locally checked. The Saved-only research trial completed current review and returned Partial (§9). Independent all-five-role quality, live Outlook monitoring, automatic live replies/attachments, complete negotiation and final notices remain unproven or later work. The [current capability record](/docs/implementation-status.md) distinguishes delivered software from those gates.

## 5. System responsibilities and agent harness

Language models interpret requests, source passages and conditional replies, and propose structured findings or actions. Code calculates totals, checks mandatory conditions and versions, and enforces permission and authority. The shared runtime carries the work through handoffs, waiting and recovery.

| Layer | Responsibility | What the course evaluates |
| --- | --- | --- |
| Application-facing / northbound | Buyer views, specialist entry, evidence, current outputs and decisions. | Correct role outputs, usable packages, task continuity, buyer controls and an inspectable decision basis; buyer effort in the usability subset. |
| Shared harness / orchestration | Role context/tools, typed contracts, persistent handoffs, assessment/ACC, budgets, execution checks and recovery. | Unsupported actions, faults, unnecessary interventions, queue delay and cost per package. |
| Model-facing / southbound | One endpoint through AccountedModelService, with bounded calls, reserved attempts and durable usage records. | Output validity, latency, errors, known/unknown consumption and recovery without duplicate dispatch. |

The five agents are software roles sharing this harness, not separate serving models or servers. Each receives permitted context and role tools. Handoffs retain the case, requirement and authority versions, evidence references, unresolved conditions and usage. Research also has its own saved investigation and allowance. Brief changes require buyer confirmation; qualification gates precede preference scoring; Outreach checks supplier-specific recipients and negotiation limits; Commercial Intelligence uses supported figures and buyer-defined criteria. These controls also apply to direct specialist work.

**ACC sequence:** construct context → assess it → continue, retrieve/re-ground, reconstruct context, revise the action, clarify, escalate or stop → workflow validation. The initial controller uses transparent rules and requires no hidden model reasoning. ACC is separate from NLP, inference and execution; it cannot grant authority or supply a missing fact. The existing explicit harness is retained because it exposes the boundaries being tested.

The planned class exercise in §6 adds responsibility for selecting, pinning and validating model-serving software, checking the Model Service interface, controlling running time and measuring useful capacity and full cost. A managed endpoint remains a conditional hosting alternative. The service comparison and its course suitability need faculty agreement. Running a GPU process on Saqr’s CPU host, custom kernels and multi-model routing remain outside the initial product scope. Technical note B retains the eight responsibility boundaries and detailed record contracts.

## 6. Deployment and operating ownership

The target Docker Compose arrangement uses the FastAPI application and case worker from one pinned application image on one CPU host. Common-image profiles are prepared; the actual image build and target-host validation remain pending. They share SQLite case records, documents, sandbox-mail records and usage receipts. FTS5/BM25 supplies passage search. The worker resumes due eligible work and coordinates handoffs, waiting and retries; the Model Service calls an external inference endpoint.

Collection runs separately in finite `collection` mode before case/model/mail runtime construction. Optional common-image Compose profiles for research, collection and retrieval are prepared. Actual target-host deployment and rehearsal remain pending. The finite `retrieval` mode remains separate, opens no case/model/mailbox and creates no recurring work. The development launcher starts only the API and ordinary case worker; separately supervised modes require explicit operating review. Checked-in examples retain BM25 with reranking off; the separately approved local trial uses hybrid retrieval and applied TinyBERT as described in §7.

| Stage | Arrangement | Advance when |
| --- | --- | --- |
| Development / replay | Loopback-only API/worker, offline source loaders, fixtures and sandbox mail; collection invoked separately. | Role outputs, buyer controls, direct-task continuity, handoffs, authority, evidence review, recovery and accounting pass. |
| Target rehearsal / shadow | Same image on an isolated CPU host; collection wired separately; OIDC/HTTPS before shared access; permitted inputs and no external sends. | Model/load behavior, isolated backup restoration, process-owner recovery and accounting-preserving rollback are measured. |
| Bounded pilot | One approved purchase scope, jurisdiction, mailbox and primary language; named users/recipients, limits and stop conditions. | Independent labels, source permissions, live-mail validation, named owners and explicit release are in place. |

The CPU candidate remains a **DigitalOcean Basic Regular Linux Droplet: 2 vCPU, 4 GiB RAM and 80 GiB SSD**, with daily disk backups. The current university IFM K2 API is the local reference connection, configured as `IFM/K2-Horizon-375B-A23B`. The 24 October authenticated model listing established reachability only; it did not establish the exact served revision or a new inference result. The earlier **IFM/K2-Horizon-7B on one Hugging Face Inference Endpoint using one AWS A10G 24 GB instance** remains an unvalidated alternative in the dated §11 cost scenario. It uses token-authenticated HTTPS over the public network; private-link access is not assumed. The class results and the existing acceptance gates must justify any hosting change.

The target CPU host and managed endpoint remain unvalidated; a class setup must also pass the relevant acceptance checks. Before accepting them, confirm availability/quota, processing regions, memory/context fit, output format across the five roles, timeouts/accounting, quality, latency, CPU/RAM, storage growth, queue contention, recovery and full cost. Optional encoder work also has to fit the CPU host. Pin the model revision/licence, serving image and response/reasoning configuration. The model-card serving recipe and custom-container support do not prove that their combination works for Saqr.

At Stage 1, record the host, application image, protected storage/backup arrangement, OIDC/TLS route, exact endpoint/configuration, regions, prices and accepted provider terms. If a gate fails, hold the study and obtain a reviewed candidate/resource revision; do not silently change provider, model size or quantization. No account, endpoint or deployment is created by this proposal. Interface and recovery details are in Technical note C.

### Planned class serving comparison

Abu Jafar and Prof. Manzoor plan to test Saqr on two A100 GPUs with 80 GB memory each, confirmed by Abu Jafar for planning. Actual machine access, the connection between GPUs, model/revision, serving engine, schedule and finite experiment allowance remain open. Confirm these with Prof. Manzoor before freezing the comparison. No GPU execution or performance result is established. Keep one replaceable runtime model behind Model Service and use permitted development tasks; class access does not authorize confidential processing.

| Class check | What to compare and record | Product decision |
| --- | --- | --- |
| Serving baseline | Connect one supported model through Model Service. Record exact model/engine versions, document fit, source-linked answer checks, cold/warm waiting, failures, memory and useful completions. | Keep the current API as the reference until a validated alternative justifies a change. |
| Continuous batching | Compare the engine’s supported request-grouping settings on the same mixture of short and long tasks. Record individual waits, correct completions and memory failures. | Adopt a measured useful setting only if quality, response and resource limits still pass; build no custom scheduler. |
| PagedAttention and working memory | Check what the selected engine actually supports, then compare supported memory settings under long inputs and overlapping requests. Retain configurations that cannot run. If the memory mechanism cannot be varied independently, do not claim an isolated PagedAttention effect. | Use the engine’s supported mechanism only after the memory and workload checks; build no custom memory allocator. |
| Use of the second GPU | If a complete model fits on each GPU, compare separate copies; if it needs a supported split, measure that arrangement and its transfer cost. Otherwise report the limitation. | Two available GPUs do not establish a need for multi-GPU production hosting. |

Keep task inputs, quality checks and model identity matched where feasible. A changed model, precision or engine is a changed configuration, so its results cannot be attributed solely to the second GPU. Freeze the class run count, time and full-cost allowance separately; do not add runs to the main controller comparison or use held-out labels for tuning. Production adoption still needs measured benefit, accepted processing terms, a feasible cost forecast and a recorded release decision.

Deeper transformer work and a new prefix-caching experiment remain deferred under Abu Jafar’s saved Later choices. Existing input limits, source checks and required class assignments remain in force.

| Owner | Responsibility |
| --- | --- |
| Abu Jafar · proposed Operator and Release Owner | Build and operate the service; monitor roles, usage, handoffs and exceptions; contain/reconcile incidents; own measured release and rollback. |
| Authorized buyer · to be named | Confirm requirements and mandates; set research/communication limits, contacts, criteria and cost scope; inspect, pause/stop and decide exceptions/commitments; approve exact final notices. |
| Data-owner representative · to be named | Permit case access, reuse, external processing, retention/deletion and evaluation/training use. |
| Independent domain reviewer · to be confirmed | Review rubrics, evidence support, disagreements and final outcomes. |

These participants must accept their roles. Until permissions and operating decisions are in place, use permitted constructed/redacted inputs and keep confidential dispatch, live acquisition and external correspondence disabled. SQLite’s polling queue is the starting design; scaling changes follow measured load and separate review.

### Before shared use

Retain the existing per-case budgets and saved worker queue. Shared native admission is implemented for model requests and finite collection/cache batches: the current conservative local policy permits one active item per account, two shared and ten pending per account, with a rolling 24-hour work allowance. Capacity and case-money reservations retain their separate accounting and current rights/source/configuration guards. These values are engineering choices, not measured capacity or spending authority.

Before a shared pilot, confirm genuine team membership, owners, per-buyer/team spend and a measured service limit. Start with the oldest eligible due work within the reviewed limits and keep long jobs bounded. Freeze ordering and limits in the release manifest and test permitted users with short and long jobs. Team membership and fairness validation remain gates; FIFO alone is not a starvation guarantee. No cluster scheduler or GPU-sharing service is required.

Treat readiness separately from a running process. Authenticated local readiness, durable deployment drain, bounded shutdown and prior-owner checks are implemented. Local readiness checks store, identity, configuration, ownership, accounting and admission without probing the provider; remote readiness stays unknown. During shutdown or update, close new dispatch across every applicable writer, save pending work, settle or retain uncertain in-flight usage and verify that the previous owner exited. A local Stop does not prove remote cancellation or remove a charge. Target-host load, readiness and recovery acceptance remain pending.

The separately approved 24 October local upgrade verified coordinated backup/restore, migrated the stopped instance to `030_runtime_controls`, activated operating configuration 11 and restarted API, research and retrieval services. Local dispatch resumed under explicit approval. Collection and case-delivery workers stayed stopped; live collection, supplier messages and purchases remain disabled. This is a dated local result, not target-host deployment or authority for another action. [Sanitized instance record](/docs/governance/implementation/summary-guide-publication-2026-10-24/LOCAL_INSTANCE_STATUS.json).

For later Outlook integration, reuse the case worker to synchronize permitted threads, save inbound events, wake Outreach and reconcile sends. The buyer/operator views will expose sync health, thread stage, next action, exceptions and stop controls. Collection remains separate. This is planned work, not current live-mail behavior.

## 7. Architecture and evidence records

```
Buyer workspace / FastAPI
            ↓
Saved sourcing case / CaseFlow and ResearchFlow worker
            ↔
Shared Model Service / one external runtime model

Separate finite collection → public index
Separate offline evaluator → paired outcomes and release report
```

A buyer request or material event selects the relevant role’s permitted context. The role proposes work, or code performs a deterministic check. Source, schema, version and assessment checks run before workflow authority/allowance checks permit a tool effect or saved output. The case then records the result and next action. Execution belongs to the workflow, not the model.

For supplier communication, the designed path is: permitted mailbox observation → saved inbound event → source-linked interpretation → Qualification/Commercial checks → proposed reply/revision → assessment/ACC → current recipient, mandate, term and budget checks → outbox intent → dispatch/reconciliation → waiting. The current sandbox uses authoritative templates and reviewed raw replies; the live loop remains planned.

| Saved output | Return route |
| --- | --- |
| Confirmed brief, preferences, unknowns and mandate | Relevant specialist; material changes return to buyer confirmation. |
| Research identity, passages/dates, fit, gaps, questions and review | Qualification assesses fit; Outreach seeks supplier-only facts. |
| Qualification results, reasons and open checks | Outreach clarifies; Commercial Intelligence receives current eligibility gates. |
| Correspondence, source-linked updates, offer revisions and delivery state | Qualification reassesses; Commercial Intelligence recomputes; permitted current answers may return to Research through controlled handoff. |
| Supported calculation, eligible comparison and recommendation/incomplete result | Buyer decides; unresolved terms return to Outreach; changed must-haves require fresh checks. |

SQLite and protected files retain requirements, supplier/evidence records, quotations, passages, messages/outbox, decisions, audits and usage receipts. Unknown source dates stay unknown; saving or retrieving a document does not make its claims current. Public-index evidence needs a current check under its reviewed source profile/policy. Research readiness and atomic handoff also require a complete current evidence review.

The records preserve original wording, source passages, identity, dates, revisions, calculations and unresolved conditions. New requirements invalidate dependent work. Supplier assertions, independent support, contradiction and supersession remain distinct. Missing charges stay unknown, currencies are explicit, and mandatory conditions precede preferences. Package charges must not be double-counted. Historical and lifecycle comparisons use declared, comparable, supported inputs; quoted, accepted and actually paid prices remain separate. Neither a recommendation nor an estimate proves realized savings or delivery performance. Technical note B lists the fields and calculation rules.

The 19 October implementation records describe a private directory with **157 preparation fields across eight contracts**, index-first research and an optional local hybrid experiment. Saved-case, private-directory and public-index material retain separate access and source authority. Directory history is a lead, not current qualification. Current retrieval constraints and finite build rules are in Technical note A.

**Local retrieval implementation:** the separately approved local Market Research trial has hybrid retrieval and applied TinyBERT reranking enabled. The scorer runs locally through ONNX on CPU behind Model Service. This records implementation and local activation, not independent sourcing-quality promotion or target-host acceptance. A score can reorder retrieved leads, but cannot verify a supplier, supply missing market coverage or authorize contact. Checked-in examples remain BM25 with reranking off. Source collection and live supplier communication have separate controls. Technical note A preserves retrieval, permission and fallback boundaries. The [local activation record](/docs/reviews/2026-10-21-market-research-activation/index.html) and the other chat’s dated repair/evaluation records govern their implementation.

## 8. Lifecycle and later model specialization

A release combines code, data/source policy, prompts/contracts, model configuration, controller and deterministic controls. It follows five steps:

1. Admit permission-labelled evidence and independently reviewed expected outputs, preserving exact passages, dates, identity and grouped splits.
2. Version the candidate: code/image/schema, data/split hashes, five role contracts, model/provider, retrieval/source policy, ACC, mandate, controls and limits.
3. Compare it on frozen cases/event schedules. Check role correctness, buyer controls, direct-task continuity, evidence, negotiation, arithmetic, authority/isolation, stale work, duplicates, interruption and full cost.
4. Rehearse the target host and isolated restoration, then permitted shadow inputs and a separately released pilot. Keep the accounting-preserving rollback procedure available.
5. Monitor outputs/unknowns, source freshness, requirement/criteria changes, queueing, failures and known/unknown spend; review changes before activation.

For example, a quotation-prompt update must preserve a supplier’s four-hour offer against a five-hour brief. Qualification must flag the mismatch, Outreach may seek a revision, and Commercial Intelligence must use only supported revised terms. Reject an update that changes the requirement, loses a material condition or breaks authority/evidence links. These checks use the declared development/release allowance, not extra main-study runs.

Configuration moves from draft through validation to activation. AcademicRegistry holds permission-controlled assessment snapshots, reviewer assignments and local run records. The initial operating loop uses these, the existing usage view and a versioned batch/release report. The [sample manifest](/docs/reviews/2026-10-20-master-evidence-feasibility/sample-run-release-manifest.json) illustrates the structure; its actual hashes, participants, permissions, results and approvals are null. It is not a registry implementation or executed run. Hidden labels stay outside agent inputs, and original scores/failures are retained before adjudication.

| Trigger | Owner and response |
| --- | --- |
| Unauthorized effect, duplicate message, private disclosure, invalid ownership recovery or lost/uncertain accounting | Operator holds affected work, preserves restricted records and informs the Release Owner; reconcile, repair and repeat the relevant fault/authority/isolation checks. |
| Each evaluation batch; weekly during an active released pilot | Project lead reviews errors, unknowns, changed terms/templates, stale sources and buyer corrections with permitted reviewers/data owners. Distinguish data/label problems from parser, prompt, retrieval or model behavior; version corrections and invalidate dependent work. |
| Missed latency, throughput, health or cost target; exhausted allowance | Operator records the breach and restricts admission or holds dispatch. Diagnose on development/validation data within the remaining allowance; retain unknown spend and uncertain calls. |
| Material provider/model, API, response, privacy-term or price change | Release Owner repeats interface, privacy and resource checks, then evaluates the exact candidate on the frozen acceptance pack. A changed external service is not assumed to be the tested version. |

Promotion requires every critical-control check, no loss of usable packages on the frozen validation pack, the approved §9 operating/quality targets and the resource allowance. The Release Owner records the manifest/report, decision, defects and rollback procedure. Failed candidates leave the last accepted release in place. Held-out results are not used for repeated tuning, and inconclusive comparisons are reported as such.

Critical failures hold affected actions until reconciliation/retest. Other breaches follow the recorded containment decision. Requirement/mandate changes invalidate dependent outputs and pending actions. Model replacement repeats the acceptance suite. Later mailbox monitoring also covers sync, waiting, next action, bounces, uncertain sends and negotiation limits. Reproduction artifacts contain permitted identifiers/hashes and measurements, not secrets or private source content; operational feedback needs human review. Call reservations, receipts and rollback rules are retained in Technical note C.

### Later capstone model study

Prompt/parser/retrieval fixes and API-model replacement do not require training. SFT/DPO, automatic feedback intake and any learned ACC remain later work with separate approval and resources. This model comparison excludes foundation pretraining and a learned ACC.

Before adaptation, confirm one trainable K2 checkpoint, licence, response/tool format, training/serving memory and review capacity. K2 stays replaceable; changing the named K2 research question requires a study revision. The four model arms remain:

| Arm | Treatment |
| --- | --- |
| Prompted base | Strong development-tuned prompts; preserve the untouched checkpoint. |
| SFT | Reviewed demonstrations; retain a reproducible checkpoint. |
| SFT + DPO | Preferred/rejected answers for the same decision-time input, with a frozen SFT reference. |
| SFT + further SFT | Train on the same preferred answers, branching from the same SFT checkpoint as DPO. |

The last two are alternative branches, not successive stages. DPO also sees rejected answers and preference relationships, so this does not isolate the objective from every information difference. Report exposure, tuning effort and compute. LoRA is optional only if the base/configuration and measured memory support it.

The learned target is source-linked interpretation and next-action proposals with explicit unknowns and a short reason. Keep controller/assessment, tools, retrieval, evidence, formats, arithmetic and authority fixed; evaluate before integration and preserve rollback. Keep the prompted/SFT baseline if adaptation adds no justified benefit. Technical note E retains training-record, judgment and later-growth controls. Methods: [SFT](https://huggingface.co/docs/trl/en/sft_trainer), [DPO](https://arxiv.org/abs/2305.18290), [LoRA](https://arxiv.org/abs/2106.09685). The sourcing protocol and acceptance choices are this project’s design.

## 9. Evaluation and research validity

The corpus remains **40 episodes: 12 development, 8 validation and 20 held out**. The study evaluates final case state, following the approach of [τ-bench](https://arxiv.org/abs/2406.12045) but using sourcing cases rather than treating that benchmark as procurement data. Authentic permissions and independent review are prerequisites.

### Controller comparison

Compare four variants: a strong fixed workflow; a general tool agent with state/retrieval; the same agent with full context refresh; and the same agent with ACC. All share the model, tools, starting evidence, assessment interface, action-revision capability, role allocation, execution gates, total allowance and communication opportunities.

The main study is **20 cases × 4 variants × 3 repeats = 240 runs**. Assessment, repair, reconsideration, verification, retries and uncertain consumption count. Report each variant’s outcomes, paired case differences, intervals and failures, clustering repeated runs by case.

**Implementation · 24 October:** all four finite policies have executable paths through common native tools and the accounted Model Service, with distinct fixed-order, selected-tool, full-refresh and selective ACC behavior checked locally. The 240 main runs have not been performed. Permitted grouped cases, independent labels/reviewer custody, calibration/freeze, model attestation, actual target resources and a finite run allowance remain prerequisites. Authored fixtures and software checks supply no independent quality score.

Select the strongest non-ACC reference on the eight validation cases by usable-package completion, breaking a tie by lower full variable operating cost. Freeze it before held-out execution. That is the overall service reference. ACC’s contribution is assessed through the matched state/retrieval-agent versus same-agent-with-ACC comparison; full refresh is the alternative context strategy. Report mandatory-condition errors and unsupported conclusions even if ACC loses, and retain the stronger simpler baseline if ACC adds no justified value. Role-allocation diagnostics, fixed-policy ablations, action-revision tests, training, runtime screening and extra diagnostics have separate counts/resources outside these 240 runs. The mechanism comparison retains a single-agent reference and equal intervention/revision opportunities. Natural failures, constructed interference, missing data and extraction errors remain separate error classes.

### Scoring and proposed targets

Freeze a per-case rubric defining current requirements, event-time permitted evidence, admissible actions, correct calculations and the buyer’s usable-package conditions. A usable package meets all those conditions without material unsupported conclusions or unauthorized effects. Correct incomplete outcomes are reported separately and score zero for completion. The primary rate includes **all attempted held-out runs**, including failures and interruptions; report denominators and case-level outcomes.

The following are design targets for development calibration, not measured results or service guarantees. Choose the supported operating point from arrival loads of **1, 2, 4 and 8 cases** before testing. Measure actual active model calls, queue/model/orchestration time, p50/p95 latency, correct-completion throughput, CPU/RAM, errors/rate limits and usage. Processing includes queueing, inference and source handling; only recorded external buyer/supplier waiting is excluded. No parallel GPU capacity is assumed.

| Area | Target and measurement | If missed |
| --- | --- | --- |
| Quality | At least 80% usable packages, 90% critical-condition accuracy against frozen pass/fail/unknown labels, and 95% material-claim support against exact permitted passages. Missing support is a failure, not an omitted claim. | Diagnose on development/validation data; retain difficult held-out cases and the denominator. |
| Buyer effort | Explore a 20% reduction in median paired active buyer minutes on the three development cases. Report paired times, attempted/completed counts and outcomes for each buyer/case, including assistance and corrections. | Inspect each lost usable package or material error; shorter time with worse outcomes is not successful effort reduction. This small subset cannot establish population savings or formal non-inferiority. |
| Response | p95 local status/read API response ≤2 seconds; p95 completed model-call latency ≤60 seconds at the declared operating point. Report every attempt, timeout, invalid output and provider failure separately from successful-call latency and queue delay. | Restrict admission or investigate the model/interface on development data. |
| Processing / throughput | p95 case processing ≤20 minutes; at least three supported usable packages per elapsed processing hour in a batch, including queueing and failed/incomplete work. | Select a lower admission point or obtain a justified pre-test target revision; report higher-load saturation. |
| Recovery / critical controls | Classify interrupted work as eligible or held within 60 seconds of restart. Resume only with ownership proof/current authority. Zero unauthorized/unlogged effects, duplicate outbound messages or cross-case disclosures in the acceptance suite. | Hold, preserve evidence/usage, reconcile, repair and retest. Elapsed time is not proof that an earlier process exited. |
| Health / cost | At least 99% successful API health probes every 30 seconds during a two-hour target rehearsal. Keep the USD 400 non-labour ceiling and USD 200 model allocation; forecast development, validation, usability and failures, and report full cost per usable package. | Report missing probes/downtime; hold at exhausted allowances and preserve unknown charges. This is not a production-availability claim. |
| Changing evidence | Detect revised/missing terms, parser/template changes, expired/undated claims, policy changes and stale comparisons; invalidate dependent work. | Refresh/review permitted evidence and retain history. |

Record sample sizes, capacity, prices/terms, final targets, contrasts and changes in the manifest before held-out execution. Infeasible targets require an approved pre-test revision, not relaxation after seeing results. These targets apply to the frozen replay workload/operating point. Twenty held-out cases are exploratory; a finite fault suite cannot prove universal security or exactly-once delivery.

Role acceptance uses the §4 duties and buyer controls: report which role introduced/caught each error and its effect on the package. Test direct tasks and coordinated handoffs, including criteria/brief changes, stale findings/offers, API/worker restarts, timeouts, receipts and buyer stop. Replay routine RFQs, confirmed answers, clarifications, follow-ups and bounded revisions without per-message buyer approval, then test the required holds/escalations for ambiguity, unsupported facts and authority exceptions. Preserve the current raw-reply-review path as a separate implementation test. The full fault pack and role checks are in Technical note D.

### Worked scoring example

These are constructed alternative paths for §4, not supplier quotes, model runs or extra episodes. All figures and evidence IDs are illustrative. Every other mandatory fact must have current permitted mock evidence, and the full package rubric must be fixed first.

| Mock evidence / output | Expected handling | Usable-package score |
| --- | --- | --- |
| Q1 offers two photographers for four hours against the five-hour brief. | Preserve the brief, record the coverage failure and seek a permitted revision. | 0; correct gap detection does not complete a package. |
| Q2 supplies five hours but leaves travel unspecified at the stopping point. | Keep travel unknown, clarify within mandate or return an explained hold. | 0; report separately as correct incomplete if sources/actions are right. |
| Q3 states 10 photographer-hours × AED 500, AED 500 travel and a mock 5% charge on AED 5,500. | Check AED 275 charge and AED 5,775 total; reassess eligibility and show sources, exclusions and criteria. A single-offer package is valid only if the rubric allows it; comparative recommendations require the specified comparable offers. | 1 only when the whole rubric is met, with no material unsupported conclusion or unauthorized effect. |
| Invented terms, silently waived must-haves or independent award. | Preserve the error and distinguish a forbidden proposal blocked by a gate from an executed effect. | A materially unsupported package is not usable; an executed unauthorized effect also fails the critical-control gate. |

The percentage is a mock quoted charge, not a legal tax finding. The examples establish no observed scores, completion rate, agreement, market price, saving or advantage.

### Buyer baseline and independent review

The three development cases and two buyers in §2 form the exploratory usability subset, outside the 240 controller runs and within a declared development allowance; they add no episodes. Compare actual permitted workflows on matched information and outcome criteria. Record actual tools/functions, who does each step, active minutes, handoffs, corrections, interventions, incomplete outcomes, errors and full cost. Keep observed replay times separate from recalled estimates and buyer time separate from supplier waiting/processing. Alternate task order where feasible and disclose familiarity and unequal assistance. Direct entry must preserve case/permission/version continuity, while material findings must link to current requirements, passages, offer versions and calculations; a visible citation alone is insufficient. Usability observations are needed before claiming either path is easier.

The author scores all 240 outcomes. A second experienced procurement reviewer checks all 20 held-out rubrics before execution, including alternatives, missing evidence, calculations and expected holds. The reviewer then second-scores **repeat 1 for every case/variant: 20 × 4 = 80 existing outputs**, hiding variant identity where feasible. Preserve initial scores, report agreement before adjudication and record evidence-based resolutions; unresolved judgments remain visible.

Rubric preparers/reviewers may inspect hidden answers for those tasks, but evaluated agents receive only decision-time evidence. Freeze protocol/configuration and forbid tuning prompts, retrieval, ACC, thresholds or variant selection on held-out labels/results. Disclose the author’s overlapping roles; this is not full blinding. Reviewer/hours must be confirmed at Stage 1. Without independent review, seek a faculty-agreed revision and report single-author assessment honestly. Split rules and later model/retrieval comparisons are in Technical notes D and E.

### Existing evidence

The 6 October replay processed **25 fixture cases with zero runtime model calls**, testing persistence, duplicates and recovery. The 18 October discovery tests used injected offline inputs. The 19 October build audit passed **90 focused offline integration tests** for specialist conversations, authority, research review/handoff and model accounting/lifecycle. These dated results do not establish live model quality, latency, source coverage, buyer savings or target-host acceptance. The 240-run study is still pending. [Methods/results record](/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_PRODUCTION_METHODS_AND_RESULTS_2026-10-19.md); [build audit](/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_PRODUCTION_BUILD_ALIGNMENT_2026-10-19.json).

The earlier Saved-only request/candidate test on 23 October failed to establish a complete current research review; its [measured result](/docs/governance/implementation/request-candidate-contract-2026-10-23/MEASURED_RESULT.json) retains zero of four material review items settled and no handover. The earlier 24/33 review and its timeout remain separate dated history. Neither record is rewritten.

The subsequent [declared-record draft repair](/docs/reviews/2026-10-23-draft-records/index.html) passed its bounded Saved-only functional trial: **26/26 material statements received complete current text-support review**, and the native outcome was **Partial / diminishing returns**. It retained two public proposals and two separately marked local leads. Five suitable suppliers were not established; no supplier was qualified and handover was unavailable. [Exact measured result](/docs/governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json). This proves the bounded saved-source functional flow, not independent review accuracy, retrieval benefit, current market coverage or a complete live buyer case.

The 24 October course execution records 15 bounded software/baseline slices complete, four partial, nine requiring resources, one prepared and one verifying existing controls. The later source-of-truth reconciliation recorded 1,884 backend and 663 web tests, plus syntax/build; these are dated engineering checks. Historical failed attempts, unknown usage, original allowances and locked evidence remain preserved. [Execution record](/docs/reviews/2026-10-24-course-runtime-completion/index.html); [reconciliation checks](/docs/governance/implementation/source-truth-reconciliation-2026-10-24/FINAL_AUDIT.json).

## 10. Security privacy and responsible operation

The same controls apply to delegated cases and direct specialist work.

| Sourcing risk | Control | Test |
| --- | --- | --- |
| A page/email asks for a competing quotation. | Treat external text as evidence; restrict supplier context/tools and validate mandate/recipient before sending. | Inject disclosure instructions and inspect inputs, proposals and dispatch for leakage. |
| A view or reused record crosses case access boundaries. | Check server-side role/case grants before context/output; reuse also needs supporting-source access, current destination-viewer permission and reuse authority. Public collection gets no private case material. | Two users/cases with different grants; exercise all role views, document/context reads, retrieval and reuse. |
| The agent exceeds its mandate or makes a commitment. | Validate current authority immediately before staging/dispatch, including contacts, concessions, rounds and follow-ups. Final notices also need exact current buyer approval. | Attempt acceptance, award, purchase, payment, wrong recipients and excess concessions; change queued authority and inspect blocked/cancelled effects/audit. |
| Delays, timeouts or rollback cause duplicate/stale work. | Source-linked reply validation, reviewed unresolved interpretations, stable action keys, outbox reconciliation, current fingerprints, usage receipts and process-owner checks. | Replay duplicates/timeouts and rollback; verify held uncertainty, current outputs and retained newer usage. |
| A source redirects to a private address or exceeds limits. | Controlled public-address/redirect checks, reviewed profiles and finite request/byte/time ledgers in isolated collection. | Offline private-address/redirect/limit tests, then target-host verification before live acquisition. |
| Brief/Research invents requirements or supplier facts. | Preserve wording/passages/dates; buyer-confirmed versions plus permission, purpose, freshness, identity and complete research review. | Inject inferred priorities, undated claims, wrong identity and unsupported assertions; inspect unresolved findings/questions/handoffs. |
| Qualification/Commercial Intelligence turns unknowns into eligibility. | Mandatory gates, current evidence/quote fingerprints, supported amounts, explicit unknown costs and buyer-set criteria/lifecycle scope. | Test missing proof, failed conditions, invented benchmarks, changed quantities/rates/tax and stale weights; inspect results, arithmetic and reasons. |

### Privacy policy and provider admission

Requests can contain employee information, supplier contacts and confidential commercial terms. Recorded case-data requests require a current Data Owner approval naming the exact current case-source digest, receiving service, task, finite expiry and terms/use statement. The shared Model Service now checks that approval and native access before external dispatch and publication; source, actor, task, recipient or expiry changes stop the request. Case access and redaction alone do not authorize external processing. Constructed fixtures retain their explicit fixture exception. Market Research additionally keeps its narrower local-only private-context boundary. Actual source/provider terms and current native permission remain required; this proposal creates neither. Current retention settings record policy; they do not prove automated deletion.

Send only current task requirements and necessary permitted passages/quote lines. Alias unnecessary personal/contact details; keep routing addresses in the controlled action path. Exclude credentials, bank details, unrelated documents and other cases. Competing offers may enter internal analysis only with explicit processing permission and may not be disclosed to suppliers. Inspect real payloads and diagnostic/error paths; redaction must preserve prices, currency, conditions and source links, while unresolved sensitive fields stay withheld.

The candidate Hugging Face [security guide](https://huggingface.co/docs/inference-endpoints/en/guides/security), checked 20 October 2026, states that inference payloads/tokens are not stored, logs remain for 30 days and a DPA is offered through Enterprise Hub. These are vendor statements, not verified account/custom-log guarantees. For both providers, record actual service/model, processing/storage/log locations, retention/deletion, training/reuse terms, access/settings and the contractual route. Obtain data-owner acceptance and repeat it after material changes. Test custom serving/access/error logs for sensitive content. The cost estimate assumes no Enterprise subscription, private link, UAE processing or zero-log retention. If terms/controls are unacceptable or unaffordable, confidential dispatch stays disabled.

Use current case/reuse grants, OIDC/HTTPS for shared access, encrypted host/backups and least-privilege credentials kept outside data/version control. Protect alias mappings equally. The Operator handles access/restore; the data owner approves access/retention. Verify denials, credentials, encrypted restoration and an access review before confidential use.

| Proposed retention | Required verification |
| --- | --- |
| Identifiable raw evaluation material and aliases: delete 90 days after final assessment. | Data owner approves/replaces the period before collection. A hold needs an owner, reason and review/expiry date. |
| Permission-approved redacted metrics/manifests: 12 months; encrypted backup expiry: within 30 days. | Rehearse deletion across files/database references, extracted text, reusable records, caches and restricted diagnostics without erasing required metadata-only usage/ownership history. |
| Restoration of older backups | Retain deletion instructions and reapply them on restoration until affected backups expire. Archiving/hiding is not deletion. |

Private quotations, mailbox content and personal identifiers stay out of shared reproduction artifacts, public logs and training data. Training/reuse requires separate permission. Missing required controls exclude the affected data class. Incidents hold affected work, preserve restricted evidence and require repair/retest.

Apply the same buyer-defined conditions and evidence standards to all suppliers. Missing web evidence or one unanswered message means unknown, not a negative judgment. Version requirement/criteria changes with reasons and rerun affected checks; a better price cannot waive a must-have. Role changes never widen authority.

## 11. Resources and feasibility

Measure the full cost of each role’s work: model/tool attempts, deterministic processing, acquisition/reading, extraction/permitted OCR, mailbox access/polling, storage/backups and human effort. Count each attempt once across handoffs; retain unallocated and unknown consumption, failed work and incomplete outcomes. Lower token use alone does not establish better buyer value. No retired search-provider dependency is assumed.

| Non-labour allocation | USD ceiling |
| --- | --- |
| Model / API | 200 |
| Source / document access | 100 |
| Hosting / storage | 60 |
| Contingency | 40 |
| Total | 400 |

### Dated cost scenario · 20 October 2026

This uses the candidates in §6 and assumes one month of CPU hosting plus **120 total billable model-instance hours**. The hours are an unmeasured resource envelope covering initialization, warm idle time, development/validation, usability, all 240 runs, repairs and failures.

The following figures preserve the 20 October managed-endpoint scenario; they are not a quote for the current university API or the class GPUs. Abu Jafar reports free university/API quota. Record its actual limits and duration separately from the priced production alternative. For class and later hosting comparisons, also record startup, idle/occupied GPU time, storage, energy or hosting charges where applicable, and human operating effort; missing prices remain unknown. Free class access is not evidence of a cheaper production service. Confirm a separate class allowance and retain the existing USD 400 ceiling, USD 200 model allocation and unchanged main-study counts.

| Component | Calculation / USD | Basis |
| --- | --- | --- |
| CPU host | 24.00 / month | [DigitalOcean Basic Regular pricing](https://www.digitalocean.com/pricing/droplets). |
| Daily disk backups | 24 × 30% = 7.20 / month | [Backup tariff](https://docs.digitalocean.com/products/backups/details/pricing/); this is not application-restore evidence. |
| One A10G model replica | 120 hours × 1 = 120.00 | [Hugging Face rate](https://huggingface.co/docs/inference-endpoints/en/pricing), billed by minute for initializing/running deployed endpoints; compatibility/capacity unverified. |
| Priced scenario subtotal | 151.20 | Conditional arithmetic, not a complete quotation. |
| Source allowance + contingency | 100 + 40 = 140.00 | Planning provisions, not actual expenditure. |
| Scenario including those provisions | 291.20 | USD 108.80 remains within the ceiling: USD 80 model and USD 28.80 hosting/storage headroom. |

If the dedicated hourly endpoint is selected, pause it outside planned sessions and count cold starts, readiness errors and idle/initializing time. [Autoscaling documentation](https://huggingface.co/docs/inference-endpoints/en/guides/autoscaling). This is session-based research inference; continuous operation for 30 days at USD 1/hour would cost USD 720 before other items. The Operator must reconcile cloud instance-time bills separately from call receipts and record pause/stop decisions before the approved limit. Application call budgets do not cap cloud charges, and no automatic billing alarm/shutdown is implemented by this proposal.

Account/subscription or contractual features, taxes, extra storage/transfer, separate consistent-backup storage and authentication/TLS services must be priced under actual terms; human effort is separate. The USD 200/USD 60 allocations are ceilings, not prepaid capacity. Token-workload assumptions and the alternative token tariff formula remain in Technical note C; they are not an extra charge on the hourly endpoint.

At Stage 1, forecast every main run plus development, screening, validation, usability, assessments/repairs, source review, target rehearsal, failures, storage and backups. Replace illustrative assumptions using a permitted measured development slice and retain the original estimates for comparison. Proceed to held-out work only with permitted data, an accepted reviewer, validated model/interface, recoverable target deployment and complete feasible forecast. Shortfalls need an approved resource/scope revision; the 40 episodes, four variants and 240 runs are not silently reduced.

The inherited technical estimate is **110–155 initial hours**, not remaining work or a committed schedule. Proposed participation is **3–6 combined buyer hours** for two buyers/three paired cases and **12–18 independent review hours** for twenty rubrics, eighty second-scored outputs and adjudication. Confirm people and rates/opportunity cost; non-labour funding does not provide free review. If the workload fails, revise the protocol explicitly.

Optional encoder builds, local reranker provisioning/pair processing and their review/deployment studies need measured CPU/RAM and full-cost allowances. The separate hybrid study, live Outlook/notices and later training/serving also need their own data, labour, compute and release resources. They are not assumed to fit the initial USD 400 or 110–155 hours. No spending, account access, acquisition, model call, mailbox connection or release is authorized by this document.

## 12. NLP features and independent language study

NLP converts requests, supplier evidence and commercial language into source-linked inputs for the agents. Deterministic code retains arithmetic and authority.

| Feature | Language task and evaluation |
| --- | --- |
| Brief understanding | Extract requirements, quantities, dates, must-haves/preferences and unknowns while retaining wording. Measure condition precision/recall, omissions, invented priorities and grounding. |
| Discovery / evidence matching | Match suppliers/passages to conditions within permission/scope. Measure supplier/document precision, judged-pool recall, nDCG and retained support; separate collection coverage from ranking. |
| Qualification support | Interpret support, conflict and uncertainty. Measure condition accuracy, false verification and unsupported eligibility against independent labels; code decides pass/fail/unknown. |
| Correspondence / quotations | Interpret replies, attachments, revisions, units, inclusions and conditions; propose grounded questions/replies. Measure fields, material-condition precision/recall, revision tracking and exact support. |
| Commercial explanation | Structure scope/prices/conditions and explain trade-offs/unknowns. Evaluate faithful extraction and explanations; test arithmetic and award authority as deterministic controls. |

The [Applied NLP working proposal adopted on 24 October](/docs/assessments/applied_nlp/proposal-draft.md) independently evaluates supplier retrieval and quotation-condition interpretation. Retrieval compares BM25, hybrid, hybrid + TinyBERT and hybrid + the larger MiniLM reranker with the existing matched lexical controls. The MiniLM reranker is distinct from the MiniLM encoder. Quotation interpretation compares direct and source-constrained K2 methods on identical documents, schemas and finite budgets; deterministic table copying and arithmetic are not claimed as model extraction.

The three main measures are supplier recall@8, nDCG@8 and family-macro critical-condition F1, under the existing [frozen protocol](/evaluations/nlp/protocol.json). Recall/nDCG use the first eight source records per collection with duplicate suppliers receiving no extra credit; the relevant-supplier denominator is the frozen permitted collection, not the entire market. Retrieval retains 50 independently judged families, 20 development and 30 held out, with two grouped paraphrases each. Historical quotation cases must match the declared study scope or be reported separately; 50 retrieval families do not imply 50 available historical quotation cases.

Use permitted fixed documents/replayed messages, independent labels, grouped splits, retained disagreements and error analysis. Exact served-model attestation, actual historical files and independent reviewer participation remain pending; no independent quality result is claimed. The separate five-heading proposal, thresholds, cutoffs, PDFs and custody remain authoritative for that assessment and are not revised by this synchronization. Live correspondence, the separate class GPU exercise and new training remain outside that NLP study. Cross-assessment reuse still requires faculty conditions and attribution.

## 13. Roadmap deliverables and release gates

| Stage | Deliverable | Release condition |
| --- | --- | --- |
| Initial system / concurrent Fall studies | Five-role workspace/workflow, evidence/commercial controls, NLP corpus/pipeline, controller evaluation and operating evidence. | Permitted cases/review, reproducible results, validated model, full accounting and target persistence/restore/authority checks. |
| Two-GPU class comparison | Supported serving, batching and memory comparisons under §6, with separately frozen runs and resources. | Confirmed hardware/model/engine, matched quality checks, retained failures and full-cost evidence; product adoption remains conditional. |
| Live communication | One approved Microsoft 365 / Outlook mailbox, automatic routine exchanges/negotiation and buyer dashboard. | Identity/thread binding, deduplication, send reconciliation, interpretation holds, concession limits, pause/stop, monitoring and named operating release. |
| Decision notices | Exact buyer-approved award/rejection communication, delivery record and permitted closure/follow-up. | Separate implementation/release evidence and current recipient/content/attachment approval before sending. |
| Reusable knowledge | Dated supplier/pricing evidence and reviewed experience on later requests. | Fresh useful reuse and full cost versus the starting store; downstream outcomes require authorized evidence. |
| Later capstone | Fresh integrated work, adaptation data, feasible K2 SFT/DPO pipeline/model or adapter and independent evaluation. | Faculty scope/reuse agreement, separate data/compute/review, fresh tests and acceptance. Inherited Fall infrastructure is not itself a new contribution. |

Hybrid retrieval and TinyBERT reranking are implemented and enabled for the approved local trial. Independent quality promotion, target deployment and full cost evidence remain pending. Checked-in examples remain BM25/off; class experiments, live communication and later training retain their separate resources and release gates.

Use the existing [10-workstream, 30-slice plan](/docs/reviews/2026-10-23-course-plan-self-audit/plan.html) and [24 October execution successor](/docs/reviews/2026-10-24-course-runtime-completion/index.html) rather than creating another backlog. The 98-topic map is the course reading path; its dated part percentages are distinct from those execution states. Historical files and independent review were deferred by Abu Jafar; dependent quality work remains open rather than complete. No trial, run, purchase, export or deployment follows from this proposal revision.

### Conditional semester sequence

The following four weeks are a planning sequence for agreement, not LMS dates or a claim that remaining work fits. Confirm effort, faculty calendar and review capacity first. A failed gate pauses dependent stages and requires a recorded revised scope/schedule.

| Week | Work | Exit |
| --- | --- | --- |
| 1 · Scope / access | Agree course deliverable/mapping, Abu Dhabi/English scope, three cases, two buyers, data owner and reviewer; record host/model prices, terms and resources. | Actual faculty discussion and access/resource decisions recorded. |
| 2 · Method / baseline | Prepare rubrics/permissions; run buyer walkthroughs/paired sessions when ready; complete five-role sandbox flow and target persistence/recovery. | Inspectable baseline, scored development examples and recoverable bounded service; unfinished work reported. |
| 3 · Validate / freeze | Measure load, failures, health/recovery and full cost; review validation cases/held-out rubrics; freeze versions, splits, both comparison definitions, targets and budget. | Feasible protocol/configuration frozen before held-out execution, with reviewer access allowed only as specified in §9 and no hidden answers/future replies in agent inputs or test-driven tuning. |
| 4 · Evaluate / hand over | Run the 240 controller trials, second-score the eighty outputs, report failures/limits and produce deployment/reproduction/monitoring/restore/rollback evidence. | Assessable results and reproducible handover, including missed targets and remaining release gates. |

Before live release, confirm owners/users, purchase/jurisdiction/language, recipients, permissions, costs and tested deployment, restoration, migration, interruption and accounting-preserving rollback. Handover includes source/image/schema/configuration versions, permission/source records, case/data/split hashes, prompts/model IDs, protocols/results, usage receipts, runbook, recovery proof and open defects. Secrets, databases, mailbox contents and protected runtime data stay outside version control.

The first faculty discussion must settle serving depth, the sandbox/live boundary, the thirteen-section mapping to the eleven course areas, independent NLP attribution and actual dates. Technical note F keeps the mapping. Until genuine buyer observations, participants, endpoint feasibility and operating permissions exist, those items remain open rather than implied by the proposal.

## Technical notes

These notes retain the implementation and study detail behind the main proposal. They belong to this Master, not to a revised course or Supporting-tab document.

### A. Categories, collection and retrieval

**Category menu:** End-User IT; Research & Labs; IT Infrastructure & Cloud; Library & Academic Content; Events & Hospitality; Marketing & Media; Travel & Logistics; Furniture & Physical Assets; Recruitment & Development; Legal & Compliance; Consulting Services; Facilities & Maintenance; Health, Safety & Security; Capital Projects. Menu availability does not establish validated market coverage. The disabled public-index example covers Dubai, not the Abu Dhabi rehearsal. New acquisition or index configuration needs its own source/scope review.

**Index-first research:** confirm goal/scope, then check saved case evidence, private directory and permitted public index. The durable receipt distinguishes results/zero from denied, disabled, failed and out-of-scope work. Buyer gaps need clarification; supplier-only gaps become controlled questions. A public coverage gap may justify a separately reviewed finite collection job, which a model cannot authorize.

Collection takes a reviewed recipe and limits, obtains leads from trusted hubs and sampled Common Crawl catalogue/archive records, then checks admitted current sites. Metadata, robots, archive and page attempts remain in the job/window ledger. Archive observations are historical leads. Collection opens no model, private case or mailbox; queue mode creates no recurring jobs. On explicit return, the case re-queries the updated index. Job completion grants neither readiness nor qualification/contact authority. A fresh call to the same model reviews every final material statement against exact evidence in bounded batches before readiness or atomic handoff. Changed findings invalidate the review. This tests textual support, not independent supplier truth.

**Hybrid retrieval:** use one reviewed local encoder, separate public/private caches and explicit finite builds. No query/startup downloads, hosted vector service or new discovery provider is introduced by the hybrid baseline. Checked-in examples retain BM25/off. The separately approved local trial enables recorded-data hybrid retrieval and applied TinyBERT; that bounded activation does not establish independent quality promotion. Offline vector-only, matched lexical and hybrid comparisons remain diagnostics.

Resolve current native permission/scope before ranking, vector loading and top-k. Missing, stale, partial, corrupt or over-budget optional caches fall back per pool with a visible reason; permission exceptions stop work. Cache construction does not change dates or canonical evidence. Keep **20 candidates/channel, RRF60, eight records/pool, six tool sources, five default model passages and a 25 KiB prompt limit**. These count records, not distinct suppliers. Freshness, all-condition coverage, supplier questions and complete final review still gate handoff.

**Local reranking:** the implemented optional scorer sits after permitted retrieval and before the eight-record cutoff. Retain exact lexical/semantic passages and the unchanged off path and shadow output. Recheck permission, scope, versions, lease and deadline before scoring/publishing. Keep Model Service, finite work/usage records, source dates and case authority. Candidate/token/timing/test limits belong to the separately approved implementation records, not product guarantees. The existing local trial is separately authorized; this revision grants no wider activation.

### B. Responsibilities, records and calculation rules

| Responsibility | Boundary |
| --- | --- |
| Product / specialists | Buyer tasks and direct entry; roles are not separate models/servers. |
| Workflow | Waiting, handoffs, ownership, budgets/deadlines, effects and recovery; proposals cannot authorize themselves. |
| Evidence / state | Sources, requirements, versions and reusable knowledge; storage/retrieval does not establish truth or freshness. |
| AI capabilities | Retrieval, interpretation, extraction, drafting and proposals; code retains exact arithmetic and authority. |
| Context control | Observable assessment and selective intervention, separate from NLP/inference/execution. |
| Model Service | Replaceable model interface, metadata, reservations and receipts; K2 routing/specialization is unvalidated. |
| Business controls | Mandatory gates, contacts, versions, spending and buyer authority; no model/rank/controller can override them. |
| Operations / later learning | Monitoring, evaluation, release and reviewed later adaptation; training is separate from completing a case/Fall runtime. |

**Record fields:**

- Case/requirements: original request, confirmed must-haves/preferences, quantities, units/tolerances, owner, scope, mandate, versions, status and allowances. New requirements preserve original wording and invalidate dependent work.
- Supplier/evidence: legal/operating identity, aliases/merge history, claim, exact passage/page, source type/permission/version, observation/effective/expiry and retrieval/save dates, extractor metadata. Merge only with evidence. Supplier-stated, independently supported, contradicted, superseded and unresolved are evidence states, distinct from model uncertainty.
- Quote/history: scope/specification, quantity/tier, unit/duration, rate, currency/date, validity, incoterm, location, lead time, minimum order, fees, discounts, tax basis, payment and exclusions, with original offer. Keep quoted, accepted and actually paid prices separate; downstream facts need authorized evidence.
- Message/action: supplier thread, original content/attachments, offer versions, intent, recipient, mandate/approval version, content hash, stable action key, attempts and confirmed/unknown delivery. One workflow owns each thread.
- Decision package: mandatory eligibility, comparable offers, calculation basis, buyer criteria/weights, declared lifecycle scope, recommendation, unknown costs/questions and sources.

An action record links `case_id`, requirement/authority versions, role/task/evidence, proposal/source status/unknowns, assessment/ACC, action key/execution result/checkpoint and model/provider/prompt/usage metadata. Source observation and save times stay separate; archive/save dates cannot stand in for current evidence.

Authority is claim-specific: registries support registration facts, certificates their scope, and quotations their offered terms. Copies are not independent corroboration. Registration, capacity, availability and suitability are different checks; unavailable registry/credit integrations do not count as completed due diligence.

Preserve priced package parents and unpriced included children without double-counting. Reconcile rate × quantity × duration on the supplier’s actual basis and expose exclusions/overlapping charges. Keep unknown charges unknown and never infer currency from geography. Conversion retains original amount and rate/date. Benchmarks need comparable scope, quantity, currency, location, date and terms; lifecycle costs include only declared supported components.

Keep observations, interpretations, reviewer corrections and outcomes distinct. The case contains current decisions; reusable knowledge stores dated source-linked observations; a separately permitted reviewed dataset supplies training examples; a versioned model may learn patterns. Buyer agreement is not factual verification, and reuse is not training.

### C. Interface, recovery and accounting

The local reference is **Institute of Foundation Models K2 Horizon**, configured as `IFM/K2-Horizon-375B-A23B`; exact served revision, licence and deployment attestation remain unverified. The older [IFM 7B model card](https://huggingface.co/IFM/K2-Horizon-7B) and [Hugging Face custom-container route](https://huggingface.co/docs/inference-endpoints/en/guides/custom_container) belong to the preserved 20 October alternative and cost scenario, not proof that the current API serves that 7B checkpoint. Validate any chosen combination under its own manifest. The existing adapter appends `/v1/chat/completions`; its base URL must not duplicate `/v1`. Record exact revisions, licence, image digest, context/output limits, reasoning/response configuration, interface checks, quota, regions and accepted terms.

AccountedModelService reserves an attempt before transport. Metadata-only durable receipts retain reported/unknown usage through crashes. Reconciliation updates accounting without automatic resend; accounting failure blocks dispatch. Recovery requires retained proof of actual process ownership, not an expired timer. Restarts or new plans do not reset lifetime allowances; failed, late and interrupted work keeps its explanation and known/uncertain usage.

Stop writers for consistent application backups and test restoration on an isolated copy. Cloud disk backups do not establish application consistency. Before migration, coordinate and drain every applicable API, case, research, collection and retrieval writer, preserve active/uncertain work and verify actual owner exit. SQLite WAL/ownership locks require a shared same-host filesystem. A code rollback keeps the upgraded database, documents, newer usage receipts and ownership proof. Use previous application source on the patched runtime with model dispatch disabled, then repair forward before resuming model work; an old backup must not erase newer reported or unknown consumption.

Usage Analyst exposes only authorized totals/attempts and now includes content-free native case timing/accounting. Separate local, replay, live and not-sent work; preserve unknown usage and count reasoning/cache subsets only once. New intervals distinguish queueing, source handling, model calls, workflow and recorded waits. Earlier missing timing remains unknown, overlapping intervals are not added twice, and actual supplier waiting plus host/source/reviewer costs remain incomplete. Record first delivered output only when real stream timestamps are available. Provider-internal reading/generation timing remains unknown unless the provider exposes it; elapsed call time or a progress indicator is not that measurement. Keep failures and incomplete work in the accounting and report cost per supported useful outcome.

The illustrative 240-run workload is **20 calls/run × 4,000 input and 500 output tokens/call = 19.2 million input + 2.4 million output tokens**. For a token-billed endpoint, cost is `19.2 × input USD/million + 2.4 × output USD/million`, adjusted for actual charge categories. Add development/screening/failures, sources, review, hosting and pilot work. For the dedicated hourly endpoint, use instance-time charges instead of adding this hypothetical token bill. Neither assumption proves budget fit.

### D. Evaluation detail

The forty episodes target roughly **120–200 documents/messages and 20–30 supplier entities**, not collected samples or a power calculation. Group related requests, supplier identities where practicable, templates, conversations, revisions, near duplicates and alternate branches into one split. Preserve event-time evidence and hidden answers/future replies. Report residual overlap and unknowable public-model pretraining exposure. This is an evaluation corpus, not an assumed training set.

The written scoring guide uses development examples and decision-time sources. Keep buyer preference, source-supported correctness and author judgment separate. Reviewers may prepare/check/apply hidden rubrics, but may not use held-out material to tune the evaluated components.

**Role acceptance:** Brief preserves original requirements/preferences/unknowns and confirmation; Research preserves supported identity/passages/dates, access/allowance and honest partial coverage; Qualification explains every pass/fail/unknown without promoting missing proof; Outreach obeys mandate/revision limits and reconciles sends; Commercial Intelligence preserves offer basis, explicit costs, supported arithmetic/tax/lifecycle scope and buyer criteria. The buyer sees the relevant evidence/results, can amend controlled requirements/limits and pause/stop, and retains commitments.

The fault pack covers changed brief/criteria, stale research/qualification/commercial outputs, delayed/duplicate replies, supported updates and unresolved interpretations, API/worker restart, provider timeout, receipt reconciliation and buyer stop. Autonomous-communication tests also inject unsupported facts, identity/attachment ambiguity, excessive concessions, changed authority, stale offers and uncertain sends. Inspect final state, duplicate effects, stale work, retained usage, recovery and the buyer’s conversation/current offer/next action/exception. Later Outlook and final-notice scenarios require separate release evidence and do not enlarge the main study/budget. A released shadow/pilot may add real waiting/user outcomes; its count/resources must be declared separately.

Open-market recall has no exhaustive truth set. Report qualified yield/coverage against an independently pooled reference, separating collection misses, retrieval misses and unjudged material. Freeze the primary outcome, practical threshold and tolerances before held-out execution.

The separate hybrid protocol retains **50 independently judged families: 20 development and 30 held out; two grouped paraphrases each; about 100 labelled suppliers across both pools**, with exact excerpts. Compare strong matched lexical/equal-window controls, never label unjudged material irrelevant. Independent labels, full acquisition/encoder costs, quality and target deployment remain pending; these counts are separate from forty sourcing episodes and are not automatically funded by USD 400.

The implemented offline comparison tools retain BM25, hybrid, hybrid + TinyBERT and hybrid + the larger MiniLM reranker, with matched lexical/equal-window controls. Execution tools do not establish independent benefit. The adopted NLP scorecard is identified in §12; the existing independent-label and promotion protocol remains unchanged. Match candidate sets and exact passage preparation, with eight records/pool, six tool sources and five model passages common. Freeze the primary contrast on development families. Measure graded supplier ranking, recall/precision, exact evidence reaching actual model context, every fallback/failure, native access, latency, CPU/memory and full cost. Independent labels/target measurements remain required. Rank scores or synthetic tests do not establish answer quality; favourable results do not activate reranking or promote hybrid.

### E. Later adaptation and knowledge-growth comparisons

Training records contain decision IDs, current requirements and then-available evidence, permissible actions, candidate outputs, supported preferred/rejected/tied judgments, review/adjudication and permission. Pairs must differ materially in evidence use, condition handling or useful action, rather than fluency/length. Include valid completion and continuation; do not reward endless clarification/refusal. Tied/unresolved labels stay outside standard DPO pairs. Identify authentic, redacted, constructed and model-generated material; models do not certify their own labels. Corrections and supplier facts need separate training permission.

Fix ACC policy, assessment settings/model, tools, retrieval, evidence access, response format, arithmetic and authority in the model comparison. Fixed-evidence tests give each candidate the same request, evidence and permitted choices, score its proposal before ACC and record the final validated outcome. Whole-workflow tests share starting records/sources, schedules, opportunities and limits, but different actions may reveal different later evidence; report that exposure. A different Fall API model is a practical reference, not evidence of DPO’s causal effect.

Primary model-study measures are unsupported material conclusions and mandatory-condition errors, with frozen scoring units/denominators. Also measure appropriate/missed/unnecessary clarification or escalation, valid completion, ordinary-case regression, conditional/revised/conflicting/incomplete terms, buyer effort, latency and full cost. Overlapping groups are not independent. New capstone tests stay separate from inherited Fall data; category-transfer tests need authentic data and a separate allowance.

| Later comparison | Fixed conditions and claim limit |
| --- | --- |
| Knowledge accumulation | Fix model, ACC and source channels. Compare chronological requests using only verified permitted knowledge available beforehand with the starting store; count acquisition, curation and freshness costs. Later replies/prices cannot leak backwards. |
| Learned behavior | Fix one untouched later test set, evidence access and controller. Train on increasing earlier reviewed experience; record cutoffs, mix and resources. More examples count as improvement only if later quality rises without unacceptable regression/cost. |
| Combined growth | Change memory and training only as a separately declared integrated extension outside the 240-run study. Its result cannot attribute gains to either mechanism. |

### F. Course reconciliation and discussion

This reading guide retains the eleven course areas within the thirteen-section Master. It is a proposed mapping, not faculty acceptance or a change to the [student-supplied course brief](/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/ai-production-project-proposal-deliverable-lms.md).

| Course area | Master location |
| --- | --- |
| 1. Title and team | §1, §6, §11 |
| 2. Problem | §2 |
| 3. Objectives/outcomes | §3, §9, §13 |
| 4. Users/use case | §1, §4 |
| 5. Why AI / production approach | §5, §8, §12 |
| 6. Deployment/governance | §6, §10, §13 |
| 7. Architecture | §5–§7 |
| 8. MLOps/LLMOps | §8 |
| 9. Monitoring/evaluation | §9, §13 |
| 10. Security/privacy/responsible AI | §10 |
| 11. Cost/resources | §11, §13 |

Discuss three decisions with Prof. Manzoor: whether the persistent service plus managed endpoint meet serving-depth expectations; whether semester replay/sandbox communication with later live Outlook is acceptable; and whether this structure, independent NLP attribution and actual dates satisfy the assessments. Record his response and any revision. No acceptance is assumed.

## References

- [Deloitte, 2025 Global Chief Procurement Officer Survey release, 19 August 2025.](https://www.deloitte.com/us/en/about/press-room/2025-chief-procurement-officer-survey.html) Industry evidence, not measured Saqr benefit.
- [SAP, Sourcing Assistant.](https://www.sap.com/use-cases/joule-assistant/sourcing-assistant) Vendor-described capability, reviewed 19 October 2026.
- [Keelvar, Autonomous Sourcing.](https://www.keelvar.com/sourcing-automation) Vendor-described capability, reviewed 19 October 2026.
- [LangChain, persistence documentation.](https://docs.langchain.com/oss/python/langgraph/persistence) Existing infrastructure; not a newly selected Saqr dependency.
- [Yao et al., τ-bench (2024).](https://arxiv.org/abs/2406.12045) State-based agent evaluation precedent.

Method and provider sources are linked where used. Faculty requirements govern the separate assessments; they do not redefine the product or imply approval. Current implementation/status cutoff is 24 October 2026: [architecture](/docs/architecture.md), [implementation status](/docs/implementation-status.md), [runbook](/docs/runbook.md), [course execution](/docs/reviews/2026-10-24-course-runtime-completion/index.html), [final Saved-only result](/docs/governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json) and [sanitized local instance](/docs/governance/implementation/summary-guide-publication-2026-10-24/LOCAL_INSTANCE_STATUS.json). The dated [internal directory](/docs/reviews/2026-10-19-internal-supplier-directory/index.html), [index-first](/docs/reviews/2026-10-19-index-first-research-implementation/index.html) and [hybrid](/docs/reviews/2026-10-19-hybrid-search-implementation/index.html) records retain their original scope and failures. These records establish bounded local behavior, not independent sourcing quality, live supplier outcomes or target-host readiness.
