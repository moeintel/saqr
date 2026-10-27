# Phase 2 · strict passive research proof

Authorized by the user’s autonomous core refactor and phase audit instruction. Root delegated this exact correction after read-only audit.

Before: passive readiness blocks expired research/accounting only when a snapshot flag is literally false; omitted or null proof can appear eligible. The native GoalRunner currently supplies booleans, so this finding does not establish a bypass of its downstream native guards.

After: lookup/explore require explicit true original-window proof; lookup/explore/save-candidates require explicit true accounting proof. Missing, null and false proof fail closed. Completed reviewed candidate handoff keeps its existing semantics: an expired exploration window alone does not block save-candidates.

Required sources: backend/src/saqr/workflows/action_readiness.py and tests/integration/test_action_readiness.py. Exact predecessors are preserved in before/. New tests exercise missing/null/false/true states and retain passive no-mutation behavior. GoalRunner snapshot already returns both flags as native booleans; no caller, schema, workflow, role, allowance, permission, deadline, native case, model use, restart, live action or proposal changes are included. Root coordinates current-document synchronization and final full-suite/runtime verification.

## Phase 2B · legacy advisory publication fence

Root approved this reproduced successor within the user's autonomous core refactor. Before: a valid legacy chat reply writes success directly after model accounting; a stop, revoked actor grant or revoked/changed provider-data permission after Model Service's guard can race final publication. Goal-first already has a transactional publication fence. A temporary synthetic reproduction returned a succeeded, published late reply after Stop.

After: keep ordinary legacy stale-context advisory history, but final legacy success publication transactionally rechecks current native actor operating access, stopped state and live provider-data permission. A valid completed model request retains its actual succeeded outcome, receipt and usage when application publication is withheld. The chat error states completion/withholding and no retry; no provider failure or permission is invented.

Additional required sources: backend/src/saqr/workflows/agent_conversation.py (exact predecessor retained) and new tests/integration/test_conversation_publication.py (absent before). Focused synthetic provider tests cover final stop, actor revocation, exact approval revocation/data change, saved original accounting and ordinary stale-context retention. No native data/model/network/live action, schema, allowance, retry, recovery or operational change is included.
