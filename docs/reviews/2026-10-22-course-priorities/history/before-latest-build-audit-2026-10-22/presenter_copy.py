"""Moe's proposed explanation to Manzoor; wording only, no new commitments.

Built means the recorded local implementation. Planned work and unproven
results remain separate. The source map and personal decisions stay intact.
"""
COPY = {}


def p(key, have, gap, plan, value, leave):
    assert key not in COPY
    COPY[key] = dict(have=have, gap=gap, plan=plan, value=value, leave=leave)


p('01.01',
  'I have saved cases and an earlier research handover. The latest run reviewed the report but stopped before correction.',
  'I still need a passing test of the newest repairs and the complete five-agent journey.',
  'I plan to finish the journey from the buyer’s request through supplier exchanges to a buyer-approved outcome.',
  'This should let the buyer delegate the task rather than coordinate separate agent answers.',
  'I am not adding a second coordinator or separate case histories for each agent.')
p('01.02',
  'Saqr uses an online model for answers and runs its search tools locally.',
  'I have not yet shown that long briefs and quotations retain every important condition.',
  'I plan to check long documents against the chosen model’s limits and flag anything Saqr cannot read.',
  'This should reduce the risk of silently missing a price or mandatory condition.',
  'I am not building my own transformer or replacing the model without a measured need.')
p('01.03',
  'I record total model-call and search time.',
  'I have not yet separated all the reasons a buyer waits.',
  'I plan to separate search, queues, supplier waiting and model-call time in the existing case records.',
  'This should show me which delay is worth fixing.',
  'I am not buying faster hardware before I know what causes the delay.')
p('01.04',
  'I send repeated specialist instructions and check that case evidence is current.',
  'I have not checked whether the class software supports instruction reuse or whether it helps Saqr.',
  'I plan to compare built-in instruction reuse off and on, keeping current evidence and buyer data boundaries.',
  'This may avoid processing the same instructions repeatedly.',
  'I am not building a custom cache or assuming that reuse makes every answer faster.')
p('01.05',
  'I currently use an online model with local search.',
  'The two-GPU class setup and its results are still pending.',
  'I plan to inspect the class GPUs and model, then test feasible full copies or a supported model split.',
  'This should help me choose a setup that fits the model and Saqr’s workload.',
  'I am not committing to a production fleet or trying every split just to use both GPUs.')
p('01.06',
  'I record time, attempts, failures and unfinished work.',
  'I still need human-checked scores for useful, timely case completion.',
  'I plan to measure supported outcomes, waiting, unfinished cases and buyer effort together.',
  'This should stop fast but unusable answers from looking like product success.',
  'I am not treating answer count or token speed alone as success.')
p('01.07',
  'I have saved versions, settings and test records.',
  'I still need to renew comparison records whenever the software changes.',
  'I plan to keep code, model, instructions, source data and results linked to each release comparison.',
  'This should help me identify and reverse a change that damages sourcing results.',
  'I am leaving a separate MLflow server out until simple records become inadequate.')

p('02.01',
  'I have working online model calls and local search.',
  'I do not yet have the class GPU specifications or measurements of what fits.',
  'I plan to measure model memory with realistic long quotations and overlapping requests.',
  'This should establish safe document and user limits before I choose hosting.',
  'I am not assuming that a named GPU proves the model and workload will fit.')
p('02.02',
  'I group local search work and limit queued jobs.',
  'I have not tested request grouping inside the main model server or its effect on waiting.',
  'I plan to compare the server’s built-in grouping settings on the same mix of Saqr tasks.',
  'This may let the same hardware serve more buyers without unacceptable waits.',
  'I am not writing a new scheduler or accepting capacity gains that hide long buyer waits.')
p('02.03',
  'I have working online model calls and local search.',
  'I have not confirmed which memory-management features the class software supports.',
  'I plan to use the server’s supported memory management and measure fit and failures in the shared load test.',
  'This may fit more useful quotation work into the same hardware.',
  'I am not writing a memory allocator or presenting an engine feature as a new buyer feature.')
