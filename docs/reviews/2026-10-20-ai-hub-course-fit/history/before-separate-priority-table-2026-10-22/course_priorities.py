"""Course-to-product advice, not an approved roadmap or a personal decision.

One primary work package per concept prevents eighty lecture points becoming
eighty proposed systems. Values are expected benefits, never measured results.
"""

GROUPS = {
    'P1': dict(title='Prove sourcing quality', stage='Start now',
               action='Check the latest research repair and independently score realistic sourcing cases before promoting changes.',
               value='Find out whether search, NLP and agent changes improve the buying decision.',
               limit='Keep existing search and reranking; do not add another ranking stage without useful evidence.'),
    'P2': dict(title='Explain time and cost', stage='Start now',
               action='Extend existing usage records into case-level waiting, failures, buyer effort and full operating cost.',
               value='Diagnose stuck cases and work out a sustainable price for Saqr.',
               limit='Reuse Usage Analyst; another monitoring platform or autonomous cost agent is not the starting point.'),
    'P3': dict(title='Protect shared capacity', stage='Before a shared pilot',
               action='Finish fair buyer/team limits, visible queues and stopping rules using the existing case controls.',
               value='Keep one long investigation from exhausting capacity or budgets for other buyers.',
               limit='Use simple limits first; do not promise an immediate stop of work already accepted by a provider.'),
    'P4': dict(title='Deploy and recover safely', stage='Before a shared pilot',
               action='Rehearse startup, shutdown, one update/rollback method and recovery on the chosen pilot host.',
               value='Keep buyer cases, current permissions and usage history safe during outages and updates.',
               limit='Keep one deployment method; extra platforms and autonomous infrastructure changes can wait.'),
    'P5': dict(title='Finish controlled delegation', stage='Finish the product journey',
               action='Complete handoffs, Outlook exchanges, bounded negotiation and the buyer communication dashboard.',
               value='Let a buyer delegate supplier chasing through an approved award or rejection message.',
               limit='Scope changes and commitments still need current buyer authority; the live journey is unfinished.'),
    'T1': dict(title='Establish the serving baseline', stage='GPU test 1',
               action='Connect a compatible class model through Model Service; measure quality, document fit, waits, failures and full cost.',
               value='Decide whether a GPU-served model can support Saqr better than the current online baseline.',
               limit='Hardware and model are not selected. Record cold/warm waits and realistic paid idle cost; class access is not a cost advantage.'),
    'T2': dict(title='Test instruction reuse', stage='GPU test 2',
               action='Compare built-in prefix caching off/on for identical specialist instructions and changing case evidence.',
               value='Potentially avoid processing the same instructions repeatedly.',
               limit='Reuse helps input processing, not every answer. It grants no permission to share private data or reuse stale facts.'),
    'T3': dict(title='Test short and long requests together', stage='GPU test 3',
               action='Compare supported request grouping and long-input handling on mixed Saqr tasks.',
               value='Keep quick buyer interactions usable while lengthy quotation or research work runs.',
               limit='Measure both useful completions and individual waits; do not write a custom scheduler or memory allocator.'),
    'T4': dict(title='Compare feasible two-GPU layouts', stage='GPU test 4',
               action='Test separate full copies if each fits, or a supported model split if required; profile memory and communication.',
               value='Find out what useful capacity or model quality the second GPU actually enables.',
               limit='No K2 fit or speed gain is assumed. Test lighter number formats only if needed and recheck sourcing quality.'),
    'L1': dict(title='Defer the large serving fleet', stage='Later',
               action='Keep the simple model connection until measured demand or model fit justifies additional serving machinery.',
               value='Avoid operating services that do not yet solve a demonstrated buyer problem.',
               limit='Reconsider split pools, memory transfers and smart routing when simpler serving cannot meet a measured need.'),
    'L2': dict(title='Defer automatic model selection', stage='Later',
               action='Establish one generation model first; compare alternatives offline before adding automatic switching.',
               value='Avoid routing mistakes, repeated attempts and multiple model behaviours to maintain.',
               limit='Reconsider only when task-level quality, total case cost and waiting beat the single-model baseline.'),
    'L3': dict(title='Defer specialised scheduling', stage='Later',
               action='Use simple supported device allocation and fixed limits before adding sharing or feedback controllers.',
               value='Avoid extra interference, isolation checks and controls before competing workloads require them.',
               limit='Reconsider when actual demand defeats simpler policies and the extra system demonstrably helps.'),
    'L4': dict(title='Defer duplicate operating tools', stage='Later',
               action='Keep one reproducible deployment approach and named human operating responsibilities.',
               value='Spend effort on a working pilot rather than another tool doing the same job.',
               limit='An alternative tool or extra operational agent needs a specific gain that exceeds migration and upkeep.'),
    'L5': dict(title='Keep training for the capstone', stage='Later capstone',
               action='First fix evidence, instructions and workflow; collect persistent errors and separate test examples.',
               value='Give later training a specific problem to solve and an honest comparison.',
               limit='No LoRA/SFT/DPO now. Training does not refresh supplier facts or replace source checks.'),
}

