"""Plain-English reading layer over the preserved technical map.

Recorded build results are dated evidence; this review runs no new trial.
Have/need use the current recorded checkpoint. Next/done are conditional work.
Personal choices and product behavior are untouched.
"""
PLAIN = {}

def c(key, explanation, have, need, next_step, done, gain, cost, worth):
    assert key not in PLAIN
    PLAIN[key] = dict(explanation=explanation, have=have, need=need,
                      next=next_step, done=done, gain=gain, cost=cost, worth=worth)

# Week 1
c('01.01', 'The checks around an AI request: prepare its information, run it, check the answer and save progress.',
  'Saved cases and action records; an earlier handover passed, but the latest research test is Blocked.', 'A complete case through supplier replies and the buyer’s decision.',
  'Connect the existing steps, email exchanges and buyer approvals.', 'An authorized pilot finishes the journey; interruption tests pause or stop with clear reasons and saved progress.',
  'A buyer can delegate a case and return later.', 'Connecting steps and handling exceptions takes work.', 'The buyer needs the whole sourcing task completed.')
c('01.02', 'How a language model reads small pieces of text, uses surrounding information and writes an answer.',
  'An online language model and local search models.', 'Checks that long briefs and quotes retain every important requirement.',
  'Check document size limits and test long briefs and quotations.', 'Required conditions survive, or the missing part is clearly reported.',
  'Protect required facts in long documents.', 'Learning and checking take time; rebuilding a model is unnecessary.', 'Choosing document limits and preparing model inputs.')
c('01.03', 'A model first reads the request, then writes the answer. Either part can cause a long wait.',
  'Total model-call and search timings.', 'A clearer breakdown of where buyers wait.',
  'Separate waiting, search and model-call time; use internal timings only where available.', 'A slow case can be traced to a stage; hidden timings stay labelled unknown.',
  'Improve the stage that actually causes delay.', 'The model provider may hide some timings.', 'Before changing software settings or buying hardware.')
c('01.04', 'Keep a model’s earlier reading work so identical instructions do not need to be processed again.',
  'Repeated instructions and checks that evidence is current.', 'A supported model-server setup and an off/on comparison showing whether reuse helps.',
  'Compare repeated requests with this reuse switched off and on, if supported.', 'The comparison records waiting, memory and answer checks, including no benefit.',
  'Repeated instructions may take less processing.', 'Reuse needs memory and separation between buyers’ information.', 'Test when instructions repeat; adopt reuse only if waiting improves without crossing access boundaries.')
c('01.05', 'Two GPUs—processors used for AI—can run separate model copies or share the work of one model.',
  'Local search and an online language model.', 'The planned two-GPU setup and its results.',
  'With Manzoor, choose a model that fits and compare feasible serving setups.', 'The report records fit, quality, waiting and resource use; production hosting remains a separate choice.',
  'Learn what the second GPU actually contributes.', 'Setup and communication between devices take resources.', 'The class test answers a clear fit or capacity question.')
c('01.06', 'Count work that is both correct and finished in time, rather than counting answers or words alone.',
  'Timings, attempts, failures and incomplete-case records.', 'A scored measure of useful, timely case completion.',
  'Define acceptable answers and waiting, then score completed and unfinished cases.', 'The report separates correct/on-time, late, failed and incomplete outcomes.',
  'Measure outcomes that matter to buyers.', 'Realistic examples need human checking.', 'Before promising speed or service capacity.')
c('01.07', 'Record which model, instructions, data and software produced each result so changes can be compared.',
  'Version records, saved settings and run evidence.', 'Updated comparison records after changes.',
  'Link each comparison to its exact inputs and software version.', 'A result can be repeated and traced to the version that produced it.',
  'Understand why a change helped or harmed results.', 'Keeping records current takes work; a separate tracking service adds optional upkeep.', 'Keep simple version records now; add a tracking tool when files become hard to compare or share.')

# Week 2
c('02.01', 'The model, long documents and simultaneous requests all compete for limited GPU memory.',
  'An online model and local search.', 'Class hardware specifications and memory measurements.',
  'Test realistic document lengths and overlapping requests after checking model fit.', 'A table records memory, failed settings and the workload that fits.',
  'Avoid a setup that cannot handle real quotations.', 'Longer documents and more requests require more memory.', 'Choosing the class model and request limits.')
c('02.02', 'Let several requests share the model processor, adding new requests as earlier ones finish.',
  'Grouped local search work and bounded queues.', 'A measured comparison for the language model.',
  'Compare the model server’s existing request-grouping settings under realistic load.', 'Results show completed work, individual waits, memory use and failures.',
  'Potentially serve more buyers with the same equipment.', 'More shared work can make an individual buyer wait longer.', 'Test overlapping requests; keep settings that improve useful completion within acceptable waiting times.')
c('02.03', 'Manage temporary model memory in blocks instead of reserving one large chunk for each request.',
  'Working model calls and local search.', 'Confirmation and measurements of this model-server feature.',
  'Check server support first; use its existing feature if available and measure what workload fits.', 'Support and capacity are recorded, or the feature is marked unavailable.',
  'More requests may fit in available memory.', 'The benefit depends on the model, server and workload.', 'The class server supports it; do not build your own version.')
c('02.04', 'Reuse an unchanged opening part of a request while still supplying the latest document or supplier terms.',
  'Checks for changed evidence, dates and access.', 'An off/on comparison of repeated model inputs, including changed facts and no improvement.',
  'Reuse the shared off/on test with long quotes and changed requirements.', 'Changed facts reach the model and the comparison records waiting and memory.',
  'Less repeated reading of stable instructions.', 'Long quotes still consume memory; reuse does not verify facts.', 'Test repeated inputs with changed facts; adopt only if waits improve and current-evidence checks still hold.')