p('02.04',
  'I check evidence changes, dates and access rights.',
  'I have not compared instruction reuse off and on, including when case facts change.',
  'I plan to reuse the same cache test with long quotations and changed buyer requirements.',
  'This should show whether I can reduce repeated processing while keeping facts current.',
  'I am not reusing old prices, terms or approvals simply because instructions can be reused.')
p('02.05',
  'Saqr runs case work and calls an online model service.',
  'I still need named operating owners and recovery steps for each part.',
  'I plan to name who operates and recovers the app, saved data, workers and model host.',
  'This should give a stuck case a clear recovery owner.',
  'I am not taking on a GPU fleet just to demonstrate the engine/runtime distinction.')
p('02.06',
  'I have one case coordinator and a simple connection to an online model.',
  'I have not built the larger serving fleet, and I have not shown a product need for it.',
  'I plan to keep the existing coordinator and simple model connection for the initial product.',
  'This should avoid operating extra services before they solve a real problem.',
  'I am deferring separate model pools, memory-transfer services and automatic fleet planning.')
p('02.07',
  'I save actions, search times and model-use records.',
  'I still need one readable case history; some provider timings and costs remain unknown.',
  'I plan to join existing usage, waiting and failure records into one case timeline.',
  'This should help me explain stuck work and confirmed or uncertain charges without restarting the case.',
  'I am not adding another dashboard stack that duplicates the same records.')

p('03.01',
  'My online model connection works and can be replaced.',
  'I have not yet run a repeatable comparison with the class setup.',
  'I plan to compare both setups on matched sourcing tasks and disclose any model or hardware differences.',
  'This should help me choose hosting using answer quality, waiting and realistic paid cost.',
  'I will not claim a hardware winner from different tasks or free class allocation.')
p('03.02',
  'I have limits on local search and online model calls.',
  'I have not measured memory pressure or failures on the class GPUs.',
  'I plan to reuse the memory/load test and change one supported setting at a time.',
  'This should show whether memory pressure causes failures or repeated work.',
  'I am not building a separate Saqr model-memory controller.')
p('03.03',
  'I limit model calls and group some local search work.',
  'I have not compared main-model settings with short and long requests running together.',
  'I plan to test built-in grouping and long-input handling with quick buyer actions beside long documents.',
  'This should help keep buyer interactions usable while larger cases run.',
  'I will not improve short requests by leaving long cases stuck or accepting weaker answers.')
p('03.04',
  'I use shared instructions while keeping each case’s evidence separate.',
  'I have not shown that automatic instruction reuse reduces waiting.',
  'I plan to use the same cache-off/on comparison with identical instructions and current evidence.',
  'This should show whether reuse changes real case waiting or cost.',
  'I am not creating a second cache implementation or a duplicate experiment.')
p('03.05',
  'I have a working local ONNX tool that scores evidence relevance.',
  'Its usefulness still needs checking; other model conversions are optional and untested.',
  'I plan to keep the existing scorer, check its results and locate any real bottleneck.',
  'This should preserve useful local scoring without unnecessary conversion work.',
  'I am not converting the main model to TensorRT simply because it is covered in the course.')
p('03.06',
  'I record search time and total model-call time.',
  'I still need busy-use tests and detailed timing of the main model’s answers.',
  'I plan to test short and long inputs with overlapping requests, including failed runs.',
  'This should give me credible capacity limits and buyer waiting expectations.',
  'I am not building another benchmark platform or drawing conclusions from one fast response.')

p('04.01',
  'I have a case coordinator and a replaceable model connection.',
  'I still need clear ownership of Saqr and the selected model-hosting setup.',
  'I plan to keep case coordination separate from model hosting and name the owner of each.',
  'This should let me change the model host without rebuilding the sourcing workflow.',
  'I am not adopting Dynamo just because Saqr coordinates agents.')
p('04.02',
  'I currently have one route to the main online model.',
  'I do not have several full model copies or evidence that smarter routing would help.',
  'If the class tests use full model copies, I plan to begin with simple request sharing.',
  'This should establish whether smarter worker selection would solve a real queue problem.',
  'I am deferring cache-aware routing until multiple copies and a measured benefit exist.')
