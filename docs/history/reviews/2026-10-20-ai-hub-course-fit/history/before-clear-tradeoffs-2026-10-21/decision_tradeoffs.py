"""Product judgement for course decisions; expected benefits, never measured gains.

Class learning and production adoption have different tests. The two-GPU class
work is planned; specific configurations and results remain unconfirmed.
"""
TRADEOFFS = {}

def t(key, gain, cost, worth):
    assert key not in TRADEOFFS
    TRADEOFFS[key] = dict(gain=gain, cost=cost, worth=worth)

# Week 1 · Make the product useful before optimizing its infrastructure.
t('01.01', 'A buyer can delegate work and resume the same sourcing case after delays.',
  'Building the handoffs, saved state and exception handling takes more work than a chat demo.',
  'Core product work: buyers need a completed sourcing task, not isolated agent replies.')
t('01.02', 'You can explain why long quotations, token limits and attention affect answers.',
  'Learning takes time; rebuilding a transformer would compete with sourcing features.',
  'Learn the concept for model/context decisions. Use an existing model rather than building one.')
t('01.03', 'You can identify whether retrieval, queues, reading the prompt or generating the answer causes delay.',
  'Timing instrumentation takes work; an API may hide the model’s internal timings.',
  'Measure before buying GPUs or tuning an engine, so effort targets an observed bottleneck.')
t('01.04', 'Repeated role instructions may need less model computation on later calls.',
  'Cache memory and isolation need management; generating new answer tokens still takes time.',
  'Test if long prefixes repeat. Keep it only if end-to-end waiting improves without weakening data isolation.')
t('01.05', 'The class test can show whether two GPUs help model fit, concurrent cases or neither.',
  'Setup, communication and operation consume time; two GPUs do not guarantee faster answers.',
  'Useful class learning. Adopt a production configuration only after quality, waiting and full cost justify it.')
t('01.06', 'You judge Saqr by correct, timely sourcing outcomes instead of impressive token speed.',
  'Realistic cases need scoring; stricter response targets may require extra capacity.',
  'Core measurement before launch: define acceptable quality and waiting, then measure useful completions.')
t('01.07', 'You can identify which prompt, model or configuration improved or broke a result.',
  'A separate tracking platform adds setup and upkeep; versioned files may already suffice.',
  'Keep reproducible records now. Add MLflow if comparing or sharing runs becomes difficult with existing records.')

# Week 2 · Understand the serving cost, without building an engine yourself.
t('02.01', 'The class test reveals whether real quotations and concurrent requests fit GPU memory.',
  'Longer context and more simultaneous requests consume memory; API internals may stay hidden.',
  'Test before choosing a model or concurrency promise. Confirm the two GPUs’ actual specifications first.')
t('02.02', 'An engine can work on several buyers’ model requests together, improving capacity.',
  'Packing in more work can lengthen individual waits; larger batches consume more memory.',
  'Test in class under overlapping requests. Keep settings that improve completed work within acceptable waiting.')
t('02.03', 'The serving engine may fit more active requests through better management of attention memory.',
  'It cannot create unlimited memory; engine support and workload still determine capacity.',
  'Use supported engine functionality in the class test. Building your own memory allocator adds little product value.')
t('02.04', 'Stable shared instructions can be reused while current quotation evidence is supplied separately.',
  'Long documents still consume memory; reusing computation does not verify an old supplier fact.',
  'Test repeated instructions with current evidence. Do not use caching as a substitute for freshness checks.')
t('02.05', 'You know who must fix a case worker, database failure or model endpoint outage.',
  'Managed serving reduces operational work but leaves some controls and measurements with the provider.',
  'Define ownership now. Operate the model engine yourself only if control or measured economics warrants the burden.')
t('02.06', 'A larger owned serving fleet could route requests and allocate capacity more efficiently.',
  'Each added component creates deployment, compatibility, transfer and incident work.',
  'Learn the architecture. Add only the component a chosen class experiment or measured fleet problem actually needs.')
