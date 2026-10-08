# Applied use cases: evidence and personal motivation

Reviewed 24 September 2026 for **Mohammad Abu Jafar**. This review improves all twelve existing options. It does not select a project, prove novelty, confirm data access or report experiments. The autonomous sourcing proposal remains a separate application discussion, not a thirteenth candidate.

## What is known about the student

The student describes a finance background and supplied correspondence identifying finance and procurement operations responsibility. Relevant chats were read at the student's request. This supports familiarity with reporting, commercial evidence and operational decisions; it does not establish software engineering or GPU experience.

| Conversation used | User-provided basis | Permitted inference for these proposals |
|---|---|---|
| Housing Report Review | Accommodation expense periods, deductions, funding allocation and estimates in correspondence supplied by the student | Reconciliation assumptions and evidence-backed management reporting are familiar workflows. |
| Rewrite insurance tender goals | Tender/SOW service-resource requirements and cost-to-coverage framing | Scope and service quality matter alongside price. |
| Executive approval points | Several negotiation rounds and distinguishing savings from added scope/services | Decision packs need comparable commercial terms and traceable support. |
| SOW Risk Review | Several SOWs under a framework agreement and a request for precise clarification | Cross-document qualifications and follow-up questions are realistic review tasks. |
| Vendor Screening Response | Questions about source breadth and whether a source is a list or an archive | Entity evidence, source authority and retrieval coverage are appropriate motives. |

Only these generalized workflow facts are carried into the proposals. No colleague names, supplier names, organization-specific figures, private correspondence or attached employer documents are reproduced. Prior assistant interpretations of the chats are not treated as validated employer policies or legal conclusions. Public benchmarks are proposed substitutes, not permission to use employer data.

## Research method and limits

Primary sources were checked for (1) a documented workflow or existing product, (2) a feasible public task/data route, and (3) what they do **not** establish. Source dates range from established benchmarks to current documentation. This is a targeted use-case and feasibility review, not an exhaustive novelty search or a claim that these are the best opportunities in the market. Earlier per-idea close-method comparisons remain in force.

The application and the technical contribution are separate. For each option, the ordinary competent solution must be a baseline: rules, case isolation, versioned records, deterministic calculations, native idempotency, documentation updates or tuned serving controls. An application can be worthwhile even if the proposed research mechanism adds no advantage. The vLLM analogy remains a thinking discipline: a measurable bottleneck, a specific mechanism, an attribution test and full cost accounting. No comparable originality or speedup is asserted.

The sourcing product category is established; supplier discovery and quotation automation alone are not a fresh contribution. More quotations do not guarantee lower like-for-like cost, appropriate quality or better service. Registry entries substantiate particular registration facts, not overall supplier suitability. The inference options remain hardware-dependent and have an indirect connection to the student's domain experience.

## Public-source ledger

### dynamo_agentic

