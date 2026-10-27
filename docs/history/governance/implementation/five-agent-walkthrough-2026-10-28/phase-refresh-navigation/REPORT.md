# Goal-first refresh retains the specialist canvas

The native walkthrough observed a saved goal-first case returning to the standalone desk presentation after a manual brief save. Source review found a compatibility inconsistency: `openCase` normalizes a goal-first `desk` route to `agent-brief`, while `refreshCurrent` previously preserved `desk` and wrote it back to the URL. The initial writer of that stale compatibility state was not independently observed in this source audit.

The one-line refresh correction now applies the existing invariant before rendering: goal-first `desk` outside portfolio context becomes `agent-brief`, remounted through the existing `showPage('case')` path. Same case ID, records and reading-state restoration remain intact. All explicitly selected specialist tabs, legacy desks and portfolio context retain their behavior. Late refreshes still cannot replace another selected case.

[SCOPE.md](SCOPE.md), [exact predecessor hash](BEFORE-SHA256.json), [isolated diff](CHANGE.patch) and [after hashes](SOURCE-SHA256.json) retain the bounded correction. The new actual-refresh test reproduced the inconsistency before the source fix: one failure, two passes. After the fix, **52 focused refresh/navigation/Brief tests passed**, zero failures, plus syntax checking. [CHECKS.json](CHECKS.json) records that evidence.

No AI setup/limits, native API payload, access, allowance, provenance, history or live-action behavior changed. No browser/native/model action occurred in this source phase. Root owns the actual post-save/reload Codex verification and final complete checks/build.
