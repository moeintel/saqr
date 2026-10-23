"""Conditional work plans for the course map; no implementation is authorized here.

Keep refers to the recorded build checkpoint. Build/change and Done when are
proposed deliverables and completion checks, never claims of completed work.
"""
PLANS = {}

def p(key, keep, build, done):
    assert key not in PLANS
    PLANS[key] = dict(keep=keep, build=build, done=done)

# Week 1 · Product foundations.
p('01.01', 'The durable case, coordinator, specialist tools and action receipts.',
  'Complete the five-agent journey using one shared Outlook integration and buyer-approval flow.',
  'A supported pilot completes the journey; interruption/gap cases resume or block honestly, with every action traceable.')
p('01.02', 'Existing generation and retrieval models; keep their internals with their providers/libraries.',
  'Document model context limits; verify existing brief/quote preparation handles oversized documents and fix exposed gaps.',
  'Long-document checks preserve mandatory conditions or show what cannot fit; oversized input never disappears silently.')
p('01.03', 'Existing total model-call, retrieval and usage records.',
  'Complete one per-case timing breakdown for queueing, retrieval and model calls; add engine-stage timings where exposed.',
  'A slow case can be traced to a stage; unavailable provider timings are labelled unavailable.')
p('01.04', 'The API baseline and current evidence/freshness checks.', 'If the class engine exposes prefix caching, use one off/on comparison with repeated role instructions and changing evidence.', 'A cache-off/on report records answer checks, waiting and resource use; private case boundaries remain intact.')
p('01.05', 'The current API path and local CPU retrieval.',
  'Prepare one shared two-GPU serving comparison with Manzoor through the existing Model Service.',
  'Hardware/model feasibility and results are recorded; compare one GPU where feasible and make production hosting a separate decision.')
p('01.06', 'Existing durations, attempts, failures and incomplete-case records.',
  'Define useful completion and acceptable waiting, then add an outcome summary per sourcing case.',
  'A scored report distinguishes correct/on-time, late, failed and incomplete cases against declared targets.')
p('01.07', 'Pinned manifests, config versions, receipts and existing comparison records.',
  'Complete a run/release manifest linking model, prompt, code, data and results; add MLflow only if files become inadequate.',
  'A comparison is repeatable and a changed result is traceable to its inputs; rollback retains usage history.')

# Week 2 · Engine cost and ownership.
p('02.01', 'The current API baseline and saved sourcing workloads.',
  'Add a memory sweep to the shared class benchmark: realistic document lengths/concurrency after confirming hardware/model fit.',
  'A table shows memory use, failures and feasible concurrency; unsupported configurations are recorded rather than promised.')
p('02.02', 'Current application queues and the API baseline.',
  'Configure supported continuous batching in the class engine; compare a few batch/concurrency settings.',
  'The report shows completed work, buyer waiting and memory/errors for each setting; no custom batching engine is required.')
p('02.03', 'The current API path and bounded local retrieval.',
  'Check selected-engine paging support; compare its memory settings through the shared memory sweep, using its allocator.',
  'Support is confirmed and a capacity/memory comparison is recorded, or the technique is explicitly marked unavailable.')
p('02.04', 'Native evidence dates/access checks and current role instructions.',
  'Extend the shared prefix-cache comparison with long quotations: stable instructions first, current evidence supplied separately.',
  'Changed prices/requirements reach the model correctly; the report measures long-context waits and memory without treating reuse as freshness proof.')
p('02.05', 'Existing API, collection, research and retrieval workers.',
  'Write the target ownership/runbook map: who operates the app, database, queues, model host, updates and incidents.',
  'A worker/database/model outage has a named responsible role and a rehearsable recovery step; no GPU fleet is assumed.')
p('02.06', 'The finite case coordinator and simple serving baseline.',
  'No fleet stack now. If multiple serving pools become necessary, configure only their required routing/transfer component.',
  'The deferred decision has a measured trigger; any later component has a bounded comparison against the simple baseline.')
