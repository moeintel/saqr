"""Column-three sources: recorded trials plus screening/report repairs checked 22 October.

This is build evidence, not a revision to the locked Master. No runtime controls
are changed. Recorded trial results and fresh isolated tests are separate proof.
"""
SOURCES = {
 'fresh_22':('docs/governance/implementation/fresh-saved-validation-2026-10-22/VERIFICATION.json','22 October real-model test: Blocked; not a pass'),
 'feedback_22':('docs/governance/implementation/finding-identity-feedback-2026-10-22/VERIFICATION.json','Later finding-ID/public-safe feedback repair: offline checks only'),
 'packing_22':('docs/governance/implementation/market-correction-packing-2026-10-22/VERIFICATION.json','Correction-packing repair; offline verification and finite limits'),
 'screening':('docs/governance/implementation/requirement-screening-2026-10-21/EXECUTION.json','Implemented early mandatory screening; offline verification'),
 'report_consistency':('docs/governance/implementation/report-consistency-2026-10-22/EXECUTION.json','Earlier complete-report repair; its own offline checkpoint'),
 'report_repairs':('docs/governance/implementation/report-issues-fix-2026-10-21/EXECUTION.json', 'Earlier four report repairs: offline replay and limits'),
 'case_flow':('backend/src/saqr/workflows/case_flow.py', 'Existing case orchestration and specialist hooks'),
 'mandate':('backend/src/saqr/controls/mandate.py', 'Buyer authority and permitted routine actions'),
 'budget':('backend/src/saqr/controls/budget.py', 'Deterministic case spend reservations and reconciliation'),
 'qualification':('backend/src/saqr/agents/qualification.py', 'Mandatory qualification gates and unknowns'),
 'commercial':('backend/src/saqr/agents/commercial_ranking.py', 'Deterministic eligible-offer scoring'),
 'mailbox':('backend/src/saqr/integrations/mailbox/sandbox.py', 'Current filesystem mailbox; no Outlook connection'),

 'activation':('docs/governance/implementation/market-research-activation-2026-10-21/EXECUTION.json','Earlier real IFM research acceptance'),
 'v2':('docs/governance/implementation/unified-research-v2-2026-10-21/EXECUTION.json','21 October unified Research v2 execution'),
 'public':('docs/governance/implementation/public-validation-2026-10-21/RESULTS.json','21 October public run: Partial, historical checkpoint'),
 'repairs':('docs/governance/implementation/public-findings-fix-2026-10-21/EXECUTION.json','21 October repairs: offline audit checkpoint'),
 'correction':('docs/governance/implementation/evidence-correction-2026-10-21/EXECUTION.json','Bounded evidence correction: policy and offline checks'),
 'current_guide':('docs/reviews/2026-10-21-unified-market-research-v2/index.html','21 October Research trials and offline repairs'),
 'public_checks':('docs/governance/implementation/public-validation-2026-10-21/CHECKS.json','21 October privacy and operating audit'),
 'architecture':('docs/architecture.md','Current architecture; newest sections first'),
 'retrieval':('backend/src/saqr/workflows/unified_retrieval.py','Saved/private/public retrieval'),
 'hybrid':('backend/src/saqr/workflows/hybrid_retrieval.py','BM25/vector fusion and fallbacks'),
 'vectors':('backend/src/saqr/storage/vector_index.py','Local sealed vector caches'),
 'encoder':('backend/src/saqr/model_service/embeddings.py','Local CPU encoder'),
 'scorer':('backend/src/saqr/model_service/reranking.py','Local ONNX CPU scorer'),
 'rerank':('backend/src/saqr/workflows/reranking.py','Bounded reranking and usage'),
 'flow':('backend/src/saqr/workflows/unified_research.py','One-Start finite coordinator'),
 'privacy':('backend/src/saqr/workflows/research_privacy.py','Local/private disclosure boundary'),
 'report':('backend/src/saqr/workflows/research_report.py','Current report assembly; offline repairs audited'),
 'provider':('backend/src/saqr/model_service/providers/openai_compatible.py','Actual IFM/client protocol'),
 'model':('backend/src/saqr/model_service/service.py','Shared Model Service and attempts'),
 'worker':('backend/src/saqr/worker.py','Application worker modes'),
 'deploy':('deploy/docker-compose.yml','Local deployment recipe'),
 'recovery':('deploy/README.md','Deployment/recovery boundaries'),
 'access':('backend/src/saqr/controls/access.py','Native role/case permissions'),
 'study':('evaluations/acc/variants.json','Main ACC study remains unexecuted'),
 'benchmark':('evaluations/research/benchmark_compare.py','Offline four-way comparison tooling'),
 'tests':('tests/integration/test_unified_research_v2.py','Unified workflow regression tests'),
 'gate_tests':('tests/security/test_local_research_activation.py','Bounded activation tests'),
}
STATUS = {}
def s(key, now, gap, *sources):
    assert key not in STATUS and all(x in SOURCES for x in sources)
    STATUS[key] = dict(now=now, gap=gap, sources=list(sources))

