# Five applied agent systems — broad renewal and novelty screen

Historical planning record. The latest student instruction replaces this scope with [four topics and twelve proposals](FOUR_TOPIC_PROPOSALS_2026-09-24.md). Original content below is preserved for provenance.

**24 September 2026. Current planning review; no topic selected, implementation or experimental result.**

The student rejected coding dominance, instructed “fix radically,” then required novelty **5 and above** and coverage of the supplied hot topics. This supersedes the earlier software-repository workload choice as a restriction on the whole shortlist. Long-horizon context/state degradation and executive control remain the locked research neighborhood. Finance is a thinking lens, not a required application.

The previous five were frozen with their 15 PDFs and hashes in [the coding-cohort archive](../ARCHIVE/CODING_COHORT_BEFORE_BROAD_RENEWAL_2026-09-24/README.md). They remain accessible under their original IDs. These replacements have new IDs so previous personal decisions and low novelty scores are not silently repurposed. The original ten archived candidates remain unchanged.

## Selection rule and self-audit

1. **Practical system:** name a user, a real input, a working artifact and an independently checkable outcome. Benchmarks are development/evaluation routes, not evidence of customer adoption.
2. **Specific difference:** isolate a proposed mechanism beyond configuration, prompting, checkpointing, memory storage or ordinary orchestration. Every candidate includes the strongest close work found, a simple engineering baseline and a rejection condition.
3. **Novelty floor:** scores below 5 would be excluded. 0–2 means straightforward reuse; 3–4 means a domain transfer or unisolated incremental idea; 5 means a precise, plausible moderate method difference; 6 means a more distinct joint mechanism with substantial unresolved risk. Higher values would need stronger corroboration. These are subjective planning estimates, not measurements of novelty. Passing the screen is conditional on the stated difference surviving closer comparison. Do not increase a score merely to retain a candidate.
4. **Coverage and resources:** five different operating concerns and users; no coding-only requirement. Four core paths can begin with CPU-hosted environments and a budgeted model API. The serving project requires real engine/GPU telemetry before its main claim can be tested. Compute, budgets, reviewers and all environment reproductions remain unconfirmed.
5. **Course independence:** the NLP contribution is a language/evidence model; Production is a runnable observed service; the later individual capstone adds a new research question and fresh data. Partial NLP fit stays partial. Both Fall projects must run independently; reuse conditions require faculty confirmation before reliance.

“Hot” and the user's 2027 forecasts are search themes, not verified market forecasts. This focused primary-source review does not establish low competition, exhaustiveness, patentability or a likely competition win. The search found substantial existing work, which is reflected in the conservative 5–6 novelty estimates.

## Five alternatives in plain terms

The subsequent [five-topic map](TOPIC_MAP_2026_2027.md) replaces the topic labels below. It explicitly records that Reasoning & Test-Time Compute lacks a dedicated candidate. This table retains the themes used during the original search; its mechanisms and provisional scores are unchanged.

| Order | Build and user | Main hot topics | Stack position | Provisional novelty |
|---|---|---|---|---:|
| 1 | **Adaptive executive runtime** — A workplace-agent service with task-scoped evidence frames, a learned intervention selector, resumable runs and an operator view showing the delivered handover, supporting sources and total cost. | Agent Harnesses, Context Engineering + Agent State, Long-horizon agents, Agentic AI | Inside the agent loop: decide when and how to repair working context | 5/10 |
| 2 | **Living research engine** — A research workspace that ingests versioned evidence, produces a cited dossier, accepts new source versions and returns an updated report with a reviewable explanation of what changed and why. | Context Engineering + Agent State, Long-horizon agents, Agentic AI, Inference economics | Between research sessions: keep conclusions synchronized with changed evidence | 6/10 |
| 3 | **Cross-app recovery runtime** — A durable agent service with an effect journal, instrumented adapters for three real self-hosted apps, a recovery-probe planner and a console showing completed, partial and unresolved workflows. | Agent Harnesses, Long-horizon agents, Agentic AI, Context Engineering + Agent State | At the tool boundary: resolve uncertain external state after interruptions | 5/10 |
| 4 | **Adaptive analysis skills** — An analysis-agent service that learns reusable procedures from permitted development runs, stores their assumptions and tests, selects valid routines for new requests and returns checked result tables with a reuse audit. | Agentic AI, Agent Harnesses, Context Engineering + Agent State, Inference economics | Across jobs: decide when learned procedures remain valid and worth reusing | 5/10 |
| 5 | **Revision-aware inference scheduler** — An instrumented inference proxy and scheduler connected to a real serving backend, plus a multi-agent load generator and dashboard measuring completed workflows, discarded branches and queue behavior. | Inference economics, Agent Harnesses, Long-horizon agents, Context Engineering + Agent State | Between harness and inference engine: allocate compute to work likely to remain useful | 5/10 |

