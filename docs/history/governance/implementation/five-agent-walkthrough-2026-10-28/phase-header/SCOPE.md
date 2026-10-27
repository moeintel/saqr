# Truthful specialist requirement metadata

Root's native fresh-case walkthrough found other specialist headers showing Brief v1 for a goal-first case whose working brief was v4 and requirements were unconfirmed. The user's autonomous five-agent UX instruction authorizes this bounded correction.

Before: the shared non-inline header always prints a legacy Brief version, including the placeholder active requirement version of an unconfirmed goal-first case. After: goal-first unconfirmed headers explicitly say Requirements not confirmed and show the actual working version when available; after confirmation, show the current native requirements version, falling back only to its recorded confirmed version. Legacy headers retain their exact Brief version behavior. Inline Brief metadata, lobby, reports, historical version labels, source/approval controls and native state remain unchanged.

Owned files: workspace.js header metadata and agent-workspaces.test.js. Preserve predecessors and run focused tests; no backend, native or browser action.
