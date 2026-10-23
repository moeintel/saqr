"""Product choices for the existing course map, not an approved Saqr roadmap.

Value statements are expected benefits, never measured results. The final gate
states how to justify keeping an addition. Existing safety controls remain required;
optional optimization must earn its added complexity. No saved choice is changed.
"""
VALUE = {}

def p(key, reason, scope, leave_out, value, burden, gate):
    assert key not in VALUE
    VALUE[key] = dict(reason=reason, scope=scope, leave_out=leave_out,
                      value=value, burden=burden, gate=gate)

# Week 1 · Finish the buyer task before adding serving machinery.
p('01.01', 'Core product: buyers need a completed sourcing task, not isolated answers.',
  'Keep saved cases; finish supplier exchanges, handoffs and buyer-approved outcomes.',
  'A second coordinator or a separate system for each agent.',
  'Less buyer chasing and restarting work after supplier delays.',
  'Email, delayed replies and exceptions are substantial integration work.',
  'A permitted pilot completes the journey with acceptable buyer effort and controlled commitments.')
p('01.02', 'Use this knowledge to protect brief and quotation accuracy.',
  'Keep existing models; check long documents retain required facts.',
  'Building a new language model.',
  'Buyers can trust that an important condition was not silently dropped.',
  'Document-size checks and human-reviewed examples need upkeep.',
  'Required facts survive realistic documents, or missing information is clearly flagged.')
p('01.03', 'Measure the cause of buyer waiting before buying a speed fix.',
  'Separate queue, search and model-call time in existing records.',
  'New hardware or serving software without a measured delay.',
  'Spend development effort on the delay buyers actually experience.',
  'Timing records take work; some provider details stay unavailable.',
  'A measured slow stage has a practical fix; faster internals alone are insufficient.')
p('01.04', 'Class test only; repeated instructions may offer a cheap speed improvement.',
  'Compare reuse off/on using the selected server’s existing feature.',
  'A custom cache or a production commitment before results.',
  'Potentially shorter waits or lower processing cost on repeated inputs.',
  'Extra memory and strict separation of buyers’ information.',
  'Adopt only if total waiting or paid cost improves without stale facts or cross-buyer reuse.')
p('01.05', 'Use the two-GPU class work to decide, not assume, Saqr’s hosting needs.',
  'Test feasible model layouts with Manzoor; compare fit, useful capacity and cost.',
  'Buying or operating a production GPU fleet by default.',
  'Avoid a hosting choice that cannot handle real cases economically.',
  'Setup, device communication and later operating responsibility.',
  'Production adoption needs a clear quality, capacity, privacy or cost advantage over the simpler host.')
p('01.06', 'Core measurement: count useful completed sourcing work.',
  'Score correctness, completion, waiting and buyer interventions together.',
  'Calling token speed or answer count product success.',
  'See whether buyers get usable outcomes within an acceptable wait.',
  'Realistic cases and independent checking take time.',
  'The measure exposes failed and unfinished work and supports a buyer-relevant improvement.')
p('01.07', 'Keep reproducibility; a separate tracking platform is optional.',
  'Keep versioned inputs, settings and results linked to each comparison.',
  'A new tracking server while simple records meet the need.',
  'Find and reverse changes that damage sourcing results.',
  'Record upkeep; a platform adds hosting and maintenance.',
  'Add the platform only when comparing or sharing existing records becomes a recurring problem.')

# Week 2 · Evaluate server features without rebuilding them.
p('02.01', 'Class test: establish whether realistic Saqr documents fit.',
  'Measure memory with long quotations and overlapping requests.',
  'A larger model or GPU purchase before checking the actual workload.',
  'Avoid failures when a buyer uploads a long or complex quotation.',
  'Longer documents and more simultaneous users need more memory.',
  'Choose a setup that fits required documents at acceptable quality, waits and paid cost.')
p('02.02', 'Class test: more buyers per device is useful only if waits remain acceptable.',
  'Compare the server’s existing request-grouping settings.',
  'Writing a new scheduler or maximizing throughput regardless of buyer waits.',
  'Potentially support more simultaneous buyers without equivalent hosting growth.',
  'Sharing capacity can slow individual cases and complicate tuning.',
  'Keep a setting only when useful completions improve without unacceptable individual waiting or errors.')