## Contribution audit against the vLLM analogy

The analogy is a reasoning standard: identify waste/failure, change a concrete mechanism, compare fairly and count overhead. It is not a claim of equal innovation or throughput. PagedAttention addressed KV-memory management with a concrete paging mechanism ([original paper](https://arxiv.org/abs/2309.06180)); adding a product name or more components does not meet that standard.

### Adaptive Executive Control for LLM Agents Under Context Interference

**Problem:** A workplace agent can mix two projects, lose a late instruction or revive an obsolete fact after a long session. A longer prompt preserves more material but also more competing material. The costly failure is a plausible handover built from the wrong task state.

**Proposed insight:** Treat a change of task as a possible change of working state. Estimate the expected benefit of restoring missing evidence versus rebuilding a contaminated task frame, then charge the diagnosis against the same job budget.

**What already exists:** Ledger already structures execution state; Self-GC already manages recoverable context; CHILL and AdaCoM already learn context interventions. The proposed difference is a task-interference diagnostic and repair policy under interleaved workplace jobs. Merely applying a context manager to office work is insufficient.

**Why the provisional 5/10:** A moderate proposed algorithmic difference: explicit inter-task interference diagnosis linked to intervention benefit. Existing adaptive context work makes broad memory/control claims unavailable. Retain only if a controlled comparison shows this signal adds value.

**Architecture:** Workplace job → Task evidence → Repair policy → Agent + tools → independently checked output. Persistent state: Task frames, source versions, checkpoints and cost traces.

**Example:** The agent prepares a handover for Project B after investigating Project A. A message changes B’s owner, but the working summary contains A’s earlier owner. The controller retrieves the actual B instruction and reconstructs B’s active state before drafting the handover.

**Attribution test:** Remove task identity, source freshness and learned repair selection separately. Compare identical interleaving schedules and natural tasks. Include the best composition of existing components.

**Reject the claim when:** Reject the research claim if task-ID partitioning or tuned compaction matches it, if gains occur only at artificial context limits, or diagnosis erases the savings.

**Inputs and realism:** Pin a non-coding subset of TheAgentCompany document, coordination and project-management tasks. First reproduce the native actor and grader. Add separately labeled interleaved-task and instruction-update variants; native tasks remain the primary realism check. Environment setup and annotation are unconfirmed.

**NLP:** Learn a task-to-evidence linker and repair-benefit ranker from development traces. Compare retrieval rules, a prompted classifier and a small adapted ranker. Measure task attribution and harmful repair, then hold the actor fixed for end-to-end evaluation.

**Production:** Deploy one isolated workplace environment with a session API, source store and fixed actor. Add a queue, task checkpoints and traced controller decisions. Start through a budgeted model API; GPUs are optional for this candidate.

**Individual capstone:** Develop an individual transfer policy for a second workplace environment and actor, using fresh task families and a bounded adaptation budget.

**Resources and risk:** Profile the self-hosted workspace services, browser workers and log storage first. API budget, machine capacity and annotation time are unconfirmed. The needed diagnostic may be as expensive as reconstruction; native tasks may contain too little interference. Report both limitations instead of injecting only favorable failures.

### Evidence-Dependency Refresh for Long-Running Research Agents

**Problem:** A completed research report quickly becomes a stale memory. Rerunning the whole investigation wastes useful work; editing only the changed paragraph can leave dependent comparisons and recommendations inconsistent.

**Proposed insight:** Refresh at the level of supported claims, including downstream conclusions, rather than at the level of whole documents. When dependency confidence is low, widen the refresh instead of silently retaining a conclusion.

**What already exists:** DRIFT already traces unsupported claims through research trajectories; StagedWorkspace ties parsed views to artifact versions; REVISE selectively recomputes invalid dependencies. The proposed contribution is uncertainty-aware propagation from evolving external evidence into report conclusions, with a measured refresh/quality trade-off.

**Why the provisional 6/10:** The proposed difference is selective propagation through semantic conclusions under uncertain dependencies across report versions. Existing provenance, trajectory auditing and incremental recomputation are explicit baselines; a claim graph alone would score below the threshold.

**Architecture:** Source update → Claim graph → Refresh planner → Report worker → independently checked output. Persistent state: Versioned sources, claim dependencies and report diffs.

**Example:** A platform adds a previously missing deployment feature. The engine updates the feature claim, the comparison table and the recommendation that depended on that limitation, while retaining unrelated cost and reliability analysis.

**Attribution test:** Remove downstream edges, semantic change detection and uncertainty-driven widening independently. Give every policy the same changed evidence and compare at matched report quality.

**Reject the claim when:** Reject if a simple document-level refresh matches the quality-cost curve, if dependency annotation dominates lifecycle cost, or savings depend on missed affected conclusions.

**Inputs and realism:** Build time-stamped technical dossiers from permitted public documentation and release histories, initially Dynamo and other independently held-out systems. Use real historical source updates plus clearly marked controlled contradictions. Human-reviewed claim dependencies and current-evidence answers are still to be created; no benchmark result is claimed.

**NLP:** Train or adapt a claim-dependency and change-impact classifier. Compare lexical source diffs, embedding retrieval, prompted entailment and a small adapted model. Annotate direct and inferred dependencies separately; score missed affected conclusions and unnecessary refresh.

**Production:** Deploy a containerized dossier API, document parser, version store, claim index and queued refresh workers. Every output includes a citation trail and report diff. Begin with a fixed prompted extractor so Production is independent of NLP training.

**Individual capstone:** Add an individual study of multi-source disagreement and source retractions across a second research domain, with fresh dossiers and independent review.

**Resources and risk:** CPU document processing, a persistent index and model API calls support the first system. Storage rights, reviewer time and API budget need confirmation; serving GPUs are optional. Missed implicit dependencies can preserve a wrong recommendation. Independent annotations, wider refresh on uncertainty and lifecycle cost accounting are essential; reviewer availability is unconfirmed.

### Evidence-Guided Recovery for Long-Horizon Agents Across Applications

**Problem:** A tool timeout does not establish whether the requested change happened. Restarting an agent from a saved conversation can duplicate a ticket update or proceed without a required file. A successful tool call is not the same as a completed workflow.

**Proposed insight:** Recover the agent’s knowledge of the external state before choosing a continuation. Select the next read by how much it can distinguish possible outcomes; never infer exactly-once execution from language confidence.

**What already exists:** Durable runtimes already checkpoint and resume; REVISE recovers valid computation; the agent-tool boundary study catalogues ambiguous effects and the limits of black-box recovery. The proposed contribution is a budgeted information-gathering policy over authoritative cross-app evidence, not a new retry or transaction guarantee.

**Why the provisional 5/10:** A moderate applied-method hypothesis in adaptive probe selection and evidence linking. Checkpoints, idempotency and compensation contribute no novelty. The score depends on outperforming strong hand-authored recovery with the same tool capabilities.

**Architecture:** Service request → Effect journal → Probe planner → App adapters → independently checked output. Persistent state: Operation IDs, observed effects and unresolved outcomes.

**Example:** A service agent creates a ticket attachment but loses the acknowledgment before updating the task board. The recovery layer checks the stored file identity and ticket link, resumes the missing board update, and avoids uploading a duplicate.

**Attribution test:** Remove semantic linking, cross-app evidence and adaptive probe choice separately. Run every method with identical adapter contracts, fault schedule and server-side outcome checker.

**Reject the claim when:** Reject the learned policy if a fixed decision tree matches recovery and cost, or if a purported gain depends on capabilities withheld from the baseline. Without authoritative outcome evidence, stop rather than claim recovery.

**Inputs and realism:** Use a pinned non-coding TheAgentCompany workflow subset and three supported self-hosted app adapters. Add a fault proxy that drops acknowledgments, delays reads and interrupts workers. The evaluator sees server-side effect logs; the online agent sees only declared read interfaces. Real app faults are controlled experiments, not live customer incidents.

**NLP:** Study action-to-evidence linking from natural-language requests and tool outputs. Compare source-ID rules, prompted linking and a small adapted model on held-out workflow families; keep the recovery protocol fixed.

**Production:** Deploy a durable workflow worker, PostgreSQL effect journal, three app adapters and a fault-injection proxy. Add metrics, replay tools and a recovery review console. Use fixed language components initially; no trained NLP model is required.

**Individual capstone:** Develop an individual transfer study for unseen adapter combinations and partial observability, with fresh workflows and an explicit limit on supported guarantees.

**Resources and risk:** Run the three application services, database and fault proxy on profiled CPU resources. A model API is sufficient initially; application hosting and API budget remain unconfirmed. Some tools cannot reveal whether an effect occurred. No controller can remove that information limit. Adapter engineering can dominate the project; begin with three bounded applications and supported outcomes.

### Validity-Aware Skill Reuse for Data-Analysis Agents Under Changing Schemas

**Problem:** An analysis agent repeatedly rediscovers joins, filters and reporting procedures. Saving successful routines can cut work, but a routine can remain executable after its meaning becomes wrong: for example, a metric definition changes without a schema error.

**Proposed insight:** A skill needs both instructions and evidence of when they apply. Spend validation effort on assumptions affected by current changes; retire or rebuild routines whose applicability cannot be supported.

**What already exists:** SkillRL already discovers and evolves skill libraries; SkillRevise already improves skills through execution and utility selection. The proposed difference is negative applicability evidence and budgeted revalidation under semantic and schema drift. Merely storing successful SQL or adding unit tests is below the novelty threshold.

**Why the provisional 5/10:** A testable incremental contribution in applicability under semantic drift and lifecycle economics, not in skill discovery itself. Strong recent skill methods keep the estimate at the threshold until same-budget experiments establish a difference.

**Architecture:** Analysis request → Skill registry → Validity policy → SQL agent → independently checked output. Persistent state: Versioned skills, assumptions, checks and outcomes.

**Example:** A saved monthly revenue routine assumes refunds are excluded. A revised business definition requires net revenue. The library identifies the affected assumption, tests a revised routine on a development fixture and uses it only after the independent checks pass.

**Attribution test:** Remove negative examples, semantic assumptions and targeted revalidation separately. Match the procedure generator and execution tests; compare total cost over short and long job sequences.

**Reject the claim when:** Reject if always-revalidate or simple version invalidation matches the quality-cost curve, if savings require test leakage, or if library maintenance never amortizes.

**Inputs and realism:** Begin with licensed local SQLite cases from Spider 2.0-Lite, producing result CSVs checked by a separate evaluator. Build development procedures without gold SQL. Add explicitly labeled schema and metric-definition revisions; hold out databases and revision families. Cloud warehouse credentials are optional and unconfirmed.

**NLP:** Learn whether a request and changed definition preserve a skill’s assumptions. Compare lexical/schema checks, embeddings, prompted entailment and an adapted applicability ranker; include hard negative examples that still execute successfully.

**Production:** Deploy a read-only SQL worker, versioned skill registry, isolated local databases and an evaluation service. Expose an analysis-job API with result tables, assumptions and execution traces; rollback to fresh analysis after a failed applicability check.

**Individual capstone:** Extend individually to a new database family and unseen definition shifts, studying when to retire skills instead of continuing to repair them.

**Resources and risk:** Local SQLite databases and CPU workers support the initial path. Profile database and trace storage; model API budget and annotation resources are unconfirmed. RL training is not required. A short benchmark may never amortize skill creation. Controlled revisions may not match real data evolution. Report native task results separately, and require a longer sequence before making economic claims.

### Revision-Aware Scheduling of Speculative Inference in Agent Workflows

**Problem:** Speculating ahead can hide latency, but a later tool result can invalidate that branch. A busy serving system can spend scarce capacity completing plausible work that the agent will discard, delaying other useful jobs.

**Proposed insight:** Several branches can depend on the same uncertain evidence. Track their combined compute at risk, cap exposure to one possible invalidation and reclaim obsolete work together, while preserving fairness across live workflows.

**What already exists:** Autellix, SAGA and Dynamo already schedule agent work. Cost-Aware Speculative Execution covers expected-value admission and cancellation; B-PASTE handles branch contention. The proposed difference is aggregate compute exposure to shared evidence invalidation. Compare their tuned composition and fixed dependency-group caps.

**Why the provisional 5/10:** A moderate proposed difference in aggregate compute exposure to shared evidence invalidations, beyond per-branch speculation and contention-aware beams. Close work found during the audit narrows the claim and lowers the estimate from 6 to 5. It survives only if grouping adds value over a tuned composition and fixed group caps.

**Architecture:** Agent workloads → Revision signals → Admission policy → Serving engine → independently checked output. Persistent state: Branch versions, queue decisions and consumed outputs.

**Example:** A research agent starts three report sections using the same unconfirmed source. The exposure budget limits their combined speculative work. When the source changes, the scheduler cancels affected pending calls and returns capacity to another job nearing its deadline.

**Attribution test:** Remove shared dependency grouping, exposure budgeting and adaptive estimates separately. Keep engine, queue limits and cancellation support identical; compare independent and correlated revision cases at equal marginal revision rates.

**Reject the claim when:** Reject if cost-aware branch admission plus B-PASTE-style resource control or fixed dependency-group caps matches the result, if benefit needs future truth, or if real serving measurements are unavailable.

**Inputs and realism:** Collect instrumented research and browser-agent traces with real tool waits and consumed/discarded outputs. Use chronological held-out workflows and native revision rates; inject labeled revision stress cases separately. Trace simulation is a development screen only. Serving experiments require confirmed GPU access, a compatible model and cancellation telemetry.

**NLP:** An optional NLP scope predicts continuation validity from current task text and tool observations, evaluated on frozen traces against metadata-only and prompted models. A serving benchmark by itself is not an NLP contribution.

**Production:** First build the trace collector and proxy against a model API. The assessed serving path requires a provisioned vLLM-compatible GPU service and verified cancellation/usage metrics. Dynamo is an integration comparison only where the chosen backend supports the needed features.

**Individual capstone:** Develop an individual robust admission policy for bursty mixed workloads and unseen revision rates, with fresh traces and a second backend only if resources permit.

**Resources and risk:** GPU model fit, engine access and telemetry are critical unconfirmed dependencies. Reserve a hardware slot before selecting this topic; a simulator is not a substitute for the serving evaluation. Compute is unconfirmed. Trace-only simulation cannot substantiate GPU or serving claims. Cancellation may arrive after most compute is spent, and prediction errors may damage both quality and fairness.

## Syllabus and assessment fit

Reviewed the saved official Applied NLP syllabus (MAAI7601, v1.1, 17 August 2026), AI in Production syllabus (MAAI7501, v1.0, 10 August 2026), current proposal instructions and final-project rules. [Decision context](DECISION_CONTEXT.md) preserves source links and authority.

- **Applied NLP:** syllabus pp. 1, 4 and 6–8 cover end-to-end language systems, retrieval, long context, agents, efficient inference and robust evaluation. Propose the independently evaluated linker/classifier/ranker, not just infrastructure. Immediate proposal: 1–2 main pages plus optional reference page; preliminary results are not required.
- **AI in Production:** syllabus pp. 4–9 includes architecture, distributed inference, vLLM, orchestration, deployment lifecycle and observability. Use a deployable service with reliability and resource evaluation. The supplied proposal has 11 required topics. The six-page PDF layout is an internal design choice.
- **Later capstone:** supplied rules require individual ownership and committee-controlled scope; they permit applied work. Keep the 12 proposal topics where applicable. No exact capstone date or universal reuse procedure was supplied. The six-page layout is an internal design choice.

| Candidate | NLP fit / priority | Production fit / priority | Capstone fit / priority |
|---|---|---|---|
| Adaptive executive runtime | Direct 9/10 · #2 | Direct 8/10 · #2 | Direct 8/10 · #1 |
| Living research engine | Direct 9/10 · #1 | Direct 9/10 · #3 | Direct 8/10 · #2 |
| Cross-app recovery runtime | Possible 7/10 · #4 | Direct 9/10 · #1 | Direct 8/10 · #3 |
| Adaptive analysis skills | Direct 9/10 · #3 | Direct 8/10 · #4 | Direct 8/10 · #4 |
| Revision-aware inference scheduler | Possible 7/10 · #5 | Direct 7/10 · #5 | Direct 7/10 · #5 |

Each fit uses the same five 0–2 criteria and requirement-match ceiling. Public routes receive only 1 for inputs; the serving study receives 0 for its critical unconfirmed hardware. The two supporting NLP scopes are capped at 7. Stronger immediate course fit does not establish higher novelty. Sourced professor connections remain inside each record's fit rationale and earn no points.

## Primary-source screen

The locators below state what was inspected and what it establishes. Abstract-only screens are not full reproductions. Live documentation may change; pin versions before a protocol. No source's headline performance is adopted as an expected project gain.

| Source | Inspection and supported boundary |
|---|---|
| [Ledger (2026). Turning Interaction History into Execution State.](https://arxiv.org/html/2608.00808v1) | Method and execution-state representation. Ledger structures interaction history into execution state and mediates redundant operations; a state ledger alone is prior work. |
| [Self-GC (2026). Self-Governing Context for Long-Horizon LLM Agents.](https://arxiv.org/html/2607.00692v1) | Method: recoverable context operations. Self-GC proposes self-governed context operations and recovery; basic adaptive compaction is not an unoccupied gap. |
| [CHILL-Harness (2026). Counterfactual Harness Learning.](https://arxiv.org/abs/2607.25825v1) | Abstract and method screened previously in this session. Counterfactual harness learning already addresses adaptive context decisions. Reproduction and transfer to workplace interference remain unverified. |
| [AdaCoM (2026). Learning Agent-Compatible Context Management.](https://arxiv.org/abs/2605.30785v1) | Abstract and method screened previously in this session. Learning a context manager is existing research. The new candidate must isolate task interference rather than claim learned management itself. |
| [TheAgentCompany. Consequential workplace tasks and self-hosted environment.](https://github.com/TheAgentCompany/TheAgentCompany) | Official repository README and task/environment documentation. Provides an open self-hosted simulated workplace benchmark covering more than software editing. A runnable non-coding subset, resource use and per-asset terms still need verification. |
| [DRIFT (2026). Where Do Deep-Research Agents Go Wrong?](https://arxiv.org/html/2606.02060v2) | Introduction; section 4 claim-centric trajectory auditing. DRIFT tracks claims, support and dependencies to localize research errors. Online selective report refresh across source versions is the proposed extension, not an established absence claim. |
| [StagedWorkspace (2026). A Versioned Workspace for Knowledge-Work Agents.](https://arxiv.org/html/2608.18050v1) | Abstract; workspace-state contract and interface discussion. Binds parsed records and review diffs to native artifact versions. Versioning office evidence is therefore not itself the proposed novelty. |
| [REVISE: validity-guided selective recovery (primary source, reviewed 24 September 2026).](https://arxiv.org/html/2609.00643v1) | Method; validity-guided selective recovery. REVISE selectively recomputes invalidated dependent work. Semantic report refresh and evidence-guided external recovery must compare with this existing idea. |
| [NVIDIA Dynamo. Versioned documentation and public release history.](https://github.com/ai-dynamo/dynamo) | Official repository and versioned documentation. Public release and document history provides a candidate source stream. Historical report annotations and use permissions are not supplied by that repository. |
| [LangGraph. Persistence and durable execution documentation.](https://docs.langchain.com/oss/python/langgraph/persistence) | Official persistence documentation. Existing checkpoints and durable state support resume. The project builds on these primitives and studies outcome-evidence gathering rather than rebranding persistence. |
| [Trofimov and Novikov (2026). When Tool Calls Succeed but Workflows Fail.](https://arxiv.org/html/2609.15397v1) | Sections 3 and 4: anomaly catalogue and guarantee boundaries. Separates external effects from observations and explains why opaque tools cannot support universal outcome guarantees. Recovery must use authoritative capabilities or preserve uncertainty. |
| [SkillRL (2026). Recursive Skill-Augmented Reinforcement Learning.](https://arxiv.org/abs/2602.08234) | Abstract and official code README. Already distills experience into a hierarchical skill library and evolves skills with the policy. Automatic skill discovery is not a fresh contribution. |
| [SkillRevise (2026). Trace-Conditioned Skill Revision.](https://arxiv.org/html/2606.01139v4) | Abstract; method diagnosis, revision and utility selection. Already revises skills from execution evidence and retains useful revisions within a budget. The candidate must test semantic applicability under drift beyond this baseline. |
| [Spider 2.0. Enterprise text-to-SQL workflows, data and evaluation.](https://spider2-sql.github.io/) | Official benchmark overview; settings and evaluation guidance. Spider 2.0-Lite includes a local SQLite route; result CSVs are evaluated. The site warns against gold-SQL training and distinguishes oracle-table settings. No environment is provisioned here. |
| [Autellix (2025). Serving LLM Agents as General Programs.](https://arxiv.org/abs/2502.13965) | Abstract. Program-level scheduling and call dependencies are established. The proposed scheduler must isolate revision/cancellation signals beyond program priority. |
| [SAGA (2026). Workflow-Atomic Scheduling for AI Agent Inference.](https://arxiv.org/html/2605.00528v1) | Abstract; workflow-aware cache management and fairness sections. Already combines workflow execution graphs, cache reuse, affinity and fairness. A generic agent workflow scheduler would be below the requested novelty floor. |
| [NVIDIA Dynamo: agent hints and supported backends (primary source, reviewed 24 September 2026).](https://docs.nvidia.com/dynamo/v1.0.2/user-guides/agents) | Agent hints guide, version 1.0.2. Existing hints include priority and speculative prefill with backend-dependent support. Enabling those options is a baseline; backend capability must be pinned before experiments. |

## Evaluation and decision gates

First reproduce one native input-to-output run and its independent checker. Use a three-case resource screen solely to estimate calls, latency, annotation effort and realistic failure frequency. That screen cannot establish efficacy. Then register a full protocol with a variance-informed sample size, held-out task families, repeated paired runs and task-clustered uncertainty intervals. Native workloads and controlled stress variants must be reported separately. Keep hidden answers, server truth, future documents and oracle scheduling outcomes out of online inputs.

The proposed artifact is substantial but not yet industry-validated. Public benchmark availability is not a confirmed dataset licence, runnable environment, customer pilot or GPU allocation. The first decision is whether each specific mechanism adds value over its strongest simple baseline. A failure should change or remove the candidate, not lead to a retroactive score increase.

## Adversarial follow-up search and resulting correction

[MINTEval](https://arxiv.org/abs/2605.18565v2) already benchmarks evolving memory under interference across domains; it supports the problem and offers a diagnostic, not evidence that the proposed controller is new or effective. Workplace execution remains the core workload.

[Cost-Aware Speculative Execution](https://arxiv.org/html/2606.07846v1) already includes expected-value admission, updates to success estimates and cancellation. Its stated limitations include dynamic topology and contended capacity. [B-PASTE](https://arxiv.org/html/2604.16469v1) already accounts for branches, interference and authoritative execution. Consequently the scheduler's broad initial sketch did not justify 6/10. The retained 5/10 hypothesis is a shared-evidence exposure budget: constrain compute collectively at risk when several branches depend on one mutable source. Test equal marginal revision rates with different correlation, and compare a tuned composition of existing policies plus simple dependency-group caps. A group label or cancel-all API alone earns no novelty. This correction is propagated to the maintained record and PDFs.


## Assessment evaluation correction after reading the PDFs

Each maintained course now has its own comparisons, ablation and stop condition. NLP compares language models or linking/ranking methods under fixed downstream control. Production tests the operating service. The capstone tests fresh transfer, conflict, adapter, lifecycle or load-shift contributions. In particular, the scheduler NLP scope uses API-collected traces and does not require a GPU; only the serving contribution requires actual GPU evaluation. This corrects cross-assessment criteria leakage found during PDF inspection.
