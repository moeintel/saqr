"""Editorial decision summaries over the unchanged 98 canonical concept records.

These recommendations do not alter personal choices, proposal scope or implementation.
Every group stays inside one course/week and one existing recommendation category.
"""
GROUPS = []
FIELDS = ('title','covers','mode','now','gap','next','check','value','limit')


def g(members, text):
    lines=text.strip().splitlines()
    assert len(lines)==len(FIELDS), (members,len(lines))
    ids=members.split()
    GROUPS.append({'id':'decision-'+ids[0].lower().replace('.','-'),'members':ids,**dict(zip(FIELDS,lines))})


g('N01.01 N01.02', '''Use the five agents as one system
Language features, tools, datasets and version control.
Check
Five roles, saved cases, structured model requests and version records exist.
A complete live case and independently checked language quality are unproven.
Check the existing language features together on one permitted sourcing case; record the tools, versions and data used.
Each role has a clear input, supported output and error check.
The buyer should be able to continue one case without repeating information between separate tools.
Do not add agents or libraries just to match course terminology. Each addition needs a useful task.''')

g('N02.01 N02.04', '''Read requirements and offer fields accurately
Text preparation, tokenization and sequence labelling.
Check
Text splitting, structured inputs, source links and basic extraction exist.
Amounts, units, negatives and conditions need testing on varied real documents.
Label important fields and their source passages; compare current extraction with a simple alternative.
Prices, dates, units, exclusions and source locations survive; missing values stay unknown.
Less manual entry is useful only if important conditions remain correct and traceable.
Labelling conditions takes work. Keep original text; avoid heavy rewriting or another extraction model without a demonstrated gain.''')

g('N02.02 N02.05', '''Check whether meaning search helps
Word-search baselines, embeddings and linguistic representations.
Check
Word search, local meaning search and real comparison scripts exist; search-data checks ran.
Independent relevance gains on real sourcing requests are unproven.
Use the same permitted, independently judged requests to compare word and meaning search.
Record relevant results, missed conditions, waiting and full local cost on unseen cases.
This shows whether finding differently worded evidence earns the extra computing and storage.
Keep word search. Do not buy a vector service or another model before checking the component already running.''')

g('N02.03', '''Learn to sort supplier replies
Text classification and logistic regression.
Class
Messages and reviewed terms can be saved; a trained reply sorter is not established.
Allowed labelled replies and a benefit over simple rules are missing.
In class, compare rules, model instructions and one small reply-sorting model.
Count wrong labels, missed important replies and review effort on unseen messages.
A useful sorter could help buyers notice quotes, questions and rejections sooner.
A wrong label can hide a reply. Keep product deployment conditional on beating the simpler method.''')

g('N02.06', '''Leave automatic supplier grouping for later
Clustering similar documents without preset categories.
Later
Search and supplier records exist; useful automatic grouping is unproven.
No demonstrated buyer problem currently requires groups.
Revisit only if buyers struggle to organize a large reviewed supplier collection.
A later test must show useful groups and less manual organizing.
Grouping may help browsing, but its similarities can be irrelevant or hard to explain.
Prioritize reliable search and qualification before adding this feature.''')

g('N02.07', '''Use lab libraries only for useful functions
spaCy and Hugging Face text preparation.
Class
Local text preparation and search tools already exist.
No current product need justifies another text-preparation framework.
Complete the assigned lab; keep only functions that simplify a real Saqr task.
Source locations, units and negatives survive; record improvement or no improvement.
A suitable library may save implementation work.
Dependencies add updates and compatibility work. Do not install both frameworks merely because they appear in class.''')

g('N03.01', '''Understand and check the models already used
Transformers, pre-training and contextualized embeddings.
Check
Saqr calls a text model and uses trained local search models.
Independent checks of task errors and long-document conditions remain.
Keep the models within their input limits and test sourcing answers against evidence.
Distinguish misunderstanding, missing evidence and workflow failures.
Understanding model limits helps diagnose errors and choose sensible tests.
Do not build a transformer from scratch. Architecture knowledge alone does not establish answer quality.''')

