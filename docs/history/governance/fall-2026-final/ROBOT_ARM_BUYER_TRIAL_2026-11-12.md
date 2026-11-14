# Saqr robot-arm buyer trial

12 November 2026 · Fictional University of Dubai procurement exercise

**The buyer reached a current, source-backed decision package. The AI path did not finish the case.** Saqr recommended fictional supplier Falcon Lab Robotics at AED 146,475.00 after a buyer reviewed three constructed replies and confirmed seven mandatory requirements. The buyer retained approval and purchasing authority. Treat the test as evidence for the software behavior in this scenario. The proposal’s initial research study still concerns Abu Dhabi event photography. [Fall 2026 Final Proposal, §3.3](../../../reference/fall-2026/saqr-fall-2026-final.pdf#page=5) · [Architecture annex](../../../reference/fall-2026/saqr-fall-2026-final.pdf#page=13)

## Buyer request and outcome

Source two fictional **R6 Scholar** research robot arms for the University of Dubai lab. Commission them in Abu Dhabi within 42 days. Each arm needs at least 5 kg payload, 900 mm reach, ROS 2 Jazzy support and a 24-month warranty. The AED 160,000 cap includes freight, installation, training and VAT. The case required two qualified suppliers and two comparable offers.

| Fictional supplier | All-in quote | Commissioning | Case outcome |
| --- | ---: | ---: | --- |
| Falcon Lab Robotics | AED 146,475.00 | 39 days | Recommended. All seven mandatory gates passed. AED 13,525.00 below the cap. |
| Cedar Automation Lab | AED 151,725.00 | 32 days | Eligible. Seven days sooner at AED 5,250.00 more. |
| Mica Robotics Workshop | AED 112,350.00 | 21 days | Excluded. Its 3 kg payload and 680 mm reach failed the mandatory limits. |

The first offer left the decision incomplete. The second made it decision-ready. The cheaper noncompliant quote stayed visible without taking the recommendation. Confirming the budget as an explicit mandatory rule made the previous package stale. The package stayed incomplete until the buyer rechecked the original quotes and bound their facts to the new requirement version. The same case reloaded with the current recommendation, three reviewed inbound replies and zero outbox entries. As the simulated buyer, I would select Falcon at that price if a three-day delivery margin is acceptable. Cedar is the fallback when the extra schedule margin is worth the premium. The app stops at the recommendation and buyer review.

## What the buyer experienced

| Part of the proposal | Observed behavior | Buyer assessment |
| --- | --- | --- |
| Brief and limited authority | The browser saved the free-text goal on one case. The buyer set separate operating allowance, permitted actions and two-offer targets. Two setup attempts were retained, including a 120-second Mistral preparation timeout after correcting the local URL. Neither applied an AI proposal. The completed run used buyer-confirmed facts with exact goal excerpts. | Saving the request early worked. A first-time buyer had to find working limits inside Case details before the approval form appeared. The generated title cut off mid-sentence. The lab delivery area was present in the brief and Research scope while Commercial still said “Area not confirmed.” |
| Research and retrieval | Native SQLite FTS5/BM25 retrieved four original passages and recorded the index checkpoint before model planning. The broad query ranked an unrelated mobile robot vendor first, even though its passage explicitly said it did not offer articulated arms. A separate exact `R6 Scholar` query removed that vendor and returned the two viable leads plus the underspecified Mini. | The original passages were inspectable and clearly distinguished from qualification. Broad search order was unreliable. The first saved-source attempt also hit a data-class mismatch in the sandbox setup, and the UI gave a generic connection message. Matching the fictional case and corpus data classes allowed retrieval. |
| Research AI and accounting | The native Llama 3.2 model request reached its 30-second deadline while processing the prompt. Research retained the passages and blocked publication. An attempted RFQ draft then stopped at the uncertain-charge guard before dispatch. Short, separate CPU diagnostics on the same four passages returned JSON. Llama selected no leads. Mistral selected one viable vendor and the underspecified Mini, and its reasoning disagreed with its IDs. | The guard prevented unsupported findings from being promoted. The diagnostics showed that a syntactically valid answer still missed the buyer’s task. The recorded usage estimate and the unknown provider outcome need a clearer explanation for a buyer. No successful native AI Brief, Research review or RFQ generation was demonstrated. |
| Qualification and simulated engagement | The case started with missing proof. Three constructed inbound events went to buyer review before quotes were recorded. Qualification required current source-bound values and preserved the failed payload and reach checks. | Strong safeguards. Turning supplier statements into usable gate facts still required explicit review. The native CPU RFQ was blocked, so the authored replies exercised inbound correspondence and review. |
| Comparison, evidence and decision | Saqr computed quantity, freight, installation/training and VAT from retained line evidence. It kept exact excerpts, the decision history and the updated cap. The browser showed the recommendation, alternatives and buyer authority. | This was the strongest part of the journey. Before the fix, Commercial showed zero offer reviews even with three recorded quotes and a saved decision. The distinction between a reviewed analysis and a recorded offer needs to stay visible. |

## Repairs verified

1. **Unblock Brief navigation.** The blocked state now offers **Review working limits** when the case allowance is low and **Shape it myself** when preparation is blocked. The shortcut opened the existing form in the browser, and the saved limits exposed the native data approval step.
2. **Name the model failure accurately.** Research timeout copy now says **the model request**. The older recorded timeout keeps the wording originally shown in the trial.
3. **Make existing commercial results discoverable.** Commercial now counts recorded offers when no standalone offer analyses exist and links to **Review saved comparison**. The browser showed the new action and opened this case’s Decision tab with the verified totals.

The fixes are on `codex/saqr-robot-buyer-trial`. All 1,133 web tests and 115 focused backend tests passed on this branch. The backend checks exercised the source checks, native Lead delegation, simulated mail and quotation revisions with authored fixtures. The earlier pinned container and its PDF verification have their own record. [Trial evidence](ROBOT_ARM_TRIAL_VERIFICATION.json) · [Release pin and PDF verification](DEPLOYMENT_PIN_2026-11-12.json)

## What still needs work

1. **Make native AI usable before relying on it.** Measure prompt construction, model prefill and generation separately. Give the buyer stage-specific feedback and a clear path from uncertain usage to inspection. Rerun this same scenario with a validated model and require actual acceptance of the brief, source review and draft. Keep the failed attempts as evidence.
2. **Improve relevance before increasing autonomy.** Make exact product queries easy to find and compare. Evaluate lexical, hybrid and reranking options on a fixed corpus with negated claims and mismatched product variants. Preserve the distinction between retrieval relevance, sourced claims and mandatory qualification.
3. **Reduce repeated buyer work.** Keep the confirmed delivery area consistent across views, preserve the distinction between operating allowance and purchase cap, and show which quote facts need re-review after a requirement change. The case had source-linked quotes and a final recommendation, but the buyer and harness did much of the work between those screens.

The browser exercised the buyer entry, working limits, AI consent, research evidence and decision screens. Native API actions supplied the constructed replies, confirmed requirements and completed the evidence review where the normal flow stopped. Automatic Lead coordination and document coverage have software fixture evidence. This buyer run did not establish live supplier negotiation, hybrid or reranked retrieval quality, automatic evidence review, independent study results or cross-case knowledge reuse. Deployment and GPU work were outside this trial.