p('04.03',
  'My online model processes long research requests.',
  'I have not selected a split serving setup or measured a reason to add one.',
  'I plan to establish a simpler serving baseline before separating input reading from answer generation.',
  'This should avoid transfers and idle resources without a demonstrated buyer benefit.',
  'I am leaving separate prompt/answer pools out of the initial product; assigned labs remain separate.')
p('04.04',
  'I store supplier evidence; that is different from temporary model memory.',
  'I have not selected a setup that needs model-memory transfers.',
  'I plan to keep those two kinds of storage separate and add transfers only if a justified setup requires them.',
  'This should avoid a transfer service unrelated to normal case storage.',
  'I am not adding NIXL or distributed temporary-memory management without a justified split.')
p('04.05',
  'My workers have fixed limits, deadlines and saved case progress.',
  'I have not built automatic GPU-fleet management or shown a need for it.',
  'I plan to measure real demand and use simple fixed capacity limits first.',
  'This should avoid unnecessary controllers and costly scaling guesses.',
  'I am not adding automatic fleet placement or scaling for two class GPUs.')
p('04.06',
  'I have saved progress, local recovery checks and records of uncertain charges.',
  'I still need repeated recovery tests on the chosen host.',
  'I plan to rehearse restarts, failed model calls and uncertain work using existing case recovery.',
  'This should let a buyer continue without lost progress or blindly repeated actions.',
  'I will not call local app recovery proof of model-fleet failover.')

p('05.01',
  'I have local timing measurements and comparison tools.',
  'I still need the selected class model, GPU specifications and measurements.',
  'I plan to record GPU memory, device connections and model fit before choosing the class layout.',
  'This should rule out infeasible experiments and explain communication costs.',
  'I am not buying hardware or choosing a complex split before these checks.')
p('05.02',
  'I use one main online model and case limits.',
  'I have not tested two full model copies; each would need to fit its GPU.',
  'If each copy fits, I plan to compare one copy with two independently serving copies.',
  'This should show whether the second copy serves more buyers usefully.',
  'I am not doing distributed training or assuming that two copies speed up one answer.')
p('05.03',
  'I have separate buying steps, but I have not split the model into stages.',
  'I have not shown that a staged model setup is needed.',
  'I would consider stages across GPUs only if the chosen model needs that supported layout.',
  'This could enable necessary model quality when a simpler setup cannot fit it.',
  'I am not adding pipeline serving just to keep both GPUs occupied.')
p('05.04',
  'I have an online-model baseline and comparison tools.',
  'I still need to agree one focused class comparison with you.',
  'I plan to agree one supported engine or worker setting with you and hold the other factors fixed.',
  'This should identify a specific improvement to serving Saqr requests.',
  'I am not installing every engine or changing several variables together.')
p('05.05',
  'I have queued jobs and fixed work limits.',
  'I have not yet measured buyer waiting and fairness under busy conditions.',
  'I plan to measure short and long queue waits, adding simple priority only if a fairness problem appears.',
  'This should stop quick buyer actions from waiting indefinitely behind long research.',
  'I am not adding complex scheduling rules or priorities that starve long cases.')
p('05.06',
  'I have a controller for case information, not for GPU request grouping.',
  'I have not built automatic grouping control or shown a need for it.',
  'I plan to choose simple fixed grouping settings from the class results first.',
  'This should avoid another control loop before fixed settings are shown to be inadequate.',
  'I am deferring automatic batching control and will not repurpose the case-context controller for it.')

p('06.01',
  'I have recoverable case steps, but no model split into stages.',
  'I do not have a necessary staged model to measure.',
  'I would measure idle stages only within an already justified staged layout.',
  'This could reduce avoidable waiting if a model split becomes necessary.',
  'I am not creating a staged model just to study its idle time.')