t('02.07', 'A slow or failed case can be traced to the responsible stage and its accumulated cost.',
  'Logs need storage, retention and redaction; recording full prompts can expose confidential material.',
  'Join existing safe records first. Add telemetry only when it answers an operational or cost question.')

# Week 3 · Compare settings on sourcing workloads, not headline benchmarks.
t('03.01', 'You can compare the class endpoint and API on tasks Saqr actually performs.',
  'Setup and test calls use resources; different models or missed conditions make a speed-only comparison misleading.',
  'High class value: compare matched tasks, quality, waiting and full cost before selecting production hosting.')
t('03.02', 'Better memory settings may reduce interrupted and recomputed requests under load.',
  'Too much concurrency can still exhaust memory or increase waiting; tuning adds experiments.',
  'Profile the class engine first. Tune only when memory pressure or recomputation is visible in the results.')
t('03.03', 'Short buyer interactions may remain responsive while long quotations are being processed.',
  'Favoring one request stage can worsen another; no setting optimizes every workload.',
  'Compare mixed short/long class tasks. Keep a change only if its waiting/throughput balance suits Saqr.')
t('03.04', 'Later requests with identical prefixes can avoid repeating some prompt processing.',
  'Unique prompts and answer generation gain little or nothing; cache capacity and isolation still matter.',
  'Run cache off/on on repeated sourcing prompts. Keep it for measured end-to-end improvement, not a cache-hit count.')
t('03.05', 'Existing ONNX scoring can remain local; further compilation might speed a proven bottleneck.',
  'Conversions create compatibility and maintenance work, without proving better supplier selection.',
  'Keep the working scorer. Convert the main LLM only if profiling justifies it and quality remains acceptable.')
t('03.06', 'You learn how many overlapping sourcing requests the class setup can serve acceptably.',
  'Load tests consume resources and require realistic tasks; a fast retrieval step does not establish full-case speed.',
  'Run before promising capacity. Compare normal and busy conditions, including errors and unfinished work.')

# Week 4 · Separate a sourcing coordinator from an inference fleet.
t('04.01', 'Saqr keeps case coordination while the chosen model host handles generation.',
  'Owning an inference fleet adds operating work; using a provider leaves a dependency.',
  'Keep the boundary. Add Dynamo only for a serving requirement, not because Saqr has five business agents.')
t('04.02', 'A request may reuse prompt computation already held by one of several model workers.',
  'The worker with the best cache may also be busiest, increasing its queue.',
  'A class candidate with separate replicas and repeated prompts. There is no worker choice in one split model replica.')
t('04.03', 'Separate prompt-processing and answer-generation workers may reduce interference between those stages.',
  'Moving model state and keeping separate pools busy can cost more than the delay saved.',
  'A conditional class comparison if the model fits and transfers are supported; production needs a measured net benefit.')
t('04.04', 'A selected distributed design can move attention state between model workers.',
  'Transfers add compatibility, security and failure handling; this is separate from storing supplier evidence.',
  'Use the supported transfer mechanism only when the chosen class design requires it; skip a standalone NIXL build.')
t('04.05', 'An owned fleet could add or place capacity as demand changes.',
  'Scaling controllers need operations, startup time and paid spare capacity; poor forecasts waste resources.',
  'Defer until measured demand exceeds simple capacity management. Two class GPUs alone do not justify a fleet platform.')
t('04.06', 'A buyer’s case can continue after a worker failure without blindly repeating external actions.',
  'Recovery needs careful state/accounting checks; a fallback model may produce different results.',
  'Core reliability work before live use. Test saved progress and duplicate prevention, not just process restart.')

# Week 5 · Two GPUs create choices, not an automatic need for every technique.
t('05.01', 'You learn whether compute, memory or communication limits the class setup.',
  'Profiling takes time and adds no buyer-facing feature on its own.',
  'Useful before optimizing or buying hardware: use the result to choose a model, context limit or serving layout.')
