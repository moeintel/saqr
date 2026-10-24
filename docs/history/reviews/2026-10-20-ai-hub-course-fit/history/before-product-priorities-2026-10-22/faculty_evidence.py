"""Column five: artifacts available now versus evidence still needed.

These are review recommendations, not new scope or reported research results.
Owned-engine experiments remain conditional; separate course labs still apply.
"""
EVIDENCE = {}
def f(key, show, missing, *sources):
    assert key not in EVIDENCE
    EVIDENCE[key] = dict(show=show, missing=missing, sources=list(sources))

# Week 1 · Explain the running service and its limits.
f('01.01', 'Earlier IFM acceptance receipt: actions, usage, review and gated handover.', 'A complete five-agent case; the latest public Research run remains Partial.', 'activation', 'public', 'architecture')
f('01.02', 'Provider schema checks and the recorded rejection/resume example.', 'Scored real outputs across all five roles, including invalid-output handling.', 'provider', 'activation')
f('01.03', 'Recorded whole-call and retrieval timings; explain where the client can measure.', 'Short/long input-output comparisons; prefill/decode timings require provider events.', 'provider', 'public')
f('01.04', 'Local vector-cache code, manifests and reuse checks; distinguish these from attention state.', 'LLM prefix-reuse measurements only if the provider exposes that control.', 'vectors', 'encoder', 'scorer')
f('01.05', 'Current configuration: CPU retrieval plus an external LLM; explain this starting choice.', 'Realistic API load results; distributed work only if measured need or course scope requires it.', 'v2', 'provider')
f('01.06', 'Public-run timing, attempts and Partial outcome as an honest baseline.', 'Correct, on-time packages per workload and their full cost.', 'public', 'study')
f('01.07', 'Versioned artifacts, activation receipts and existing comparison tooling.', 'A fresh code/data/model freeze and reproducible quality comparison after the repairs.', 'v2', 'benchmark', 'repairs')

# Week 2 · Provider integration does not prove engine internals.
f('02.01', 'Working API/CPU configuration and the proposed hosting boundary.', 'GPU memory/context/concurrency fit only if the managed-GPU candidate is selected.', 'provider', 'encoder', 'scorer')
f('02.02', 'Encoder/scorer batch bounds in code; explain their difference from LLM batching.', 'A controlled-engine batching comparison only if that serving experiment is agreed.', 'encoder', 'rerank', 'provider')
f('02.03', 'The actual provider integration; identify paging as an engine responsibility.', 'Provider paging evidence, or an owned-engine test if selected; no paging claim now.', 'provider', 'v2')
f('02.04', 'Revision/access-bound vector-cache checks and invalidation behavior.', 'LLM prefix-cache off/on results only where supported; no semantic answer-cache claim.', 'vectors', 'hybrid')
f('02.05', 'Worker modes and deployment recipe; explain app coordination versus model serving.', 'Documented operational ownership/limits for the deployment actually used.', 'worker', 'deploy', 'provider')
f('02.06', 'One-Start coordinator code and finite child-job boundaries.', 'No fleet demonstration needed now; confirm required serving depth with Manzoor.', 'flow', 'deploy')
f('02.07', 'Saved checkpoint/scorer timings and cumulative model/HTTP usage.', 'Full infrastructure cost; token-event metrics only if exposed by the provider.', 'public', 'provider')

# Week 3 · Distinguish observations, benchmarks and conditional engine work.
f('03.01', 'Real IFM synthesis receipts as the available serving baseline.', 'Repeatable API load results; matched vLLM comparison only if agreed.', 'activation', 'public')
f('03.02', 'Local memory/bounds checks; explain that provider GPU allocation is outside Saqr.', 'GPU allocation/preemption measurements only if Saqr self-hosts.', 'vectors', 'rerank', 'provider')
f('03.03', 'Bounded TinyBERT batches and finite model-call deadlines.', 'Long-input interference results; engine scheduling tests only with engine control.', 'rerank', 'provider')
f('03.04', 'The actual prompt/client path; explain which repeated instructions could be reused.', 'Supported LLM prefix-cache off/on measurements; no benefit established yet.', 'provider')
f('03.05', 'Pinned CPU/ONNX retrieval artifacts and audited offline neural execution.', 'No extra conversion now; main-LLM compilation evidence only if that option is selected.', 'scorer', 'repairs')
f('03.06', 'Two public retrieval observations, 480/128 ms, labelled as individual measurements.', 'Repeated workload distributions, failure rates and exposed streaming metrics; no p95 claim yet.', 'public', 'provider')

