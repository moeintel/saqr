# Final Phase 2 boundary self-audit

No further source correction was required after independent review. A fresh focused native-contract run passed **53 tests in 5.44 seconds**, including readiness, all reported/unknown late-publication cases, ordinary legacy stale-context behavior, terminal Stop, current actor revocation and monotonic pause/resume. The only warning is the pre-existing Starlette/httpx deprecation.

## Publication transaction

Database.transaction (storage/database.py:66–75) acquires BEGIN IMMEDIATE. Legacy reply publication (workflows/agent_conversation.py:204–213) holds that writer lock while re-resolving the original actor’s current operating rights, case Stop and live provider-data permission, then saves success. Native permission/source/Stop mutations use database write transactions and therefore serialize before or after this publication transaction; they cannot commit between its successful checks and write. The API command path establishes ACTOR without an outer read snapshot, and converse captures it at entry (lines117–119) before any model work. Development-fixture identity fallback remains the existing actor_for rule, not an API-selectable privilege.

## Historical advice and exact accounting

Ordinary stale-context legacy advice remains saved and visibly stale; the existing concurrent context-change test passes. A current live provider permission still binds exact sources, so changed data is withheld under that separate privacy boundary. This preserves the intentional distinction between historical advice and permission to publish data-derived output.

ReplyWithheld arises only after a complete reply passes its contract/source-ID validation and its actual model outcome is recorded. The handler suppresses only the subsequent failed-outcome overwrite for that publication denial. It still saves the chat failure/error, with no reply and no retry. Synthetic tests compare all model and budget rows plus exact receipt hashes across final stop, actor/approval revocation and source change, for both reported token totals and unknown totals. Unknown usage retains its full charged/reserved allowance.

Goal-first retains its pre-existing stricter working-context/control/proposal fence and task-validation failure label when its application rejects output. That label difference does not discard observed usage/receipts, grant execution authority, create an allowance or trigger a retry. This bounded legacy fix does not alter goal-first recovery/application evidence. Generic provider/contract failures still use their existing failed-outcome path.

No full suite, native-instance write, actual model/network call, permission change, restart or live action ran in this audit. Isolated test databases and fake providers supplied all mutation scenarios. Root coordinates final full-suite/runtime verification and current-document synchronization.