NOTES = {}


def n(key, group, action, value, leave_out):
    assert key not in NOTES and group in GROUPS
    NOTES[key] = dict(group=group, action=action, value=value, leaveOut=leave_out)


# Each ID is the exact point in this review's course map, not a fabricated slide number.
n('01.01', 'P5', 'Finish the saved case from request through supplier exchanges to a buyer-approved outcome.',
  'The buyer delegates a task instead of coordinating isolated agent answers.', 'A second coordinator or separate case history for each agent.')
n('01.02', 'P1', 'Check that long briefs and quotations retain required facts within the chosen model’s limits.',
  'A price or mandatory condition is less likely to disappear unnoticed.', 'Building a transformer or replacing the model without a measured problem.')
n('01.03', 'P2', 'Separate search, queue, supplier waiting and AI-call time in the existing case records.',
  'Fix the delay the buyer actually experiences.', 'Buying faster hardware before locating the delay.')
n('01.04', 'T2', 'Compare built-in reuse off/on for identical instructions; keep current case evidence and buyer boundaries.',
  'May avoid repeated input processing across specialist calls.', 'A custom cache or assuming every answer becomes faster.')
n('01.05', 'T4', 'Inspect the class GPUs and model first; select feasible copies or a supported split.',
  'Avoid a layout that cannot fit the required model or buying workload.', 'A production fleet or every possible split just to use both GPUs.')
n('01.06', 'P2', 'Count supported, timely case outcomes, unfinished work and buyer effort together.',
  'Fast but unusable answers no longer look like product success.', 'Using answer count or token speed alone as success.')
n('01.07', 'P4', 'Keep code, model, instructions, source data and results versioned for each release comparison.',
  'Identify and reverse a change that damages sourcing results.', 'A separate MLflow server until existing records become inadequate.')

n('02.01', 'T1', 'Measure model memory with realistic long quotations and overlapping requests.',
  'Establish safe document and user limits before choosing hosting.', 'Assuming a named GPU proves that the model and workload fit.')
n('02.02', 'T3', 'Compare the server’s built-in request-grouping settings on the same mix of Saqr tasks.',
  'May serve more buyers from the same hardware.', 'A new scheduler or capacity gains that hide excessive buyer waiting.')
n('02.03', 'T3', 'Use supported model-memory management and measure fit and failures under the shared load test.',
  'May fit more useful quotation work into the same hardware.', 'Writing an allocator or calling this a new buyer-facing feature.')
n('02.04', 'T2', 'Reuse the same instruction-cache test with long quotes and changed buyer requirements.',
  'Check whether repeat processing falls while changing facts still reach the AI.', 'Treating reusable instructions as permission to reuse old prices or approvals.')
n('02.05', 'P4', 'Name who operates and recovers the app, saved data, workers and model host.',
  'A stuck case has a clear recovery owner.', 'Owning a model fleet solely to demonstrate the course distinction.')