g('N03.02', '''Try one small trained task model in class
Transfer learning for classification or field labelling.
Class
Instructions, search and structured responses exist; a trained task-model benefit is unproven.
Independent labels and improvement over rules or instructions are missing.
For the assigned lab, compare one small model with the simpler methods; keep related cases together in data splits.
Report critical errors, labelling effort, computing cost and gains or no gain on unseen examples.
Training is worth considering if it fixes a repeated sorting or extraction failure.
Class training does not approve deployment. K2 product training remains later capstone work.''')

g('N04.01', '''Keep one text-model family for now
Statistical, sequence-to-sequence and decoder-only models.
Later
One replaceable text-model connection serves Saqr.
No evidence currently justifies several text-model families.
Learn the alternatives while diagnosing the existing connection.
Any proposed replacement needs a fair quality, waiting-time and full-cost comparison.
One model is simpler to test and operate while the main failures are resolved.
Do not assign a separate model to every agent. An extra model must earn its place.''')

g('N04.02', '''Improve instructions before adding models
Prompting and in-context learning.
Check
Role instructions, response checks and bounded repair prompts exist.
The latest recorded real draft still failed at its output limit; full-case quality is unproven.
Improve instructions on practice cases, then freeze them before unseen-case testing.
Record omissions, unsupported claims, completion, time and cost, including failures.
Better instructions may improve useful answers without training or another model.
Longer prompts consume input space. Do not tune on the final test set or treat correct formatting as factual accuracy.''')

g('N04.03', '''Keep required training as a separate class exercise
Instruction tuning a small language model.
Class
No checked product-training result is established.
A completed class-training result and approved product-training study are not recorded.
Complete the assigned small-model work separately; record data, computing and limits.
Use unseen examples and distinguish a class result from deployment evidence.
The exercise helps judge when training adds more value than instructions or search.
Training needs labels and upkeep. K2 specialization and a learned context controller stay in the later capstone.''')

g('N05.01', '''Keep the initial language scope in English
Machine translation.
Later
The proposal covers English documents; a checked translation workflow is missing.
A real permitted buyer need for translation has not been established.
Revisit translation when relevant buyer cases demonstrate the need.
Test amounts, dates, exclusions, conditions and corrections for each language pair.
Translation could widen access to supplier material.
It adds language-specific error checking. Do not broaden the current English study without evidence and scope approval.''')

g('N05.02', '''Add short, source-linked buyer summaries
Summarization.
Add
Documents and source links exist; useful buyer-summary quality is unproven.
Summaries must preserve important terms and unresolved questions.
Add short summaries using existing source links; compare them with original offers and revisions.
Check prices, exclusions, changed terms, omissions and misleading shortening.
Buyers could read the key terms sooner while retaining a route to the original evidence.
A shorter answer is not enough. It must retain the conditions that affect a purchasing decision.''')

g('N05.03', '''Interpret replies before acting on them
Generative reply classification and field extraction.
Add
Saved messages and reviewed commercial terms exist.
Reliable reply interpretation and the live Outlook flow remain unproven.
Compare labels and fact extraction on allowed messages; use the checked method in the planned Outlook flow.
Count wrong labels, missed conditions, invented values and review effort.
This could turn incoming messages into useful case updates and clearer next actions.
Interpretation never grants authority to act. Mailbox operation and controlled communication need their own release evidence.''')

g('N06.01 N06.02', '''Measure useful generation settings in class
Sampling, beam search, vLLM, request grouping and memory use.
Class
An online model connection exists; class-GPU settings and results are not established.
The exact two-GPU hardware, model and supported engine settings remain unspecified.
Start with a feasible class setup; compare supported decoding, grouping and memory settings one change at a time.
Record answer quality, waiting, memory, errors, full-cost assumptions and setups that cannot run.
The comparison can identify a simpler setting that serves useful answers within available resources.
Quality must not regress. Free university access does not establish commercial savings or approve product hosting.''')

g('N06.03 N06.04', '''Defer alternative generation methods
Speculative decoding, diffusion, multi-token prediction and sparse models.
Later
Saqr uses its existing model connection; no benefit from these alternatives is established.
A compatible setup and a measured need for changing generation are missing.
Complete assigned experiments separately; revisit product use only after diagnosing an actual limit.
Any later comparison must preserve important facts and show worthwhile waiting, quality or cost results.
These methods might help a measured bottleneck.
They can require different models or serving support. Do not change the product model because a technique is new.''')

