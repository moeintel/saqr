# Five harness candidates: research and decision audit

**Subsequent mechanism revision:** The student requested “fix them all”. [The five revised designs](HARNESS_MECHANISM_REPAIR_2026-09-24.md) now address these audit findings at proposal level. This document preserves the earlier review; its missing-mechanism judgments describe the pre-revision specifications. Comparative advantage remains untested.

Reviewed 24 September 2026. This is a focused primary-source review and an applied-project recommendation, not a systematic review, experiment result, market survey or topic selection.

**Subsequent audit:** [Comparison with the vLLM innovation analogy](VLLM_INNOVATION_AUDIT_2026-09-24.md) qualifies the recommendation: #1 leads on research fit, while #2 currently has the clearest structural hypothesis. The five remain proposals with unproven advantages.

## 1. The brief that controls this work

The student asked to archive the previous candidates, research the best five candidates across different ways of harnessing, audit the reasoning, preserve the current Projects design and language, and retain **Adaptive Executive Control for LLM Agents Under Context Interference** if a stronger concrete contribution could sit beneath it.

**Harness** means the software around a model that assembles its context, invokes tools, manages state and controls execution. The research area remains long-horizon context/state degradation and executive control. GPU scheduling, model training infrastructure and generic business applications are outside this shortlist. Serving measurements may evaluate the cost of context control; they do not change the research target.

Method originality is secondary to a useful applied result. Existing methods are components and competitors. A paper's existence neither proves commercial demand nor disqualifies an applied project. The five candidates are alternatives, not five components that the student must build together. No claim that these are the five best projects in all of AI is intended.

### Decision procedure

1. Screen mechanisms across context management, intervention selection, revision recovery, tool observation handling, delegation, serving optimization and automatic harness search.
2. Read the closest primary methods, including simple remedies that could remove the need for a project. Examine their scope and evaluation limitations, not only abstract gains.
3. Specify one failure, one artifact, a difference to test, strong comparisons, data route and stopping condition for each retained candidate.
4. Rank by the student's research fit, importance of the proposed outcome, clarity of the build and fair test, and feasibility. Method novelty is a secondary judgment. The overall recommendation and three assessment priorities are separate.
5. Audit for drift, inflated novelty, imaginary access, weak baselines, overclaimed experimental results and forced course overlap.

## 2. Recommendation and the five different decisions

| Overall order | Candidate | Decision made by the harness | Why investigate it here |
|---|---|---|---|
| 1 | [Adaptive Executive Control for LLM Agents Under Context Interference](../IDEAS/adaptive-context-intervention.md) | Continue, restore missing evidence, or reconstruct active task state? | Best fit to the preferred research identity; a concrete learned choice among repairs, with harm and full operating cost counted. High implementation and labeling burden. |
| 2 | [Constraint Lifecycle Management Across Context Compaction](../IDEAS/constraint-lifecycle-compaction.md) | Which instructions remain active after compression, and which have expired or been superseded? | Clearest bounded NLP study and lowest initial infrastructure dependency. Strong extract-and-pin baselines already exist. |
| 3 | [Revision-Aware Recovery from Natural-Language Corrections](../IDEAS/natural-language-revision-recovery.md) | Which running and completed steps must change when the user corrects the task? | Clearest systems artifact and visible demonstration; typed recovery already exists, so free-text interpretation and end-to-end correctness are the proposed focus. |
| 4 | [Evidence-Guided Recovery from Conflicting Tool Observations](../IDEAS/tool-observation-reconciliation.md) | Trust, recheck, try a different observation, or stop when a tool result conflicts with task state? | Concrete reliability/cost study with an executable environment; basic retries and explicit failure flags must be strong baselines. |
| 5 | [Preserving Task Constraints Across Agent Handoffs](../IDEAS/constraint-preserving-delegation.md) | What must each worker receive and refresh when task constraints change? | A distinct delegation mechanism within the locked area; greater evaluation complexity and less certain public benchmark access. |

This order is an internal recommendation, not measured superiority. Candidate 1 leads on research fit and long-term ambition, not on easiest delivery. Candidate 2 is the strongest bounded NLP starting point; candidate 3 is the strongest bounded Production starting point. A capstone could extend candidate 1 after a pilot establishes a recoverable failure and affordable labeling. These are independent alternatives, not a required sequence or permission to reuse assessed work.

### The emerging applied thesis

The common bet is that long-running agents need to maintain a valid working situation as instructions, evidence and execution change. A better answer model alone does not establish that its surrounding software handles those changes correctly. Recent work on compaction, adaptive context management, revisions and delegation supplies concrete failure cases and useful starting components. It also shows an active field, so this is **not evidence that few people are investing in it**. The proposed opportunity is to turn one narrowly specified failure into a measured improvement in completed work. Its practical frequency and value still need validation.

