"""Reviewer choices for all 80 concepts; never personal decisions or approval.

The 18 class concepts form four shared comparisons. The remaining concepts
either retain/finish Saqr work or defer implementation, not course learning.
"""
LABELS = {'use': 'Use in Saqr', 'class': 'Try in class', 'later': 'Later'}
CHOICES = {}

def r(key, choice, reason):
    assert key not in CHOICES and choice in LABELS and reason
    CHOICES[key] = dict(choice=choice, label=LABELS[choice], reason=reason)

# Week 1
r('01.01', 'use', 'Complete the buyer journey using the saved case and controls already built.')
r('01.02', 'use', 'Apply context limits to real briefs and quotations; use existing models.')
r('01.03', 'use', 'Find the stage causing buyer delay before choosing an optimization.')
r('01.04', 'class', 'Test repeated instructions with caching off/on; retain current evidence and isolation.')
r('01.05', 'class', 'Use the planned two-GPU comparison to establish fit and useful capacity.')
r('01.06', 'use', 'Measure correct, timely case completion so speed alone cannot hide failure.')
r('01.07', 'use', 'Keep versioned records; add MLflow only when files become inadequate.')

# Week 2
r('02.01', 'class', 'Check realistic document lengths and concurrency before selecting the class model.')
r('02.02', 'class', 'Compare engine batching settings for completed work versus buyer waiting.')
r('02.03', 'class', 'Inspect and measure supported engine paging; do not build an allocator.')
r('02.04', 'class', 'Reuse the prefix-cache test with long quotes and changing supplier terms.')
r('02.05', 'use', 'Name who operates and recovers each application and model-serving component.')
r('02.06', 'later', 'The larger fleet stack adds operating work before Saqr has multiple serving pools.')
r('02.07', 'use', 'Join existing records so slow, failed and costly cases are explainable.')

# Week 3
r('03.01', 'class', 'Use one matched-task benchmark for the API and feasible class endpoint.')
r('03.02', 'class', 'Reuse the memory test to identify pressure, failed requests and repeated work.')
r('03.03', 'class', 'Test mixed short/long tasks so throughput gains do not hide longer waits.')
r('03.04', 'class', 'Reuse the shared cache-off/on comparison; measure benefit rather than assume it.')
r('03.05', 'use', 'Keep working ONNX scoring; defer main-model conversion until profiling justifies it.')
r('03.06', 'class', 'Use the shared load matrix to measure waits, errors and unfinished work.')

# Week 4
r('04.01', 'use', 'Keep case coordination separate from model hosting; Dynamo is not currently required.')
r('04.02', 'later', 'Start replica tests with simple routing; add cache-aware routing only for measured need.')
r('04.03', 'later', 'Separate prefill/decode pools add transfer work; first establish a simpler serving baseline.')
r('04.04', 'later', 'No selected class design yet requires cross-worker KV transfers or NIXL.')
r('04.05', 'later', 'Two class GPUs do not justify operating fleet placement and scaling controllers.')
r('04.06', 'use', 'Rehearse existing recovery before live use; preserve progress and uncertain charges.')

# Week 5
r('05.01', 'class', 'Profile hardware/model fit first so the remaining experiments are feasible.')
r('05.02', 'class', 'Test two independent copies only if the model fits each GPU.')
r('05.03', 'later', 'Add a pipeline split only when a justified model cannot use the simpler setup.')
r('05.04', 'class', 'Choose one engine-policy comparison with Manzoor; keep other factors fixed.')
r('05.05', 'use', 'Keep queues; add priority only if measured waiting shows a fairness problem.')
r('05.06', 'later', 'A feedback controller adds tuning risk before fixed batching policies are evaluated.')

# Week 6
r('06.01', 'later', 'Pipeline-idle analysis is unnecessary until pipeline serving is actually selected.')
r('06.02', 'class', 'Test a supported split only for a genuine model-fit or memory question.')
r('06.03', 'later', 'Understand MoE now; defer expert distribution until the chosen setup requires it.')
r('06.04', 'later', 'Combined parallel methods add complexity without a demonstrated model or demand requirement.')
r('06.05', 'use', 'Keep profiling and quality checks; change precision only for measured benefit.')