# Week 1 · The real research trial changes the old offline-only description.
s('01.01','An earlier bounded IFM run reached gated handover; actions/usage are retained.','Latest saved-only case is Blocked/provisional; full five-agent completion remains unproven.','activation','public','model','case_flow','fresh_22','feedback_22')
s('01.02','Schema/native evidence validation and one bounded correction are implemented; one real correction passed.','Broad five-role language quality and repeated correction reliability remain unproven.','provider','correction','current_guide','encoder','scorer')
s('01.03','Actual total model-call and retrieval durations are recorded.','The client returns complete JSON; prefill/decode and token-event timings are missing.','provider','public')
s('01.04','Sealed vector caches and local model reuse are implemented.','These are not LLM KV/prefix caches; provider cache benefit is unmeasured.','vectors','encoder','scorer')
s('01.05','Local CPU vectors/TinyBERT integrate with external IFM requests.','No Saqr multi-GPU or disaggregated LLM deployment is established.','v2','provider')
s('01.06','The latest run records elapsed time, attempts and incomplete output.','No measured useful-throughput/SLO result for the full five-agent service.','public','study','fresh_22','feedback_22')
s('01.07','Artifact manifests, config versions and durable receipts exist.','Benchmark freezes need renewal after code changes; main-model release comparison is pending.','activation','benchmark','study')

# Week 2 · Local retrieval work is not provider-engine observability.
s('02.01','IFM serves model requests; the encoder/scorer use local CPU.','GPU memory/context/concurrency fit for the proposed hosted candidate is untested.','provider','encoder','scorer')
s('02.02','Local embedding/scoring batches are implemented.','Continuous batching inside the external LLM engine is not verified or benchmarked.','encoder','rerank','provider')
s('02.03','API inference and local vector retrieval are operational in the trial.','The provider’s LLM paging configuration and GPU capacity are unverified.','v2','provider')
s('02.04','Vector-cache reuse is bound to native revisions and access.','LLM prefix-cache off/on benefit remains unmeasured.','vectors','hybrid')
s('02.05','API, collection, retrieval and queued research workers were verified.','These coordinate application work; no GPU fleet scheduler is demonstrated.','public_checks','worker','deploy','recovery')
s('02.06','One-Start research coordinates finite collection and local cache builds.','No LLM replica router, P/D pools, NIXL or fleet Planner is deployed.','flow','deploy')
s('02.07','Real checkpoint/scorer timings and cumulative HTTP/model usage are saved.','TTFT/ITL, provider queue time and complete infrastructure cost remain missing.','public','provider')

