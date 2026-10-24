"""Plain-language benefit and proposal guidance for each existing course concept.

Reviewer recommendations only. These do not change Saqr or its approved scope.
"""
GUIDANCE = {}
def g(key, benefit, proposal):
    assert key not in GUIDANCE
    GUIDANCE[key] = dict(benefit=benefit, proposal=proposal)

# Week 1 · Understand the service before optimizing it.
g('01.01', 'Makes a sourcing result traceable from the buyer’s request through model use to a checked output.', 'Explain where authorization, context preparation, model calls and output checks happen in one sourcing case.')
g('01.02', 'Helps you avoid oversized prompts and outputs the application cannot use.', 'State the candidate’s verified input/output limits and how Saqr checks its responses; do not propose building a transformer.')
g('01.03', 'Shows whether long evidence inputs or long generated answers cause the buyer’s wait.', 'Plan separate prompt-heavy and output-heavy tests; say which timings the endpoint can actually expose.')
g('01.04', 'May reduce repeated prompt processing, if supported and useful for Saqr’s actual requests.', 'Describe cache testing as conditional; separate engine computation reuse from saved sourcing evidence.')
g('01.05', 'Helps you defend a simpler deployment instead of paying for devices without a demonstrated need.', 'Justify starting with one replica and name the memory or capacity limit that would trigger a distributed design.')
g('01.06', 'Counts useful sourcing work, rather than rewarding a fast answer that is wrong or late.', 'Define a successful, supported, on-time sourcing package and the operating targets you will test.')
g('01.07', 'Lets another person reproduce a comparison and see exactly what changed before a release.', 'Name the model, prompt, evidence, code and configuration versions recorded for each run; MLflow is one optional implementation.')

# Week 2 · Explain what happens inside and around the inference engine.
g('02.01', 'Establishes whether the candidate can handle Saqr’s evidence and concurrent requests without running out of memory.', 'Make model/GPU fit a validation gate; plan tests across representative context lengths and concurrency.')
g('02.02', 'May increase completed requests per GPU while buyers are waiting on several cases.', 'Check whether the chosen engine supports continuous batching; compare latency and throughput before changing its settings.')
g('02.03', 'Can make more of the GPU’s memory usable for active requests.', 'Identify the engine’s actual memory mechanism and verify capacity; do not claim API compatibility proves PagedAttention support.')
g('02.04', 'Tests whether repeated instructions save work without allowing old supplier information to stand in for current evidence.', 'Propose matched cold/warm prefix tests, while keeping evidence versions and answer-quality checks fixed.')
g('02.05', 'Prevents gaps in responsibility between the Saqr application and the service generating its answers.', 'Name who operates the case workers, model engine and hosting platform, and which component enforces each limit.')
g('02.06', 'Teaches what a larger inference fleet would need if one replica eventually becomes insufficient.', 'Keep fleet components outside the initial build; explain the measured trigger for adding replica routing or separate pools.')
g('02.07', 'Connects a slow or costly sourcing outcome to the requests, tokens and failures that caused it.', 'Plan request-level traces covering lengths, queue/load, total latency, errors and charges; label unavailable token timings.')

# Week 3 · Establish one fair serving benchmark.
g('03.01', 'Gives you a trustworthy baseline before saying an optimization improved Saqr.', 'Validate the model/engine/host combination first, then freeze the model, hardware, inputs and load for comparisons.')
g('03.02', 'Shows whether memory pressure limits the number or size of sourcing requests you can serve.', 'Observe the selected engine’s allocation and preemption behavior; reuse its allocator rather than building one.')
g('03.03', 'Tests whether a long sourcing brief delays other requests and whether one engine setting reduces that delay.', 'Separate an engine-scheduling test from the ACC/context experiment so their effects are not mixed.')
g('03.04', 'May reduce the time spent processing instructions shared across Saqr’s requests.', 'Test prefix caching only where supported, with matched requests and separate cold/warm runs.')
g('03.05', 'Provides a possible later response to an execution bottleneck, once one has been measured.', 'Keep a second engine or compiled artifact outside the initial build unless profiling justifies its compatibility and maintenance cost.')
g('03.06', 'Reveals the workload Saqr can handle and how long buyers wait under that load.', 'Specify prompt/output lengths, concurrency and metrics; collect TTFT/ITL only from real token events, not complete-response timing.')