p('02.03', 'Use a server feature if helpful; Saqr should not build memory management.',
  'Check support and measure the selected server’s memory capacity in class.',
  'A custom memory allocator or a new buyer-facing feature.',
  'Potentially fit more real quotation work into the same device.',
  'Benefit depends on the selected server, model and workload.',
  'Prefer it when measured workload fit improves without unacceptable waits, errors or operating burden.')
p('02.04', 'Test reuse while keeping changing supplier facts current.',
  'Use the shared reuse comparison with long quotes and changed requirements.',
  'Reusing old prices, terms, permissions or approvals.',
  'Potentially reduce repeated processing without misleading the buyer.',
  'Memory and invalidation checks; long inputs still cost resources.',
  'Use only when total waits or paid cost improve and changed facts always reach the model.')
p('02.05', 'Core operating decision: someone must own every failure boundary.',
  'Name who operates the app, data, workers and model endpoint.',
  'An owned model fleet merely to demonstrate the distinction.',
  'A stuck sourcing case has a clear recovery owner.',
  'Self-hosting adds duties; a provider limits control and visibility.',
  'Before a shared pilot, each critical outage has an owner and a rehearsed recovery path.')
p('02.06', 'Do not add the large serving stack to the initial product.',
  'Keep the existing case coordinator and simple model connection.',
  'Extra model pools, memory-transfer services and automatic fleet planning.',
  'Could coordinate several serving groups when buyer demand outgrows a simple model service.',
  'More services, memory transfers and fleet controls to install, operate and repair.',
  'Reconsider only when several serving groups have a measured problem the simpler setup cannot solve.')
p('02.07', 'Keep records; make them useful for operating a buyer’s case.',
  'Join existing waits, failures, retries and charges into one case timeline.',
  'A dashboard stack that duplicates records without helping diagnosis.',
  'Explain stuck work and unexpected charges without asking buyers to restart.',
  'Storage, useful alerts and protection of private text.',
  'An operator can identify a case’s failed stage and next safe action from the records.')

# Week 3 · One shared comparison, not separate product systems.
p('03.01', 'Use class evidence to choose hosting without vendor assumptions.',
  'Compare class and online setups on matched sourcing tasks.',
  'Declaring a winner from different tasks or ignoring model differences.',
  'Choose a host that delivers usable answers at a sustainable cost.',
  'Fair tasks, answer scoring and full-cost assumptions take work.',
  'A choice has a defensible advantage; unresolved differences remain explicit.')
p('03.02', 'Class diagnostic: check whether memory pressure is causing real failures.',
  'Reuse the memory test; vary one supported setting at a time.',
  'A separate Saqr memory controller.',
  'Find limits before buyers encounter repeated failed or stalled requests.',
  'Test time and supported server measurements are needed.',
  'Use results to set safe document/concurrency limits or justify a specific server change.')
p('03.03', 'Test whether long quotations can coexist with quick buyer interactions.',
  'Compare supported settings using mixed short and long requests.',
  'A custom scheduler or optimizing short requests while starving long cases.',
  'Keep the workspace responsive while lengthy research continues.',
  'Helping short requests may delay long ones.',
  'Adopt only when buyer waits improve overall and lengthy cases still receive acceptable service.')
p('03.04', 'Reuse the same caching experiment; this is not another product feature.',
  'Test automatic reuse of identical instructions with current evidence kept separate.',
  'A second cache experiment or treating cached text as verified facts.',
  'Potentially reduce waiting or paid processing for repeated agent instructions.',
  'Memory, isolation and little benefit when inputs differ.',
  'Adopt only if the shared test shows enough end-to-end benefit to justify upkeep.')
p('03.05', 'Keep the working local scorer; other compilation tools must earn their place.',
  'Maintain scorer checks; investigate conversion only for a measured bottleneck.',
  'Converting the main model simply because the course covers a tool.',
  'Retain local evidence scoring without unnecessary model-hosting changes.',
  'Compatibility checks, model files and extra runtime maintenance.',
  'Any new conversion must improve the identified delay or cost while preserving required answer quality.')
p('03.06', 'Class test: measure the waiting buyers would actually experience.',
  'Use one shared workload with varied document sizes and concurrent requests.',
  'A separate benchmarking platform or claims from one fast request.',
  'Set credible capacity and waiting expectations for buyers.',
  'Load generation, answer checking and failed-run accounting.',
  'Results identify a usable capacity limit, including failures and unavailable measurements.')