n('02.06', 'L1', 'Keep the existing case coordinator and simple model connection for the initial product.',
  'Avoid multiple serving services before Saqr needs them.', 'Separate model pools, transfer services and automatic fleet planning for now.')
n('02.07', 'P2', 'Join existing usage, waiting and failure records into one case timeline.',
  'Explain stuck work and known or uncertain charges without restarting the case.', 'Another dashboard stack duplicating the same records.')

n('03.01', 'T1', 'Compare the online baseline and class setup on matched sourcing tasks; disclose model differences.',
  'Choose hosting using answer quality, waiting and credible paid cost.', 'Declaring a hardware winner from different tasks or free class allocation.')
n('03.02', 'T3', 'Reuse the memory/load test and vary one supported setting at a time.',
  'Find memory pressure behind failed requests and repeated work.', 'A separate Saqr model-memory controller.')
n('03.03', 'T3', 'Test built-in grouping and long-input handling with quick buyer actions beside lengthy documents.',
  'Keep the workspace useful while larger cases run.', 'Helping short requests by starving long cases or weakening answers.')
n('03.04', 'T2', 'Use the same cache-off/on comparison with identical instructions and current evidence.',
  'Measure whether instruction reuse changes real case waiting or cost.', 'Another cache experiment or a second cache implementation.')
n('03.05', 'P1', 'Keep working ONNX evidence scoring; verify correctness and locate any actual bottleneck.',
  'Retain useful local scoring without unnecessary conversion work.', 'Converting the main model to TensorRT just because the tool is taught.')
n('03.06', 'T1', 'Run one workload with short/long inputs and overlapping requests; retain failed runs.',
  'Set credible capacity and waiting expectations for buyers.', 'A separate benchmark platform or conclusions from one fast response.')

n('04.01', 'P4', 'Keep case coordination separate from the replaceable model connection and its operating owner.',
  'A model-host change need not rebuild the sourcing workflow.', 'Adopting Dynamo simply because the app coordinates agents.')
n('04.02', 'L1', 'If class tests use full model copies, begin with simple request sharing.',
  'Establish whether smarter worker choice would solve an actual queue problem.', 'Cache-aware routing until multiple copies and a measured benefit exist.')
n('04.03', 'L1', 'Establish the simpler serving baseline before separating input reading from answer generation.',
  'Avoid idle resources and transfers without a demonstrated buyer benefit.', 'Separate prompt/answer pools in the initial product; assigned labs remain separate.')
n('04.04', 'L1', 'Keep saved supplier evidence distinct from temporary AI memory; add transfers only if required.',
  'Avoid a transfer service unrelated to ordinary case storage.', 'NIXL or distributed temporary-memory management without a justified split setup.')
n('04.05', 'L1', 'Measure real demand and use simple fixed capacity limits first.',
  'Avoid paying for incorrect scaling decisions and unnecessary controllers.', 'Automatic fleet placement and scaling for two class GPUs.')
n('04.06', 'P4', 'Rehearse restarts, failed model calls and uncertain work using existing saved-case recovery.',
  'Buyers can continue a case without lost progress or blind repeated actions.', 'Claiming model-fleet failover from local application recovery tests.')

n('05.01', 'T4', 'Record GPU memory, device links and model fit before choosing the class layout.',
  'Eliminate infeasible experiments and explain communication costs.', 'A hardware purchase or a complex split before this inspection.')
n('05.02', 'T4', 'If the model fits each GPU, compare one full copy with two independently serving copies.',
  'Find out whether the second copy serves more buyers usefully.', 'Distributed training or a promise that two copies speed one answer.')
n('05.03', 'L1', 'Consider model stages across GPUs only if the chosen model needs that supported layout.',
  'Could fit necessary model quality when simpler arrangements cannot.', 'Pipeline serving solely to keep both GPUs occupied.')
