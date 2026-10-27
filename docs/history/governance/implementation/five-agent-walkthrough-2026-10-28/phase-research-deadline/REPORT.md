# Goal-first research deadline · executed and self-audited

Read-only native inspection found the synthetic Research intake's original two-minute deadline expired while its saved active balance still held 120 seconds. Existing Prepare replaced the deadline with now plus that stale balance, so another message could reopen a goal-first window without an explicit time increase.

## Correction

For goal-first cases only, Prepare now clips saved remaining time against the original absolute deadline and preserves that deadline exactly. An expired explicit buyer message remains saved, but native readiness blocks before any model/tool/action reservation. No request, usage or financial allowance is reset. Ordinary legacy conversation renewal is preserved.

The existing explicit Increase path is preserved narrowly. Goal-first Increase first clips elapsed old balance, then adds only the approved additional minutes. For an unexpired window it extends the original deadline by that exact interval; after expiry it grants only those new minutes from the reviewed action's current time. Increasing requests without added minutes cannot reopen time. Inactive status remains inactive, and another explicit Prepare/continuation is still required. It does not retry or execute a pending request merely because more time was saved.

## Self-audit

Only market_research.py's Prepare and explicit Increase time handling changed. Source/data permission, case/input/control versions, original request/usage ledgers, native limits, provider timeout/output ceilings, shared admission and late-publication controls remain in their existing owners. No Start/search, authority, source scope, model wire, automatic retry or broad configuration change was added. Exact predecessors/new-test absence, final hashes and the isolated diff are retained here.

**59 focused tests passed** in 31.48 seconds, including 6 new deadline regressions plus the 13 intake cases and existing goal workflow/research conversation/loop tests. They verify no expired-window model/spend, byte-exact original deadline, clipped unexpired balance, unchanged legacy renewal, exact explicit added time, unchanged old model/accounting rows and request-only increase remaining time-blocked. Only the pre-existing Starlette/httpx deprecation warning remains.

All mutations were confined to isolated test stores using fake providers under the network guard. No native case, permission, allowance, runtime or receipt was changed by this phase, and no actual model/network call, restart, live collection, supplier message, purchase, sharing or deployment occurred. Root owns current-guide synchronization, full checks, controlled local activation and final walkthrough custody. These are software checks, not independent quality evidence.
