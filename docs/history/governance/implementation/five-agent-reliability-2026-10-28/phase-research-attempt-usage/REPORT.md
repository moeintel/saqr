# Latest Research attempt usage

Added one standalone existing-style caption labelled “Latest Research attempt” in the Research conversation. It is independent of positional chat messages, so a terminal failed request can show its known input/output even when no assistant turn was appended. The outer action's conservative estimated units and all native records remain untouched.

The caption uses only the latest model action. It requires nonempty current case/action identity, exact action.case_id == data.id, and action.model_call_id == result.model.attempt_id. Missing, withheld, malformed, cross-case or mismatched latest attribution hides the caption rather than borrowing earlier counts. Queued/running Research and active actions suppress historical terminal captions.

Shared exact token formatting preserves integer decimal-string DTOs, zero, partial and unknown components. Invalid quantities are unavailable; only strict native not_sent=true displays “No provider request.” Action identifiers are escaped, raw provider metadata is not displayed, and no model service is contacted. Existing chat-caption CSS is reused; no backend projection/query, transport, permission, spending, retry, allowance, view or control changed.

Verification: 18 new behavior tests; 72 focused tests and all 975 web tests passed; syntax/build passed, with exact research source/dist identity. Core separately repaired a concurrent historical test-predecessor mapping before the final full suite. Native browser verification remains with root.