p('02.07', 'Saved checkpoint timings, action IDs and model/HTTP usage.',
  'Join those records into one case timeline; fill missing queue/error/cost fields and actionable alerts.',
  'A failed or budget-stopped case can be explained from redacted records, including uncertain or unavailable costs.')

# Week 3 · One reusable class comparison setup.
p('03.01', 'The existing Model Service interface and API baseline.',
  'Configure a feasible class endpoint behind Model Service; freeze matched sourcing tasks, scoring and run settings.',
  'A repeatable API/class comparison records quality, waiting, errors and paid-cost assumptions; hardware/model differences are explicit.')
p('03.02', 'Model Service and existing local retrieval bounds.',
  'Record allocation/preemption/recomputation counters where supported; vary one memory/concurrency setting at a time.',
  'The report identifies whether memory pressure causes delays or repeated work, including configurations that fail.')
p('03.03', 'The API baseline, scorer batches and call deadlines.',
  'Extend the shared batching comparison with mixed short/long tasks and supported chunked-prefill settings.',
  'The report shows who benefits or slows down; retain only settings meeting declared quality/waiting targets.')
p('03.04', 'Current role instructions and case evidence isolation.',
  'Add a supported prefix-cache off/on configuration and a repeatable prompt set; keep current evidence distinct.',
  'Repeat runs report waiting/resource changes and output checks, including no benefit; cross-case data remains isolated.')
p('03.05', 'The pinned local CPU/ONNX scorer and its existing checks.', 'Run existing scorer checks. Consider main-LLM conversion only after profiling identifies a bottleneck and a supported conversion path.', 'Existing scorer parity/bounds checks pass; any conversion has a repeatable quality/resource comparison before adoption.')
p('03.06', 'Existing call/retrieval timings and comparison tools.',
  'Add a short/long-input and concurrency matrix with per-request timings, errors and supported token-stream measurements.',
  'Normal/busy results include waiting distributions and unfinished work; unavailable first-token/token-gap metrics are labelled missing.')

# Week 4 · Case coordinator versus serving fleet.
p('04.01', 'Saqr’s case coordinator and replaceable Model Service.',
  'Complete the app-to-model deployment/ownership boundary; add Dynamo only if a measured owned-serving requirement justifies it.',
  'Case recovery and model hosting have separate responsibilities; a five-agent business workflow does not require five model workers.')
p('04.02', 'The single model route and repeated role instructions.',
  'Only if separate replicas fit, configure supported KV-aware routing and compare it with simple worker routing.',
  'The report compares queue waits and prefix reuse; a single model split over two GPUs is marked inapplicable.')
p('04.03', 'The API baseline and prompt-heavy research inputs.',
  'If model fit, transfer support and observed prompt interference justify it, configure one prefill/decode split experiment.',
  'Matched runs include transfer overhead, waiting and resources; unsupported or worse-performing splits are recorded without production adoption.')
p('04.04', 'Application evidence stores and Model Service.',
  'Only if a selected class design needs cross-worker attention state, configure its supported KV-transfer mechanism.',
  'Transfers and failure behavior are demonstrated or marked unsupported; no separate NIXL service or supplier-memory system is built.')
p('04.05', 'Finite workers, deadlines and current capacity limits.',
  'No fleet planner now. If variable owned-fleet demand exceeds simple management, compare managed scaling with a minimal placement setup.',
  'The deferral/trigger is recorded; a later comparison accounts for startup time, idle resources and queueing.')
p('04.06', 'Saved case state, leases, action IDs and known/uncertain usage.',
  'Complete target restart/failover rehearsals using existing recovery controls; fill only failures those rehearsals expose.',
  'Interrupted work resumes or stops honestly; external actions are not duplicated and usage history is retained.')

# Week 5 · Hardware and request-policy choices.
p('05.01', 'Current CPU measurements and existing comparison tools.',
  'Create a hardware/model profile recording GPU memory, supported links, model fit and compute/communication bottlenecks.',
  'The profile explains which two-GPU comparisons are feasible; hardware limits and missing measurements stay explicit.')