p('06.02',
  'I have online model calls and local search.',
  'I have not yet run a supported two-GPU model-split test.',
  'I plan to test a supported split for a genuine fit or memory need and compare one GPU where feasible.',
  'This should show whether the split enables needed quality or useful capacity.',
  'I am not assuming that splitting a model guarantees faster answers.')
p('06.03',
  'I have five sourcing roles; these are different from internal experts inside a model.',
  'I have not selected a setup that distributes those internal experts across devices.',
  'I plan to identify whether the class model has internal experts and use its supported serving arrangement.',
  'This should help me understand the model without inventing another product layer.',
  'I am not equating sourcing roles with model experts or distributing experts without need.')
p('06.04',
  'I use a simple online model connection and local search.',
  'I have not demonstrated a need to combine model-splitting methods.',
  'I plan to start with the simplest feasible layout and combine methods only for a proven need.',
  'This should avoid unnecessary settings and hard-to-diagnose device communication.',
  'I am leaving a combined model-splitting stack out of the initial product.')
p('06.05',
  'I have fixed model files and checks on results and resource use.',
  'I still need fair comparisons of speed, cost and answer quality.',
  'I plan to keep those checks and test a lighter number format only for a measured constraint.',
  'This may reduce memory or cost while preserving prices, conditions and ranking quality.',
  'I will not accept lower precision on speed alone; it belongs in the shared quality-checked GPU comparison.')

p('07.01',
  'I have separate queues for research and other background work.',
  'I still need clearer buyer waiting states and model-capacity limits.',
  'I plan to show where work waits and which case or model limit is holding it.',
  'This should help buyers and operators distinguish waiting from stuck work.',
  'I am not adding a cluster scheduler while Saqr has no owned fleet.')
p('07.02',
  'I have local search and an online model, without a shared-GPU setup.',
  'I have not shown a sharing need or tested separation between GPU jobs.',
  'I plan to use simple separate capacity until unrelated workloads genuinely need sharing.',
  'This should avoid interference and unsupported claims about buyer isolation.',
  'I am leaving MPS, MIG and time-sharing out until there is a real need.')
p('07.03',
  'I have case budgets, deadlines and checks before work starts.',
  'I still need buyer/team limits and clear waiting messages for shared use.',
  'I plan to complete buyer/team limits, fair concurrent work and clear waiting or refusal states.',
  'This should stop one buyer from consuming another buyer’s budget or all shared capacity.',
  'I am not adding complex customer priority tiers before demand requires them.')
p('07.04',
  'I retain pause/cancel history and known or uncertain charges.',
  'I still need clearer running status and checked decisions before retrying.',
  'I plan to keep stop controls, show running or uncertain work, and reconcile it before retrying.',
  'This should let buyers stop new activity without losing progress or charge history.',
  'I will not promise that stopping Saqr instantly stops remote work or its charges.')
p('07.05',
  'I have jobs with fixed limits and simple worker controls.',
  'I have not demonstrated a need for a special multi-GPU placement tool.',
  'I plan to assign class GPUs simply and revisit placement tools only for competing multi-device jobs.',
  'This should avoid another service before device allocation becomes a real problem.',
  'I am leaving gang scheduling and fragmentation management out of the initial product.')

p('08.01',
  'I have working online model calls and local search tools.',
  'I still need a checked class setup and a supported choice for running the product.',
  'I plan to choose one hosting arrangement using the class and online comparison.',
  'This should make quality, privacy, operating ownership and realistic paid cost explicit.',
  'I am not adopting several serving stacks or assuming K2 fits two unspecified GPUs.')
p('08.02',
  'I have service health checks and workers with fixed limits.',
  'I have not yet proved readiness and safe shutdown on the chosen host.',
  'I plan to extend the checks to dependency readiness and safe shutdown on the pilot host.',
  'This should avoid accepting work the service cannot finish or abandoning cases during updates.',
  'I am not adding a new monitoring platform just for these checks.')
p('08.03',
  'I reuse local model files and record call times.',
  'I have not measured class startup waits or the paid cost of idle capacity.',
  'I plan to measure cold and warm startup waits and paid idle capacity in the same class baseline.',
  'This should show whether a faster first response is worth keeping capacity ready.',
  'I am not committing to always-on GPUs before establishing a buyer need.')