# Week 4 · Fleet features are not automatic project requirements.
f('04.01', 'Coordinator code and external-provider boundary in the architecture.', 'A concise ownership explanation; Dynamo implementation only if fleet scope is agreed.', 'flow', 'architecture', 'provider')
f('04.02', 'Single-provider configuration; explain why no replica chooser currently exists.', 'Replica-routing evidence only after a measured multi-replica need.', 'provider', 'deploy')
f('04.03', 'A completed prompt-heavy IFM synthesis and the current integrated API path.', 'Long-prompt interference evidence; split-pool tests only if hosting permits and need is shown.', 'public', 'provider')
f('04.04', 'Evidence-linked vector storage; distinguish application evidence from attention KV state.', 'No KV-transfer implementation needed now; test transfer only if distributed hosting is chosen.', 'vectors', 'retrieval')
f('04.05', 'Finite worker/job/deadline configuration as the current operating design.', 'Demand and headroom measurements before considering elastic GPU placement.', 'flow', 'worker', 'deploy')
f('04.06', 'Recovery controls plus the completed offline public-output repair audit.', 'Target restore/failover rehearsal; a fresh public run is still needed after repair.', 'repairs', 'flow', 'recovery')

# Week 5 · Keep hardware and business workflows distinct.
f('05.01', 'Measured CPU encoder/scorer execution and pinned runtime settings.', 'GPU compute/memory/communication profiling only for selected GPU hosting.', 'encoder', 'scorer', 'public')
f('05.02', 'One external model route; explain the absence of replicated model workers.', 'Actual API capacity measurements; replicas/training only for agreed, justified scope.', 'provider', 'deploy')
f('05.03', 'Five business-role handoffs and application stages; explain their purpose.', 'No model-layer pipeline now; a fit study is needed only if self-hosting is chosen.', 'architecture', 'flow')
f('05.04', 'Active hybrid/TinyBERT receipts; explain evidence ranking versus worker routing.', 'Separate Lab 08 evidence if assigned; a Saqr queue-policy experiment only for a real gap.', 'v2', 'retrieval')
f('05.05', 'Existing finite queues, leases and worker code.', 'Mixed short/long-case wait times and fairness before selecting a new scheduling policy.', 'flow', 'worker')
f('05.06', 'The rule-based context controller and finite coordinator; explain their distinct jobs.', 'Fixed-policy performance first; adaptive GPU batching only after a measured need.', 'flow', 'study')

# Week 6 · Understanding can be shown without building unused infrastructure.
f('06.01', 'Application-stage design; explain why it is not neural pipeline parallelism.', 'Assigned lab evidence if required; no Saqr pipeline/bubble experiment in current scope.', 'flow', 'architecture')
f('06.02', 'CPU retrieval/external inference configuration; explain the deployment choice.', 'Tensor-parallel timings only if a future hosting limit requires that experiment.', 'encoder', 'provider')
f('06.03', 'Five specialist roles and Model Service; distinguish personas from neural experts.', 'Assigned expert-parallel lab evidence if required; no product all-to-all experiment now.', 'architecture', 'model')
f('06.04', 'The actual CPU-plus-API architecture and current deployment recipe.', 'Hybrid-parallel topology results only if a measured distributed requirement arises.', 'v2', 'deploy')
f('06.05', 'Pinned artifact manifests and existing parity/bounds checks.', 'Independent quality comparison for any proposed precision change; GPU profiling only if hosted.', 'encoder', 'scorer', 'benchmark')

