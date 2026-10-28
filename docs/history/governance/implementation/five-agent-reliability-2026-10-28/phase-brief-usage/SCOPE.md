# Brief usage captions · bounded before/after

Root reproduced a failed Brief preparation whose native model attempt reports 1,508 input / 1,443 output tokens, while the Brief only says usage is retained. Generic specialist chat already renders exact token captions; Brief preparation projection and Brief chat do not share them.

Before: the existing latest-ten preparation projection exposes no linked attempt; Brief result notices and chat reply metadata omit counts. After: each retained preparation may expose one exact, case-scoped native attempt with a minimal safe attribution projection; Brief results, compact earlier-attempt lines and completed/failed replies reuse the existing token formatting and caption rendering. No new large panel, heading, action, window or expander.

Exact preparation mapping requires `case_id`, `scope_key=case_id`, `origin=case_assistance`, `operation_key=preparation.id`, `task=intake` and `agent=brief`. Exactly one match is required; missing or ambiguous attribution remains unavailable. Never choose the latest model call or infer zero. Only native `dispatch_state=not_sent` proves no provider request. Existing native decimal counts are projected with the existing `token_count_strings` helper; opaque buyer/source values are not traversed. No ledger/receipt/history row is written.

Concrete diff:

```diff
+ preparation.model = minimal safe exact native attempt projection, or null
+ export existing replyUsage and replyMetadata; allow a precise missing-attribution caption while actual unknown usage stays distinct
+ latest preparation metadata appears by its result; prior retained attempts get one compact status/time/count caption each
+ finished Brief chat turns reuse existing replyMetadata
```

Production scope: `backend/src/saqr/storage/goal_first.py`, `web/src/cases/brief-chat.js`, `web/src/agents/workspace.js`. New focused tests: `tests/integration/test_brief_preparation_usage.py` and `web/tests/brief-usage.test.js` (absent before this phase). Root owns source activation, full checks, native browser evidence and current explanatory synchronization. The workflow source, currently being repaired separately, is excluded.

Preserve the existing ten-record history bound, timestamp meanings, strict source/model validation, unknown/partial usage, native access, accounting/recovery, buyer authority and one-chat theme/layout. No model execution, native mutation, restart, provider request, automatic retry, limits/permissions change, live collection, supplier messages, purchases, private sharing, deployment, exports or locked sources.

The user's standing autonomous UI/accounting repair authorization and root's explicit bounded approval cover this successor. Software checks do not prove a successful native preparation or five-role flow.