p('08.04',
  'I have saved versions, controlled switching and local recovery.',
  'I still need an update-and-recovery rehearsal on the chosen host.',
  'I plan to rehearse one limited release and rollback while retaining newer case activity and usage.',
  'This should contain a bad update without losing work or repeating messages.',
  'I am not implementing every rollout method or letting shadow tests send real supplier messages.')
p('08.05',
  'I have one main answering model and separate search tools.',
  'I have not built automatic model selection or shown a reason to add it.',
  'I plan to keep one generation model and compare a cheaper candidate offline before considering a selector.',
  'This should avoid maintaining several model behaviours before a task-level benefit is established.',
  'I am deferring automatic model routing, cascades and fallback chains.')
p('08.06',
  'I check saved evidence, changed access and freshness.',
  'Whole-answer reuse is untested, and I still need to check the existing safeguards.',
  'I plan to retain access/version checks and test changed facts and revoked permissions.',
  'This should let me reuse work without bringing back old or unauthorised information.',
  'I am not reusing whole answers for prices, availability or approvals; low-risk trials need separate evidence.')
p('08.07',
  'I have run search, vectors, reranking and requirement checks in real research tests.',
  'I have not yet shown successful latest-fix completion or independently proved better sourcing quality.',
  'I plan to compare existing search and reranking using human-reviewed queries and mandatory conditions.',
  'This should show whether the extra retrieval work improves a defensible shortlist.',
  'I am not adding another ranking stage or shrinking evidence without independent quality proof.')
p('08.08',
  'I have usage records and the approved four-version comparison plan.',
  'I have not completed the planned 240 runs or full cost measurement per outcome.',
  'I plan to link scored outcomes to waiting and full cost, then run the approved comparison when ready.',
  'This should identify changes that deliver worthwhile sourcing at a sustainable cost.',
  'I am not changing the approved study or treating a cheap request as proof of a profitable service.')
p('08.09',
  'The latest real test finished report review but stopped before correction. The newer repairs passed offline checks.',
  'I still need a fresh successful full run and outage, restart and busy-period tests.',
  'I plan to retest the repairs in an authorised finite case and rehearse failures and busy periods.',
  'This should expose interruptions before I offer a shared pilot.',
  'I will not treat offline checks or an older passing case as current full-service proof.')
p('08.10',
  'I use the existing model with improved information and instructions.',
  'I have not trained an adaptation. Later work needs persistent errors and separate test examples.',
  'I plan to keep training for the later capstone and first improve evidence, instructions and workflow.',
  'This should give later training a specific error to solve after simpler fixes.',
  'I am leaving LoRA, SFT and DPO out for now. Training will not refresh supplier facts.')
p('08.11',
  'I have local search tools and one online answering model.',
  'I have not built automatic model swapping or demonstrated a need for it.',
  'I plan to keep one generation model rather than load and evict several models automatically.',
  'This should avoid extra loading waits and serving failures.',
  'I am deferring dynamic model swapping until several necessary models justify it.')
p('08.12',
  'I have online model calls and limits on local work.',
  'I have not chosen a host with proven useful pause and billing controls.',
  'I plan to choose the host first and test pause/restart only if its billing makes that useful.',
  'This could reduce paid idle time when demand is intermittent.',
  'I am not adding pause automation without real savings and acceptable first-buyer waiting.')
p('08.13',
  'I have usage, failure and unfinished-case records.',
  'I have not measured simultaneous-buyer limits or required spare capacity.',
  'I plan to set those limits from useful completed work and leave room for failures.',
  'This should make busy-period promises consistent with actual capacity.',
  'I will not run at the apparent maximum or claim a capacity limit I have not measured.')

p('09.01',
  'I have one main answering model behind a replaceable connection.',
  'I have not built a selector or shown a benefit from choosing models automatically.',
  'I plan to establish single-model quality and full-case cost before adding automatic selection.',
  'This should avoid extra calls and incorrect choices before a benefit is established.',
  'I am deferring a classifier or router until it beats the complete single-model baseline.')
