"""Next steps reconciled to column three, not approved product changes.

Keep working components. Recommend only a remaining validation, missing evidence,
or a conditional addition. The field named 'add' supplies the visible 'Next' line
for compatibility with the existing review data format.
"""
ADVICE = {}
def a(key, add, why, leave):
    assert key not in ADVICE
    ADVICE[key] = dict(add=add, why=why, leave=leave)

# Week 1 · One traceable production service.
a('01.01', 'Keep the traces; validate a complete five-agent sourcing case.', 'Close the gap beyond one research handover.', 'Rebuilding the harness or adding another framework.')
a('01.02', 'Keep schema checks; extend real-output validation across roles.', 'Find failures outside the tested Research path.', 'Rebuilding validation or transformer internals.')
a('01.03', 'Keep total timings; test short/long inputs and outputs.', 'Identify the source of user-visible delays.', 'Phase timings without engine/token events; P/D pools now.')
a('01.04', 'Keep vector caches; test LLM prefix reuse only if exposed.', 'Check a separate, still-unmeasured optimization.', 'Rebuilding vector caches or assuming they cache answers.')
a('01.05', 'Measure the working API route under realistic load first.', 'See whether different hosting is actually needed.', 'Multi-GPU work without a measured or course requirement.')
a('01.06', 'Join existing timing records to correctness/deadline scores.', 'Measure useful outcomes rather than mere call completion.', 'A second usage ledger or throughput without quality.')
a('01.07', 'Reuse manifests; renew benchmark freezes after code stabilizes.', 'Make the next comparison reproducible.', 'Rebuilding tracking; mandatory MLflow adoption.')

# Week 2 · Validate the engine before tuning it.
a('02.01', 'GPU-fit tests only if the managed-GPU candidate is selected.', 'The current API does not expose GPU memory.', 'Buying or profiling a GPU just for an API trial.')
a('02.02', 'Keep local batches; compare LLM batching only on a controlled engine.', 'Avoid confusing scorer batching with LLM scheduling.', 'A custom batching engine or speculative tuning.')
a('02.03', 'No runtime addition now; verify paging if an engine is selected.', 'Paging belongs to that engine, not vector search.', 'A custom PagedAttention implementation.')
a('02.04', 'Keep revision-bound caches; test prefix reuse only if supported.', 'Validate benefit without duplicating cache controls.', 'Semantic reuse of supplier answers by default.')
a('02.05', 'Keep workers; document their limits versus the IFM boundary.', 'Make responsibility clear without another orchestrator.', 'Replacing workers or describing them as a GPU fleet.')
a('02.06', 'No fleet addition; retain the finite one-Start coordinator.', 'There is no demonstrated replica-routing need.', 'Dynamo, NIXL, P/D pools and a fleet Planner now.')
a('02.07', 'Reuse receipts; add full-cost reconciliation and exposed token events.', 'Complete missing cost/timing evidence.', 'A new trace system or inferred TTFT/ITL.')

# Week 3 · One fair serving benchmark.
a('03.01', 'Benchmark IFM first; add vLLM only for agreed serving scope.', 'Use the working model route as the baseline.', 'Replacing the API simply to claim engine ownership.')
a('03.02', 'Keep local bounds; profile GPU allocation only if self-hosting.', 'Test the resource actually under Saqr’s control.', 'A GPU allocator or profiling inaccessible provider internals.')
a('03.03', 'Keep scorer batches; test LLM scheduling only if controlled.', 'Isolate a real long-input interference problem.', 'New scorer batching or concurrent ACC/engine changes.')
a('03.04', 'Test LLM prefix-cache off/on only where configuration is exposed.', 'Establish the missing prompt-reuse evidence.', 'Assuming working IFM calls prove prefix-cache benefit.')
a('03.05', 'Keep the working CPU/ONNX retrieval path; nothing new now.', 'Avoid replacing a functioning component.', 'Another ONNX conversion or speculative TensorRT work.')
a('03.06', 'Extend two checkpoint observations into a repeatable load matrix.', 'Measure distributions and failures, not isolated speed.', 'Calling retrieval timings LLM p95 or GPU capacity.')