These projects sit between the application and model/tool execution. The application supplies the task; the harness maintains state and decides what happens next; an inference engine serves the model calls. vLLM or Dynamo could support the final layer in a systems experiment, but improving either engine is not the contribution proposed here.

### Basis of the planning estimates

The nine-dimension scorecard preserves the familiar comparison format. New values are dated judgment calls: they are not normalized measurements, probabilities, a funding forecast or a computed ranking. Half-point differences should not drive a selection. The three displayed assessment-fit scores have a separate, explicit five-criterion rubric; the two course-related values inside the nine-dimension card are labeled holistic estimates to distinguish them from that rubric.

Novelty stays at 3–3.5/10 because the closest methods already cover much of each mechanism. Depth and thesis potential reflect the scope for a serious question and controlled study, not a discovery already made. Production relevance and potential payoff reflect the consequence of the proposed failure *if it occurs often enough*, without establishing demand. Feasibility and risk reflect the concrete dependencies below. No weighted average is used.

| Candidate | Why the implementation and evaluation could be substantial | Why feasibility and risk differ |
|---|---|---|
| Adaptive context repair | Paired repair outcomes, benefit estimation and transfer tests can distinguish useful intervention from extra computation. | Feasibility 6.5, risk 7: expensive labels, inaccessible official CHILL code and uncertain serving telemetry. Its high depth does not make it the easiest Fall project. |
| Instruction lifecycle | Language grounding must preserve scope and conditional changes; correctness includes excessive blocking as well as forgotten rules. | Feasibility 8, risk 5.5: a bounded local study and inspected CompInt sample lower setup burden. Ambiguous updates and strong prompted baselines remain material risks. |
| Revision recovery | Correctly interpreting a change and propagating it through running work creates a measurable end-to-end system. | Feasibility 7, risk 7: typed recovery provides a starting point, but incorrect patches, missing dependencies and side effects can defeat selective reuse. |
| Tool observation recovery | A controller must decide when another observation is worth its cost, judged against executable state. | Feasibility 7, risk 6.5: local environments make outcomes checkable. Real tool observability, dataset reuse conditions and synthetic-to-real transfer remain unresolved. |
| Delegation continuity | Versioned instructions and synchronized worker outputs allow a test of changed constraints across handoffs. | Feasibility 6.5, risk 7.5: multiple agents increase cost and confounds; benchmark access and a close memory method remain unverified. This is why it ranks fifth despite direct research alignment. |

Each maintained record includes separate assessment-order reasons and criterion points. All new candidates receive only 1/2 for inputs because full access and resources are unconfirmed. Faculty relevance adds no points. Old estimates are preserved unchanged in the archive.

## 3. What changes beneath the preferred title

The archived ControlGate proposal mainly learned **whether to run one fixed state reconstruction**. The new candidate asks **which of a small, fixed set of repairs helps at this execution state**. Missing evidence and a superseded instruction require different repairs. More checking can also introduce mistakes.

Proposed artifact: a Python harness adapter with a checkpoint recorder, immutable evidence references, three intervention choices, a small benefit-and-cost predictor, conservative fallback and replay evaluation. Freeze the answering model and repair prompts. Initially compare continuing, restoring cited evidence from the original trace, and rebuilding active requirements with their source references. Train from matched continuations of the same checkpoint; this data collection and the quality of the interventions are substantial work.

The output is a chosen repair plus its supporting observations, measured overhead and subsequent outcome. The model sees only information available at that checkpoint. It never sees the hidden test answer or future trajectory. Low confidence routes to a predeclared conservative policy; it is not permission to claim formal safety.

**Systems insight to test:** a context operation should be valued by its effect on successful task completion and total execution cost, not by how many tokens it removes or how suspicious the transcript looks. Report prefill/cache effects when real telemetry is available, because rewriting a prompt can change serving cost. A cache simulator is not measured GPU acceleration.

**Prior-method boundary:** CHILL-Harness already learns intervention advantage, and AdaCoM already learns context management around a frozen agent. Multiple actions, benefit prediction or external control are not claimed inventions. ContextPipe and Self-GC also cover cache-conscious context execution. The proposed contribution is an independently evaluated, bounded interference-repair implementation and its quality/cost behavior under new interference conditions. If that result is weak, the title is not a reason to retain the candidate.

## 4. Primary-source ledger

Entries distinguish a source's contribution from our inference. Reported results have not been reproduced. Dates and availability were checked on 24 September; some manuscripts are preprints and source artifacts can change.

