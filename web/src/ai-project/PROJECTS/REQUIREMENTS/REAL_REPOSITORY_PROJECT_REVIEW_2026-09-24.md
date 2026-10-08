> Superseded scope: the student rejected coding dominance. Use [the broad agent shortlist](BROAD_AGENT_SHORTLIST_2026-09-24.md) for current choices; this file is historical evidence.

# Applied project review: long-running coding agents on real repositories

24 September 2026. Research and advisory scope, not an assessment selection or a completed experiment.

## Decision and correction

The student remains unconvinced by the five proposals and asked for substantial applied work connected to Agentic AI, Agent Harnesses, Context Engineering/Agent State, Long-horizon Agents and Inference Economics, with an actual syllabus check. In the follow-up workload choice, the student selected **“Software engineering agents working on real repositories.”** Compute availability is not yet confirmed.

The earlier process narrowed the proposals into testable component questions before establishing a convincing deployed workload. That improved experimental precision but left the applied product weak. Better PDFs did not resolve that problem. A small synthetic diagnostic can support debugging; it cannot be the main evidence for the requested production claim.

**Recommendation to investigate:** build a context-and-state runtime extension for an existing coding agent, initially OpenHands, that preserves current requirements and repository evidence across long sessions while measuring total cost per correctly completed repository task. Retain the preferred research framing, **Adaptive Executive Control for LLM Agents Under Context Interference**, with the applied scope **state-aware context management for long-running software engineering agents**.

This is an applied systems recommendation, not a finding of novel technique or low competition. OpenHands, Ledger, Self-GC, SmoothAgent, CHILL and AdaCoM already cover important parts. The project must improve on a well-configured existing system, or report the narrower engineering result honestly.

## What the supplied syllabi actually support