c('02.05', 'The engine generates answers; the serving runtime manages model workers, requests and hardware.',
  'Saqr coordinates cases and calls an online model; it has no owned model-serving fleet.', 'Named operating and recovery duties for both the application and model serving.',
  'List who runs and repairs the app, database, queues and model service.', 'Every outage has an owner and a usable recovery step.',
  'Know who fixes each part when it fails.', 'Running your own model creates extra operating duties.', 'Preparing a real deployment or shared pilot.')
c('02.06', 'A larger model-serving system sends requests to different workers and moves memory or capacity between them.',
  'One case coordinator and a simple model connection.', 'No demonstrated need for a larger serving system.',
  'Defer this stack; revisit only when several model-serving groups are genuinely needed.', 'The reason to defer and the condition for reconsidering are recorded.',
  'Could coordinate a future, larger model service.', 'More components to install, connect and repair.', 'Several serving groups have a measured coordination problem.')
c('02.07', 'Keep a timeline of requests, waits, failures and charges so you can explain what happened.',
  'Saved action, search, timing and model-usage records.', 'One joined view; some provider timings and costs remain unknown.',
  'Join existing records into a readable case timeline with useful alerts.', 'A slow or failed case is explainable without exposing private text.',
  'Find failures and expensive repeated work.', 'Records need storage, privacy controls and maintenance.', 'An operator needs to diagnose delays, failures or costs.')

# Week 3
c('03.01', 'Compare model-serving options using the same tasks and clearly record anything that differs.',
  'Working online-model calls and an existing model interface.', 'A repeatable class-versus-online-service comparison.',
  'Prepare matched sourcing tasks, answer checks and run settings for the class endpoint.', 'Quality, waits, errors and cost assumptions are recorded; different models are identified.',
  'Choose hosting from evidence.', 'Different models or task sets can make comparisons misleading.', 'Before selecting production hosting.')
c('03.02', 'Observe how the model reuses memory and what happens when requests no longer fit.',
  'Bounded local search and model calls.', 'GPU memory-pressure measurements.',
  'Reuse the memory test; vary one setting and record supported memory counters.', 'The report explains failures, interruptions and repeated processing.',
  'Find whether memory pressure causes delays.', 'Too many simultaneous requests may still exhaust memory.', 'The class setup shows memory-related failures or repeated work.')
c('03.03', 'Read long inputs in smaller portions while continuing to answer other requests.',
  'Limits on current calls and local search batches.', 'A measured language-model scheduling comparison.',
  'Test short and long requests together using supported server settings.', 'The report shows who waits longer or less and which settings meet quality needs.',
  'Keep short buyer interactions responsive.', 'Helping one request can slow another.', 'Test mixed request lengths; keep settings that improve the balance of waiting and useful completions.')
c('03.04', 'Automatically reuse earlier processing when a new request begins with exactly the same text.',
  'Shared instructions and separation of case evidence.', 'An off/on comparison showing whether repeated inputs reduce overall waiting.',
  'Run the shared reuse-off/on comparison with current evidence supplied separately.', 'Waiting, resources and answers are checked, even if there is no improvement.',
  'Avoid repeating identical model reading work.', 'Unique inputs gain little; reuse needs memory and isolation.', 'Test repeated instructions; keep reuse only if the benefit justifies memory and separation work.')
c('03.05', 'Prepare a model in a form that supported software can run more efficiently.',
  'A working local evidence scorer using an optimized model file.', 'Continued scorer checks; main-model conversion is optional unless measurements justify it.',
  'Keep the scorer; test another conversion only if measurements identify a slow stage.', 'Existing checks pass; any conversion has a fair quality and resource comparison.',
  'Retain working local scoring; target any further speed work at a measured delay.', 'Scorer checks need upkeep; optional conversions add compatibility and maintenance work.', 'Keep the scorer now; convert the main model only when measured savings preserve required answer quality.')
c('03.06', 'Try short and long requests, alone and together, and measure how long people actually wait.',
  'Individual search and whole-call timings.', 'Realistic load, waiting distributions and model-output timing results.',
  'Use one shared test set with varied input sizes and simultaneous requests.', 'Normal/busy results include failures and unfinished work; unavailable timings stay unknown.',
  'Estimate useful capacity and buyer waiting.', 'Load tests consume resources; a fast search is not a fast complete case.', 'Before promising service capacity.')

# Week 4
c('04.01', 'Keep managing a purchasing case separate from managing the machines that generate model answers.',
  'A case coordinator and replaceable model connection.', 'Named application and model-hosting duties, without assuming a larger serving system.',
  'Document the app-to-model boundary and who operates each side.', 'Case recovery and model hosting have clear, separate responsibilities.',
  'A simpler system with clear ownership.', 'An online provider creates dependency; self-hosting creates operating work.', 'Now; add a larger platform only for a demonstrated need.')
c('04.02', 'Send a request to a model copy that has useful earlier processing, unless its queue makes waiting worse.',
  'One configured generation route.', 'Separate model-copy routing measurements.',
  'Defer smarter routing; first compare separate copies using simple request distribution.', 'Reconsider only when several copies exist and queue/reuse measurements justify it.',
  'May avoid repeated reading across model copies.', 'A useful cached result may sit behind a long queue.', 'Separate copies and repeated inputs show a clear routing benefit.')
c('04.03', 'Use different model-serving groups for reading requests and writing answers.',
  'An online-model baseline and long research inputs.', 'No selected split or measured reason to add one.',
  'Defer the split until model fit and measured interference justify a supported test.', 'Any later comparison includes transfer time, waits and resources, including worse results.',
  'May stop long inputs delaying other answers.', 'Moving model memory and running extra groups can outweigh savings.', 'A simpler setup has a measured problem this split can address.')