p('09.02',
  'I have one main model route and saved research tasks.',
  'I do not have Saqr-controlled full model copies or a comparison between them.',
  'If the class tests use full model copies, I plan to start with simple sharing.',
  'This should show whether smarter copy selection can improve real waiting or cost.',
  'I am not adding Dynamo routing without several copies and a measured queue/reuse problem.')
p('09.03',
  'I have fixed job limits and model-call timing records.',
  'I have not measured recurring demand or shown a reason to automate capacity changes.',
  'I plan to record demand and startup times before predicting rushes or scaling pools automatically.',
  'This should avoid idle bills or capacity arriving after buyers have waited.',
  'I am deferring predictive scaling until recurring demand defeats simpler management.')
p('09.04',
  'I have saved operating steps and approval rules.',
  'I still need to rehearse setup and recovery on the chosen host.',
  'I plan to finish reviewed deployment, backup and recovery scripts with named human owners.',
  'This should make operation repeatable rather than dependent on memory.',
  'I am not giving an autonomous agent authority to change infrastructure.')

p('10.01',
  'I record waits, failures and unfinished work.',
  'I still need pilot targets, review dates and reports of missed targets.',
  'I plan to set internal targets for useful completion and waiting, then record every miss.',
  'This should help me prioritise failures and delays that matter to buyers.',
  'I am not promising contractual availability before operating evidence supports it.')
p('10.02',
  'I have waiting/retry limits, fallback checks and checks on uncertain charges.',
  'I have not yet proved failure and overload behaviour on the chosen host.',
  'I plan to test these controls and close any demonstrated failure or overload gaps.',
  'This should keep a broken dependency from stalling every buyer or multiplying charges.',
  'I am not using blind retries or adding another control layer without a demonstrated gap.')
p('10.03',
  'I have saved local setup files.',
  'I still need a proven setup and restore process on the chosen host.',
  'I plan to prove one repeatable pilot-host setup and recovery process, using Terraform if it helps.',
  'This should let me recreate or recover Saqr without relying on memory.',
  'I am not treating Terraform as a required purchase or maintaining a second competing setup method.')
p('10.04',
  'I have one setup approach; it does not use Pulumi.',
  'I have not identified a reason to add a second setup tool.',
  'I plan to keep one deployment method and consider Pulumi only for a concrete team advantage.',
  'This should avoid migration and duplicate maintenance during the pilot.',
  'I am not adding Pulumi alongside another working setup tool.')
p('10.05',
  'I have version checks, recovery controls and usage records.',
  'I still need checks for unexpected changes and a restore rehearsal on the chosen host.',
  'I plan to rehearse changed configuration, revoked permissions and work completed after the backup.',
  'This should prevent recovery from losing newer work or restoring outdated access.',
  'I will not restore an older database over later actions and usage.')

p('11.01',
  'I track usage, reserved spending and uncertain charges.',
  'I still need complete case costs, including unpriced hosting and services.',
  'I plan to join model, search, storage, hosting and operating costs, marking estimates and unknowns.',
  'This should let me price Saqr using the cost of delivering a case.',
  'I will not call free API access a zero-cost commercial service.')
p('11.02',
  'I have online-model and local-computer usage records.',
  'I still need class GPU costs, realistic demand assumptions and a fair comparison.',
  'I plan to compare online and GPU costs, including demand, startup, idle time and operating work.',
  'This should help me choose hosting that fits plausible customer usage and pricing.',
  'I will not call GPUs cheaper based only on class access or busy-device timings.')
p('11.03',
  'I record usage for each attempt and work stage.',
  'I still need clear views of each agent’s cost and the complete case cost.',
  'I plan to use those records to count repeated instructions, repairs and retries per useful case.',
  'This should locate costly loops before I reduce evidence or agent work.',
  'I am not optimising one call while ignoring extra failures and corrections.')
