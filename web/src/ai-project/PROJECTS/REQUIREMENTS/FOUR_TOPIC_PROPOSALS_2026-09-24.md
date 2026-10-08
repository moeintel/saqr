# Four topics · twelve applied proposals

Reviewed 24 September 2026. Planning proposals, not selected assessments, implemented systems or measured findings. Author: Mohammad Abu Jafar.

## The instruction that controls this rebuild

> give me three porposal for each hot topic.. also lets skip agentic ai its too broad,. re build radically, dont drift make sure we do this properly

This explicitly replaces the five-option shortlist with three alternatives in each remaining topic. Agentic AI is background, not a fifth category. The locked long-horizon context/state and executive-control area remains the research connection; serving proposals are marked Related rather than forced into semantic memory. Workloads cover workplace operations, document research, analytical databases and agent-serving traces, without a coding-only requirement.

The previous five and their 15 PDFs are frozen in [the archive](../ARCHIVE/BROAD_COHORT_BEFORE_FOUR_TOPIC_REBUILD_2026-09-24/README.md). New IDs preserve old decisions without transferring them. Four candidates refine earlier directions; the others introduce distinct components. No topic, supervisor, submission or cross-course reuse is approved.

## Contribution screen: the vLLM analogy

The analogy is a discipline for research: an observed bottleneck, a specific insight, an implemented mechanism and a fair measured advantage. PagedAttention addressed concrete KV-memory management with a systems mechanism and evaluation; this shortlist does not claim comparable impact. Each proposal below identifies what already exists, what would change, and what could disprove the contribution. [PagedAttention paper](https://arxiv.org/abs/2309.06180).

All twelve receive a conditional novelty estimate of 5/10, representing a moderate method hypothesis after focused screening. That is not twelve verified discoveries. The floor is a student screening preference, not faculty criteria. The speculative-decoding option has especially close prior work; reject it if selective change detection adds nothing beyond composed existing policies and simple boundary resets. The search does not establish low competition or commercial success.

## Three independent assessments

Applied NLP studies a language component with its own data, baselines and held-out evaluation; the two serving-prediction scopes are only Possible fits. AI in Production builds the end-to-end service with fixed language components so it does not depend on the concurrent NLP study. The later individual capstone introduces a fresh method and evaluation. Both Fall courses run for 14 weeks in parallel. The NLP proposal needs no preliminary results. Official saved briefs and syllabi control fit; profiles do not add score points. Reuse conditions remain to be confirmed.

The NLP brief requires 1–2 main pages plus an optional references page. Production retains all 11 supplied sections. The capstone proposal addresses 12 applicable topics with committee-dependent scope. The three PDF versions are separate drafts, not three claims that one submission satisfies all courses.

## How to investigate first

Start within each topic with option 1. This is a screening order, not an overall ranking of evidence: revision-budget scheduling (GPU gate), evidence-first reasoning, scoped memory revisions, and adaptive executive control. The favorite executive-control title remains, with a sharper attribution-and-repair mechanism. Under currently unconfirmed compute, the harness, memory and reasoning routes have a clearer API/CPU starting path. No GPU result may be inferred from simulator or API-token savings.

## Inference Systems

### 1. Dependency-Group Compute Budgets for Revisable Agent Workflows

**In plain terms:** An inference proxy that groups calls by shared evidence versions, assigns each group a compute budget, cancels obsolete work and measures completed jobs on a real serving backend.

**Question:** Can a serving scheduler limit wasted speculation when one changed fact invalidates many agent calls at once?

**Bottleneck:** Research and browser agents can launch several model calls from the same provisional fact. If that fact changes, all those calls become obsolete together. Per-call admission can underestimate this shared exposure and crowd out work that users actually need.

**Proposed insight:** Price correlated invalidation at the dependency-group level. Admit speculative calls against a shared at-risk budget, update it when evidence changes and preserve a minimum service share for each active tenant.

**Mechanism:** Trace dependencies: Attach evidence-version parents to each call; keep uncertain dependencies explicit. Budget the group: Estimate the group loss distribution and admit work under a shared exposure limit plus tenant service floors. Reclaim capacity: Cancel invalid groups, account for cancellation lag and compare verified job completion with the same engine.

**Already tackled today:** Autellix/SAGA already schedule workflows; cost-aware speculation and B-PASTE already control speculative work. The proposed difference is a learned aggregate exposure budget for shared evidence invalidation.

**Strong comparison:** Workflow scheduling with Autellix/SAGA, cost-aware speculative admission and B-PASTE; also their strongest compatible composition and simple fixed dependency-group caps.

**Fair test:** Verified jobs per GPU-hour, discarded tokens, cancellation lag, p95 job completion, tenant starvation and predictor overhead. Remove dependency-group coupling while keeping per-call predictions fixed; remove tenant floors separately at identical offered load.

**Reject or revise if:** Reject if fixed group caps or composed baselines match useful throughput, or cancellation overhead consumes the gain.

**Realism and access:** Use permitted non-coding workplace and research trajectories, recording the evidence parents of real model calls. Add separately labeled revision schedules; compare natural and controlled revisions. A backend with cancellation and GPU telemetry is essential and unconfirmed.

**Location in the stack:** Between the agent harness and the inference engine; scheduling complete calls, not reasoning steps.

**Open risk:** A small number of shared dependencies may explain little real waste. Missing edges, delayed cancellation or inaccurate costs can defeat the mechanism.

**Sources:** [Autellix (2025). Serving LLM Agents as General Programs.](https://arxiv.org/abs/2502.13965), [Fareed (2026). Cost-Aware Speculative Execution for LLM-Agent Workflows.](https://arxiv.org/html/2606.07846v1), [Song (2026). B-PASTE: Beam-Aware Pattern-Guided Speculative Execution.](https://arxiv.org/html/2604.16469v1), [SAGA (2026). Workflow-Atomic Scheduling for AI Agent Inference.](https://arxiv.org/html/2605.00528v1), [TheAgentCompany. Consequential workplace tasks and self-hosted environment.](https://github.com/TheAgentCompany/TheAgentCompany)

[Full maintained record](../IDEAS/inference-revision-budgets/project.json) · [Generated brief](../IDEAS/inference-revision-budgets.md)

### 2. Joint Return-Time and Prefix-Survival Prediction for Agent KV Residency

**In plain terms:** A KV residency controller that chooses GPU retention, host-memory offload or eviction using both tool-return time and exact-prefix survival predictions.

**Question:** Which paused agents deserve scarce GPU cache space when some will return soon with a rewritten context?

**Bottleneck:** A tool call can return quickly but cause the agent to rebuild its prompt. Keeping that agent’s old KV cache may save nothing, while another paused job loses a reusable prefix. Tool duration alone does not determine useful cache reuse.

**Proposed insight:** Estimate the joint probability of timely return and a reusable prefix, rather than multiplying unrelated averages. Allocate residency by avoided recomputation per occupied byte, including transfer contention and predictor uncertainty.

**Mechanism:** Observe the wait: Read available tool progress and pending context operations without exposing future tool results. Estimate useful return: Predict return time jointly with the number of prefix blocks likely to survive the next context rewrite. Place the cache: Choose GPU, host memory or eviction; exact backend token and version checks still control actual reuse.

**Already tackled today:** Continuum manages retention time; tool-progress hints reveal return timing; CacheScout predicts reuse. The proposed difference is joint return/prefix-survival estimation with uncertainty-aware placement.

**Strong comparison:** LRU, tuned TTL retention, Continuum, tool-progress hints and CacheScout; compare a composed progress-plus-prefix-survival heuristic.

**Fair test:** Post-tool TTFT, bytes retained without a later hit, transfer bandwidth, recompute tokens, p95 completion and correct jobs per GPU-hour. Replace the joint estimator with separate marginal predictors; remove uncertainty margins at the same memory budget.

**Reject or revise if:** Reject if a progress-aware TTL plus simple prefix rules matches it, or transfers shift the bottleneck without improving completed jobs.

**Realism and access:** Collect exact prompt-prefix hashes, tool progress and cache actions from non-coding agent runs. Separate context rewrites from ordinary appended tool outputs. Use a supported backend with host offload and real memory telemetry; hardware and integration access are unconfirmed.

**Location in the stack:** Inside serving cache placement, beneath the harness and above GPU/host memory management.

**Open risk:** Exact prefix checks already prevent invalid cache reuse. This project targets wasted residency, not stale-answer correctness. A small rewrite rate may leave little benefit.

**Sources:** [Continuum: KV Cache Time-to-Live for Agentic Serving (2026; v7).](https://arxiv.org/html/2511.02230v7), [Ask the Tool, Don’t Guess (2026).](https://arxiv.org/html/2609.18849v1), [CacheScout: Learning Agent Execution for KV-Cache Management (2026).](https://arxiv.org/abs/2608.14624), [TheAgentCompany. Consequential workplace tasks and self-hosted environment.](https://github.com/TheAgentCompany/TheAgentCompany)

[Full maintained record](../IDEAS/inference-validity-residency/project.json) · [Generated brief](../IDEAS/inference-validity-residency.md)

### 3. Change-Point Control of Speculative Decoding for Tool-Using Agents

**In plain terms:** A serving-engine extension that detects shifts in draft acceptance, changes draft source and length, and measures end-to-end speed with exact target-model verification.

**Question:** Can a draft controller recover faster when tool output changes the token pattern and recent acceptance statistics become misleading?

**Bottleneck:** An agent may alternate prose, structured calls and unfamiliar tool output. Drafting settings learned in one segment can waste verification work in the next. Existing adaptive and agent-specific decoders are strong baselines, so phase labels alone are insufficient.

**Proposed insight:** Use a contextual change-point model to reset only affected acceptance estimates and allocate a bounded exploration budget after a tool boundary. Optimize measured batch cost rather than acceptance rate alone.

**Mechanism:** Detect a regime change: Combine observable tool boundaries with accepted-prefix lengths and batch cost residuals. Explore within a cap: Compare supported draft sources and lengths using uncertainty intervals; stop exploration when its measured cost exceeds likely savings. Verify exactly: Retain the target verifier and sampling correction; disable drafting when the cost model predicts a slowdown.

**Already tackled today:** AgentSpec already uses workflow structure; SVIP adapts draft length; ASPIRE schedules per-request verification. The proposed difference is uncertainty-budgeted adaptation to nonstationary acceptance regimes.

**Strong comparison:** Autoregressive decoding, tuned fixed drafts, SVIP, AgentSpec and compatible ASPIRE-style scheduling; include AgentSpec plus simple boundary resets.

**Fair test:** Wall-clock throughput, p95 request latency, draft/verify overhead, acceptance by regime and unchanged output correctness. Remove change detection, selective resets and exploration caps separately; compare the strongest combined baseline.

**Reject or revise if:** Reject if AgentSpec plus simple resets matches speed, if gains vanish at realistic batch loads, or verification correctness is weakened.

**Realism and access:** Use permitted data-analysis and research-agent traces with tool-heavy and prose-heavy segments. Replay at several batch loads, then run live tasks. Exact token checks and wall-clock backend measurements are required; a supported GPU and decoder integration remain unconfirmed.

**Location in the stack:** Inside token generation in the inference engine; it speeds execution without adding task reasoning.

**Open risk:** Prior-work overlap is high. This is the most technically demanding serving option; the novelty screen fails if the composed baseline captures the effect.

**Sources:** [AgentSpec: Speculative Decoding for Batch Inference of LLM Agents (2026).](https://arxiv.org/html/2608.24004v1), [Draft Model Knows When to Stop (2024).](https://arxiv.org/abs/2411.18462), [ASPIRE: Asynchronous Batched Self-Speculative Decoding (2026).](https://arxiv.org/html/2609.17943v1), [Spider 2.0. Enterprise text-to-SQL workflows, data and evaluation.](https://spider2-sql.github.io/)

[Full maintained record](../IDEAS/inference-draft-regimes/project.json) · [Generated brief](../IDEAS/inference-draft-regimes.md)

## Reasoning & Test-Time Compute

### 1. Evidence-State-Aware Compute Allocation for Long-Horizon Reasoning

**In plain terms:** A research-agent controller that chooses an additional reasoning pass, a source lookup or premise repair, and shows how each choice changes answer quality and cost.

**Question:** When an agent is struggling, should its next budget go to more reasoning, new evidence or repairing a stale premise?

**Bottleneck:** More reasoning can reinforce a wrong premise. A research agent may be uncertain because the logic is hard, because evidence is missing, or because an earlier fact has changed. Spending the same extra tokens in all three cases can waste budget and increase confidence in an incorrect conclusion.

**Proposed insight:** Learn action values conditional on the type of evidence failure, using paired development continuations from the same observable state. Separate missing evidence from contradicted evidence before allocating another reasoning budget.

**Mechanism:** Diagnose the state: Link explicit answer claims to source spans and classify supported, missing or contradicted premises. Allocate the next budget: Predict the marginal value of deliberate, retrieve or repair; choose one under a common cost ceiling. Re-evaluate the answer: Use the same independent final checker and include every diagnostic, retrieval and reasoning call in the cost.

**Already tackled today:** ReaLM-Retrieve learns retrieval timing and ACTS steers reasoning. The proposed difference is action-value allocation conditioned on missing versus superseded premises.

**Strong comparison:** Fixed reasoning budgets, best-of-N, ReaLM-Retrieve, ACTS-style control and a simple contradiction-triggered refresh policy; include their compatible composition.

**Fair test:** Independently checked answers per budget, wasted reasoning calls, harmful repairs, evidence validity and p95 task latency. Hold diagnosis fixed and replace action-value selection with the best fixed action; then hold policy fixed and remove premise-state labels.

**Reject or revise if:** Reject if adaptive retrieval plus a simple refresh rule matches the quality-cost frontier or improvements require privileged evidence.

**Realism and access:** Start with public technical-document research tasks and versioned source snapshots, then reproduce non-coding workplace research tasks. Label premise support from source spans. Keep original tasks and controlled revisions separate; source access, annotation and model budget remain unconfirmed.

**Location in the stack:** Above the model, at the decision about how much reasoning and evidence gathering to perform next.

**Open risk:** The source-state classifier can be confidently wrong. More information is an unfair advantage unless every baseline receives the same access and retrieval budget.

**Sources:** [ReaLM-Retrieve: When to Retrieve During Reasoning (2026).](https://arxiv.org/html/2604.26649v1), [ACTS: Agentic Chain-of-Thought Steering (2026).](https://arxiv.org/html/2606.03965v1), [Learning When to Plan (2025; v2).](https://arxiv.org/html/2509.03581v2), [TheAgentCompany. Consequential workplace tasks and self-hosted environment.](https://github.com/TheAgentCompany/TheAgentCompany)

[Full maintained record](../IDEAS/reasoning-evidence-allocation/project.json) · [Generated brief](../IDEAS/reasoning-evidence-allocation.md)

### 2. Evidence-Lineage-Aware Verification Budgets for Research Agents

**In plain terms:** A verification service that tracks each check’s evidence lineage, selects complementary checks under a budget and returns a calibrated verdict with unresolved disagreements.

**Question:** Can an agent buy more reliable verification by choosing checks that do not repeat the same evidence error?

**Bottleneck:** Several judges may agree because they read copies of one mistaken source. Repeated verification then looks reassuring without adding independent evidence. Research and analytical agents need to decide which check is worth paying for next.

**Proposed insight:** Estimate conditional error dependence from shared source ancestry and verification procedure, then select the next check by its expected information gain after previous results. Treat multiple model names as insufficient evidence of independence.

**Mechanism:** Record what was checked: Attach source ancestors and method labels to citation checks, independent lookups and executable recalculations. Choose a complementary check: Estimate residual error after the current checks and buy the most informative affordable next test. Combine with uncertainty: Calibrate acceptance on development data; return unresolved when available checks share a blind spot.

**Already tackled today:** DeepVerifier provides rubric feedback; CAPS allocates verifier effort. The proposed difference is sequential check selection using measured evidence-lineage dependence.

**Strong comparison:** One strong verifier, majority voting, a fixed mixed-check portfolio, DeepVerifier and CAPS-style adaptive verification at matched total cost.

**Fair test:** False acceptance at matched coverage, verified claims per dollar, redundant checks, abstention and end-to-end answer correctness. Replace adaptive selection with the same checks in a fixed order; remove lineage features without increasing the number of checks.

**Reject or revise if:** Reject if a fixed mixed portfolio matches reliability and cost or apparent gains come only from an extra authoritative source.

**Realism and access:** Use public research claims and Spider2-Lite analytical outputs with independently checkable tables. Create labeled source-copy and calculation-error cases, retaining native cases separately. Estimate dependency only on development data; evidence access and adjudication capacity are unconfirmed.

**Location in the stack:** In the reasoning loop, selecting and aggregating additional verification effort before accepting an answer.

**Open risk:** Independence is estimated, not guaranteed. Sparse joint-error data may make learned dependence less reliable than a simple mixed portfolio.

**Sources:** [DeepVerifier: Inference-Time Scaling of Verification (2026).](https://arxiv.org/abs/2601.15808), [CAPS: Cascaded Adaptive Pairwise Selection (2026).](https://arxiv.org/html/2605.15513v1), [Variation in Verification (2025).](https://arxiv.org/abs/2509.17995), [Spider 2.0. Enterprise text-to-SQL workflows, data and evaluation.](https://spider2-sql.github.io/)

[Full maintained record](../IDEAS/reasoning-independent-checks/project.json) · [Generated brief](../IDEAS/reasoning-independent-checks.md)

### 3. Obligation-Aware Early Stopping for Long-Horizon Analytical Agents

**In plain terms:** An analytical-agent stopping controller that tracks requested obligations, their current evidence and remaining budget, then chooses continue, verify or deliver with an explicit completion status.

**Question:** Can an agent stop at the right time by checking completed requirements instead of trusting answer confidence?

**Bottleneck:** An analytical answer can sound stable while omitting a requested comparison, relying on an outdated input or failing to finish a table. Conversely, an agent may keep revising an already complete result. Confidence alone does not describe completion of a multi-part job.

**Proposed insight:** Estimate lost-correct risk per unresolved obligation and its evidence freshness, then aggregate it for stopping. Reopen only obligations whose supporting state changes; calibrate the stop decision on whole-task outcomes.

**Mechanism:** Extract obligations: Turn the user request into checkable output requirements, retaining uncertain interpretations. Track supported completion: Associate each requirement with an output check and source version; invalidate a completion claim when support changes. Stop under calibrated risk: Compare expected benefit of another step with cost; label incomplete results distinctly and count them as incomplete.

**Already tackled today:** LearnStop studies cost-aware exits and BAGEN estimates remaining budgets. The proposed difference is calibrated stopping over changing obligation support in multi-part work.

**Strong comparison:** Fixed budgets, confidence and answer-stability exits, LearnStop, BAGEN-style budget estimation and a deterministic requirement checklist.

**Fair test:** Complete accepted jobs per budget, false-complete rate, lost-correct risk, wasted continuation tokens and explicitly incomplete outputs. Replace obligation support with answer confidence; remove reopening after source changes while preserving total check budget.

**Reject or revise if:** Reject if checklist stopping matches the trade-off or savings arise mainly by declaring incomplete jobs successful.

**Realism and access:** Use analytical requests with multiple independently checkable table or explanation requirements. Start from public SQLite tasks and annotate multi-part extensions separately. Split by source database and request family; independent labels and reviewer time remain unconfirmed.

**Location in the stack:** At reasoning checkpoints, deciding whether additional computation can still improve the delivered task.

**Open risk:** Requirement extraction can omit precisely the hard part of the task. The final grader must be independent, and partial output must never be counted as full success.

**Sources:** [When Does Learning to Stop Help? (2026; v2).](https://arxiv.org/abs/2606.30852), [BAGEN: Are LLM Agents Budget-Aware? (2026).](https://arxiv.org/abs/2606.00198), [Training-Free Inference-Time Self-Reflection and Cost-Bounded Early Stopping (2026).](https://arxiv.org/html/2608.18884v1), [Spider 2.0. Enterprise text-to-SQL workflows, data and evaluation.](https://spider2-sql.github.io/)

[Full maintained record](../IDEAS/reasoning-completion-stopping/project.json) · [Generated brief](../IDEAS/reasoning-completion-stopping.md)

## Agent Memory & State

### 1. Scope-Aware Memory Revision for Long-Running Workplace Agents

**In plain terms:** A memory service that stores scoped claims with provenance, learns replacement and exception relations, and revises only the affected part of active task memory.

**Question:** Can an agent learn which earlier facts a new instruction actually replaces, without erasing valid exceptions or unrelated tasks?

**Bottleneck:** A late instruction may replace an earlier rule, introduce a temporary exception or apply only to one team. Treating every contradiction as a global overwrite loses valid knowledge; retaining everything makes retrieval contradictory.

**Proposed insight:** Infer the applicability of a revision jointly with its relation to earlier claims. Maintain competing interpretations when scope is unclear, and make retrieval expose unresolved alternatives instead of silently picking the newest sentence.

**Mechanism:** Infer revision scope: Link a new instruction to entity, task, time and conditional applicability; label uncertainty. Revise affected claims: Distinguish replacement, exception and independent facts; update only the implicated memory partitions. Retrieve with scope: Return applicable evidence and unresolved conflicts for the current job, retaining the original source spans.

**Already tackled today:** MemTX and HiGram already validate and rewrite memory. TANGLE covers conflicting and context-dependent memories. The proposed difference is learned revision scope and selective partition updates in workplace instructions.

**Strong comparison:** MemTX transactions, HiGram graph rewrites, TANGLE-style ambiguity preservation, newest-wins memory and a prompted scope classifier; include their strongest feasible composition.

**Fair test:** Accepted workplace tasks, stale-fact use, valid facts wrongly erased, unresolved conflicts and total memory maintenance cost. Use global overwrite instead of scoped updates; remove alternative interpretations while holding retrieval and actor fixed.

**Reject or revise if:** Reject if composed existing memory methods match task quality and maintenance cost or gains appear only in fabricated contradictions.

**Realism and access:** Use public workplace task documents with task, entity and date scopes. Curate revision chains with independently labeled replacement, exception and unrelated relations; separate native cases from controlled edits. Split by organization template and task family, not random sentences. Annotation and environment access are not yet reproduced.

**Location in the stack:** Between observed instructions, persistent memory and context retrieval; the model and serving engine remain fixed.

**Open risk:** Instructions can be genuinely ambiguous. A memory system cannot infer authority from wording alone; unresolved scope must remain visible.

**Sources:** [MemTX: Transactional Belief Commit for Stateful Agent Memory (2026).](https://arxiv.org/html/2607.23929v1), [HiGram: Hierarchical Graph Memory with Path-level Localization and Rewrite (2026).](https://arxiv.org/html/2608.05095v1), [TANGLE: When Personal Memory Has No Single Answer (2026).](https://arxiv.org/abs/2608.13921), [TheAgentCompany. Consequential workplace tasks and self-hosted environment.](https://github.com/TheAgentCompany/TheAgentCompany)

[Full maintained record](../IDEAS/memory-scoped-revisions/project.json) · [Generated brief](../IDEAS/memory-scoped-revisions.md)

### 2. Recoverability-Aware Context Compaction Under Changing Task Obligations

**In plain terms:** A context manager that chooses what to retain verbatim, summarize or externalize, and restores supporting evidence when a task obligation makes it relevant again.

**Question:** Can an agent compress more safely by considering both future need and the cost of recovering discarded evidence?

**Bottleneck:** A summary can preserve the main story while dropping one condition that later becomes decisive. Keeping everything raises cost; restoring a lost detail can require expensive search or be impossible after a source changes.

**Proposed insight:** Optimize expected loss jointly with restoration cost and source availability. Use obligation-to-evidence links to price recoverability, then trigger progressive restoration when support is insufficient instead of always reloading full history.

**Mechanism:** Estimate recoverability: Link evidence to current obligations; record source durability, read cost and uncertain future relevance. Allocate context space: Choose verbatim retention, summary or external storage under an equal token-and-storage budget. Restore progressively: Fetch source anchors when a requirement loses support; expand only if a smaller restoration is insufficient.

**Already tackled today:** Recoverable context, typed retention and state-conditioned compaction already exist. The proposed difference jointly allocates context using obligation value, source availability and restoration cost.

**Strong comparison:** Self-GC, Knowledge Triage/TypeRetrieve, StateComp, fixed constraint pinning and their composition with simple restoration-cost rules at equal active and stored bytes.

**Fair test:** Accepted jobs, lost constraints, restoration calls, reread bytes, total tokens and p95 completion time across natural and stressed contexts. Remove restoration cost, source availability and progressive recovery separately; charge source storage and rereads to every baseline.

**Reject or revise if:** Reject if gains vanish at equal storage budgets or natural context lengths, or a composed typed-memory baseline matches the frontier.

**Realism and access:** Start with public document and coordination tasks. Record source spans, read latency and source versions; add separately reported delayed questions and source-unavailability cases. Hold out document families and task sequences. Preserve natural-length tasks alongside pressure tests; hosting and labels remain unconfirmed.

**Location in the stack:** At context assembly and compaction boundaries, above the model API; it manages semantic evidence rather than GPU KV pages.

**Open risk:** Future need is difficult to label, and external storage can hide costs. Source snapshots and unavailable evidence must be accounted for explicitly.

**Sources:** [Self-GC (2026). Self-Governing Context for Long-Horizon LLM Agents.](https://arxiv.org/html/2607.00692v1), [The Compaction Cliff in Long-Running AI Agent Memory (2026).](https://arxiv.org/html/2608.22752v1), [StateComp: Learning When to Compress History in Long Horizon Agents (2026).](https://arxiv.org/html/2609.27298v1), [TheAgentCompany. Consequential workplace tasks and self-hosted environment.](https://github.com/TheAgentCompany/TheAgentCompany)

[Full maintained record](../IDEAS/memory-recoverable-compaction/project.json) · [Generated brief](../IDEAS/memory-recoverable-compaction.md)

### 3. Assumption-Conditioned Skill Memory for Changing Analytical Workflows

**In plain terms:** An analytical skill memory that stores a procedure with explicit assumptions, selects discriminating checks before reuse, and repairs or retires the skill when evidence no longer supports it.

**Question:** Can an agent reuse a learned procedure while detecting that its original assumptions no longer hold?

**Bottleneck:** A procedure that worked last month may still run successfully after a database changes but now calculate the wrong quantity. Similar wording and executable code do not establish that a past analytical method remains valid.

**Proposed insight:** Learn a procedure applicability model using successful cases and deceptive near-misses. Select checks for their ability to distinguish competing assumption failures, so a small validation budget targets semantic changes rather than syntax alone.

**Mechanism:** Record assumptions: Store the query or workflow with definitions, units, join grain and supporting evidence. Test applicability: Rank skills using the current task and schema; choose bounded checks that discriminate plausible semantic mismatches. Reuse or revise: Run the validated procedure, repair the affected assumption or abstain; preserve failure evidence for later tasks.

**Already tackled today:** Skill learning and trace-conditioned revision already exist. The proposed difference is assumption-conditioned retrieval with discriminating semantic checks before reuse, not merely storing better skills.

**Strong comparison:** SkillRL and SkillRevise mechanisms, similarity retrieval, documented skill preconditions, always-rerun checks and a prompted applicability classifier.

**Fair test:** Correct completed analyses, false reuse, validation calls, repair time and total cost per accepted analytical output. Replace selected probes with fixed checks; remove assumptions while retaining the same procedures and retrieval budget.

**Reject or revise if:** Reject if a static precondition checklist matches the trade-off or the evaluator rewards only executable SQL rather than correct analysis.

**Realism and access:** Use the public SQLite route in Spider 2.0 where available, with verified licenses and execution checks. Curate separately labeled schema and meaning changes from documented examples; split by database and procedure family. Native tasks anchor realism; semantic-change labels require review and are not an existing claimed dataset.

**Location in the stack:** In persistent procedural memory between task planning and execution, with the serving layer unchanged.

**Open risk:** Semantic correctness needs independent reference calculations. Public SQL benchmarks alone do not supply all meaning-change labels.

**Sources:** [SkillRL (2026). Recursive Skill-Augmented Reinforcement Learning.](https://arxiv.org/abs/2602.08234), [SkillRevise (2026). Trace-Conditioned Skill Revision.](https://arxiv.org/html/2606.01139v4), [Spider 2.0. Enterprise text-to-SQL workflows, data and evaluation.](https://spider2-sql.github.io/)

[Full maintained record](../IDEAS/memory-procedure-validity/project.json) · [Generated brief](../IDEAS/memory-procedure-validity.md)

## Agent Harnesses

### 1. Adaptive Executive Control for LLM Agents Under Context Interference

**In plain terms:** A workplace-agent harness with task-scoped evidence, an interference diagnostic and a bounded KEEP, RESTORE or REBUILD controller, plus resumable jobs and a view of the final artifact and its sources.

**Question:** Can a controller detect when one ongoing task contaminates another and choose a cheaper repair than rebuilding all context?

**Bottleneck:** A workplace agent can mix facts from two projects, miss a late instruction or revive an obsolete owner after a task switch. A longer context may preserve both the needed evidence and the interference.

**Proposed insight:** Estimate the task-specific benefit of each context repair using evidence attribution and paired development continuations. Intervene only when expected task improvement exceeds the full diagnostic and restoration cost.

**Mechanism:** Attribute evidence: Link requirements and observations to task, source span and version; retain uncertain links. Estimate repair value: Compare KEEP, RESTORE selected evidence and REBUILD the task frame using information available at the checkpoint. Execute and verify: Resume the same actor and tools; grade the final workplace artifact independently and count every control call.

**Already tackled today:** Learned context intervention and state-conditioned compaction already exist. The proposed difference is task-attributed interference diagnosis linked to measured repair benefit, beyond applying a context manager to office tasks.

**Strong comparison:** Task-ID partitioning, tuned compaction, periodic rebuild, Ledger/Self-GC and the closest reproducible learned context policies including StateComp, CHILL and AdaCoM.

**Fair test:** Accepted handovers, cross-task fact leakage, missed current instructions, full cost per accepted job and p95 completion time. Remove attribution and learned repair selection separately; compare the strongest existing context-method composition on identical interleavings.

**Reject or revise if:** Reject if task partitioning or StateComp plus retrieval matches it, if gains require artificial context limits, or diagnosis erases savings.

**Realism and access:** Pin non-coding TheAgentCompany document and coordination tasks. Reproduce native actor and grader first; add separately labeled interleaving and instruction-update variants. Split by task family and source template. Native interference frequency, hosting and annotation cost remain unconfirmed.

**Location in the stack:** Inside the agent loop, between context assembly and the next model/tool decision; it controls semantic working state.

**Open risk:** Diagnosis may cost as much as rebuilding; native tasks may contain little interference. A negative result changes the method, not the locked research area.

**Sources:** [Ledger (2026). Turning Interaction History into Execution State.](https://arxiv.org/html/2608.00808v1), [Self-GC (2026). Self-Governing Context for Long-Horizon LLM Agents.](https://arxiv.org/html/2607.00692v1), [StateComp: Learning When to Compress History in Long Horizon Agents (2026).](https://arxiv.org/html/2609.27298v1), [CHILL-Harness (2026). Counterfactual Harness Learning.](https://arxiv.org/abs/2607.25825v1), [AdaCoM (2026). Learning Agent-Compatible Context Management.](https://arxiv.org/abs/2605.30785v1), [TheAgentCompany. Consequential workplace tasks and self-hosted environment.](https://github.com/TheAgentCompany/TheAgentCompany)

[Full maintained record](../IDEAS/harness-executive-control/project.json) · [Generated brief](../IDEAS/harness-executive-control.md)

### 2. Information-Guided Recovery of Uncertain Tool Effects in Agent Workflows

**In plain terms:** A resumable workflow harness with an effect journal, adapter-specific read-back operations and a learned probe selector that resolves uncertain outcomes before retry, continuation or escalation.

**Question:** When a tool reply is lost, can an agent learn which read-back checks resolve what happened before deciding whether to retry?

**Bottleneck:** A tool may create a record successfully but time out before the agent receives confirmation. Blind retry can duplicate the action, while stopping every uncertain workflow leaves useful work unfinished.

**Proposed insight:** Treat an unknown external effect as a belief over possible outcomes. Select the next authoritative read for expected uncertainty reduction per cost, while keeping action admissibility tied to explicit adapter capabilities.

**Mechanism:** Journal the intent: Persist the intended action, stable operation identity and adapter capabilities before dispatch. Probe the outcome: After a missing reply, select read-only checks that distinguish occurred, absent and still-unknown outcomes. Resume conditionally: Continue or retry only when evidence supports the transition; leave unresolved outcomes explicit.

**Already tackled today:** Durable execution, idempotency and selective recovery already exist. The proposed difference is calibrated, cost-aware selection of outcome probes for ambiguous external effects, within explicit adapter limits.

**Strong comparison:** LangGraph persistence, idempotency keys where supported, fixed read-back rules, retry/backoff and REVISE-style recovery; compare the same adapters and fault schedules.

**Fair test:** Correct completed workflows, duplicate effects, unresolved outcomes, recovery latency, probe calls and full cost per accepted job. Replace learned probes with a fixed read-back sequence; remove cost sensitivity while retaining the same effect journal and action rules.

**Reject or revise if:** Reject if fixed reads match recovery quality and cost, or success relies on evaluator-only state or unsupported exactly-once assumptions.

**Realism and access:** Use self-hosted workplace record and document tasks with controlled dropped replies, delayed visibility and process crashes. Log ground-truth server outcomes only for the evaluator; the policy sees ordinary API reads. Pair native runs with fault injection and hold out fault combinations and task families. Adapter setup remains unconfirmed.

**Location in the stack:** At the harness tool-execution boundary, connecting durable internal state with observable external application effects.

**Open risk:** Exactly-once effects cannot be guaranteed across arbitrary tools. Some outcomes are unobservable; the system must stop or escalate instead of inventing certainty.

**Sources:** [LangGraph. Persistence and durable execution documentation.](https://docs.langchain.com/oss/python/langgraph/persistence), [Trofimov and Novikov (2026). When Tool Calls Succeed but Workflows Fail.](https://arxiv.org/html/2609.15397v1), [REVISE: validity-guided selective recovery (primary source, reviewed 24 September 2026).](https://arxiv.org/html/2609.00643v1), [TheAgentCompany. Consequential workplace tasks and self-hosted environment.](https://github.com/TheAgentCompany/TheAgentCompany)

[Full maintained record](../IDEAS/harness-uncertain-effects/project.json) · [Generated brief](../IDEAS/harness-uncertain-effects.md)

### 3. Probe-Guided Adaptation to Semantic Tool-Contract Drift

**In plain terms:** A tool adapter manager that detects behavior inconsistent with a stored contract, proposes bounded mappings, tests them with read-only probes in a clone and rolls back uncertain repairs.

**Question:** Can a harness detect that a tool still accepts calls but now means something different, and repair its adapter using a small probe budget?

**Bottleneck:** A tool interface can keep the same field names while changing units, defaults or filtering semantics. Schema validation succeeds, but an agent silently acts on the wrong interpretation.

**Proposed insight:** Infer competing semantic contract hypotheses and choose probes that separate them. Accept a repair only when independent contract checks support it; avoid giving the policy the hidden inverse mapping used to generate a test change.

**Mechanism:** Detect mismatch: Compare observed behavior with documented units, constraints and past contract checks. Discriminate hypotheses: Choose low-cost read-only probes that distinguish unit, default or filter changes in a controlled environment. Validate and release: Test the candidate adapter on held-out calls and complete tasks; retain the old adapter or mark unresolved if evidence is weak.

**Already tackled today:** Drift normalization and SilentProbe’s schema/probe diagnosis already exist. The proposed difference is adaptive semantic-hypothesis testing and repair across changes; encoding known constraints in a schema is a required simpler baseline.

**Strong comparison:** Schema validation and constraint enrichment, refreshed documentation, static adapters, SilentProbe-style fixed probes and reference-free drift controllers without privileged mappings.

**Fair test:** Correct completed tasks after change, silent semantic errors, false repairs, probe budget, recovery time and adapter rollback rate. Replace selected probes with random or fixed checks; remove semantic hypotheses while keeping the same documentation and repair candidates.

**Reject or revise if:** Reject if fixed probes match performance, or improvements hold only for artificial field renames and cannot reproduce one documented real change.

**Realism and access:** Begin with tau2 retail end-state tasks and explicitly labeled semantic perturbations. Separately curate documented API changes and reproduce at least one in a self-hosted adapter; real change coverage is an access gate, not an existing dataset claim. Split by tool and change family; keep hidden change manifests evaluator-only.

**Location in the stack:** At the harness adapter layer between tool descriptions, model-generated calls and external APIs; it changes adapters, not model weights.

**Open risk:** Real semantic changes are difficult to curate and can be under-specified. Validation occurs in clones; successful probes do not authorize unrestricted live actions.

**Sources:** [Assidiqi et al. Benchmarking Reference-Free LLM Agent Robustness Under Schema, Policy, and Toolset Drift. IEEE Access (2026).](https://www.researchgate.net/publication/405178151_Benchmarking_Reference-Free_LLM_Agent_Robustness_Under_Schema_Policy_and_Toolset_Drift), [Sierra Research. tau2-bench: interactive tool-use tasks and end-state evaluation.](https://github.com/sierra-research/tau2-bench)

[Full maintained record](../IDEAS/harness-tool-contracts/project.json) · [Generated brief](../IDEAS/harness-tool-contracts.md)

## Self-audit and limits

1. **No category drift:** exactly three primary contributions per retained topic. Similar applications do not make the mechanisms identical: scheduling, cache residency, decoding; evidence allocation, verification, stopping; scope revision, compaction, skill applicability; context repair, effect recovery, adapter repair.
2. **No novelty by renaming:** transactional memory, learned context control, tool-aware KV retention, dynamic speculation and budget-aware stopping are existing work. Closest methods and feasible compositions are required baselines. Prior-work overlap can invalidate a proposal.
3. **No evaluator leakage:** future continuation outcomes train only on development cases. Hidden change manifests, true external effects, reference answers and independent graders remain outside deployed policy inputs. Native tasks and controlled variants are reported separately.
4. **No feasibility inflation:** all data routes need version/license/setup checks; annotation, team and API funding are unconfirmed. All three inference claims require instrumented GPU serving. Semantic tool-change coverage is an explicit acquisition gate.
5. **No result inflation:** no experiments or efficacy claims are recorded. Abstract-only evidence is labeled in each registry. Evaluation should pre-register a primary metric, minimum useful effect, paired uncertainty, complete resource accounting and a stopping rule after a sizing pilot. Negative and inconclusive outcomes remain reportable.

The public source scan is focused rather than exhaustive. Reproduction, code inspection and deeper related-work review remain necessary before committing to a contribution. The official assessment requirements are separate from this internal research standard.


### Final tool-contract literature correction

[SilentProbe](https://arxiv.org/abs/2609.00035) and its [authors’ repository](https://github.com/Jasper0122/silentprobe) make schema enrichment and differential probes mandatory baselines. Their stated semantic-oracle limitation matters: adaptive repair must use independently checked intent, and the proposed temporal change dataset still needs curation. [GitLab’s official API history](https://docs.gitlab.com/api/merge_requests/) provides a documented example of changed recheck behavior under permissions; reproducing a versioned case remains an access gate. The illustrative hours-to-days scenario is a proposed controlled case, not a claimed incident.