c('04.04', 'Move a model’s temporary reading memory between workers when a chosen distributed setup needs it.',
  'Saved supplier evidence; this is different from model reading memory.', 'No selected setup needing these transfers.',
  'Defer a transfer layer; use supported tools only if a chosen class design needs it.', 'A later test demonstrates transfers and failures, or marks the feature unsupported.',
  'Enables a model-serving design that needs shared processing.', 'More compatibility, privacy and failure handling.', 'The selected design actually requires transfers.')
c('04.05', 'Decide how many model workers to run, where to place them and when to add or remove them.',
  'Workers with fixed limits, deadlines and saved case controls.', 'No demonstrated need for automatic fleet management.',
  'Keep simple capacity management; revisit automation when actual demand exceeds it.', 'A later comparison includes startup delay, waiting and idle resources.',
  'Could adjust owned capacity as demand changes.', 'Extra controllers and bad demand guesses can waste resources.', 'Measured demand cannot be handled simply.')
c('04.06', 'Check how the application reacts when its model service fails or many requests arrive together.',
  'Saved progress, recovery controls and records of uncertain charges.', 'Repeated recovery in the target environment.',
  'Rehearse interruptions and recovery; fix only the gaps those rehearsals expose.', 'Work resumes or stops clearly without losing charges or blindly repeating actions.',
  'Recover cases without duplicate external actions.', 'Recovery must reconcile saved state and uncertain work.', 'Before live buyer or supplier use.')

# Week 5
c('05.01', 'Learn whether the GPU’s memory, calculation speed or connection to another GPU limits the chosen model.',
  'Local processor measurements and comparison tools.', 'The class model and GPU measurements.',
  'Record model size, available GPU memory and supported device connections.', 'The hardware record explains which proposed comparisons are feasible.',
  'Choose experiments that can actually run.', 'Measuring hardware creates no buyer feature by itself.', 'Before choosing a model or serving setup.')
c('05.02', 'In serving, run a full model copy on each GPU so the copies can answer different requests.',
  'One online generation model and finite case limits.', 'A capacity comparison with two copies, only if the model fits each GPU.',
  'If the model fits each GPU, compare one copy with two simply routed copies.', 'The report compares completed work, waits and resources; single-answer speedup is not assumed.',
  'Could serve more buyers at once.', 'Each copy needs its own memory and request routing.', 'Test if the model fits each GPU; keep two copies only if useful capacity justifies extra resources.')
c('05.03', 'Place successive stages of one model on different GPUs and pass work between them.',
  'Separate buying stages, not a model split across devices.', 'No justified model-stage split or measurements.',
  'Defer this split unless a chosen model requires it and the server supports it.', 'A later report compares fit, transfer time and idle stages with a simpler feasible setup.',
  'May fit a model across devices.', 'Transfers and waiting between stages can slow answers.', 'The model needs the split or a measured benefit justifies it.')
c('05.04', 'Choose one model-serving program or request policy and compare it with another under the same workload.',
  'One online baseline and tools for comparisons.', 'A focused class comparison agreed with Manzoor.',
  'Choose one question and change one engine setting or request policy.', 'The result can be attributed to that change rather than several simultaneous changes.',
  'Learn which setting helps Saqr’s workload.', 'Testing every policy uses class time and blurs causes.', 'One measured problem gives the comparison a clear purpose.')
c('05.05', 'Choose whether work runs in arrival order, shortest first, by importance or by deadline.',
  'Job queues, worker locks and fixed job limits.', 'Evidence of buyer waiting and fairness under load.',
  'Measure waits; add simple priority only when needed, without starving longer work.', 'Short and long jobs receive acceptable service, or the simpler policy is retained.',
  'Quick buyer actions need not wait behind long jobs.', 'Priority can leave some work waiting indefinitely.', 'Queue measurements show a real fairness problem.')
c('05.06', 'Automatically change how requests share the model processor when demand or waiting changes.',
  'A case-context controller; it does not control GPU request groups.', 'A demonstrated problem with fixed serving settings.',
  'Defer automatic adjustment; first measure simple fixed settings.', 'A later test checks both benefit and unstable behavior before adoption.',
  'Could adapt serving to changing demand.', 'Feedback rules need tuning and can behave unstably.', 'Fixed settings repeatedly miss an agreed target.')

# Week 6
c('06.01', 'In a model split into stages, find where one GPU waits because another stage is slower.',
  'Recoverable application steps, not a multi-stage model.', 'A selected model pipeline to measure.',
  'Measure stage waits only if a model-stage split is selected.', 'The report identifies transfer delays and idle stages, or marks the test unnecessary.',
  'Find wasted time in a necessary model split.', 'An unnecessary split creates its own delays.', 'Pipeline serving is genuinely selected for class.')
c('06.02', 'Split calculations inside one model layer across GPUs, which must repeatedly communicate.',
  'Local search plus the online generation model.', 'A supported class split and its measurements.',
  'Test a supported two-GPU split only for a real fit or memory question.', 'Fit, answer checks, waiting and communication costs are recorded; infeasible baselines are identified.',
  'May fit a model or free memory for requests.', 'Communication can erase the benefit of a second GPU.', 'The model, software and GPU connection support a justified test.')
c('06.03', 'Some models choose among internal expert networks; those experts may run on different devices.',
  'Five buying roles and an online model; these are different kinds of specialists.', 'No selected expert-distribution setup.',
  'Learn the distinction; test expert distribution only if the chosen class model requires it.', 'The model’s design and feasibility are recorded; an irrelevant test is left out.',
  'Understand what the selected model needs.', 'Moving expert work adds communication and setup.', 'A supported model and class question require it.')