| Source and inspected scope | What it establishes for this review | Consequence for our candidates |
|---|---|---|
| [CHILL-Harness](https://arxiv.org/html/2607.25825v1), formulation, method and paired-replay appendix | Learns advantage for harness interventions using paired execution evidence; also considers uncertainty and authorization margins. | Direct prior method for candidate 1. Its linked GitHub repository returned HTTP 404 in a fresh public API check. A local implementation must be labeled a reimplementation, not an official reproduction. |
| [AdaCoM](https://arxiv.org/html/2605.30785v1), method, transfer and overhead limitations | Learns an external context manager for frozen agents. The authors acknowledge manager inference overhead and cache disruption from context edits. | Use as close context-management prior work. A lightweight controller and real operating-cost evaluation are applied questions, not proof of an untouched field. |
| [ContextPipe](https://arxiv.org/abs/2609.00749), abstract-level screening | Proposes database-inspired context assembly with a cache-aware optimizer and execution trace. | Excludes claiming that cache-aware context assembly is new. Full comparative implementation assessment remains open. |
| [Self-GC](https://arxiv.org/abs/2607.00692), abstract-level screening | Describes indexed context objects, a side-channel planner, recoverable storage and cache-aware commit. | Excludes claiming that recoverable context objects or lifecycle management alone establish a difference. |
| [Lost in Compaction / CompInt](https://arxiv.org/html/2608.11242v1), evaluation and Appendix J.2 | Provides a constraint extractor that appends nonduplicate session constraints to a protected registry. Its main study includes injected constraints and stitched long contexts. | Candidate 2 must compare against this extractor, not only generic summaries. Updating, revoking and scoping constraints across multiple compactions is a proposed evaluation extension; the described append-only registry does not establish its performance there. |
| [Governance Decay / ConstraintRot](https://arxiv.org/html/2606.22528v1), pinning and limitations | Protecting explicit constraints from compaction is a strong simple intervention. Implicit constraints and authority conflicts remain limitations in the described setting. | Pinning, preserving the system message and a good compaction prompt are mandatory baselines. A learned method must earn its complexity. |
| [STALE](https://arxiv.org/html/2605.06527v1), benchmark and access appendix | Studies implicit invalidation and includes a memory method, CUPMem; provides text-state evaluation tasks. | Useful diagnostic material for candidates 1, 2 and 4. Static question answering does not establish tool-use recovery, so add executable outcomes and compare the accompanying method when applicable. |
| [REVISE](https://arxiv.org/html/2609.00643v1), Sections 3–4 and Appendix A | Recovers a dependency graph from typed revisions, records data/control reads, preserves unaffected work and revalidates before commit. | Candidate 3 must acknowledge and compare selective recovery as existing work. Natural-language revision grounding and ambiguity are the proposed front-end study. Without trustworthy dependency evidence, rerun more work. |
| [ToolMaze](https://arxiv.org/html/2606.05806v1), method and limitations | Supplies controlled tool-failure topologies including implicit errors and recovery paths. Controlled graphs support exact outcomes but do not establish prevalence in real deployment. | Candidate 4 has a testable environment route. Its repository was public; a repository-wide licence was not identified by the API and must be resolved before relying on reuse. |
| [Fabrication After Tool Failure](https://arxiv.org/abs/2609.14758), abstract-level screening | Reports a large benefit from explicitly requiring a retrieval success/failure flag in its tested setting. | A named failure state and straightforward prompting are serious baselines, not straw men. A complex verifier may be unnecessary. |
| [When Tool Calls Succeed but Workflows Fail](https://arxiv.org/abs/2609.15397), abstract-level screening | Separates external effects from observed responses and identifies limits of opaque tool interfaces. | Candidate 4 cannot guarantee effect correctness if the environment exposes no way to observe it. Ordinary idempotency and transaction machinery remain necessary comparisons where relevant. |
| [MasDrift](https://arxiv.org/html/2608.07556v1), methods and Appendix E.5 | Compares delegation structures and source-anchored versus chain-propagated authorization checks. It describes supplementary code/data under MIT. | Candidate 5 must compare source-anchored checking and a single agent. A public downloadable supplement was not independently verified; do not mark data access confirmed. |
| [Decentralized Multi-Agent Systems with Shared Context](https://arxiv.org/abs/2606.10662), abstract-level screening | Studies agents using shared context instead of passing everything through a central prose coordinator. | Shared state is an existing design. Candidate 5 tests changing scoped constraints and synchronization cost, not the existence of a shared store. |
| [Passes Alone, Fails Together](https://arxiv.org/abs/2609.25396), abstract-level screening | Reports very different interference prevalence in mined versus constructed code tasks and corrects a grading issue. | Include realistic workload evidence and negative controls. A high constructed failure rate must not become a market-size claim. |
| [Anthropic context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), production guidance | Compaction, notes, tool-result clearing and subagent context isolation are established engineering practices. | All five must compare good current engineering. Basic hooks and memory are not enough to explain value. |
| [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence) and [interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts), implementation documentation | Provide checkpoint and interruption infrastructure. | Reuse these facilities where appropriate. Saving and resuming execution does not by itself prove a semantic repair is correct. |

### Artifact access audit

[The machine-readable access record](HARNESS_SOURCE_ACCESS_2026-09-24.json) saves exact repository commits, file trees, declared licence metadata and failures. CompInt and STALE repositories were publicly readable and declared MIT at repository level. STALE's paper separately identifies its dataset as CC BY 4.0; upstream histories carry their own conditions. ToolMaze was public with no licence identified by the repository API. CHILL's linked repository returned 404. Reading metadata is not installation, a successful benchmark run or confirmation that every required asset is downloadable.

Scientific-RAM was discovered as close handoff-memory work, but the OpenReview PDF returned a browser-verification page. It remains an unresolved prior-work check, not evidence for a gap. The original vLLM conference video was not used as evidence that any proposed mechanism is novel; its bottleneck/mechanism/evaluation structure remains the communication benchmark.

## 5. Fair experiment and feasibility boundaries

Use one fixed agent model, stable tool schemas and a replayable local environment first. Vary one mechanism at a time. A practical starting plan is 30 manually audited seed tasks, each with a clean and perturbed version; this is a proposed diagnostic set, not a power calculation or completed dataset. Expand only after checking that the perturbation creates a meaningful and recoverable failure.

For training, group all variants of a task, source document, scenario template and underlying workflow together. Keep entire workflow families and interference types out of model fitting and threshold selection. Test repeated runs with paired comparisons and confidence intervals clustered by original task. Counterfactual rollouts estimate empirical intervention benefit; they do not make all causal-identification assumptions disappear.

Count controller calls, repairs, retrieval, verification, retries, output tokens, prompt processing and final completion. Report annotation/training cost separately from runtime cost. Use the same *total* budget rather than granting the proposed system free extra calls. Include ordinary operation without interference, where needless interventions can hurt. Do not tune the policy using the final test set.

Research simulation can begin with API access or a small local model, but neither access nor a paid budget is assumed approved. Candidate 1's actual serving-cost claims need telemetry and suitable hardware. Candidate 3 can demonstrate runtime behavior with deterministic tools before model evaluation. Candidate 5 should begin with two workers and one coordinator, not a large agent swarm. The Fall projects must remain independently evaluable; the capstone remains later and individual.

## 6. Approaches screened out of this five

| Approach | Reason for not promoting it |
|---|---|
| A configurable allow/deny gate | Useful engineering, but the current project needs a measured control advantage beyond the rule itself. |
| A generic memory database or vector store | Storage alone does not establish current-state validity; strong temporal memory methods already exist. |
| Pure GPU scheduling, prefix caching or KV-block allocation | Different optimization target from the locked executive-control area. Retained in the archive rather than silently reclassified. |
| A new general agent framework or automatic harness search platform | Too broad for the first assessed contribution; harder to isolate the reason for improvement. |
| A benchmark-only proposal | Can be a useful output, but does not alone satisfy the student's requested substantial applied implementation. |

## 7. Self-audit before promotion

| Check | Review finding |
|---|---|
| Area retained | Every active candidate changes how an agent handles context/state during execution. Serving, finance and hardware are not substitute research areas. |
| Five distinct mechanisms | Intervention selection; instruction lifecycle; revision recovery; observation reconciliation; delegation continuity. They can be tested separately. |
| Preferred title earned its scope | Candidate 1 keeps the exact title but has a bounded action portfolio and explicit intervention-harm test. It is not simply the archived fixed-check proposal with a new name. |
| Close work disclosed | Every retained proposal names a close method and a simple baseline that could defeat it. Several core mechanisms are already published. |
| Applied contribution distinguished | Proposed improvements are labeled hypotheses. Integrating and evaluating known methods can be substantial; it is not automatically original research. |
| No invented scarcity | No candidate is labeled low-competition, commercially defensible or likely to win. The competitive review establishes activity and overlap, not willingness to pay or market coverage. |
| Data and compute honesty | Public metadata, reported licences, blocked artifacts and unconfirmed execution access are separate. No pilot or trained model is claimed. |
| Assessment separation | Each candidate has a language study, an independently runnable system study and a later capstone extension. Where NLP is supporting rather than central, its fit is capped. |
| Historical preservation | Ten original IDs, supporting files, scores and browser decisions are preserved. The archive action does not record experimental failure. |
| Product continuity | The comparison keeps full research titles, plain questions, inline expansion, three fit columns and the established warm design. Current and archived candidates use the same presentation. |

The remaining uncertainties are substantive: measured advantage, natural frequency of the failure, complete baseline reproduction, compute availability, annotation quality and commercial demand. They do not disappear because the shortlist has five entries. The next decision should be based on the smallest fair comparison for the preferred candidate, not another round of renaming.