[NVIDIA Dynamo: agentic inference](https://docs.nvidia.com/dynamo/dev/digest/agentic-inference) — Existing infrastructure.

**Supports:** Dynamo documents agent hints, priority scheduling, cache-aware routing and tiered KV management.

**Does not establish:** Some features are evolving. Pin and inspect the deployed version; documentation is not a reproduced result.

### sap_sourcing

[SAP Ariba: sourcing assistant](https://www.sap.com/uk/use-cases/joule-assistant/sourcing-assistant) — Existing application.

**Supports:** SAP describes supplier discovery, sourcing events and bid analysis.

**Does not establish:** Vendor capability description, not independent evidence of savings or of a remaining failure.

### uae_licences

[UAE government: business licence enquiries](https://u.ae/en/information-and-services/business/important-digital-services/inquire-about-licences-names-and-activities) — Official source route.

**Supports:** The government portal identifies business-licence enquiry services.

**Does not establish:** An authoritative registration check is not a quality endorsement. API access, automation permission and entity matching need confirmation.

### finqa_applied

[FinQA: numerical reasoning over financial reports](https://github.com/czyssrs/FinQA) — Public evaluation route.

**Supports:** FinQA provides financial questions, evidence and executable reference calculations.

**Does not establish:** Static report questions do not supply source-copy dependencies, revised evidence or an operational reporting workflow.

### financebench_applied

[FinanceBench: public evaluation sample](https://github.com/patronus-ai/financebench) — Public evaluation route.

**Supports:** The public release includes 150 annotated financial-report questions with evidence and source PDFs.

**Does not establish:** The full benchmark is not public. These cases do not establish present-model failure rates or provide revision episodes.

### contractnli_applied

[ContractNLI: contract statements and evidence](https://stanfordnlp.github.io/contract-nli/) — Public evaluation route.

**Supports:** ContractNLI labels 17 hypotheses and evidence spans across 607 non-disclosure agreements.

**Does not establish:** It is not a procurement SOW or amendment benchmark. New obligations, revisions and transfer cases need separate labels.

### spreadsheet2_applied

[SpreadsheetBench 2: business spreadsheet workflows](https://github.com/RUCKBReasoning/SpreadsheetBench-2/blob/main/README.md) — Public evaluation route.

**Supports:** SpreadsheetBench 2 includes financial-model and debugging tasks with deliverable evaluation.

**Does not establish:** Reproduce numeric evaluation and recalculation first; its visualization evaluator uses Windows software. It does not supply our proposed change episodes.

### agentcompany_applied

[TheAgentCompany: workplace agent benchmark](https://github.com/TheAgentCompany/TheAgentCompany) — Public evaluation route.

**Supports:** TheAgentCompany includes financial and administrative roles in a simulated workplace with task evaluators.

**Does not establish:** Simulation is not deployment evidence. Reproduce the environment and verify task suitability, licensing and resource needs.

### stripe_semantics

[Stripe: partial-payments API change notice](https://support.stripe.com/questions/breaking-changes-to-partial-payments-api-preview?locale=en-GB) — Documented change.

**Supports:** Stripe documented the inclusion of out-of-band payments in InvoicePayment and filtering by payment.type.

**Does not establish:** A published historical change, not evidence that Mohammad uses Stripe. Reconstructed fixtures are not live-version validation.

## Dependency-Group Compute Budgets for Revisable Agent Workflows

**Proposed pilot application:** Compute scheduling for changing research briefs.

**Connection to Mohammad:** Your tender work involves changed scope, commercial comparisons and several rounds of review. That gives you a concrete way to judge whether a research result is still useful. Building the GPU scheduler is a separate systems-learning commitment.

**Practical motive:** I want a market-research service to stay responsive when a request changes, without spending the remaining budget finishing analyses that no longer answer it.

**Technical motive:** I want to test whether budgeting a whole group of dependent model calls saves more useful compute than setting priorities or cancelling individual calls.

**Illustrative situation:** A sourcing brief changes from buying equipment to a managed service while several research branches are running. Cost and delivery analyses tied to the old scope may now be wasted work.

**Build:** A serving scheduler for a multi-branch market-research service. It groups model calls by the assumptions they share and adjusts each group’s remaining compute budget when the brief changes.

**User and output:** Platform teams operating concurrent research agents for procurement and analytical users. A scheduler extension, a replayable research workload and a dashboard of valid task completions, latency and wasted GPU time.

**Evidence route:** [NVIDIA Dynamo: agentic inference](https://docs.nvidia.com/dynamo/dev/digest/agentic-inference) · [SAP Ariba: sourcing assistant](https://www.sap.com/uk/use-cases/joule-assistant/sourcing-assistant)

**Pilot data and transfer limits:** Generate controlled research traces from public briefs, with separately labeled scope revisions. Replay the same arrivals and outputs across schedulers. Validate live GPU cancellation and queue effects; trace savings alone are not serving speedups.

**Existing solution and contribution boundary:** Dynamo already exposes scheduling hints. Start with tuned priorities, individual cancellation and the maintained workflow-scheduler baselines. The proposed difference is a budget over calls sharing one invalidation risk, not adding a priority field.

**First milestone:** Reproduce one brief revision with a fixed research agent; then confirm a serving backend exposes the queue, cancellation and GPU measurements needed for a fair comparison.

**Practical test:** More independently correct completed jobs per GPU-hour without unacceptable delay or starvation for another tenant. Count all prediction and cancellation costs.

**Rejection condition:** Reject if fixed group caps or composed baselines match useful throughput, or cancellation overhead consumes the gain.

**Resources/access:** An instrumented GPU backend with cancellation and workload traces is essential and unconfirmed. Trace replay can check logic but cannot establish serving throughput.

## Joint Return-Time and Prefix-Survival Prediction for Agent KV Residency

**Proposed pilot application:** Cache planning for document-heavy agents.

**Connection to Mohammad:** Waiting for documents and data is familiar from your reporting and commercial-review work. Your cost-and-capacity perspective helps define useful service outcomes, but this is primarily an inference-engine project requiring systems support.

**Practical motive:** I want document-heavy research agents to resume quickly without reserving scarce GPU memory for contexts that will not be reused.

**Technical motive:** I want to test whether predicting return time together with exact-prefix survival improves cache placement beyond tuned tiering and return-time prediction alone.

**Illustrative situation:** An analytical agent waits for a document tool. Another request needs GPU memory. Keeping the old context may save recomputation, but a changed brief or rebuilt context could make that reservation pointless.

**Build:** A cache-placement extension for agents that wait on documents and data tools. It predicts when each agent will return and whether its exact context prefix will survive, then chooses GPU, host memory or eviction.

**User and output:** Inference-service operators supporting many agents that pause for document and database tools. A cache-placement policy and serving experiment measuring resume latency, memory use and correct-completion throughput.

**Evidence route:** [NVIDIA Dynamo: agentic inference](https://docs.nvidia.com/dynamo/dev/digest/agentic-inference) · [TheAgentCompany: workplace agent benchmark](https://github.com/TheAgentCompany/TheAgentCompany)

**Pilot data and transfer limits:** Collect tool-wait and prefix-change traces from a reproduced workplace workload. Add labeled context revisions separately. Fit only on development sessions; test on held-out workflows with real GPU/host transfers.

**Existing solution and contribution boundary:** Dynamo already supports cache-aware routing and tiered cache management. Compare native settings, tuned retention and return-time prediction. Exact-prefix validation remains mandatory; the hypothesis concerns placement efficiency, not semantic reuse of stale tensors.

**First milestone:** Measure one paused agent’s exact prefix and transfer/recompute cost on confirmed hardware. Without that access, keep this as an infrastructure option rather than claiming a completed serving study.

**Practical test:** Lower post-tool latency or higher correct-job throughput at the same memory budget. Exact prefix validation remains responsible for correctness.

**Rejection condition:** Reject if a progress-aware TTL plus simple prefix rules matches it, or transfers shift the bottleneck without improving completed jobs.

**Resources/access:** A backend exposing cache placement, host transfer and GPU telemetry is unconfirmed. API-token accounting cannot measure this contribution.

## Change-Point Control of Speculative Decoding for Tool-Using Agents

**Proposed pilot application:** Faster mixed-format analytical generation.

**Connection to Mohammad:** Your management reporting combines written explanation with structured financial analysis. That motivates the mixed workload; it does not make speculative decoding a finance-domain contribution. GPU access and low-level implementation remain major gates.

**Practical motive:** I want analytical agents to produce reports and structured tool calls faster when their work changes format, while preserving output quality.

**Technical motive:** I want to test whether detecting a change in drafting conditions and selectively resetting the controller outperforms continuous adaptation and simple phase-based rules.

**Illustrative situation:** A reporting agent alternates between explanatory prose, a structured data query and a table interpretation. A cheap draft model that helps one phase may waste verification effort in another.

**Build:** A speculative-decoding controller for mixed analytical workloads. It detects a change in draft acceptance, selectively resets its choices and briefly explores a better draft configuration while retaining exact target verification.

**User and output:** Serving teams running agents that combine financial analysis, data tools and written reports. An instrumented speculative-decoding controller with quality-preserving verification and full end-to-end timing.

**Evidence route:** [SpreadsheetBench 2: business spreadsheet workflows](https://github.com/RUCKBReasoning/SpreadsheetBench-2/blob/main/README.md)

**Pilot data and transfer limits:** Use numerical spreadsheet tasks and analytical-agent traces to obtain prose/structured phases; confirm that these phases actually change draft acceptance. Pin target, tokenizer and verification method. Real serving measurements require suitable GPUs.

**Existing solution and contribution boundary:** Existing adaptive speculative-decoding methods already change draft effort. Compare the maintained AgentSpec/SVIP/ASPIRE boundaries plus a phase-label rule. A format switch is only a useful signal if it improves verified generation after overhead.

**First milestone:** Run the same small mixed-format trace with speculation off and one fixed draft configuration. Stop if phase changes do not create a meaningful, reproducible inefficiency.

**Practical test:** A wall-clock gain over the strongest compatible adaptive-decoding baseline while preserving verification correctness; acceptance rate alone is insufficient.

**Rejection condition:** Reject if AgentSpec plus simple resets matches speed, if gains vanish at realistic batch loads, or verification correctness is weakened.

**Resources/access:** A supported GPU, compatible draft/target models and decoder integration are unconfirmed. This remains the most technically demanding serving option with strong prior overlap.

## Evidence-State-Aware Compute Allocation for Long-Horizon Reasoning

**Proposed pilot application:** Supplier and market evidence investigator.

**Connection to Mohammad:** Your vendor-screening questions distinguish official sources from archives, and your sourcing idea goes beyond the existing supplier database. That makes evidence quality and the value of the next search a natural problem for you.

**Practical motive:** I want supplier research to uncover useful options and unresolved risks without wasting effort repeatedly reasoning over missing or outdated evidence.

**Technical motive:** I want to test whether an explicit estimate of evidence sufficiency helps an agent choose between another lookup, more reasoning and repairing a stale premise.

**Illustrative situation:** A supplier appears suitable in a directory, but its activity or licence evidence is missing or conflicts with a newer source. The next useful action may be an official lookup, not a longer explanation of the same directory entry.

**Build:** A market-research agent that searches beyond the supplier database and maintains a source-backed evidence sheet. Its decision policy chooses the next lookup, extra reasoning or premise repair under a fixed budget.

**User and output:** Procurement analysts preparing a defensible market longlist before requesting quotations. A cited supplier longlist with comparable capabilities, explicit unknowns and a trace of research effort spent.

**Evidence route:** [SAP Ariba: sourcing assistant](https://www.sap.com/uk/use-cases/joule-assistant/sourcing-assistant) · [UAE government: business licence enquiries](https://u.ae/en/information-and-services/business/important-digital-services/inquire-about-licences-names-and-activities)

**Pilot data and transfer limits:** Build a small dated public-source supplier case set after checking access and reuse. Independently label identity, source authority, sufficiency and unresolved claims. Use frozen snapshots for evaluation; missing registry access must remain unknown.

**Existing solution and contribution boundary:** Commercial sourcing assistants already research suppliers. Compare a strong retrieval agent, a deterministic source checklist and the maintained reasoning-allocation baselines. More discovered suppliers or more quotations do not by themselves prove lower comparable prices.

**First milestone:** Choose one permitted purchasing category and manually substantiate one supplier comparison from public sources before implementing the allocation policy.

**Practical test:** More independently correct briefs within a matched total budget, or lower cost at comparable quality. Count diagnosis, retrieval and harmful repairs.

**Rejection condition:** Reject if adaptive retrieval plus a simple refresh rule matches the quality-cost frontier or improvements require privileged evidence.

**Resources/access:** Public/versioned document tasks offer a starting route, but sample reproduction, source permissions, labels and API funding remain unconfirmed.

## Evidence-Lineage-Aware Verification Budgets for Research Agents

**Proposed pilot application:** Management-report substantiation service.

**Connection to Mohammad:** Your housing-report and executive-approval work involves reconciling figures, distinguishing estimates from actuals and separating price savings from added scope. You can define which claims matter and what would actually substantiate them.

**Practical motive:** I want a management report to survive scrutiny because its figures reconcile to evidence, not because several summaries repeat the same number.

**Technical motive:** I want to test whether tracing shared evidence ancestry helps select a genuinely complementary check better than a fixed mix of lookups and recalculations.

**Illustrative situation:** Several sections repeat a cost-recovery percentage from one summary. A second model agrees, but it used that same summary. Recalculating from the underlying table could reveal a different denominator or an estimated input.

**Build:** A report-substantiation service that extracts material claims, traces their evidence and selects independent lookups or deterministic recalculations. It returns a review trail rather than silently rewriting unsupported figures.

**User and output:** Finance and operations reviewers preparing reports for management or an approval committee. A claim-by-claim evidence review with reproducible calculations, discrepancies and unresolved findings.

**Evidence route:** [FinQA: numerical reasoning over financial reports](https://github.com/czyssrs/FinQA) · [FinanceBench: public evaluation sample](https://github.com/patronus-ai/financebench)

**Pilot data and transfer limits:** Start with public FinQA calculations and FinanceBench’s 150-case sample. Add separately labeled copied-source and incorrect-calculation variants. Split by source document/company; keep reference answers hidden from the checker.

**Existing solution and contribution boundary:** Compare deterministic recalculation, source deduplication and a fixed mixed-check portfolio alongside the maintained verifier baselines. Dependency-aware selection only earns a claim if it reduces false acceptance at matched coverage and full cost.

**First milestone:** Reproduce one public numeric claim from its source table and trace whether two apparent supporting citations actually depend on the same evidence.

**Practical test:** Fewer false acceptances at matched answer coverage and cost. Report abstention so declining more claims cannot masquerade as better verification.

**Rejection condition:** Reject if a fixed mixed portfolio matches reliability and cost or apparent gains come only from an extra authoritative source.

**Resources/access:** Source ancestry is often incomplete. Public reports/tables, independent labels and a reproducible checking budget must be established before any reliability claim.

## Obligation-Aware Early Stopping for Long-Horizon Analytical Agents

**Proposed pilot application:** Decision-pack completeness reviewer.

**Connection to Mohammad:** Your tender and approval work weighs price, scope, service quality and supporting recommendations. A polished summary is insufficient when a required comparison or qualification is absent; you can define those decision obligations.

**Practical motive:** I want a committee-ready analysis that covers the required decision points without spending extra model calls polishing a report that is already complete.

**Technical motive:** I want to test whether tracking changing evidence obligations gives a better stopping decision than answer confidence, a static checklist or a fixed step limit.

**Illustrative situation:** A tender comparison covers price and delivery but omits a requested service condition. The report sounds finished. A later clarification creates a new obligation that must reopen the relevant part of the analysis.

**Build:** A decision-pack agent that turns the brief into evidence obligations, tracks which have been satisfied and decides whether to continue, reopen or finish. It exposes omissions instead of treating fluent prose as completion.

**User and output:** Analysts preparing commercial or operational decision packs for internal review. An evidence-linked decision pack with a coverage matrix, explicit unresolved items and a defensible stopping record.

**Evidence route:** [ContractNLI: contract statements and evidence](https://stanfordnlp.github.io/contract-nli/) · [TheAgentCompany: workplace agent benchmark](https://github.com/TheAgentCompany/TheAgentCompany)

**Pilot data and transfer limits:** Use public document-evidence tasks and simulated workplace deliverables. Create a separately adjudicated decision-pack set with required items and later clarifications; neither source already supplies our completeness labels.

**Existing solution and contribution boundary:** A mandatory checklist is a strong business baseline. Compare static and dynamically updated checklists, full-budget runs and the maintained stopping methods. The learned component must help with ambiguous or newly implied obligations, not merely count unchecked boxes.

**First milestone:** Write a reviewer-agreed completeness rubric for one public document task; test whether a simple checklist already closes the gap.

**Practical test:** More fully correct requested deliverables per budget, with fewer premature stops and less redundant work. Incomplete reports do not count as successful completion.

**Rejection condition:** Reject if checklist stopping matches the trade-off or savings arise mainly by declaring incomplete jobs successful.

**Resources/access:** Real multi-part tasks, independent completion labels and API/tool resources remain to be reproduced. Goal extraction errors are a major failure source.

## Scope-Aware Memory Revision for Long-Running Workplace Agents

**Proposed pilot application:** Policy and exception memory.

**Connection to Mohammad:** Your accommodation and funding work distinguishes periods, cost centres, allocations and exceptions. That makes the scope of a remembered fact as important as the fact itself, without requiring private organizational records for a pilot.

**Practical motive:** I want an assistant to apply the right instruction to the right case and period, without turning one exception into a rule for everyone.

**Technical motive:** I want to test whether learning revision scope improves memory updates beyond versioned records, timestamps and deterministic precedence rules.

**Illustrative situation:** A temporary allocation exception applies to one case and period. Later guidance changes the general rule. A memory system must retain the exception where valid while updating unrelated cases correctly.

**Build:** A policy-memory service that attaches scope, effective period and supporting evidence to each instruction. It interprets new guidance, updates affected memories and explains why a particular rule applies to a case.

**User and output:** Operations teams answering recurring policy and case-management questions. A cited case answer showing the applicable rule, exception, period and unresolved conflicts.

**Evidence route:** [ContractNLI: contract statements and evidence](https://stanfordnlp.github.io/contract-nli/) · [TheAgentCompany: workplace agent benchmark](https://github.com/TheAgentCompany/TheAgentCompany)

**Pilot data and transfer limits:** Use public contractual statements for evidence/exception language and simulated workplace cases for tasks. Author and independently review scoped revision episodes; label them as constructed cases, not a native policy-change benchmark.

**Existing solution and contribution boundary:** A structured rules table with explicit scope and effective dates may solve the application. The candidate contribution is interpreting ambiguous natural-language revisions; compare strong extraction plus ordinary versioned storage first.

**First milestone:** Create a small permitted case set with general rules, narrow exceptions and later updates, then verify deterministic precedence with unambiguous ground truth.

**Practical test:** More correct applicable instructions without overwriting valid exceptions or unrelated facts, compared with strong scoped-rule and memory baselines.

**Rejection condition:** Reject if composed existing memory methods match task quality and maintenance cost or gains appear only in fabricated contradictions.

**Resources/access:** Workplace task environments provide candidate inputs; organization-specific instructions, annotation capacity and permissions are unconfirmed.

## Recoverability-Aware Context Compaction Under Changing Task Obligations

**Proposed pilot application:** Long-document review workspace.

**Connection to Mohammad:** Your SOW and tender reviews connect scope, milestones, commercial terms and service conditions across documents. You can identify which omitted qualification would change a decision; the project evaluates document handling, not legal advice.

**Practical motive:** I want a long review to remain usable after its context is shortened, especially when a later question makes an earlier qualification important again.

**Technical motive:** I want to test whether choosing what to retain using recovery cost and evidence pointers outperforms a strong summary plus on-demand retrieval at the same total cost.

**Illustrative situation:** An assistant compresses a long commercial review. A later question concerns an exception omitted from the summary. The system must locate the original evidence and revise the affected conclusion without rereading everything.

**Build:** A document-review workspace that stores a compact working summary together with recoverable source references. Its compaction policy balances immediate usefulness with the cost of recovering omitted evidence when the review changes.

**User and output:** Commercial and operational reviewers working through long document bundles and follow-up questions. A compact review state with recoverable evidence links, an updated findings table and a full retrieval-cost record.

**Evidence route:** [ContractNLI: contract statements and evidence](https://stanfordnlp.github.io/contract-nli/)

**Pilot data and transfer limits:** Begin with ContractNLI evidence spans and held-out contracts. Add clearly marked multi-stage review questions and changed obligations with independent labels. Transfer to SOW bundles requires separately permitted documents and adjudication.

**Existing solution and contribution boundary:** Summary plus retrieval and protected-key-fact memory are strong baselines. The contribution must reduce the combined cost of compression, retrieval and repair while preserving correct evidence; a vector database alone is insufficient.

**First milestone:** Reproduce one long-document evidence question before and after compression, then ask a new question requiring evidence that was omitted.

**Practical test:** Correct evidence-grounded review completion at lower total context/retrieval cost, without hiding losses through extra source access or more refusals.

**Rejection condition:** Reject if gains vanish at equal storage budgets or natural context lengths, or a composed typed-memory baseline matches the frontier.

**Resources/access:** Long source collections, realistic availability changes, label review and model context budgets need confirmation. Artificially tiny windows cannot alone justify the contribution.

## Assumption-Conditioned Skill Memory for Changing Analytical Workflows

**Proposed pilot application:** Reusable financial-reconciliation assistant.

**Connection to Mohammad:** Your housing-cost analysis brings together prorated expense periods, deductions, funding splits and estimates. Those are concrete assumptions a reused analysis can silently get wrong, and you can help define the reconciliation checks.

**Practical motive:** I want recurring reports to reuse proven analytical work without carrying last period’s row definitions, units or estimate assumptions into changed data.

**Technical motive:** I want to test whether combining procedure assumptions with targeted data probes prevents invalid reuse better than schema checks and fixed assertions alone.

**Illustrative situation:** A saved reconciliation expects one row per person-month and actual deductions. A new extract mixes adjustments and estimated deductions. The columns look familiar, but blindly reusing the previous aggregation could misstate the report.

**Build:** A reconciliation assistant that stores procedures with their assumptions about grain, units, period and input meaning. Before reuse, it interprets documentation and runs small deterministic probes, then reuses, repairs or declines the procedure.

**User and output:** Finance and operations analysts producing recurring reconciliations and management reports. A reproducible analysis with validated assumptions, failed checks and repaired or declined procedure reuse.

**Evidence route:** [SpreadsheetBench 2: business spreadsheet workflows](https://github.com/RUCKBReasoning/SpreadsheetBench-2/blob/main/README.md) · [FinQA: numerical reasoning over financial reports](https://github.com/czyssrs/FinQA)

**Pilot data and transfer limits:** Start with public numeric spreadsheet tasks and reference calculations. Construct reviewed grain/unit/actual-versus-estimate changes separately. Split by workbook and transformation family; calculate numeric ground truth outside the language model.

**Existing solution and contribution boundary:** Typed schemas, data contracts and hand-written assertions can catch many failures. Compare them alongside ordinary skill retrieval. The proposed gain must concern assumptions expressed in documents or only observable through data probes.

**First milestone:** Reproduce a public workbook result with deterministic checks; introduce one documented assumption change and see whether ordinary assertions already catch it.

**Practical test:** More correct recurring analyses with fewer silent semantic errors, after counting validation/repair effort against rerunning or relearning the procedure.

**Rejection condition:** Reject if a static precondition checklist matches the trade-off or the evaluator rewards only executable SQL rather than correct analysis.

**Resources/access:** Public analytical-workflow datasets offer a route, but executable tasks, permitted snapshots and independently labelled semantic changes remain unconfirmed.

## Adaptive Executive Control for LLM Agents Under Context Interference

**Proposed pilot application:** Procurement casework with controlled task switching.

**Connection to Mohammad:** Your sourcing, SOW and approval work requires moving between cases while keeping each case’s scope and evidence straight. This gives the preferred executive-control title a concrete purpose: preserve the right decision context through interruptions.

**Practical motive:** I want an agent to resume a procurement case using its own current evidence, without importing another case’s terms or forgetting a later clarification.

**Technical motive:** I want to test whether attributing a failure to interference helps choose keep, restore or rebuild more effectively than stronger retrieval and a fixed repair policy.

**Illustrative situation:** An agent prepares two sourcing cases in parallel. After handling a clarification in the second case, it returns to the first. It must recover the first case’s current service requirements and evidence before continuing the recommendation.

**Build:** A procurement casework agent with a durable workspace for each case. A controller detects suspected context interference and chooses to keep the current context, restore a checkpoint or rebuild from current evidence before continuing.

**User and output:** Procurement and operations teams coordinating several research and approval cases. A resumable casework workspace with current evidence, an updated decision pack and an explanation of any context repair.

**Evidence route:** [SAP Ariba: sourcing assistant](https://www.sap.com/uk/use-cases/joule-assistant/sourcing-assistant) · [TheAgentCompany: workplace agent benchmark](https://github.com/TheAgentCompany/TheAgentCompany)

**Pilot data and transfer limits:** Use simulated workplace tasks to reproduce task switching, then build a public-source sourcing-case fixture. Separate clean cases from injected interference. Keep case truth and intervention outcomes hidden from the controller during held-out evaluation.

**Existing solution and contribution boundary:** Separate sessions, explicit case IDs, retrieval filters and a current-state checklist may prevent the issue. Compare these strong controls and maintained adaptive-harness methods. Add an adaptive controller only if a residual, measurable failure remains.

**First milestone:** Run two isolated public cases with explicit case IDs and a strong baseline. Demonstrate a reproducible interference failure before training a repair selector.

**Practical test:** More independently correct workplace tasks or lower repair cost than strong task partitioning and context-management baselines, including all diagnostic overhead.

**Rejection condition:** Reject if task partitioning or StateComp plus retrieval matches it, if gains require artificial context limits, or diagnosis erases savings.

**Resources/access:** A reproducible workplace environment, realistic interference cases, attribution labels and model funding are unconfirmed. A sourcing scenario is optional, not the sole workload.

## Information-Guided Recovery of Uncertain Tool Effects in Agent Workflows

**Proposed pilot application:** Reliable cross-system request coordination.

**Connection to Mohammad:** Your operational work connects requests, evidence and approvals across people and systems. A lost response is an operational ambiguity: repeating a step can create duplicate work, while assuming success can leave a request incomplete.

**Practical motive:** I want request coordination to recover from timeouts without creating duplicate records or claiming that a step completed when it did not.

**Technical motive:** I want to test whether selecting informative observations resolves uncertain tool effects more efficiently than fixed reconciliation and bounded retry rules.

**Illustrative situation:** A service creates a request record but its response is lost. The agent sees a timeout. Before trying again, it must inspect available records or status evidence and distinguish completion, failure and unresolved ambiguity.

**Build:** A request-coordination runtime that journals intended actions and observes external state after ambiguous failures. It chooses bounded reconciliation probes before retrying and records exactly which effects were confirmed.

**User and output:** Operations teams coordinating service or procurement requests across systems. A recovered workflow with confirmed effects, duplicate detection and an explicit unresolved outcome when confirmation is unavailable.

**Evidence route:** [TheAgentCompany: workplace agent benchmark](https://github.com/TheAgentCompany/TheAgentCompany)

**Pilot data and transfer limits:** Reproduce record-creation tasks in an isolated workplace clone, then inject lost acknowledgments and delayed visibility. Keep evaluator state private. Use local effect journals for ground truth; no live emails, procurement commitments or payments.

**Existing solution and contribution boundary:** Prefer native idempotency, transaction status and deterministic reconciliation whenever available. The candidate is restricted to ambiguity those controls cannot resolve; it must beat the best fixed probe sequence at matched duplicate/missed-action rates.

**First milestone:** Create one test record, deliberately drop its acknowledgment and verify that evaluator truth can distinguish a duplicate from a safe recovery.

**Practical test:** More correctly completed workflows with fewer duplicate effects at matched recovery cost. Report false confirmations and unresolved cases explicitly.

**Rejection condition:** Reject if fixed reads match recovery quality and cost, or success relies on evaluator-only state or unsupported exactly-once assumptions.

**Resources/access:** Resettable tool environments with authoritative read-back operations are required. Arbitrary APIs may expose no way to resolve an uncertain effect.

## Probe-Guided Adaptation to Semantic Tool-Contract Drift

**Proposed pilot application:** Financial-data connector adaptation.

**Connection to Mohammad:** Your reporting and reconciliation work depends on what a record means, not just its field names. Public financial APIs offer reproducible examples of changed semantics without assuming that your employer uses any particular provider.

**Practical motive:** I want analytical reports to remain correct after a connector changes what its records include, even when the response still looks structurally valid.

**Technical motive:** I want to test whether a small set of safe probes can distinguish competing interpretations and adapt an agent’s tool contract better than schema checks and a documentation-only update.

**Illustrative situation:** A reporting adapter assumes a payment-record feed excludes payments made outside the platform. A documented update broadens that feed. An old interpretation can now misclassify records even though the API call succeeds.

**Build:** A financial-data adapter that detects a possible change in tool meaning, proposes competing interpretations and selects safe read-only probes. It updates interpretation only when evidence supports it, otherwise preserving an explicit unresolved state.

**User and output:** Teams maintaining agent tools and analytical integrations across changing business APIs. A versioned interpretation adapter with probe results, corrected report fixtures and an unresolved-change fallback.

**Evidence route:** [Stripe: partial-payments API change notice](https://support.stripe.com/questions/breaking-changes-to-partial-payments-api-preview?locale=en-GB)

**Pilot data and transfer limits:** Construct transparent before/after fixtures from the documented Stripe notice and add independently reviewed changes from other APIs before claiming transfer. Historical fixture replay is the first scope; live-version reproduction and provider access are unconfirmed.

**Existing solution and contribution boundary:** The documented Stripe change has a known deterministic filter fix. That is the oracle and a strong baseline, not the invention. The research question is adaptation when the mapping is initially unknown; compare documentation retrieval, contract tests and fixed probes.

**First milestone:** Reproduce the documented inclusion change in a local read-only fixture and show that a schema validator alone cannot distinguish the two intended reporting interpretations.

**Practical test:** Correct task recovery with fewer probes than strong schema/documentation and fixed-check baselines, including harmful-repair and unresolved-change rates.

**Rejection condition:** Reject if fixed probes match performance, or improvements hold only for artificial field renames and cannot reproduce one documented real change.

**Resources/access:** A documented semantic-change example is identified; reproducible old/new behavior, multi-provider coverage and model resources remain unconfirmed. Artificial renames alone would not support the intended claim.

## Self-audit and next evidence

All twelve stable identities, four groups, research questions, provisional scores and assessment priorities are retained. New references are registered as reviewed source evidence; no dataset or experiment is registered merely because a repository exists. No benefit, deployment, permission, faculty approval or low-competition claim follows from this review.

The strongest personal connections are report substantiation, procedure-validity checks, case-context control and evidence-guided market research. This is a qualitative judgment about problem familiarity, not a new ranking or a novelty score. GPU scheduling, cache management and speculative decoding remain useful comparisons but require a technical partner or substantial additional preparation and confirmed hardware.

Before committing: reproduce a public task, agree on independent labels, test the strongest simple baseline and confirm compute/data permissions. Retain native benchmark cases separately from authored revisions, interference and fault episodes. Split by source/task family, keep evaluator information hidden, count annotation and all runtime costs, and measure harmful interventions as well as improvements. Only then decide whether the proposed mechanism has earned a larger study.

PDFs keep the exact author name, both motives, public-source data route, distinct assessment contributions and the vLLM evaluation analogy. NLP remains two main pages plus references. Production retains eleven required sections; the later individual capstone remains separate. Public-source links are not a claim that a download, licence review or benchmark reproduction has been completed.
