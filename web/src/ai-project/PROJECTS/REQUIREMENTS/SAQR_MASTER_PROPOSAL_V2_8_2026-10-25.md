# Saqr Master Proposal

**Autonomous Sourcing Intelligence**

Formal research title: Autonomous Supply Market Research and Commercial Sourcing.

**Reference version:** 2.8 · 25 October 2026.

**Approval status:** Editorial revision approved by Abu Jafar in patch adaa8c76. Master v2.7 and all earlier sources and locks remain unchanged. Submission, faculty acceptance and live release are unconfirmed.

**Evidence cutoff:** 24 October 2026. [Implementation status](/docs/implementation-status.md) owns measured results; the [98-topic course map](/course-map.html), [30-slice plan](/docs/reviews/2026-10-23-course-plan-self-audit/plan.html) and [execution record](/docs/reviews/2026-10-24-course-runtime-completion/index.html) distinguish course coverage from completed work. This revision grants no operational or spending authority.

## 1. Product overview and scope

Saqr helps procurement buyers research suppliers, check suitability, obtain quotations and compare offers. Five specialist agents share one saved case, its evidence and the buyer’s instructions. Buyers can delegate the case or enter through any specialist—for example, to analyse an existing offer.

The result is a supported shortlist, comparable quotations, checked calculations and a recommendation, or a clear account of missing evidence. Routine exchanges follow the buyer’s mandate; material requirement changes, exceptions and commercial commitments return to the buyer.

**Author and proposed project lead:** Mohammad Abu Jafar, CPA, CFE. I lead the design, implementation and domain evaluation. Buyer and data-owner participation, independent review, collaborators, resources and academic supervision remain to be confirmed. Assessment rules govern reused work and AI assistance.

The product spans the fourteen purchasing categories in Technical note A. Combined purchases retain one case and explicit conditions for each part. The first category is Marketing & Media; the semester replay and target-host rehearsal cover **event photography in Abu Dhabi, English documents and one bounded purchase specification per case**.

The initial endpoint is quotation readiness and a buyer decision package. Live Outlook correspondence and approved award/rejection notices are later stages. Autonomous award, signing, purchasing, payment, broad ERP integration and unrestricted negotiation remain excluded. The Saved-only Dubai pilot and independent Applied NLP Dubai benchmark retain their separate scopes.

Development proceeds from the sourcing service to tested reuse of dated supplier/pricing knowledge, then separately resourced K2 specialization. Saving a case does not train a model.

Course map: [N01.01 · NLP lifecycle and applications](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N01.01).

## 2. Problem Definition

Buyers must reconcile requirements, supplier evidence, correspondence and changing offer terms. Repeated follow-up can consume time or leave decisions based on incomplete information. The scale of this problem for Saqr’s intended users has not yet been measured.

