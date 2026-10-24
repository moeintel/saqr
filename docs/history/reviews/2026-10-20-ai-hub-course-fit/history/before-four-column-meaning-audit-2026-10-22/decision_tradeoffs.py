"""Plain-language tradeoffs for Saqr's course choices.

Benefits are possible gains, not measured results. The two-GPU class test is
planned; hardware, experiment choices and results remain unconfirmed.
"""
TRADEOFFS = {}

def t(key, gain, cost, worth):
    assert key not in TRADEOFFS
    TRADEOFFS[key] = dict(gain=gain, cost=cost, worth=worth)

# Week 1 · Product foundations.
t('01.01', 'Buyers can delegate a sourcing case and resume it after delays.', 'Complete handoffs, mailbox integration and exception handling; reuse the saved case state already built.', 'Now: completing the buyer’s task is central to Saqr’s value.')
t('01.02', 'Understand how token limits and attention affect long briefs and quotations.',
  'Learning takes time; building a transformer would delay sourcing features.',
  'Now for model/context choices. Apply the knowledge through an existing model.')
t('01.03', 'Find whether retrieval, queues, prompt reading or answer generation causes delays.',
  'Timing each stage takes work; the API may hide internal model timings.',
  'Before tuning or buying hardware: optimize the stage that actually slows buyers.')
t('01.04', 'Repeated instructions may require less model computation.',
  'Caches use memory, require data isolation and cannot remove answer-generation time.',
  'Long prefixes repeat and tests show shorter overall waits with isolation preserved.')
t('01.05', 'Learn whether two GPUs help model fit, concurrent cases or neither.',
  'Setup and GPU communication take work; extra GPUs may not improve speed.',
  'Useful for class. Production use needs measured quality, waiting and full-cost benefits.')
t('01.06', 'Measure correct, timely sourcing outcomes rather than token speed alone.',
  'Realistic cases need scoring; tighter waiting targets may need more capacity.',
  'Before launch: define acceptable quality and waiting, then measure useful completions.')
t('01.07', 'Trace a changed result to its prompt, model or configuration.',
  'Keeping version records current takes work; a separate tracking service adds optional upkeep.',
  'Keep simple version records now. Add a tracking tool only when file-based comparison or sharing becomes difficult.')

# Week 2 · Serving a model.
t('02.01', 'Find whether real quotations and overlapping requests fit GPU memory.',
  'Long contexts and concurrency consume memory; API internals may be hidden.',
  'In class, after confirming GPU specifications; before choosing model size or concurrency.')
t('02.02', 'Serve several buyers’ model requests together, potentially increasing capacity.',
  'Larger batches use more memory and can lengthen individual waits.',
  'Class load tests show more completed work within acceptable buyer waiting times.')
t('02.03', 'A supported engine can fit more active requests into attention memory.',
  'Capacity still depends on memory, workload and engine support.',
  'The class engine supports it. Use its implementation; skip building an allocator.')
t('02.04', 'Reuse stable instructions while supplying current quotation evidence separately.', 'Long documents still use memory; cached computation cannot confirm supplier facts.', 'Repeated instructions produce a measured waiting benefit while current evidence and access checks remain intact.')
t('02.05', 'Know who fixes the case worker, database and model endpoint.',
  'Managed serving reduces operations work but leaves controls and measurements with the provider.',
  'Assign owners now. Self-host only when control or measured economics justify operating it.')
t('02.06', 'Route work and allocate capacity across a larger inference fleet.', 'Extra components add deployment, compatibility, transfer and incident work.', 'Multiple owned serving pools need a specific routing/transfer component. Until then, defer the fleet stack.')
t('02.07', 'Trace a slow or failed case to its stage and accumulated cost.',
  'Logs need storage, retention and redaction; full prompts can expose private material.',
  'Join existing records now; extend telemetry only for unanswered failure, waiting or cost questions.')

# Week 3 · Measure before optimizing.
t('03.01', 'Compare the class endpoint and API on Saqr’s sourcing tasks.',
  'Setup and calls consume resources; different models/tasks can make comparisons misleading.',
  'In class: compare matched tasks, quality, waiting and full cost before choosing hosting.')
