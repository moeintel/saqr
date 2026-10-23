"""Concise recommendations for the review, not approved product changes.

An addition may be a test, measurement or deployment task. Existing controls
should be reused; no recommendation here declares a feature or result built.
"""
ADVICE = {}
def a(key, add, why, leave):
    assert key not in ADVICE
    ADVICE[key] = dict(add=add, why=why, leave=leave)

# Week 1 · One traceable production service.
a('01.01', 'One trace linking the case, model call and checked outcome.', 'Find failures and reproduce sourcing decisions.', 'A replacement agent framework.')
a('01.02', 'Model-interface tests for context limits and valid outputs.', 'Prevent oversized prompts and unusable responses.', 'Building transformer internals.')
a('01.03', 'Separate timing tests for long inputs and long answers.', 'Identify what makes buyers wait.', 'Separate P/D pools before a measured bottleneck.')
a('01.04', 'A cache-off/on test, if the engine supports it.', 'Check whether repeated instructions save processing.', 'Treating stored case evidence as an engine cache.')
a('01.05', 'A fit/load test to justify starting with one replica.', 'Avoid unneeded GPU expense.', 'Multi-GPU serving until measurements justify it.')
a('01.06', 'A count of correct packages completed within the target.', 'Measure useful service, not just fast answers.', 'Throughput claims that ignore errors or late work.')
a('01.07', 'Run manifests linking code, model, prompts and evidence.', 'Make experiments and release decisions reproducible.', 'A mandatory new platform; MLflow is optional.')

# Week 2 · Validate the engine before tuning it.
a('02.01', 'A memory test across context lengths and concurrency.', 'Verify that the proposed GPU actually fits the load.', 'A larger GPU until the fit/load test requires it.')
a('02.02', 'A batching/load comparison after the engine works.', 'Test more capacity without excessive buyer waits.', 'A custom batching engine or untested tuning.')
a('02.03', 'Verification of engine memory settings and capacity.', 'Establish how many requests fit safely.', 'Writing a custom PagedAttention implementation.')
a('02.04', 'Matched cold/warm prefix tests using current evidence.', 'Test instruction reuse without stale supplier answers.', 'Reusing cached answers in place of fresh evidence.')
a('02.05', 'An owner/limit map for app, engine and hosting platform.', 'Clarify who controls each failure or capacity limit.', 'Calling case workers a GPU orchestration fleet.')
a('02.06', 'Nothing now; document the future fleet boundary.', 'Keep the initial deployment manageable.', 'Routers, P/D pools and KV transfer for one replica.')
a('02.07', 'A trace of tokens, total time, errors and actual charges.', 'Explain why a sourcing outcome was slow or costly.', 'TTFT/ITL estimates without real token events.')

# Week 3 · One fair serving benchmark.
a('03.01', 'A compatibility check, then a pinned serving benchmark.', 'Create a fair baseline for later improvements.', 'A second engine before the first candidate works.')
a('03.02', 'An engine memory/preemption profile under load.', 'Find memory pressure and capacity limits.', 'A custom attention-memory allocator.')
a('03.03', 'One batching/prefill comparison if long tasks interfere.', 'Protect short requests from long-input delays.', 'Changing serving settings during the ACC comparison.')
a('03.04', 'Matched prefix-cache off/on runs, where supported.', 'Check whether shared instructions reduce input work.', 'Claims that prefix caching removes generation cost.')
a('03.05', 'Nothing now; profile before considering compilation.', 'Avoid a second engine without a proven bottleneck.', 'TensorRT/ONNX conversion solely to name more tools.')
a('03.06', 'A load matrix; token timing only if streaming exists.', 'Measure realistic capacity and user waiting time.', 'Copying the lab’s SLO into Saqr without justification.')

# Week 4 · Larger fleets require a measured reason.
a('04.01', 'A diagram separating Saqr, model engine and platform.', 'Make orchestration and ownership unambiguous.', 'Dynamo solely because it appears in the course.')
a('04.02', 'Nothing now; revisit routing if replicas are needed.', 'Avoid a router with no worker choice to make.', 'KV-aware routing before a multi-replica need.')
a('04.03', 'A test for long-input interference on one replica.', 'See whether a prompt/decode split is worth its cost.', 'Separate P/D pools before measuring interference.')
a('04.04', 'Nothing now; retain application evidence storage.', 'Avoid confusing saved evidence with attention state.', 'NIXL/KV-transfer infrastructure for one replica.')
a('04.05', 'A demand, readiness and cost record before scaling.', 'Base future capacity decisions on observations.', 'Grove/elastic fleet automation without demand evidence.')
a('04.06', 'Endpoint outage/restart tests with case/usage checks.', 'Prevent lost work, duplicate calls and hidden charges.', 'Multi-replica failover before a replica fleet exists.')