# Week 7
r('07.01', 'use', 'Keep case queues distinct from model queues and make waiting visible.')
r('07.02', 'later', 'GPU sharing adds interference/isolation work before a shared-accelerator need is established.')
r('07.03', 'use', 'Complete fair buyer admission before several buyers share the service.')
r('07.04', 'use', 'Keep cancellation/accounting; expose in-flight work and reconcile before any retry.')
r('07.05', 'later', 'Simple device allocation is enough until real competing multi-GPU jobs require placement.')

# Week 8
r('08.01', 'use', 'Use class evidence to choose hosting; keep production ownership and costs explicit.')
r('08.02', 'use', 'Add target readiness and shutdown checks so deployment preserves ongoing cases.')
r('08.03', 'class', 'Measure cold/warm waits in the shared benchmark before paying for idle capacity.')
r('08.04', 'use', 'Finish a simple release/rollback path before exposing buyers to updates.')
r('08.05', 'later', 'First establish single-model quality and costs; extra models add routing and fallback work.')
r('08.06', 'use', 'Keep guarded evidence caches; defer semantic answers unless low-risk reuse proves useful.')
r('08.07', 'use', 'Keep working retrieval; independent labels and comparisons should guide further tuning.')
r('08.08', 'use', 'Join quality, waiting and full cost; execute the planned study when ready.')
r('08.09', 'use', 'Keep report-review repairs; verify failures and bursts before a shared pilot.')
r('08.10', 'later', 'Keep LoRA for later capstone work after evidence/prompt improvements leave persistent errors.')
r('08.11', 'later', 'Dynamic model loading is premature while one runtime generation model remains the baseline.')
r('08.12', 'later', 'Select the host first; pausing is useful only when billing and waiting justify it.')
r('08.13', 'use', 'Set buyer-concurrency limits from useful completion, with headroom for failures.')

# Week 9
r('09.01', 'later', 'First measure the single-model baseline; a router adds models, errors and upkeep.')
r('09.02', 'later', 'Reuse simple replica routing first; defer Dynamo/KV-aware selection until queues justify it.')
r('09.03', 'later', 'Proactive scaling needs recurring demand evidence and startup costs that are not yet measured.')
r('09.04', 'use', 'Finish reviewed deployment/recovery scripts; an autonomous infrastructure agent can wait.')

# Week 10
r('10.01', 'use', 'Set internal pilot targets now; promise contractual service levels only with evidence.')
r('10.02', 'use', 'Keep bounded failure controls; add breakers only where rehearsals expose a gap.')
r('10.03', 'use', 'Keep one reproducible deployment path; adopt Terraform only if the target needs it.')
r('10.04', 'later', 'Choose one deployment approach; a second infrastructure tool is not a current product need.')
r('10.05', 'use', 'Rehearse target recovery without reviving revoked permissions or losing later usage.')

# Week 11
r('11.01', 'use', 'Complete case accounting; free API quota does not establish paid operating costs.')
r('11.02', 'class', 'Use class measurements to compare realistic API/GPU costs and demand assumptions.')
r('11.03', 'use', 'Measure repeated prompts and loops before reducing calls or context.')
r('11.04', 'class', 'Compare one change at a time in the shared benchmark, including quality regressions.')
r('11.05', 'use', 'Keep deterministic caps; complete forecasts and alerts without adding a cost agent.')

# Week 12
r('12.01', 'use', 'Assign operating duties to people and controls while retaining five sourcing roles.')
r('12.02', 'use', 'Keep stale-state guards and verify changed briefs/quotes stop outdated decisions.')
r('12.03', 'use', 'Keep qualification and arithmetic ahead of price ranking; expose missing evidence.')
r('12.04', 'use', 'Finish routine exchanges within limits and buyer approval for material changes and outcomes.')

# Week 13
r('13.01', 'use', 'Complete handoffs and Outlook exchanges so buyers can delegate the whole sourcing case.')
r('13.02', 'use', 'Retain native permissions and private-local processing; test target integration boundaries.')
r('13.03', 'use', 'Keep implemented full-report review; verify it on a fresh authorized case.')
r('13.04', 'use', 'Finish buyer takeover, exceptions and approved award/rejection controls before live communication.')
r('13.05', 'use', 'Evaluate complete outcomes and buyer work before claiming product improvement.')

# Week 14
r('14.01', 'use', 'Demonstrate normal, busy and failed cases; label simulated communication honestly.')
r('14.02', 'use', 'Keep a concise claim/decision record linking selected work to evidence and limitations.')