t('03.02', 'Find whether GPU memory pressure interrupts requests or repeats work.', 'Tuning needs experiments; excessive concurrency can still exhaust memory or increase waiting.', 'Class profiling shows memory pressure or repeated computation is a real bottleneck.')
t('03.03', 'Keep short buyer interactions responsive while long quotations are processed.',
  'Improving one request stage can slow another.',
  'Mixed short/long class tests show a better balance of buyer waiting and throughput.')
t('03.04', 'Identical prefixes can avoid repeated prompt processing.',
  'Unique prompts and answer generation gain little; caches need memory and isolation.',
  'Cache off/on tests show shorter overall waits on repeated Saqr prompts.')
t('03.05', 'Keep local ONNX scoring; compilation could speed a measured bottleneck.',
  'Conversions add compatibility and maintenance work and do not establish better supplier selection.',
  'Keep the scorer. Convert the main LLM only for a measured benefit with acceptable quality.')
t('03.06', 'Find how many overlapping requests the class setup can serve acceptably.',
  'Realistic load tests use resources; fast retrieval alone cannot establish full-case speed.',
  'Before promising capacity: test normal/busy loads, errors and unfinished cases.')

# Week 4 · Coordinating a case versus operating an inference fleet.
t('04.01', 'Keep sourcing-case coordination separate from the host’s model generation.',
  'Self-hosting adds fleet operations; an API leaves a provider dependency.',
  'Keep this boundary now. Add Dynamo only for a demonstrated serving requirement.')
t('04.02', 'Route to a model worker that already holds reusable prompt computation.',
  'The worker with the best cache may also have the longest queue.',
  'If class GPUs host separate replicas with repeated prompts. One split replica offers no routing choice.')
t('04.03', 'Reduce interference between prompt processing and answer generation.', 'Transferring model state and maintaining separate worker pools may outweigh the benefit.', 'Supported class hardware/model and measured prompt interference justify a comparison. Production still needs a net benefit.')
t('04.04', 'Transfer attention state between model workers in a distributed serving setup.',
  'Transfers add compatibility, security and failure handling; this does not store supplier evidence.',
  'The chosen class design needs it. Use supported transfers; skip a standalone NIXL implementation.')
t('04.05', 'Adjust owned serving capacity as demand changes.',
  'Controllers need upkeep; startup delays, spare capacity and bad forecasts can waste resources.',
  'Measured demand exceeds simple capacity management. Two class GPUs alone do not justify it.')
t('04.06', 'Resume a failed case without blindly repeating external actions.',
  'Recovery needs state and charge reconciliation; a fallback model may change results.',
  'Before live use: verify saved progress and duplicate prevention, as well as restart.')

# Week 5 · Choices for two GPUs.
t('05.01', 'See whether compute, memory or GPU communication limits the class setup.',
  'Profiling takes time and adds no buyer-facing feature by itself.',
  'Before optimization or hardware purchases: use measurements to choose model, context or serving layout.')
t('05.02', 'Two model copies could serve different buyers simultaneously.',
  'Each copy needs memory and operating capacity; you must route requests between them.',
  'In class, if the model fits each GPU. Compare throughput; a single answer may remain unchanged.')
t('05.03', 'Fit a model by placing its layers across GPUs.',
  'Transfers and idle stages can increase waiting; business agents are separate from model stages.',
  'A model split is justified in class. Keep a simpler viable setup unless splitting earns its cost.')
t('05.04', 'Find whether one engine or routing change improves efficiency.',
  'Testing every policy uses class time and obscures what caused the result.',
  'In class: agree one bottleneck comparison with Manzoor. Adopt only a repeatable improvement.')
t('05.05', 'Keep quick buyer tasks from waiting behind long background jobs.',
  'Priority can starve research work; job-duration estimates can be wrong.',
  'Queue measurements show a responsiveness/fairness problem. Start with simple priority that prevents starvation.')
t('05.06', 'Adjust batching automatically as request demand changes.',
  'Feedback control adds tuning and instability risk; it serves a different purpose from Saqr’s ACC.',
  'Fixed policies repeatedly fail to handle a measured engine limit. Defer until then.')