c('06.04', 'Combine several ways of splitting a model to suit the available devices and their connections.',
  'A simple online-model connection and local search.', 'No justified need for combined splitting methods.',
  'Defer a combined setup unless model size or measured demand requires it.', 'The reason to defer and a concrete trigger for reconsidering are recorded.',
  'Could support a future model needing a complex split.', 'More combinations make setup and fault-finding harder.', 'A simpler supported setup cannot meet the need.')
c('06.05', 'Find the slow part, then check whether a smaller-number format can run it faster without harming answers.',
  'Fixed model files and existing consistency/resource checks.', 'Measured model-speed and answer-quality comparisons.',
  'Measure first; compare one lighter model format only for an identified problem.', 'Required facts remain correct and the resource/waiting effects are recorded.',
  'Spend effort on a real bottleneck.', 'Profiling and answer checks take work; lighter formats can change extracted facts or rankings.', 'Measure now; adopt a lighter format only when measured savings preserve required answer quality.')

# Week 7
c('07.01', 'Assigning GPUs, routing requests and deciding the next model work are three separate scheduling decisions.',
  'Case queues, job locks and separate worker modes.', 'Clear buyer-waiting and model-capacity limits.',
  'Show where a case is waiting and which component sets its limit.', 'An operator can explain the wait without adding a cluster-management system.',
  'Explain and manage waiting at the correct layer.', 'Several queues can each add delay.', 'Preparing shared use and measuring class-model limits.')
c('07.02', 'Share a GPU by taking turns, running workloads together, or using supported hardware partitions.',
  'Local CPU search and online generation.', 'No established need for shared GPU tenancy.',
  'Defer GPU sharing until a real need and compatible hardware exist.', 'A later test checks interference and separation of users before shared use.',
  'Could use otherwise idle GPU capacity.', 'One job may slow another or weaken separation.', 'Sharing solves a demonstrated problem.')
c('07.03', 'Set limits and decide whether new work should start, wait or be refused.',
  'Case budgets, deadlines and controls on admitted work.', 'Fair limits and visible waiting for several buyers.',
  'Complete buyer/team limits and clear waiting or overload messages.', 'Concurrent cases respect buyer/team limits, show waiting or refusal, and cannot consume another buyer’s budget.',
  'Protect buyers from each other’s heavy workloads.', 'Some work must wait or be refused.', 'Before a multi-buyer pilot.')
c('07.04', 'Stopping Saqr may not stop a model request that the provider has already accepted.',
  'Pause/cancel records and known or uncertain charges.', 'Clear in-progress status and checked retry decisions.',
  'Stop new work, show what is still running and check uncertain sends/calls before retrying.', 'Stopping cannot erase charges or blindly repeat uncertain work.',
  'Buyers can stop a case without losing its history.', 'Remote work or charges may continue after cancellation.', 'Now; make the limits of cancellation visible.')
c('07.05', 'Some jobs need several suitable GPUs at the same time; scattered free space may not be enough.',
  'Application jobs with fixed limits and simple worker controls.', 'No product job-placement problem requiring a special multi-device scheduling tool.',
  'Defer special placement tools until competing multi-device jobs create a real problem.', 'Any later test demonstrates placement and fairness on that actual workload.',
  'Could coordinate larger multi-device jobs.', 'Another scheduling system must be operated.', 'Simple device allocation stops being sufficient.')

# Week 8
c('08.01', 'Separate the software that runs the model, its request interface, the hosting service and each running copy.',
  'Working online calls and local search models.', 'A validated class setup and a production-hosting decision.',
  'Compare feasible hosting choices and name who runs and supports each part.', 'The chosen arrangement has evidence for its limits, privacy and full cost.',
  'Choose hosting that fits the product.', 'Online providers create dependency; owned hosting creates operating work.', 'Class results and buyer needs support the choice.')
c('08.02', 'Check whether a service is alive, ready to work and able to finish safely before shutdown.',
  'Application health checks and workers with fixed limits.', 'Target checks for model readiness and safe shutdown.',
  'Stop new work when dependencies are unready and preserve ongoing cases during shutdown.', 'Outage/startup/shutdown rehearsals keep saved cases and usage records intact.',
  'Avoid accepting work that cannot finish safely.', 'Incorrect checks can block useful work or trigger needless restarts.', 'Deploying to the chosen target environment.')
c('08.03', 'Starting a model can take time; keeping it ready reduces waiting but may cost money while idle.',
  'Local model reuse and call timings.', 'Cold/warm model waits and paid idle-cost measurements.',
  'Measure startup and ready-state requests in the shared class comparison.', 'The report records first-request waits and explicit idle-cost assumptions.',
  'Know the cost of faster first responses.', 'Always-ready capacity can cost money without serving buyers.', 'Test before choosing readiness settings; pay for idle capacity only when faster first responses justify its cost.')
c('08.04', 'Release a new version to limited users, check it, and return to the old version if necessary.',
  'Version records, controlled activation and local recovery.', 'A rehearsed target release and return-to-old-version procedure.',
  'Complete one simple staged release and recovery method; test copies must not send supplier messages.', 'A bad release can be contained without losing cases or duplicating messages.',
  'Reduce the impact of a bad update.', 'Running old and new versions together uses resources.', 'Before real buyers depend on updates.')
c('08.05', 'Choose different models for different tasks, or try a stronger model when the first attempt is inadequate.',
  'One generation model plus separate search models.', 'No measured reason yet for extra model choices; compare them before any adoption.',
  'Defer model routing until the single-model quality and full cost are established.', 'Any later test includes wrong choices, second attempts, waiting and total cost.',
  'A cheaper model might handle simple tasks.', 'Wrong routing and extra attempts can erase the saving.', 'A bounded comparison shows lower total cost with acceptable answers.')