p('11.04',
  'I have comparison tools and baseline checks.',
  'I still need a one-change comparison covering answers, waiting, full costs and worse results.',
  'I plan to change one supported setting at a time and score quality and full case cost.',
  'This should reject savings that cause weaker buying decisions or more rework.',
  'I am not combining several optimisations or reporting only successful runs.')
p('11.05',
  'I have fixed case budgets and limits on model and search work.',
  'I still need buyer/team estimates, alerts and separate hosting-cost estimates.',
  'I plan to keep deterministic case caps and add useful forecasts and spending alerts.',
  'This should give buyers and operators a clear action before excessive spending.',
  'I am not adding an autonomous cost agent or claiming that case limits cap the cloud bill.')

p('12.01',
  'I have five sourcing roles, a case workflow and spending rules.',
  'I still need named operating owners and clear routes for asking for help.',
  'I plan to name human owners for deployment, incidents, reliability and cost using existing controls.',
  'This should give conflicting operating priorities accountable owners and approval limits.',
  'I am not copying the lecture’s three operating personas into three extra sourcing agents.')
p('12.02',
  'I have version/freshness checks. The newest offline repair also preserves concurrent buyer controls.',
  'I have not measured outcomes when buyer changes and agent work overlap.',
  'I plan to test changing briefs, quotations and evidence while other agent work is running.',
  'This should stop an outdated proposal from authorising a current commercial action.',
  'I am not adding another arbitration framework before checking the native version guards.')
p('12.03',
  'I have must-have checks, checked calculations and early supplier screening.',
  'I still need a complete live offers-to-decision run, and factual gaps remain.',
  'I plan to check mandatory rules and current evidence before ranking eligible offers with buyer weights.',
  'This should explain why an offer is eligible and preferred while keeping missing proof unknown.',
  'I will not let a low price compensate for a failed or unproven mandatory condition.')
p('12.04',
  'I have buyer mandates, approval gates, sandbox messages and an earlier research handover.',
  'I still need successful latest-fix completion and controlled live Outlook exchanges.',
  'I plan to carry the existing mandates into Outlook and retain buyer approval for material changes.',
  'This should reduce repetitive correspondence without surrendering commercial authority.',
  'I will not require approval for every routine exchange or allow agents to make commitments independently.')

p('13.01',
  'I have research, qualification and quotation tools with shared saved-case controls.',
  'I have not completed the live journey, Outlook exchanges or buyer-approved final messages.',
  'I plan to finish handoffs, Outlook monitoring and replies, bounded negotiation and the buyer communication dashboard.',
  'This should let a buyer delegate the case through an approved award or rejection message.',
  'I will not treat connecting a mailbox as proof that the whole negotiation journey works.')
p('13.02',
  'I have access checks and private-local processing. The safe error-feedback repair passed offline checks.',
  'I still need broader malicious-document tests and checks at real external connections.',
  'I plan to keep case permissions and test malicious supplier content at each new integration boundary.',
  'This should protect buyer information and prevent unauthorised actions or cross-case disclosure.',
  'I am not treating instructions in supplier documents as permission to use tools or disclose data.')
p('13.03',
  'I retain original sources and review checks. The latest test reviewed all 28 report items.',
  'I still need successful completion after the newest repairs and independent quality checks; model review can be wrong.',
  'I plan to retest the complete-review repair and independently compare conclusions with original sources.',
  'This should make recommendations inspectable and expose uncertain or stale support.',
  'I will not treat model review as independent truth or uncertainty as supplier qualification.')
p('13.04',
  'I have spending, buyer-authority and private-information controls.',
  'I still need live takeover and checks that final messages match current approval.',
  'I plan to finish pause/takeover, exception handling and final messages tied to current buyer approval.',
  'This should give buyers visibility and control while routine exchanges run within limits.',
  'I will not let stale approvals authorise sends or retry uncertain sends blindly.')
p('13.05',
  'I have tests, comparison tools and records of incomplete real trials.',
  'I have not yet established independent answer quality, full-case buyer benefit or realistic paid operating evidence.',
  'I plan to compare supported outcomes, buyer effort, waiting and full cost against a credible simpler baseline.',
  'This should show which agents and NLP improvements earn their maintenance cost.',
  'I will not claim savings without evidence or leave failed and unfinished cases out of the comparison.')