# Week 4 · Keep deployment simpler than the buyer problem.
p('04.01', 'Keep a clean boundary; do not adopt a fleet platform by association.',
  'Retain the replaceable model connection and document operating responsibilities.',
  'A large serving framework without measured need.',
  'Change or repair model hosting without rebuilding the sourcing workflow.',
  'The boundary still needs version checks and recovery ownership.',
  'A model outage or replacement preserves case history and has a clear operator action.')
p('04.02', 'Defer smarter routing until multiple model copies need it.',
  'Use simple distribution if class tests select separate copies.',
  'A cache-aware router for the current single generation route.',
  'Could shorten waits or repeated processing when several copies serve similar buyer requests.',
  'Routing state and cache tracking; a reusable input can still sit behind a long queue.',
  'Reconsider when repeat inputs and queue measurements show worthwhile improvement over simple routing.')
p('04.03', 'Defer splitting reading and answer-writing into separate serving groups.',
  'Start with the simpler supported model setup.',
  'Separate pools and memory transfers before a measured interference problem.',
  'Could stop long quotation inputs delaying other buyers’ answers.',
  'Separate serving groups, transferred memory, idle capacity and more failure handling.',
  'Reconsider only if a fair test shows gains after transfers, idle resources and operating work.')
p('04.04', 'Do not add model-memory transfers unless a selected setup needs them.',
  'Keep supplier evidence storage separate from temporary model memory.',
  'A new transfer layer for ordinary saved case evidence.',
  'Could enable a justified split-model design to share temporary processing work.',
  'Transfer software, device compatibility, privacy boundaries and additional failure handling.',
  'Add only as a necessary part of an already justified design with tested failures and privacy.')
p('04.05', 'Defer automatic fleet management; establish real demand first.',
  'Keep fixed limits and simple capacity management.',
  'An automatic placement/scaling platform for two class GPUs.',
  'Could add capacity for busy periods and release unnecessary owned resources.',
  'More controllers, startup delays and costly errors in demand or placement decisions.',
  'Add automation only when repeated demand exceeds simple management and measured savings exceed its burden.')
p('04.06', 'Core reliability: supplier delays and service failures must not lose a case.',
  'Keep saved progress; rehearse endpoint failures, restarts and uncertain work.',
  'Claiming model-fleet failover from application recovery tests.',
  'Buyers can continue interrupted work without repeated external actions.',
  'Recovery and charge reconciliation add states to maintain.',
  'Target rehearsals preserve progress and explain whether work resumed, stopped or remains uncertain.')

# Week 5 · Capacity techniques remain subordinate to useful work.
p('05.01', 'Learn the hardware constraints to avoid buying the wrong capacity.',
  'Record the class GPUs, model fit and device connection limits.',
  'Treating hardware inspection as a new buyer feature.',
  'Choose feasible tests and avoid an unsuitable hosting purchase.',
  'Preparation time without an immediate sourcing capability.',
  'The measurements eliminate infeasible choices or explain a relevant quality/capacity/cost tradeoff.')
p('05.02', 'Class test: two copies may serve more buyers, not speed one answer.',
  'Compare one copy with two only if the model fits each GPU.',
  'Distributed training or production replication by default.',
  'Potentially grow simultaneous buyer capacity using the same model.',
  'Two model copies consume memory and need request distribution.',
  'Adopt replicas only when extra useful completions justify the paid resources and operating work.')
p('05.03', 'Defer splitting one model into successive stages.',
  'Use a simpler feasible serving layout first.',
  'A staged split solely to use both GPUs.',
  'Could fit a model whose required quality is unavailable in a simpler layout.',
  'Transfers and idle stages can slow answers and complicate recovery.',
  'Reconsider only if required model quality needs the split or measured overall benefit justifies it.')
p('05.04', 'Use the class lab to answer one product-serving question.',
  'Compare one supported engine setting or policy on the shared workload.',
  'Installing every engine or changing several settings together.',
  'Find a specific way to serve cases more reliably or economically.',
  'Setup and comparison time can displace buyer-feature work.',
  'Keep a change only if a fair comparison shows useful quality, waiting or cost improvement.')
