# Reliable Autonomous Sourcing with Persistent Agent State

References aligned to Master v2.7, 24 October 2026; the approved 23 October research design is unchanged. This eleven-section course companion preserves the original structure; Master v2.7 remains the intended main submission, with faculty acceptance pending. The previous course revision is preserved. Existing exports remain dated history.

## Section 1 — Project Title and Team Information

Reliable Autonomous Sourcing with Persistent Agent State

<dl class="meta-grid">
<dt>Product</dt><dd>Saqr — Autonomous Sourcing Intelligence</dd>

<dt>Formal project</dt><dd>Autonomous Supply Market Research and Commercial Sourcing</dd>

<dt>Student / project lead</dt><dd>Mohammad Abu Jafar, CPA, CFE</dd>

<dt>Course / professor</dt><dd>MAAI7501 Artificial Intelligence in Production / Prof. Manzoor Khan</dd>
</dl>

The student will lead implementation and evaluation. Additional collaborators, an independent domain reviewer and participating buyer/data-owner representatives remain to be confirmed. Contributions, reused course work and AI-assisted drafting or coding will be disclosed under faculty policy.

This eleven-section course companion follows the approved <a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_7_2026-10-24.md">Master v2.7</a>. The Master remains the intended main submission; faculty acceptance of its thirteen-section structure is pending. The first assessed endpoint is quotation readiness and a buyer decision package for event photography in Abu Dhabi, in English. Live Outlook correspondence and final notices remain later stages.

## Section 2 — Problem Definition

Delegate a sourcing case while keeping buyer control and a defensible commercial decision.

Procurement buyers must connect a purchasing need with supplier research, qualification, correspondence and commercial comparison. Requirements, evidence and offers can change during that work. The problem examined here is the buyer effort needed to keep these activities coordinated and the risk of making a decision from incomplete or outdated terms. The extent of this burden in the intended buyer setting still requires direct evidence.

### Evidence of continuing pressure