# Week 3 · ONNX is now relevant locally, not as proof of an LLM engine.
s('03.01','The real IFM API path has completed research synthesis.','No validated vLLM/managed-GPU serving benchmark or engine comparison.','activation','public','provider')
s('03.02','Local vector/scoring memory bounds and failure paths are implemented.','Main-LLM GPU allocation/preemption has not been profiled.','vectors','rerank')
s('03.03','TinyBERT scoring has bounded batches; model calls have finite deadlines.','LLM continuous-batching/chunked-prefill scheduling is unmeasured.','rerank','provider')
s('03.04','Shared instructions pass through the working IFM client.','Automatic LLM prefix caching and its benefit have not been tested.','provider')
s('03.05','Pinned local retrieval models run on CPU; TinyBERT uses ONNX Runtime.','This is not a compiled main-LLM engine; no TensorRT/LLM conversion is proven.','encoder','scorer')
s('03.06','An earlier public run recorded retrieval checkpoints of 480/128 ms.','These are two observations, not GPU capacity/p95 or token-stream benchmarks.','public','provider')

# Week 4 · The new coordinator is an application coordinator.
s('04.01','Unified research coordinates search, collection, builds and re-query.','LLM hosting remains external; a Dynamo fleet is not implemented.','flow','provider')
s('04.02','Saqr has one external research-model route.','No multi-replica KV-aware routing or queue/reuse comparison.','provider','deploy')
s('04.03','Prompt-heavy public synthesis has executed through IFM.','No separated prefill/decode pools or interference/transfer-cost experiment.','public','provider')
s('04.04','Evidence-FK vector stores and exact passage references exist.','Application vectors are not attention KV state; no NIXL transfer layer.','vectors','retrieval')
s('04.05','Finite application workers and request/deadline allowances run.','No observed LLM fleet scaling, placement or elastic-GPU controller.','flow','worker','deploy')
s('04.06','Local recovery/usage controls and bounded correction exist; public/report repairs have offline proof.','Target failover/restore and repeated full-case recovery remain unproven.','flow','repairs','current_guide','recovery')

# Week 5 · Existing CPU execution must not be called model parallelism.
s('05.01','Encoder/TinyBERT CPU execution and durations are recorded.','No main-model GPU memory/compute/communication profile.','encoder','scorer','public')
s('05.02','One external runtime model serves the local trial.','No replicated training or measured multi-replica serving; these remain deferred.','provider','deploy')
s('05.03','Five specialists and research stages coordinate application tasks.','They do not split neural model layers; pipeline-parallel serving is absent.','flow','model')
s('05.04','BM25/vector fusion plus local TinyBERT are implemented and active.','This ranks evidence, not inference workers; Lab 08 engine/KV routing is untested.','retrieval','v2')
s('05.05','Parent/child leases and finite queues protect research work.','FIFO/SJF/priority/EDF model-queue fairness has not been measured.','flow','worker')
s('05.06','The context controller and finite research coordinator exist.','Neither is an adaptive GPU batching/SLO controller.','flow','study')

# Week 6 · Distinguish neural deployment from application roles.
s('06.01','The coordinator has sequential/recoverable application stages.','No pipeline-parallel LLM or stage-bubble measurements; deferred in initial scope.','flow','deploy')
s('06.02','Local retrieval runs on CPU; IFM handles external generation.','No Saqr tensor-parallel deployment or matched distributed timing.','encoder','scorer','provider')
s('06.03','The five specialists remain business roles; IFM is the model route.','No expert-parallel/all-to-all deployment evidence.','model','provider')
s('06.04','The current trial combines CPU retrieval with external inference.','No multi-GPU topology or hybrid-parallelism implementation.','v2','deploy')
s('06.05','Pinned local artifacts and native parity/bounds checks exist.','Main-model GPU profiling and quality-safe precision comparison are pending.','encoder','scorer','study')

# Week 7 · Bounded application concurrency is now stronger.
s('07.01','Research coordinator, child/action leases and worker modes are separate.','No cluster/request/LLM-engine scheduler measurement.','flow','worker','tests')
s('07.02','Encoder/scorer execute on local CPU.','MPS/MIG/time-sliced GPU tenancy is not used or tested.','encoder','scorer')
s('07.03','Parent/child allowances and query/scorer publication-deadline guards operate.','End-to-end LLM admission/fairness under concurrent buyer load remains unproven.','flow','rerank','tests')
s('07.04','Pause/deadline guards and known/uncertain usage survive research interruption.','Synchronous local inference can overrun; hard cancellation is not guaranteed.','flow','rerank')
s('07.05','There is no multi-device local model-placement requirement.','No gang scheduler, GPU-fragmentation or topology benchmark; deferred.','deploy','provider')