# Week 4 · Larger fleets require a measured reason.
a('04.01', 'Keep the coordinator; document its boundary with external IFM.', 'Explain the built architecture accurately.', 'Dynamo or a replacement research coordinator.')
a('04.02', 'No router now; revisit only after replica demand is measured.', 'Avoid complexity with no worker choice.', 'KV-aware routing for the current API integration.')
a('04.03', 'Measure long-prompt interference before considering a split.', 'Establish whether there is a problem to solve.', 'P/D pools without control of a serving engine.')
a('04.04', 'Keep evidence/vector stores; no KV-transfer addition now.', 'Application memory already has its own implementation.', 'NIXL or a second evidence store.')
a('04.05', 'Use worker records to measure demand before any fleet proposal.', 'Avoid scaling from assumptions.', 'Grove/elastic GPU automation now.')
a('04.06', 'Keep the offline repair proof; rehearse target restore and fresh public review.', 'Extend evidence beyond local recovery and offline replay.', 'Reimplementing completed repairs or claiming fleet failover.')

# Week 5 · Hardware and request scheduling.
a('05.01', 'Reuse CPU timings; add GPU profiling only for selected hosting.', 'Profile a relevant resource rather than a hypothetical one.', 'Multi-GPU setup without a fit/capacity trigger.')
a('05.02', 'No replicas/training now; measure actual API service limits.', 'Separate current demand from future distribution.', 'Distributed training or extra replicas without need.')
a('05.03', 'No pipeline addition; test single-device fit only if hosting.', 'The existing agent stages are not model layers.', 'Splitting the five roles into GPU stages.')
a('05.04', 'Keep evidence ranking; add one lab test only for a real queue issue.', 'Apply the remaining serving lesson where useful.', 'Re-adding hybrid/TinyBERT or every lab policy.')
a('05.05', 'Keep leases; add mixed short/long-case waiting measurements.', 'Detect unfair waiting before changing queue policy.', 'Complex priorities or assumed true job lengths.')
a('05.06', 'No adaptive controller now; measure a fixed-policy baseline.', 'Check that adaptation would solve a measured problem.', 'Equating ACC with a GPU batching controller.')

# Week 6 · Distribution is knowledge, not automatic product scope.
a('06.01', 'Keep application stages; study pipeline bubbles in the lab.', 'Cover the concept without unnecessary runtime changes.', 'Turning business roles into model stages.')
a('06.02', 'No tensor parallelism now; revisit a measured hosting limit.', 'The present model route is external.', 'Extra GPUs or synchronization work now.')
a('06.03', 'Document the model/agent distinction; no new runtime component.', 'Avoid presenting product personas as neural experts.', 'Expert-parallel infrastructure without a serving need.')
a('06.04', 'Keep CPU retrieval plus external inference; no cluster now.', 'Preserve a working, simpler deployment.', 'Hybrid-parallel topology solely for course coverage.')
a('06.05', 'Keep pinned artifacts; quality-test any proposed precision revision.', 'Protect useful output when an optimization is proposed.', 'Unrequested model conversion or silent quantization.')

# Week 7 · Bound capacity and preserve known usage.
a('07.01', 'Keep leases/workers; document the three scheduling boundaries.', 'Explain which limits Saqr actually controls.', 'A replacement scheduler or GPU-scheduler claims.')
a('07.02', 'No GPU-sharing addition; retain CPU retrieval.', 'There is no demonstrated shared-accelerator need.', 'MPS/MIG/time slicing now.')
a('07.03', 'Keep allowances; add concurrent-case admission/fairness tests.', 'Validate service under competing buyer requests.', 'Reimplementing existing deadline and budget guards.')
a('07.04', 'Keep cancellation/accounting guards; test target-host recovery later.', 'Extend proof beyond tested local interruption.', 'Blind retries or a hard-cancellation guarantee.')
a('07.05', 'No runtime addition; cover placement constraints in course labs.', 'Current Saqr has no multi-device placement job.', 'A gang scheduler or GPU cluster now.')