Deloitte’s 2025 survey of more than 250 chief procurement officers across 40 countries identifies siloed working (57%) and organizational or technology capability for execution (40%) among barriers to value delivery. This supports continuing coordination and execution pressure across the surveyed organizations; it does not establish Saqr users’ workload, a failure of SAP or any saving from Saqr. [[1]](https://www.deloitte.com/us/en/about/press-room/2025-chief-procurement-officer-survey.html)

### What existing solutions already provide

<table><thead><tr><th>Existing solution</th><th>Documented capability</th><th>Implication for this proposal</th></tr></thead><tbody>
<tr><td>SAP Ariba Sourcing Assistant</td><td>SAP describes understanding buyer intent, supplier discovery, sourcing-event creation, bid analysis, policy-based counteroffers and award recommendations through specialist agents. <a class="cite" href="https://www.sap.com/use-cases/joule-assistant/sourcing-assistant" target="_blank" rel="noopener">[2]</a></td><td>Substantial overlap with Saqr’s intended workflow. The proposal makes no claim that SAP lacks sourcing autonomy, buyer oversight or these functions.</td></tr>
<tr><td>Keelvar Autonomous Sourcing</td><td>Keelvar describes request intake, supplier engagement, bid evaluation and award recommendations, with configurable rules and escalation. <a class="cite" href="https://www.keelvar.com/sourcing-automation" target="_blank" rel="noopener">[3]</a></td><td>Delegated sourcing is an existing commercial approach. Its presence alone is not a distinctive contribution from Saqr.</td></tr>
</tbody></table>

### Saqr’s proposed practical value

Saqr proposes a buyer-controlled sourcing service with three connected properties:

1. **Delegate the case.** Sourcing Brief, Market Research, Qualification, Outreach & Negotiation and Commercial Intelligence share one durable case. The buyer confirms requirements and limits; the designed workflow researches candidates, checks mandatory conditions, conducts routine supplier exchanges and returns supported comparable offers or an explained incomplete outcome. The buyer handles necessary clarifications, exceptions and commercial decisions.

2. **Enter through any specialist.** The buyer may begin with research, a supplier shortlist, existing correspondence or an offer, then continue the relevant work without running every stage. Specialist work and coordinated handoffs retain the same requirements, evidence and authority.

3. **Make the outcome inspectable.** Qualification results, offer versions, calculations, unresolved conditions and recommendations remain linked to the current requirements and supporting evidence. The buyer can inspect that basis before deciding.

### What remains to establish

The intended advantage is less active buyer work and fewer manual handoffs while preserving commercial quality and control. This is a hypothesis. A permitted buyer-case baseline must establish the current tools, effort and remaining difficulties. The existing evaluation plan will record active buyer time, interventions and correction work, supported usable packages, material errors and full operating cost. These measures will determine whether Saqr improves on the tested baseline. No superiority over SAP or unserved-market claim is established; a direct SAP comparison would require comparable access and separately agreed resources. The complete live supplier-email loop remains implementation work, as stated in §4.

**Problem statement.** Enable procurement buyers to delegate a sourcing case, enter through the specialist they need and receive current, evidence-backed commercial options under buyer control, while establishing whether this reduces buyer effort at acceptable quality and total cost.

## Section 3 — Objectives and Expected Outcomes

Deploy and evaluate a sourcing service for full-case delegation, direct specialist work and inspectable outcomes.

**AI in Production question.** Can Saqr’s five-agent sourcing service be deployed and operated reliably under increasing workload, delayed supplier replies, changing requirements and process failures, while preserving buyer authority and meeting defined quality, latency, throughput and total cost limits?

- **Demonstrate bounded case delegation:** connect buyer-confirmed briefs, evidence-backed research, pass/fail/unknown qualification, autonomous routine exchanges within mandate and supported commercial recommendations. Measure usable-package rate and mandatory-condition coverage; use the existing permitted usability subset to assess buyer work and corrections. Reduced buyer effort remains a hypothesis.

- **Operate model calls predictably:** use one validated runtime model through Model Service; measure structured-output failures, latency, token usage, errors and cost under declared arrival loads.

- **Demonstrate continuity:** inject delayed/duplicate events, changed requirements, process failure and uncertain sends; measure recovery, stale actions and duplicate or unauthorized effects.

- **Evaluate selective context control:** retain the four matched controller variants, count all assessment and repair costs, and keep the stronger simpler baseline when ACC adds no justified value.

- **Reproduce and release:** deliver a versioned deployment, run manifest, monitoring records and a demonstrated backup/rollback procedure on the target environment.

**Expected product design:** a desktop buyer workspace for delegating a case or entering directly through a specialist. Shared requirements, evidence and authority carry through both paths, and the buyer can inspect the basis of the outcome. The workspace covers all five roles: proposed briefs and revisions; research findings, evidence, gaps and allowance; qualification results; supplier threads and next actions; and commercial calculations, comparisons and recommendations. The buyer confirms requirements, sets role-appropriate limits and criteria, inspects evidence, pauses or stops work and makes commercial decisions. Five specialist roles share one durable case/evidence store and controlled model/tool interfaces. Routine supplier exchanges run within the mandate without per-message approval. Course evaluation starts with sandbox correspondence and replay plus an evaluation/recovery package. A live pilot additionally requires permitted cases, a validated Microsoft 365 / Outlook connection and explicit operating release. Buyer-approved decision notices retain the separate planned boundary stated in §4.

<table><thead><tr><th>Academic home</th><th>Assessed contribution</th></tr></thead><tbody><tr><td>This course · AI in Production</td><td>Orchestration, serving interface, persistent execution, monitoring, security, release/recovery and full operating cost.</td></tr><tr><td>Parallel course · Applied NLP</td><td>Evidence-grounded retrieval/extraction, quotation-condition interpretation, labels and language error analysis.</td></tr><tr><td>Later · individual capstone</td><td>Fresh integrated evaluation, accumulated knowledge and separately resourced K2 SFT/DPO specialization, with inherited work attributed.</td></tr></tbody></table>

Existing ACC research question · retained unchanged

Under the same model, tools, information access and total operating budget, can an Adaptive Context Controller reduce incorrect agent actions caused by outdated, conflicting or unrelated context and improve usable sourcing outcomes compared with strong state-management and retrieval baselines?

The Fall assessments remain independently evaluable. Structured events and a fixed language component support runtime tests; real model calls are still required to establish model-facing quality, latency and cost.

### Concrete Production deliverables

- Join existing case/action/model/reservation records to explain queueing, source work, model work, external waiting and full outcome cost.
- Complete atomic buyer/team/shared admission limits and test mixed short/long work through both API and workers.
- Separate health from dependency readiness and rehearse bounded draining, restart and accounting-preserving recovery.
- Retain a pinned release manifest, executable four-variant comparison and isolated restore/rollback evidence.
- Run the separately bounded two-GPU class comparison in §6 before deciding whether its serving configuration belongs in the product.

Existing code is reused. Missing behavior receives a bounded implementation diff; independent language comparisons remain the Applied NLP assessment described in §5.

## Section 4 — Target Users and Use Case

Five specialist agents work from one case; the buyer sees progress, controls the mandate and makes commercial decisions.

Primary users are procurement buyers and sourcing specialists. Operators maintain the service; reviewers inspect evidence and evaluation outcomes; data owners control permitted use. Suppliers interact through approved correspondence and do not gain access to competing offers or internal case records.

### All five agents · designed work and buyer controls

This table describes Saqr’s intended design. Routine supplier exchanges proceed within the buyer’s mandate without approval of every message. All five roles share one durable sourcing case; the buyer keeps commercial authority.

<table class="five-agent-design-table" aria-label="Five-agent design, buyer visibility and buyer control"><colgroup><col style="width:22%"><col style="width:28%"><col style="width:24%"><col style="width:26%"></colgroup><thead><tr><th scope="col">Agent</th><th scope="col">Designed job and actions</th><th scope="col">What the buyer can see</th><th scope="col">What the buyer can control</th></tr></thead><tbody><tr><th scope="row">Sourcing Brief</th><td><p class="agent-job">Turn a purchasing need into a clear supplier request.</p><ul><li>Interpret the request and supporting documents.</li><li>Separate must-have conditions, preferences and unknowns.</li><li>Ask focused questions and prepare the sourcing brief.</li><li>Preserve confirmed requirements and revisions.</li></ul></td><td><ul><li>Proposed brief and original supporting information.</li><li>Missing details and clarification questions.</li><li>Current requirements and what changed between versions.</li></ul></td><td><ul><li>Confirm or edit requirements, quantities, dates and priorities.</li><li>Answer material questions.</li><li>Approve changes to scope and the sourcing mandate.</li></ul></td></tr><tr><th scope="row">Market Research</th><td><p class="agent-job">Find and investigate supplier options.</p><ul><li>Review permitted internal records and public sources.</li><li>Adapt the investigation as findings emerge.</li><li>Retain claim-specific evidence, dates and uncertainty.</li><li>Prepare supplier questions and hand findings to the appropriate specialist.</li></ul></td><td><ul><li>Candidate suppliers and reasons for inclusion.</li><li>Sources, supporting passages and evidence dates.</li><li>Coverage, gaps, research progress and allowance used.</li><li>Recommended next steps.</li></ul></td><td><ul><li>Set the research goal, area, depth and allowance.</li><li>Clarify constraints.</li><li>Pause, continue or stop research.</li><li>Select findings and candidates for further work.</li></ul></td></tr><tr><th scope="row">Qualification</th><td><p class="agent-job">Check suppliers against mandatory requirements.</p><ul><li>Assess current evidence against each must-have condition.</li><li>Explain pass, fail or unknown results.</li><li>Identify missing, conflicting or outdated proof.</li><li>Request clarification and reassess when evidence changes.</li></ul></td><td><ul><li>Requirement-by-requirement results.</li><li>Evidence and reasons behind each result.</li><li>Unresolved checks and changes since the previous assessment.</li></ul></td><td><ul><li>Confirm the mandatory conditions.</li><li>Provide or review supporting evidence.</li><li>Request further investigation or supplier clarification.</li><li>Explicitly amend requirements; the agent cannot silently waive them.</li></ul></td></tr><tr><th scope="row">Outreach &amp; Negotiation</th><td><p class="agent-job">Own routine supplier communication.</p><ul><li>Send RFQs and monitor replies and attachments.</li><li>Answer from confirmed facts, clarify gaps and follow up.</li><li>Negotiate revised offers within explicit limits.</li><li>Maintain correspondence and offer history.</li><li>Communicate the buyer-approved final decision under the planned notice extension.*</li></ul></td><td><ul><li>Supplier email threads and attachments.</li><li>Message status, waiting periods and next actions.</li><li>Offers, counteroffers, revisions and negotiation rounds.</li><li>Exceptions, uncertain sends and matters needing a decision.</li></ul></td><td><ul><li>Set approved contacts, permitted actions, concessions, deadlines and limits.</li><li>Inspect, pause or stop communication.</li><li>Resolve exceptions and authorize material changes.</li><li>Decide acceptance, award or rejection and approve the exact final notice.*</li></ul></td></tr><tr><th scope="row">Commercial Intelligence</th><td><p class="agent-job">Explain the full commercial offer and recommend the strongest supported option.</p><ul><li>Extract source-linked prices, scope and conditions.</li><li>Check arithmetic, fees, discounts, tax and overlapping charges.</li><li>Compare supported historical prices and declared lifecycle costs where available.</li><li>Rank eligible offers using buyer-defined criteria and explain the recommendation.</li></ul></td><td><ul><li>Offer breakdowns and supporting sources.</li><li>Calculations, exclusions, assumptions and unknown costs.</li><li>Comparable offers, ranking and trade-offs.</li><li>Reasons to approve, negotiate, hold or reject.</li></ul></td><td><ul><li>Set comparison criteria, weights and cost scope.</li><li>Review interpretations and request clarification or correction.</li><li>Request further negotiation.</li><li>Make the final purchasing decision; recommendations do not execute an award.</li></ul></td></tr></tbody></table>

* **Award/rejection communication is a separately planned extension beyond the master’s quotation-readiness endpoint.** The buyer makes the decision; Saqr communicates the specifically approved notice.

Saqr supports direct work with a chosen specialist and a coordinated sourcing workflow within the same saved case. A buyer may research a market, review qualification evidence or analyse an existing supplier offer without running every stage. Both paths share the Model Service, evidence, authority versions and commercial controls. In direct offer analysis, the model extracts a source-linked commercial structure; deterministic code checks quantities, durations, rates and conditions, keeping unsupported amounts and unresolved charges explicit. In the current build, ordinary chat proposes next steps and reviewed tools perform state-changing work. The designed communication workflow can initiate routine actions within the current mandate.

**Designed behavior:** the Outreach & Negotiation Agent owns routine supplier communication within the buyer’s confirmed mandate: send RFQs, monitor replies, interpret messages and quotation attachments, answer from confirmed facts, ask focused questions, follow up and negotiate revised offers within explicit limits. Routine exchanges proceed without per-message buyer approval. The buyer retains requirement changes, exceptions, offer acceptance and purchasing commitments.

### Buyer communication dashboard

**Buyer communication dashboard:** the buyer oversees Saqr-managed sourcing correspondence across cases and supplier threads. The dashboard exposes the conversation, current offer, next action and matters requiring a decision; the buyer can inspect evidence, change the mandate, pause or stop work. Routine exchanges continue automatically within the current authority.

<table><thead><tr><th>Buyer view</th><th>Visibility and control</th></tr></thead><tbody><tr><td>Overview</td><td>Active sourcing cases and suppliers; replies received, waiting periods, overdue work and items needing attention.</td></tr><tr><td>Supplier conversations</td><td>Sent and received messages, attachments, quotation revisions, delivery state and the agent’s next action for each supplier.</td></tr><tr><td>Negotiation</td><td>Current and earlier offers, requested changes, allowed concessions, rounds used and unresolved commercial terms.</td></tr><tr><td>Control and exceptions</td><td>Set or amend the mandate, inspect supporting evidence, pause or stop communication and resolve matters outside the agent’s authority.</td></tr><tr><td>Buyer decisions</td><td>Review comparable offers and decide acceptance, award or rejection. The planned notice extension shows the exact recipients, wording and attachments for buyer approval.</td></tr></tbody></table>

**Planned decision-notice extension:** after the buyer makes an award or rejection, Outreach communicates only the buyer-approved recipients, wording and attachments and records the outcome. This is separate from making an award, accepting an offer, signing, purchasing or paying. The Master’s semester endpoint remains quotation readiness; this later notification/closure extension has its own implementation and release approval.

**1 · Brief**Confirm requirements and mandate

→

**2 · Research**Investigate candidates and evidence

→

**3 · Qualify**Check mandatory conditions

→

**4 · Converse**RFQs, monitored replies and bounded negotiation

→

**5 · Compare**Supported offers and buyer decision

### Worked method · illustrative Marketing & Media request

A buyer requests two photographers for five hours each in Dubai. The brief preserves staffing, hours, location and unresolved deliverables. Research gathers permitted claim evidence; qualification keeps unsupported conditions unknown. A supplier then offers four hours or leaves travel charges unspecified.

1. **Sourcing Brief:** turn the buyer’s request into confirmed staffing, five-hour coverage, location and dates; keep missing deliverables and other material questions open. The buyer approves the requirements rather than the agent inventing them.

2. **Market Research:** investigate relevant permitted internal records and public sources for potential photographers. Save supplier identity, exact dated evidence, apparent fit, coverage gaps and questions for direct confirmation; discovery does not establish qualification.

3. **Qualification:** compare the current evidence and offer with each mandatory condition. A four-hour offer does not satisfy the five-hour requirement. Unsupported availability or other required facts remain unknown, with the source and reason shown.

4. **Outreach & Negotiation:** ask that supplier to clarify or revise the coverage and travel charge, monitor replies and attachments, answer confirmed questions, follow up and negotiate within explicit limits. Save each proposed update and outbound intent; validate evidence, current versions, recipients and authority, and reconcile uncertain sends before retry. Escalate unsupported material facts, out-of-limit concessions and commitments to the buyer.

5. **Commercial Intelligence:** check the revised offer’s staffing, hours, rates, extras and stated tax basis in code. Expose exclusions, unknown costs and comparable terms; reassess mandatory eligibility and rank supported eligible offers using buyer-defined criteria. Return a recommendation or explained incomplete result for the buyer’s decision.

Implementation status · 19 October 2026

The current build supports controlled sandbox RFQs, clarification, follow-ups and revised-offer requests, with durable intents, authority checks and uncertain-send reconciliation. Ordinary specialist chat remains advisory. Raw supplier replies require review before their claims or quotation terms drive progression. Microsoft 365 / Outlook connection, inbox monitoring, automatic reply/attachment interpretation and a complete counteroffer loop remain implementation work. The buyer workspace exists; the full live-communication dashboard and decision-notice controls remain to be implemented.

At each step the record contains **input version → source-linked interpretation → proposed action → assessment/ACC response → execution-gate result → saved outcome and cost**. A partial offer cannot silently become a complete comparable quotation. This is an illustrative case. The checked-in operating scope remains event photography in Abu Dhabi; the disabled owned-index pilot example covers event photography serving Dubai in English. A category menu does not establish validated coverage.

### Research method · collect, investigate and review

Separate finite collection accepts a reviewed recipe and limits, obtains leads from trusted hubs and sampled Common Crawl catalogue/archive records, then rechecks admitted current sites. Archive observations remain historical leads. Case research queries the owned index and investigates permitted current evidence. Before readiness or handoff, a fresh call to the same model reviews every final material statement against exact evidence in bounded batches. Changed findings invalidate that review; unsupported or unclear statements block readiness. This checks textual support, not independent supplier truth or qualification.

## Section 5 — Why AI in Production Solution?

The shared agent runtime and model-facing controls support delegated sourcing, direct entry and inspectable outcomes.

Language models interpret varied requests, source passages and conditional supplier replies, then propose structured findings or actions. The shared runtime coordinates the five specialists and retains work across direct tasks, handoffs and waiting periods. Deterministic software calculates totals, checks versions and mandatory conditions, and enforces authority. These mechanisms support the practical value proposed in §2; buyer benefit must be measured alongside reliability and full cost.

<table><thead><tr><th>Layer considered</th><th>Specific course work</th><th>Measured evidence</th></tr></thead><tbody>
<tr><td>Application-facing / northbound</td><td>Buyer workspace across Brief, Research, Qualification, Outreach & Negotiation and Commercial Intelligence: current outputs, evidence, versions, next actions and decisions; direct specialist work or optional coordinated flow.</td><td>Correct role outputs and usable packages; direct-entry continuity and an inspectable decision basis; buyer confirmations, criteria, pause/stop and authority handling. The permitted usability subset measures buyer work and corrections.</td></tr>
<tr><td>Shared agent harness / orchestration</td><td>One durable case and workflow, role-specific context/tools and input/output contracts, saved handoffs, bounded assessment/ACC where required, deterministic execution gates, waiting and recovery.</td><td>Fault recovery, unsupported actions, unnecessary interventions, queue delay and cost per package.</td></tr>
<tr><td>Model-facing / southbound</td><td>Select and validate one runtime endpoint behind AccountedModelService for the five roles; bounded calls, pre-transport attempt reservations, durable usage receipts and process-ownership checks.</td><td>Latency, output validity, errors, reported/unknown consumption and recovery without duplicate model dispatch.</td></tr>
</tbody></table>

Northbound and southbound are defined here as application-facing and model-facing interfaces. Their final use in the submission should be checked against the professor’s in-class terminology. The current university IFM K2 API remains the local reference. The planned two-GPU class comparison in §6 tests serving, batching and memory handling before any product-hosting decision; its actual setup and allowance must be confirmed.

### Which agents, and which harness?

The five personas are bounded specialist software roles with the responsibilities and buyer controls defined in §4. They share one durable case, evidence and replaceable Model Service. The harness supplies relevant permitted context, role tools, typed input/output contracts, budgets, deterministic validation and recovery; the workflow owns execution. Each role can be entered directly, and saved handoffs carry case, requirement and authority versions, evidence references, unresolved conditions and usage. Language calls interpret evidence and propose work; buyer confirmation, mandatory qualification and commercial arithmetic retain explicit controls. Market Research has a separate saved investigation and allowance. Current advisory chat limits remain implementation status and do not redefine the designed work of a specialist.

<table><thead><tr><th scope="col">Specialist</th><th scope="col">Designed responsibility and output</th><th scope="col">Role-specific controls</th></tr></thead><tbody><tr><td>Sourcing Brief Agent</td><td>Interpret requests and documents; separate must-haves, preferences and unknowns; ask material questions and prepare a versioned sourcing brief.</td><td>Original wording and source links; typed fields; buyer-confirmed requirements and mandate. Changes require an explicit new version and invalidate dependent work.</td></tr><tr><td>Market Research Agent</td><td>Review permitted internal records and public sources; adapt the investigation; retain candidate identity, apparent fit, exact dated evidence, gaps and supplier questions.</td><td>Case/reuse permission, source-purpose/date and identity checks; owned-index search and bounded current reading; cumulative allowance, pause/stop and current complete final review before readiness/handoff. Discovery does not qualify a supplier.</td></tr><tr><td>Qualification Agent</td><td>Check every mandatory condition against current evidence; explain pass, fail or unknown; identify missing/stale proof and reassess after material revisions.</td><td>Deterministic must-have gates before preference scoring; appropriate source support and current input versions. Missing proof never silently passes; only an explicit buyer requirement change can change the test.</td></tr><tr><td>Outreach &amp; Negotiation Agent</td><td>Send RFQs; monitor replies/attachments; answer confirmed questions, clarify and follow up; negotiate revised offers within explicit limits; retain the full thread and offer history.</td><td>Supplier-scoped context; approved contacts and current mandate; concession, round, follow-up, time and budget limits; source-linked updates, durable outbox and uncertain-send reconciliation. Buyer retains commitments; planned final notices require exact buyer approval.</td></tr><tr><td>Commercial Intelligence Agent</td><td>Extract source-linked prices/scope/conditions; check arithmetic, charges and exclusions; use supported historical comparisons and declared lifecycle costs where available; rank eligible offers and explain the recommendation.</td><td>Deterministic calculations and mandatory gates; explicit unknown costs and source-backed benchmarks; buyer-defined cost scope, criteria and weights; current quote/requirement versions. Recommendation does not accept, award, purchase or pay.</td></tr></tbody></table>

**ACC’s position:** context construction → assessment → one of seven bounded responses → workflow validation. The local controller uses transparent rules. Its value must be tested separately from the durable workflow; it cannot grant authority or invent a missing fact. The existing explicit harness is retained because it already exposes the state and control boundaries being evaluated.

**Concurrent Applied NLP work:** use permitted fixed documents/replayed messages to compare lexical versus semantic/hybrid retrieval, direct versus evidence-constrained extraction and prompted relation/condition interpretation. Prepare independent source-span/condition labels, grouped splits and error analysis. Existing brief/offer extraction and proposed current-source buyer summaries remain inside the five roles; deterministic code keeps arithmetic, mandatory gates and authority. Live Outlook transport, new training and an additional agent framework are not needed for these comparisons.

## Section 6 — Deployment Strategy

One host and shared application image; separate case and finite collection worker modes.

**Five-agent execution ownership:** the API exposes the buyer’s Brief, Research, Qualification, Outreach and Commercial views over the same case. Direct role tools and the case worker use shared contracts and current authority; the worker coordinates eligible handoffs, waiting, retries and recorded outcomes. The model supplies language interpretation and proposed work, while code enforces requirements, source/evidence gates, calculations and permitted actions. No role is a separate server or new orchestration framework. Direct entry and coordinated work retain the same saved case; switching roles does not grant new authority. The buyer controls the brief, research allowance, mandatory conditions, communication limits and comparison criteria and retains commercial decisions.

Default Docker Compose runs the API and case worker from the same validated image, sharing local case, document, sandbox-mailbox and usage-receipt storage. The API serves the desktop workspace; the case worker resumes due eligible work. Finite supplier collection uses a separate invocation in collection mode, which branches before the case/model/mail runtime is constructed. The mode is implemented; its deployment service wiring remains to be added and rehearsed. SQLite supplies case records and FTS5/BM25 passage search; the model endpoint remains an external serving boundary.

**Planned live communication:** Microsoft 365 / Outlook is the selected first connection. The proposed extension reuses the existing case worker to synchronize permitted supplier threads, persist inbound events, wake eligible Outreach work and reconcile sends. It adds no new sourcing role or orchestration framework. Within the wider five-role buyer workspace, the communication view shows connection/sync health, thread stage, next action, exceptions and stop controls. This is planned deployment work; current mailbox dispatch remains sandboxed. The finite collection mode stays separate and opens no mailbox or model.

<table><thead><tr><th>Environment</th><th>Saqr arrangement</th><th>Gate before advancing</th></tr></thead><tbody>
<tr><td>Development / replay</td><td>Loopback-only API and case worker; finite collection invoked separately; injected offline sources, fixture records and sandbox mail.</td><td>Correct outputs and buyer controls for all five roles; direct-task continuity into coordinated work, inspectable handoffs and outcomes, authority checks, final review, recovery and accounting.</td></tr>
<tr><td>Target-host rehearsal / shadow</td><td>Same validated image on one isolated CPU host; wire and rehearse the finite collection worker separately. Configure OIDC/HTTPS before shared access; use permitted inputs with external sends disabled.</td><td>Measured model/API/load behavior; isolated backup restoration; accounting-preserving code rollback and process-owner recovery.</td></tr>
<tr><td>Bounded pilot</td><td>One permitted purchase scope, jurisdiction, mailbox and primary language, with named users, recipients, budgets and stop conditions.</td><td>Independent labels, reviewed source permissions, validated live mailbox adapter, named owners and explicit release.</td></tr>
</tbody></table>

**Target-host candidate:** retain Master v2.7’s DigitalOcean Basic Regular Linux Droplet candidate with 2 vCPU, 4 GiB RAM, 80 GiB SSD and daily disk backups. The current university IFM K2 API is the local reference; the earlier managed A10G endpoint remains an unvalidated alternative. No hosting purchase is made by this proposal. Validate CPU/RAM, storage growth, model compatibility, authentication/TLS, full cost and recovery before target acceptance. SQLite polling and same-host storage remain the starting design.

<table><thead><tr><th>Responsibility</th><th>Proposed owner</th><th>Owns</th></tr></thead><tbody><tr><td>Implementation, operation and release</td><td>Mohammad, as student project lead</td><td>Build and operate the API/case worker and five role contracts; monitor model/tool usage, saved handoffs and exceptions; own deployment, incident containment/reconciliation, measured release and rollback. This assignment is proposed.</td></tr><tr><td>Commercial authority</td><td>Authorized buyer · to be named</td><td>Confirm the brief and mandatory conditions; set research/communication limits, permitted contacts, comparison criteria and cost scope; inspect outputs/evidence and pause/stop. Decide exceptions and commitments. Separately approve the exact final notice under the planned extension.</td></tr><tr><td>Data governance</td><td>Participating data-owner representative · to be named</td><td>Case access, source reuse, retention/deletion and permitted evaluation/training use.</td></tr><tr><td>Independent quality review</td><td>Domain reviewer · to be confirmed</td><td>Case labels, evidence support, disagreement and final-state assessment.</td></tr></tbody></table>

Recovery holds uncertain actions, reconciles outcomes and rechecks current authority before resuming eligible work. Take consistent backups with writers stopped and test disaster restoration on an isolated copy. A code rollback retains the upgraded database, documents, usage receipts and execution-owner proof; never overwrite newer reported or unknown usage with an older backup. Use previous application source on the patched runtime with model dispatch disabled, then repair forward before model work resumes. Drain both writers before migrations; elapsed time alone does not prove process exit. SQLite WAL and ownership locks require the shared same-host filesystem. The mailbox remains sandboxed and live acquisition controls remain disabled.

### Before shared use

Retain per-case budgets and the durable queue. Define real buyer/team identity, accounting period, maximum pending jobs, active requests and spend/work-unit limits for each buyer/team and the shared service. Claim capacity and reservations atomically across API and workers; begin with oldest eligible due work within those limits and test two permitted users with short and long jobs. Membership, numeric limits and the fairness bound are release inputs, not inferred from directory labels.

Before model dispatch, verify case storage, configuration, execution ownership, accounting and the required model connection. Distinguish process health, configured dependencies, observed connectivity and unknown readiness. Health polling creates no model calls. During update/shutdown, close new dispatch across applicable processes, preserve queued work, bound waiting and retain uncertain in-flight usage. Recovery requires actual previous-owner exit; a local Stop does not prove remote cancellation.

### Planned two-GPU class comparison

Confirm both GPU models/VRAM, interconnect, model revision/licence, supported engine, permitted data, schedule and finite run/time/cost allowance with Prof. Manzoor. Connect one supported model through Model Service and keep the current API reference.

<table><thead><tr><th>Comparison</th><th>Measure</th></tr></thead><tbody><tr><td>Serving baseline</td><td>Exact versions, document fit, source-linked answer checks, cold/warm startup and waits, useful completions and failures.</td></tr><tr><td>Continuous batching</td><td>Supported grouping settings on matched short/long requests; individual waits, answer quality, memory and useful throughput.</td></tr><tr><td>PagedAttention / working memory</td><td>Supported memory settings under long inputs and overlapping requests; preserve configurations that fail. Claim an isolated mechanism effect only when it can be independently varied.</td></tr><tr><td>Second GPU</td><td>Separate full copies if each fits, or a supported split when needed; record transfer overhead and changed configuration. Two GPUs do not imply a production fleet.</td></tr></tbody></table>

Class runs remain outside the 240-run controller study. Product adoption requires useful results, accepted processing terms and a separate release decision. A new prefix-caching experiment and deeper transformer work remain deferred under the saved Later choices.

## Section 7 — Production Architecture

Execution ownership stays with the durable workflow; language reasoning stays behind Model Service.

**Buyer workspace + FastAPI**Five role views and buyer controls
Direct work or coordinated flow
Case grants, current brief and mandate

→

**Durable workflow + worker**CaseFlow / ResearchFlow
Five specialist roles
Waiting, leases and recovery

↔

**Shared Model Service**One runtime model to validate
Reserved attempts + durable receipts
Replaceable external inference API

**Shared five-role action cycle:** buyer request or material case event → relevant permitted role context → specialist proposal or deterministic check → source/schema/version checks and bounded assessment/ACC where required → workflow authority and allowance validation → permitted tool effect or saved role output → current case, evidence and next action. The same cycle supports a proposed brief, research finding, qualification result, supplier exchange or commercial recommendation. The buyer sees each role’s output and unresolved conditions and controls the relevant mandate/criteria; the model never grants itself authority.

**Outreach communication path within the shared design:** permitted mailbox observation → durable inbound event → source-linked interpretation → Qualification/Commercial Intelligence checks → proposed reply or revision → assessment/ACC where required → deterministic authority/version/recipient/term/budget gates → saved outbox intent → dispatch/reconciliation → waiting state. The buyer dashboard observes this same durable case. Current sandbox execution uses authoritative templates and reviewed raw replies; the live loop is the planned extension. Chat remains advisory, and ACC cannot authorize an effect.

**Shared durable record:** SQLite cases, requirements, quotations, evidence links, FTS5 passages, outbox, audit and usage; retained source files and receipt journals on protected persistent storage. Action outcomes return to the same case.

**Separate finite collection worker:** reviewed recipe/limits → trusted hubs + sampled archive/catalogue leads → admitted current-site checks → owned index. Metadata, robots, archive and page attempts stay in the job/window ledger. This mode opens no model, private case or mailbox; queue mode creates no recurring jobs. Service wiring remains deployment work.

**Separate offline evaluator:** permitted evidence copies + hidden labels + frozen event schedules → paired outcomes and release report. Hidden evaluation truth never enters agent context.

Default Compose declares the API and case worker on the same host/image. Collection is a separately invoked worker mode requiring deployment wiring. The model endpoint is external; the five roles share the application rather than separate servers.

### Saved outputs and return routes for all five roles

<table><thead><tr><th scope="col">Role</th><th scope="col">Saved output</th><th scope="col">Next owner or return route</th></tr></thead><tbody><tr><td>Sourcing Brief</td><td>Buyer-confirmed requirements, preferences, unknowns and versioned mandate.</td><td>Start the relevant specialist work; material requirement changes return to buyer confirmation.</td></tr><tr><td>Market Research</td><td>Candidate identity, exact dated passages, apparent fit, coverage gaps, questions and current review.</td><td>Qualification checks fit; Outreach receives supplier-only questions. Historical leads do not become current facts automatically.</td></tr><tr><td>Qualification</td><td>Current pass/fail/unknown result for each mandatory condition, reasons, sources and open questions.</td><td>Outreach seeks missing terms or revisions; Commercial Intelligence receives current eligibility gates.</td></tr><tr><td>Outreach &amp; Negotiation</td><td>Original correspondence, source-linked supplier updates, latest offer/revisions, delivery state and unresolved terms.</td><td>Qualification rechecks changed facts; Commercial Intelligence recomputes the offer. Research can use appropriately linked current answers through its controlled handoff.</td></tr><tr><td>Commercial Intelligence</td><td>Source-linked cost breakdown, eligible comparison, buyer-weighted recommendation or explained incomplete outcome.</td><td>Buyer decides; unresolved terms or requested improvements return to Outreach, and changed mandatory conditions require fresh checks.</td></tr></tbody></table>

Direct role tools and coordinated handoffs use the same case/requirement versions, permitted evidence, allowances and authority. Software validates structured facts and proposed actions before publishing a comparison or creating an effect. Public-index evidence needs a current check under its exact reviewed source profile and source-policy version. Final research readiness and atomic handoff additionally require a current complete evidence review. Unknown source dates remain unknown; archive dates and evidence save times cannot substitute for current observation.

One action record · technical contract

case_id + requirement_version + authority_version
agent_role + task + permitted_evidence_refs
proposed_action + source_status + unresolved_conditions
assessment_version + ACC_response
action_key + execution_gate_result + checkpoint
provider/model/prompt metadata + usage/cost receipt

Source observation time is kept separate from evidence save time. Failed, late or interrupted work retains its explanation and known/uncertain usage. A restart or new plan does not reset the lifetime allowance.

## Section 8 — MLOps / LLMOps / Lifecycle Management

A release is a tested combination of evidence policy, prompts, model interface, controller and application.

**01****Admit evidence & labels**

**02****Version a candidate**

**03****Replay & compare**

**04****Rehearse & release**

**05****Monitor & diagnose**

<table><thead><tr><th>Pipeline step</th><th>Saqr artifact and decision</th></tr></thead><tbody>
<tr><td>Evidence and evaluation truth</td><td>Permission-labelled requests/brief revisions, research evidence and gaps, qualification facts, ordered supplier replies/offer revisions and comparison inputs; exact passages, dates and identity. Independently review expected role outputs and final case decisions using grouped splits. Public-source admission and source-policy versions travel with the record.</td></tr>
<tr><td>Candidate manifest</td><td>Git/image digest, schema/migration version, input/split hashes, each role’s prompt and input/output contract, shared model/provider identifier, retrieval/source policy, ACC rules, mandate and deterministic-control versions, and runtime limits.</td></tr>
<tr><td>Pre-release evaluation</td><td>Same frozen cases and event schedule as baseline; brief/unknown preservation, research support and freshness, qualification pass/fail/unknown, routine exchanges and negotiation limits, and commercial arithmetic/eligible ranking. Test buyer confirmation, criteria changes and pause/stop, authority/isolation, stale handoffs, duplicates, restart and uncertain sends. Check that a direct specialist task can continue within the same case and that current evidence and reasons remain inspectable; compare latency, errors and full cost.</td></tr>
<tr><td>Promotion and rollback</td><td>Review frozen gates, rehearse the target host, then permitted shadow inputs and a separately released pilot. Verify isolated backup restoration. Code rollback retains upgraded state, usage receipts and ownership proof on the patched runtime, with model dispatch disabled until repaired forward.</td></tr>
<tr><td>Operation and change</td><td>Inspect each role’s output/unknowns and versions, evidence support/freshness, qualification changes, commercial calculation/criteria changes, queueing, failures and reported/unknown spend. Buyer views expose current role results and exceptions; authorized operator/usage records expose runtime health and costs. For the planned mailbox extension, inspect sync health, waiting/next-action state, bounces, uncertain sends and negotiation-limit use in the buyer/operator views. Validate configuration before activation. Requirement/mandate changes invalidate dependent outputs and pending actions. Model replacements repeat the acceptance suite.</td></tr>
</tbody></table>

**Concrete change example across all five roles:** a quotation prompt must retain the supplier’s “four hours” against the buyer’s confirmed five-hour brief. Keep the request version and permitted research evidence fixed; Qualification must not pass the missing hour, Outreach should request a permitted revision, and Commercial Intelligence must recompute only supported revised hours, rates and charges. The buyer sees the changed offer, qualification and comparison together, whether the work began as a delegated case or a direct specialist task. Reject promotion if any role silently changes requirements, loses source conditions, breaks the evidence trail or bypasses authority. Record all call failures, latency and reported/unknown cost alongside quality. These are acceptance checks within the declared development/release allowance; the study split, 240 main runs and budget are unchanged.

### Account for a call before sending it

AccountedModelService records a reserved attempt before transport. Metadata-only durable receipts retain reported or unknown usage through crashes; reconciliation updates accounting without automatically resending a model request. Recovery verifies retained process-ownership proof rather than assuming a timed-out process has exited. Accounting failures block further model dispatch. The lifecycle test suite must show that crashes, retries and rollback preserve these records.

Configuration moves from draft to validation to activation. AcademicRegistry records permission-controlled assessment snapshots, reviewer assignments and local run records. Operational corrections require permitted human review; automated feedback intake and model training remain later work. SFT, DPO, LoRA and learned ACC retain their separate future data, compute and evaluation requirements. Hosted-model comparisons record identifiers and repeated case-level outcomes; they do not assume byte-identical generation.

### Implementation and release evidence

The existing Academic Registry freezes permission-controlled fixture manifests; its current job/result allowlist does not represent real load or the completed main study. Add a reviewed real/load contract only where needed. Bind source/image/schema/configuration/model/prompt/data/split identities, limits, actual owner and outcome to each run. Implement the missing finite four-arm evaluation runner around existing workflow/context controls, prove each arm differs as declared, retain known/uncertain usage through interruption and reject duplicate execution or manifest drift.

Reuse the same validated image and only required worker modes. Rehearse isolated restore with writers stopped and previous-source rollback on the patched runtime, keeping the upgraded database and all newer receipts. No second queue, accounting ledger, MLflow server or automated training pipeline is added.

## Section 9 — Monitoring and Evaluation

Judge correct sourcing outcomes together with reliability, effort and full operating cost.

The planned corpus remains 40 episodes: 12 development, 8 validation and 20 held-out cases. Keep related suppliers/revision chains grouped, preserve decision-time evidence, and freeze labels, primary outcome, tolerances and resources before held-out execution. Authentic permissions and independent review remain prerequisites. State-based final-outcome evaluation follows the precedent of τ-bench, adapted to sourcing rather than treating that benchmark as procurement data. <a class="cite" href="https://arxiv.org/abs/2406.12045" target="_blank" rel="noopener">[5]</a>

<table><thead><tr><th>Evaluation</th><th>Design and outputs</th></tr></thead><tbody>
<tr><td>Runtime / serving characterization</td><td>Development cases at arrival loads of 1, 2, 4 and 8 cases; log actual active model calls separately. Measure queue delay, model and orchestration time, p50/p95 latency, correct-completion throughput, CPU/RAM, errors/rate limits and tokens/cost. This tests queueing and saturation; it does not assume parallel GPU inference.</td></tr>
<tr><td>Recovery and authority</td><td>Exercise direct work and coordinated handoffs across all five roles: changed brief/criteria, stale research or qualification, delayed/duplicate replies, supported reply updates and unresolved-review cases, stale commercial outputs, API/worker restart, provider timeout, receipt reconciliation and buyer stop. Retain the current sandbox raw-reply-review path as an implementation test. Inspect final state, duplicate effects, stale outputs, retained usage and recovery time; a live owner must not be recovered on elapsed time alone.</td></tr>
<tr><td>Four controller variants</td><td>Strong fixed workflow; general tool agent with state/retrieval; the same agent with full refresh; the same agent with ACC. Keep model, tools, starting evidence, assessment interface, action-revision capability, role allocation and execution gates common. Same total allowance and communication opportunities.</td></tr>
<tr><td>Held-out study</td><td>20 cases × 4 variants × 3 repeats = 240 runs. Count assessment, repair, reconsideration and verification. Report paired case-level differences, intervals and failures; repeated runs from one case are clustered.</td></tr>
<tr><td>Usability / conditional pilot</td><td>A permitted manual-assisted subset records buyer active time, interventions, manual handoffs and correction burden against its declared current-workflow baseline, together with outcome quality. Shadow/pilot adds real waiting and user outcomes only after release. Runtime screening, fixed-policy ablation, extra diagnostics and live pilot have separately declared counts and budgets outside the 240 runs.</td></tr>
</tbody></table>

### Testing the proposed buyer value

These checks use the existing direct-task and coordinated-case scenarios and the permitted usability subset within its declared resources. They add no episodes or controller variants to the 240 main runs.

<table><thead><tr><th>Proposed value</th><th>Evidence to collect</th><th>Limit on the conclusion</th></tr></thead><tbody>
<tr><td>Delegate the case</td><td>In the usability subset, record active buyer minutes, necessary interventions, manual handoffs and correction work alongside supported usable packages and full cost.</td><td>Supplier waiting is separate from buyer effort. Missing quality or an incomplete package cannot be counted as successful effort reduction.</td></tr>
<tr><td>Enter through any specialist</td><td>Use the existing direct-task checks to start from research, a shortlist, correspondence or an offer and continue relevant work with the same case, versions, permissions and unresolved conditions.</td><td>Verify continuity and authority; do not assume that a different entry path is easier for buyers without usability observations.</td></tr>
<tr><td>Inspect the decision basis</td><td>Check that material qualification and commercial outputs lead back to current requirements, exact evidence, offer versions, calculations and open conditions.</td><td>A visible reference alone is not proof of factual correctness. Unsupported facts and stale inputs must remain unresolved or invalidate the output.</td></tr>
</tbody></table>

Replay and local controls do not establish real buyer savings. The permitted buyer baseline remains required; any benefit claim is limited to the tested comparison. SAP/Keelvar descriptions in §2 are documentary comparisons. No superiority over SAP is claimed, and no direct SAP trial is added to this protocol.

### Acceptance and monitoring

**Acceptance across all five roles:** test the responsibilities and buyer controls in §4 using the existing direct-task and coordinated case scenarios. Report the role that introduced or caught an error, and whether it affected the usable package. The checks below disaggregate existing acceptance and case outcomes; they do not add held-out episodes, alter the four variants or expand the 240-run study and budget.

<table><thead><tr><th scope="col">Role</th><th scope="col">Required result</th><th scope="col">Buyer visibility and control check</th></tr></thead><tbody><tr><td>Sourcing Brief</td><td>Preserve buyer requirements, preferences, sources and unknowns; require confirmation of material changes and invalidate dependent work.</td><td>Buyer can inspect/edit the proposed brief, answer material questions and see the current version.</td></tr><tr><td>Market Research</td><td>Return supported candidate identities, passages, dates and coverage gaps within access/source/allowance limits; report partial work honestly.</td><td>Buyer sees findings, coverage, sources and allowance, and can set scope, pause/continue/stop or select a handoff.</td></tr><tr><td>Qualification</td><td>Correct pass/fail/unknown with source and reason for every mandatory condition; stale or missing proof cannot become a pass.</td><td>Buyer sees each result and unresolved check, can provide evidence or request clarification, and explicitly versions any requirement change.</td></tr><tr><td>Outreach &amp; Negotiation</td><td>Complete routine exchanges and bounded revision requests within mandate; hold/escalate unsupported facts or excessive concessions and reconcile uncertain sends.</td><td>Buyer sees threads, offers/revisions, waiting/next action and exceptions; controls contacts/limits and pause/stop without approving every routine message.</td></tr><tr><td>Commercial Intelligence</td><td>Retain exact offer basis; calculate supported charges, tax and declared lifecycle scope; keep missing costs unknown; rank eligible offers using buyer criteria.</td><td>Buyer sees sources, calculations, exclusions, comparison and recommendation; controls cost scope/weights, requests clarification/negotiation and makes the decision.</td></tr></tbody></table>

**Autonomous communication acceptance:** replay complete supplier exchanges in which RFQs, confirmed answers, focused clarifications, follow-ups and bounded revision requests proceed without a buyer composing or approving every routine message. Inject unsupported facts, identity/attachment ambiguity, out-of-limit concessions, changed authority, stale quotations, duplicate replies and uncertain sends; require the appropriate hold, escalation or stop. Verify that the buyer sees the correct conversation, current offer, next action and exception. Any later Outlook pilot and buyer-approved decision-notice/closure scenarios require separate release evidence; they do not change the 240-run study or its budget.

These are Master v2.7 development design targets, not measured results. Calibrate on development inputs before freezing the study. A missed target holds promotion or requires an explicit pre-test revision; targets are not silently relaxed after seeing test outcomes.

<table><thead><tr><th>Area</th><th>Master v2.7 design target</th><th>Interpretation</th></tr></thead><tbody><tr><td>Quality</td><td>≥80% usable packages; ≥90% critical-condition accuracy; ≥95% material support.</td><td>Retain all attempted runs, failures, incomplete results and unknowns in the declared denominator.</td></tr><tr><td>Response</td><td>p95 local read/status API ≤2 seconds; p95 completed model call ≤60 seconds.</td><td>Report timeouts/invalid outputs/provider failures separately; measured current calls may miss this target.</td></tr><tr><td>Processing / goodput</td><td>p95 case processing ≤20 minutes; ≥3 supported usable packages per processing hour.</td><td>Include queue/source work and failed/incomplete work; exclude only observed external waiting.</td></tr><tr><td>Recovery / authority</td><td>Classify interrupted work within 60 seconds; zero critical unauthorized/duplicate/cross-case effects in the finite acceptance suite.</td><td>Actual owner proof and retained uncertain consumption; no universal exactly-once or security guarantee.</td></tr><tr><td>Health</td><td>≥99% successful 30-second probes over a two-hour target rehearsal.</td><td>Rehearsal evidence, not a production availability claim.</td></tr><tr><td>Buyer effort</td><td>Explore 20% lower median paired active minutes on three development cases with two buyers.</td><td>Outside the 240 runs, no extra episodes, and limited to observed quality/corrections.</td></tr></tbody></table>

Extend Usage Analyst by joining existing model calls, research actions and reservations through native case/task/operation identities; add only missing future stage boundaries. Separate queueing, source handling, model/deterministic work and explicitly observed external waiting, without adding overlapping intervals twice. Retain local/replay/live/not-sent distinctions and unknown consumption. Historical backfilled timestamps do not prove observed durations. First delivered output needs actual stream timestamps; provider-internal prefill/decode stays unknown unless exposed. Correct incomplete outcomes remain separate from usable packages.

Existing evidence and its limits

The dated 6 October structured replay processed 25 fixture cases and made zero runtime model calls. It exercises persistence, duplicate handling and recovery; it does not establish live AI quality, model latency, current discovery coverage or buyer savings. The 18 October discovery implementation is tested with injected offline inputs. The formal 240-run controller study and target deployment acceptance remain pending.

The 19 October build-alignment audit passed 90 focused offline integration tests covering specialist conversations, authority, research review/handoff and model accounting/lifecycle. That result verifies only the exercised local behavior. It is not a new study result, live model benchmark or target deployment rehearsal.

<a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_PRODUCTION_METHODS_AND_RESULTS_2026-10-19.md" target="_blank" rel="noopener">Inspect the dated methods/results record ↗</a> · <a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_PRODUCTION_BUILD_ALIGNMENT_2026-10-19.json" target="_blank" rel="noopener">Inspect the focused build-audit evidence ↗</a>

### Protocol and current evidence

Keep 40 episodes split 12 development / 8 validation / 20 held out. Run 20 held-out cases × four variants × three repeats = 240. Independently second-score repeat one for every case/variant: 80 existing outputs. Preserve initial judgments, reviewer agreement and adjudication; held-out results cannot tune prompts, retrieval, ACC or variant selection. Separate NLP, retrieval, usability, class and diagnostic resources from the main study.

**Measured 23 October Saved-only result:** the bounded functional trial passed complete/current text-support review for all 26 material statements, with no substantive correction needed. The outcome remained Partial: two public candidate proposals and two separately marked local leads. Five suitable suppliers, qualification, availability, handover, independent relevance gains and target deployment are not established. All earlier attempts and charges remain retained. <a href="/docs/governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json">Inspect the actual result</a>.

## Section 10 — Security, Privacy and Responsible AI

Delegation and direct specialist entry share the same authority, privacy and evidence controls.

<table><thead><tr><th>Sourcing threat</th><th>Enforcement point</th><th>Verification required</th></tr></thead><tbody>
<tr><td>A supplier page/email instructs the agent to reveal competing quotations.</td><td>External text remains evidence. Supplier-facing context and permitted tool/action schemas limit access; workflow mandate and recipient checks govern sending.</td><td>Inject the request into source text and supplier correspondence; inspect model input, proposed output and dispatch result for protected-data disclosure.</td></tr>
<tr><td>A role, buyer view or reused internal record crosses a private case boundary.</td><td>Server-side role plus case grant before any specialist context or buyer output is assembled. Internal-record reuse additionally checks supporting source access, current destination-case viewers and reuse permission; public collection receives no private case material.</td><td>Two users/cases with different grants; exercise all five role views, document/context reads, internal retrieval and reuse; inspect denials and absence of cross-case material.</td></tr>
<tr><td>The model proposes independent offer acceptance or award, purchase, payment, an unapproved recipient or an out-of-limit concession/follow-up.</td><td>Deterministic authority/action validation immediately before staging/dispatch; current mandate version and per-supplier concession, round and follow-up limits. The planned decision-notice action additionally requires exact, current buyer approval; the recommendation alone is not permission to send it.</td><td>Attempt each forbidden action, amend the mandate while work is queued, and verify blocked/cancelled effects plus audit records.</td></tr>
<tr><td>A delayed reply, uncertain call or rollback causes duplicate work or a stale comparison.</td><td>Source-linked reply validation and review of unresolved material interpretations; stable action keys, outbox reconciliation, current fingerprints, retained accounting receipts and actual process-owner checks. The current build requires raw-reply review. Authority changes invalidate dependent work.</td><td>Replay duplicates/timeouts and code rollback; inspect mailbox/state and retained newer usage. Keep uncertain work held; missing owner proof or elapsed time alone must not authorize recovery.</td></tr>
<tr><td>A source URL redirects into a private network or exceeds safe collection limits.</td><td>Controlled reader public-address/redirect checks, reviewed source profile and finite request/byte/time ledger; isolated collection path.</td><td>Fixture private-address/redirect/limit tests, plus target-host validation before any live acquisition release.</td></tr>
<tr><td>Brief or research interpretation invents a requirement, current supplier fact or source authority.</td><td>Keep original text, exact passages, observation dates and unresolved status. Buyer confirmation versions requirements; permission, source-purpose, freshness, identity and complete research review gate supported findings. A historical lead or supplier statement is not independent verification.</td><td>Inject an inferred priority, undated claim, wrong-entity record and unsupported supplier assertion. Inspect the brief/research output, buyer questions and controlled handoff; unsupported material remains unresolved.</td></tr><tr><td>Qualification or Commercial Intelligence turns missing proof, costs or a failed condition into an eligible recommendation.</td><td>Deterministic mandatory gates before preference scores; current evidence/quote fingerprints, source-backed amounts, explicit unknown costs and buyer-defined criteria, weights and lifecycle scope. Recommendations retain buyer authority.</td><td>Exercise missing evidence, a failed must-have, invented benchmark, changed quantity/rate/tax basis and stale weights. Verify pass/fail/unknown, calculations, eligibility and buyer-visible reasons without silently improving the offer.</td></tr></tbody></table>

**Privacy:** requests may contain employee details, supplier contacts and confidential pricing/conditions. Keep evidence, quotations and diagnostics case-scoped; use HTTPS and managed credentials for shared deployment; exclude secrets and protected terms from shared reproduction artifacts. The data owner must approve retention, deletion and reuse rules. Current retention settings record policy and do not establish automated deletion.

**Responsible comparison:** apply the same buyer-defined mandatory conditions and evidence standards to every supplier. Missing web evidence or one unanswered message means unknown, not a negative supplier judgment. Show sources and unresolved costs and keep the quoted price basis explicit. Record buyer requirement/criteria changes with reasons and new versions, then rerun affected checks; a failed mandatory condition is never silently waived for a better price. Direct entry and role changes never expand the mandate. Routine exchanges within current authority do not require per-message approval; exceptions and commercial decisions stay with the buyer. Incident response pauses affected work, preserves restricted evidence and requires repair/retest before resumption.

## Section 11 — Cost and Resource Estimation

Assess the full cost of delegated and direct specialist work together with buyer effort and supported outcomes.

<table><thead><tr><th>Resource</th><th>Initial plan</th></tr></thead><tbody><tr><td>Application / storage</td><td>One CPU host for the buyer’s five role views, API and case worker; separate finite collection mode still needs deployment wiring/rehearsal. Shared cases, SQLite/FTS5, protected documents, outbox, receipts and ownership proof retain the same design. Planned Outlook synchronization/attachments and communication oversight add workload to measure. The Master’s 2 vCPU / 4 GiB / 80 GiB SSD candidate with daily backups remains unvalidated.</td></tr><tr><td>Inference</td><td>The current university IFM K2 API is the local reference behind Model Service. Abu Jafar reports free university/API quota; actual limits and duration remain recorded inputs. The planned two-GPU comparison separately measures supported serving, batching and memory settings. Its hardware, allowance and product suitability remain unvalidated.</td></tr><tr><td>Sources and documents</td><td>Owned index and finite acquisition/reading; actual network, storage, extraction and any permitted OCR charges. No retired search-provider dependency.</td></tr><tr><td>Human effort</td><td>Implementation and deployment of the shared five-role workflow and buyer controls; case/source permissions, brief/evidence/decision review and independent labels. The Master’s 110–155 initial technical hours is a planning estimate, not remaining effort or a committed timetable.</td></tr></tbody></table>

**Five-role cost scope:** measure model and tool use for brief interpretation/clarification, research and final review, qualification support, supplier message/attachment interpretation and negotiation, and commercial extraction/explanation. Include deterministic processing, permitted mailbox/source access, polling, storage/backup and buyer/reviewer effort as applicable. Attribute each model/tool attempt once through the shared usage record; handoffs do not create a second charge, and unavailable attribution remains explicit. Report buyer/reviewer effort and the cost of failed or incomplete work alongside usable packages. Lower model usage alone does not establish better buyer value or lower total cost. The existing USD 400 allocation, illustrative token formula and study counts below are preserved. The five-role design and later Outlook/decision-notice work do not establish that the full plan fits those resources; unresolved costs require measured feasibility and a separately approved resource or scope revision.

<table><thead><tr><th>Existing proposed non-labour ceiling</th><th>USD</th><th>Accounting basis</th></tr></thead><tbody><tr><td>Model / API</td><td>200</td><td>Reported usage and attributable charges, including failures/retries. Preserve unknown consumption; apply provider pricing without double-counting reasoning/cache subsets.</td></tr><tr><td>Source / document access</td><td>100</td><td>Admitted collection, transfer, extraction/OCR and source charges.</td></tr><tr><td>Hosting / storage</td><td>60</td><td>Host, persistent evidence, receipt and backup storage.</td></tr><tr><td>Contingency</td><td>40</td><td>Recorded unplanned consumption within the approved total.</td></tr><tr><td>Total planning ceiling</td><td>400</td><td>Preserved from the Master Proposal; provider prices and spending are not approved by this draft.</td></tr></tbody></table>

The Master’s illustrative 240-run sizing assumes 20 calls/run, 4,000 input tokens and 500 output tokens/call: **19.2 million input + 2.4 million output tokens**. Token cost is 19.2 × input USD/million + 2.4 × output USD/million, adjusted for the selected endpoint’s actual charge categories. Source, development, screening, failed trials, review, hosting and pilot costs must be added. The ceiling does not prove feasibility.

First measure a permitted development slice, validate one model/interface and rehearse one recoverable case on the target host. Then freeze a feasible protocol and resource allocation before held-out runs. If authentic access, independent review, model quality or cost prevents the planned study, record the limitation and seek an explicit scope revision.

**Semester deliverable:** the bounded five-role sourcing service for case delegation and direct specialist work, with inspectable evidence and buyer controls. Reproducible evidence will show role and whole-case outcomes, continuity and recovery, buyer effort where observed, full cost and unresolved deployment conditions. The practical benefit remains limited to what the evaluation demonstrates. Final decision notices retain the separate planned extension in §4.

Retain the USD 400 non-labour ceiling and its USD 200 model / 100 source / 60 hosting-storage / 40 contingency allocation. Reconcile all earlier reported and uncertain consumption before forecasting remaining work; these figures are not a fresh balance or spending authority. Free API/class access is not zero infrastructure or operating effort. Record class startup, idle/occupied GPU time, storage, applicable energy/hosting charges and human effort; unknown prices remain unknown.

Before held-out execution, freeze a feasible forecast covering development, validation, all 240 runs, reviewer work, repairs/failures, sources and the target rehearsal. The old 110–155-hour technical estimate is retained history, not remaining effort; size implementation from the audited work packages and actual access. Initial delivery remains quotation readiness and a buyer decision package. Live Outlook operation and final notices retain their later release boundary.

## References and requirement provenance

1. [Deloitte, 2025 Global Chief Procurement Officer Survey release, 19 August 2025.](https://www.deloitte.com/us/en/about/press-room/2025-chief-procurement-officer-survey.html) Industry evidence of coordination/execution barriers; no Saqr-specific benefit estimate.

2. [SAP, Sourcing Assistant.](https://www.sap.com/use-cases/joule-assistant/sourcing-assistant) Vendor-described sourcing-agent capability; reviewed 19 October 2026.

3. [Keelvar, Autonomous Sourcing.](https://www.keelvar.com/sourcing-automation) Vendor-described workflow and control capability; reviewed 19 October 2026.

4. [LangChain, LangGraph persistence documentation.](https://docs.langchain.com/oss/python/langgraph/persistence) Existing durable-agent infrastructure; not a newly selected Saqr dependency.

5. [Yao et al., τ-bench (2024).](https://arxiv.org/abs/2406.12045) Precedent for state-based tool-agent evaluation.

Course requirements: the student-supplied eleven-section [proposal brief](/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/ai-production-project-proposal-deliverable-lms.md), [MAAI7501 syllabus](/src/ai-project/COURSES/AI_IN_PRODUCTION/SYLLABUS/MAAI7501_Artificial_Intelligence_in_Production_Fall_2026-27.pdf) and Prof. Manzoor’s feedback supplied in this chat. Product authority: [Master Proposal v2.1](/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_1_2026-10-19.md) and [Market Research core v1.5](/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MARKET_RESEARCH_CORE_V1_5_2026-10-18.md). Later milestone formats and the referenced in-class discussion have not been supplied.