t('05.02', 'Two independent model copies could serve different buyers at the same time.',
  'Each copy needs memory and operating capacity; request routing becomes another responsibility.',
  'A class candidate if the model fits each GPU. Compare concurrent throughput; this does not make one answer inherently faster.')
t('05.03', 'Splitting model layers can make a chosen model fit across devices.',
  'Transfers and idle stages may increase response time; five business agents are not five model stages.',
  'Compare in class if a model split is justified. Prefer a simpler viable setup unless the split earns its cost.')
t('05.04', 'One controlled engine/routing comparison can reveal a useful efficiency improvement.',
  'Trying every policy consumes class time and makes it harder to explain the cause of a result.',
  'Choose one comparison with Manzoor tied to an observed bottleneck; adopt only a repeatable improvement.')
t('05.05', 'Quick buyer tasks need not wait behind long background jobs.',
  'Priority can starve research work; estimates of job duration can be wrong.',
  'Measure queue delays first. Add simple priority with aging only if it solves a visible fairness or responsiveness problem.')
t('05.06', 'A serving controller could adjust batching as demand changes.',
  'Feedback adds tuning and instability risk; it is a different controller from Saqr’s ACC.',
  'Defer until a controlled engine shows a repeatable limit that fixed policies cannot solve.')

# Week 6 · Learn model distribution while keeping the sourcing roles separate.
t('06.01', 'You can see when a selected model pipeline leaves GPUs waiting rather than doing useful work.',
  'Measuring and balancing stages adds work; an unnecessary pipeline creates its own inefficiency.',
  'Useful class analysis if pipeline serving is selected. Otherwise learn the concept without adding infrastructure.')
t('06.02', 'Splitting model calculations may make a justified model fit on the two class GPUs.',
  'GPUs must communicate and synchronize; extra devices need not improve answer quality or speed.',
  'Test supported tensor parallelism in class. Compare one GPU if feasible; production adoption needs a quality/cost case.')
t('06.03', 'You can distinguish a model’s internal experts from Saqr’s five sourcing roles.',
  'Expert distribution depends on the model and engine; MoE does not guarantee cheaper or better sourcing.',
  'Understand it when selecting the class model. Use host support; do not build expert routing around business-agent names.')
t('06.04', 'A demanding future model might use several forms of distribution together.',
  'More device/network layouts increase debugging and operations work.',
  'Defer unless the chosen model or measured demand requires it. Two available GPUs do not by themselves create that need.')
t('06.05', 'You can focus effort on the slow component and test lighter model representations safely.',
  'Profiling and labelled checks take time; lower precision can change extraction or ranking results.',
  'Measure first. Keep the change only if required condition accuracy is preserved and the resource or waiting improvement matters.')

# Week 7 · Protect buyer responsiveness and spending before sophisticated sharing.
t('07.01', 'Case queues and model-serving limits can be managed without confusing their responsibilities.',
  'Limits create waiting; application and engine queues still need joint monitoring.',
  'Keep existing leases. Add visible queue/concurrency controls when buyers share the service; map class GPU limits separately.')
t('07.02', 'Compatible GPU-sharing techniques may use otherwise idle capacity.',
  'Sharing can introduce interference or weaker isolation; hardware support varies.',
  'Defer unless you actually need shared accelerators. A class test is useful only with a clear sharing/isolation question.')
t('07.03', 'One busy buyer is less likely to consume the service or another buyer’s budget.',
  'Some work must queue or be refused, reducing apparent throughput.',
  'Worth before a multi-buyer pilot: extend existing caps into clear waiting, fair admission and overload behavior.')
t('07.04', 'Buyers can stop a case while Saqr retains progress and known or uncertain charges.',
  'Stopping the workflow may not stop computation already running at the model provider.',
  'Keep the control. Show in-flight work honestly and reconcile before retrying; do not promise instant refunds or cancellation.')