# Week 8 · Record local activation without rewriting the Master.
s('08.01','Live IFM K2 research calls and pinned local retrieval artifacts work.','The Master’s conditional managed-endpoint/GPU candidate remains unvalidated.','activation','v2','provider')
s('08.02','API/auth health and finite workers were verified; IFM calls completed.','App health is not model readiness; target startup/draining proof is missing.','public_checks','provider')
s('08.03','Local encoder/scorer reuse and external-call timing are available.','LLM cold/warm startup and billable target-host hours are unmeasured.','encoder','scorer','provider')
s('08.04','Versioned activation, manifests and local recovery controls exist.','Cloud rollout/rollback and a measured main-model release comparison are pending.','v2','recovery','study')
s('08.05','One runtime LLM plus separate embedding/reranking models run.','Retrieval models do not form an LLM cascade; no model-router comparison.','model','encoder','scorer')
s('08.06','Version/access-bound vector caches and local model reuse work; freshness repair has offline proof.','No validated semantic answer cache or measured LLM prefix-cache benefit.','vectors','hybrid','repairs')
s('08.07','Hybrid/TinyBERT and early screening executed in the latest saved-only trial.','Latest case remains Blocked; independent ranking quality and current handover are not established.','retrieval','v2','public', 'screening', 'report_consistency','fresh_22','feedback_22')
s('08.08','Actual research-call and retrieval usage are recorded.','The approved four-variant, 240-run ACC comparison remains unexecuted.','public','study')
s('08.09','Latest real-model trial failed on invented IDs and a timeout; later ID/packing repairs have offline checks.','A successful latest-fix real-model review, target recovery and burst-capacity evidence remain missing.','current_guide','correction','provider', 'report_consistency','fresh_22','feedback_22','packing_22')
s('08.10','The runtime uses existing model artifacts without adaptation.','LoRA training/serving remains later capstone work.','encoder','scorer','provider')
s('08.11','CPU retrieval models coexist with the external IFM route.','This is not dynamic LLM loading/eviction; multiplexing is not implemented.','encoder','scorer','provider')
s('08.12','Finite local workers and calls run under explicit allowances.','No managed-endpoint pause/resume implementation or measurement is shown.','flow','worker','recovery')
s('08.13','One bounded real public trial ended at its HTTP quota after 244.7 s.','This is not a model-capacity/headroom benchmark; target load remains untested.','public')

# Week 9 · Active evidence ranking does not mean model/worker routing.
s('09.01','Model Service routes research to the configured IFM provider.','No classifier, multi-LLM router or measured fallback/cascade.','provider','model')
s('09.02','BM25/vector/TinyBERT choose evidence locally.','They do not route inference workers; no Dynamo/KV-aware fleet.','retrieval','provider')
s('09.03','Application jobs have finite, recoverable stage boundaries.','No P/D pool Planner or proactive GPU autoscaling.','flow','worker')
s('09.04','Owner-approved activation is versioned, narrowly validated and audited.','No autonomous infrastructure agent; cloud apply/rollback evidence is pending.','gate_tests','v2','recovery')

# Week 10 · Tests and trial evidence are not an SLA.
s('10.01','Real run duration, failures and allowance exhaustion are observable.','No full-service SLI window/error budget or measured target availability.','public','study')
s('10.02','Timeout/fallback guards and bounded robots-redirect/service-priority repairs passed offline checks.','Improved live acquisition yield, oversize outcomes and full overload behavior remain unproven.','repairs','public','tests','rerank')
s('10.03','Local deployment/worker recipes exist.','No reviewed Terraform cloud plan/apply/state receipt in the examined evidence.','deploy','recovery')
s('10.04','No Pulumi deployment is established.','It remains an alternative, not an additional current requirement.','deploy','recovery')
s('10.05','Native version checks and local recovery/guard paths exist.','Target-host drift/restore and accounting-safe cloud rollback are still pending.','flow','recovery')