p('05.05', 'Keep queues; add priority only if actual buyer waiting needs it.',
  'Measure short/long job waits and test simple fairness rules.',
  'A new scheduler before identifying a real waiting problem.',
  'Quick buyer actions can remain usable during long research.',
  'Priority rules can leave longer cases waiting indefinitely.',
  'Change policy only when waiting improves without unacceptable delays for other buyers.')
p('05.06', 'Defer automatic adjustment of model request grouping.',
  'Choose simple fixed settings from measured workloads.',
  'A new feedback controller or repurposing the case-context controller.',
  'Could maintain acceptable buyer waits as request sizes and demand change.',
  'Tuning and monitoring another controller; unstable changes can worsen service.',
  'Reconsider when repeated target misses persist and a controlled comparison beats fixed settings.')

# Week 6 · Optimize an observed problem, not a theoretical model layout.
p('06.01', 'No product addition unless a staged model has already been justified.',
  'Measure idle stages only within that selected class layout.',
  'Creating a model pipeline just to study its idle time.',
  'Could reduce waiting caused by an unavoidable model split.',
  'Extra measurements and balancing work for a specialized setup.',
  'Use only when a necessary pipeline has measured idle time that can be reduced economically.')
p('06.02', 'Class test: splitting one layer may solve model fit, not guarantee speed.',
  'Test a supported two-GPU split for a real model-memory question.',
  'Production multi-GPU serving merely because the experiment runs.',
  'Could enable a model quality level that a simpler setup cannot fit.',
  'Repeated device communication and more operating complexity.',
  'Adopt only if required quality or useful capacity outweighs communication, paid cost and maintenance.')
p('06.03', 'Learn the distinction; defer distributing a model’s internal experts.',
  'Use the chosen model through its existing connection.',
  'Equating five sourcing agents with five internal model experts.',
  'Could run a justified expert-based model more effectively across suitable devices.',
  'Expert transfers, supported hardware and specialized serving operations.',
  'Reconsider only for a justified model and supported layout with a measured product advantage.')
p('06.04', 'Defer combining multiple model-splitting techniques.',
  'Start with the simplest layout that fits the required workload.',
  'Complex device combinations ahead of a proven fit or capacity need.',
  'Could fit a necessary model or workload that simpler layouts cannot support.',
  'More settings, device communication and difficult failure diagnosis.',
  'Add complexity only when simpler choices cannot meet justified quality/capacity needs at acceptable cost.')
p('06.05', 'Keep measurement and correctness checks; lighter number formats are conditional.',
  'Locate the slow stage before trying one supported lighter format.',
  'Shrinking model numbers without checking extracted facts and rankings.',
  'Target real delays or resource costs without damaging buying decisions.',
  'Profiling takes time; numerical changes can alter answers.',
  'Keep a lighter format only when measured savings preserve mandatory facts and acceptable sourcing quality.')

# Week 7 · Buyer control matters before sophisticated scheduling.
p('07.01', 'Use scheduling knowledge to explain where buyer work is waiting.',
  'Keep existing workers; show queue stage, limit and operator action.',
  'A cluster scheduler without an owned fleet.',
  'Buyers and operators can distinguish waiting from stuck work.',
  'Connecting several queues into a clear status view.',
  'The view supports an accurate next action and exposes the actual capacity bottleneck.')
p('07.02', 'Defer GPU sharing until real competing workloads need it.',
  'Use simple, separate capacity for the selected workload.',
  'Assuming shared GPU time provides strong buyer isolation.',
  'Could reduce paid idle capacity by sharing a device across useful workloads.',
  'Workload interference, compatibility checks and proving sufficient separation.',
  'Share only when measured utilization gains justify contention and the required isolation is demonstrated.')
p('07.03', 'Core shared-product control: one buyer must not consume everyone’s capacity.',
  'Keep case limits; finish buyer/team quotas and clear waiting or refusal.',
  'Complex priority tiers before demand requires them.',
  'Fairer service and understandable limits during busy periods.',
  'Some legitimate work must wait or be refused.',
  'Concurrent tests enforce buyer budgets and explain overload without hidden cross-buyer effects.')
