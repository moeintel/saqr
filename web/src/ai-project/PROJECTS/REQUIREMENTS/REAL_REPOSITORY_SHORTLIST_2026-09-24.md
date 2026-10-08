> Superseded scope: the student rejected coding dominance. Use [the broad agent shortlist](BROAD_AGENT_SHORTLIST_2026-09-24.md) for current choices; this file is historical evidence.

# Five applied coding-agent projects: renewed shortlist and self-audit

24 September 2026 · Mohammad Abu Jafar · Research proposals, not selected assessments or completed systems.

## Decision basis

The student asked to use Agentic AI, Agent Harnesses, Context Engineering + Agent State, Long-horizon Agents and Inference Economics to find five better projects and update the application. The student selected **software engineering agents working on real repositories** as the workload and answered **not confirmed yet** about compute access. This authorizes a substantial revision of the five proposals within the locked executive-control/context/state research area. It does not select an assessment topic, promise resources or establish supervision.

The previous proposals were made experimentally precise before their applied workload was convincing. A synthetic delivery example, a small controller and a polished PDF did not meet the requested standard. Their records, scores, supporting files and fifteen PDFs are preserved in [the frozen pre-renewal archive](../ARCHIVE/HARNESS_BEFORE_REAL_REPOSITORY_RENEWAL_2026-09-24/README.md). Stable IDs remain so existing links and browser notes continue to resolve; changed titles have an identity-history entry. Earlier notes may refer to the previous scope and should be reconsidered accordingly.

The [preceding workload review](REAL_REPOSITORY_PROJECT_REVIEW_2026-09-24.md) inspected the syllabi and established a real coding-job direction. This shortlist supersedes its provisional suggestion to demote four candidates to components: the student's subsequent instruction explicitly asks for **five alternative projects**. Build one selected system, not all five.

## Recommendation order: five different operating problems

| Order and option | What the student would actually build | Why it is worth investigating | Main limit |
|---|---|---|---|
| **1. Adaptive coding-agent runtime** — retains *Adaptive Executive Control for LLM Agents Under Context Interference* | An OpenHands extension and deployed job service that repairs context when needed, then returns a repository patch, tests and a full cost trace | Strongest connection to the preferred title and all five themes; tests whether better executive control produces more completed work | Multiple interacting costs; context management is crowded, and natural failures must first be observed |
| **2. Living repository memory** | A Git-aware memory service that validates reusable project knowledge after changes and retrieves current evidence for the next coding job | Clearest NLP contribution; possible recurring value when a team repeatedly uses agents on one codebase | Existing memory tools already track anchors and drift; chronological task data and added semantic value need proof |
| **3. Change-aware coding recovery** | A durable coding service that reconciles changed requirements, context checkpoints and workspace snapshots, preserving candidate valid progress | Clearest Production reliability artifact; useful even before a trained NLP component succeeds | Recovery is established prior art; the language-impact adapter must earn its cost and cannot prove arbitrary code independence |
| **4. Budgeted verification for coding agents** | A planner that connects requirements to current patch evidence and chooses useful checks within a budget | Direct inference-economics question: spend reasoning and tool time where it changes correctness | Test selection and recovery routing already exist; saving checks while hiding regressions is failure |
| **5. Coordinated parallel coding agents** | A bounded two-worker harness with isolated worktrees, shared-interface versions, targeted updates and integration grading | Tests a concrete reason parallel agents lose work despite clean Git merges | Highest complexity; must outperform a strong single agent after coordination and test costs |

This is a reasoned investigation order, not a measured top-five ranking of the market. Scope was screened for real artifacts, accessible evaluation routes, distinct controls and independent course contributions. Generic safety gates, another chatbot, an unrestricted swarm and a GPU-only scheduler were excluded: they either lack the specified contribution or depend on resources that are not confirmed. No evidence establishes that these five are lightly contested. Existing projects are evidence of demand hypotheses and competition, not a reason to abandon a useful applied study.

## Map to the five requested topics and the stack

All options use an existing model to do repository work (**Agentic AI**), implement a runtime capability around it (**Agent Harnesses**), manage explicit task/evidence state (**Context Engineering + Agent State**), evaluate successive steps or jobs (**Long-horizon Agents**), and measure total completed-task cost (**Inference Economics**). Each has a different primary control surface:

| Option | Primary theme | State controlled | Decision changed |
|---|---|---|---|
| Adaptive runtime | Harness + long context | Working evidence within one job | Keep, restore or rebuild context |
| Living memory | Context and persistent state | Reusable knowledge across jobs and commits | Reuse, refresh or withhold a memory claim |
| Change-aware recovery | Long-horizon execution | Progress after correction/interruption | Retain, revalidate or recompute work |
| Budgeted verification | Inference economics | Unresolved claims about the current patch | Which check is worth performing next |
| Parallel coordination | Agentic orchestration | Shared assumptions across workers | Which worker needs an update or revalidation |