g('N07.01 N07.02 N07.03 N07.05', '''Find the right evidence and judge the search
BM25, encoders/vector search, hybrid retrieval and retrieval evaluation.
Check
Word and meaning search, hybrid comparisons and TinyBERT ordering ran locally; test scripts and label formats exist.
Independent real-case relevance gains and complete sourcing benefit remain unproven.
Run the existing search comparisons on the same independently judged cases, with and without current reranking.
Measure missed must-haves, ranking, evidence reaching the model, waiting and full cost; keep unjudged results unknown.
This identifies which existing search components actually help a buyer find usable supplier evidence.
Do not rebuild working search, add another scorer or buy a search platform before the value comparison.''')

g('N07.04', '''Make answers traceable to current evidence
RAG, grounding and document processing.
Finish
Source passages, permissions, input limits, full-source review code and local response checks exist.
The recorded real draft still hit its output limit; complete accepted review is unproven.
Finish one complete reviewed run, then judge answer support and missed conditions independently.
Answers cite current permitted passages; report failures, unknowns and repeatable results.
The buyer needs to inspect why an answer or recommendation is supported.
Source support is not independent supplier verification. Repeated reading also uses time, input space and budget.''')

g('N07.06', '''Use the search lab to learn, not replace working search
Elasticsearch and custom-corpus RAG labs.
Class
Saqr already has a local search and evidence path.
No measured limit currently justifies replacing that path with the lab platform.
Complete the lab on permitted text; propose a product switch only for a demonstrated need.
Record lab results; any switch must pass quality, cost, access and recovery checks.
The lab gives a comparison point and practical experience with another tool.
A second search platform adds operations work. Finish the assigned lab without assuming it belongs in Saqr.''')

g('N08.01', '''Keep important terms in long documents
Quadratic attention and long-context trade-offs.
Check
Saqr has input limits, source passages and current case records.
Important conditions in long offers and changed terms still need independent testing.
Test long documents for missed conditions before enlarging inputs or replacing the model.
Every required condition is retained or unresolved; record waiting and resource use.
Longer input is valuable only when it improves the buyer's supported decision.
More context costs time and memory and can still hide an important condition.''')

g('N08.02', '''Study another sequence model separately
Recurrent models, linear-time modelling, SSMs and Mamba.
Class
The current model connection and saved case records exist.
A demonstrated product benefit from replacing the model is missing.
Complete the assigned experiment separately and compare errors before proposing a replacement.
Record model setup, errors, reading time and resources.
The exercise can explain a possible alternative for long inputs.
A model's internal memory is not Saqr's saved case state. A class result does not justify rebuilding the product.''')

g('N09.01 N09.02', '''Prepare trustworthy quality checks
Intrinsic/extrinsic measures, human review, hallucinations and error analysis.
Add
Evaluation scripts, scoring material and small examples exist.
Independent real-case labels and complete measured product results remain missing.
Prepare a permitted case pack and reviewer guide; keep course scorecards separate and agree assessment reuse.
Retain disagreements, unsupported claims, omissions, correct holds, all attempted cases and scoring totals.
Credible checks tell whether a change helps sourcing rather than merely producing fluent text.
Reviewing takes time. Keep hidden labels out of agent inputs; claim buyer benefit only when outcomes support it.''')

g('N09.03', '''Check robustness and fair treatment
Bias, fairness, privacy and robustness.
Check
Buyer criteria and access/authority controls exist.
Broader tests of wording differences, missing facts and hidden commands are needed.
Vary paraphrases and writing style while holding buyer criteria and evidence fixed.
Equivalent evidence receives consistent treatment; document text cannot grant permission or actions.
These checks reduce the risk of an arbitrary or manipulated supplier assessment.
They need varied permitted examples. Do not silently change buyer criteria to make outcomes appear balanced.''')

g('N10.01 N10.02', '''Finish reliable tool-driven case work
Reasoning, planning, multi-step execution and function calling.
Finish
The workflow, scoped tools, version checks and budget/permission controls exist.
The model-completion failure and complete controlled Outlook communication remain unresolved.
Resolve the model failure within approved limits; test changed requirements and finish the planned controlled communication path.
Work completes or stops honestly; stale outputs and unsupported commitments return for the required review.
A buyer needs dependable progress across tools and messages, not an impressive plan that fails to finish.
Keep actions within current authority. No automatic budget increases, blind retries or commitments inferred from model text.''')