n('05.04', 'T3', 'Choose one supported engine or worker setting with Manzoor and hold other factors fixed.',
  'Identify a concrete improvement to serving Saqr requests.', 'Installing every engine or changing several variables together.')
n('05.05', 'P3', 'Measure short/long queue waits; add simple priority only if a fairness problem appears.',
  'Quick buyer actions need not wait indefinitely behind lengthy research.', 'Complex scheduling rules or priorities that starve longer cases.')
n('05.06', 'L3', 'Choose simple fixed request-grouping settings from the class results first.',
  'Avoid an extra control loop before fixed policies are shown inadequate.', 'An automatic batching controller or repurposing the case-context controller.')

n('06.01', 'L1', 'Measure idle model stages only within an already justified staged layout.',
  'Could reduce avoidable waiting in a necessary model split.', 'Creating a staged model just to study its idle time.')
n('06.02', 'T4', 'Test a supported two-GPU split for a genuine fit or memory need; compare one GPU if feasible.',
  'Find whether the split enables needed model quality or useful capacity.', 'Assuming splitting a model guarantees faster answers.')
n('06.03', 'L1', 'Identify whether the selected model has internal experts; use its supported serving arrangement.',
  'Understand the chosen model without inventing another product layer.', 'Equating five sourcing roles with model experts or distributing experts without need.')
n('06.04', 'L3', 'Start with the simplest feasible layout; combine splitting methods only for a proven need.',
  'Avoid hard-to-diagnose device communication and unnecessary settings.', 'A combined model-splitting stack for launch.')
n('06.05', 'P1', 'Keep profiling and quality checks; test a lighter numerical format only for a measured constraint.',
  'Potentially reduce memory or cost without losing prices, conditions or ranking quality.', 'A precision change accepted on speed or memory alone; share the GPU comparison.')

n('07.01', 'P3', 'Show where work waits and which case or model limit is holding it.',
  'Buyers and operators can distinguish queued work from a stuck case.', 'A cluster scheduler when Saqr has no owned fleet.')
n('07.02', 'L3', 'Use simple separate capacity until unrelated GPU workloads genuinely need sharing.',
  'Avoid interference and unsupported assumptions about buyer isolation.', 'MPS, MIG or time-sharing solely to improve a utilisation number.')
n('07.03', 'P3', 'Complete buyer/team limits, fair concurrent work and clear queue or refusal states.',
  'One buyer cannot consume another buyer’s budget or all shared capacity.', 'Complex customer priority tiers before demand requires them.')
n('07.04', 'P3', 'Keep stop controls; show running or uncertain work and reconcile before retrying.',
  'Buyers limit new activity while retaining progress and charge history.', 'A promise that stopping Saqr instantly stops remote work or its charges.')
n('07.05', 'L3', 'Assign class GPUs simply; reconsider placement tools only for competing multi-device jobs.',
  'Avoid another service before hardware allocation becomes a real problem.', 'Gang scheduling and fragmentation management for launch.')

n('08.01', 'P4', 'Choose one supportable hosting arrangement from the shared class and online comparison.',
  'Make privacy, answer quality, operating ownership and paid cost explicit.', 'Several production serving stacks or an assumption that K2 fits two unspecified GPUs.')
n('08.02', 'P4', 'Extend current health checks to actual dependency readiness and safe shutdown on the pilot host.',
  'Avoid accepting work the service cannot finish or abandoning cases during updates.', 'A new monitoring platform just to add these checks.')
n('08.03', 'T1', 'Measure cold/warm startup waits and paid idle capacity in the same class baseline.',
  'Decide whether faster first responses justify keeping capacity ready.', 'Always-on GPUs before establishing a buyer response-time need.')
n('08.04', 'P4', 'Rehearse one limited release and rollback while preserving newer case activity and usage.',
  'Contain a bad update without losing work or repeating messages.', 'Every rollout strategy or shadow tests that send real supplier messages.')