# Week 4 · Decide whether fleet complexity is justified.
g('04.01', 'Makes the architecture understandable and assigns each serving failure to a responsible component.', 'Draw the application, engine and platform boundaries for the initial single-replica arrangement.')
g('04.02', 'Could reduce repeated prompt work across replicas without sending requests to an overloaded worker.', 'Defer replica routing until multiple workers are justified; compare cache benefit against queue delay if added.')
g('04.03', 'Could reduce interference between long evidence inputs and ongoing answer generation at larger scale.', 'Defer separate prefill/decode pools unless measured interference outweighs transfer and idle-capacity costs.')
g('04.04', 'Becomes useful when a distributed engine must move and retain attention state reliably.', 'Explain why KV-transfer infrastructure is unnecessary for the initial arrangement; it is different from Saqr’s evidence store.')
g('04.05', 'Could match a future fleet to demand while avoiding unsuitable placement or unnecessary GPU hours.', 'Use measured demand and startup behavior as the prerequisite for a planner; do not present an autoscaling fleet as built.')
g('04.06', 'Shows whether a burst or worker failure leaves sourcing cases stuck, duplicated or incorrectly charged.', 'Plan burst and failure tests with recovery and accounting checks; distinguish application replay from a real fleet test.')

# Week 5 · Apply scheduling only where there is contention.
g('05.01', 'Finds whether memory, compute or communication is the actual constraint before you choose an optimization.', 'Plan a memory/timing profile of the candidate and explain the bottleneck it is intended to identify.')
g('05.02', 'Helps you distinguish more serving capacity from training a model on several devices.', 'Keep distributed training outside the current Saqr scope; justify extra serving replicas only through measured capacity needs.')
g('05.03', 'Offers a way to fit a model across devices if a single device cannot meet the requirement.', 'Keep model-layer splitting outside the initial build; specialist handoffs are application workflow, not pipeline parallelism.')
g('05.04', 'Lets you test one relevant policy against the same arrivals rather than copying every lab technique.', 'Select a lab comparison only after the serving baseline reveals a concrete routing or engine-selection problem.')
g('05.05', 'Can stop long tasks from dominating short or time-sensitive sourcing requests.', 'Start with a clear queue policy; compare fairness and deadline misses if contention appears, using estimated job lengths honestly.')
g('05.06', 'Could adjust serving behavior as load changes, but only if it beats a stable fixed policy.', 'Leave an adaptive serving controller for a measured need; distinguish it from Saqr’s context controller.')

# Week 6 · Learn model distribution without inventing a cluster requirement.
g('06.01', 'Explains why a distributed model can waste time even when its total device capacity looks sufficient.', 'Explain pipeline bubbles as course learning; stage-utilization work is relevant only if Saqr later distributes the model.')
g('06.02', 'May solve a model-fit or compute problem when one GPU is insufficient.', 'Defer tensor parallelism until the single-device fit/capacity test establishes a need and the communication cost is justified.')
g('06.03', 'Avoids confusing five business agents with experts inside a neural model.', 'Verify the selected model’s architecture and requirements; do not describe Saqr’s specialist roles as neural MoE.')
g('06.04', 'Helps choose compatible hardware if a distributed model is eventually necessary.', 'Keep hybrid parallelism and cluster topology outside the initial build; revisit them only with a distributed candidate.')
g('06.05', 'Tests whether a memory or speed improvement damages the quality of commercial outputs.', 'Profile first, then compare any approved precision/model revision on the same quality, memory, latency and cost measures.')

# Week 7 · Bound shared capacity and preserve accounting.
g('07.01', 'Shows which component can actually prevent overload or unfair waiting.', 'Separate application case scheduling, replica routing and engine token scheduling; assign ownership for each relevant limit.')
g('07.02', 'Provides ways to share an accelerator if Saqr later has a genuine compatible multi-tenant workload.', 'Defer GPU sharing until hardware support and a sharing/isolation need are established; do not promise strong isolation from time slicing.')
g('07.03', 'Keeps a burst of cases from creating unbounded waits and uncontrolled model dispatch.', 'Declare admission, queue, concurrency and expiry behavior, including what the buyer sees when capacity is unavailable.')
g('07.04', 'Prevents restart or cancellation from hiding charges or causing the same uncertain call to be repeated.', 'Explain what can be cancelled, what must be reconciled and how known/unknown usage survives interruption.')
g('07.05', 'Explains why a future multi-GPU job may wait despite apparently free capacity.', 'Treat gang placement as course knowledge; add cluster scheduling only if Saqr later needs several devices for one job.')