Stack: **repository task → existing coding harness plus one proposed extension → model API or provisioned vLLM → hardware**. Repository tools and the independent grader run in separate controlled environments. Dynamo belongs under the harness when multi-worker serving is provisioned; its agent hints already cover useful routing/serving behavior and feature support varies by backend. No GPU cache-allocation invention is implied. [NVIDIA's versioned agent guide](https://docs.nvidia.com/dynamo/v1.0.2/user-guides/agents).

With unconfirmed compute, the core project measures model-API costs and operating behavior. GPU utilization, KV-cache savings, disaggregated serving and multi-GPU throughput need their own provisioned experiment. The supplied class lab motivates this architecture but does not grant infrastructure access.

## Audit against the vLLM innovation analogy

PagedAttention connects a specific KV-memory bottleneck to a concrete memory-management mechanism and measures a systems effect. Use that reasoning discipline without implying comparable originality, scale or results. [Original vLLM paper](https://arxiv.org/abs/2309.06180).

| Option | Bottleneck → proposed mechanism | Strong existing baseline | Decisive test and rejection condition |
|---|---|---|---|
| Adaptive runtime | Missing or stale evidence → source-linked diagnosis plus bounded context operations | Tuned OpenHands condenser, Ledger-style state and closest reproducible adaptive context managers | Remove freshness, semantic selection and timing separately. Reject if fixed policies or a tuned existing composition match the outcome after full overhead. |
| Living memory | Repeated discovery versus obsolete knowledge → change-conditioned claim validation | Static notes, retrieval and Aictx-style anchored mechanical refresh | Remove semantic validation while keeping anchors. Reject if it does not reduce stale-use errors enough to repay validation. |
| Recovery | Discarded progress versus stale reuse → language impact mapping over inherited recovery | Full restart, aligned resume, suffix replay and REVISE-informed recovery | Predicted impact versus path-only and evaluation-only annotated impact. Reject if missed dependencies cause regressions or conservative replay removes savings. |
| Verification | Repeated low-value checks → requirement-conditioned next-check ranking | Full-suite schedules, testmon, freshness rules and strong prompted selection | Match candidate checks and final grader. Reject if the language component adds no benefit or apparent savings come from missed failures. |
| Parallel coding | Incompatible worker assumptions → versioned interface dependencies and selective refresh | Strong single agent, independent workers, broadcast updates and dependency-only coordination | Match total resources, including planner and rejected work. Reject if time-to-correct-result does not improve or semantic integration failures persist. |

Every row now specifies an executable intervention and a falsifiable outcome. **None currently has vLLM-like evidence.** No pilot was run. Learning is optional where good rules win. The substantial artifact, integration and fair empirical comparison can be valuable applied work even if the mechanism proves to be an incremental improvement.

## Closest-work audit

Primary sources were inspected on 24 September 2026. External performance claims are not reproduced here. Abstract-only screening is labeled; availability and licences must be rechecked when implementing.

| Source | Existing coverage that the proposals must credit |
|---|---|
| [OpenHands Context Condenser](https://docs.openhands.dev/sdk/guides/context-condenser), SDK guide | Summarization and custom condenser interfaces; concrete integration point for option 1. |
| [Ledger](https://arxiv.org/html/2608.00808v1), method Section 3 | Execution state, valid observation reuse and redundant-command mediation. Relevant to options 1 and 4. |
| [Self-GC](https://arxiv.org/html/2607.00692v1), Section 3 | Recoverable context objects and cache-aware commits. Context editing is not an uncovered category. |
| [Aictx Memory](https://github.com/aictx/memory), current README | Anchored project knowledge, lifecycle changes and mechanical diff-driven sync. Option 2 must compare with this behavior, not an empty memory store. |
| [The Working Set of a Coding Agent](https://arxiv.org/abs/2608.16630), abstract screening | Examines availability of repository facts and stale conventions. Motivation for evidence validity, not proof of the proposed intervention. |
| [REVISE](https://arxiv.org/html/2609.00643v1), Sections 3.1–3.3 and repository replay | Selective recovery, conservative handling of incomplete provenance and commit-time revalidation. Option 3's recovery machinery is inherited. |
| [AgentRewind](https://arxiv.org/html/2608.14380v1), runtime and Appendix C | Aligned agent/workspace recovery; controlled environment boundaries matter. Do not confuse this paper with unrelated repositories using the same name. |
| [pytest-testmon](https://www.testmon.org/), dependency documentation | Existing affected-test selection and its dependency coverage limits. A deterministic baseline for option 4. |
| [CodeRescue](https://arxiv.org/html/2607.19338v1), Section 3 | Post-failure reflect/replan/escalate routing and budget calibration. It is related to option 4, but not an identical verification-action policy. |
| [Cursor scaling agents](https://cursor.com/blog/scaling-agents) and [Projects](https://cursor.com/blog/projects) | Planner/worker coordination, persistent context and delegation are already product/research directions. Do not interpret commercial claims as controlled benchmark evidence. |

The earlier CHILL, AdaCoM and SmoothAgent overlap remains relevant. The review is targeted, not exhaustive. The distinctive practical claim of each option is precisely the increment over these baselines; a polished architecture does not settle that claim.

## What the syllabi support

Direct inspection of the supplied PDFs, rather than only course titles or the lab announcement:

| Assessment | Official connection | Independent contribution for these options |
|---|---|---|
| **Applied NLP** | [Syllabus](../../COURSES/APPLIED_NLP/SYLLABUS/MAAI7601_Applied_Natural_Language_Processing_Fall_2026-27.pdf), pp. 1, 4, 6–8: end-to-end language system; data/annotation, retrieval, model adaptation, efficient generation, long context, memory and tool-using agents | A corpus plus a language component: context evidence linker, memory-validity model, revision-impact linker, verification ranker or interface-dependency extractor. Evaluate the component and its effect with a frozen coding actor. |
| **AI in Production** | [Syllabus](../../COURSES/AI_IN_PRODUCTION/SYLLABUS/MAAI7501_Artificial_Intelligence_in_Production_Fall_2026-27.pdf), pp. 1, 4–9: deployed end-to-end AI; serving, orchestration, lifecycle, observability, failure behavior and final demonstration | The operating coding-job service and selected runtime extension, with fixed prompted/rule language components from the start. API/CLI, isolated workers, durable jobs, traces, CI/release rollback and measured behavior. vLLM serving is conditional on access. |
| **Later individual capstone** | [Programme rules](OFFICIAL/maai-final-project-rules-2026.docx), Sections 4 and 6; [supplied supervision guidance](OFFICIAL/manzoor-final-project-supervision-message.md) | A distinct extension and fresh evidence: transfer, branch-scoped validity, uncertainty-aware recovery, sequential verification value or coordination under stronger coupling. Committee approval controls the eventual scope. |

NLP is not satisfied by calling an LLM inside a workflow alone. Production is not satisfied by training a ranker in a notebook alone. Neither syllabus makes every named tool compulsory. Faculty relevance is included within each maintained assessment-fit rationale using the existing official source registry; it earns no score bonus or approval claim.

Investigation priorities differ by course: **NLP: memory, adaptive runtime, verification, recovery, parallel coordination. Production: recovery, memory, adaptive runtime, verification, parallel coordination. Capstone: adaptive runtime, memory, recovery, verification, parallel coordination.** These reflect clarity and scope, not measured quality. The same fit rubric remains. Inputs stay at 1/2 because a public route exists but resources and labels are unconfirmed. Scope points were reassessed individually and changes recorded in each record. The nine older numerical estimates remain visible for continuity, explicitly not revalidated for the larger systems; they must not be presented as evidence that the revised candidates are better.

Immediate proposal formats remain unchanged: NLP 1–2 main pages plus at most one references page; Production eleven required sections; capstone the twelve applicable proposal topics, subject to committee direction. Both Fall projects run concurrently. Applicable faculty conditions must be confirmed before relying on assessed reuse.

## Real-workload evidence and resource discipline

[SWE-bench Pro V2](https://github.com/scaleapi/SWE-bench_Pro-os/blob/main/v2/README.md) provides a route to public repository tasks and isolated grading. [SlopCodeBench](https://github.com/SprocketLab/slop-code-bench) provides repeated specification changes. They serve different roles: neither automatically supplies chronological repository-memory sequences, human revisions or valid multi-worker decompositions. Those datasets require explicit construction and review. Public metadata was inspected; environments were not downloaded or run. Pin revisions, check dataset and underlying repository licences, test architecture compatibility and price execution before collecting data.

1. **Reproduce the baseline first.** Run a real task through the unmodified harness with a saved patch, trace and separate grader. Observe the proposed bottleneck naturally. Never force tiny context limits or disable capable baseline features to manufacture failure.
2. **Separate development from evaluation.** Hold out repository families; keep all variants and follow-up revisions together. Memory may use prior permitted work in a test sequence but never future commits, reference patches or private acceptance tests. Benchmark contamination remains a limitation.
3. **Measure completed work.** Report success rate and total cost per correct job together, including failed jobs, preprocessing/refresh, model calls, tools and retries. Separate one-time setup and training from amortized recurring costs. Test outcomes cover the tested behavior only.
4. **Bound the initial spend.** The PDF resource scenario is a small sizing screen: three development cases, two methods and two repeats. It is not the final sample or evidence of efficacy. Measure real call lengths and variance, then choose a powered or explicitly exploratory held-out scope. No model spend or compute allocation is authorized by this research update.
5. **Demonstrate the service.** Show success, failure, timeout, restart and rollback on actual repository jobs. A later consenting developer pilot can test usability and demand; participants and access are not secured. Benchmark scores alone do not establish product adoption.

## Self-audit and limits

The renewed options have real users, concrete inputs/outputs, specific control operations, an inherited implementation base, substantial deployable artifacts, independent checks and explicit failure conditions. They remain within context/state executive control. They are alternatives across different time scales, not five names for one safety rule. The preferred title is preserved for option 1; old identities and exports remain archived.

Unresolved: which failure is frequent enough to matter, runnable benchmark access and licences, model/API budget, GPU availability, annotation effort, teams, independent review, faculty conditions and actual user demand. No numerical improvement, novel mechanism, thin competitive field or commercial success is asserted. The final recommendation can change after a baseline experiment; the research area need not change with it.