n('08.05', 'L2', 'Keep one generation model; compare a cheaper candidate offline before considering a selector.',
  'Avoid maintaining several behaviours before a task-level advantage is established.', 'Automatic model routing, cascades and fallback chains for now.')
n('08.06', 'P1', 'Keep evidence-cache access/version checks; test changed facts and revoked permissions.',
  'Reuse prior work without reviving outdated or unauthorised information.', 'Whole-answer reuse for prices, availability or approvals; low-risk trials need separate evidence.')
n('08.07', 'P1', 'Check existing search and reranking on human-reviewed queries and mandatory conditions.',
  'Find out whether added retrieval complexity improves a defensible shortlist.', 'Another ranking stage or smaller evidence context without independent quality proof.')
n('08.08', 'P1', 'Link scored outcomes to waiting and full cost; run the approved comparison when ready.',
  'Identify which changes deliver worthwhile sourcing at a sustainable cost.', 'Changing the approved study or claiming a cheap request proves a profitable service.')
n('08.09', 'P4', 'Retest current repairs in an authorised finite case; rehearse outages, restarts and busy periods.',
  'Expose failures that interrupt buyer work before a shared pilot.', 'Treating offline checks or an earlier passing case as current full-service proof.')
n('08.10', 'L5', 'Keep training for the later capstone; first fix evidence, instructions and workflow.',
  'Reserve training for a persistent specific error that simpler changes cannot fix.', 'LoRA/SFT/DPO now or training to refresh supplier facts.')
n('08.11', 'L2', 'Keep one generation model instead of loading and evicting several models automatically.',
  'Avoid model-loading delays and another source of serving failures.', 'Dynamic model swapping until several necessary models justify it.')
n('08.12', 'L1', 'Choose the host first; test pause/restart only if its billing controls make it useful.',
  'Could reduce paid idle time when demand is intermittent.', 'Pause automation without real savings or acceptable first-buyer waiting.')
n('08.13', 'P3', 'Set concurrent-buyer limits from useful completed work and allow room for failures.',
  'Make busy-period promises consistent with actual service capacity.', 'Running capacity permanently at its apparent maximum or claiming a measured limit now.')

n('09.01', 'L2', 'Establish single-model quality and full-case cost before selecting models automatically.',
  'Avoid extra calls and incorrect model choices without an established benefit.', 'A classifier or router until it beats the full single-model baseline.')
n('09.02', 'L1', 'If class tests use full model copies, use simple sharing before smart cache-aware routing.',
  'Measure whether choosing a different copy can actually improve time or cost.', 'Dynamo routing without several copies and a measured queue/reuse problem.')
n('09.03', 'L1', 'Record demand and startup times before predicting rushes or automatically scaling pools.',
  'Avoid idle bills or capacity arriving after buyers have already waited.', 'Predictive fleet scaling until recurring demand defeats simpler management.')
n('09.04', 'P4', 'Finish reviewed deployment, backup and recovery scripts with named human owners.',
  'Make routine operation repeatable and reduce reliance on memory.', 'An autonomous agent with authority to change infrastructure.')

n('10.01', 'P2', 'Set internal pilot targets for usable completion and waiting; record every miss.',
  'Prioritise delays and failures that matter to buyers.', 'Contractual availability promises before operating evidence supports them.')
n('10.02', 'P3', 'Test existing timeouts and retries; close demonstrated overload and dependency-failure gaps.',
  'A broken dependency is less likely to stall every buyer or multiply charges.', 'Blind retries or another failure-control layer without a demonstrated gap.')
n('10.03', 'P4', 'Prove one reproducible pilot-host setup and restore process; use Terraform if it helps.',
  'Recreate or recover Saqr without depending on one person’s memory.', 'Terraform as a mandatory purchase or a second competing setup method.')
n('10.04', 'L4', 'Keep one deployment method; consider Pulumi only if it offers a concrete team advantage.',
  'Avoid migration and duplicate setup maintenance during the pilot.', 'Adding Pulumi alongside another working setup tool.')