# Week 8 · The strongest direct connection to Saqr’s current study.
a('08.01', 'Keep working IFM/artifacts; validate GPU hosting only if selected.', 'The API path works; the alternative host is still conditional.', 'Reconnecting IFM or deploying an unneeded fleet.')
a('08.02', 'Keep app health; validate target model readiness/draining if hosted.', 'Complete the untested operating boundary.', 'Rebuilding health checks or treating them as model readiness.')
a('08.03', 'Keep local model reuse; measure hosted cold/warm cost only if used.', 'Price the deployment actually chosen.', 'An always-warm replica for the existing API trial.')
a('08.04', 'Keep release records; complete candidate-quality and target-restore proof.', 'Extend existing controls into operating evidence.', 'A second fleet or duplicated supplier sends.')
a('08.05', 'Keep one LLM; complete its quality/time/cost baseline.', 'A second model needs a measured reason.', 'Classifiers, cascades and fallback routing now.')
a('08.06', 'Keep repaired cache/freshness checks; obtain a fresh current public checkpoint.', 'Offline recovery is proven; current live evidence still needs review.', 'New cache infrastructure, repeated repairs or semantic answer reuse.')
a('08.07', 'Keep active hybrid/TinyBERT; run independent relevance evaluation.', 'Execution works; ranking benefit is still unproven.', 'Re-adding vectors/reranking or automatic quality promotion.')
a('08.08', 'Join existing usage to outcomes in the approved four-variant study.', 'Measure whether ACC improves useful outcomes at full cost.', 'A duplicate usage ledger, new arms or assuming ACC wins.')
a('08.09', 'Keep audited repairs; complete fresh public review/handover, then test bursts.', 'Establish current outcomes before scaling claims.', 'Repeating repairs or adding multi-GPU worker policies.')
a('08.10', 'No addition now; leave adaptation in later capstone work.', 'Baseline quality is not yet established.', 'LoRA training/serving in the current build.')
a('08.11', 'Keep current model separation; no dynamic LLM multiplexing now.', 'Retrieval models already have distinct local functions.', 'A model loading/eviction layer without need.')
a('08.12', 'Add endpoint pause/resume only if provisioned GPU hosting is chosen.', 'That cost-saving mechanism needs an owned endpoint.', 'An autoscaling fleet for the current external API.')
a('08.13', 'Load-test the current API service before proposing replicas.', 'Find useful capacity beyond one quota-bounded trial.', 'Replica purchases based on a single research run.')

# Week 9 · Model routing, replica routing and operational authority differ.
a('09.01', 'Keep Model Service; add routing only after a measured model gap.', 'Avoid replacing a working provider boundary.', 'Switchyard or a new router by default.')
a('09.02', 'Keep evidence ranking; no inference-worker router now.', 'These solve different problems.', 'Dynamo/KV routing without multiple controlled replicas.')
a('09.03', 'No pool scaler now; measure demand and hosting economics first.', 'There is no demonstrated spare-pool need.', 'Proactive P/D pools or a GPU Planner now.')
a('09.04', 'Keep audited activation; add target change/restore rehearsal.', 'Validate deployment changes beyond local config activation.', 'A new approval system or autonomous infrastructure agent.')