# Week 7 · Local guards do not establish fleet behavior.
f('07.01', 'Coordinator, child leases and worker modes; explain the three scheduling levels.', 'Measured concurrent service behavior; cluster/engine scheduling evidence only where controlled.', 'flow', 'worker', 'tests')
f('07.02', 'CPU runtime configuration; explain why GPU sharing is currently unnecessary.', 'Assigned sharing lab if required; no MPS/MIG product demonstration needed now.', 'encoder', 'scorer')
f('07.03', 'Allowance, lease and publication-deadline regression checks.', 'Concurrent buyer admission, fairness and end-to-end deadline results.', 'tests', 'flow', 'rerank')
f('07.04', 'Interruption/deadline guards and retained known/uncertain usage.', 'Target-host recovery rehearsal; do not claim synchronous inference can always be cancelled.', 'flow', 'rerank', 'recovery')
f('07.05', 'Current deployment showing no multi-device placement job; explain the exclusion.', 'Assigned placement lab if required; gang-scheduling evidence only if cluster scope changes.', 'deploy', 'provider')

# Week 8 · Most direct links to the current local implementation.
f('08.01', 'Real IFM acceptance and pinned local retrieval artifacts.', 'Managed-endpoint/GPU feasibility only if selected; current API success does not validate that candidate.', 'activation', 'v2', 'provider')
f('08.02', 'Recorded app/auth health checks and completed model calls.', 'Model startup/readiness/draining evidence for the chosen target deployment.', 'public_checks', 'provider')
f('08.03', 'Local model reuse settings and actual external-call durations.', 'Repeatable service warm/idle timings; GPU cold-start/billing measurements only if provisioned.', 'encoder', 'scorer', 'public')
f('08.04', 'Versioned activation, artifacts and local recovery controls.', 'Measured candidate release comparison and target rollout/rollback rehearsal.', 'v2', 'study', 'recovery')
f('08.05', 'One LLM plus separate retrieval models; explain why this is not an LLM cascade.', 'One-model quality/time/full-cost baseline before considering routing.', 'model', 'encoder', 'scorer')
f('08.06', 'Cache/access guards plus offline proof that valid-page recovery preserves supersession.', 'Fresh public checkpoint after repair; semantic answer caching is outside the current recommendation.', 'vectors', 'repairs')
f('08.07', 'Private/public hybrid-TinyBERT receipts and the offline neural smoke audit.', 'Independently labelled relevance comparison with timings/full costs; execution alone proves no quality gain.', 'v2', 'public', 'repairs', 'benchmark')
f('08.08', 'Saved usage and the prepared four-variant ACC protocol.', 'The 240-run study with scored quality, deadlines and full costs; no ACC win established.', 'public', 'study')
f('08.09', 'Two public ranking checkpoints, one IFM synthesis and completed offline report repairs.', 'Fresh complete public review/handover, then burst-load results; no fleet-capacity claim.', 'public', 'repairs', 'provider')
f('08.10', 'Baseline artifacts and the explicit later-capstone adaptation boundary.', 'No LoRA evidence required now; quality baseline first, training only if later approved.', 'encoder', 'scorer', 'study')
f('08.11', 'Separate CPU retrieval components and external LLM route.', 'No dynamic multiplexing evidence needed now; revisit only if several served LLMs are justified.', 'encoder', 'scorer', 'provider')
f('08.12', 'Finite worker/call allowances; explain that they are not endpoint scale-to-zero.', 'Pause/resume, restart latency and idle-cost evidence only if a managed endpoint is provisioned.', 'worker', 'flow', 'recovery')
f('08.13', 'The public trial that exhausted its HTTP allowance after 244.7 seconds.', 'Actual model/service load and headroom results; HTTP quota exhaustion is not LLM capacity.', 'public', 'provider')

# Week 9 · Explain decisions to retain a simpler service.
f('09.01', 'Configured Model Service/IFM path and its real execution receipts.', 'Quality/time/cost evidence of a model gap before proposing a classifier or router.', 'model', 'activation')
f('09.02', 'Evidence-ranking implementation; distinguish it from inference-worker selection.', 'No KV-aware worker-routing result needed with one external model route.', 'retrieval', 'provider')
f('09.03', 'Finite research stages, deadlines and saved worker boundaries.', 'Demand/hosting economics first; proactive pool-scaling evidence only if that scope is adopted.', 'flow', 'worker')
f('09.04', 'Audited activation controls and their regression checks.', 'Target change/restore rehearsal; no autonomous infrastructure-agent claim.', 'gate_tests', 'v2', 'recovery')