g('N10.03', '''Reuse earlier knowledge only when allowed
External memory.
Check
Saved case evidence and permission/date checks exist.
Useful outcomes from reusing prior knowledge still need a fair comparison.
Compare cases with and without permitted earlier knowledge; exclude future or revoked information.
Changed dates or access block invalid reuse; compare useful outcomes and errors.
Earlier evidence may save repeated research when it is still relevant and permitted.
Reuse needs freshness and access checks. Saved knowledge does not establish truth or train the model automatically.''')

g('N11.01 N11.02', '''Finish the researcher and verify its claims
Fact-checking, supported conclusions and deep research systems.
Finish
The researcher, source records and review controls exist.
A complete accepted research review and independent sourcing-quality result remain unproven.
Finish the existing researcher; test support for conditions and seek current confirmation when public evidence cannot answer.
Keep leads, quoted claims, confirmed facts and open questions distinct; finish or explain a partial result within original limits.
This gives buyers findings they can inspect and act on with appropriate uncertainty.
Do not add another research agent or treat a website claim as supplier confirmation. Retain budgets and honest incomplete results.''')

g('N11.03', '''Defer broad cross-case text analytics
Text analytics and domain-specific language systems.
Later
Cases and their text can be retained under permissions.
No specific repeated buyer question currently justifies another analytics feature.
Track recurring errors manually; revisit analysis only for a concrete repeated question.
A later result must help a buyer and remain checkable against allowed sources.
Analytics may reveal useful patterns across many cases.
It adds data preparation and interpretation work. Reliable sourcing outcomes come first.''')

g('N12.01 N12.02', '''Build a permitted, independently labelled case pack
Corpus design, annotation schemes, reviewer guidance and agreement.
Add
Source-linked requirements, offers, evidence and saved replies exist; scoring documents are prepared.
An authentic permitted corpus and independently reviewed labels are not established.
Assemble the allowed case pack; trial the reviewer guide and resolve unclear definitions before final testing.
Keep permissions, original labels, disagreements and guide versions; separate grouped training, practice and final tests.
This is the evidence needed to judge extraction, search and full-case errors credibly.
It needs reviewers and time. Related cases and suppliers must not leak across evaluation splits.''')

g('N12.03', '''Keep outsourced labelling for justified scale
Crowdsourcing design, quality control, aggregation and ethics.
Later
A small reviewer process can be planned using existing materials.
No current volume or approved data arrangement justifies outsourcing.
Start with a small permitted reviewer process; outsource only when scale and access justify it.
A later plan covers redaction, allowed tasks, quality checks, combined labels and cost.
Outsourcing may help once a sufficiently large corpus is needed.
Coordination and privacy work can outweigh the benefit at the current scale.''')

g('N12.04', '''Complete the annotation-tool lab
Label Studio and a mock crowdsourcing pipeline.
Class
Allowed example preparation and evaluation tools provide a starting point.
A checked reproducible annotation-tool exercise is not established.
Complete the assigned mock workflow on permitted examples and keep exports compatible with evaluation tools.
Reproduce examples, tasks, labels and exports without exposing private data.
The lab teaches a practical way to manage labels and reviewer tasks.
It does not require adopting a large labelling service for Saqr.''')

g('N13.01', '''Check model fit before the GPU exercise
Architecture of a recently released LLM.
Class
A candidate model connection exists; the class serving setup is unspecified.
Exact GPU memory, model fit, context limits and runtime support need confirmation.
Record the candidate model and hardware facts before selecting the two-GPU layout.
Separate documented model facts from measured fit and performance.
This prevents choosing a class configuration that cannot run the required inputs.
Two available GPUs do not guarantee that a model or parallel layout is feasible.''')

g('N13.02', '''Keep K2 specialization in the later capstone
Pre-training and post-training recipes, including SFT/DPO.
Later
Saqr has no established product-training result.
Permitted training data, independent tests and separately resourced training work are missing.
Keep K2 specialization as later work and credit reused data and inherited work.
Use grouped unseen tests, fair comparisons and full training/running costs in any later study.
Specialization may address repeated evidence-use errors if a study demonstrates the gain.
Do not mix it into the current fixed-model course result or train automatically from saved cases.''')

