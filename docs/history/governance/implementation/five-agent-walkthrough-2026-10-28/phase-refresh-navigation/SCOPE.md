# Goal-first refresh keeps the specialist canvas

Root's native manual-edit walkthrough observed the same goal-first case returning to view=desk and a standalone header after Save to brief. Source inspection found openCase normalizes the legacy goal-first desk alias, but refreshCurrent does not. A stale desk value therefore survives save/refresh, renders standalone and is written to the URL. The initial writer of that stale value was not independently observed in the source audit.

Before: refresh accepts a goal-first desk compatibility state outside portfolio context and leaves it standalone. After: refresh applies the existing openCase invariant, normalizes that compatibility state to agent-brief and remounts through existing showPage before rendering and URL update. Selected specialist tabs, legacy cases, portfolio context, record identities and native commands remain unchanged. This is the smallest defensive route invariant consistent with the user's same-canvas requirement.

Owned change: refreshCurrent block in app.js and a new focused navigation test file. No AI setup/limits/backend/live-action change. Preserve current predecessor, prove the inconsistency with offline execution, then run focused tests. Root owns native re-verification and final checks.