| Official source | Relevant content | Consequence for this project |
|---|---|---|
| [Applied NLP syllabus](../../COURSES/APPLIED_NLP/SYLLABUS/MAAI7601_Applied_Natural_Language_Processing_Fall_2026-27.pdf), pp. 1 and 4 | End-to-end NLP system; datasets/annotation; model adaptation; retrieval; integrated agents; evaluation | A context wrapper alone is insufficient. Include an independently evaluated language component and a real data/model pipeline. |
| Same syllabus, pp. 6–8 | Week 6 efficient generation/vLLM; Week 7 retrieval/RAG; Week 8 long-context memory and sequence architectures; Week 9 evaluation; Week 10 tool-use agents; Week 12 annotation | Evidence selection and requirement retention inside a coding agent are direct connections. The syllabus does not require one project to implement every architecture mentioned. |
| [AI in Production syllabus](../../COURSES/AI_IN_PRODUCTION/SYLLABUS/MAAI7501_Artificial_Intelligence_in_Production_Fall_2026-27.pdf), pp. 1 and 4 | Build/deploy an end-to-end production system; architecture, inference, agent workflows, lifecycle, reliability and governance | The deliverable should be an operating service, with reproducible deployment, workload execution, monitoring and failure behavior. |
| Same syllabus, pp. 5–9 | Week 3 vLLM/Triton; Weeks 4–6 lifecycle/IaC/cloud; Week 8 distributed inference; Week 10 orchestration and a real-user demonstration; Week 11 observability; Week 13 prefill/decode; Week 14 final deployed demonstration | Measure actual inference and system behavior. A notebook with a controller score does not demonstrate the whole operating system. A simplified bounded use case is explicitly permitted; that does not imply fake tools or an untested deployment. |
| [Manzoor's supplied supervision message](OFFICIAL/manzoor-final-project-supervision-message.md) | Real business problems, beyond proof of concept, industry-grade potential | Define a developer/operator beneficiary and a useful coding workflow. Scale and value are goals to demonstrate, not properties established by calling the project a platform. |

The syllabus and current proposal deliverables are different levels of authority. The existing 1–2-page NLP proposal and eleven-section Production brief remain controlling for the immediate submissions. Their existence does not reduce the semester deliverable to a written proposal. The two Fall courses run concurrently; the later capstone is individual. No new faculty deadline, mandatory cluster, team assignment or reuse procedure is inferred.

## Concrete product and architecture

**User:** a developer or team running coding agents on repository issues and iterative feature changes. **Input:** an issue/specification, a checked-out repository and an allowed tool set. **Output:** a patch, reproducible test evidence and a trace of its time/cost and context decisions. Automatic merging is outside the initial product boundary.

Start with a working coding agent and its file, terminal, test and persistence tools. Add three bounded pieces:

1. **A current evidence view.** Link requirements, important observations and unresolved failures to source messages and repository versions. Read/write events identify mechanically stale observations. A language extractor/ranker identifies which instructions and evidence matter to the present task. Unknown dependencies stay uncertain; a file hash does not prove semantic correctness.
2. **A context decision component.** At an existing checkpoint, choose to keep the current context, restore selected evidence or reconstruct a compact current-state view. Preserve access to original evidence. Estimate the quality risk and total cost of the operation, including model calls, re-reading and lost prefix reuse where measurable. Start with an explicit rule and tuned thresholds; learning is an optional improvement to test, not a required source of complexity.
3. **An operating and evaluation service.** Containerized job workers, a queue, durable run records, restart/resume, isolated repositories, tracing and a comparison runner. Instrument actor, extractor and compactor separately. Return inspectable artifacts and expose unsuccessful, timed-out and unresolved runs.

Stack location: **repository task → existing coding-agent harness + the proposed context/state extension → model API or vLLM → hardware**. Dynamo can coordinate serving workers when the deployment resources justify it. Tool execution and the grading sandbox are separate from model serving. Ground-truth patches and held-out verifiers never enter the agent context.

An illustrative use case is a repository change that must preserve an existing public API. During a long debugging session, a requirement is clarified and files change. The agent must carry the current requirement through compaction, stop relying on old file observations, complete the patch and pass independent checks. The final evaluation must use actual repository tasks; this illustration is not a benchmark result.

## The contribution and the vLLM reasoning standard

**Bottleneck:** a long coding run can lose required evidence, reuse stale observations or spend excessive effort rereading and rebuilding context. Context transformations can also change serving cost. These are distinct failure/cost channels and must be measured separately.

**Proposed intervention:** coordinate the current evidence view with bounded context operations inside a real coding harness. The language component selects and preserves relevant evidence; the runtime applies and records the chosen operation. This uses established storage, retrieval, versioning and execution infrastructure.

**Testable claim:** on held-out repository tasks and repeated changes, the extension improves correct completion at a fixed total operating budget, or reduces total cost within a predeclared correctness tolerance, compared with tuned existing context management. This is a hypothesis; no win is assumed.

**Attribution:** remove semantic evidence selection, state freshness and cost-aware timing separately, keeping the actor, allowed inputs and total budgets matched. Compare the combined system with a simple tuned composition of existing components. If the composition matches it, the evidence supports an integration result rather than a new control mechanism.

The vLLM analogy concerns a specific bottleneck, executable change and demonstrated consequence. It is not a claim that this runtime changes KV allocation or has PagedAttention's impact. More code, more agents or a larger diagram does not establish innovation.

## Existing systems that must be taken seriously

| Primary source checked | Existing coverage | Required boundary |
|---|---|---|
| [OpenHands Context Condenser](https://docs.openhands.dev/sdk/guides/context-condenser) | Threshold-triggered LLM summarization and custom condenser interfaces | Extend and compare with the tuned implementation; do not claim summarization or the hook as the invention. |
| [Ledger, method Section 3](https://arxiv.org/html/2608.00808v1) | Explicit execution state, valid observation reuse and redundant-command mediation | Repository-state tracking is a strong deterministic baseline. Repeated-change evaluation may extend the setting, but does not establish novelty by itself. |
| [Self-GC, Section 3](https://arxiv.org/html/2607.00692v1) | Indexed context objects, recovery pointers and cache-aware context commits | Generic recoverable/cache-aware compaction is already researched. Include the closest reproducible behavior and document unavailable artifacts. |
| [SmoothAgent](https://arxiv.org/abs/2607.00151) | Lookahead context transformations and serving-side preparation to reduce re-prefill delay | Background compaction or prewarming alone is not an uncovered contribution. |
| [Dynamo v1.0.2 agent guide](https://docs.nvidia.com/dynamo/v1.0.2/user-guides/agents) | Agent hints, priority routing and speculative prefill; feature support varies by backend | Reuse supported features. Planned hints and experimental cache features are not guaranteed available, and enabling a configuration is not the proposed research gain. |

The prior review of CHILL and AdaCoM remains applicable: adaptive intervention and learned context management are established directions. This evidence shows active competition, not an empty market. Commercial differentiation would need a demonstrable integration advantage or workload benefit plus developer feedback. The student's heat ratings and 2027 statements are useful search themes, not proof of future demand; this recommendation does not rely on the unverified usage percentage in the supplied table.

## Evidence beyond a toy environment

Use three complementary evidence levels:

1. **Repository tasks:** [SWE-bench Pro's public V2 materials](https://github.com/scaleapi/SWE-bench_Pro-os/blob/main/v2/README.md) supply repository tasks, environments and a separate grading protocol. Pin the version and inspect permissions/resources before use. Keep reference patches and verifier files outside the agent sandbox; preserve offline/fresh-sandbox grading. A modified protocol is a local study, not directly comparable to leaderboard scores. The current release and its artifacts were inspected, not downloaded or executed here.
2. **Repeated changes:** [SlopCodeBench](https://github.com/SprocketLab/slop-code-bench) provides iterative specification refinement and executable evaluation. It complements the real-repository set; it is not evidence that every task is a deployed enterprise workflow. The framework and problem definitions have separate repositories; check both sets of reuse conditions and keep held-out benchmark problems out of training.
3. **A deployed pilot:** run the service on consenting developers' repository tasks, preserving human review of patches. Measure repeat use, intervention burden and failed jobs. Participants, access and approval are not currently secured. A benchmark pass alone is not evidence of product demand.

First reproduce strong baseline behavior, then identify genuine context/state failures in the traces. Do not deliberately weaken the baseline or force tiny context windows to manufacture the problem. Report natural task lengths and compaction frequency; label restricted-context stress tests separately. Held-out splits should separate source repositories/task families, not just paraphrases. Choose the final sample size after measuring variance and cost; a small diagnostic is not the final study.

Primary measures: correctly completed repository tasks, regressions against earlier requirements, total cost including failed jobs, elapsed time, and human corrections. Report cost per correct completion together with success rate. Add token categories, cached/uncached inputs, re-reads, compactor overhead, queue delay and p95 latency to explain the outcome. Hardware/cache claims require actual telemetry; API token savings do not prove GPU savings. Include cold/warm cache conditions when serving is under experimental control.

## Three independent assessment contributions

| Assessment | Student build | Evidence and fit |
|---|---|---|
| Applied NLP | An annotated development corpus from coding traces; a requirement/evidence extractor and retriever/ranker; a model adaptation experiment; integration with a frozen coding agent | Compare lexical retrieval, strong prompted selection and the adapted model. Measure required-evidence recall, stale evidence inclusion and downstream patch correctness. This addresses syllabus CLOs 1–6; the reliability/uncertainty emphasis also connects to [Artem Shelmanov's stated interests](https://mbzuai.ac.ae/academics/faculty-directory/artem-shelmanov), without implying approval. |
| AI in Production | The deployed coding-job service and context extension, starting with a fixed prompted extractor; vLLM serving where resources allow; queues, persistence, tracing, CI/CD and rollback | Measure completed-task cost/latency, concurrent runs, restart behavior and operational failure paths. This directly connects to the syllabus's infrastructure, agents and observability requirements and [Manzoor Khan's efficient/scalable AI interests](https://mbzuai.ac.ae/academics/faculty-directory/manzoor-ahmed-khan). It must run before an NLP model succeeds. |
| Later individual capstone | A distinct extension such as calibrated transfer across repositories/models or workload-aware context decisions under contention | Fresh tasks, independent ownership and a comparison with the strongest available implementations. Select the extension after the first system establishes a useful regime; faculty rules control approval and assessed reuse. |

Compute is a real scope gate. API-backed execution can establish task quality, API cost and system reliability. Direct vLLM telemetry needs a provisioned model-serving GPU. Multi-worker Dynamo/disaggregation claims need the corresponding infrastructure. Adding those names to a diagram cannot substitute for access and measurements. No compute, spending or model size is assumed from the classroom lab announcement.

## What changes about the current five

| Current candidate | Role after the workload correction |
|---|---|
| Adaptive context intervention | Lead systems direction to investigate, expanded around actual coding tasks and total completed-task economics. The narrow diagnostic remains an ablation or language component. |
| Constraint lifecycle compaction | Strong NLP component for retaining current task requirements through compaction; compare with ordinary instruction pinning and current context managers. |
| Natural-language revision recovery | A credible alternate emphasis for changed repository requirements, but selective recovery is inherited and code/test dependency correctness is substantial additional work. |
| Tool observation reconciliation | Supporting reliability question around stale or conflicting execution evidence. It needs a concrete coding failure and a stronger baseline than generic retry. |
| Constraint-preserving delegation | Defer expansion until one coding agent and a two-worker baseline establish a benefit. Multi-agent complexity is not evidence of project strength. |

These are advisory roles, not a silent merger, catalog deletion, score change or assessment selection. The present PDFs describe earlier component scopes and are not proof that this larger system has been designed, approved or built. Recast a selected proposal only after its concrete workload, contribution and practical resource boundary are clear.

## Self-audit

The recommendation now has an actual user, executable workload, integration point, substantial deployed artifact, independent verification and cost model. It fits all five user themes coherently while preserving the locked context/state-control area. It also has direct competitors and unresolved feasibility. No experiment, customer interview, GPU run, novelty discovery, expected percentage gain or guaranteed commercial opportunity is claimed.

The immediate implementation-scoping decision is available compute. The first engineering milestone would be one real repository task completing through the unmodified baseline with a saved patch, isolated grader, trace and actual cost. That is a setup milestone on the route to the substantial system, not the final academic project.