c('08.06', 'Reuse earlier work only when the information, access rights and request are still valid.',
  'Checks on stored evidence, changed access and freshness.', 'Verify existing cache safeguards; whole-answer reuse remains optional and unproven.',
  'Keep existing safeguards; consider answer reuse only for stable, low-risk material.', 'Changed prices, requirements or permissions cannot reuse an outdated answer.',
  'Avoid doing valid work again.', 'Similar wording can hide different facts or access rights.', 'Keep guarded reuse now; reuse whole answers only for stable, low-risk material with measured benefit.')
c('08.07', 'Find relevant evidence, put the useful parts first and fit them into the model’s input.',
  'Local word-and-meaning search, second ranking and early must-have checks ran in the latest blocked research test.', 'Independent checks of whether ranking improves sourcing answers, and a passing current handover.',
  'Use human-checked examples to compare the existing search and ranking stages before changing them.', 'A repeatable report shows relevant evidence, missed requirements, waiting and cost.',
  'May find useful evidence that word matching misses.', 'Extra ranking adds processing; shorter inputs can lose required facts.', 'Checked examples show worthwhile quality, waiting and cost.')
c('08.08', 'Reduce cost only while the answers remain good enough and finish within the agreed time.',
  'Usage records and the approved four-version study plan.', 'Execution of the planned 240 runs and full outcome costs.',
  'Prepare scored cases and full costs; run the approved study when data and the model service are ready.', 'Results compare errors, interventions, waiting and full cost; unfinished runs are not reported as results.',
  'Find whether useful sourcing can support a viable service.', 'Cheap calls can lead to costly corrections and human review.', 'You need evidence of both usefulness and realistic operating cost.')
c('08.09', 'Watch the whole request path and deliberately test slow services, busy periods and failures.',
  'Saved activity records; the latest real-model test blocked on invented IDs and a timeout.', 'A passing retest of the later offline fixes, plus recovery and busy-period measurements.',
  'Use existing records to explain the failure; retest the latest fixes when authorized and rehearse interruptions.', 'Outcomes explain what happened without unsafe retries or private-text exposure.',
  'Find and explain failures before they repeat.', 'Monitoring and failure tests need upkeep and private-data protection.', 'Before several buyers share a pilot.')
c('08.10', 'Train a small add-on to change how an existing model handles a particular task.',
  'The base model and evidence/instruction improvements.', 'No current training requirement; a later study needs persistent mistakes and separate test examples.',
  'Keep training for later capstone work, only for mistakes that better evidence and instructions do not solve.', 'A later comparison uses separate test examples; training is never treated as refreshed supplier evidence.',
  'Could improve a stable task the model repeatedly gets wrong.', 'Training examples, evaluation and add-on upkeep take substantial work.', 'Persistent task mistakes justify later specialization.')
c('08.11', 'Let several models take turns using the same serving memory instead of keeping all of them loaded.',
  'Local search models and one online generation model.', 'No demonstrated need for dynamic generation-model swapping.',
  'Defer swapping until several justified models create measured idle-memory waste.', 'A later comparison includes loading waits, memory use and competing requests.',
  'Could share capacity among rarely used models.', 'Loading and evicting models can slow buyers.', 'Several necessary models waste enough idle capacity to justify it.')
c('08.12', 'Pause or release idle model capacity and accept a longer wait when it starts again.',
  'Online calls and limits on local work.', 'A chosen host with useful pause/billing controls.',
  'Defer until a host is chosen; then compare pause/resume waiting and actual paid charges.', 'The report can show savings, no saving or unsupported controls; free class access proves no commercial saving.',
  'Might avoid paying for unused capacity.', 'Starting again delays buyers; the bill may not fall.', 'The host supports it and real savings justify the extra waiting.')
c('08.13', 'Choose how many buyers the service can handle while keeping spare capacity for bursts and failures.',
  'Usage, failure and incomplete-case records.', 'Measured buyer concurrency and spare model capacity.',
  'Create a pilot-capacity sheet from useful completion and waiting measurements.', 'The chosen limits meet declared targets and distinguish collection limits from model capacity.',
  'Set credible limits for shared use.', 'Spare capacity costs resources; too little creates long queues.', 'Planning the pilot’s supported workload.')

# Week 9
c('09.01', 'Choose which language model should answer each request.',
  'One configured generation model behind a replaceable connection.', 'No measured need for model selection; compare against one model before adoption.',
  'Defer a model router until one model’s quality and full costs are understood.', 'A later comparison records each model choice, extra attempt, error, wait and total cost.',
  'Simple tasks might use a cheaper model.', 'More models and wrong choices add testing and operating work.', 'A task comparison proves a worthwhile overall improvement.')
c('09.02', 'Choose which running copy of the same model should answer, using its queue and reusable prior work.',
  'One generation route and saved research workloads.', 'Separate-copy routing measurements.',
  'If class model copies are selected, use simple distribution; defer smarter selection until measurements justify it.', 'Later traces show which copy ran each request and whether waiting or reuse improved.',
  'Could reduce repeated processing across copies.', 'Smarter routing adds upkeep and can send work to a busy copy.', 'Several copies exist and measured queues justify it.')
c('09.03', 'Prepare extra model capacity before an expected surge, allowing for the time needed to start it.',
  'Jobs with fixed limits and recorded model-call timings.', 'Measured recurring surges and a reason for automatic scaling.',
  'Defer prediction-based scaling; compare simple capacity rules only after demand is measured.', 'A later report includes startup delays, idle costs and capacity arriving too late.',
  'Could have capacity ready when buyers arrive.', 'Bad forecasts cause idle bills or insufficient capacity.', 'Fixed capacity cannot meet a measured recurring need.')