p('05.02', 'The API baseline and finite case limits.',
  'If the model fits each GPU, configure two independent serving replicas and a simple request distributor.',
  'Concurrent-case throughput, waits and resource use are compared; distributed training and single-answer speedup are not assumed.')
p('05.03', 'The API baseline and business-role boundaries.',
  'Only for a justified model needing a device split, configure supported layer/pipeline placement across class GPUs.',
  'Fit, transfer time and idle stages are measured against a simpler feasible baseline; the report may recommend dropping the split.')
p('05.04', 'The API baseline, Model Service and comparison tools.',
  'With Manzoor, add one engine or worker-policy configuration targeting a measured issue; change one factor.',
  'A repeatable comparison attributes quality, waiting and resource differences to that choice rather than several simultaneous changes.')
p('05.05', 'Existing queues, leases and finite job limits.',
  'Measure queue waits first; add simple priority with aging only where long work demonstrably blocks buyer interactions.',
  'Mixed short/long tasks show acceptable waits and no starvation; retain the simpler policy if no problem is found.')
p('05.06', 'The ACC, case coordinator and provider-operated generation.', 'No adaptive batching controller now. If fixed policies repeatedly miss an agreed serving target, prototype one bounded feedback policy.', 'The deferred trigger is documented; any later trial measures stability and target violations separately from ACC behavior.')

# Week 6 · Neural distribution is not business-agent coordination.
p('06.01', 'Application stages and the separate business roles.',
  'Only for selected pipeline serving, add stage/transfer timing and GPU-idle measurements to that experiment.',
  'The report identifies stage imbalance and transfer delays, or records that pipeline serving was not selected.')
p('06.02', 'Model Service and the API baseline.',
  'With a compatible model, engine and GPU link, configure supported two-GPU tensor parallelism; compare one GPU if feasible.',
  'Fit, correctness, waits and synchronization overhead are recorded; an infeasible one-GPU baseline is identified explicitly.')
p('06.03', 'The five sourcing roles and replaceable generation model.',
  'Document whether the chosen class model uses MoE; test supported expert distribution only if that model/setup requires it.',
  'The record distinguishes neural experts from sourcing agents and reports feasibility/overhead, or marks the distribution test inapplicable.')
p('06.04', 'The current API path and local retrieval.',
  'No hybrid-parallel stack now. Revisit one supported combined layout only if model fit or measured demand requires it.',
  'The deferral and model/demand trigger are recorded; two available GPUs alone do not activate this work.')
p('06.05', 'Pinned model artifacts and existing parity/bounds checks.',
  'Profile the slow stage; if justified, add one precision/model-representation comparison using the existing evaluation tools.',
  'Required-condition accuracy is preserved and resource/waiting effects are recorded; a quality regression blocks adoption.')

# Week 7 · Admission, fairness and interruption.
p('07.01', 'Case leases, worker modes and existing application queues.',
  'Document case-versus-engine queue limits; expose waiting/concurrency state through the shared buyer-admission controls.',
  'An operator can identify where a case waits and which limit applies; no cluster scheduler is required.')
p('07.02', 'Current CPU retrieval and external generation.',
  'No GPU-sharing layer now. If shared accelerators become necessary, evaluate one hardware-supported sharing mode.',
  'The deferral is recorded; any later trial checks interference and isolation before shared buyer use.')
p('07.03', 'Existing case budgets, allowances, leases and deadline guards.',
  'Complete per-buyer/team admission limits with visible queue/overload states and a fair concurrency policy.',
  'Concurrent cases respect buyer/team limits and show waiting or rejection; no buyer consumes another’s budget and admitted work remains bounded.')
p('07.04', 'Pause/cancel receipts and known/uncertain charge records.',
  'Complete in-flight status and reconcile-before-retry behavior around existing interruption controls.',
  'Stopping prevents new dispatch; running/uncertain calls remain visible and retries cannot erase or blindly duplicate charges.')