g('N13.03', '''Add scan reading only for a demonstrated document gap
Multi-modal text, audio and image processing.
Later
The current document workflow exists; broader multi-modal quality is unproven.
A material set of offers that cannot otherwise be read has not been demonstrated.
Review actual document failures before proposing image-based or scan-reading support.
A later test checks amounts, tables, exclusions, source locations, review effort and cost.
Scan reading may recover important offers that text parsing cannot handle.
Do not add audio/image models for their own sake. Confirm the buyer problem and extraction accuracy first.''')

g('N14.01', '''Keep new techniques tied to buyer problems
Current research trends and emerging directions.
Later
Saqr already has a defined product and several unresolved quality questions.
Novelty alone supplies no evidence that another technique is needed.
Maintain a short buyer-problem list and compare any proposed technique with the simpler option.
Name the problem, evidence, alternative, cost and condition for adoption.
This keeps development focused on useful sourcing work.
Avoid expanding the product merely to demonstrate every new research direction.''')

g('N14.02', '''Demonstrate one case with two clear course explanations
Final presentations and demonstrations.
Check
The product, local components and evaluation plans provide material to demonstrate.
A full measured demonstration and independent language-quality result remain unproven.
Show one sourcing case, explaining language features for Artem and operation for Manzoor.
Report errors, serving/recovery behaviour, quality, waiting and cost; label simulated mail and unknowns.
One coherent case makes the relationship between the courses and the product clear.
Agree assessment reuse and attribution. A polished demonstration is not a substitute for raw results.''')

g('01.03', '''Explain where response time goes
Input reading, answer generation and bottlenecks.
Check
Call timing and search records exist.
Provider-internal reading/generation timing and joined queue/supplier waits are incomplete.
Join existing timing records with queue and supplier waiting; add only missing measurements.
Trace delay to its stage and label unavailable provider timings as missing.
This shows which delay is worth fixing for a buyer.
Do not infer token timing from a full-response timer or count supplier waiting as model processing.''')

g('02.01', '''Measure GPU memory in the class setup
GPU memory, growing context and overlapping requests.
Class
Saqr limits inputs through its online model path.
Memory fit and simultaneous-request limits on the two class GPUs are unmeasured.
Test long offers and overlapping requests on the actual class model and hardware.
Record memory, failures, supported concurrency and configurations that cannot run.
The results establish what useful workload the class setup can support.
They do not establish a production capacity or justify a more complex model layout.''')

g('02.05 02.07', '''Make service ownership, delays and failures visible
Engine/runtime responsibilities, observability and prompt cost.
Add
Model records, usage receipts, workflow recovery and Usage Analyst exist.
Host ownership and a joined explanation of stage waiting and full case cost are incomplete.
Name who operates each service and extend the existing usage view with stage-level delay and failed-work explanations.
An operator can explain and recover an outage; redacted records retain known and uncertain charges.
Buyers and operators need an accountable service with understandable delays and costs.
Keep application workers distinct from model workers. Extend current records rather than building another accounting system.''')

g('02.06', '''Defer a model-serving fleet
Routers, split reading/writing pools, memory transfer and capacity planning.
Later
The case coordinator and one replaceable model connection exist.
No measured demand or memory problem currently justifies these fleet components.
Keep the simple connection; record what measured problem would trigger a later serving comparison.
Any proposed addition must beat the simple setup on the relevant quality, waiting or resource need.
A small initial service is easier to operate and recover.
A sourcing coordinator is not a GPU-fleet manager. Do not add Dynamo components simply to match the lesson diagram.''')

g('03.02 03.04 03.06', '''Run one controlled GPU-serving comparison
PagedAttention, prefix reuse, a load matrix and streaming measurements.
Class
Input limits, timing/search records and a separate streaming reader exist.
Class memory/reuse gains, repeated busy-load results and supported token timings remain unmeasured.
Extend the existing benchmark on the two GPUs; vary memory or reuse settings one at a time across short, long and concurrent requests.
Record useful answers, memory, waiting, failures and supported first-answer timing; report no gain and unavailable measurements.
This can identify a configuration that serves Saqr's workload with less waiting or waste.
Keep case data isolated. Do not build a custom memory controller, extra cache or second benchmark platform.''')