c('09.04', 'Automate deployment or recovery steps while keeping consequential changes under human approval.',
  'Versioned operating steps and approval boundaries.', 'A rehearsed target deployment and recovery procedure.',
  'Finish reviewed scripts for backup, deployment and recovery; defer an extra AI operations agent.', 'A rehearsed change stops when unapproved and preserves case/usage records on recovery.',
  'Reduce repeated manual operating work.', 'Scripts need writing and rehearsing; an extra AI operator would add outage and billing risks.', 'Simple scripts and clear approval steps can solve the current work.')

# Week 10
c('10.01', 'Measure service performance, set internal targets and distinguish those targets from promises to customers.',
  'Recorded waits, failures and incomplete outcomes.', 'Pilot targets, review periods and a summary of target misses.',
  'Define useful service measures and report when agreed internal targets are missed.', 'The report uses scored outcomes; customer guarantees remain limited to supported evidence.',
  'Focus reliability effort on buyer problems.', 'Stronger promises require more capacity and support.', 'Preparing a pilot; customer guarantees come after repeatable evidence.')
c('10.02', 'Limit waits and retries, temporarily stop calling broken services, and refuse work during overload.',
  'Bounded waits, retries, fallback checks and charge reconciliation.', 'Target failure and overload rehearsals.',
  'Test failures; add missing stop/reject controls only where current behavior is inadequate.', 'Calls stay bounded, progress survives and uncertain external actions are not blindly repeated.',
  'Prevent one failure spreading through the service.', 'Retries increase load; harsh limits may reject useful work.', 'Keep existing controls now; add more only where failure tests show a gap.')
c('10.03', 'Describe infrastructure in reviewed files so an environment can be recreated consistently.',
  'Versioned local deployment recipes.', 'A proven target setup and restore procedure.',
  'Complete one repeatable deployment method; use Terraform only if the host needs it.', 'A reviewed setup recreates a test environment and recovery preserves access and usage records.',
  'Repeat deployments without relying on memory.', 'Infrastructure records, secrets and saved state need care.', 'Keep repeatable deployment now; use Terraform only if the chosen host needs it.')
c('10.04', 'Another way to describe infrastructure, using a programming language instead of a separate configuration language.',
  'One existing deployment approach; no Pulumi setup.', 'No current reason to adopt a second infrastructure tool.',
  'Defer it; choose one approach if a later team/host comparison justifies a change.', 'The decision keeps one supported deployment approach rather than two competing stacks.',
  'Could suit a team’s existing programming skills.', 'Another tool and its saved state add upkeep.', 'It fits the team and host better than the chosen alternative.')
c('10.05', 'Spot changes made outside the approved setup, then recover safely without losing newer work or permissions.',
  'Version checks, recovery controls and usage records.', 'A target change-detection check and restore rehearsal.',
  'Rehearse recovery with changed access, case versions and work completed after backup.', 'Unexpected changes are visible; revoked access is not restored and later work is accounted for.',
  'Recover safely after an unwanted change.', 'An old backup can revive old rights or lose newer updates.', 'Before live use of the target environment.')

# Week 11
c('11.01', 'Different parts of a model request can have different charges; total case cost also includes other services.',
  'Usage, reserved charges and uncertain-charge records.', 'Full case costs including currently unpriced infrastructure.',
  'Join model, search, storage and operating costs; label missing prices as unknown.', 'Known charges match records and free quota is separate from realistic paid operation.',
  'Set prices using the real cost of serving buyers.', 'Prices and usage records need upkeep.', 'Before setting customer prices or claiming a profit margin.')
c('11.02', 'Compare paying per model request with owning or renting GPUs, including idle time and operating effort.',
  'Online-model and local-processor usage records.', 'Measured GPU costs, demand assumptions and a fair comparison.',
  'Use class measurements in a paid-cost comparison sheet with explicit assumptions.', 'Any break-even conclusion states its assumptions or remains unresolved.',
  'Understand which hosting option suits expected demand.', 'Free university access can hide commercial operating costs.', 'Class measurements and realistic paid prices are available.')
c('11.03', 'Several agents and repeated attempts can multiply model input, output, waiting and cost.',
  'Per-attempt and per-stage usage records.', 'Clear per-role and whole-case cost views.',
  'Find repeated instructions or loops before reducing calls or document context.', 'Removed work does not drop mandatory requirements or hide incomplete cases.',
  'Reduce avoidable work in the five-agent journey.', 'Overly tight limits can create more questions or incomplete answers.', 'Measurements identify repetition that can be removed safely.')
c('11.04', 'Compare faster or cheaper settings without forgetting their effect on answer quality and extra corrections.',
  'Existing comparison tools and baseline checks.', 'A one-change comparison of quality, waiting and full cost, including regressions.',
  'Change one setting in the shared benchmark and keep the other conditions fixed.', 'The report isolates quality, waiting and total cost, including worse results.',
  'Choose improvements that remain useful to buyers.', 'Several simultaneous changes hide what caused the result.', 'Test one plausible improvement; adopt it only if benefits remain worthwhile and required facts stay correct.')
c('11.05', 'Use spending limits, forecasts and alerts to control costs; these duties do not automatically need another AI agent.',
  'Fixed case budgets and model/search limits.', 'Buyer/team forecasts, alerts and separate infrastructure estimates.',
  'Complete forecasts and alerts around existing rules; defer an extra cost agent.', 'Known, estimated, free and unknown costs are distinguishable after interruption.',
  'Control case spending and show likely costs.', 'Case limits can stop useful research and do not cap the whole cloud bill.', 'Before several buyers share the service.')

