# Smaller controls with lower text and shape-only feedback

The user requested smaller edit-avatar and plug controls with clearer hover/click feedback, then clarified that the two metrics and agent caption belong down to their left and that hover should affect only the icon shape without a tile.

Edit and plug drawings are now 11px and 10px. Their right edges still match the main icon and final autonomy dot. A slim control column prevents click areas overlapping the metric row and two-line caption. Metrics sit at y70–84; captions at y85–104, aligned with the avatar bottom. Badge dimensions, header, avatar, role text, status/autonomy footer and both Orbit geometries stay unchanged. Known figures retain their type size; unknown figures use the existing compact type scale to reserve the wider dash.

Hover/focus adds role-color contrast and a faint shadow following the icon silhouette. Press uses stronger foreground contrast and silhouette emphasis. Mini backgrounds, border tiles, movement and transitions are absent. Existing keyboard focus outline and control behavior remain.

Only `web/src/agents/orbit.css` and its asset version in `web/src/index.html` changed. `before/` preserves the task baseline; `before-layout-steering/` preserves the intermediate interpretation. `approved-change.diff` records the final bounded diff. All recorded unrelated file hashes match.

Verification: both Orbits at 1200/1384/1440px, 35 large/unknown metric cases, 22 normal click paths, keyboard focus/Space press, canceled pointer press, reduced motion, light/dark and resting/hover/pressed screenshots. No overlap, clipping, horizontal overflow or browser errors found. Focused tests: 24 passed; frontend tests: 399 passed; syntax checks and build passed. No backend change, PDF or commit.