g('03.05', '''Check the optimized scorer already running
TensorRT, compilation and ONNX conversion.
Check
TinyBERT already runs through ONNX Runtime on CPU and was exercised in recorded research tests.
Independent ranking benefit is unproven; the main text model has not been compiled or converted to TensorRT.
Keep TinyBERT and compare its ordering with human judgments; investigate only measured slowdowns.
Repeat ranking-quality and resource checks before any new conversion.
The existing scorer may be sufficient without another conversion project.
Defer text-model TensorRT work until a measured bottleneck makes its compatibility and maintenance cost worthwhile.''')

g('04.01 04.06', '''Recover the app and model path correctly
Engine/runtime boundaries, failures and agent-generated load.
Check
Case coordination, Model Service and local recovery are separate existing components.
Model-host ownership and a complete recovery rehearsal are not established.
Name responsibilities and rehearse restarts, failed calls and uncertain work through the existing recovery path.
Work resumes or stops clearly without duplicate external effects or lost usage.
A buyer needs the case and its history to survive an interruption.
Five business agents do not imply five model workers or prove fleet failover.''')

g('04.02 04.03 04.04 04.05', '''Leave advanced fleet coordination out for now
KV-aware routing, split pools, memory transfer and elastic placement/scaling.
Later
The initial design can use one simple feasible model server.
No measured demand or model-fit need justifies a distributed serving fleet.
Keep simple fixed capacity; revisit only the component needed for a measured queue, memory or reuse problem.
A later comparison includes transfers, startup, idle resources, waiting and failed or worse results.
Deferring the fleet keeps the early service easier to deploy and diagnose.
Case storage is not temporary model memory. Avoid extra routers, transfer systems and autoscaling before they have a justified role.''')

g('05.01 05.02', '''Choose a feasible one- or two-copy class layout
GPU anatomy, tensors, collectives and data parallelism.
Class
The user and Manzoor plan two-GPU class work; the hardware and model layout are unspecified.
Model fit, GPU connections and comparative serving capacity are unknown.
Record hardware/model fit first; if a full copy fits each GPU, compare one serving copy with two independent copies.
Measure useful completions, waiting and resources; record unsupported setups.
This shows whether extra simultaneous capacity is useful on the available hardware.
Two serving copies do not train the model and need not make a single answer faster.''')

g('05.03 05.06', '''Defer staged serving and adaptive batching control
Pipeline parallelism and a controller for request grouping/latency targets.
Later
A simpler feasible serving setup can be selected from class results.
No measured need currently establishes either a staged model or an adaptive serving controller.
Use simple supported layout/grouping settings first; revisit an advanced method only for a specific measured limit.
Any later test includes fit, transfers or control stability, waiting and missed targets.
Simpler settings reduce operating work while the service demand is still being established.
A serving controller is separate from ACC. Do not stage a model or add feedback control merely because two GPUs are available.''')

g('05.05', '''Add priority only if waiting is unfair
FIFO, short-job, priority and deadline scheduling.
Check
Existing workflow limits provide a starting point.
Fairness between short and long tasks still needs measured waiting results.
Measure both kinds of request; add a simple priority rule only if a real fairness problem appears.
Short and long tasks meet declared waiting expectations, or the failure is reported.
This can prevent one kind of request from being repeatedly delayed.
Priority rules add complexity and can disadvantage other work. Keep the simpler rule if the problem is absent.''')

g('06.01 06.04', '''Defer pipeline tuning and combined parallel layouts
Pipeline idle stages, hybrid parallelism and topology.
Later
The product has no justified staged or combined serving layout.
A model-fit or measured-demand reason for that complexity is missing.
Start with the simplest feasible layout; profile stages only if staging is actually selected.
Record the trigger and, when applicable, idle-stage and transfer delays.
These techniques help only when the chosen serving arrangement needs them.
Access to two GPUs is not itself a reason to add pipeline stages or combine parallel methods.''')

g('06.02', '''Test model splitting only for a real fit need
Tensor parallelism.
Class
A class model/hardware layout can be assessed before deployment.
Supported splitting, model fit and communication overhead are unmeasured.
Test a supported two-GPU split if the model needs it; compare one GPU when that setup is feasible.
Report correctness, memory fit, waiting and communication overhead, including an impossible one-GPU comparison.
Splitting may make a needed model fit when one GPU cannot hold it.
It adds communication and setup work and does not guarantee faster answers.''')