# Week 5 · Hardware and request scheduling.
a('05.01', 'A memory/timing profile of the selected candidate.', 'Locate the actual hardware bottleneck.', 'Multi-GPU setup before profiling justifies it.')
a('05.02', 'Nothing now; measure one-replica capacity first.', 'Separate serving demand from training ambitions.', 'Distributed training or extra replicas without need.')
a('05.03', 'Nothing now; check single-device fit first.', 'Keep model placement as simple as the load permits.', 'Splitting model layers without fit/capacity evidence.')
a('05.04', 'One relevant lab-policy comparison after the baseline.', 'Apply a technique to a demonstrated serving problem.', 'Every engine/routing policy in the lab.')
a('05.05', 'A long/short-request fairness test if queues form.', 'Reveal starvation and missed deadlines.', 'Complex priority rules or assumed true job lengths.')
a('05.06', 'Nothing now; use a fixed serving-policy baseline.', 'Establish whether adaptation is needed.', 'An adaptive serving controller before baseline evidence.')

# Week 6 · Distribution is knowledge, not automatic product scope.
a('06.01', 'Nothing in Saqr; study stage utilization in the lab.', 'Understand why distributed models waste capacity.', 'Turning the five business roles into model stages.')
a('06.02', 'Nothing now; confirm one-GPU fit/capacity first.', 'Avoid unnecessary device synchronization.', 'Tensor parallelism until a measured limit requires it.')
a('06.03', 'A check of the chosen model’s actual architecture.', 'Keep model requirements separate from agent roles.', 'Calling the five-agent team neural MoE.')
a('06.04', 'Nothing now; retain the single-replica plan.', 'Avoid cluster cost without a distribution need.', 'Hybrid parallelism/topology work in the initial build.')
a('06.05', 'A matched quality/memory/time test for any revision.', 'Catch faster settings that damage sourcing quality.', 'Silent quantization or model changes.')

# Week 7 · Bound capacity and preserve known usage.
a('07.01', 'A map of case, request and engine scheduling limits.', 'Assign each queue and limit to its actual owner.', 'Relabelling case leases as GPU scheduling.')
a('07.02', 'Nothing now; check sharing needs and hardware first.', 'Avoid unsupported isolation assumptions.', 'MPS/MIG/time slicing without a real sharing need.')
a('07.03', 'Measured queue/concurrency/expiry limits and feedback.', 'Prevent unlimited waits and uncontrolled dispatch.', 'Unbounded queues or silent overload.')
a('07.04', 'Restart/cancel tests of existing usage receipts.', 'Preserve charges and prevent uncertain-call repeats.', 'Blind retries or resetting usage after interruption.')
a('07.05', 'Nothing in Saqr; learn multi-device placement limits.', 'Understand a future cluster constraint.', 'A cluster scheduler for the current single-replica plan.')

# Week 8 · The strongest direct connection to Saqr’s current study.
a('08.01', 'A checked model/container/host manifest and smoke test.', 'Validate the conditional endpoint plan before using it.', 'A fleet before one candidate passes fit/interface tests.')
a('08.02', 'Model-readiness, startup and safe-shutdown checks.', 'Avoid dispatch before loading or losing in-flight work.', 'Using app health as proof of model readiness.')
a('08.03', 'Separate cold/warm timings and billable startup hours.', 'Expose first-request waits and idle expense.', 'An always-warm replica before demand justifies its cost.')
a('08.04', 'A sandbox candidate comparison and restore rehearsal.', 'Review releases and recover without losing new records.', 'Duplicate live sends or an unjustified second fleet.')
a('08.05', 'Nothing now; finish a fixed-model baseline.', 'Measure whether multiple models would actually help.', 'Classifiers, cascades and fallback model routing now.')
a('08.06', 'Cache identity/access/freshness tests before reuse.', 'Prevent wrong-case or stale supplier answers.', 'Semantic caching of supplier terms as the default.')
a('08.07', 'Scoring of approved context variants on fixed retrieval.', 'Test supported answers against time and full cost.', 'Reranking promotion or changes to retrieval caps.')
a('08.08', 'Execution of the existing four-variant study.', 'Find which policy meets quality/time floors at least cost.', 'New study arms or assuming ACC must win.')
a('08.09', 'Endpoint traces for timeouts, missing context and bursts.', 'Locate failures across the complete request path.', 'Multi-GPU worker policies before a fleet is needed.')
a('08.10', 'Nothing now; retain later capstone adaptation work.', 'Keep specialization separate from baseline validation.', 'LoRA training/adapter serving in the initial build.')
a('08.11', 'Nothing now; keep one runtime-model baseline.', 'Avoid unnecessary model loading and eviction.', 'Multiplexing before a measured multi-model need.')
a('08.12', 'Pause/resume rehearsal plus an endpoint-hour log.', 'Limit idle expense while counting startup waits.', 'An autonomous autoscaling fleet for session pausing.')
a('08.13', 'A one-replica load test with failure headroom.', 'Set a defensible useful-capacity limit.', 'Extra replicas before one-replica capacity is measured.')