# Week 8 · Connect serving policies to the existing Saqr evaluation.
g('08.01', 'Replaces a named but unproven hosting plan with a checked model-serving combination.', 'Name the candidate model, container, interface and host, with compatibility gates and the conditional endpoint plan.')
g('08.02', 'Stops requests going to an unloaded model and protects in-flight work during shutdown.', 'Separate app health from model readiness; state startup, readiness, draining and recovery checks.')
g('08.03', 'Makes first-request wait and billable startup time visible in the deployment decision.', 'Plan cold, warm and steady-state measurements; include loading, warmup and idle time in cost estimates.')
g('08.04', 'Lets you compare a candidate safely and recover without losing new case evidence or charges.', 'Choose a practical sandbox release/rollback path, name the approval owner, and justify any extra serving capacity.')
g('08.05', 'Offers a later way to match different requests to different models if one-model evidence shows a benefit.', 'Keep one fixed runtime model initially; defer cascades and fallbacks until held-out quality and total retry costs justify them.')
g('08.06', 'Avoids a plausible cached answer reusing the wrong supplier, old terms or evidence the buyer cannot access.', 'Identify the proposed cache and its invalidation rules; avoid semantic reuse of supplier answers as the default.')
g('08.07', 'Directly tests whether better context selection produces more supported sourcing answers with acceptable time and cost.', 'Connect the approved context variants to this course topic; keep retrieval caps/configuration fixed and reranking planned in the Master.')
g('08.08', 'Makes the decision about ACC depend on useful outcomes, rather than assuming a more elaborate policy is better.', 'Describe the existing four-variant, 240-run plan as pending; compare quality, latency and full cost under fixed conditions.')
g('08.09', 'Shows whether the complete Saqr-to-endpoint path holds up when context is missing, queues grow or calls fail.', 'Define endpoint telemetry and failure tests separately from model-selection or multi-worker claims.')
g('08.10', 'May support later model specialization after suitable data and a separate evaluation are available.', 'Keep LoRA training and adapter serving in later capstone work, outside this initial production baseline.')
g('08.11', 'Could share capacity across several models if a future multi-model workload warrants loading and eviction.', 'Defer multiplexing: the initial runtime has one model, so no current loading/eviction policy is needed.')
g('08.12', 'Reduces idle endpoint hours while making the next session’s startup wait an explicit tradeoff.', 'Explain the planned manual session pause/resume, counted endpoint hours and startup test; do not imply an autoscaling fleet is built.')
g('08.13', 'Establishes a defensible capacity limit before you promise throughput or pay for extra replicas.', 'Load-test one replica, include failure headroom, and base capacity claims on measured useful work rather than lecture examples.')

# Week 9 · Keep routing layers and change authority separate.
g('09.01', 'Could reduce cost for a mixed workload if cheaper-model calls still produce acceptable sourcing outcomes.', 'Defer a model router until one-model results show a need; validate any chosen gateway rather than adopting a lecture name.')
g('09.02', 'Could balance queue delay and prefix reuse once Saqr has several inference workers.', 'Defer KV-aware worker routing until replica demand is measured; distinguish it from choosing a different model.')
g('09.03', 'Could prepare future capacity before a burst arrives, if startup delay and demand justify the expense.', 'Keep proactive pool scaling outside the initial build; establish load, readiness and cost evidence first.')
g('09.04', 'Applies the course’s controlled-change principle without adding an infrastructure agent to Saqr.', 'Name the release owner and reviewed change plan; leave resource creation and deployment changes under explicit authority.')

