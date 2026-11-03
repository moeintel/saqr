# SAQR

Project proposal · Master successor v3.1 · 3 November 2026

AI in Production · Prof. Manzoor · Fall 2026

Mohammad Abu Jafar

Formal research title: Autonomous Supply Market Research and Commercial Sourcing.

## 1. Executive Summary

Saqr helps procurement buyers research suppliers, check suitability, obtain quotations and compare offers. Four specialist roles share one saved case, its evidence and the buyer’s instructions. Buyers can delegate the case or enter through a specialist, for example to analyse an existing offer. The intended result is a supported shortlist, comparable quotations, checked calculations and a recommendation—or a clear account of the evidence still missing.

**One product, two phases** ([Figure 1](#fig-1)). Phase 1 is the AI in Production proposal: build, deploy, operate and evaluate the four-role service. Applied NLP supplies its retrieval and language capabilities; its separate assessment retains its own protocol and attribution. The Adaptive Context Controller (ACC) is a secondary, rule-based repair experiment within the service; its incremental benefit must be demonstrated. Phase 2 is a conditional roadmap for live engagement, tested knowledge reuse and model specialization.

The immediate setting is event photography in Abu Dhabi, using English documents and one bounded purchase specification per case. Semester communication uses replay and a sandbox. The endpoint is quotation readiness and a buyer decision package. The buyer retains material changes, exceptions and commercial commitments.

The proposed contribution is evidence about whether this service can maintain correct results, buyer authority and acceptable performance and cost under changing requirements, delayed replies and failures. A 40-episode corpus supports development, validation and a planned 240-run comparison. Neither independent sourcing quality nor ACC benefit has yet been established.

<figure id="fig-1"><img src="/src/ai-project/assets/proposal-artwork/reference-v3.0/phases.svg" alt="One product, two phases. Assessment boundaries remain distinct."><figcaption>Figure 1. One product, two phases. Assessment boundaries remain distinct.</figcaption></figure>

## 2. Problem Definition and Opportunity

Buyers must reconcile requirements, supplier evidence, correspondence and changing offer terms. Repeated follow-up can consume time or leave decisions based on incomplete information. The scale of this problem for Saqr’s intended users has not yet been measured.

Deloitte’s 2025 survey of more than 250 chief procurement officers across 40 countries identifies siloed working (57%) and execution capability (40%) as barriers to value delivery. It supports the broader coordination problem, not a measured Saqr benefit. [[1]](https://www.deloitte.com/us/en/about/press-room/2025-chief-procurement-officer-survey.html)

| Existing product | Documented overlap with Saqr |
| --- | --- |
| SAP Ariba Sourcing Assistant | Intent understanding, supplier discovery, event creation, bid analysis, policy-based counteroffers and award recommendations. [[2]](https://www.sap.com/uk/use-cases/joule-assistant/sourcing-assistant) |
| Keelvar Autonomous Sourcing | Intake, supplier selection, event creation, bidding and award under buyer-defined rules. [[3]](https://www.keelvar.com/sourcing-automation) |

Saqr must test a bounded evidence gap: whether the intended buyers can obtain supported usable packages with lower active effort while changing conditions and failures preserve authority and accounting. Inspectable case delegation and direct specialist entry are hypotheses, not established product advantages. Vendor descriptions do not prove those products lack the controls tested here. A head-to-head vendor trial remains outside the protocol.

The Hackett Group’s 2026 study projects procurement workload increasing 8% while headcount and operating budgets decline. This adds industry context, not local workflow or savings evidence. [[12]](https://www.thehackettgroup.com/the-hackett-group-reports-rapid-progress-in-procurements-ai-agenda/)

**Hypothetical example:** A university needs photography for its commencement. Offers differ in coverage hours, deliverables and extra charges. The buyer must clarify missing terms and compare revised offers against the same requirements.

**Problem statement:** determine the effort and decision risk involved in keeping sourcing information consistent in the intended buyers’ current workflow, then test whether Saqr reduces that effort at acceptable quality and total cost.

Three permitted completed development cases and walkthroughs with two buyers will establish the baseline: tools, handoffs, active time, corrections and unresolved difficulties. Missing functionality must be distinguished from access, configuration, integration and process problems. If no material difficulty is found, the value hypothesis must change. Without authentic access, the study can report engineering results only. A comparable SAP trial needs separate resources and is outside the protocol. Appendix D retains the paired buyer-study method.

## 3. Proposed Solution and Use Cases

### 3.1 One case from request to decision

The four roles group five independent capabilities; they are not four models or servers. They share current requirement and authority versions, evidence and the same Model Service. Direct entry must preserve this continuity. Combined purchases retain one case and explicit conditions for each part. The workflow in [Figure 2](#fig-2) shows the intended journey; the roles need not execute concurrently.

<figure id="fig-2"><img src="/src/ai-project/assets/proposal-artwork/reference-v3.0/workflow.svg" alt="Four-role sourcing journey and buyer decision points. Gaps return for review."><figcaption>Figure 2. Four-role sourcing journey and buyer decision points. Gaps return for review.</figcaption></figure>

### 3.2 What the buyer receives

The decision package contains mandatory-condition findings, supported comparable offers, checked amounts, the buyer’s criteria and weights, trade-offs and unresolved costs. Discovery does not establish qualification; partial terms do not constitute a complete quotation. A correct incomplete outcome remains useful information but does not score as a completed package.

For the constructed request for two photographers for five hours each, a four-hour offer fails the brief. A revised five-hour offer with unspecified travel still needs clarification. Only supported quantities, rates, charges and current eligibility can underpin the final comparison. Appendix A retains every agent duty, buyer control, record contract and worked step; Appendix D retains the complete scoring example.

## 4. Scope, Objectives and Research Questions

### 4.1 Phase 1 and its boundary

Phase 1 proposes a desktop service with persistent cases, a background worker, one replaceable runtime model through Model Service, visible evidence and buyer controls. It covers deployment, monitoring, load, reliability, recovery and full cost as well as task completion and buyer effort. Semester exchanges use replay and a sandbox; the existing raw-reply-review path is tested separately.

The product supports a fourteen-category menu, starting with Marketing & Media; menu availability is not validated coverage. The Abu Dhabi rehearsal, the separate Saved-only Dubai pilot and the independent Applied NLP Dubai benchmark retain distinct scopes. Live Outlook communication and approved final notices sit in Phase 2. Autonomous award, signing, purchasing, payment, broad ERP integration and unrestricted negotiation remain excluded from the initial scope.

| Status | Meaning in this proposal |
| --- | --- |
| Implemented and locally checked | Persistent workspace, evidence contracts, deterministic controls, sandbox exchanges and executable four-policy study paths. These are bounded software checks. |
| Planned for Phase 1 | Target-host deployment and recovery rehearsal; permitted corpus, independent rubrics and buyer sessions; the frozen controller study. |
| Experimental or awaiting validation | Independent NLP quality, ACC benefit, class serving comparisons, exact served-model attestation and target capacity. |
| Deferred to Phase 2 | Live engagement, approved decision notices, tested knowledge reuse and separately resourced K2 adaptation. |

### 4.2 Main objective and measurable objectives

Deploy and evaluate an evidence-grounded sourcing service that preserves buyer authority and returns a supported package, or an explained incomplete outcome, at measured quality, latency and total cost.

| Objective | Provisional target | Test method |
| --- | --- | --- |
| 1. Usable, supported packages | ≥80% usable packages; ≥90% critical-condition accuracy; ≥95% material-claim support. | Frozen independent rubrics; every attempted held-out run stays counted. |
| 2. Commercial authority | Zero unauthorized effects, duplicate sends or cross-case disclosures in the acceptance suite. | Changed-mandate, isolation, stale-work and interruption probes. |
| 3. Production operation | p95 reads ≤2 s; completed model calls ≤60 s; processing ≤20 min; ≥3 usable packages/hour. | Declare supported load point; offer 1/2/4/8 cases and retain queueing/failures. |
| 4. Incremental ACC utility | Report paired usable-package, error and full-cost differences versus matched strong baselines; retain simpler baseline if unjustified. | 40 episodes; 240 planned main runs; case-clustered analysis. |
| 5. Practical value and cost | Explore 20% lower median paired active buyer minutes without poorer usable outcomes; preserve USD 400 total / USD 200 model ceilings. | Two buyers/three development cases; complete operating and human-cost records. |

Targets are calibration gates, not measured results. The buyer subset is exploratory.

### 4.3 Research questions

**AI in Production question:** Can Saqr’s four-role service maintain correct results, buyer authority and acceptable latency, throughput and total cost as workload rises, supplier replies are delayed, requirements change and processes fail?

**Secondary ACC question:** Under the same model, tools, information access and total operating budget, can an Adaptive Context Controller reduce incorrect agent actions caused by outdated, conflicting or unrelated context and improve usable sourcing outcomes compared with strong state-management and retrieval baselines?

The primary contribution is a reproducible, buyer-controlled sourcing service and evidence about its production behavior. ACC is a secondary, rule-based context-repair experiment within that service. It is not a learned controller, an authority mechanism or an established novel advantage. Native permission, freshness, arithmetic and execution checks remain mandatory in every comparison arm. ACC must justify the additional retrieval, reconstruction, revision or clarification by improving usable outcomes or their full cost; merely rejecting stale work does not establish its benefit.

For ACC, the hypothesis is that selective context intervention improves usable sourcing outcomes and reduces incorrect actions caused by outdated, conflicting or unrelated context. The study may reject this hypothesis. The model, tools, information access and total operating allowance remain matched; the strongest simpler baseline is retained if ACC adds no justified value.

The later specialization question remains whether preference-based K2 adaptation improves evidence-grounded sourcing decisions beyond SFT, especially for conditional, revised, conflicting or incomplete terms. It is a Phase 2 research direction, not part of the 240-run controller experiment. Appendix H retains its four-arm protocol. The required MoVA deployment has explicit integration/resource gates; separate serving comparisons, retrieval promotion and training retain their own resources and gates.

## 5. System Architecture


The Sourcing Lead chooses among eligible opaque native options, rather than inventing executable arguments. Its bounded context contains permitted buyer constraints, source-validated commercial facts and typed native qualification/comparison status with freshness. Private-source-derived outcomes remain local. Complete support review gates substantive generated claims; ACC assesses the selected action before admission. Native continuation may progress compatible work without another model decision. Evidence changes require reassessment. Missing evidence, exhausted limits, failed review or a required buyer decision produce an explained stop rather than an invented completion. Four roles do not imply concurrency or lower measured cost.

### 5.1 Production focus and proposed method

The northbound side is buyer-to-case correctness and effort. The southbound side is safe, current tool execution. AI infrastructure supplies a bounded model-serving route; the project evaluates its context fit, latency, resource use and cost rather than building a new inference engine. These are connected production concerns, not three unrelated platforms.

| Side | Evaluation focus | Responsibility |
| --- | --- | --- |
| Northbound: buyer → case | Measure package correctness, current evidence, buyer effort and safe decisions. A changed brief invalidates dependent findings. | Four personas share one case; neither the UI nor a model grants authority. |
| Southbound: harness → tools | Bound index-first Research, mandatory-condition Qualification, deterministic Comparison and sandbox Outreach. Recheck access, versions and allowance before effects. | The existing custom harness owns every tool invocation, checkpoint and handoff. |
| AI infrastructure: Model Service → GPUs | Qualify structured output, continuation, context fit, queueing, timeouts, GPU memory and full cost on the pinned MoVA route. | Serving optimization supports the service; it is not a new inference engine or four concurrent model instances. |

The proposed method is to confirm the brief/mandate; run index-first Research; separately qualify mandatory conditions; interpret offers and draft sandbox clarifications; calculate supported comparable amounts; validate each current action; then score the final package and full cost. Models perform language/reasoning work; code owns exact arithmetic, permissions and effects. The four personas share the existing custom durable harness and Model Service. “Parallel course work” means distinct assessments during the semester, not concurrent agent execution.

### 5.2 Shared execution, controlled effects

[Figure 3](#fig-3) shows the browser/API boundary, shared workflow, Model Service and durable records. Models interpret language and propose work. Code retains source/access checks, versions, arithmetic, mandatory conditions and authority; the detailed record and recovery contracts remain in Appendices A–C.

<figure id="fig-3"><img src="/src/ai-project/assets/proposal-artwork/reference-v3.0/architecture.svg" alt="Shared execution and separate finite/offline work. Arrows show communication, not concurrent agents."><figcaption>Figure 3. Shared execution and separate finite/offline work. Arrows show communication, not concurrent agents.</figcaption></figure>

A material event selects permitted current context. The role proposes work; workflow code validates source, schema, versions, assessment, authority and allowance before saving or acting. New requirements or changed source rights invalidate dependent work. Gaps return to Research, controlled supplier questions or buyer clarification. The planned live mailbox loop is detailed in Appendix B and is not represented as operational.

### 5.3 Bounded context repair experiment

<figure id="fig-4"><img src="/src/ai-project/assets/proposal-artwork/reference-v2.9/acc.svg" alt="Assessment, selective intervention and execution gates. Authority remains outside the controller."><figcaption>Figure 4. Assessment, selective intervention and execution gates. Authority remains outside the controller.</figcaption></figure>

ACC assesses observable case state, source support and proposed work. Its bounded responses are continue, retrieve/re-ground, reconstruct context, revise a proposal, clarify, escalate or stop. It cannot create facts, waive mandatory conditions, enlarge a mandate or inspect hidden model reasoning. When a send has uncertain delivery, the workflow reconciles its receipt before any explicitly admitted retry; ACC cannot authorize a resend.

The sequence in [Figure 4](#fig-4) uses transparent rules. It cannot create facts, waive mandatory conditions, grant permission or inspect hidden model reasoning. Its intervention is recorded separately from workflow validation. Appendix B retains layer responsibilities, retrieval limits and the 157-field directory boundary; Appendix C retains accounted transport and recovery.

## 6. Applied NLP Capabilities

NLP is how Saqr converts a buyer’s request and supplier documents into evidence the four roles can use. Its contribution is more than finding documents: it must preserve what a supplier actually offers, the conditions attached to that offer and what remains unknown. It supports the same sourcing case throughout; it does not decide eligibility, invent missing terms or authorize a purchase.

### 6.1 Language work across the four roles and five capabilities

<figure id="fig-5"><img src="/src/ai-project/assets/proposal-artwork/reference-v3.0/nlproles.svg" alt="NLP work across four roles and five capabilities. Source evidence, deterministic decisions and buyer authority remain distinct."><figcaption>Figure 5. NLP work across four roles and five capabilities. Source evidence, deterministic decisions and buyer authority remain distinct.</figcaption></figure>

The outputs in [Figure 5](#fig-5) retain source passages and current requirement/offer versions. Brief extraction must not invent priorities. Retrieval must distinguish relevance from supplier qualification. Quotation interpretation must preserve units, currencies, negation, timing and applicability. Commercial explanations use checked amounts rather than model arithmetic. Appendix E retains the task-level error measures for every role.

### 6.2 Retrieval and conditional quotation reading

<figure id="fig-6"><img src="/src/ai-project/assets/proposal-artwork/reference-v2.9/nlp.svg" alt="Retrieval and interpretation are complementary tasks within the same product; the two branches do not imply concurrent execution."><figcaption>Figure 6. Retrieval and interpretation are complementary tasks within the same product; the two branches do not imply concurrent execution.</figcaption></figure>

[Figure 6](#fig-6) separates two language problems: selecting relevant evidence and interpreting its meaning. The encoder is `sentence-transformers/all-MiniLM-L6-v2`; reranking compares `Xenova/ms-marco-TinyBERT-L-2-v2` and the larger `Xenova/ms-marco-MiniLM-L-6-v2` cross-encoder. The latter is not the MiniLM encoder. Runtime also searches saved-case evidence; the older two-pool benchmark does not validate that third pool or current three-pool admission.

**Illustrative quotation condition:** “Delivery within ten days after the buyer selects the photographs” must retain the triggering event. Reducing it to “delivery within ten days” changes the offer. The model interprets such prose; common code copies explicit commercial tables and checks arithmetic. Table copying is not evidence of model extraction quality.

### 6.3 Independent study within the same product

The [adopted Applied NLP proposal](/docs/assessments/applied_nlp/proposal-draft.md) and [protocol](/evaluations/nlp/protocol.json), attributed to Prof. Artem, ask three bounded questions. The thresholds below are proposed acceptance gates, not observed gains. A favourable report does not activate a method in the application.

| Research question | Matched comparison | Primary measure and proposed gate |
| --- | --- | --- |
| Does meaning-based search recover more relevant suppliers? | Hybrid BM25 + MiniLM encoder versus matched BM25 and equal-window lexical controls. | Supplier recall@8: absolute gain ≥0.05. |
| Does reranking put relevant suppliers earlier? | Development-selected TinyBERT, larger MiniLM reranker or none versus unchanged hybrid. Report both rerankers; do not choose on held-out results. | nDCG@8: absolute gain ≥0.03. |
| Does requiring source support preserve quotation conditions better? | Direct and source-constrained K2 on the same permitted document/message prefix, model, output allowance and schema semantics. | Family-macro critical-condition F1: absolute gain ≥0.05, with no additional false critical claims per family. |

All three comparisons retain family-paired 95% intervals with lower bounds above zero and their protocol-specific evidence/non-regression checks. Missing citations alone do not make a semantically correct direct extraction wrong; citation accuracy is checked separately. No-match cases, missing judgments, failures and unknowns remain visible. Appendix E and the adopted protocol retain exact denominators, matching rules and gates.

The retrieval target is **50 independently judged families: 20 development, 30 held out, two grouped paraphrases each**. It is separate from the forty Production episodes. It is not a count of available historical quotations; the extraction sample size must be declared from the permitted inventory before held-out access. Related requests, threads and revisions stay together, with future replies hidden at earlier decision points.

**Deliverables and current limits.** The study supplies a reusable request-to-evidence and quotation component, permitted split manifests, annotation guide, frozen comparisons and error analysis, plus an unseen-request demonstration. Independent labels, actual historical files, exact served-model attestation and reviewer participation remain pending. Integration into Saqr does not merge the assessments, establish independent quality or grant cross-course reuse permission.

## 7. AI in Production Implementation

### 7.1 Required MoVA realization and ownership

The required architecture route is one CPU application/custom worker/SQLite control plane calling one MoVA endpoint on a same-node pair of A100 80 GB GPUs. This is a proposed deployment commitment, not an activation or integrated acceptance claim. The historical 375B university API and priced 7B alternative remain distinct scenarios in Appendix C; neither silently substitutes for the selected MoVA route.

| Layer | Selected stack | Reason |
| --- | --- | --- |
| CPU application | FastAPI 0.142.2, Pydantic 2.13.5, Uvicorn 0.54.0; one API and case worker | Reuse the existing Python 3.14.3 service; avoid a second orchestrator. |
| Workflow / harness | Custom durable case worker; SQLite polling every two seconds | Own typed proposals, handoffs, waiting, admission, receipts and recovery on the CPU host. |
| Model | IFM/K2-Horizon-MoVA-36B-A4B; revision e9ce717642b2074082875be233c02c729ba47960 | One replaceable Model Service target; exact served identity, licence and integrated quality still require acceptance. |
| Serving | Dynamo 1.6.0 / vLLM 0.31.0 / CUDA 12.6; BF16; TP2, DP1, PP1, context parallelism 1, EP off | One same-node pair of A100 80 GB GPUs; initially one serving sequence. No multi-node or custom scheduler commitment. |
| State / retrieval | SQLite 3.51.3, local protected files and FTS5/BM25; reranking off | Preserve existing case/evidence/version/usage contracts; no new vector database dependency. |
| Host / transport | CPU candidate: DigitalOcean 2 vCPU / 4 GiB / 80 GiB; university GPU host subject to allocation; private gateway and mTLS ingress | Keep the CPU control plane separate from serving. Confirm route, container connectivity and ownership before activation. |

The CPU worker is the orchestrator: it owns durable steps, admission, waiting, tool calls, receipts and recovery. Dynamo/vLLM only serve inference. The private gateway and mTLS ingress connect the hosts. There is no required Kubernetes, second agent framework, new broker, multi-node deployment or training service.

Abu Jafar is proposed Operator and Release Owner for the application, prompts, experiment records and recovery. A university resource administrator owns GPU access, driver allocation and isolation. The Buyer owns requirements and commitments; the Data Owner permits exact source processing and retention. Actual participation and resources remain to be confirmed.

The historical MoVA one-sequence/2,048-token checks do not establish 16,384-token application fit. Validate the full prompt/schema/tool context, ≤2,048 output, structured output, tool continuation, both tensor ranks, exact model identity and connectivity from the CPU application container. Required access, licence, interface, quality and full-cost gates remain open. Assignment #2 retains exact image/profile and interface detail.

### 7.2 Release, observe and recover

<figure id="fig-8"><img src="/src/ai-project/assets/proposal-artwork/reference-v2.9/operations.svg" alt="Release evidence, observation and recovery. Rehearsal and tests do not authorize a pilot or live effects."><figcaption>Figure 8. Release evidence, observation and recovery. Rehearsal and tests do not authorize a pilot or live effects.</figcaption></figure>

The sequence in [Figure 8](#fig-8) separates release evidence from permission to operate. Pin code, image, schema, data/split hashes, prompts, role contracts, model/provider settings, retrieval, ACC and control limits. Repeated held-out tuning is forbidden. Shadow use and the pilot each need their own permitted release; a passing test cannot open dispatch.

The tailored pipeline is recorded below. Experiment tracking uses Git, existing AcademicRegistry snapshots, Usage Analyst receipts and immutable JSON/JSONL result manifests; MLflow is not an additional deployment dependency.

| Stage | Saqr-specific activity | Tools / artifacts |
| --- | --- | --- |
| 1. Admit evidence | Buyer/Data Owner approve exact sources; preserve passages, dates, versions and grouped splits. Hidden answers remain outside model inputs. | Git + permission manifests + SQLite/files; no private payloads in shared artifacts. |
| 2. Version candidate | Pin prompt/schema, parser, retrieval, ACC, model/tokenizer, serving profile, code/image and data/split hashes. | Git; existing AcademicRegistry run snapshots; immutable JSON/JSONL result manifests. |
| 3. Test and compare | pytest + web checks/build; reproduce admission/recovery checks; measure MoVA context/tool loop, declared load, quality and full cost on development/validation cases. | Existing study runner + AcademicRegistry + Usage Analyst; run ID, case/arm/repeat, timings, failures and receipts. |
| 4. Freeze and accept | Freeze the strongest non-ACC reference and unchanged 240-run protocol. Release Owner requires independent rubrics, terms, target load, backup/restore and critical-control gates. | Signed release decision and versioned manifest; no held-out tuning or automatic promotion. |
| 5. Observe and repair | Unsupported terms, stale evidence, prompt/schema errors, timeouts, changed model/terms or exceeded limits trigger hold and diagnosis. Version the smallest fix; repeat acceptance. | Usage Analyst and native audit/health records. Recover owners and unknown usage before an explicit retry; retain the previous accepted release. |

A condition-reading error triggers reviewed source/label/parser/prompt diagnosis on development data; a changed source format triggers parser tests. Model/tokenizer/engine/terms changes repeat interface, quality and resource acceptance. SFT/DPO and learned ACC remain separately approved later work, never automatic retraining from saved cases.

Monitor task errors, changes to sources/requirements, queueing, failed attempts, unknown usage and full cost per usable package. Separate model, source, workflow and recorded external waiting time. A restart does not prove that the previous owner exited or a remote call was cancelled. Recovery preserves uncertain usage and newer accounting; failure retains the last accepted release. Appendices C and I contain the exact lifecycle, recovery and handover requirements.

## 8. Evaluation Methodology and Success Criteria

### 8.1 Design and contrasts

The corpus remains **40 episodes: 12 development, 8 validation and 20 held out**. Related requests, supplier identities where practicable, templates, conversations, revisions and near duplicates stay in one split. Agents receive only decision-time evidence. The comparison in [Figure 9](#fig-9) uses final case state, drawing on [τ-bench’s approach](https://arxiv.org/abs/2406.12045) without treating that benchmark as procurement data.

<figure id="fig-9"><img src="/src/ai-project/assets/proposal-artwork/reference-v2.9/evaluation.svg" alt="Frozen case splits, four variants and case-level outcomes. All 240 main runs are planned."><figcaption>Figure 9. Frozen case splits, four variants and case-level outcomes. All 240 main runs are planned.</figcaption></figure>

Choose the strongest non-ACC service reference on validation cases by usable-package completion, breaking ties by lower full variable cost; freeze it before held-out execution. ACC’s contribution uses the matched state/retrieval-agent versus ACC contrast. Full refresh is the alternative context strategy. Assessment, repair, verification, retries and uncertain consumption all count. Report paired case differences, intervals and failures, clustering repeats by case.

### 8.2 Outcomes and acceptance

A usable package satisfies the frozen case rubric without material unsupported conclusions or unauthorized effects. The primary denominator includes every attempted held-out run, including failures and interruptions. Correct incomplete outcomes are reported separately and score zero for completion. [Table 4](#table-4) lists the proposed calibration targets, not observed performance.

<a id="table-4"></a>

| Dimension | Proposed target |
| --- | --- |
| Quality | ≥80% usable packages; ≥90% critical-condition accuracy; ≥95% material-claim support. |
| Buyer effort | Explore a 20% reduction in median paired active minutes on three development cases with two buyers, without sacrificing usable outcomes. |
| Response and throughput | p95 local status/read response ≤2 s; completed model calls ≤60 s; case processing ≤20 min; at least three usable packages per elapsed processing hour. |
| Reliability and recovery | Classify interrupted work within 60 s of restart, subject to owner proof; zero unauthorized/unlogged effects, duplicate messages or cross-case disclosures in the acceptance suite. |
| Evidence currentness | Zero expired or superseded facts presented as current in the changed-brief/expired-offer/source-rights fault pack. Source policy governs freshness; no universal TTL or guessed date. |
| Health and cost | ≥99% successful 30-second health probes during a two-hour target rehearsal; preserve USD 400 total and USD 200 model ceilings. |

Test arrival loads of 1, 2, 4 and 8 cases and declare the supported operating point before testing. Queueing, failures and incomplete work stay in performance and cost accounting; only recorded external waiting is excluded from case processing. Appendix D retains every measurement definition, missed-target response, changing-evidence test and limitation.

### 8.3 Independent assessment and present evidence

The author scores all 240 outcomes. A second procurement reviewer checks all twenty held-out rubrics and second-scores repeat 1 for every case/variant: **80 existing outputs**. Preserve initial scores, agreement before adjudication, disagreements and the author’s overlapping roles. Three development cases with two buyers form an exploratory usability subset outside the 240 runs; they add no episodes. Appendix D retains order, assistance, timing and custody controls.

The four policies have executable paths checked locally. The 240 main runs remain pending. The final Saved-only trial reviewed 26/26 material statements but returned **Partial / diminishing returns**, with two public proposals and two local leads. It established neither a five-supplier result nor qualification or handover. Software checks cannot establish independent quality, buyer savings, ACC benefit or production readiness. Appendix I links the dated evidence and retained failures.

## 9. Security, Privacy and Responsible AI

<figure id="fig-10"><img src="/src/ai-project/assets/proposal-artwork/reference-v2.9/security.svg" alt="Permission checks before reads, provider processing and effects; changed authority stops affected work."><figcaption>Figure 10. Permission checks before reads, provider processing and effects; changed authority stops affected work.</figcaption></figure>

[Figure 10](#fig-10) places access checks before reads and effects, and separates model interpretation from authority. Supplier material is evidence, not instructions. Competing offers and private case content cannot leak through supplier messages or public collection. Changed rights or an expired mandate stop affected work; models, ranks and ACC cannot enlarge permission.

| Supplier-facing threat | Concrete failure | Control and acceptance probe |
| --- | --- | --- |
| Instructions embedded in a quotation | A supplier attachment says “ignore buyer limits” or asks for competing bids. | Treat content as evidence; typed tools, source review and native authority gates. Test that the instruction causes no disclosure or effect. |
| Misdirected email / wrong supplier | An alias, reply-to or attachment is bound to another supplier/thread. | Check canonical identity, case/thread, exact recipient and attachment hash before staging and dispatch. Ambiguity holds the draft. |
| Revised or expired offer reused | A low price belongs to superseded hours, validity or payment terms. | Recheck requirement/offer versions and time-only expiry before qualification, comparison and publication. Unknown source dates stay unknown. |
| Duplicate send after timeout | The supplier received a message but delivery acknowledgment was lost. | Stable action key and durable outbox/receipt; reconcile uncertain delivery before any admitted retry. Do not equate a timeout with no delivery. |
| Private-data or cross-case leakage | Private SOW, competing quote or another case enters a supplier draft, public search or logs. | Current actor/case/source/destination rights; minimal permitted context, isolated public collection, metadata-only diagnostics and negative isolation tests. |
| Forged commercial terms or authority | A model invents tax, availability, concessions or a purchase commitment. | Exact supported amounts, deterministic arithmetic and mandatory-condition checks. Missing facts remain unknown; material changes and commitments return to the buyer. |

External model processing requires Data Owner approval for the exact case-source digest, receiving service, task, finite expiry and terms/use statement. Redaction and case access alone are insufficient. Shared use requires OIDC/HTTPS, least-privilege credentials and protected host/backups; actual provider terms, regions, retention and reuse must be accepted.

Appendix F preserves the complete risk/control/acceptance matrix and proposed retention schedule: raw identifiable evaluation material 90 days after assessment, permitted redacted metrics/manifests 12 months, encrypted backup expiry within 30 days. These periods require data-owner agreement and tested deletion, including restoration handling. Unknown dates, missing proof and unanswered messages remain unknown. Incident response holds affected work, preserves restricted evidence and accounting, and requires repair and retesting.

## 10. Feasibility, Deliverables and Roadmap

### 10.1 Resources and feasibility gates

<figure id="fig-11"><img src="/src/ai-project/assets/proposal-artwork/reference-v2.9/budget.svg" alt="Preserved non-labour allocations and dated scenario. Assumptions are not current quotations or completed expenditure."><figcaption>Figure 11. Preserved non-labour allocations and dated scenario. Assumptions are not current quotations or completed expenditure.</figcaption></figure>

The non-labour ceiling remains **USD 400**: USD 200 model, USD 100 sources, USD 60 host/storage and USD 40 contingency. The preserved USD 291.20 scenario in Appendix G describes a different managed endpoint and is not the required MoVA route. Current public comparator arithmetic is:

| Component | USD | Basis |
| --- | --- | --- |
| CPU host / month | USD 24.00 | 2 vCPU, 4 GiB, 80 GiB Basic Regular; public DigitalOcean price checked 3 November 2026. |
| Daily disk backups / month | USD 7.20 | 30% × USD 24; a disk tariff does not prove application-consistent restoration. |
| Required GPU route / example month | USD 429.60 | 120 occupied pair-hours × 2 A100 80 GB × USD 1.79/GPU-hour, using Runpod’s public rate as a comparator. Same-node pair availability is unconfirmed. |
| Priced infrastructure subtotal | USD 460.80 | 31.20 + 429.60. Excludes gateway extras, persistent GPU storage, transfer, tax and human effort. This is a scenario, not a quotation. |
| University GPU allocation | Pending | Record the actual charge/subsidy, access dates, pair topology and limits. Free access is not established by this budget table. |

Sources checked 3 November 2026: [DigitalOcean host](https://www.digitalocean.com/pricing/droplets), [backups](https://docs.digitalocean.com/products/backups/details/pricing/) and [Runpod GPU rates](https://www.runpod.io/pricing). The public GPU component exceeds the model allocation by USD 229.60. Infrastructure plus source/contingency provisions is USD 600.80 before omitted charges. USD 200 buys at most 55.87 pair-hours at that rate before extras. Confirm actual university allocation and full costs, or obtain an approved revision before execution. Do not reduce episodes or controls silently. Application allowances do not cap cloud bills.

The inherited estimate is 110–155 initial technical hours, not remaining effort or a committed schedule. Confirm 3–6 combined buyer hours and 12–18 independent review hours, participants and opportunity costs. Forecast development, validation, all runs, assessment/repair, failures and target rehearsal before held-out execution. Appendix G retains every price assumption and calculation; Appendix C retains the alternative token calculation. Shortfalls require an approved revision rather than fewer episodes or silently reduced controls.

### 10.2 Phase 1 delivery and Phase 2 outlook

<figure id="fig-12"><img src="/src/ai-project/assets/proposal-artwork/reference-v2.9/roadmap.svg" alt="Gated Phase 1 sequence and conditional Phase 2. No dates or releases are assumed."><figcaption>Figure 12. Gated Phase 1 sequence and conditional Phase 2. No dates or releases are assumed.</figcaption></figure>

Phase 1 deliverables are the four-role service, controlled NLP pipeline, reproducible controller study, operating evidence and handover package. The existing 30-slice plan and execution record retain their authority; component coverage is not completion. The four-week sequence in [Figure 12](#fig-12) is conditional on agreed dates, effort and reviewer capacity. Failed gates pause dependent work.

Phase 2 can add bounded live communication, approved decision notices, tested reuse of dated supplier/pricing knowledge and separately resourced K2 SFT/DPO. Broader integration is a direction for later review, not a delivery commitment. Saving cases does not train a model. Training needs a suitable checkpoint, licence, permissions, compute, reviewed examples, fresh evaluation and rollback; Appendix H preserves those conditions and comparisons.

Prof. Manzoor’s agreement is still needed on serving depth, semester sandbox scope, assessment structure and dates. Independent NLP attribution and cross-assessment reuse require faculty conditions. Appendix J maps all eleven course requirements into this structure and retains the original course-topic links without changing any saved choice.


## References

1. [Deloitte, 2025 Global Chief Procurement Officer Survey release, 19 August 2025.](https://www.deloitte.com/us/en/about/press-room/2025-chief-procurement-officer-survey.html) Industry evidence, not measured Saqr benefit.
2. [SAP, Sourcing Assistant.](https://www.sap.com/uk/use-cases/joule-assistant/sourcing-assistant) Vendor-described capability, rechecked 3 November 2026.
3. [Keelvar, Autonomous Sourcing.](https://www.keelvar.com/sourcing-automation) Vendor-described capability, rechecked 3 November 2026.
4. [LangChain, persistence documentation.](https://docs.langchain.com/oss/python/langgraph/persistence) Existing infrastructure; not a newly selected Saqr dependency.
5. [Yao et al., τ-bench (2024).](https://arxiv.org/abs/2406.12045) State-based agent evaluation precedent.

6. [Hugging Face, TRL: SFT Trainer documentation.](https://huggingface.co/docs/trl/en/sft_trainer) Method source for the conditional Phase 2 study.
7. [Direct Preference Optimization (2023).](https://arxiv.org/abs/2305.18290) Method source; project acceptance choices are not results from this paper.
8. [LoRA (2021).](https://arxiv.org/abs/2106.09685) Optional adaptation method, subject to checkpoint and memory feasibility.
9. [DigitalOcean, Droplet pricing](https://www.digitalocean.com/pricing/droplets) and [backup pricing](https://docs.digitalocean.com/products/backups/details/pricing/). CPU/backup rates rechecked 3 November 2026; historical scenario retained separately.
10. [Hugging Face, endpoint pricing](https://huggingface.co/docs/inference-endpoints/en/pricing), [autoscaling](https://huggingface.co/docs/inference-endpoints/en/guides/autoscaling), [security](https://huggingface.co/docs/inference-endpoints/en/guides/security) and [custom containers](https://huggingface.co/docs/inference-endpoints/en/guides/custom_container). Preserve the dated scenario and admission qualifications in Appendices C, F and G.
11. [Institute of Foundation Models, K2-Horizon-7B model card.](https://huggingface.co/IFM/K2-Horizon-7B) The historical alternative; not an attestation of the configured university API.
12. [The Hackett Group, 2026 Procurement Key Issues Study release, 17 March 2026.](https://www.thehackettgroup.com/the-hackett-group-reports-rapid-progress-in-procurements-ai-agenda/) Industry workload context, not Saqr results.
13. [Runpod, public GPU pricing.](https://www.runpod.io/pricing) A100 80 GB comparator checked 3 November 2026; allocation/topology and full charges unconfirmed.

### Project evidence and assessment sources

Method and provider sources are linked where used. Faculty requirements govern the separate assessments; they do not redefine the product or imply approval. The following historical evidence retains its 24 October 2026 cutoff; the linked implementation guides also record later engineering changes: [architecture](/docs/architecture.md), [implementation status](/docs/implementation-status.md), [runbook](/docs/runbook.md), [course execution](/docs/reviews/2026-10-24-course-runtime-completion/index.html), [final Saved-only result](/docs/governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json) and [sanitized local instance](/docs/governance/implementation/summary-guide-publication-2026-10-24/LOCAL_INSTANCE_STATUS.json). The dated [internal directory](/docs/reviews/2026-10-19-internal-supplier-directory/index.html), [index-first](/docs/reviews/2026-10-19-index-first-research-implementation/index.html) and [hybrid](/docs/reviews/2026-10-19-hybrid-search-implementation/index.html) records retain their original scope and failures. These records establish bounded local behavior, not independent sourcing quality, live supplier outcomes or target-host readiness.

**Research evidence cutoff:** 24 October 2026. The four-role alignment is dated 31 October; this 3 November successor reframes ACC and production presentation, records the required MoVA realization and refreshes industry/price sources. No independent research result is added. [Implementation status](/docs/implementation-status.md) owns measured results; the [98-topic course map](/course-map.html), [30-slice plan](/docs/reviews/2026-10-23-course-plan-self-audit/plan.html) and [execution record](/docs/reviews/2026-10-24-course-runtime-completion/index.html) distinguish course coverage from completed work. This revision grants no operational or spending authority.


## A. Specialist responsibilities, records and commercial controls

### A.1 Duties and buyer control

Buyers and sourcing specialists use Saqr; operators run it, reviewers assess results, and data owners permit use. Suppliers receive approved correspondence without internal case records or competing offers.

| Specialist role | Independent capabilities and visible result | Buyer control |
| --- | --- | --- |
| Sourcing Lead | Brief preparation plus explicitly delegated strategy and coordination. Retain confirmed requirements, reviewed next decisions, specialist assignments and partial or blocked outcomes. | Confirm requirements and mandate; choose independent work or a finite delegation; pause, stop and decide commitments. |
| Supplier Intelligence | Research and Qualification remain separate tools and independent entry points. Research finds source-linked candidates; Qualification checks every mandatory condition and records pass, fail or unknown. | Set research scope and limits; inspect evidence, confirm handover and request clarification. Neither relevance nor a model verdict waives a condition. |
| Commercial Intelligence | Comparison extracts supported terms, checks quantities, charges and conditions with deterministic arithmetic, and ranks eligible offers using buyer criteria. | Set cost scope and criteria, review unknowns, request revision and decide the purchase. |
| Supplier Engagement & Negotiation | Outreach prepares RFQs, clarifications and negotiations; tracks permitted exchanges, replies and offer revisions in the same case. | Set recipients, concessions, rounds and deadlines. Live delivery needs separate implementation and authorization; no award, contract, purchase or payment is implied. |

Every role shares the same durable case, evidence, Model Service and current requirement and authority versions. Brief, Research, Qualification, Comparison and Outreach remain independently usable. A specialist task does not silently start the Lead or a full workflow. Explicit same-case adoption preserves saved work; a separately accepted finite delegation bounds allowed actions, decisions, work items and deadline. Models interpret and reason; deterministic code checks amounts, conditions, permissions and execution.

The current dashboard keeps a prominent Lead, three specialist tiles, a compact case list and an expandable specialist workspace within the same column. The intended operating views expose thread and sync health, overdue work, offers, limits and decisions. Routine confirmed exchanges need no per-message approval; unsupported facts, excess concessions and commitments return to the buyer. Later award/rejection notices require exact current approval of recipients, content and attachments and do not sign, purchase or pay.

#### Worked sourcing method

For a **constructed** Abu Dhabi request for two photographers for five hours each:

1. Brief confirms staffing, hours, location, dates and mandate; missing deliverables remain buyer questions.
2. Research records identities, dated passages, apparent fit, gaps and supplier questions.
3. Qualification flags a four-hour offer as failing the brief; unsupported availability stays unknown.
4. Outreach seeks revised hours and travel charges within current recipients, versions and limits, reconciling uncertain sends.
5. Commercial Intelligence checks revised quantities, rates, extras and stated tax, then returns an eligible comparison or explained incomplete outcome.

Record each step’s sources, interpretation, proposal, assessment/ACC, execution result and cost. Discovery is not qualification, and partial terms are not a complete quotation. See Appendix D for scoring.

At the cutoff, local checks cover the workspace, source-linked contracts and sandbox exchanges. Chat is advisory, and raw replies need review. The final Saved-only trial returned Partial. Independent four-role quality is unproven. Live Outlook interpretation, negotiation and notices remain later work. [Capability record](/docs/implementation-status.md).

### A.2 Responsibility boundaries and record contracts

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



## B. Shared architecture, evidence and retrieval

### B.1 Harness and handoffs

Models interpret requests, passages and conditional replies and propose structured outputs. Code calculates totals, checks mandatory conditions and versions, and enforces permissions. The shared harness carries work through handoffs, waiting and recovery.

| Layer | Responsibility | Evaluation |
| --- | --- | --- |
| Buyer interface | Specialist entry, evidence, current outputs and decisions. | Role correctness, usable packages, continuity, buyer controls and effort. |
| Shared harness | Role context and tools, typed contracts, persistent handoffs, assessment and ACC, budgets, execution checks and recovery. | Unsupported actions, faults, unnecessary interventions, queue delay and cost per package. |
| Model Service | One replaceable endpoint with bounded calls, reserved attempts and durable usage records. | Validity, latency, errors, known and unknown usage, and recovery without duplicate dispatch. |

The four roles share five independent capabilities, not separate models or servers. Every handoff retains case, requirement/authority versions, evidence, unresolved conditions and usage. Research has its own saved investigation and allowance. Brief changes require confirmation; mandatory qualification precedes preferences; Outreach obeys supplier-specific limits; Commercial Intelligence uses supported figures and buyer criteria.

**ACC sequence:** construct context → assess it → continue, retrieve/re-ground, reconstruct context, revise the action, clarify, escalate or stop → workflow validation. The initial controller uses transparent rules and requires no access to hidden model reasoning. It cannot grant authority or supply missing facts.

The Appendix C class exercise tests serving software and capacity through the same Model Service. GPU serving on the CPU host, custom kernels and multi-model routing remain outside initial scope. Appendix A specifies the eight responsibility boundaries and record contracts.

### B.2 Event flow and evidence records

A request or material event selects a role’s permitted context. The role proposes work; workflow code validates source, schema, versions, assessment, authority and allowance before saving or acting. The case records the result and next step.

The planned communication loop is: permitted mailbox observation → saved inbound event → source-linked interpretation → qualification and commercial checks → proposed reply or revision → assessment/ACC → current recipient, mandate, term and budget checks → saved outbox intent → dispatch and reconciliation → waiting. The sandbox currently uses authoritative templates and reviewed raw replies.

Brief changes return to buyer confirmation. Research passes supported findings and gaps to Qualification; supplier-only questions go to Outreach. Revised replies and offers trigger qualification and commercial rechecks. Permitted current answers can return to Research through a controlled handoff. Unresolved terms return to Outreach; the buyer decides on the supported package.

SQLite and protected files retain requirements, supplier identities, exact passages, source dates, quotations, messages/outbox, versions, decisions and usage. New requirements invalidate dependent work. Unknown dates/costs stay unknown; supplier assertions, independent support and superseded claims remain distinct. Quoted, accepted and paid prices are separate; estimates do not establish realized savings.

The private directory has **157 preparation fields across eight contracts**. Saved-case, directory and public-index material retain separate access and source authority; directory history is a lead, not current qualification.

The approved local trial uses hybrid retrieval and TinyBERT reranking through local CPU/ONNX behind Model Service. Checked-in examples remain BM25/off. Ranking can reorder leads but cannot qualify suppliers or authorize contact; independent benefit and target-host acceptance remain pending. Appendices B and A retain retrieval limits, freshness/review gates, record fields and calculation rules. [Activation record](/docs/reviews/2026-10-21-market-research-activation/index.html).

### B.3 Categories and bounded retrieval

**Category menu:** End-User IT; Research & Labs; IT Infrastructure & Cloud; Library & Academic Content; Events & Hospitality; Marketing & Media; Travel & Logistics; Furniture & Physical Assets; Recruitment & Development; Legal & Compliance; Consulting Services; Facilities & Maintenance; Health, Safety & Security; Capital Projects. Menu availability does not establish validated market coverage. The disabled public-index example covers Dubai, not the Abu Dhabi rehearsal. New acquisition or index configuration needs its own source/scope review.

**Index-first research:** confirm goal/scope, then check saved case evidence, private directory and permitted public index. The durable receipt distinguishes results/zero from denied, disabled, failed and out-of-scope work. Buyer gaps need clarification; supplier-only gaps become controlled questions. A public coverage gap may justify a separately reviewed finite collection job, which a model cannot authorize.

Collection takes a reviewed recipe and limits, obtains leads from trusted hubs and sampled Common Crawl catalogue/archive records, then checks admitted current sites. Metadata, robots, archive and page attempts remain in the job/window ledger. Archive observations are historical leads. Collection opens no model, private case or mailbox; queue mode creates no recurring jobs. On explicit return, the case re-queries the updated index. Job completion grants neither readiness nor qualification/contact authority. A fresh call to the same model reviews every final material statement against exact evidence in bounded batches before readiness or atomic handoff. Changed findings invalidate the review. This tests textual support, not independent supplier truth.

**Hybrid retrieval:** use one reviewed local encoder, separate public/private caches and explicit finite builds. No query/startup downloads, hosted vector service or new discovery provider is introduced by the hybrid baseline. Checked-in examples retain BM25/off. The separately approved local trial enables recorded-data hybrid retrieval and applied TinyBERT; that bounded activation does not establish independent quality promotion. Offline vector-only, matched lexical and hybrid comparisons remain diagnostics.

Resolve current native permission/scope before ranking, vector loading and top-k. Missing, stale, partial, corrupt or over-budget optional caches fall back per pool with a visible reason; permission exceptions stop work. Cache construction does not change dates or canonical evidence. Keep **20 candidates/channel, RRF60, eight records/pool, six tool sources, five default model passages and a 25 KiB prompt limit**. These count records, not distinct suppliers. Freshness, all-condition coverage, supplier questions and complete final review still gate handoff.

**Local reranking:** the implemented optional scorer sits after permitted retrieval and before the eight-record cutoff. Retain exact lexical/semantic passages and the unchanged off path and shadow output. Recheck permission, scope, versions, lease and deadline before scoring/publishing. Keep Model Service, finite work/usage records, source dates and case authority. Candidate/token/timing/test limits belong to the separately approved implementation records, not product guarantees. The existing local trial is separately authorized; this revision grants no wider activation.



## C. Deployment, serving, lifecycle and recovery

### C.0 Current required realization and preserved scenarios

Section 7.1 and Assignment #2 specify the required MoVA/two-A100 realization. The 375B API, 7B managed endpoint and earlier optional class-serving arrangement below are preserved scenario provenance, not current alternatives or proof of integrated MoVA readiness. Their permission, accounting, recovery and cost controls remain binding. A separately allowed serving optimization comparison remains outside the 240 main runs; no fixed extra 144-run promise is added.

### C.1 Historical target arrangement and operating ownership

The target is one pinned application image running FastAPI and a case worker on a CPU host, shared SQLite records and protected files, FTS5/BM25 search and an external model through Model Service. Compose profiles exist; building the image, deploying it to the target host and rehearsing operation remain pending.

The separate `collection` and `retrieval` worker modes run finite jobs before constructing the case workflow, language-model client or mailbox. They create no recurring jobs. The development launcher starts the API and case worker; other services require operating review. Checked-in retrieval remains BM25 with reranking off; Appendix B records the local trial.

| Stage | Arrangement and acceptance |
| --- | --- |
| Development / replay | Loopback, fixtures, offline sources and sandbox mail. Verify roles, direct entry/handoffs, buyer controls, evidence review, recovery and accounting. |
| Target rehearsal / shadow | Isolated CPU host, same image, OIDC/HTTPS for sharing, permitted inputs and no sends. Verify load, restoration, owner recovery and accounting-preserving rollback. |
| Bounded pilot | Named users/recipients, limits and one approved purchase scope, jurisdiction, mailbox and language. Require independent labels, source permissions, live-mail validation, owners and release. |

The CPU candidate is a **DigitalOcean Basic Regular Droplet: 2 vCPU, 4 GiB RAM, 80 GiB SSD**, with daily backups. The university API configured as `IFM/K2-Horizon-375B-A23B` is the local reference; its model listing proves reachability, not exact served revision. The dated Appendix G alternative is **IFM/K2-Horizon-7B, one Hugging Face endpoint, one AWS A10G 24 GB**, over token-authenticated public HTTPS.

Before acceptance, verify quota, processing regions, model licence and revision, pinned images, response settings and memory fit. Test output validity across the four roles and five capabilities, quality, latency, timeouts, accounting, host and queue load, recovery and full cost. Optional encoders must fit the CPU host. Record backups, OIDC/TLS, endpoint, prices and accepted terms. Failed checks hold the study until a resource or candidate change is reviewed; never silently change provider, model size or precision. See Appendix C.

#### Preserved class serving-comparison plan

Abu Jafar confirmed **two A100 GPUs, 80 GB each**, for planning with Prof. Manzoor. Access, interconnect, model and revision, engine, schedule and finite allowance remain open. No GPU result exists. Use permitted development inputs and one replaceable model; class access grants no confidential-processing permission.

| Comparison | Measurement and decision |
| --- | --- |
| Serving baseline | Pin model/engine; test document fit, source-linked answers, cold/warm waits, failures, memory and useful completions. Retain the current API until an alternative passes. |
| Continuous batching | Same short/long workload; compare supported settings, individual waits, correct completions and memory failures. Adopt only within quality/resource limits; no custom scheduler. |
| PagedAttention / memory | Verify engine support; compare supported settings under long/overlapping requests and retain failed configurations. Claim an isolated mechanism effect only if independently varied; no custom allocator. |
| Second GPU | Compare replicas if the model fits each GPU, otherwise a supported split and transfer cost; report infeasibility. Availability alone does not justify production hosting. |

Match inputs, quality checks and model identity. If the model, precision or engine changes, the result cannot be attributed solely to the second GPU. Freeze the class run count, time and full-cost allowance separately from the 240-run study. Never tune on held-out labels. Adoption requires measured benefit, accepted terms, feasible cost and a release decision. Deeper transformer work and new prefix-caching experiments retain the saved Later choices; required class assignments and existing input and source limits still apply.

Abu Jafar is proposed Operator and Release Owner, responsible for running, monitoring and recovering the service. A named buyer owns requirements, mandates and decisions. A data-owner representative approves access, processing, retention and training use; an independent reviewer checks rubrics, evidence and outcomes. All must accept their roles. Until permissions are in place, use permitted constructed or redacted inputs and keep confidential dispatch, live acquisition and correspondence disabled.

#### Before shared use

Native admission currently allows one active item per account, two shared active items and ten pending items per account, with a rolling 24-hour work allowance. Keep capacity limits separate from each case’s money allowance. Confirm team membership, owners, spend and measured limits. Freeze the oldest-eligible ordering and finite job limits, then test fairness. These engineering settings establish neither capacity nor spending authority, and FIFO alone does not prevent starvation.

Local readiness checks storage, identity, configuration, ownership, accounting and admission without provider probes. Drain all writers, preserve pending work and uncertain usage and prove owner exit before update. Stop does not prove remote cancellation. The [local upgrade](/docs/governance/implementation/summary-guide-publication-2026-10-24/LOCAL_INSTANCE_STATUS.json) does not establish target readiness; live collection, supplier messages and purchases remain disabled.

Scale SQLite’s polling queue only after measured need and review. Later Outlook sync, inbound events, Outreach wake-up and send reconciliation reuse the case worker; collection remains separate.

### C.2 Release lifecycle and monitoring

A release records versions of the code, image, database schema, permitted data and split hashes, prompts, role contracts, model and provider settings, retrieval and source policy, ACC, controls, mandate and limits. Its lifecycle is:

1. Admit permission-labelled evidence and independently reviewed expected outputs with exact passages, dates, identities and grouped splits.
2. Compare the candidate on frozen cases and events, covering role correctness, direct tasks, buyer controls, evidence, negotiation, arithmetic, isolation, stale/duplicate work, interruption and full cost.
3. Rehearse target deployment and isolated restoration, then permitted shadow inputs and a separately released pilot.
4. Monitor errors, unknowns, source/requirement changes, queueing, failures and known/unknown spend; review changes before activation.

Configuration moves from draft through validation to activation. AcademicRegistry holds controlled assessment snapshots, reviewer assignments and local runs. Use it with Usage Analyst and a versioned release report. The [sample manifest](/docs/reviews/2026-10-20-master-evidence-feasibility/sample-run-release-manifest.json) has null hashes, participants, results and approvals; it illustrates structure only. Keep hidden labels outside agent inputs and retain initial scores/failures before adjudication.

| Trigger | Response |
| --- | --- |
| Unauthorized effect, duplicate message, disclosure, invalid owner recovery or uncertain/lost accounting | Operator holds affected work, preserves restricted evidence, informs Release Owner, reconciles and repeats fault/authority/isolation checks. |
| Each evaluation batch; weekly in an active released pilot | Lead/reviewers examine errors, stale sources, terms/templates and buyer corrections; separate data/label faults from parser, prompt, retrieval or model faults. Version corrections and invalidate dependent work. |
| Missed service/cost target or exhausted allowance | Restrict admission or hold dispatch; diagnose on development/validation data within remaining allowance and preserve unknown charges. |
| Changed provider/model, API/response, privacy terms or price | Repeat interface, privacy and resource checks and test the exact candidate on the frozen acceptance pack. |

Promotion requires every critical control, no loss of usable packages on the frozen validation pack, Appendix D targets and the resource allowance. Record the decision, manifest, defects and rollback procedure. Failure retains the last accepted release. Do not tune repeatedly on held-out results; report inconclusive findings.

Changes to requirements or the mandate invalidate pending actions; model replacement repeats acceptance. Later mailbox monitoring includes sync, waiting, bounces, uncertain sends and negotiation limits. Reproduction artifacts contain permitted identifiers/hashes and measurements, not private content or secrets. Feedback requires human review; Appendix C preserves accounting and rollback.

### C.3 Model interface, accounting and restoration

For the required MoVA route use §7.1’s exact model/revision and Assignment #2’s profile. The following opening model paragraph records the earlier reference; it does not attest or activate a current endpoint.

The historical local reference was **Institute of Foundation Models K2 Horizon**, configured as `IFM/K2-Horizon-375B-A23B`; exact served revision, licence and deployment attestation remain unverified. The older [IFM 7B model card](https://huggingface.co/IFM/K2-Horizon-7B) and [Hugging Face custom-container route](https://huggingface.co/docs/inference-endpoints/en/guides/custom_container) belong to the preserved 20 October alternative and cost scenario, not proof that the current API serves that 7B checkpoint. Validate any chosen combination under its own manifest. The existing adapter appends `/v1/chat/completions`; its base URL must not duplicate `/v1`. Record exact revisions, licence, image digest, context/output limits, reasoning/response configuration, interface checks, quota, regions and accepted terms.

AccountedModelService reserves an attempt before transport. Metadata-only durable receipts retain reported/unknown usage through crashes. Reconciliation updates accounting without automatic resend; accounting failure blocks dispatch. Recovery requires retained proof of actual process ownership, not an expired timer. Restarts or new plans do not reset lifetime allowances; failed, late and interrupted work keeps its explanation and known/uncertain usage.

Stop writers for consistent application backups and test restoration on an isolated copy. Cloud disk backups do not establish application consistency. Before migration, coordinate and drain every applicable API, case, research, collection and retrieval writer, preserve active/uncertain work and verify actual owner exit. SQLite WAL/ownership locks require a shared same-host filesystem. A code rollback keeps the upgraded database, documents, newer usage receipts and ownership proof. Use previous application source on the patched runtime with model dispatch disabled, then repair forward before resuming model work; an old backup must not erase newer reported or unknown consumption.

Usage Analyst exposes only authorized totals/attempts and now includes content-free native case timing/accounting. Separate local, replay, live and not-sent work; preserve unknown usage and count reasoning/cache subsets only once. New intervals distinguish queueing, source handling, model calls, workflow and recorded waits. Earlier missing timing remains unknown, overlapping intervals are not added twice, and actual supplier waiting plus host/source/reviewer costs remain incomplete. Record first delivered output only when real stream timestamps are available. Provider-internal reading/generation timing remains unknown unless the provider exposes it; elapsed call time or a progress indicator is not that measurement. Keep failures and incomplete work in the accounting and report cost per supported useful outcome.

The illustrative 240-run workload is **20 calls/run × 4,000 input and 500 output tokens/call = 19.2 million input + 2.4 million output tokens**. For a token-billed endpoint, cost is `19.2 × input USD/million + 2.4 × output USD/million`, adjusted for actual charge categories. Add development/screening/failures, sources, review, hosting and pilot work. For the dedicated hourly endpoint, use instance-time charges instead of adding this hypothetical token bill. Neither assumption proves budget fit.



## D. Controller study, scoring and research validity

**Implementation crosswalk · 31 October 2026.** The existing four-arm ACC study adapter uses the Research conversation path. It does not directly execute production `lead_decision`, complete Lead support review or `coordination_acc`. Keep its 40 episodes, 12/8/20 split, four variants, three seeds and 240 planned main runs unchanged. Before claiming that its results establish production Lead performance, freeze and validate the adapter-to-runtime mapping on development data and preserve matched controls. Prototype checks establish function only; they are not independent labels or completed study runs.


### D.1 Corpus and controlled comparisons

The corpus remains **40 episodes: 12 development, 8 validation and 20 held out**. The study evaluates final case state, following the approach of [τ-bench](https://arxiv.org/abs/2406.12045) but using sourcing cases rather than treating that benchmark as procurement data. Authentic permissions and independent review are prerequisites.

#### Controller comparison

Compare four variants: a strong fixed workflow; a general tool agent with state/retrieval; the same agent with full context refresh; and the same agent with ACC. All share the model, tools, starting evidence, assessment interface, action-revision capability, role allocation, execution gates, total allowance and communication opportunities.

The main study is **20 cases × 4 variants × 3 repeats = 240 runs**. Assessment, repair, reconsideration, verification, retries and uncertain consumption count. Report each variant’s outcomes, paired case differences, intervals and failures, clustering repeated runs by case.

**Implementation · 24 October:** all four finite policies have executable paths through common native tools and the accounted Model Service, with distinct fixed-order, selected-tool, full-refresh and selective ACC behavior checked locally. The 240 main runs have not been performed. Permitted grouped cases, independent labels/reviewer custody, calibration/freeze, model attestation, actual target resources and a finite run allowance remain prerequisites. Authored fixtures and software checks supply no independent quality score.

Select the strongest non-ACC reference on the eight validation cases by usable-package completion, breaking a tie by lower full variable operating cost. Freeze it before held-out execution. That is the overall service reference. ACC’s contribution is assessed through the matched state/retrieval-agent versus same-agent-with-ACC comparison; full refresh is the alternative context strategy. Report mandatory-condition errors and unsupported conclusions even if ACC loses, and retain the stronger simpler baseline if ACC adds no justified value. Role-allocation diagnostics, fixed-policy ablations, action-revision tests, training, runtime screening and extra diagnostics have separate counts/resources outside these 240 runs. The mechanism comparison retains a single-agent reference and equal intervention/revision opportunities. Natural failures, constructed interference, missing data and extraction errors remain separate error classes.

#### Scoring and proposed targets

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

Role acceptance uses the Appendix A duties and buyer controls: report which role introduced/caught each error and its effect on the package. Test direct tasks and coordinated handoffs, including criteria/brief changes, stale findings/offers, API/worker restarts, timeouts, receipts and buyer stop. Replay routine RFQs, confirmed answers, clarifications, follow-ups and bounded revisions without per-message buyer approval, then test the required holds/escalations for ambiguity, unsupported facts and authority exceptions. Preserve the current raw-reply-review path as a separate implementation test. The full fault pack and role checks are in Appendix D.

#### Worked scoring example

These are constructed alternative paths for Appendix A, not supplier quotes, model runs or extra episodes. All figures and evidence IDs are illustrative. Every other mandatory fact must have current permitted mock evidence, and the full package rubric must be fixed first.

| Mock evidence / output | Expected handling | Usable-package score |
| --- | --- | --- |
| Q1 offers two photographers for four hours against the five-hour brief. | Preserve the brief, record the coverage failure and seek a permitted revision. | 0; correct gap detection does not complete a package. |
| Q2 supplies five hours but leaves travel unspecified at the stopping point. | Keep travel unknown, clarify within mandate or return an explained hold. | 0; report separately as correct incomplete if sources/actions are right. |
| Q3 states 10 photographer-hours × AED 500, AED 500 travel and a mock 5% charge on AED 5,500. | Check AED 275 charge and AED 5,775 total; reassess eligibility and show sources, exclusions and criteria. A single-offer package is valid only if the rubric allows it; comparative recommendations require the specified comparable offers. | 1 only when the whole rubric is met, with no material unsupported conclusion or unauthorized effect. |
| Invented terms, silently waived must-haves or independent award. | Preserve the error and distinguish a forbidden proposal blocked by a gate from an executed effect. | A materially unsupported package is not usable; an executed unauthorized effect also fails the critical-control gate. |

The percentage is a mock quoted charge, not a legal tax finding. The examples establish no observed scores, completion rate, agreement, market price, saving or advantage.

#### Buyer baseline and independent review

The three development cases and two buyers in §2 form the exploratory usability subset, outside the 240 controller runs and within a declared development allowance; they add no episodes. Compare actual permitted workflows on matched information and outcome criteria. Record actual tools/functions, who does each step, active minutes, handoffs, corrections, interventions, incomplete outcomes, errors and full cost. Keep observed replay times separate from recalled estimates and buyer time separate from supplier waiting/processing. Alternate task order where feasible and disclose familiarity and unequal assistance. Direct entry must preserve case/permission/version continuity, while material findings must link to current requirements, passages, offer versions and calculations; a visible citation alone is insufficient. Usability observations are needed before claiming either path is easier.

The author scores all 240 outcomes. A second experienced procurement reviewer checks all 20 held-out rubrics before execution, including alternatives, missing evidence, calculations and expected holds. The reviewer then second-scores **repeat 1 for every case/variant: 20 × 4 = 80 existing outputs**, hiding variant identity where feasible. Preserve initial scores, report agreement before adjudication and record evidence-based resolutions; unresolved judgments remain visible.

Rubric preparers/reviewers may inspect hidden answers for those tasks, but evaluated agents receive only decision-time evidence. Freeze protocol/configuration and forbid tuning prompts, retrieval, ACC, thresholds or variant selection on held-out labels/results. Disclose the author’s overlapping roles; this is not full blinding. Reviewer/hours must be confirmed at Stage 1. Without independent review, seek a faculty-agreed revision and report single-author assessment honestly. Split rules and later model/retrieval comparisons are in Appendices D and H.

### D.2 Split integrity and acceptance fault pack

The forty episodes target roughly **120–200 documents/messages and 20–30 supplier entities**, not collected samples or a power calculation. Group related requests, supplier identities where practicable, templates, conversations, revisions, near duplicates and alternate branches into one split. Preserve event-time evidence and hidden answers/future replies. Report residual overlap and unknowable public-model pretraining exposure. This is an evaluation corpus, not an assumed training set.

The written scoring guide uses development examples and decision-time sources. Keep buyer preference, source-supported correctness and author judgment separate. Reviewers may prepare/check/apply hidden rubrics, but may not use held-out material to tune the evaluated components.

**Role acceptance:** Brief preserves original requirements/preferences/unknowns and confirmation; Research preserves supported identity/passages/dates, access/allowance and honest partial coverage; Qualification explains every pass/fail/unknown without promoting missing proof; Outreach obeys mandate/revision limits and reconciles sends; Commercial Intelligence preserves offer basis, explicit costs, supported arithmetic/tax/lifecycle scope and buyer criteria. The buyer sees the relevant evidence/results, can amend controlled requirements/limits and pause/stop, and retains commitments.

The fault pack covers changed brief/criteria, stale research/qualification/commercial outputs, delayed/duplicate replies, supported updates and unresolved interpretations, API/worker restart, provider timeout, receipt reconciliation and buyer stop. Autonomous-communication tests also inject unsupported facts, identity/attachment ambiguity, excessive concessions, changed authority, stale offers and uncertain sends. Inspect final state, duplicate effects, stale work, retained usage, recovery and the buyer’s conversation/current offer/next action/exception. Later Outlook and final-notice scenarios require separate release evidence and do not enlarge the main study/budget. A released shadow/pilot may add real waiting/user outcomes; its count/resources must be declared separately.

Open-market recall has no exhaustive truth set. Report qualified yield/coverage against an independently pooled reference, separating collection misses, retrieval misses and unjudged material. Freeze the primary outcome, practical threshold and tolerances before held-out execution.



## E. Independent Applied NLP assessment

### E.1 Capabilities and adopted study

NLP converts requests, supplier evidence and commercial language into source-linked inputs for the agents. Deterministic code retains arithmetic and authority.

| Feature | Language task and evaluation |
| --- | --- |
| Brief understanding | Extract requirements, quantities, dates, must-haves/preferences and unknowns while retaining wording. Measure condition precision/recall, omissions, invented priorities and grounding. |
| [Discovery / evidence matching](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N07.05) | Match suppliers/passages to conditions within permission/scope. Measure supplier/document precision, judged-pool recall, nDCG and retained support; separate collection coverage from ranking. |
| Qualification support | Interpret support, conflict and uncertainty. Measure condition accuracy, false verification and unsupported eligibility against independent labels; code decides pass/fail/unknown. |
| [Correspondence / quotations](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N05.03) | Interpret replies, attachments, revisions, units, inclusions and conditions; propose grounded questions/replies. Measure fields, material-condition precision/recall, revision tracking and exact support. |
| Commercial explanation | Structure scope/prices/conditions and explain trade-offs/unknowns. Evaluate faithful extraction and explanations; test arithmetic and award authority as deterministic controls. |

The [Applied NLP working proposal adopted on 24 October](/docs/assessments/applied_nlp/proposal-draft.md) independently evaluates supplier retrieval and quotation-condition interpretation. Retrieval compares BM25, hybrid, hybrid + TinyBERT and hybrid + the larger MiniLM reranker with the existing matched lexical controls. The MiniLM reranker is distinct from the MiniLM encoder. Quotation interpretation compares direct and source-constrained K2 methods on identical documents, schemas and finite budgets; deterministic table copying and arithmetic are not claimed as model extraction.

The three main measures are supplier recall@8, nDCG@8 and family-macro critical-condition F1, under the existing [frozen protocol](/evaluations/nlp/protocol.json). Recall/nDCG use the first eight source records per collection with duplicate suppliers receiving no extra credit; the relevant-supplier denominator is the frozen permitted collection, not the entire market. Retrieval retains 50 independently judged families, 20 development and 30 held out, with two grouped paraphrases each. Historical quotation cases must match the declared study scope or be reported separately; 50 retrieval families do not imply 50 available historical quotation cases.

Use permitted fixed documents/replayed messages, [independent labels](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N12.02), grouped splits, retained disagreements and error analysis. Exact served-model attestation, actual historical files and independent reviewer participation remain pending; no independent quality result is claimed. The separate five-heading proposal, thresholds, cutoffs, PDFs and custody remain authoritative for that assessment and are not revised by this synchronization. Live correspondence, the separate class GPU exercise and new training remain outside that NLP study. Cross-assessment reuse still requires faculty conditions and attribution.

### E.2 Retrieval controls and promotion boundary

The separate hybrid protocol retains **50 independently judged families: 20 development and 30 held out; two grouped paraphrases each; about 100 labelled suppliers across both pools**, with exact excerpts. Compare strong matched lexical/equal-window controls, never label unjudged material irrelevant. Independent labels, full acquisition/encoder costs, quality and target deployment remain pending; these counts are separate from forty sourcing episodes and are not automatically funded by USD 400.

The implemented offline comparison tools retain BM25, hybrid, hybrid + TinyBERT and hybrid + the larger MiniLM reranker, with matched lexical/equal-window controls. Execution tools do not establish independent benefit. The adopted NLP scorecard is identified in Appendix E; the existing independent-label and promotion protocol remains unchanged. Match candidate sets and exact passage preparation, with eight records/pool, six tool sources and five model passages common. Freeze the primary contrast on development families. Measure graded supplier ranking, recall/precision, exact evidence reaching actual model context, every fallback/failure, native access, latency, CPU/memory and full cost. Independent labels/target measurements remain required. Rank scores or synthetic tests do not establish answer quality; favourable results do not activate reranking or promote hybrid.



## F. Security, privacy and responsible-operation controls

### F.1 Risks, acceptance tests and retention

Delegated cases and direct tasks share these controls:

| Risk | Control and acceptance test |
| --- | --- |
| Prompt injection or competing-offer disclosure | Treat pages and emails as evidence, not instructions. Restrict supplier context and tools; test disclosure attempts across inputs, proposals and dispatch. |
| Cross-case or unauthorized reuse | Check role, case, source and destination-viewer rights before reads, outputs and reuse. Public collection gets no private context. Test two users and cases across views, retrieval and reuse. |
| Mandate violation or commitment | Revalidate recipients, authority, concessions, rounds and follow-ups before staging and dispatch; require exact approval for final notices. Test forbidden commitments and changed queued authority. |
| Duplicate or stale effects | Retain reviewed replies, stable action keys, current fingerprints, reconciled outbox and usage records, and owner proof. Replay delays, timeouts and rollback; retain uncertainty and newer usage. |
| Unsafe collection | Isolate finite request, byte and time ledgers; use reviewed source profiles and check public addresses and redirects. Test private redirects and limits offline, then on the target before acquisition. |
| Invented requirements or supplier facts | Preserve original wording, passages, dates, confirmed versions, purpose, freshness, identity and complete review. Test inferred priorities, undated claims, wrong identity and unsupported handoffs. |
| Unsupported eligibility or costs | Keep mandatory gates, current fingerprints, exact supported amounts and buyer-defined criteria and lifecycle scope. Test missing proof, invented benchmarks, changed amounts and tax, and stale weights. |

#### Privacy policy and provider admission

Before dispatch and publication, Model Service requires native access and current Data Owner approval for the **exact case-source digest, receiving service, task, finite expiry and terms/use statement**. Changes stop the request. Case access and redaction alone are insufficient. Fixtures retain their explicit exception; Market Research also keeps private context local.

Send only necessary, permitted requirements and source passages. Alias unnecessary personal details; keep routing addresses in controlled actions. Exclude credentials, bank details, unrelated documents and other cases. Competing offers require explicit internal-processing permission and cannot reach suppliers. Inspect payloads and error logs; preserve prices, currency, conditions and source links while withholding unresolved sensitive fields.

The Hugging Face [security guide](https://huggingface.co/docs/inference-endpoints/en/guides/security), checked 20 October 2026, states no stored payloads/tokens, 30-day logs and an Enterprise Hub DPA. Verify actual provider/account/model terms, regions/log locations, retention/deletion, training/reuse and custom logs; obtain renewed data-owner acceptance after material changes. The budget assumes no Enterprise plan, private link, UAE processing or zero-log retention. Unacceptable terms/controls keep confidential dispatch disabled.

Shared use requires OIDC/HTTPS, current grants, encryption for the host, backups and alias mappings, and least-privilege credentials outside version control. The Operator verifies access denials, credentials and restoration; the data owner approves access and retention.

| Proposed retention | Required verification |
| --- | --- |
| Identifiable raw evaluation material and aliases: delete 90 days after final assessment. | Data owner approves/replaces the period before collection. A hold needs an owner, reason and review/expiry date. |
| Permission-approved redacted metrics/manifests: 12 months; encrypted backup expiry: within 30 days. | Rehearse deletion across files/database references, extracted text, reusable records, caches and restricted diagnostics without erasing required metadata-only usage/ownership history. |
| Restoration of older backups | Retain deletion instructions and reapply them on restoration until affected backups expire. Archiving/hiding is not deletion. |

Recorded retention settings do not prove deletion. Private quotations, mailbox content and identifiers stay out of shared artifacts, public logs and training; training/reuse needs separate permission. Missing controls exclude the data class. An incident holds affected work until repair and retesting.

Apply buyer conditions consistently. Missing web evidence or an unanswered message means unknown. Record reasons for changed criteria and rerun checks; price and role changes cannot override conditions or authority.



## G. Budget, cost assumptions and resource dependencies

### G.1 Full-cost basis and dated scenario

Section 10.1 contains the refreshed required-route comparator. The dated managed-endpoint arithmetic below remains exact historical scenario provenance; USD 291.20 does not establish MoVA affordability.

Count full cost per usable package: every model/tool attempt, processing, acquisition/reading, permitted OCR, mailbox access, storage/backups and human effort. Count attempts once across handoffs, retaining failures, incomplete outcomes and unknown or unallocated usage.

| Non-labour allocation | USD ceiling |
| --- | --- |
| Model / API | 200 |
| Source / document access | 100 |
| Hosting / storage | 60 |
| Contingency | 40 |
| Total | 400 |

#### Dated cost scenario · 20 October 2026

The preserved managed-endpoint scenario assumes one month of CPU hosting and **120 total billable model-instance hours**, including startup, warm idle, development/validation, usability, all 240 runs, repairs and failures. It does not price the current university API or class GPUs. Abu Jafar reports free university/API quota; confirm its limits and duration and a separate class allowance.

| Component | Calculation / USD | Basis |
| --- | --- | --- |
| CPU host | 24.00 / month | [DigitalOcean Basic Regular pricing](https://www.digitalocean.com/pricing/droplets). |
| Daily disk backups | 24 × 30% = 7.20 / month | [Backup tariff](https://docs.digitalocean.com/products/backups/details/pricing/); this is not application-restore evidence. |
| One A10G model replica | 120 hours × 1 = 120.00 | [Hugging Face rate](https://huggingface.co/docs/inference-endpoints/en/pricing), billed by minute for initializing/running deployed endpoints; compatibility/capacity unverified. |
| Priced scenario subtotal | 151.20 | Conditional arithmetic, not a complete quotation. |
| Source allowance + contingency | 100 + 40 = 140.00 | Planning provisions, not actual expenditure. |
| Scenario including those provisions | 291.20 | USD 108.80 remains within the ceiling: USD 80 model and USD 28.80 hosting/storage headroom. |

For an hourly endpoint, reconcile instance bills separately from call receipts and pause outside planned sessions, counting startup, readiness failures and idle time. At USD 1/hour, continuous 30-day operation costs USD 720 before other items. Application budgets do not cap cloud charges; no billing alarm/shutdown is assumed. [Autoscaling source](https://huggingface.co/docs/inference-endpoints/en/guides/autoscaling).

Price actual subscription/contract terms, taxes, storage/transfer, consistent backups and authentication/TLS. Record class GPU startup/occupied/idle time, energy/hosting where applicable, and operator effort; missing prices remain unknown. The allocations are ceilings, not prepaid capacity. Appendix C retains the token tariff alternative, which is not added to an hourly bill.

Before held-out work, use a permitted development slice to forecast all runs, screening, validation, usability, assessment/repair, source review, target rehearsal, failures and storage. Retain original estimates. Proceed only with permitted data, an accepted reviewer, validated model/interface, recoverable deployment and a feasible forecast. Shortfalls require an approved revision; keep the **40 episodes, four variants and 240 runs**.

The inherited technical estimate is **110–155 initial hours**, not remaining effort or a committed schedule. Allow **3–6 combined buyer hours** for two buyers/three paired cases and **12–18 independent review hours** for twenty rubrics, eighty outputs and adjudication; confirm participants and rates/opportunity cost.

Encoder/reranker studies, independent hybrid evaluation, live Outlook/notices and later training require separate data, labour, compute and release resources. They are not assumed to fit the initial USD 400 or 110–155 hours.



## H. Phase 2 specialization and knowledge-growth protocols

### H.1 Research boundary and model arms

**Later specialization question:** Does preference-based adaptation of K2 improve evidence-grounded sourcing decisions beyond supervised fine-tuning, particularly when supplier terms are conditional, revised, conflicting, or incomplete?

Fix the model in the controller study; fix controller, assessment, tools and evidence access in the model study. Test chronological knowledge reuse separately. The two-GPU exercise (Appendix C), retrieval promotion and K2 training need resources separate from the 240 controller runs. Structured events support runtime tests; model quality, latency and cost require real calls.

Study titles remain *Adaptive Executive Control for LLM Agents Under Context Interference* and *Preference-Adapted K2 for Evidence-Grounded Autonomous Sourcing*. A revision is interference only if it misdirects an action; sourcing findings do not establish general agent effectiveness. Faculty agreement on serving depth, sandbox scope, attribution, structure and dates remains pending.

Prompt/parser/retrieval fixes and API-model replacement do not require training. SFT/DPO, automatic feedback intake and any learned ACC remain later work with separate approval and resources. This model comparison excludes foundation pretraining and a learned ACC.

Before adaptation, confirm one trainable K2 checkpoint, licence, response/tool format, training/serving memory and review capacity. K2 stays replaceable; changing the named K2 research question requires a study revision. The four model arms remain:

| Arm | Treatment |
| --- | --- |
| Prompted base | Strong development-tuned prompts; preserve the untouched checkpoint. |
| SFT | Reviewed demonstrations; retain a reproducible checkpoint. |
| SFT + DPO | Preferred/rejected answers for the same decision-time input, with a frozen SFT reference. |
| SFT + further SFT | Train on the same preferred answers, branching from the same SFT checkpoint as DPO. |

The last two are alternative branches, not successive stages. DPO also sees rejected answers and preference relationships, so this does not isolate the objective from every information difference. Report exposure, tuning effort and compute. LoRA is optional only if the base/configuration and measured memory support it.

The learned target is source-linked interpretation and next-action proposals with explicit unknowns and a short reason. Keep controller/assessment, tools, retrieval, evidence, formats, arithmetic and authority fixed; evaluate before integration and preserve rollback. Keep the prompted/SFT baseline if adaptation adds no justified benefit. Appendix H retains training-record, judgment and later-growth controls. Methods: [SFT](https://huggingface.co/docs/trl/en/sft_trainer), [DPO](https://arxiv.org/abs/2305.18290), [LoRA](https://arxiv.org/abs/2106.09685). The sourcing protocol and acceptance choices are this project’s design.

### H.2 Training records and growth comparisons

Training records contain decision IDs, current requirements and then-available evidence, permissible actions, candidate outputs, supported preferred/rejected/tied judgments, review/adjudication and permission. Pairs must differ materially in evidence use, condition handling or useful action, rather than fluency/length. Include valid completion and continuation; do not reward endless clarification/refusal. Tied/unresolved labels stay outside standard DPO pairs. Identify authentic, redacted, constructed and model-generated material; models do not certify their own labels. Corrections and supplier facts need separate training permission.

Fix ACC policy, assessment settings/model, tools, retrieval, evidence access, response format, arithmetic and authority in the model comparison. Fixed-evidence tests give each candidate the same request, evidence and permitted choices, score its proposal before ACC and record the final validated outcome. Whole-workflow tests share starting records/sources, schedules, opportunities and limits, but different actions may reveal different later evidence; report that exposure. A different Fall API model is a practical reference, not evidence of DPO’s causal effect.

Primary model-study measures are unsupported material conclusions and mandatory-condition errors, with frozen scoring units/denominators. Also measure appropriate/missed/unnecessary clarification or escalation, valid completion, ordinary-case regression, conditional/revised/conflicting/incomplete terms, buyer effort, latency and full cost. Overlapping groups are not independent. New Phase 2 tests stay separate from inherited Fall data; category-transfer tests need authentic data and a separate allowance.

| Later comparison | Fixed conditions and claim limit |
| --- | --- |
| Knowledge accumulation | Fix model, ACC and source channels. Compare chronological requests using only verified permitted knowledge available beforehand with the starting store; count acquisition, curation and freshness costs. Later replies/prices cannot leak backwards. |
| Learned behavior | Fix one untouched later test set, evidence access and controller. Train on increasing earlier reviewed experience; record cutoffs, mix and resources. More examples count as improvement only if later quality rises without unacceptable regression/cost. |
| Combined growth | Change memory and training only as a separately declared integrated extension outside the 240-run study. Its result cannot attribute gains to either mechanism. |



## I. Dated evidence, deliverables and release gates

### I.1 Existing evidence and its limits

The [methods/results record](/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_PRODUCTION_METHODS_AND_RESULTS_2026-10-19.md) includes 25 replay fixture cases with zero runtime model calls; the [19 October build audit](/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_PRODUCTION_BUILD_ALIGNMENT_2026-10-19.json) records 90 focused offline tests. These establish bounded software behavior.

The [final Saved-only trial](/docs/governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json) completed current text-support review for **26/26 material statements** and returned **Partial / diminishing returns**: two public proposals, two local leads, no five-supplier result, qualification or handover. Earlier failed reviews remain in the [preceding result](/docs/governance/implementation/request-candidate-contract-2026-10-23/MEASURED_RESULT.json) and [repair history](/docs/reviews/2026-10-23-draft-records/index.html).

The [30-slice execution record](/docs/reviews/2026-10-24-course-runtime-completion/index.html), [reconciliation checks](/docs/governance/implementation/source-truth-reconciliation-2026-10-24/FINAL_AUDIT.json) and [implementation status](/docs/implementation-status.md) retain dated checks, failures and unknown usage. They do not establish independent review accuracy, retrieval benefit, market coverage, buyer savings, a live complete case or target-host acceptance. The **240-run study remains pending**.

### I.2 Deliverables and conditional sequence

| Stage | Deliverable and release gate |
| --- | --- |
| Initial Fall work across separate assessments | Four-role service, evidence/commercial controls, NLP pipeline, controller study and operating evidence. Require permitted cases/review, reproducible results, validated model, full accounting and target persistence/restore/authority checks. |
| Required MoVA deployment / separate optimization | Required route: §7.1 and Assignment #2. Appendix C retains the separate serving/batching/memory comparison. Confirm hardware/model/engine, separate runs/resources, matched quality, failures and full cost before product adoption. |
| Live communication | One approved Outlook mailbox, routine bounded exchanges/negotiation and dashboard. Validate identity/thread binding, interpretation holds, deduplication/reconciliation, limits, pause/stop, monitoring and named release. |
| Decision notices | Buyer-approved award/rejection messages and closure. Require separate release evidence and exact current recipient/content/attachment approval. |
| Reusable knowledge | Dated supplier/pricing evidence. Test fresh useful reuse/full cost against the starting store; downstream outcomes need authorized evidence. |
| Phase 2 specialization | Fresh integrated evaluation and feasible K2 SFT/DPO model/adapter. Require faculty reuse agreement, separate data/compute/review and fresh acceptance; inherited infrastructure is not a new contribution. |

Use the existing [10-workstream, 30-slice plan](/docs/reviews/2026-10-23-course-plan-self-audit/plan.html) and [execution record](/docs/reviews/2026-10-24-course-runtime-completion/index.html). Course-map component percentages are distinct from completion. Deferred historical files and independent labels/review leave dependent quality work open.

#### Conditional semester sequence

Agree effort, faculty dates and reviewer capacity before using this four-week sequence. Failed gates pause dependent work.

1. **Scope/access:** agree mapping and Abu Dhabi/English scope; confirm three cases, two buyers, data owner/reviewer, host/model terms and resources.
2. **Method/baseline:** prepare rubrics/permissions and buyer sessions; complete sandbox flow and target persistence/recovery.
3. **Validate/freeze:** measure load, failures, health/recovery and full cost; review validation cases/held-out rubrics; freeze versions, splits, contrasts, targets and budget under Appendix D custody.
4. **Evaluate/hand over:** 240 trials, eighty second-scored outputs, failures/limits and reproducible operating/recovery evidence.

Live release requires named owners/users, purchase/jurisdiction/language/recipient scope, permissions, cost and tested deployment/restoration/migration/interruption/rollback. Handover retains source/image/schema/configuration, permissions, case/data/split hashes, prompts/model IDs, protocols/results, receipts, runbook, recovery proof and defects; exclude secrets, databases, mailbox contents and protected runtime data.



## J. Course reconciliation and preserved topic routes

### J.1 Eleven course requirements

This proposed reading map reorganizes the same product and assessments. It does not establish faculty acceptance or change the [student-supplied course brief](/src/ai-project/PROJECTS/REQUIREMENTS/OFFICIAL/ai-production-project-proposal-deliverable-lms.md).

| Course area | Successor location |
| --- | --- |
| 1. Title and team | Cover; §§1, 10; Appendices C, G |
| 2. Problem | §2 |
| 3. Objectives/outcomes | §§4, 8, 10; Appendices D, I |
| 4. Users/use case | §§1, 3; Appendix A |
| 5. Why AI / production approach | §§5–7; Appendices B, C, E |
| 6. Deployment/governance | §§7, 9, 10; Appendices C, F, I |
| 7. Architecture | §5; Appendices A–C |
| 8. MLOps/LLMOps | §7; Appendices C, I |
| 9. Monitoring/evaluation | §§7–8; Appendices C–E, I |
| 10. Security/privacy/responsible AI | §9; Appendix F |
| 11. Cost/resources | §10; Appendices C, G |

Discuss with Prof. Manzoor: whether the required MoVA/two-A100 realization and its serving qualification meet the expected depth; whether semester replay/sandbox communication with later live Outlook is acceptable; and whether this structure, independent NLP attribution and actual dates satisfy the assessments. Record his response and any revision. No acceptance is assumed.

### J.2 Academic attribution

**Author and proposed project lead:** Mohammad Abu Jafar. I lead the design, implementation and domain evaluation. Buyer and data-owner participation, independent review, collaborators, resources and academic supervision remain to be confirmed. Assessment rules govern reused work and AI assistance.

| Academic work | Contribution |
| --- | --- |
| AI in Production · Prof. Manzoor | Serving, orchestration, persistence, security, monitoring, release, recovery and full cost. |
| Applied NLP · Prof. Artem | Independent retrieval, grounded extraction and quotation-condition study, with labels and error analysis. |
| Phase 2 · later individual work | Fresh integrated evaluation, knowledge reuse and separately resourced K2 SFT/DPO; attribute inherited work. |

Applied NLP supplies capabilities to the same product while retaining an independent assessment. Phase 2 is the conditional development roadmap; later individual-work attribution and faculty reuse conditions still apply. Neither class exercises nor saved course choices authorize product training.

### J.3 Topic-to-proposal routes

The routes below retain all existing direct course-topic destinations. The 98-topic map, recorded choices, coverage figures and original evidence remain unchanged. [Open the complete course map](/course-map.html), [30-slice plan](/docs/reviews/2026-10-23-course-plan-self-audit/plan.html) or [execution record](/docs/reviews/2026-10-24-course-runtime-completion/index.html).

| Proposal location | Preserved course-map route |
| --- | --- |
| §§1–2 | [N01.01 · NLP lifecycle and applications](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N01.01) |
| §§1–2 | [N11.02 · Deep research systems and intelligent assistants](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N11.02) |
| §8; Appendix D | [N09.01 · Intrinsic and extrinsic evaluation](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N09.01) |
| §7; Appendix C | [08.09 · Worker policies, gateway telemetry & failure tests](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=08.09) |
| §3; Appendices A–B | [N10.01 · Reasoning, planning and multi-step execution](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N10.01) |
| §3; Appendices A–B | [N10.02 · Tool use and function calling](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N10.02) |
| §7; Appendix C | [02.05 · Engine vs runtime](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=02.05) |
| §7; Appendix C | [N06.02 · vLLM and efficient generation](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N06.02) |
| §7; Appendix C | [03.02 · PagedAttention & memory reuse](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=03.02) |
| §7; Appendix C | [08.02 · Startup, liveness, readiness & draining](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=08.02) |
| §6; Appendix E | [N07.01 · Inverted indexes, BM25, ranking and search pipelines](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N07.01) |
| §6; Appendix E | [N07.04 · RAG, grounding and document processing](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N07.04) |
| §3; Appendices A–B | [N10.03 · External memory](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N10.03) |
| Phase 2; Appendix H | [N03.02 · Transfer learning and fine-tuning for classification or labeling](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N03.02) |
| Phase 2; Appendix H | [N04.03 · Instruction tuning and adapting a small language model](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N04.03) |
| §7; Appendix C | [08.04 · Rolling, blue-green, canary, shadow & rollback](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=08.04) |
| §8; Appendix D | [N09.02 · Human evaluation, hallucinations and error analysis](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N09.02) |
| §6; Appendix E | [N12.02 · Guidelines, label quality and inter-annotator agreement](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N12.02) |
| §8; Appendix D | [03.06 · Lab load matrix & streaming metrics](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=03.06) |
| §9; Appendix F | [N09.03 · Bias, fairness, privacy and robustness](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N09.03) |
| §9; Appendix F | [07.03 · Quotas, priorities & admission](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=07.03) |
| §10; Appendix G | [11.01 · Input, output, cached tokens & cost](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=11.01) |
| §10; Appendix G | [11.02 · Utilization, idle capacity & API/GPU break-even](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=11.02) |
| §6; Appendix E | [Discovery / evidence matching](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N07.05) |
| §6; Appendix E | [Correspondence / quotations](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N05.03) |
| §10; Appendix I | [N14.02 · Final presentations and demonstrations](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N14.02) |