# Week 6 · Distributing model work.
t('06.01', 'Spot idle GPUs in a selected model pipeline.',
  'Measuring and balancing stages takes work; an unnecessary pipeline creates its own inefficiency.',
  'Pipeline serving is selected for class. Otherwise study the concept without adding infrastructure.')
t('06.02', 'Fit a justified model by splitting calculations across the two class GPUs.',
  'GPU synchronization adds overhead; extra devices do not guarantee better answers or speed.',
  'Test supported tensor parallelism in class, against one GPU if feasible. Production needs quality/cost justification.')
t('06.03', 'Understand model-internal experts when choosing the class model.',
  'Expert distribution needs model/engine support; MoE does not guarantee lower costs or better sourcing.',
  'Apply the distinction now; test distribution only for a supported MoE class model. Use host support.')
t('06.04', 'Combine distribution methods for a future model that needs them.',
  'More device and network layouts increase debugging and operations work.',
  'The model or measured demand requires it. Having two GPUs is insufficient justification.')
t('06.05', 'Target the slow component and test lighter model representations.',
  'Profiling and labelled checks take time; lower precision can change extraction or ranking.',
  'Profile now. Adopt a lighter number format only when measured resource gains preserve required facts and answer quality.')

# Week 7 · Fair access and controlled spending.
t('07.01', 'Manage case queues separately from model-serving limits.',
  'Both queues create waiting and must be monitored together.',
  'Retain leases now. Add buyer queue/concurrency controls for shared use; measure class GPU limits separately.')
t('07.02', 'Use idle GPU capacity through supported sharing techniques.',
  'Sharing can cause interference or weaken isolation; hardware support varies.',
  'Shared accelerators solve a real need. A class experiment needs a specific sharing/isolation question.')
t('07.03', 'Stop one busy buyer consuming capacity or another buyer’s budget.',
  'Some work must wait or be refused, lowering apparent throughput.',
  'Before a multi-buyer pilot: turn existing caps into fair admission, visible waiting and clear overload behavior.')
t('07.04', 'Let buyers stop cases while retaining progress and known/uncertain charges.',
  'Stopping Saqr’s workflow may leave computation running at the provider.',
  'Keep it now; show in-flight work and reconcile before retrying. Cancellation/refunds may not be immediate.')
t('07.05', 'Coordinate future jobs that need several GPUs allocated together.',
  'A gang scheduler adds a system to operate for potentially unnecessary cluster placement.',
  'Real multi-device placement becomes a constraint. Use simple class-device allocation; skip it for launch.')

# Week 8 · Operating a useful sourcing service.
t('08.01', 'Choose hosting that meets Saqr’s quality, privacy and operating needs.',
  'APIs create provider dependence; owned hosting adds setup, idle GPU costs and operations.',
  'Use class results to learn. Choose production hosting from measured workload and support needs.')
t('08.02', 'Keep new requests away from unready services and shut down existing work safely.',
  'Bad health checks can restart healthy services or block useful work.',
  'Deploying to the target environment. Add readiness/shutdown controls; choose Kubernetes only if needed.')
t('08.03', 'Know how long a buyer waits after model startup.',
  'Warm workers cost money while idle; starting on demand makes buyers wait.',
  'Measure cold/warm behavior in class. Pay for warm production capacity when response requirements justify it.')
t('08.04', 'Limit how many buyers a bad release affects and recover safely.',
  'Parallel/shadow deployments use extra resources; shadow actions must never duplicate supplier messages.',
  'Now for rollout/rollback planning. Use the simplest method that checks compatibility and limits exposure.')
t('08.05', 'A smaller model could handle a simple task at lower generation cost.',
  'Routing mistakes, extra checks and fallback calls can erase savings or miss quotation conditions.',
  'A bounded test beats the single-model baseline on total cost, with acceptable quality and waiting.')
t('08.06', 'Avoid repeating work whose result is still valid.',
  'Similar requests can have different prices, rights or requirements; invalidating caches correctly takes work.',
  'Retain guarded caches. Reuse answers only for stable, low-risk material with current access/freshness checks.')
