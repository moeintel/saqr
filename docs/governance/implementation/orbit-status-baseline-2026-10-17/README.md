# Orbit status and icon refinements — 17 October 2026

Applied both direct user requests in Compact and Original Orbit.

- Status labels are uppercase with their icons at a shared left inset. The fixed 52 × 15px tiles remain under the portrait. UNAVAILABLE and SAVED STATE use slightly smaller lettering to fit.
- Autonomy text and dots share one inline group. The dots align exactly to the tile bottom, shortening the footer without overlapping the two-line caption.
- Orbit plugs stay static on hover and click. Connection inspectors remain available. The shared click handler skips only plugs inside an Orbit; other generated icon gestures remain.
- Edit-avatar artwork is 13px instead of 16px. The 28px target and alignment are preserved.
- Each main role icon uses its step-title color for the body and its visible step-number color for animated accents. Internal animations and their timing remain.
- Captions use BadgeLilita, matching SAVED, with their two-line layout preserved.

`before/` preserves the prior files. `SCOPED_DIFF.patch` contains the exact bounded diff. Five source/test files changed; badge data, dimensions, specialist identities, networking geometry, role artwork, document viewer and unrelated working changes are preserved.

28 focused tests, all 399 frontend tests, syntax checks and build passed. Browser checks covered both layouts at 1200/1384px, all nine work labels, matching colors and contained captions, status/autonomy/connection inspectors, avatar chooser, workspace opening, hover motion and static plugs. Dark colors were staged locally in QA, without updating saved preferences. No clipping, overlap or browser errors were found. Reports and reviewed screenshots are linked in `VERIFICATION.json`.

The QA browser was closed. Product servers remain running. No PDF export or commit.