n('10.05', 'P4', 'Rehearse changed configuration, revoked permissions and work performed after the backup.',
  'Recovery cannot silently lose newer work or restore outdated access.', 'Restoring an older database over later actions and usage.')

n('11.01', 'P2', 'Join model, search, storage, hosting and operating costs; label estimates and unknowns.',
  'Price Saqr using the cost of delivering a case.', 'Calling free API access a zero-cost commercial service.')
n('11.02', 'T1', 'Compare online and GPU costs with explicit demand, startup, idle-time and operating assumptions.',
  'Choose hosting that fits plausible customer usage and pricing.', 'Declaring GPUs cheaper from class access or busy-device timings alone.')
n('11.03', 'P2', 'Use existing per-role records to count repeated instructions, repairs and retries per useful case.',
  'Locate costly loops before reducing evidence or agent work.', 'Optimising one call while ignoring extra failures and corrections.')
n('11.04', 'T1', 'Compare one supported change at a time; score answer quality and the full case cost.',
  'Reject savings that create weaker buying decisions or more rework.', 'Several simultaneous optimisations or reporting only successful runs.')
n('11.05', 'P2', 'Keep deterministic case caps; add useful buyer/team forecasts and spending alerts.',
  'Give buyers and operators a clear action before excessive spending.', 'An autonomous cost agent or a claim that case limits cap the cloud bill.')

n('12.01', 'P4', 'Name human owners for deployment, incidents, reliability and cost using existing controls.',
  'Conflicting operating priorities have accountable owners and approval limits.', 'Three extra sourcing agents copied from the lecture’s operating personas.')
n('12.02', 'P5', 'Test changing briefs, quotes and evidence while other agent work is still running.',
  'An outdated agent proposal cannot authorise a current commercial action.', 'Another arbitration framework before checking the native version guards.')
n('12.03', 'P5', 'Check mandatory gates and current evidence before applying buyer weights to eligible offers.',
  'Explain why an offer is eligible and preferred; unknown proof stays unknown.', 'A low price compensating for a failed or unproven mandatory condition.')
n('12.04', 'P5', 'Carry existing mandates into Outlook exchanges and buyer approval of material changes.',
  'Reduce repetitive correspondence without surrendering commercial authority.', 'Asking permission for every routine exchange or allowing autonomous commitments.')

n('13.01', 'P5', 'Finish handoffs, Outlook monitoring/replies, bounded negotiation and the buyer communication dashboard.',
  'Delegate the case through an approved award or rejection message.', 'Treating a mailbox connection as proof that the whole negotiation journey works.')
n('13.02', 'P5', 'Keep native case permissions; test malicious supplier content and each new integration boundary.',
  'Protect buyer information and prevent unauthorised actions or cross-case disclosure.', 'Instructions in supplier documents granting tool authority or access.')
n('13.03', 'P1', 'Retest the current complete-review repair; independently check conclusions against original sources.',
  'Make recommendations inspectable while exposing uncertain or stale support.', 'Treating AI review as independent truth or uncertainty as supplier qualification.')
n('13.04', 'P5', 'Finish pause/takeover, exception handling and final messages bound to current buyer approval.',
  'Give buyers visibility and control while routine exchanges run within limits.', 'Stale approvals authorising sends or uncertain sends being repeated blindly.')
n('13.05', 'P1', 'Compare supported outcomes, buyer effort, waiting and full cost with a credible simpler baseline.',
  'Find which agents and NLP improvements earn their maintenance cost.', 'Claimed savings without evidence or excluding failed and unfinished cases.')

n('14.01', 'P4', 'Prepare normal, busy and failure/recovery demonstrations plus the agreed two-GPU work.',
  'Expose operational limits before promising a live service.', 'An invented Week 14 rubric or simulated mail presented as live communication.')
n('14.02', 'P1', 'Keep a short record of each addition, its value, simpler alternative and remaining evidence.',
  'Explain to Manzoor why the product uses or defers each course concept.', 'A claim that every lecture tool belongs in the startup.')