p('07.05', 'Finite application jobs and current worker controls.',
  'No gang scheduler for launch. If real multi-device jobs compete, evaluate an existing placement tool before adding infrastructure.',
  'The exclusion and revisit trigger are recorded; a later trial demonstrates placement/fairness on the actual constrained workload.')

# Week 8 · Operate and evaluate the useful product.
p('08.01', 'Model Service, the API path and pinned retrieval artifacts.',
  'Complete the shared class endpoint comparison and a hosting decision record covering privacy, quality, support and full cost.',
  'A feasible host has named operating responsibility and evidence for its limits; class access is not treated as a production commitment.')
p('08.02', 'Existing application/auth health checks and finite workers.',
  'Add target dependency-readiness checks and graceful shutdown: stop new work, settle or retain in-flight state, then exit.',
  'Startup/outage/shutdown rehearsals keep unready dependencies from accepting new work and preserve case/usage records.')
p('08.03', 'Current local model reuse and call timings.',
  'Add controlled cold/warm startup runs and a warm-capacity cost comparison to the class benchmark.',
  'First-request waits and idle-resource assumptions are recorded; any warm-capacity choice follows declared response needs.')
p('08.04', 'Versioned manifests, local recovery and existing compatibility guards.',
  'Complete one staged target release/rollback procedure; use the simplest suitable rollout method and suppress shadow external actions.',
  'A bad staged release can be contained and recovered without losing current case/usage history or sending duplicate messages.')
p('08.05', 'One runtime generation model plus the working retrieval models.',
  'Add one offline/class task comparison between the baseline and a cheaper candidate through Model Service; keep routing experimental.',
  'The comparison includes condition errors, fallback effort, waiting and full cost; a failed quality check prevents promotion.')
p('08.06', 'Existing permission/version-bound evidence caches and freshness controls.',
  'Verify invalidation for changed evidence/access. Only trial semantic answer reuse on separately identified stable, low-risk text.',
  'Changed prices, permissions or requirements cannot reuse an old answer; any optional reuse reports false matches and benefit.')
p('08.07', 'Working hybrid/TinyBERT retrieval, early mandatory screening and existing comparison tools.', 'Finish independent query/condition labels; run existing lexical, hybrid and reranking comparisons before changing ranking or context packing.', 'A reproducible report shows relevance, missed conditions, waiting and cost; it supports keep/tune/drop choices without inventing gains.')
p('08.08', 'Existing model/retrieval usage and the approved ACC study design.',
  'Join independently scored outcomes to full case cost; execute the four-variant, 240-run study when data/endpoint are ready.',
  'The report compares condition errors, interventions, waiting and full cost across variants; unexecuted runs remain unreported.')
p('08.09', 'Traces, the failed 22 October real-model trial and later offline-checked finding-ID/report-review guards.', 'Fill queue/dependency visibility gaps; retest latest fixes in a newly authorized finite case and rehearse target failures/bursts.', 'Injected dependency, overload and restart failures have inspectable outcomes without unsafe retries or private-text leakage.')
p('08.10', 'The base model and evidence/prompt/control improvements.',
  'No training now. In later capstone work, prepare permitted labels and one adapter trial only for persistent task-specific errors.',
  'Deferral is recorded; any later held-out comparison checks quality/cost and never treats training as refreshed supplier evidence.')
p('08.11', 'Current retrieval/generation separation and simple hosting.',
  'No multiplexing layer now. If several justified owned models waste idle memory, evaluate supported model loading/eviction.',
  'The trigger is measured; a later trial reports memory savings, cold waits and contention before an adoption decision.')
p('08.12', 'The current API and finite application-work controls.', 'Only on a provisioned host that supports pausing, add an isolated pause/resume timing and billing comparison.', 'A timing/billing report records savings, no saving or unsupported controls; free class allocation is not evidence of lower operating cost.')
p('08.13', 'Existing usage, errors and incomplete-case records.',
  'Produce a pilot-capacity sheet with concurrency limits, useful completion and reserved failure headroom.',
  'Declared quality/waiting targets bound the chosen capacity; collection quotas are kept separate from inference capacity.')