Deloitte’s 2025 survey of more than 250 chief procurement officers across 40 countries identifies siloed working (57%) and execution capability (40%) as barriers to value delivery. It supports the broader coordination problem, not a measured Saqr benefit. [[1]](https://www.deloitte.com/us/en/about/press-room/2025-chief-procurement-officer-survey.html)

| Existing product | Documented overlap with Saqr |
| --- | --- |
| SAP Ariba Sourcing Assistant | Intent understanding, supplier discovery, event creation, bid analysis, policy-based counteroffers and award recommendations. [[2]](https://www.sap.com/use-cases/joule-assistant/sourcing-assistant) |
| Keelvar Autonomous Sourcing | Intake, supplier selection, event creation, bidding and award under buyer-defined rules. [[3]](https://www.keelvar.com/sourcing-automation) |

Saqr must therefore test the value of **delegating a case, entering through any specialist and inspecting the decision basis**. These are not established advantages over existing products.

**Hypothetical example:** A university needs photography for its commencement. Offers differ in coverage hours, deliverables and extra charges. The buyer must clarify missing terms and compare revised offers against the same requirements.

Three permitted completed development cases and walkthroughs with two buyers will establish the baseline (§9): actual tools/functions, handoffs, active time, corrections and unresolved difficulties. Distinguish missing functionality from access, configuration, integration or process problems. If no material difficulty is found, revise the value hypothesis. Without authentic access, report engineering results only. A comparable SAP trial requires separate resources and is outside this protocol.

**Problem statement:** determine the effort and decision risk involved in keeping sourcing information consistent in the intended buyers’ current workflow, then test whether Saqr reduces that effort at acceptable quality and total cost.

Course map: [N11.02 · Deep research systems and intelligent assistants](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N11.02).

## 3. Objectives and research questions

**AI in Production question:** Can Saqr’s five-agent service maintain correct results, buyer authority and acceptable latency, throughput and total cost as workload rises, supplier replies are delayed, requirements change and processes fail?

I will deploy and evaluate a desktop service with persistent cases, a background worker, one hosted model and visible evidence and buyer controls. Evaluation covers task completion, buyer effort, model errors, performance under load, full cost, context control and recovery from changed requirements, delayed or duplicate events and uncertain sends. AI in Production evaluates the deployed service; ACC is one experiment within it.

Semester communication uses replay and a sandbox. Confirmed routine exchanges follow the mandate; material uncertainty and authority exceptions are held for review. I will test the existing raw-reply-review path separately and deliver reproducible deployment, monitoring, backup and rollback evidence.

| Academic work | Contribution |
| --- | --- |
| AI in Production · Prof. Manzoor | Serving, orchestration, persistence, security, monitoring, release, recovery and full cost. |
| Applied NLP · Prof. Artem | Independent retrieval, grounded extraction and quotation-condition study, with labels and error analysis. |
| Later individual capstone | Fresh integrated evaluation, knowledge reuse and separately resourced K2 SFT/DPO; attribute inherited work. |

**ACC question:** Under the same model, tools, information access and total operating budget, can an Adaptive Context Controller reduce incorrect agent actions caused by outdated, conflicting or unrelated context and improve usable sourcing outcomes compared with strong state-management and retrieval baselines?

**Later specialization question:** Does preference-based adaptation of K2 improve evidence-grounded sourcing decisions beyond supervised fine-tuning, particularly when supplier terms are conditional, revised, conflicting, or incomplete?

Fix the model in the controller study; fix controller, assessment, tools and evidence access in the model study. Test chronological knowledge reuse separately. The two-GPU exercise (§6), retrieval promotion and K2 training need resources separate from the 240 controller runs. Structured events support runtime tests; model quality, latency and cost require real calls.

Study titles remain *Adaptive Executive Control for LLM Agents Under Context Interference* and *Preference-Adapted K2 for Evidence-Grounded Autonomous Sourcing*. A revision is interference only if it misdirects an action; sourcing findings do not establish general agent effectiveness. Faculty agreement on serving depth, sandbox scope, attribution, structure and dates remains pending.

Course map: [N09.01 · Intrinsic and extrinsic evaluation](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N09.01) · [08.09 · Worker policies, gateway telemetry & failure tests](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=08.09).

## 4. Five agents and buyer control

Buyers and sourcing specialists use Saqr; operators run it, reviewers assess results, and data owners permit use. Suppliers receive approved correspondence without internal case records or competing offers.

| Agent | Intended work and visible result | Buyer control |
| --- | --- | --- |
| Sourcing Brief Agent | Interpret the request and documents; distinguish must-haves, preferences and unknowns; propose a source-linked brief, questions and revisions. | Confirm or edit requirements, quantities, dates, priorities and mandate. |
| Market Research Agent | Investigate permitted sources and adapt to gaps. Show candidate identities, dated passages, inclusion reasons, questions, progress and allowance used. | Set goal, area, depth and allowance; clarify, pause, resume or stop; select findings. |
| Qualification Agent | Check every mandatory condition and explain pass, fail or unknown. Seek missing, conflicting or stale proof and reassess revisions. | Amend conditions explicitly, review proof and request clarification. The agent cannot waive a condition. |
| Outreach & Negotiation Agent | Send requests for quotation (RFQs), monitor replies and attachments, answer confirmed questions, clarify, follow up and negotiate within limits. Retain threads, offer versions, delivery uncertainty and next actions. | Set contacts, concessions, rounds, deadlines and limits; pause or stop; resolve exceptions and decide final commitments. |
| Commercial Intelligence Agent | Extract supported terms; check amounts, fees, discounts, tax and overlapping charges; rank eligible offers using buyer criteria. Show sources, unknown costs, price history, declared lifecycle costs and trade-offs. | Set cost scope, criteria and weights; correct interpretations, request clarification or negotiation and decide the purchase. |

Every role shares the same case, evidence, Model Service and current requirement and authority versions. Direct entry preserves these controls. Models interpret language; code checks amounts, conditions and execution.

The planned dashboard exposes thread and sync health, overdue work, offers, limits and decisions. Routine confirmed exchanges need no per-message approval; unsupported facts, excess concessions and commitments return to the buyer. Later award/rejection notices require exact current approval of recipients, content and attachments and do not sign, purchase or pay.

### Worked sourcing method

For a **constructed** Abu Dhabi request for two photographers for five hours each:

1. Brief confirms staffing, hours, location, dates and mandate; missing deliverables remain buyer questions.
2. Research records identities, dated passages, apparent fit, gaps and supplier questions.
3. Qualification flags a four-hour offer as failing the brief; unsupported availability stays unknown.
4. Outreach seeks revised hours and travel charges within current recipients, versions and limits, reconciling uncertain sends.
5. Commercial Intelligence checks revised quantities, rates, extras and stated tax, then returns an eligible comparison or explained incomplete outcome.

Record each step’s sources, interpretation, proposal, assessment/ACC, execution result and cost. Discovery is not qualification, and partial terms are not a complete quotation. See §9 for scoring.

At the cutoff, local checks cover the workspace, source-linked contracts and sandbox exchanges. Chat is advisory, and raw replies need review. The final Saved-only trial returned Partial. Independent five-role quality is unproven. Live Outlook interpretation, negotiation and notices remain later work. [Capability record](/docs/implementation-status.md).

Course map: [N10.01 · Reasoning, planning and multi-step execution](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N10.01) · [N10.02 · Tool use and function calling](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N10.02).

## 5. System responsibilities and agent harness

Models interpret requests, passages and conditional replies and propose structured outputs. Code calculates totals, checks mandatory conditions and versions, and enforces permissions. The shared harness carries work through handoffs, waiting and recovery.

| Layer | Responsibility | Evaluation |
| --- | --- | --- |
| Buyer interface | Specialist entry, evidence, current outputs and decisions. | Role correctness, usable packages, continuity, buyer controls and effort. |
| Shared harness | Role context and tools, typed contracts, persistent handoffs, assessment and ACC, budgets, execution checks and recovery. | Unsupported actions, faults, unnecessary interventions, queue delay and cost per package. |
| Model Service | One replaceable endpoint with bounded calls, reserved attempts and durable usage records. | Validity, latency, errors, known and unknown usage, and recovery without duplicate dispatch. |

The five agents are roles, not five models or servers. Every handoff retains case, requirement/authority versions, evidence, unresolved conditions and usage. Research has its own saved investigation and allowance. Brief changes require confirmation; mandatory qualification precedes preferences; Outreach obeys supplier-specific limits; Commercial Intelligence uses supported figures and buyer criteria.

**ACC sequence:** construct context → assess it → continue, retrieve/re-ground, reconstruct context, revise the action, clarify, escalate or stop → workflow validation. The initial controller uses transparent rules and requires no access to hidden model reasoning. It cannot grant authority or supply missing facts.

The §6 class exercise tests serving software and capacity through the same Model Service. GPU serving on the CPU host, custom kernels and multi-model routing remain outside initial scope. Technical note B specifies the eight responsibility boundaries and record contracts.

Course map: [02.05 · Engine vs runtime](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=02.05) · [08.09 · Worker policies, gateway telemetry & failure tests](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=08.09).

## 6. Deployment and operating ownership

The target is one pinned application image running FastAPI and a case worker on a CPU host, shared SQLite records and protected files, FTS5/BM25 search and an external model through Model Service. Compose profiles exist; building the image, deploying it to the target host and rehearsing operation remain pending.

The separate `collection` and `retrieval` worker modes run finite jobs before constructing the case workflow, language-model client or mailbox. They create no recurring jobs. The development launcher starts the API and case worker; other services require operating review. Checked-in retrieval remains BM25 with reranking off; §7 records the local trial.

| Stage | Arrangement and acceptance |
| --- | --- |
| Development / replay | Loopback, fixtures, offline sources and sandbox mail. Verify roles, direct entry/handoffs, buyer controls, evidence review, recovery and accounting. |
| Target rehearsal / shadow | Isolated CPU host, same image, OIDC/HTTPS for sharing, permitted inputs and no sends. Verify load, restoration, owner recovery and accounting-preserving rollback. |
| Bounded pilot | Named users/recipients, limits and one approved purchase scope, jurisdiction, mailbox and language. Require independent labels, source permissions, live-mail validation, owners and release. |

The CPU candidate is a **DigitalOcean Basic Regular Droplet: 2 vCPU, 4 GiB RAM, 80 GiB SSD**, with daily backups. The university API configured as `IFM/K2-Horizon-375B-A23B` is the local reference; its model listing proves reachability, not exact served revision. The dated §11 alternative is **IFM/K2-Horizon-7B, one Hugging Face endpoint, one AWS A10G 24 GB**, over token-authenticated public HTTPS.

Before acceptance, verify quota, processing regions, model licence and revision, pinned images, response settings and memory fit. Test output validity across the five roles, quality, latency, timeouts, accounting, host and queue load, recovery and full cost. Optional encoders must fit the CPU host. Record backups, OIDC/TLS, endpoint, prices and accepted terms. Failed checks hold the study until a resource or candidate change is reviewed; never silently change provider, model size or precision. See Technical note C.

### Planned class serving comparison

Abu Jafar confirmed **two A100 GPUs, 80 GB each**, for planning with Prof. Manzoor. Access, interconnect, model and revision, engine, schedule and finite allowance remain open. No GPU result exists. Use permitted development inputs and one replaceable model; class access grants no confidential-processing permission.

| Comparison | Measurement and decision |
| --- | --- |
| Serving baseline | Pin model/engine; test document fit, source-linked answers, cold/warm waits, failures, memory and useful completions. Retain the current API until an alternative passes. |
| Continuous batching | Same short/long workload; compare supported settings, individual waits, correct completions and memory failures. Adopt only within quality/resource limits; no custom scheduler. |
| PagedAttention / memory | Verify engine support; compare supported settings under long/overlapping requests and retain failed configurations. Claim an isolated mechanism effect only if independently varied; no custom allocator. |
| Second GPU | Compare replicas if the model fits each GPU, otherwise a supported split and transfer cost; report infeasibility. Availability alone does not justify production hosting. |

Match inputs, quality checks and model identity. If the model, precision or engine changes, the result cannot be attributed solely to the second GPU. Freeze the class run count, time and full-cost allowance separately from the 240-run study. Never tune on held-out labels. Adoption requires measured benefit, accepted terms, feasible cost and a release decision. Deeper transformer work and new prefix-caching experiments retain the saved Later choices; required class assignments and existing input and source limits still apply.

Abu Jafar is proposed Operator and Release Owner, responsible for running, monitoring and recovering the service. A named buyer owns requirements, mandates and decisions. A data-owner representative approves access, processing, retention and training use; an independent reviewer checks rubrics, evidence and outcomes. All must accept their roles. Until permissions are in place, use permitted constructed or redacted inputs and keep confidential dispatch, live acquisition and correspondence disabled.

### Before shared use

Native admission currently allows one active item per account, two shared active items and ten pending items per account, with a rolling 24-hour work allowance. Keep capacity limits separate from each case’s money allowance. Confirm team membership, owners, spend and measured limits. Freeze the oldest-eligible ordering and finite job limits, then test fairness. These engineering settings establish neither capacity nor spending authority, and FIFO alone does not prevent starvation.

Local readiness checks storage, identity, configuration, ownership, accounting and admission without provider probes. Drain all writers, preserve pending work and uncertain usage and prove owner exit before update. Stop does not prove remote cancellation. The [local upgrade](/docs/governance/implementation/summary-guide-publication-2026-10-24/LOCAL_INSTANCE_STATUS.json) does not establish target readiness; live collection, supplier messages and purchases remain disabled.

Scale SQLite’s polling queue only after measured need and review. Later Outlook sync, inbound events, Outreach wake-up and send reconciliation reuse the case worker; collection remains separate.

Course map: [N06.02 · vLLM and efficient generation](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N06.02) · [03.02 · PagedAttention & memory reuse](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=03.02) · [08.02 · Startup, liveness, readiness & draining](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=08.02).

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

A request or material event selects a role’s permitted context. The role proposes work; workflow code validates source, schema, versions, assessment, authority and allowance before saving or acting. The case records the result and next step.

The planned communication loop is: permitted mailbox observation → saved inbound event → source-linked interpretation → qualification and commercial checks → proposed reply or revision → assessment/ACC → current recipient, mandate, term and budget checks → saved outbox intent → dispatch and reconciliation → waiting. The sandbox currently uses authoritative templates and reviewed raw replies.

Brief changes return to buyer confirmation. Research passes supported findings and gaps to Qualification; supplier-only questions go to Outreach. Revised replies and offers trigger qualification and commercial rechecks. Permitted current answers can return to Research through a controlled handoff. Unresolved terms return to Outreach; the buyer decides on the supported package.

SQLite and protected files retain requirements, supplier identities, exact passages, source dates, quotations, messages/outbox, versions, decisions and usage. New requirements invalidate dependent work. Unknown dates/costs stay unknown; supplier assertions, independent support and superseded claims remain distinct. Quoted, accepted and paid prices are separate; estimates do not establish realized savings.

The private directory has **157 preparation fields across eight contracts**. Saved-case, directory and public-index material retain separate access and source authority; directory history is a lead, not current qualification.

The approved local trial uses hybrid retrieval and TinyBERT reranking through local CPU/ONNX behind Model Service. Checked-in examples remain BM25/off. Ranking can reorder leads but cannot qualify suppliers or authorize contact; independent benefit and target-host acceptance remain pending. Technical notes A and B retain retrieval limits, freshness/review gates, record fields and calculation rules. [Activation record](/docs/reviews/2026-10-21-market-research-activation/index.html).

Course map: [N07.01 · Inverted indexes, BM25, ranking and search pipelines](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N07.01) · [N07.04 · RAG, grounding and document processing](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N07.04) · [N10.03 · External memory](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N10.03).

## 8. Lifecycle and later model specialization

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

Promotion requires every critical control, no loss of usable packages on the frozen validation pack, §9 targets and the resource allowance. Record the decision, manifest, defects and rollback procedure. Failure retains the last accepted release. Do not tune repeatedly on held-out results; report inconclusive findings.

Changes to requirements or the mandate invalidate pending actions; model replacement repeats acceptance. Later mailbox monitoring includes sync, waiting, bounces, uncertain sends and negotiation limits. Reproduction artifacts contain permitted identifiers/hashes and measurements, not private content or secrets. Feedback requires human review; Technical note C preserves accounting and rollback.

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

Course map: related **class exercises** — [N03.02 · Transfer learning and fine-tuning for classification or labeling](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N03.02) and [N04.03 · Instruction tuning and adapting a small language model](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N04.03). Their saved “Try in class” choices do not bring K2 product training into the initial delivery. Release practice — [08.04 · Rolling, blue-green, canary, shadow & rollback](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=08.04).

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

The [methods/results record](/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_PRODUCTION_METHODS_AND_RESULTS_2026-10-19.md) includes 25 replay fixture cases with zero runtime model calls; the [19 October build audit](/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_PRODUCTION_BUILD_ALIGNMENT_2026-10-19.json) records 90 focused offline tests. These establish bounded software behavior.

The [final Saved-only trial](/docs/governance/implementation/draft-records-2026-10-23/MEASURED_RESULT.json) completed current text-support review for **26/26 material statements** and returned **Partial / diminishing returns**: two public proposals, two local leads, no five-supplier result, qualification or handover. Earlier failed reviews remain in the [preceding result](/docs/governance/implementation/request-candidate-contract-2026-10-23/MEASURED_RESULT.json) and [repair history](/docs/reviews/2026-10-23-draft-records/index.html).

The [30-slice execution record](/docs/reviews/2026-10-24-course-runtime-completion/index.html), [reconciliation checks](/docs/governance/implementation/source-truth-reconciliation-2026-10-24/FINAL_AUDIT.json) and [implementation status](/docs/implementation-status.md) retain dated checks, failures and unknown usage. They do not establish independent review accuracy, retrieval benefit, market coverage, buyer savings, a live complete case or target-host acceptance. The **240-run study remains pending**.

Course map: [N09.02 · Human evaluation, hallucinations and error analysis](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N09.02) · [N12.02 · Guidelines, label quality and inter-annotator agreement](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N12.02) · [03.06 · Lab load matrix & streaming metrics](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=03.06).

## 10. Security privacy and responsible operation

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

### Privacy policy and provider admission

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

Course map: [N09.03 · Bias, fairness, privacy and robustness](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N09.03) · [07.03 · Quotas, priorities & admission](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=07.03).

## 11. Resources and feasibility

Count full cost per usable package: every model/tool attempt, processing, acquisition/reading, permitted OCR, mailbox access, storage/backups and human effort. Count attempts once across handoffs, retaining failures, incomplete outcomes and unknown or unallocated usage.

| Non-labour allocation | USD ceiling |
| --- | --- |
| Model / API | 200 |
| Source / document access | 100 |
| Hosting / storage | 60 |
| Contingency | 40 |
| Total | 400 |

### Dated cost scenario · 20 October 2026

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

Price actual subscription/contract terms, taxes, storage/transfer, consistent backups and authentication/TLS. Record class GPU startup/occupied/idle time, energy/hosting where applicable, and operator effort; missing prices remain unknown. The allocations are ceilings, not prepaid capacity. Technical note C retains the token tariff alternative, which is not added to an hourly bill.

Before held-out work, use a permitted development slice to forecast all runs, screening, validation, usability, assessment/repair, source review, target rehearsal, failures and storage. Retain original estimates. Proceed only with permitted data, an accepted reviewer, validated model/interface, recoverable deployment and a feasible forecast. Shortfalls require an approved revision; keep the **40 episodes, four variants and 240 runs**.

The inherited technical estimate is **110–155 initial hours**, not remaining effort or a committed schedule. Allow **3–6 combined buyer hours** for two buyers/three paired cases and **12–18 independent review hours** for twenty rubrics, eighty outputs and adjudication; confirm participants and rates/opportunity cost.

Encoder/reranker studies, independent hybrid evaluation, live Outlook/notices and later training require separate data, labour, compute and release resources. They are not assumed to fit the initial USD 400 or 110–155 hours.

Course map: [11.01 · Input, output, cached tokens & cost](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=11.01) · [11.02 · Utilization, idle capacity & API/GPU break-even](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=11.02).

## 12. NLP features and independent language study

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

## 13. Roadmap deliverables and release gates

| Stage | Deliverable and release gate |
| --- | --- |
| Initial / concurrent Fall studies | Five-role service, evidence/commercial controls, NLP pipeline, controller study and operating evidence. Require permitted cases/review, reproducible results, validated model, full accounting and target persistence/restore/authority checks. |
| Two-GPU class study | §6 serving/batching/memory comparison. Confirm hardware/model/engine, separate runs/resources, matched quality, failures and full cost before product adoption. |
| Live communication | One approved Outlook mailbox, routine bounded exchanges/negotiation and dashboard. Validate identity/thread binding, interpretation holds, deduplication/reconciliation, limits, pause/stop, monitoring and named release. |
| Decision notices | Buyer-approved award/rejection messages and closure. Require separate release evidence and exact current recipient/content/attachment approval. |
| Reusable knowledge | Dated supplier/pricing evidence. Test fresh useful reuse/full cost against the starting store; downstream outcomes need authorized evidence. |
| Later capstone | Fresh integrated evaluation and feasible K2 SFT/DPO model/adapter. Require faculty reuse agreement, separate data/compute/review and fresh acceptance; inherited infrastructure is not a new contribution. |

Use the existing [10-workstream, 30-slice plan](/docs/reviews/2026-10-23-course-plan-self-audit/plan.html) and [execution record](/docs/reviews/2026-10-24-course-runtime-completion/index.html). Course-map component percentages are distinct from completion. Deferred historical files and independent labels/review leave dependent quality work open.

### Conditional semester sequence

Agree effort, faculty dates and reviewer capacity before using this four-week sequence. Failed gates pause dependent work.

1. **Scope/access:** agree mapping and Abu Dhabi/English scope; confirm three cases, two buyers, data owner/reviewer, host/model terms and resources.
2. **Method/baseline:** prepare rubrics/permissions and buyer sessions; complete sandbox flow and target persistence/recovery.
3. **Validate/freeze:** measure load, failures, health/recovery and full cost; review validation cases/held-out rubrics; freeze versions, splits, contrasts, targets and budget under §9 custody.
4. **Evaluate/hand over:** 240 trials, eighty second-scored outputs, failures/limits and reproducible operating/recovery evidence.

Live release requires named owners/users, purchase/jurisdiction/language/recipient scope, permissions, cost and tested deployment/restoration/migration/interruption/rollback. Handover retains source/image/schema/configuration, permissions, case/data/split hashes, prompts/model IDs, protocols/results, receipts, runbook, recovery proof and defects; exclude secrets, databases, mailbox contents and protected runtime data.

Resolve serving depth, sandbox/live scope, thirteen-section/eleven-area structure, independent NLP attribution and dates with Prof. Manzoor (Technical note F).

Course map: [N14.02 · Final presentations and demonstrations](/src/ai-project/index.html#view=projects&project=course-map&course=nlp&topic=N14.02) · [08.04 · Rolling, blue-green, canary, shadow & rollback](/src/ai-project/index.html#view=projects&project=course-map&course=production&topic=08.04).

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