# Latest other-chat work is read-only evidence. No model run is made by this review.
CURRENT_SOURCE = (
    'docs/governance/implementation/research-completion-repair-2026-10-22/VERIFICATION.json',
    'Latest completion repair: offline proof, fresh full completion still unproven',
)
LATEST_IDS = '01.01 08.07 08.09 12.02 12.04 13.01 13.03 13.05 14.01'.split()
CURRENT = {
    '01.01': ('Earlier handover and durable case controls work; the latest real run completed review, then stopped before correction.',
              'The newest completion repair is offline-checked; a fresh full review/correction and five-agent outcome remain unproven.',
              'Saved cases and earlier handover; the latest test reviewed the report but stopped before correction.',
              'Newest repairs need a fresh successful test; the full five-agent journey is unfinished.'),
    '08.07': ('Hybrid retrieval, applied TinyBERT and requirement screening ran; the latest real review settled all 28 items.',
              'That run stopped before correction; newest repair has offline proof only and independent ranking-quality evidence is missing.',
              'Search, vectors, reranking and requirement checks have run in real research tests.',
              'A successful latest-fix completion and independent proof that ranking improves sourcing.'),
    '08.09': ('The latest real run settled 28 review items and stopped before correction; the latest capacity/status/time repairs passed offline checks.',
              'Fresh real-model completion, shared-load and target-recovery evidence are missing.',
              'The latest test completed report review, then stopped before correction; repairs passed offline checks.',
              'A fresh successful full test, plus outages, restarts and busy-period checks.'),
    '12.02': ('Current-version, access and freshness guards exist; the latest completion repair also preserves concurrent buyer controls.',
              'The newest repair is offline-checked; scored concurrent outcomes and full current completion remain unproven.',
              'Version and freshness checks; the newest offline repair preserves concurrent buyer controls.',
              'Measured outcomes when buyer changes and agent work overlap.'),
    '12.04': ('Mandates, buyer gates, sandbox correspondence and an earlier research handover exist.',
              'The latest real run stopped before correction; live Outlook and end-to-end authority handling remain unvalidated.',
              'Buyer mandates, approval gates, sandbox messages and an earlier research handover.',
              'A passing latest-fix completion and controlled live Outlook exchanges.'),
    '13.01': ('Research, qualification and quotation tools exist; the latest real research run stopped before correction.',
              'Full live five-agent completion, Outlook monitoring/replies and bounded live negotiation remain unfinished.',
              'Research, qualification and quotation tools; shared saved-case controls.',
              'The complete live journey, Outlook exchanges and buyer-approved final messages.'),
    '13.03': ('Complete report review settled 28 items in the latest real test; the subsequent correction-capacity and uncertainty repairs passed offline checks.',
              'A fresh successful latest-version correction/review and independent sourcing-quality evidence remain missing.',
              'Original sources and review checks; the latest test reviewed all 28 report items.',
              'Successful completion after the newest repairs; independent quality checks. AI review can still be wrong.'),
    '13.05': ('Regression/evaluation tools and real failed/partial trials exist; newest completion repairs have offline evidence.',
              'Independent relevance, full-case buyer benefit, paid operating cost and target operating acceptance remain unproven.',
              'Tests, comparison tools and honest records of incomplete real trials.',
              'Independent answer quality, full-case buyer benefit and realistic paid operating evidence.'),
    '14.01': ('Real partial trials, local controls and newest offline repairs are inspectable; the latest real run stopped before correction.',
              'No complete normal/busy/failure five-agent pilot; the detailed Week 14 lesson remains unavailable.',
              'Recorded real trials, saved progress and offline repair checks.',
              'A full normal/busy/failure demonstration; detailed Week 14 requirements need confirmation.'),
}

assert set(CURRENT) == set(LATEST_IDS)
assert len(NOTES) == 80
assert all(len(v['action'].split()) <= 28 and len(v['value'].split()) <= 24
           and len(v['leaveOut'].split()) <= 25 for v in NOTES.values())