t('07.05', 'A future cluster could coordinate jobs that require several GPUs together.',
  'A gang scheduler adds a system to run when the launch workload may not need cluster placement.',
  'Skip for launch; allocate the class devices simply. Revisit only when real multi-device placement becomes a constraint.')

# Week 8 · Connect inference techniques to a useful, controlled sourcing service.
t('08.01', 'You can choose a model host that meets Saqr’s quality, privacy and operating needs.',
  'An API reduces setup work but creates provider dependence; owned hosting adds idle cost and operating responsibility.',
  'Use the class test to learn the difference. Choose production hosting from measured workload and support requirements.')
t('08.02', 'New requests can avoid an unready dependency while existing work is shut down safely.',
  'Incorrect health checks can cause unnecessary restarts or block healthy work.',
  'Add appropriate readiness and shutdown behavior to the target deployment. Kubernetes itself is an optional implementation choice.')
t('08.03', 'You can predict how long the first buyer request waits after model startup.',
  'Keeping workers warm spends idle resources; starting them on demand makes the buyer wait.',
  'Measure cold/warm class behavior. Pay for warm production capacity only when the response requirement justifies the idle cost.')
t('08.04', 'Bad releases can affect fewer buyers and have a tested recovery path.',
  'Parallel or shadow serving uses extra resources; shadow actions must never send duplicate supplier messages.',
  'Keep staged rollout/rollback. Choose the simplest method that tests compatibility and limits exposure at your current scale.')
t('08.05', 'A smaller model might handle a simple task with less generation cost.',
  'Wrong routing, extra checks and fallback calls can remove savings or lose important quotation conditions.',
  'Test one bounded task against the single-model baseline. Keep the split only if total cost falls with acceptable quality and waiting.')
t('08.06', 'Safe reuse avoids repeating already-valid work.',
  'Similar requests can differ in prices, permissions or requirements; maintaining correct invalidation takes effort.',
  'Keep existing guarded caches. Consider answer reuse only for stable, low-risk material with the required access/freshness checks.')
t('08.07', 'Retrieval can surface relevant supplier evidence that exact keywords miss and prioritize useful passages.',
  'Embeddings need builds/storage; reranking adds delay. Cutting context too far can omit mandatory conditions.',
  'Keep the working stages while evaluating them. Retain or tune each using labelled queries, condition coverage, waiting and cost.')
t('08.08', 'You can assess whether a correct sourcing outcome costs enough to support a viable service.',
  'Cheap calls can create expensive corrections; human review, infrastructure and evaluation also consume resources.',
  'Add outcome-linked costing now. Judge savings only while quality and waiting remain acceptable; the planned study is still unexecuted.')
t('08.09', 'A stuck or overloaded case becomes diagnosable before it repeatedly disappoints buyers.',
  'Instrumentation and failure tests take work; logs must avoid exposing private case text.',
  'Extend existing traces for actual blind spots, then rehearse queue, dependency and recovery failures rather than adding dashboards alone.')
t('08.10', 'Later adaptation might improve a stable sourcing task that the base model repeatedly mishandles.',
  'Permitted training labels, evaluation and adapter maintenance are substantial; training does not refresh supplier facts.',
  'Later capstone work, after errors remain despite better evidence, prompts and controls. Do not add training merely to use the technique.')
t('08.11', 'Several rarely used models might share serving capacity rather than each occupying idle memory.',
  'Loading, eviction and contention can slow buyers and complicate operation.',
  'Defer until multiple generation models are justified and measurements show meaningful idle-resource waste.')
t('08.12', 'A suitable hosted endpoint could avoid some charges while unused.',
  'Restarting creates cold-start delays; a per-call API and class GPU allocation have different charging/control models.',
  'Test only after choosing a host that supports pausing and changes the bill; keep it if idle savings justify the wait.')
