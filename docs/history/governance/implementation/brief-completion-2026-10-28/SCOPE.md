# Billing-completion separation: authorized bounded change

Before: any supported billing evidence in the same case can settle an uncertain/overrun budget. The control does not distinguish completion-only evidence or check structured amount/reservation/attempt claims. In particular, capacity-only disconnect evidence explicitly recording no invoice could be reused as financial proof.

After: preserve the existing explicit buyer-reviewed scalar invoice and aggregate legacy-total flows. For structured billing values, require a matching final actual_aed amount and AED/case identity; reject no-invoice or completion-only values. A reservation reconciliation must name its exact budget_reservation_id, with any model_call_id or operation_key matching native records. A structured legacy reconciliation must declare legacy_case_total and cannot reuse a per-attempt/reservation value. Run these checks inside the existing transaction before any budget/history write. Amount settlement never changes original model usage or receipt fields.

The concrete intended source diff is PROPOSED.patch. Existing source is preserved byte-for-byte in before/backend/src/saqr/controls/budget.py. Add one focused fixture test module covering rejection/preservation and valid invoice/aggregate cases. Existing scalar invoice, owner/CSRF and budget tests remain unchanged and will be rerun.

Affected representations: controls/budget.py; focused integration tests; this separate review/evidence note and phase proof. Current global guides/status remain owned by the root agent for later synchronization. No UI, schema, migration, provider request, native write, actual financial reconciliation, original evidence/receipt, allowance or live-action change occurs during implementation. Previous task artifacts remain exact.

Standing human authorization is the current autonomous fix-all request; root delegated this exact guard after read-only review. No new permission or runtime authority is inferred from software tests.

Root review refined the retained scalar path before final freeze: only explicit finite numeric/amount-string invoice values are accepted, including the existing optional AED prefix/suffix; they must equal the submitted amount. Null, booleans, arrays and non-amount prose cannot attest a bill. Strict structured invoice flags must be actual booleans. The initial fixture omitted an operating budget; its test edition is preserved under before/refinements, and its failed output remains separately hashed in the check record. Only the fixture setup changed to exercise the intended guard.