p('14.01',
  'I have recorded real trials, saved progress and offline repair checks.',
  'I still need a full normal/busy/failure demonstration and to confirm the detailed Week 14 requirements with you.',
  'I plan to show normal, busy and failure/recovery cases, plus the two-GPU work we agree to run.',
  'This should expose operating limits before I promise a live service.',
  'I will not invent a Week 14 rubric or present simulated mail as live communication.')
p('14.02',
  'I have code, saved versions, usage records, test reports and my current choices.',
  'I still need complete independent quality, cost and recovery evidence.',
  'I plan to explain each addition, its value, the simpler alternative and the evidence still missing.',
  'This should let me explain why I am using or deferring each course concept.',
  'I am not claiming that every lecture tool belongs in the startup.')


COST = {
    '02.03': 'It may not help my chosen model or documents.',
    '02.05': 'Running my own model would add operating and maintenance work.',
    '08.01': 'I would depend on a provider or take on the work of running the model myself.',
    '14.02': 'I need to update this record as I learn more.',
}

ADOPTION = {
    '01.07': 'I can repeat a result; I would add tracking software only if simple files become difficult.',
    '06.05': 'I will measure delays now and keep a lighter format only if savings preserve facts and acceptable answer quality.',
    '10.03': 'I can repeat setup and recovery; I would add a tool only if it makes either simpler.',
    '14.01': 'I can explain problems and recovery, and I have confirmed the Week 14 requirements with you.',
}

GROUP_ACTIONS = {
    'P1': 'I plan to check the newest research repair and independently score realistic cases before promoting changes.',
    'P2': 'I plan to extend existing usage records to show case waiting, failures, buyer effort and full operating cost.',
    'P3': 'Before a shared pilot, I plan to finish fair buyer/team limits, visible queues and stopping rules.',
    'P4': 'I plan to rehearse startup, shutdown, one update/rollback method and recovery on the chosen host.',
    'P5': 'I plan to complete handoffs, Outlook exchanges, bounded negotiation and the buyer communication dashboard.',
    'T1': 'I plan to connect a compatible class model through Model Service and measure quality, document fit, waiting, failures and full cost.',
    'T2': 'I plan to compare built-in instruction reuse off and on, with current evidence and buyer boundaries preserved.',
    'T3': 'I plan to compare supported request grouping and long-input handling on mixed Saqr tasks.',
    'T4': 'I plan to test feasible full copies or a supported split on the actual class GPUs, without assuming fit or a speed gain.',
    'L1': 'I am keeping the simple model connection until measured demand or model fit justifies a larger serving setup.',
    'L2': 'I am keeping one generation model and deferring automatic model selection until a comparison shows a worthwhile advantage.',
    'L3': 'I am deferring specialised sharing and scheduling while simple device allocation and fixed limits are sufficient.',
    'L4': 'I am keeping one deployment approach, reviewed scripts and named human owners rather than adding duplicate tools or agents.',
    'L5': 'I am leaving training for later capstone work, after simpler fixes and a specific measured error justify it.',
}


def adoption(key, text):
    if key in ADOPTION:
        return ADOPTION[key]
    # These exact substitutions change audience, not the source's adoption gate.
    for before, after in [
        ('help you improve', 'help me improve'), ('gives you', 'gives me'),
        ('You can', 'I can'), ('you can', 'I can'), ('You need', 'I need'),
        ('you actually need', 'I actually need'), ('your buyers', 'my buyers'),
    ]:
        text = text.replace(before, after)
    return text


assert len(COPY) == 80
assert all(set(row) == {'have', 'gap', 'plan', 'value', 'leave'} for row in COPY.values())
assert all(len(text.split()) <= 31 for row in COPY.values() for text in row.values())
assert all(row['plan'].startswith(('I plan', 'I would', 'If ')) for row in COPY.values())
assert all(row['leave'].startswith(('I am', 'I will')) for row in COPY.values())