p('07.04', 'Core buyer control: stop new work and explain what cannot be undone.',
  'Keep cancellation and charge records; expose running or uncertain actions.',
  'A promise that stopping Saqr instantly cancels provider work or charges.',
  'Buyers can limit further activity without losing progress or audit history.',
  'Remote work may continue; uncertain actions need reconciliation.',
  'Stopping prevents new dispatch and retry decisions retain known or uncertain charges/actions.')
p('07.05', 'Defer special multi-device placement tools.',
  'Allocate the class hardware simply for the selected experiments.',
  'Another scheduling service without competing multi-device jobs.',
  'Could start competing multi-device jobs sooner and reduce unusable scattered capacity.',
  'Another scheduler, hardware constraints and fairness rules to operate.',
  'Reconsider only when real placement conflicts persist and the tool improves useful capacity enough.')

# Week 8 · Product hosting and evidence use must be justified together.
p('08.01', 'Core decision: choose hosting for Saqr’s workload and operating capacity.',
  'Use class and online results to choose one initial supported arrangement.',
  'Several production hosting stacks before one has been validated.',
  'Buyers get an affordable, supportable service with clear data boundaries.',
  'Provider dependency versus owning deployment, capacity and recovery duties.',
  'The choice meets required quality, waiting and privacy at a credible full paid cost.')
p('08.02', 'Core deployment protection: do not accept work the service cannot support.',
  'Extend existing health checks to readiness and safe shutdown.',
  'A new monitoring platform merely to implement these checks.',
  'Fewer abandoned cases during startup, outages and updates.',
  'Bad checks can reject usable capacity or restart it unnecessarily.',
  'Target startup/outage/shutdown tests preserve cases, access boundaries and usage records.')
p('08.03', 'Class test: decide whether faster first responses justify idle spending.',
  'Compare cold and ready-state waits with explicit paid-cost assumptions.',
  'Always-ready production GPUs without a buyer response-time need.',
  'Potentially avoid a frustrating wait when a buyer starts work.',
  'Keeping capacity ready costs resources even with no buyers.',
  'Pay for warmth only when the buyer impact of the saved wait justifies idle cost.')
p('08.04', 'Core release protection; choose one simple safe update method.',
  'Rehearse limited release and rollback using existing versions and controls.',
  'Every deployment strategy; test copies sending real supplier messages.',
  'A bad update need not interrupt all buyers or corrupt active cases.',
  'Temporary duplicate resources and careful data/version handling.',
  'A failed release can be contained and recovered without lost cases or repeated messages.')
p('08.05', 'Defer choosing different generation models for different tasks.',
  'Establish one model’s quality and full-case cost first.',
  'A classifier, cascade or fallback-model chain before measured need.',
  'Potential future savings on simpler tasks.',
  'Wrong choices, extra attempts and maintaining multiple model behaviors.',
  'Add only if task-level tests beat the single-model baseline on total cost with acceptable quality and waits.')
p('08.06', 'Keep valid evidence reuse; whole-answer reuse needs a stronger case.',
  'Keep permission/version checks; consider stable low-risk answers only.',
  'Reusing supplier prices, availability or approvals from similar-looking requests.',
  'Avoid repeat work without giving buyers outdated or unauthorized facts.',
  'Invalidation rules, false matches and additional privacy checks.',
  'New answer reuse must save meaningful work while passing changed-fact and access-revocation tests.')
p('08.07', 'Keep working search; judge extra retrieval complexity by sourcing usefulness.',
  'Evaluate existing search and ranking on human-checked queries and must-have conditions.',
  'More ranking stages or smaller context without evidence of benefit.',
  'Potentially find and prioritize evidence needed for a defensible shortlist.',
  'Model files, storage, builds and added ranking delay.',
  'Keep added stages only if useful evidence/condition coverage justifies full cost and waits versus simpler search.')
p('08.08', 'Core business test: useful sourcing must be affordable to deliver.',
  'Use the planned study to compare quality, buyer work, waiting and full cost.',
  'Calling a cheap model request a profitable sourcing service.',
  'Find whether Saqr can deliver worthwhile outcomes at a sustainable cost.',
  'Permitted cases, scoring, human review and complete cost accounting.',
  'Results support a viable service choice; failed or unfinished cases stay in the comparison.')