# Week 10 · Demonstrate reliability rather than promising it.
g('10.01', 'Gives the buyer and operator a clear definition of acceptable service and visible breaches.', 'Declare the SLI, target, observation window and breach handling; targets are not measured availability or a contractual SLA.')
g('10.02', 'Contains a failing dependency without multiplying charges or supplier messages.', 'Specify bounded waits and recovery rules, including uncertain-call reconciliation and overload behavior to test.')
g('10.03', 'Can make the target deployment reproducible and let a reviewer inspect changes before resources are created.', 'If IaC is selected, propose one small reviewed Terraform plan with state ownership; local Compose alone does not provision the cloud.')
g('10.04', 'Offers an alternative way to define infrastructure when its language/tooling better fits the team.', 'Choose one IaC approach; do not add Pulumi alongside Terraform just to cover both lecture tools.')
g('10.05', 'Shows that a configuration change or failed release can be recovered without erasing new commercial records.', 'Plan target-host drift/restore checks and identify the owner; rollback must preserve current evidence and usage.')

# Week 11 · Account for a complete useful outcome.
g('11.01', 'Shows what each model attempt actually consumed instead of treating missing usage as free.', 'State recorded charge categories, price date and reconciliation rules for known and uncertain usage.')
g('11.02', 'Tests whether the chosen endpoint schedule is economical for Saqr’s real demand.', 'Separate active, startup and idle hours; label current budget scenarios as estimates until measured.')
g('11.03', 'Reveals when extra specialist calls, repairs or retries cost more than the completed result is worth.', 'Define full cost per correct, on-time package, counting all attempts, failures and unfinished work.')
g('11.04', 'Prevents a cheaper-looking optimization from silently reducing supported answer quality or increasing waits.', 'Accept an optimization only after a matched comparison meets declared quality/time floors and lowers full cost.')
g('11.05', 'Closes the gap between per-call allowances and cloud costs that continue while the GPU is idle.', 'Name who watches endpoint hours, reconciles bills and stops spending; do not claim call budgets cap the cloud bill.')

# Week 12 · Transfer the coordination principle, not the lecture personas.
g('12.01', 'Keeps the course lesson about competing objectives while preserving Saqr’s coherent five-agent design.', 'Explain the analogy to procurement coordination; do not add DevOps, Reliability and Cost as new product agents.')
g('12.02', 'Prevents a late supplier reply or old brief from silently changing a current commercial decision.', 'Use changed requirements and delayed replies to explain version checks, rejected stale output and safe resumption.')
g('12.03', 'Stops a cheap offer from beating a mandatory qualification or authority rule.', 'Show mandatory admissibility checks before buyer-weighted preference ranking, with explicit unknown/hold outcomes.')
g('12.04', 'Allows routine work within a mandate while preserving the buyer’s control of commitments and exceptions.', 'Explain which routine exchanges may be delegated, what stops/escalates, and how an approved award/rejection is communicated.')

# Week 13 · Defend the full five-agent service.
g('13.01', 'Shows how the five specialists produce one coherent sourcing outcome instead of five disconnected chats.', 'Describe the orchestrator, saved case, handoffs and current implementation boundaries.')
g('13.02', 'Prevents supplier text or one specialist from gaining access or action authority it was never granted.', 'Map tools and permissions to roles/cases and plan denial tests, including malicious instructions in supplier material.')
g('13.03', 'Keeps recommendations tied to current, permitted evidence when requirements or supplier facts change.', 'Explain source versions, freshness checks and rule-based ACC interventions; stored memory is not automatically current proof.')
g('13.04', 'Keeps sensitive evidence, spending and commercial effects inside an explicit approved boundary.', 'Name buyer/provider/privacy responsibilities, mandate limits and redaction checks still needed for target operation.')
g('13.05', 'Tests whether autonomy improves supported outcomes without rewarding a particular sequence of agent steps.', 'State the frozen baselines, scoring and independent-review plan; keep unexecuted results and learned ACC out of present claims.')

# Week 14 · Public outline only; no invented locked assessment details.
g('14.01', 'Connects the proposal to a demonstration of useful work under ordinary load, overload and failure.', 'Plan a real-model demonstration subject to the agreed scope; label the existing zero-model-call replay correctly.')
g('14.02', 'Lets you defend why the chosen design is sufficient, what the measurements establish and what remains unproven.', 'Summarize the planned comparison, reproducibility package, exclusions and remaining release gates; do not claim results in advance.')