# Week 9 · Model selection and worker selection.
p('09.01', 'The single-model baseline and existing Model Service.',
  'Reuse the shared task/model comparison for one experimental routing rule; consider Switchyard only if the simpler prototype proves inadequate.',
  'Every routing/fallback decision is auditable and its quality, waiting and full correction-inclusive cost are compared with the baseline.')
p('09.02', 'Model Service and saved research workloads.',
  'Use the shared replica-routing experiment to compare simple versus KV-aware worker selection, only with separate independent replicas.',
  'The trace identifies worker, queue and reuse outcomes; a single split replica is recorded as having no routing choice.')
p('09.03', 'Finite jobs, the current API path and recorded call timings.',
  'No proactive pool scaler now. If recurring bursts justify owned pools, compare a simple scaling rule against fixed capacity.',
  'The deferred trigger is recorded; a later trial includes startup delay, idle cost and late-capacity failures.')
p('09.04', 'Existing versioned deploy/recovery steps and approval boundaries.',
  'Complete dry-run, backup, deploy and restore instructions with an approval checkpoint; fill missing steps without adding an infrastructure agent.',
  'A rehearsed change/rollback preserves database and usage receipts; unsafe or unapproved changes stop before application.')

# Week 10 · Measurable reliability and one deployment approach.
p('10.01', 'Recorded durations, failures and incomplete outcomes.',
  'Define internal pilot indicators, targets, review windows and an error-budget summary; keep contractual SLAs separate.',
  'A report computes target misses/budget use from scored outcomes; external guarantees stay bounded by measured evidence.')
p('10.02', 'Existing bounded timeouts, retries, fallbacks and reconciliation.',
  'Rehearse dependency failures/overload; add a breaker or admission guard only where existing behavior leaves a demonstrated gap.',
  'Calls stay bounded, progress and uncertain charges survive, and rejected work has an explicit reason without duplicate external actions.')
p('10.03', 'Current versioned local API/worker deployment recipes.',
  'Complete one target deployment definition with secret references, state handling and recovery steps; Terraform is conditional on need.',
  'A reviewed plan recreates a test environment and a restore rehearsal preserves permissions and usage; simpler host deployment remains acceptable.')
p('10.04', 'Existing local API/worker deployment recipes.',
  'Create one Pulumi class example for that scope and compare team/host fit with the simpler alternative.',
  'The comparison selects one approach or keeps the platform default; two parallel infrastructure stacks are not maintained.')
p('10.05', 'Existing version checks, recovery controls and usage receipts.',
  'Complete target drift detection and a restore drill covering current access, case versions and changes made after backup.',
  'Unexpected drift is visible; recovery neither revives revoked permissions nor silently loses later work/usage history.')

# Week 11 · Full case economics.
p('11.01', 'Actual usage receipts, reservations and uncertain-charge records.',
  'Complete a case-cost report for model tokens, retrieval, CPU/storage and infrastructure; missing rates remain unknown.',
  'Known charges reconcile to evidence; free quota and unpriced resources are separated from realistic paid operating costs.')
p('11.02', 'Existing IFM/CPU usage records and cost evidence.',
  'Build an API-versus-GPU comparison sheet using measured utilization plus explicit paid rates, idle time, operations and demand assumptions.',
  'Break-even conclusions identify their assumptions or remain unresolved; university access is never presented as commercial margin.')
p('11.03', 'Per-attempt/stage accounting and deterministic limits.',
  'Complete per-role/case cost visibility; remove repeated prompts/loops only where current condition-coverage checks remain satisfied.',
  'The report traces amplification to stages; reduced context or calls do not silently remove mandatory conditions or hide incomplete outcomes.')
p('11.04', 'Existing comparison tools and baseline checks.',
  'Add one caching, batching, precision or routing configuration to the shared benchmark; freeze all other factors.',
  'The report isolates quality, waiting and correction-inclusive cost effects, including regressions; no combined-change saving is invented.')