# Week 10 · Reliability and reproducibility.
a('10.01', 'Turn recorded timings/failures into an SLI window and breach report.', 'Add service-level evidence the receipts alone cannot provide.', 'SLA promises or another monitoring stack by default.')
a('10.02', 'Keep offline-tested redirect/timeout guards; measure fresh yield and overload.', 'Live acquisition and service behavior remain unmeasured after repair.', 'Blind retries or reimplementing existing guards.')
a('10.03', 'Add one reviewed Terraform plan only if target provisioning needs it.', 'Reproduce the chosen cloud setup beyond local Compose.', 'Unreviewed apply or an unnecessary platform migration.')
a('10.04', 'No Pulumi addition if another IaC approach is selected.', 'One reproducible approach is sufficient.', 'Two IaC stacks for course coverage.')
a('10.05', 'Keep local version/recovery checks; test target drift and restore.', 'Supply missing target-host operating evidence.', 'A replacement recovery layer or old billing snapshots.')

# Week 11 · Full service economics.
a('11.01', 'Reuse usage records; price local CPU/storage and reconcile quota costs.', 'Zero API price does not establish zero service cost.', 'Another token ledger or treating unknown usage as free.')
a('11.02', 'Compare actual API demand with GPU costs only if hosting is considered.', 'Avoid pricing an endpoint that is not currently deployed.', 'Automated API/GPU switching before evidence.')
a('11.03', 'Join existing attempt costs to scored five-agent outcomes.', 'Obtain full cost per correct, on-time package.', 'A duplicate ledger or ignoring failed work.')
a('11.04', 'Use existing comparison tools with independent labels/full costs.', 'Test the active ranking choices rather than assume benefit.', 'Rebuilding evaluators or automatic promotion.')
a('11.05', 'Keep finite limits; add full-cost forecasts for the chosen deployment.', 'Cover expenses outside recorded call allowances.', 'A new cost agent or an assumed cloud-bill guarantee.')

# Week 12 · Apply coordination rules without copying the teaching personas.
a('12.01', 'Keep five roles; no extra personas to implement.', 'The existing product already fits the coordination lesson.', 'DevOps/Reliability/Cost product agents.')
a('12.02', 'Keep repaired version/freshness guards; score stale-state cases.', 'Extend passing regressions into measured multi-agent outcomes.', 'Duplicate version checks or repeating the completed repair.')
a('12.03', 'Keep repaired labels/rows; gather current company evidence and complete handover.', 'Separate possible leads from verified qualification evidence.', 'New scoring rules, repeated label repairs or bypassing qualification.')
a('12.04', 'Keep buyer gates; validate a complete current public handover.', 'The earlier bounded handover does not prove the full path.', 'Rebuilding approvals; live mail before its release gates.')

# Week 13 · Prove the existing five-agent service.
a('13.01', 'Keep one-Start orchestration; complete review/handover, then five-agent proof.', 'Finish the outcome rather than rebuild the workflow.', 'A new planner or coordinator.')
a('13.02', 'Keep audited access/privacy/label checks; extend adversarial acceptance.', 'Broaden protection evidence beyond passing offline regressions.', 'Rebuilding permissions, repeating label fixes or exposing private evidence.')
a('13.03', 'Keep repaired freshness/identity checks; validate fresh coverage and current review.', 'Offline replay does not establish improved live coverage.', 'Repeating completed repairs, new memory infrastructure or learned ACC.')
a('13.04', 'Keep private-local processing; complete provider/target privacy acceptance.', 'Local isolation proof is narrower than deployment acceptance.', 'Another mandate system or broad private-data disclosure.')
a('13.05', 'Reuse regression/benchmark tools; complete independent labels and ACC runs.', 'Supply the still-missing quality and autonomy evidence.', 'New evaluators, learned ACC or specialization now.')

# Week 14 · Public outline only; detailed lesson remains locked.
a('14.01', 'Extend existing real trials into the agreed normal/peak/failure demo.', 'Complete service evidence beyond a Partial research run.', 'Invented locked-week requirements or a fleet solely for demo.')
a('14.02', 'Assemble existing receipts with the missing quality/cost/restore results.', 'Produce one defensible reproduction package.', 'Rebuilding audit tools or presenting estimates as results.')