# Week 12
c('12.01', 'Someone must balance keeping the service running, maintaining reliability and controlling cost.',
  'Five buying roles, a case workflow and fixed budget controls.', 'Named operating duties and escalation steps.',
  'Assign deployment, incident, reliability and cost duties to people and existing controls.', 'Each duty has an owner and an approval/escalation boundary.',
  'Clear responsibility when service goals conflict.', 'Owners need time; extra AI roles add calls and coordination.', 'Now; the duties do not require extra sourcing agents.')
c('12.02', 'Two agents may act on different versions of a case; an old proposal must stop when its inputs change.',
  'Version, freshness and current-review checks.', 'Scored simultaneous-agent outcomes and target recovery proof.',
  'Change briefs, quotes and evidence in tests; check that old decisions stop with an explanation.', 'Changed inputs block outdated publication or handover while preserving prior records.',
  'Avoid using a recommendation based on old facts.', 'Rechecking can add delay and buyer questions.', 'Now; a current supported decision justifies the recheck.')
c('12.03', 'Resolve conflicting recommendations using must-have rules and buyer priorities before comparing scores.',
  'Qualification gates, fixed arithmetic and early must-have screening.', 'A complete live offer-to-decision path and missing factual evidence.',
  'Validate the buyer comparison and fill gaps in requirements, weights and score explanations.', 'A low price cannot override a failed/unknown must-have; eligible scores can be reproduced.',
  'Explain why an offer is eligible and preferred.', 'Missing proof can delay a decision or leave no eligible offer.', 'Now; resolve evidence gaps or obtain a buyer-approved requirement change.')
c('12.04', 'Let routine work proceed within agreed limits, while a person approves material changes and commitments.',
  'Buyer mandates, approval gates and test-mode email.', 'A passing current research handover and live email integration.',
  'Connect permitted routine messages and route exceptions or commercial outcomes to the buyer.', 'Routine messages stay within limits; outdated approvals cannot authorize new commitments.',
  'Delegate routine exchanges without losing buyer authority.', 'Too many exceptions return work to the buyer; broad authority risks commitments.', 'Limits and exception tests demonstrate useful, controlled delegation.')

# Week 13
c('13.01', 'A coordinator keeps one sourcing case moving while specialist agents do the relevant parts.',
  'One-Start research and qualification/quotation tools; the latest research case remains Blocked.', 'The full live journey, including supplier email.',
  'Complete handoffs, Outlook replies/monitoring, permitted negotiation and buyer-approved award or rejection notices.', 'An authorized case reaches its final notice with traceable messages and no blind duplicate sends.',
  'A buyer delegates the whole sourcing task.', 'Email delivery, delayed replies and negotiation exceptions need substantial work.', 'It is core product work; deliver it in controlled stages.')
c('13.02', 'Give each agent access only to the information and actions allowed for its role and case.',
  'Case/source access checks, private local processing and offline-checked, public-only error feedback.', 'Broader hostile-input and target-integration checks.',
  'Test hostile documents and wrong-case actions at each new integration.', 'Unauthorized content/actions stay blocked and document text cannot grant permission.',
  'Reduce unauthorized sharing and actions.', 'Stricter checks can block legitimate requests and need maintenance.', 'Before connecting live external services.')
c('13.03', 'Keep the original evidence, its dates and its history, and recheck conclusions when facts change.',
  'Evidence history and report checks; the latest real-model case remains Blocked after invalid IDs and a timeout.', 'A passing real-model run through the latest offline fixes, plus independent answer-quality evidence.',
  'Run a newly authorized case through the existing review and resolve remaining questions using permitted sources.', 'Recommendations show current support or the exact gap; unsupported claims stay unresolved.',
  'Trace decisions and revisit changed supplier terms.', 'Rechecking uses time/storage; model review can still miss errors.', 'Keep the working review and verify its quality on fresh cases.')
c('13.04', 'The buyer sets boundaries for quality, spending and external actions, and can take over exceptions.',
  'Case spending, mandate and private-information controls.', 'Live takeover/escalation and approved final-message checks.',
  'Complete buyer pause/takeover and exception controls; bind final notices to the approved decision.', 'Changed approvals cannot send; the buyer can intervene and notices match the approved outcome.',
  'Routine autonomy with buyer commercial authority.', 'Too many approval requests reduce the time saved.', 'Before live email use; measure how much work returns to the buyer.')
c('13.05', 'Judge the finished sourcing outcome and human effort, not just whether individual software tests pass.',
  'Tests and comparison tools; an earlier real correction passed, while the latest research test is Blocked.', 'Independent quality, full-case buyer benefit and target operating evidence.',
  'Score complete cases, buyer interventions, waiting and full cost against a baseline.', 'The report separates real trials, replays and buyer evidence; unsupported gains remain unclaimed.',
  'Find whether changes actually help buyers.', 'Permitted examples and independent human checking take time.', 'Before claiming quality, efficiency or customer-value improvements.')

# Week 14
c('14.01', 'Demonstrate the system under ordinary work, busy periods and failures, and show its real limits.',
  'Recorded trials and offline repairs; the latest saved research result is Blocked and provisional.', 'A full five-agent load/failure pilot and confirmed Week 14 details.',
  'Prepare the agreed class scenarios, include the two-GPU work and label simulated supplier replies.', 'The demo shows limits/recovery and clearly separates simulated communication from live capability.',
  'Find blockers before a buyer pilot.', 'Rehearsals consume time; simulated mail cannot validate a real mailbox.', 'Preparing the class demonstration; confirm the detailed requirements with Manzoor.')