p('11.05', 'Deterministic case budgets and model/HTTP/scorer caps.',
  'Complete buyer/team forecasts and alerts around those caps; show infrastructure estimates separately and defer a separate LLM cost agent.',
  'Limits and uncertain reservations survive interruption; estimated, free, known and unpriced spending are clearly distinguished.')

# Week 12 · Shared controls and buyer decisions.
p('12.01', 'The five sourcing roles, workflow, Model Service and budget controls.',
  'Create one operating-responsibility matrix linking deployment, incident, reliability and cost tasks to owners and runbook steps.',
  'Each duty has a responsible role and escalation/approval boundary; no extra sourcing agent is introduced.')
p('12.02', 'Existing revisions, leases, evidence bindings and stale-output guards.', 'Run brief/quote/evidence-change scenarios through current guards; fill only missing explanations of stale work.', 'A changed input blocks stale publication/handover, identifies what changed and preserves prior evidence and usage history.')
p('12.03', 'Native qualification gates, commercial arithmetic and weighted scoring.', 'Validate the existing buyer comparison with current evidence; fill gaps in must-have results, buyer weights and scoring explanations.', 'Low price cannot bypass failed/unknown must-haves; eligible rankings reproduce from current offers and declared buyer weights.')
p('12.04', 'Existing mandate checks, buyer gates and sandbox correspondence.', 'Extend the shared mandate/exception flow to Outlook: routine messages within limits, buyer approval for material changes and commercial outcomes.', 'Within-mandate routine messages proceed; boundary changes/commitments require buyer authority and stale approvals cannot authorize new actions.')

# Week 13 · Complete live communication without rebuilding the existing tools.
p('13.01', 'The case coordinator and existing research, qualification and quotation tools.', 'Complete research→Qualification handover; connect Outlook send/monitor/reply, mandate-bound negotiation, case-thread dashboard and buyer-approved award/rejection notices.', 'An authorized pilot completes RFQ→revisions→buyer decision→final notice; messages are traceable and uncertain sends reconcile without duplicates.')
p('13.02', 'Native role/case/tool permissions and private-local processing.',
  'Extend existing adversarial checks for hostile documents, wrong-case tools and target integration boundaries; expose only permitted actions.',
  'Denied access discloses nothing and malicious content cannot grant authority; target tests retain the same case/source boundaries.')
p('13.03', 'Source passages/dates/versions and the implemented complete-report review.', 'Retest the latest offline fixes in a newly authorized real-model case; resolve remaining questions using permitted sources or supplier replies.', 'Changed, expired or unsupported claims remain unresolved; recommendations link current permitted support or disclose the exact gap.')
p('13.04', 'Mandate, spend, case-version and private-context controls.',
  'Complete buyer exception/spend/takeover controls and live escalation; bind each final notice to the buyer’s approved decision.',
  'Stale or changed approvals cannot send; the buyer can pause/take over, and award/rejection notices match the approved outcome.')
p('13.05', 'Existing regression, benchmark and recorded trial tools.',
  'Extend evaluations to complete case outcomes and buyer interventions, with permitted independent scoring and the shared full-cost comparison.',
  'A report separates replays, class runs and buyer evidence; claimed improvements have baseline comparisons and unresolved limits stay visible.')

# Week 14 · Demonstrate and defend the selected work.
p('14.01', 'Earlier trials, repair evidence and honest Partial or Blocked/provisional states.',
  'Prepare a normal/busy/failure demo using planned two-GPU runs; label delayed-reply replays and confirm Week 14 requirements with Manzoor.',
  'The agreed scenarios show recovery/limits, while replayed mail and incomplete live capability are explicitly distinguished.')
p('14.02', 'Code, manifests, usage records, trial audits and your saved choices.',
  'Create a concise decision/claim register linking selected concepts to deliverables, evidence, cost, tradeoffs and revisit conditions.',
  'Each claim distinguishes proposed, implemented and validated work; pending evidence stays visible and proposal edits await separate approval.')