p('08.09', 'Keep traces and test failures that would interrupt a buyer’s case.',
  'Retest the latest repairs when authorized; rehearse target failures and busy periods.',
  'A large dashboard project or claiming offline repairs passed a real case.',
  'Identify and recover recurring failures before buyers repeatedly encounter them.',
  'Instrumentation, rehearsals and protecting private case text.',
  'Operators can explain and safely recover failures; new monitoring helps a specific operating decision.')
p('08.10', 'Defer training until the existing model repeatedly fails a stable task.',
  'Improve evidence, instructions and controls first; keep training for later capstone work.',
  'Training to memorize current supplier facts or compensate for missing evidence.',
  'Could later improve persistent quotation or requirement-understanding errors.',
  'Training data, independent tests and maintaining model add-ons.',
  'Add only if held-out task improvements beat simpler fixes and justify ongoing quality/maintenance costs.')
p('08.11', 'Defer swapping generation models in and out of memory.',
  'Keep one generation model and existing separate search models.',
  'A dynamic model loader without several justified generation models.',
  'Could later reduce idle memory for rarely used models.',
  'Loading waits, competing requests and more failure handling.',
  'Reconsider only when several necessary models create measured waste and swapping improves the overall service.')
p('08.12', 'Defer idle-capacity controls until the production host and demand are known.',
  'Compare pause/resume only if the selected host supports useful billing controls.',
  'A claimed saving based on free class access or unavailable host features.',
  'Potentially avoid paying for capacity while buyers are absent.',
  'Longer first waits and possible restart or state-recovery problems.',
  'Adopt only if actual paid savings outweigh buyer waiting and recovery burden.')
p('08.13', 'Core launch decision: set a capacity Saqr can actually support.',
  'Use measured completion and waits to set pilot limits and spare capacity.',
  'Maximum device utilization as the sole business objective.',
  'Buyers receive credible waits through ordinary bursts and small failures.',
  'Spare resources cost money; low limits may turn away demand.',
  'The chosen capacity meets declared service needs at a credible paid cost, including busy periods.')

# Week 9 · Extra automation must beat the simple baseline.
p('09.01', 'Defer a generation-model router until one model’s limits are understood.',
  'Keep the replaceable model interface and one validated generation route.',
  'Another routing service or automatically choosing models without task evidence.',
  'Potential later savings or quality improvements on specific task types.',
  'Wrong routing, extra attempts and more models to test and maintain.',
  'Adopt only when full-case results beat one model after routing mistakes, waits and total cost.')
p('09.02', 'Defer smarter selection among copies of the same model.',
  'Use simple distribution in any selected class replica comparison.',
  'Cache-aware routing before multiple copies and a measured queue problem exist.',
  'Could later avoid repeated model work across busy copies.',
  'Extra routing state and the risk of choosing a slow queue.',
  'Add only if observed waits/cost improve enough over simple distribution to justify upkeep.')
p('09.03', 'Defer demand prediction and automatic scaling.',
  'Measure demand and startup time; use simple limits and capacity rules.',
  'Separate serving pools or a predictive capacity controller at launch.',
  'Could later reduce queues during recurring buyer surges.',
  'Forecast errors cause idle bills or capacity arriving too late.',
  'Add only for recurring demand a simpler setup cannot serve economically, with tested forecast failures.')
p('09.04', 'Keep deployment automation; an extra AI operator is not needed now.',
  'Finish reviewed scripts for deployment, backup and recovery.',
  'An autonomous operations agent changing infrastructure or bills.',
  'Less repetitive operating work and more consistent case recovery.',
  'Scripts need maintenance and rehearsals; privileged automation raises outage risk.',
  'Automated steps are repeatable, approved and safer or less laborious than the current manual work.')

# Week 10 · Reliability promises need a viable operating model.
p('10.01', 'Core service management: choose promises the product can support.',
  'Set pilot measures and internal targets before customer guarantees.',
  'A contractual service promise unsupported by repeated results.',
  'Prioritize the failures and delays buyers care about.',
  'Tighter targets can require spare capacity, support and higher prices.',
  'Targets reflect buyer needs and paid operating capacity; misses drive a specific improvement.')
p('10.02', 'Keep failure limits; add protection only where a real gap remains.',
  'Test current timeouts/retries; finish overload or stop rules where missing.',
  'Another reliability framework duplicating working controls.',
  'One broken dependency is less likely to stall every buyer.',
  'Strict limits can reject useful work; retries can add cost and load.',
  'Failure tests show bounded work and preserved progress without blind repeat charges or actions.')