c('14.02', 'Explain why each chosen technique belongs in Saqr and show the evidence and tradeoffs behind the choice.',
  'Code, saved versions, usage records, trial audits and your decisions.', 'Complete independent-quality, cost and target-recovery evidence.',
  'Keep a short record of chosen work, proof, cost, risks and conditions for reconsidering.', 'Every claim is marked planned, built or validated; proposal changes still await approval.',
  'Defend a focused product and research plan.', 'Records need upkeep; unnecessary tools expand scope.', 'Now, while choosing course work for the final proposal.')

# Recommendation values are fixed; only technical shorthand is reworded here.
REASONS = {
 '01.07': 'Keep a record of each version so results can be repeated.',
 '02.03': 'Use a supported server feature; building your own adds no buyer value.',
 '03.02': 'Use the shared test to find memory-related failures or repeated work.',
 '03.05': 'Keep the working scorer; consider other speed tools only after measuring a slow stage.',
 '04.01': 'Keep managing buying work separate from running the model.',
 '04.02': 'Simple request distribution is enough for the first model-copy comparison.',
 '04.03': 'Extra model-serving groups add work before a simpler setup has been tested.',
 '04.04': 'No chosen test yet needs to move model memory between workers.',
 '04.05': 'Two class GPUs do not require a large computing platform.',
 '05.01': 'Check hardware and model size first so the remaining tests can run.',
 '05.03': 'Split model stages only when the chosen model actually needs it.',
 '05.05': 'Keep queues; give work priority only when measured waiting shows a problem.',
 '05.06': 'Automatic adjustment adds tuning risk before simple settings have been evaluated.',
 '06.01': 'Measure model-stage waiting only after that kind of split is selected.',
 '06.03': 'Learn how model experts work; postpone running them across devices.',
 '06.04': 'Combined model splits add complexity without a demonstrated need.',
 '06.05': 'Measure the slow part first; keep required facts correct when changing number formats.',
 '07.01': 'Show where buying work waits and which service sets the limit.',
 '07.02': 'Sharing GPUs adds interference and privacy work before a need is established.',
 '07.03': 'Set fair limits before several buyers share the service.',
 '07.04': 'Keep stop/spending controls; show unfinished calls and check them before retrying.',
 '08.01': 'Use class results to choose hosting, operating responsibility and realistic costs.',
 '08.02': 'Check services are ready and preserve cases when stopping the system.',
 '08.04': 'Test a simple update-and-recovery path before buyers depend on it.',
 '08.05': 'First measure one model’s quality and costs before adding model choices.',
 '08.06': 'Keep evidence safeguards; reuse whole answers only when safe and worthwhile.',
 '08.07': 'Keep working search; use human-checked examples before changing its ranking.',
 '08.08': 'Measure useful outcomes, waiting and total cost together.',
 '08.09': 'Keep recent report checks; test interruptions and busy periods.',
 '08.10': 'Postpone training until better evidence and instructions leave persistent mistakes.',
 '08.11': 'One working generation model does not need automatic model swapping.',
 '09.01': 'First measure one model; extra model choices add mistakes and upkeep.',
 '09.02': 'Use simple worker selection until tests justify a smarter alternative.',
 '09.03': 'Automatic scaling needs demand and startup-cost evidence that is still missing.',
 '09.04': 'Finish reviewed operating scripts; an extra AI operations agent can wait.',
 '10.01': 'Set internal targets now; make customer guarantees only with evidence.',
 '10.02': 'Keep failure controls; add missing protection only where tests show a gap.',
 '10.03': 'Keep one repeatable deployment method; add a tool only when needed.',
 '10.05': 'Test recovery without bringing back old permissions or losing later work.',
 '11.05': 'Use fixed spending rules and alerts; no extra AI worker is needed.',
 '12.01': 'Assign operating duties to people and existing controls; keep five sourcing roles.',
 '12.02': 'Keep checks that stop old decisions when briefs or quotes change.',
 '12.03': 'Keep must-have checks and arithmetic ahead of price ranking; show missing proof.',
 '13.01': 'Connect handoffs and supplier email so buyers can delegate the whole case.',
 '13.02': 'Keep access rules enforced by code, including at the email connection.',
 '13.03': 'Keep report checks and try them on a newly authorized case.',
 '14.02': 'Link each product choice to its evidence, limits and tradeoffs.',
}
REASONS.update({
 '01.03': 'Find the slow stage before choosing an improvement.',
 '01.04': 'Compare input reuse off/on; keep each case’s information current and separate.',
 '02.01': 'Check real document lengths and overlapping requests before choosing the class model.',
 '02.02': 'Compare grouped requests for completed work versus individual waiting.',
 '02.04': 'Repeat the input-reuse test with long quotes and changed supplier terms.',
 '02.05': 'Name who runs and repairs the application and model components.',
 '02.06': 'A larger computing platform adds work before several model groups are needed.',
 '03.01': 'Compare the online model and class setup on the same sourcing tasks.',
 '03.03': 'Test long and short requests together so more work does not hide longer waits.',
 '03.04': 'Check whether reusing repeated input actually reduces waiting.',
 '03.06': 'Test different request sizes and busy periods before promising capacity.',
 '05.04': 'Compare one model-serving setting at a time, with Manzoor.',
 '06.02': 'Test a supported two-GPU split only when model size or memory justifies it.',
 '08.03': 'Measure startup and ready-state waits before paying for idle capacity.',
 '08.13': 'Use measured completion and waiting to set how many buyers can share the service.',
 '10.04': 'Keep one deployment method until a better choice is justified.',
 '11.01': 'Measure full case costs; free university access does not establish paid operating costs.',
 '11.02': 'Compare paid online-service and GPU costs using the class measurements.',
 '11.03': 'Measure repeated instructions and attempts before cutting calls or document content.',
 '11.04': 'Reuse the shared comparison; change one setting and include worse results.',
})