# Week 11 · A free API quota is not zero full service cost.
s('11.01','Real model units and HTTP/scorer usage, including uncertainty, are retained.','Owner-confirmed API quota records zero API price; infrastructure is unpriced.','activation','public')
s('11.02','External IFM calls and local CPU retrieval have actual usage records.','No measured managed-GPU idle/startup bill or API/GPU break-even.','public','provider')
s('11.03','Per-attempt accounting and research-stage usage are implemented.','Full five-agent cost per correct, on-time package has not been measured.','model','public','study')
s('11.04','Local ranking timing and offline comparison tools exist.','No independent evidence that hybrid/reranking improves full sourcing quality/cost.','public','benchmark')
s('11.05','Finite model/HTTP/byte/scorer limits operate; the public quota stopped the run.','These are not cloud-bill caps; target infrastructure costs remain unpriced.','flow','public')

# Week 12 · Buyer authority and source exclusions remain native controls.
s('12.01','The existing five sourcing roles share one case; no roles were added.','Lecture infrastructure personas are not product agents or missing requirements.','architecture','model','case_flow','budget')
s('12.02','Revision/lease/source-mode guards, correction bindings and source/coverage checks are implemented.','Scored multi-agent outcomes and complete current review remain pending.','tests','correction','current_guide','study', 'screening', 'report_consistency','fresh_22','feedback_22')
s('12.03','Mandatory gates remain; offline repairs separate supplier rows and preserve third-party labels/unknown websites.','Starting rows are not verified suppliers; current evidence, complete review and selected handover remain required.','repairs','public','report','qualification','commercial','report_repairs', 'screening', 'report_consistency','fresh_22','feedback_22')
s('12.04','Gated handover ran in an earlier bounded case; buyer controls remain.','Latest public run cannot hand over; live mail and purchases stay disabled.','activation','public','mandate','mailbox', 'report_consistency','fresh_22','feedback_22')

# Week 13 · The latest defects qualify broad claims about memory correctness.
s('13.01','One-Start research executes; qualification and quotation tools exist. Latest case is Blocked.','Latest report is Blocked/provisional; full five-agent completion and live supplier email remain unavailable.','flow','current_guide','architecture','case_flow','qualification','commercial','mailbox', 'screening', 'report_consistency','fresh_22','feedback_22')
s('13.02','Native access/private-local controls and public-only syntax feedback have offline checks.','Broader adversarial acceptance and target operating evidence remain pending.','privacy','tests','repairs', 'screening', 'report_consistency','fresh_22','feedback_22')
s('13.03','Complete-report review and provisional labels exist; latest real-model case is Blocked.','Latest ID-feedback/packing fixes are offline-checked only; successful real review and independent quality remain unproven.','current_guide','report','repairs','report_repairs', 'screening', 'report_consistency','fresh_22','feedback_22','packing_22')
s('13.04','Private-only acceptance stayed local; the public model call sent no private sources.','Provider/target operating acceptance is broader than this local privacy check.','v2','public','privacy','mandate','budget','mailbox')
s('13.05','Regression/benchmark tools, an earlier real correction and the latest blocked trial are recorded.','Independent relevance/quality, full-case customer benefit and target operations remain unproven.','current_guide','study','benchmark','fresh_22','feedback_22')

# Week 14 · Real calls supersede the old replay-only description, not the rubric.
s('14.01','Recorded trials and offline repairs exist; latest saved-only case is Blocked/provisional.','No complete normal/peak/failure five-agent pilot; full lesson details remain locked.','v2','current_guide','study', 'report_consistency','fresh_22','feedback_22')
s('14.02','Code, artifact manifests, usage receipts and local trial audits are inspectable.','Independent quality, full cost and target recovery evidence are still incomplete.','v2','public','study','recovery','fresh_22','feedback_22')