g('06.05', '''Diagnose failures before changing precision
Profiling, lower precision and debugging.
Check
The current model failure and existing diagnostic records can be investigated.
A demonstrated hardware limit justifying a lower-precision configuration is missing.
Keep failure diagnosis separate; consider precision experiments only when hardware measurements justify them.
Required conditions remain correct; record waiting/resources and reject quality regressions.
Measurement can identify a genuine resource limit without disguising a model-output problem.
A smaller or faster model is not useful if it drops important sourcing facts.''')

g('07.01 07.03 07.04', '''Make queues, limits and stopping understandable
Scheduler layers, quotas/admission and cancellation.
Finish
Case limits, budgets and stop controls exist.
Buyer/team admission limits and a clear combined queue/uncertain-call view are incomplete.
Define the missing limits and show where work waits, which limit applies and whether a running call is still uncertain.
Concurrent cases respect separate budgets; stopping blocks new calls without erasing possible charges or duplicating uncertain work.
Buyers need to understand delays and stop spending safely.
Do not infer cancellation of an already running provider call or replace these controls with a GPU-cluster scheduler.''')

g('07.02 07.05', '''Defer shared-GPU placement machinery
Time slicing, MPS/MIG, gang placement and fragmentation.
Later
The class GPUs can be assigned directly.
Competing workloads and a measured need for shared placement are not established.
Use fixed assignments; revisit sharing or placement only when real jobs compete for the hardware.
A later test must demonstrate acceptable interference, isolation and fairness on the actual GPUs.
Fixed capacity avoids extra coordination while demand is small.
Do not build a cluster scheduler or share buyer work across competing GPU jobs without evidence and isolation checks.''')

g('08.02 08.04 08.09 08.13', '''Prove one deployable service under load and failure
Readiness/draining, safe releases, failure tests and capacity limits.
Finish
Health/deployment files, recovery controls and local tests exist; the latest real draft still failed.
A completed review and target-host readiness, load, restart and rollback evidence remain missing.
Finish a reviewed saved-source case, then rehearse readiness, busy periods, outages and one reversible release on the chosen host.
Preserve case/usage history, prevent unsafe retries and set capacity from useful completions against declared quality/waiting targets.
This establishes whether the service can deliver usable results and recover when something goes wrong.
A healthy app is not proof of a ready model. Keep model capacity separate from collection quotas and do not claim production readiness from unit tests.''')

g('08.03', '''Measure startup and idle capacity in class
Cold starts, warm replicas and startup budgets.
Class
A class serving setup can supply a common comparison environment.
Cold/warm waiting and realistic idle-capacity cost assumptions are missing.
Measure startup, first-request waits and paid idle capacity on the same setup.
Report the stated response need and all idle-cost assumptions.
The result helps decide whether keeping capacity warm is worth paying for.
Free class access does not demonstrate commercial savings; warm capacity is unnecessary if the response need does not justify it.''')

g('08.11 08.12', '''Defer loading many models and pause automation
Model multiplexing, scale-to-zero and paused sessions.
Later
One text-model connection is the initial arrangement; a host choice is still needed.
A measured model-memory problem or billing case for automated pause/restart is missing.
Keep one model; revisit loading or pause controls only when the chosen host and measured demand justify them.
A later trial reports loading/first-request waits, resources and saving, no saving or unsupported controls.
These options may reduce paid idle resources in a suitable operating pattern.
They can add slow starts and competing work. University GPU access is not evidence of a commercial saving.''')

g('09.01 09.02 09.03', '''Defer smarter model/worker routing and predictive scaling
Model selection, KV-aware worker selection and proactive capacity planning.
Later
Saqr has one replaceable text-model connection.
Reliable full-case quality, cost, demand and startup measurements are not established.
Establish the simple serving baseline before adding routing or predicted scale changes.
Any later comparison must explain its choices and include quality, corrections, waiting, startup and idle cost.
Smarter routing is useful only when there are suitable alternatives and a measured demand problem.
A model split across GPUs is not several complete model copies. Avoid paying for a fleet before it has a justified role.''')