# Week 10 · Reliability needs measured service evidence.
f('10.01', 'Public duration/failure/allowance receipt as input to an SLI report.', 'A defined observation window, useful-outcome SLOs and measured breaches/error budget.', 'public', 'study')
f('10.02', 'Timeout/fallback tests and offline safe-redirect repair checks.', 'Fresh acquisition yield, overload/degradation results and target recovery; no new live run yet.', 'repairs', 'tests', 'rerank')
f('10.03', 'Local Compose/deployment recipe as the current reproducible setup.', 'Reviewed Terraform plan/apply/state evidence only if target provisioning needs Terraform.', 'deploy', 'recovery')
f('10.04', 'The chosen deployment approach and explanation for excluding a second IaC stack.', 'No Pulumi evidence required if another reproducible approach is selected.', 'deploy', 'recovery')
f('10.05', 'Native version/recovery guards and existing recovery instructions.', 'Target drift/restore rehearsal showing authority and accumulated usage survive correctly.', 'flow', 'recovery')

# Week 11 · Price the whole outcome, not just successful calls.
f('11.01', 'Actual unit/attempt ledger and the owner-confirmed zero-price API quota.', 'CPU, storage and operating costs; reconcile failed/uncertain work as well as successes.', 'activation', 'public')
f('11.02', 'Actual API demand and local CPU execution receipts.', 'Measured deployment cost; API/GPU break-even only if GPU hosting is considered.', 'public', 'provider')
f('11.03', 'Per-attempt model/retrieval accounting and the prepared scoring protocol.', 'Full cost per correct, on-time five-agent package, including retries and incomplete cases.', 'model', 'public', 'study')
f('11.04', 'Active ranking timings and existing offline comparison tooling.', 'Independent labels and full-cost comparison; no evidence yet that ranking improves sourcing outcomes.', 'public', 'benchmark', 'repairs')
f('11.05', 'Finite model/HTTP/scorer limits and the real quota-stop receipt.', 'Forecast and reconcile infrastructure expenses outside call allowances; no cloud-bill cap established.', 'flow', 'public')

# Week 12 · Demonstrate coordination and authority separately from ranking.
f('12.01', 'Five-role architecture sharing one durable sourcing case.', 'No extra product personas required; explain how course infrastructure roles differ.', 'architecture', 'model')
f('12.02', 'Version/lease guards and offline freshness/supersession repair regressions.', 'Scored stale-state/multi-agent outcomes in the approved comparison.', 'tests', 'repairs', 'study')
f('12.03', 'Deterministic qualification gates; offline separate-row and third-party-label proof.', 'Current company/condition evidence, final review and selected handover; leads are not qualified suppliers.', 'repairs', 'report', 'architecture')
f('12.04', 'Earlier gated handover receipt and existing buyer controls.', 'Complete current public handover and full five-agent validation; live mail still has separate gates.', 'activation', 'public')

# Week 13 · State exactly what research, privacy and autonomy evidence establish.
f('13.01', 'One-Start workflow plus earlier bounded review/handover execution.', 'Complete current public review/handover and a full five-agent outcome.', 'flow', 'activation', 'public')
f('13.02', 'Source opt-out/private-local checks and completed offline third-party-label regressions.', 'Broader adversarial tool/output acceptance and target deployment verification.', 'privacy', 'tests', 'repairs')
f('13.03', 'Offline replay: three valid pages recovered; superseded evidence stays excluded; leads remain distinct.', 'Fresh current checkpoint, company evidence and final review; no improved live coverage proven.', 'repairs', 'report')
f('13.04', 'Private-only acceptance and public synthesis receipt with zero private sources disclosed.', 'Provider terms/retention and target operating acceptance beyond this local disclosure test.', 'v2', 'public', 'privacy')
f('13.05', 'Existing regression tools, real trial receipts and offline repair audit.', 'Independent relevance/quality labels, the main ACC study and target operational acceptance.', 'repairs', 'benchmark', 'study')

# Week 14 · Public outline only; do not invent the locked rubric.
f('14.01', 'Real private/public trial receipts and offline fixes, with the Partial result visible.', 'Agreed normal/peak/failure five-agent demo; confirm details because the full lesson remains locked.', 'v2', 'public', 'repairs')
f('14.02', 'Code, manifests, trial/repair receipts and an honest list of limitations.', 'One reproduction package with independent quality, full costs and target recovery results.', 'v2', 'repairs', 'study', 'recovery')