t('08.13', 'You can set credible limits for simultaneous buyers and reserve capacity for disruption.',
  'Unused headroom costs resources; running near maximum capacity can create long queues.',
  'Measure class capacity at acceptable quality/waiting. Use it to plan a pilot; collection quotas alone do not measure inference capacity.')

# Week 9 · Route the right thing; model choice and worker choice are different.
t('09.01', 'Routing simple tasks to a cheaper model could reduce generation spend.',
  'Routing mistakes, fallback calls and multiple model versions add testing and maintenance.',
  'Test one task split through Model Service first. Add a routing platform only if the simpler comparison establishes a need.')
t('09.02', 'Several replicas can balance request queues while reusing cached prompt computation.',
  'Routing metadata and extra services need operation; over-favoring one cache can worsen its queue.',
  'A class candidate with separate replicas. A single model split across both GPUs provides no replica choice to route between.')
t('09.03', 'Extra capacity could arrive before a predictable burst of sourcing requests.',
  'Wrong forecasts create idle bills or capacity that arrives too late; separate serving pools add complexity.',
  'Defer until demand and startup measurements show why fixed/simple capacity is inadequate.')
t('09.04', 'Reviewed deployment and recovery scripts can reduce repetitive operations work.',
  'Autonomous infrastructure changes can cause outages, widen access or increase bills.',
  'Keep bounded scripts and approval for consequential changes. Add an operations agent only if it solves work scripts cannot.')

# Week 10 · Set measurable promises and reproducible deployment boundaries.
t('10.01', 'You can prioritize failures that stop buyers obtaining a useful result.',
  'Tighter targets need capacity/support; premature contractual guarantees create obligations you may not meet.',
  'Set a few internal pilot targets first. Offer an SLA only after repeatable operating evidence supports it.')
t('10.02', 'One failing dependency is less likely to trigger repeated calls and wider failure.',
  'Retries increase load and bills; strict timeouts or overload rejection can discard useful work.',
  'Keep bounded retries/reconciliation. Fill measured breaker or overload gaps while preserving progress and avoiding duplicate external actions.')
t('10.03', 'A reviewed, versioned deployment definition can recreate an environment.',
  'Infrastructure state, secrets and provider configuration require ongoing care.',
  'Choose one reproducible approach when hosting is chosen. Use Terraform if it improves on the platform’s simpler deployment path.')
t('10.04', 'Pulumi can express deployment changes using a programming workflow your team knows.',
  'It adds dependencies and its own state; maintaining both it and Terraform duplicates responsibility.',
  'Choose it instead of another stack if it fits the team and target host. Do not adopt two tools to cover two lectures.')
t('10.05', 'Unexpected environment changes and failed releases can be detected and recovered more safely.',
  'Restoring data can lose later updates or revive old permissions; recovery needs rehearsal.',
  'Core before live use: test target restore with current access, case versions and usage, not just a successful backup command.')

# Week 11 · Count the complete bill and the value of the result.
t('11.01', 'You can price a case using its real model, retrieval, storage and operating work.',
  'Usage/rate records need upkeep; free university quota does not establish a commercial margin.',
  'Keep full accounting now. Estimate paid operating costs separately before pricing a customer service.')
t('11.02', 'You can compare paying per API request with paying to operate serving capacity.',
  'Owned GPUs incur idle time and operations; API costs/terms depend on the provider.',
  'Use class measurements plus realistic paid costs and demand. University access alone cannot establish production break-even.')
t('11.03', 'Fewer repeated prompts and loops may reduce the cost and waiting hidden inside one case.',
  'Aggressive caps or short context can force clarification or leave the case incomplete.',
  'Keep deterministic controls and measure each stage. Reduce repetition while preserving mandatory conditions and useful completion.')