g('09.04', '''Keep deployment changes reviewed and recoverable
DevOps agents and guarded infrastructure changes.
Finish
Existing controls and deployment/recovery material provide a foundation.
A reviewed, rehearsed deployment/backup process with named human owners is incomplete.
Finish the scripts and ownership assignments for the chosen host.
Rehearsed changes preserve cases/usage and stop unsafe or unapproved changes before execution.
This makes operating responsibility and recovery concrete.
An infrastructure assistant must not gain authority to apply unreviewed changes or add another sourcing-agent role.''')

g('10.02 10.05', '''Test failure handling without losing current state
Timeouts, retries, overload, configuration drift and recovery.
Check
Limits, usage records, access controls and recovery code exist.
Failure, overload and configuration/revocation rehearsals still need complete evidence.
Exercise those controls and add only protections that the tests show are missing.
Keep uncertain charges and newer work; do not restore revoked access, duplicate effects or retry blindly.
This protects a buyer's case and spending when calls or configuration fail.
Recovery must preserve newer records. Do not add layers of retry and circuit logic without a demonstrated gap.''')

g('10.03', '''Make one host setup reproducible
Terraform planning, applying and state.
Finish
A local deployment recipe and recovery foundation exist.
A repeated reviewed setup on the target host is not established.
Prove one setup/recovery process; use Terraform if it makes the chosen host easier to reproduce.
Recreate a test environment while preserving permissions and usage in recovery.
Reproducibility reduces dependence on undocumented manual setup steps.
A simpler host method is acceptable. The product does not need infrastructure tooling solely to display its name.''')

g('10.04', '''Avoid a second infrastructure definition
Pulumi.
Later
One deployment method can remain the authority.
No concrete team advantage justifies maintaining another equivalent definition.
Keep the chosen method; consider Pulumi only for a specific operating benefit.
Use one authoritative approach or the host default.
Avoiding duplicate definitions reduces maintenance and configuration disagreement.
Learning the course tool does not require adopting it alongside another working deployment method.''')

g('11.01 11.03 11.05', '''Show the full cost of useful case work
Token prices/cache, repeated agent calls and rule-based spending decisions.
Add
Usage Analyst, durable attempt receipts and case-budget controls exist.
Joined hosting/search/operating cost, repeated-work explanations and useful forecasts/alerts are incomplete.
Extend the existing breakdown and forecasts; include failed work, uncertain charges and paid resources.
Known charges reconcile; alerts use agreed limits and budgets survive interruption.
Buyers need to understand what a useful completed case costs and where extra spending occurs.
Do not create a second accounting system, hide incomplete outcomes or automatically raise budgets. Keep free allowances and unknown costs explicit.''')

g('11.02', '''Compare API and GPU economics in class
Utilization, idle capacity and break-even assumptions.
Class
The current online model path provides a practical comparison point.
Measured class utilization and realistic paid-host cost evidence are missing.
Compare API and GPU operation using demand, startup, idle time and operating work.
State every break-even assumption or leave the answer unresolved.
The exercise helps choose an affordable operating arrangement for the eventual product.
Free university access is not commercial margin. Faster inference alone does not establish a cheaper completed case.''')

g('12.01 12.03', '''Keep human authority and mandatory conditions explicit
Operational roles, arbitration, floors/ceilings and buyer priorities.
Check
Buyer authority, mandatory-condition gates, budgets and deterministic commercial controls exist.
Operating duties need named owners and broader scenario evidence.
Assign human operating responsibilities; test that eligibility gates run before buyer-weighted commercial ranking.
Failed/unknown must-haves cannot be overridden by a low price; decisions reproduce from current offers and declared weights.
The buyer needs a defensible decision with clear accountability and escalation.
The lesson's infrastructure-agent examples do not create extra sourcing roles or grant a model authority to waive requirements.''')

g('12.04', '''Finish controlled supplier communication
Human quality gates and reversible plans.
Finish
Correspondence records, controlled actions and the existing review path exist.
Complete live Outlook sending/monitoring, the full conversation dashboard and final-notice delivery are planned, not established.
Complete the staged Outlook flow: routine exchanges inside the mandate; buyer decisions for exceptions, commitments and exact award/rejection notices.
Test routine replies, exceptions, changed approvals and approved final notices without duplicate or uncertain sends.
The intended value is less manual follow-up while the buyer can see, pause and control the conversation.
This is later than quotation readiness. Saqr must not accept, award, sign, purchase or pay autonomously, or send changed content under an old approval.''')