# Week 9 · Model routing, replica routing and operational authority differ.
a('09.01', 'Nothing now; record the trigger for model routing.', 'Avoid routing complexity without quality/cost evidence.', 'Switchyard or another model router by default.')
a('09.02', 'Nothing now; assess replica demand first.', 'Avoid worker routing with only one worker.', 'Dynamo/KV routing before multiple replicas are justified.')
a('09.03', 'Load/cold-start/cost evidence before scaling decisions.', 'See whether preparing spare capacity is economical.', 'Proactive P/D pool scaling in the initial build.')
a('09.04', 'A reviewed change plan and named release owner.', 'Make infrastructure changes inspectable and controlled.', 'An autonomous DevOps product agent or unreviewed apply.')

# Week 10 · Reliability and reproducibility.
a('10.01', 'An SLI report with targets, window and breach handling.', 'Make acceptable service and failures measurable.', 'SLA or measured-availability claims before evidence.')
a('10.02', 'Timeout/overload tests and safe reconciliation rules.', 'Contain failures without multiplying calls or sends.', 'Blind retries of uncertain billed calls/supplier messages.')
a('10.03', 'One reviewed Terraform plan if cloud scope needs IaC.', 'Make target resources and changes reproducible.', 'Unreviewed apply or infrastructure expansion.')
a('10.04', 'Nothing additional if Terraform is selected.', 'Keep one reproducible infrastructure approach.', 'Pulumi alongside Terraform just for course coverage.')
a('10.05', 'A drift/restore rehearsal preserving current records.', 'Recover releases without erasing evidence or charges.', 'Rollback to an old usage/billing snapshot.')

# Week 11 · Full service economics.
a('11.01', 'A usage-to-bill reconciliation with dated prices.', 'Distinguish known charges from uncertain usage.', 'Treating missing usage as zero cost.')
a('11.02', 'Active/startup/idle-hour records and demand estimates.', 'Test whether the endpoint schedule is economical.', 'Automated API/GPU switching before cost evidence.')
a('11.03', 'Full cost per correct, on-time sourcing package.', 'Expose the cost of extra roles, repairs and retries.', 'Unbounded retries or speculative extra calls.')
a('11.04', 'Quality/time/full-cost gates for any optimization.', 'Reject cheaper settings that harm useful outcomes.', 'Unvalidated cache, quantization or routing changes.')
a('11.05', 'An operator’s endpoint-hour forecast and stop log.', 'Cover cloud spending beyond model-call allowances.', 'An extra cost agent or a guaranteed cloud-bill cap.')

# Week 12 · Apply coordination rules without copying the teaching personas.
a('12.01', 'A short mapping to Saqr’s existing five roles.', 'Apply the coordination lesson to procurement.', 'New DevOps, Reliability or Cost specialist personas.')
a('12.02', 'Changed-brief and late-reply tests of version checks.', 'Prevent old state from changing current decisions.', 'Accepting stale output or bypassing revision checks.')
a('12.03', 'Tests showing mandatory gates precede weighted ranking.', 'Stop a low price from overriding missing qualification.', 'Weighted votes that turn unknown/failed proof into pass.')
a('12.04', 'Sandbox tests for routine mandate, stop and approval.', 'Allow delegation while preserving buyer commitments.', 'Self-approved awards; live email before release gates.')

# Week 13 · Prove the existing five-agent service.
a('13.01', 'One real case trace through the orchestrator/handoffs.', 'Show how five specialists produce one supported outcome.', 'An unrestricted planner or a replacement framework.')
a('13.02', 'Denial tests, including hostile supplier instructions.', 'Protect case access and action authority.', 'Permissions or tool access granted by supplier text.')
a('13.03', 'Tests of stale evidence, revisions and revoked access.', 'Keep decisions tied to current, permitted sources.', 'Memory treated as proof or learned ACC claims.')
a('13.04', 'Target privacy/log checks and explicit mandate limits.', 'Keep evidence, spending and effects within authority.', 'Unrestricted spend, infra changes or sensitive logging.')
a('13.05', 'The frozen baseline/ACC runs and independent review.', 'Measure supported outcomes and safe escalation.', 'Learned ACC, specialization or unexecuted result claims.')

# Week 14 · Public outline only; detailed lesson remains locked.
a('14.01', 'An agreed real-model normal/peak/failure demonstration.', 'Connect the proposal to observed service behavior.', 'Invented locked-week requirements or replay as live proof.')
a('14.02', 'One quality/time/cost report with a reproduction pack.', 'Defend choices, tradeoffs and remaining limits.', 'Hypothetical cases or estimates presented as results.')