t('11.04', 'A controlled optimization may reduce resources without making the sourcing result less useful.',
  'Combining several changes hides their effects; precision, caching or routing changes can introduce different errors.',
  'Change one factor at a time; retain it only after checking conditions, buyer waits and the full correction-inclusive cost.')
t('11.05', 'Buyer/team budgets can stop runaway work and make future spending visible.',
  'Caps may stop a valuable investigation; model allowances do not cover every infrastructure bill.',
  'Extend deterministic forecasts and alerts around existing caps. Defer an extra cost agent while those controls meet the need.')

# Week 12 · Resolve competing proposals without losing buyer authority.
t('12.01', 'Operations, reliability and cost have named responsibilities rather than becoming everyone’s problem.',
  'Owners still need time and accountability; extra autonomous personas add coordination and model calls.',
  'Assign these duties to people and existing controls first. They need not become extra sourcing agents.')
t('12.02', 'A changed brief or quotation can invalidate an earlier recommendation before it is used.',
  'Stopping stale work creates recomputation, waiting and occasional buyer clarification.',
  'Keep version checks: current, supported decisions justify the delay. Reduce repeated work without accepting stale authority.')
t('12.03', 'Only eligible, authorized offers reach the comparison, with decision reasons the buyer can inspect.',
  'Missing proof can delay selection, and hard conditions may leave no eligible supplier.',
  'Keep deterministic gates. Ask for missing evidence or buyer-approved changes instead of letting ranking override a requirement.')
t('12.04', 'Routine correspondence can run without asking the buyer to approve every message.',
  'Broad authority risks commitments; narrow authority and too many exceptions can return most work to the buyer.',
  'Use clear limits and test exception frequency. Keep buyer approval for material changes and commercial commitments.')

# Week 13 · The complete product is valuable only if its action paths work.
t('13.01', 'A buyer could delegate research, supplier exchanges and comparison as one continuous case.',
  'Outlook integration, delayed replies, negotiation limits and uncertain deliveries require substantial work; live email is unfinished.',
  'Core product direction, delivered in stages. Validate quotation readiness first, then controlled correspondence and approved final notices.')
t('13.02', 'A document or wrong-case request is less likely to expose data or trigger an unauthorized action.',
  'Permission and malicious-input tests take effort; stricter controls sometimes block legitimate work.',
  'Keep enforceable role/case/tool boundaries before live integrations. Model instructions alone cannot provide that protection.')
t('13.03', 'The buyer can inspect the original evidence and revisit a recommendation when terms change.',
  'Checking freshness, permissions and interpretations adds review time and continuing storage/maintenance.',
  'Core for defensible sourcing. Reuse permitted current support; investigate or disclose gaps instead of treating stored text as proof.')
t('13.04', 'The buyer retains commercial authority while routine permitted exchanges can proceed automatically.',
  'Exceptions need reliable delivery and escalation; blanket per-message approval erodes the time-saving proposition.',
  'Finish approval, spend and final-notice controls before live use; measure how much work still returns to the buyer.')
t('13.05', 'You can see whether new agent/NLP features improve complete sourcing outcomes or introduce regressions.',
  'Permitted cases and independent human scoring take time; passing engineered tests does not prove customer demand.',
  'Add full-case evaluation before claiming improvement. Keep the simpler baseline when added complexity has no demonstrated benefit.')

# Week 14 · Demonstrate limits honestly and defend product choices.
t('14.01', 'Normal, busy and failure scenarios can reveal what blocks a credible pilot.',
  'Rehearsals use time/resources; simulated supplier replies cannot validate a live mailbox.',
  'Include the planned two-GPU class test and supported failure scenarios; confirm the locked lesson’s detailed expectations with Manzoor.')
t('14.02', 'You can explain why each selected technique belongs in Saqr and what would change the decision.',
  'Evidence and decision records need upkeep; adding tools without a reason expands scope.',
  'Record your choices here, then prepare proposal changes for approval. Keep untested benefits and pending work explicit.')
