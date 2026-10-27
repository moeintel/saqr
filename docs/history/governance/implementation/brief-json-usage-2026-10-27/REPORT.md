# Brief replies and usage — completed 27 October 2026

The new Brief path passed the authored end-to-end walkthrough: first chat message, saved case, AI preparation, exact buyer confirmation, an actual summary and an actual two-bullet reply, all in one chat. **Every one of the five trial requests has reported input/output usage**, including two rejected candidate attempts. The last three results passed the complete schema/native checks. Older unreported usage remains unknown; it was not reconstructed or cleared.

## 1. Final change

The old Brief wire expected a large JSON document from otherwise free-form output and did not request a streamed usage event. The first repair candidate enabled JSON syntax mode and usage. Usage arrived, but the candidate reached its unchanged output limit without an accepted answer. That mode is not the current Brief wire.

The final IFM preparation version is `goal-first-brief-v4`; advisory is `goal-first-brief-conversation-v3`, including its exact `-title-v1` variant. A small provider-local module, `brief_records.py`, declares one complete JSON object per fact, question, reply, proposal-presence or requested title, then exactly one end record. Each record must validate before the provider assembles the unchanged canonical object and validates its entire original schema. Native identity, provenance, source rights, buyer confirmation and late state checks remain authoritative. Duplicate, unknown, missing, partial, out-of-order or malformed records are rejected. No answer is repaired, inferred from reasoning or partially imported.

The adapter also supports the exact post-think records wrapper already declared for Research, solely after an explicit closing boundary. Offline regression verifies those exact bytes. The earlier failed records answer was not retained, so its precise framing remains unknown. The later successful captured final begins with a newline and a fact record; it does **not** prove that the earlier failure was caused by that wrapper. Provider-wide reliability is not established by this trial.

New versions explicitly request `stream_options.include_usage: true`. The existing bounded stream reader preserves the final usage-only event, and accounting captures it before answer parsing/validation. A malformed answer can therefore retain reported usage. Missing or interrupted totals still remain unknown. Older Brief versions, Research records, other-role/provider wires, the shared Model Service, 120-second deadline and 4096-token ceiling remain unchanged. No hidden retry, fallback provider, larger allowance or price substitution was introduced.

Two browser-discovered presentation defects were also fixed: a second work operation no longer tries to expand an absent trail element, and a fresh permission-review blocker cannot hide the previous failed-preparation notice. Both have focused regressions. The shared agent layout, one chat composer, inline choices and grouped case/source controls remain.

## 2. Actual fresh case

PR-036 (`case_4753337447914c22`) began with an authored breakfast-catering request for 30 people in Abu Dhabi. Vegetarian options and on-site service were explicit supplier requirements; budget/date were undecided; brief preparation only, no supplier contact or purchase. Its immediate creation snapshot contained **zero model calls, preparations and provider-data approvals**.

A presentation error occurred before the first approval/prepare operation; native zero counts proved it unsent. After the guard fix, the same saved case continued. The separately recorded ceiling was six actual model requests across at most two synthetic cases. Only one case and five requests were used; one slot remains unused and grants no future execution.

| Attempt | Actual result | Input / output tokens | Provider latency |
|---|---|---:|---:|
| Preparation v3, JSON-mode candidate | Output limit, withheld | 1,662 / 4,096 | 50.196 s |
| Preparation v4, initial records attempt | Invalid JSON, withheld | 1,663 / 3,087 | 33.956 s |
| Preparation v4 successor | Full schema and native application passed | 1,663 / 3,367 | 33.359 s |
| Advisory v3, summary | Actual reply saved, no patch | 3,435 / 522 | 6.156 s |
| Advisory v3, two bullets | Actual reply saved, no patch | 3,578 / 731 | 2.240 s |

The accepted preparation kept exact source passages, proposed the two stated supplier requirements and left budget/date unknown. The buyer-style UI review explicitly confirmed vegetarian options and on-site service as **requirements v2**. No manual fact repair was required. The actual summary separated supplier requirements from buyer context and open decisions. The final request repeated the compact-list pattern that had failed in the previous trial; it returned two semantic list items: breakfast-catering budget and event date.

Final saved state is **working v6 / requirements v2**, active, inputs ready, three preparation records and two advisory conversation records. There are zero suppliers, quotations, documents and evidence records. Reload preserved the request, confirmed requirements, summary and two-bullet reply. Source inspection showed the exact original request inside the same inline region. No launch/source dialog or additional browser window was required; geometry checks found one composer, zero open dialogs and no horizontal overflow.

The two failed attempts remain failed with their original receipts and quantities. The first provider response reported zero reasoning tokens despite a reasoning channel being present; the existing anomaly flag remains. Reasoning breakdowns are not independently verified or rewritten.