p('10.03', 'Keep reproducible deployment; Terraform itself is a conditional tool choice.',
  'Prove one reviewed target setup and restore process.',
  'An infrastructure tool the chosen host does not need.',
  'Recover or recreate the service without relying on one person’s memory.',
  'Setup files, secrets, saved state and tool maintenance.',
  'Add the tool only if it improves repeatability or recovery beyond the host’s simpler method.')
p('10.04', 'Do not add a second infrastructure tool.',
  'Keep one supported approach; compare alternatives only if team or host needs change.',
  'Parallel Terraform and Pulumi stacks for the same environment.',
  'Could make deployment easier for a team already comfortable with its programming approach.',
  'Migration, another tool’s saved state and a different operating skill set.',
  'Switch only if a concrete usability or operating gain exceeds migration and maintenance cost.')
p('10.05', 'Core recovery protection: restoring service must not restore obsolete authority.',
  'Rehearse setup drift, changed permissions and work completed after backup.',
  'Blindly restoring an old database or access configuration.',
  'Keep newer buyer work and revoked permissions safe during recovery.',
  'Restore checks and reconciling later actions require care.',
  'Recovery preserves current access and accounts for newer work and charges before reopening service.')

# Week 11 · Measure the complete unit of customer value.
p('11.01', 'Core pricing input: know the cost of a completed sourcing case.',
  'Join model, search, storage, hosting and operating-cost records.',
  'Margin claims from token prices or free university quota alone.',
  'Price Saqr using what it really costs to serve a buyer.',
  'Some costs remain estimated or unknown and prices need updating.',
  'Known and uncertain costs are visible per case; pricing assumptions withstand realistic paid usage.')
p('11.02', 'Use the class measurements to inform a business hosting decision.',
  'Compare paid online-service and GPU costs at explicit demand and idle-time assumptions.',
  'Treating university GPU access as a commercial cost advantage.',
  'Choose hosting that can support Saqr’s expected usage and price.',
  'Demand is uncertain; owned hosting includes operating and idle costs.',
  'Choose owned capacity only when realistic demand, quality and full costs justify its operating burden.')
p('11.03', 'Keep five roles; remove repeated work only where it is demonstrably wasteful.',
  'Inspect per-role calls and loops before trimming instructions or evidence.',
  'Cutting agents or context purely to reduce token totals.',
  'Potentially lower case cost and waiting without weaker supplier decisions.',
  'Over-tight limits can create more questions, errors or incomplete cases.',
  'A change reduces total work/cost while preserving required facts and supported completion.')
p('11.04', 'Class test: each proposed speed or cost saving must survive the quality check.',
  'Change one setting in the shared workload and include worse outcomes.',
  'Combining several optimizations and attributing gains to a favorite tool.',
  'Choose improvements buyers benefit from rather than cheaper wrong answers.',
  'Comparison time, human scoring and possible additional corrections.',
  'Adopt only if useful outcomes, full cost and buyer waits improve enough to justify upkeep.')
p('11.05', 'Keep fixed budgets; complete visibility before adding a cost agent.',
  'Add buyer/team forecasts and alerts around existing case limits.',
  'An extra AI role to perform deterministic spending arithmetic.',
  'Buyers and operators can see likely spend and stop excessive work.',
  'Estimates need upkeep; case limits do not cap all infrastructure bills.',
  'Alerts support a clear spending action and show known, estimated, free and unknown costs separately.')

# Week 12 · Keep authority and decision rules explicit.
p('12.01', 'Assign operating duties; do not multiply Saqr’s sourcing roles.',
  'Name human owners for deployment, incidents, reliability and cost.',
  'Three additional autonomous product agents just to mirror course labels.',
  'Service problems and conflicting priorities have accountable owners.',
  'Named owners need time and agreed escalation rules.',
  'Every critical operating decision has a responsible owner and a clear approval boundary.')
p('12.02', 'Core correctness: stop recommendations based on an older case version.',
  'Keep native version/freshness checks; test changing briefs, quotes and evidence.',
  'A second arbitration system bypassing existing guards.',
  'Buyers are less likely to act on a superseded price or requirement.',
  'Rechecks can delay work and raise additional questions.',
  'Changed inputs reliably stop stale actions while retaining an inspectable history.')