t('08.07', 'May find evidence keywords miss and put useful passages first; the local quality gain is not yet proven.', 'Vectors need builds/storage; reranking adds delay; shorter context may omit mandatory conditions.', 'Keep working stages locally. Choose/tune production retrieval only with labelled quality, condition coverage, waiting and cost evidence.')
t('08.08', 'Find whether a correct sourcing outcome can support a viable service.',
  'Cheap calls may need expensive corrections; human review, infrastructure and evaluation also cost resources.',
  'Now: connect costs to outcomes while checking quality/waiting. The planned study still needs execution.')
t('08.09', 'Diagnose stuck or overloaded cases before failures repeat.',
  'Instrumentation and failure tests take work; logs must protect private case text.',
  'Keep existing traces now; fill known visibility gaps and rehearse failures/bursts before a shared pilot.')
t('08.10', 'A later adapter could improve a stable task the base model repeatedly gets wrong.',
  'Permitted training labels, evaluation and adapter upkeep take substantial work; training cannot refresh supplier facts.',
  'Later capstone: errors persist after improving evidence, prompts and controls.')
t('08.11', 'Let several rarely used models share serving capacity.',
  'Model loading, eviction and contention can slow buyers and complicate operations.',
  'Multiple generation models are justified and measurements show substantial wasted idle resources.')
t('08.12', 'A suitable hosted endpoint could stop some charges while idle.', 'Restarting adds waiting; host billing may not fall. API/free-class access can have different controls.', 'The chosen host supports pausing, the bill actually falls, and savings justify cold-start waits.')
t('08.13', 'Set credible buyer-concurrency limits and reserve capacity for disruption.',
  'Spare capacity uses resources; running near the limit creates long queues.',
  'Planning a pilot: measure class inference capacity at acceptable quality/waiting. Collection quotas cannot establish it.')

# Week 9 · Routing and scaling.
t('09.01', 'Send simple tasks to a cheaper model, potentially reducing generation spend.',
  'Routing errors, fallback calls and extra model versions add tests and maintenance.',
  'A bounded task comparison shows value; adopt routing only after quality, waiting and total-cost checks.')
t('09.02', 'Balance replica queues while reusing cached prompt computation.',
  'Routing services/metadata need upkeep; favoring a cache too strongly can increase its queue.',
  'If class GPUs host separate replicas. A single model split across both GPUs offers no replica choice.')
t('09.03', 'Have capacity ready before a predictable surge in sourcing requests.',
  'Bad forecasts cause idle bills or late capacity; separate serving pools add complexity.',
  'Measured demand and startup times show fixed/simple capacity cannot meet the need.')
t('09.04', 'Reduce repeated deployment and recovery work with reviewed scripts.', 'Write, rehearse and maintain reviewed scripts; an extra autonomous operator would add outage, permission and billing risks.', 'Finish reviewed deployment/recovery scripts now. Defer an operations agent unless repeated manual work justifies one.')

# Week 10 · Reliable deployment.
t('10.01', 'Focus reliability work on failures that prevent useful buyer outcomes.',
  'Tighter targets require capacity/support; contractual guarantees create obligations.',
  'Set internal pilot targets now. Offer an SLA only when repeatable operating evidence supports it.')
t('10.02', 'Prevent one failed dependency causing repeated calls and wider failure.',
  'Retries add load/bills; harsh timeouts or overload rejection may discard useful work.',
  'Keep bounded retries/reconciliation. Fill measured breaker/overload gaps while preserving progress and preventing duplicate external actions.')
t('10.03', 'Recreate an environment from a reviewed, versioned deployment definition.',
  'Infrastructure state, secrets and provider configuration need ongoing care.',
  'Keep deployment reproducible now. Use Terraform only when the selected host needs more than its simpler deployment method.')
t('10.04', 'Describe deployments in a programming workflow your team knows.', 'Pulumi adds dependencies/state; maintaining Terraform too duplicates ownership and upkeep.', 'Class: compare one example. Production: adopt only for better team/host fit and maintain one deployment approach.')
t('10.05', 'Detect unexpected environment changes and recover failed releases/data.',
  'Restores may lose later updates or revive old permissions; rehearsal is essential.',
  'Before live use: test restore in the target environment with current access, case versions and usage.')

# Week 11 · Cost and product value.
t('11.01', 'Price a case using model, retrieval, storage and operating costs.',
  'Rates and usage records need upkeep; free university quota can hide commercial costs.',
  'Now for accounting. Include realistic paid operations before setting customer prices or claiming margin.')
