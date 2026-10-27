# Exact native advisory usage captions · executed 28 October 2026

The actual Codex browser check found a failed Qualification reply labelled Usage not reported even though native accounting retained 1,965 input / 976 output units. The API intentionally serves exact decimal strings; the caption had incorrectly tested only safe JavaScript numbers. This successor corrects the rendering contract rather than changing or reconstructing accounting.

The caption now reuses existing tokenDigits/formatTokens. Native decimal strings, including values beyond the safe-number range, retain every digit. Safe legacy numeric fixtures remain readable. Null/undefined stays not reported; reported zero stays zero; a partial report keeps its known component and identifies the unknown one. Malformed/unsafe components show unavailable without crashing or replacing known values with zero. Native not_sent===true remains the sole no-provider-request proof. No totals, usage, reservations, receipts, prices, native DTOs or history are rewritten.

**Self-audit:** workspace syntax and 45 related frontend checks passed. Six new tests use actual DTO-style strings 1965/976, beyond-safe decimal values, partial/null reports, zero, safe numeric compatibility, malformed components and strict unsent proof. Exact predecessor/hash, isolated diff and final hashes are retained. Prior numeric-only fixtures were not enough to establish native caption behavior; root owns the rebuilt asset and real browser confirmation.

No native call/write, provider/model action, automatic retry, backend/schema change, restart, permission/allowance change, collection, supplier message, purchase, sharing, deployment, export, commit or protected artifact change was performed by this agent.
