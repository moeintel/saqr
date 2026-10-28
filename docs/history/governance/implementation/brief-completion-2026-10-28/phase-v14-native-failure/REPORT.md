# Actual v14 preparation failure

On 28 October 2026, fresh Brief preparation v14 failed after **56.617 seconds**. The provider returned HTTP 200 and `finish_reason=stop`; it did not return the required named function response accepted by the local preparation contract. Reported usage is **1,914 input + 5,140 output = 7,054 total units**. Reasoning usage was not separately reported. A completed HTTP response and reported tokens do not establish a successful proposal.

The preparation remains `fallback`, working version 2, with **zero AI-proposed facts or requirements applied** and no confirmed requirement version. The deterministic original-goal buyer fact is retained as a fallback; this is one saved fact, not a successful AI proposal. The native runtime operation is terminal `failed` with 7,054 actual units; no new unknown-usage row or uncertain operation was introduced. The model, budget, receipt and attempt history remain retained. This audit performs no retry or accounting change.

Read-only custody passed at runtime **222**, configuration **12**, schema **034**, with all **160** served source pins exact. All 46 original cases and 43 case-scoped table sets remain exact. The original 245 model rows, 278 budget rows, 207 receipt entries and 44 unknown-usage records are preserved; the post-v13-recovery 246 model rows, 279 budget rows, 208 receipts and all 45 unknowns also remain exact. Current totals are 48 cases, 247 model rows, 280 budgets and 209 receipts. The earlier v13 full 40,932-unit reservation and unknown usage were not changed.

All live actions remain disabled. No supplier or live business work occurred. No active/uncertain operation, queued operation, writer lease or queued/running research/index/embedding job remained at capture. The bounded task has used **two of four** actual model calls; at most two remain. This record grants no new call, retry or allowance.

This evidence establishes preservation and an actual failed attempt. It does not establish successful preparation, faster successful completion, requested reply formatting, independent quality or release readiness. Those outcomes remain pending the parent agent's next reviewed decision.