t('11.02', 'Compare API charges with the full cost of operating GPU capacity.',
  'Owned GPUs incur idle/operations costs; API prices and terms depend on the provider.',
  'After class measurements: compare realistic paid costs at expected demand. University access alone cannot establish break-even.')
t('11.03', 'Reduce repeated prompts/loops and their hidden case cost and waiting.',
  'Tight caps or short context may trigger clarification or leave cases incomplete.',
  'Stage measurements reveal repetition you can remove while retaining mandatory conditions and useful completion.')
t('11.04', 'Use fewer resources while retaining useful sourcing results.',
  'Changing several things hides causes; precision, caching and routing each introduce different errors.',
  'One-factor tests preserve conditions and show a useful balance of buyer waiting and full cost, including corrections.')
t('11.05', 'Stop work at case limits and show buyers/teams their expected case costs.', 'Caps can halt useful research; they do not cap the entire cloud bill.', 'Before shared use: add deterministic forecasts/alerts around existing caps. A separate LLM cost agent stays deferred.')

# Week 12 · Decisions and buyer authority.
t('12.01', 'Give operations, reliability and cost clear owners.',
  'Owners need time/accountability; extra autonomous personas add coordination and model calls.',
  'Now: assign people and existing controls. These duties do not require extra sourcing agents.')
t('12.02', 'Invalidate an old recommendation when the brief or quotation changes.',
  'Stopping stale work requires recomputation, extra waiting and sometimes buyer clarification.',
  'Now: current, supported decisions justify the delay. Reduce repeated work while keeping version checks.')
t('12.03', 'Compare only eligible, authorized offers, with reasons buyers can inspect.',
  'Missing proof delays selection; strict conditions may leave no eligible supplier.',
  'Now: retain deterministic gates. Resolve missing evidence or obtain buyer-approved changes before ranking can proceed.')
t('12.04', 'Routine correspondence could proceed without approval for every message.',
  'Broad authority risks commitments; narrow limits or frequent exceptions return work to the buyer.',
  'Clear limits and exception tests show useful delegation. Material changes and commercial commitments retain buyer approval.')

# Week 13 · The complete buyer journey.
t('13.01', 'Delegate research, supplier exchanges and offer comparison through one continuous case.',
  'Outlook, delayed replies, negotiation limits and uncertain sends need substantial work; live email is unfinished.',
  'Core direction, delivered in stages: quotation readiness, controlled correspondence, then approved final notices.')
t('13.02', 'Reduce data exposure and unauthorized actions from hostile documents or wrong-case requests.',
  'Permission/malicious-input tests take work; stricter controls may block legitimate requests.',
  'Before live integrations: enforce role, case and tool boundaries in code; prompts alone are insufficient.')
t('13.03', 'Inspect original evidence and revisit recommendations when supplier terms change.', 'Fresh reviews and retention cost time/storage; model review can still miss errors.', 'Keep the implemented review. Use a fresh case to check it; independent quality evidence is still needed.')
t('13.04', 'With live integration, routine exchanges could run while the buyer retains commercial authority.',
  'Exceptions need reliable escalation; blanket approval of every message removes much of the time saving.',
  'Before live use: complete approval, spend and final-notice controls; measure how much work returns to the buyer.')
t('13.05', 'Find whether agent/NLP changes improve complete sourcing outcomes or introduce regressions.',
  'Permitted cases and independent human scoring take time; engineered tests cannot establish customer demand.',
  'Before claiming improvement: run full-case evaluation. Keep the simpler baseline if complexity shows no benefit.')

# Week 14 · Demonstration and product choices.
t('14.01', 'Find pilot blockers through normal, busy and failure scenarios.',
  'Rehearsals use resources; simulated replies cannot validate a live mailbox.',
  'Preparing the class demonstration: include the planned two-GPU test and supported failures; confirm locked-lesson expectations with Manzoor.')
t('14.02', 'Explain each selected technique’s product value and what could change your decision.',
  'Evidence/decision records need upkeep; unjustified tools expand scope.',
  'Now: record choices, then seek approval for proposal edits. Keep untested gains and pending work explicit.')