## 3. Usage, accounting and local operation

Usage Analyst, filtered to this case, displays **5 reported calls, 0 incomplete usage calls**, including both failures. Exact totals are **12,001 input + 11,803 output = 23,804 provider-reported tokens**. No model request is made by viewing/filtering that ledger. These are observed provider quantities, not independently measured tokenization or billing. Configured local AED rates were left unchanged; they do not establish actual provider charges.

Three controlled local reloads activated the candidate, records successor and exact-frame support. Each used current native no-active/uncertain/writer-lease checks, a Release Owner drain, true previous-owner exit, a restricted consistent SQLite/runtime backup and source-pinned service startup before CAS resume. No migration or active configuration change ran. Final dispatch is accepting at **runtime version 92**, policy 1, active configuration **12** unchanged. All **160 runtime source pins** match. API, Research and Retrieval services are alive; collection and case-delivery workers remain stopped.

The audit verifies:

- All **241 prior budget rows, 35 prior case rows and nine prior working-brief rows** remain exact.
- Of 208 prior model rows, 206 remain exact. Two have only the existing true-owner-exit transition in status/error/interrupted timestamp. Their original quantities, receipt hashes and charges are unchanged. No financial reconciliation is implied.
- All **169 available original receipt files** in the coordinated predecessor snapshot remain byte-for-byte exact. Earlier unknown usage, including the previous chair-case attempts, remains unknown with its reservations preserved.
- There are zero active/uncertain runtime operations. A finite current-state check remains queued for this Brief-only case while the case worker stays stopped; this is separate from an active AI request. Research scope/operating authority remain unset.

A restricted temporary observer returned all transport bytes unchanged and was allowed to retain only verified completed final answers for the exact authored PR-036 context, never a reasoning trace, key or another case. It retained one completed preparation final privately; advisory context did not match its narrow capture shape. The observer is **disabled**. Private databases, receipts, runtime directories and `.env` backups remain outside the repository.

Live web collection, mailbox/supplier sends, public acquisition, automatic discovery, purchases, private external sharing and deployment remain disabled/excluded. No provider support contact, account/credential change, new role, broader permission, allowance reset or Git publication occurred.

## 4. Verification and scope

The latest explicit autonomous user request and standing approval cover the bounded before/after and necessary successors in [SCOPE.md](SCOPE.md). Source predecessors and the unsuccessful JSON-mode candidate are preserved separately. Current architecture, runbook, implementation status and shared About/Settings/AI Project guide are synchronized. Locked Master, brand/style references, course-map sources and exports remain exact; no PDF was generated.

Final verification:

1. **2,095 backend tests passed**, three existing warnings, using `cd backend && uv run pytest` over the final source/build. An interrupted preliminary run stopped at 34%. A later preliminary run stopped after a source change and exposed a stale built guide; rebuilding before the final suite resolved it. Neither incomplete run is counted as passed.
2. **777 frontend tests, syntax checks and asset build passed.** The current built guide matches its source.
3. **23 documentation tests passed**, one existing dependency warning; `git diff --check` passed.
4. Strict record tests cover complete canonical assembly, native source/fact identities, optional full proposals, the title variant, duplicate/missing/unknown/malformed records, exact framing, usage preservation before rejection, one transport only and proven-unsent preflight. Browser regressions cover the empty second-operation trail and visible failure notice.
5. Native ledger/persistence/provenance checks, predecessor hashes and **nine protected authority hashes** passed. [Sanitized native audit](NATIVE-AUDIT.json), [verification record](VERIFICATION.json), [bounded final diff](APPROVED-SCOPE.diff), [source hashes](SOURCE-SHA256.json).

## 5. Remaining limits

The requested software repair and fresh functional walkthrough are complete. A language model can still produce an invalid or unsupported response; the complete-response/native checks must continue rejecting it. The two observed candidate failures remain evidence against claiming provider-wide reliability or independent extraction quality.

Historical missing token totals cannot be invented from later requests, elapsed time or dashboard aggregates. Exact later provider evidence would be required for retrospective reconciliation; no original unknown receipt was rewritten here. Live sourcing permissions, independent research-quality evidence and wider deployment remain separate work.

Primary references used for the request contract: [IFM documentation](https://docs.ifm.ai/llms-full.txt), including structured output/streaming/reasoning, and the [official OpenAI-compatible streaming usage option](https://raw.githubusercontent.com/openai/openai-python/main/src/openai/types/chat/chat_completion_stream_options_param.py). The actual provider results above determine this instance's status; documentation alone did not establish the failed JSON-mode candidate's suitability.