p('12.03', 'Keep must-have rules and reproducible arithmetic ahead of model preference.',
  'Validate buyer priorities, qualification gaps and eligible-offer comparisons.',
  'A learned chooser overriding failed requirements or making the purchase decision.',
  'A buyer can explain why an offer is eligible and preferred.',
  'Missing proof can leave no eligible offer until facts or requirements change.',
  'Scores reproduce buyer rules and cannot turn missing mandatory proof into a pass.')
p('12.04', 'Core delegation: automate permitted routine exchanges while the buyer controls commitments.',
  'Extend existing mandates and approval gates into Outlook and exception handling.',
  'Approval for every routine message or agent authority to accept an offer.',
  'Less repetitive correspondence without surrendering commercial authority.',
  'Email integration and frequent exceptions may still return work to buyers.',
  'Routine exchanges complete within limits; changed terms and final commitments retain current buyer approval.')

# Week 13 · The startup earns its place through the full sourcing outcome.
p('13.01', 'Core product: connect the five specialists into one buyer-managed case.',
  'Finish handoffs, Outlook monitoring/replies, bounded negotiation and approved final notices.',
  'Five disconnected tools or agent authority to award, purchase or pay.',
  'A buyer delegates work through to an approved award or rejection message.',
  'Substantial email, reply-understanding, waiting and exception-handling work.',
  'A permitted end-to-end case completes with traceable messages and acceptable buyer intervention.')
p('13.02', 'Core trust requirement: enforce access and action limits in code.',
  'Keep current permissions; test hostile content and each new external integration.',
  'Giving agents broad credentials or treating document text as permission.',
  'Protect buyer information and block unauthorized supplier or cross-case actions.',
  'Permission tests and narrower access can block legitimate requests.',
  'The target integration passes denied-access and malicious-input checks; protection is required, not an optional speed trade.')
p('13.03', 'Keep inspectable evidence; validate review quality before promising reliable recommendations.',
  'Retain original passages/dates/history; retest current fixes and score supported conclusions.',
  'Treating a saved passage, model review or offline repair as proof of supplier suitability.',
  'Buyers can inspect support and revisit a recommendation when terms change.',
  'Fresh checks, storage, retention rules and imperfect model review.',
  'Recommendations link permitted current support or disclose the gap; independent scoring establishes remaining error rates.')
p('13.04', 'Core buyer control: intervene at consequential decisions, not every routine step.',
  'Finish pause/takeover, exception handling and approval-bound final notices.',
  'Autonomous commercial commitments or blanket approval requests on every action.',
  'Useful delegation with the buyer retaining control of spend and outcomes.',
  'Narrow limits protect authority but can create frequent interruptions.',
  'The buyer can intervene, stale approvals cannot authorize sends, and routine work avoids unnecessary approval requests.')
p('13.05', 'Core value test: prove whether the complete product helps buyers.',
  'Compare supported outcomes, buyer effort, waiting and full cost against a baseline.',
  'Customer-value claims based only on software tests or authored demonstrations.',
  'Identify which agents and NLP changes earn their maintenance cost.',
  'Permitted cases, independent scoring and credible buyer-work comparisons.',
  'Claim benefit only with a fair baseline; reduce or defer complexity that adds no worthwhile outcome.')

# Week 14 · Demonstration and defence should inform product decisions.
p('14.01', 'Use the demonstration to find buyer-pilot blockers, not to simulate readiness.',
  'Show agreed normal/busy/failure cases and the planned two-GPU work.',
  'Calling simulated supplier replies a working Outlook integration.',
  'Find failure and waiting problems before promising live service.',
  'Rehearsal time; a class demo does not establish customer value.',
  'Failures and limits are honest and actionable; confirm detailed Week 14 expectations with Manzoor.')
p('14.02', 'Keep a short decision record for every product addition.',
  'Record the buyer problem, simpler alternative, evidence, burden and revisit condition.',
  'Adding a tool solely because it appeared in a lecture.',
  'Defend a focused product and stop scope growing without value.',
  'Decision records need upkeep as evidence and buyer needs change.',
  'Every addition has a necessary protection or a credible benefit that justifies its ongoing cost; unknowns stay explicit.')
