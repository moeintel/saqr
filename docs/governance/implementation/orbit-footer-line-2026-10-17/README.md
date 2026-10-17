# Orbit footer line and final palette — 17 October 2026

Applied the user’s browser comments and subsequent color/size steering in both Orbits.

- Status text, autonomy text and dots now share a common visual centerline in a fixed 15px footer. The previous bottom-edge alignment left the autonomy text too low. Measured text-center difference is zero across all five agents; dot centers differ by less than 0.006px before the shared scale.
- Connections show the count alone beside the static plug. Setup notes remain in the existing accessible label, tooltip and inspector.
- The main icon colors are swapped: body matches the step number, animated accents match the darker step title. Number/body strength increased from 25% to 35% for clearer visibility.
- The falcon watermark was restored to its original 128px size and placement, exactly matching the preserved CSS declaration. The intermediate larger version is saved in `before-followup/`.

`before/` preserves the starting files. `SCOPED_DIFF.patch` contains the final two-file diff. Badge dimensions, portraits, captions, values, identities, role drawings, motion timing, shared icon handling, backend and document viewer are unchanged in this task. Unrelated edits are preserved.

24 focused tests, all 399 frontend tests, syntax checks and build passed. Browser verification covered all five badges in both layouts at 1200/1384px, actual text and dot alignment, count-only connections, matched icon colors, light/dark states, inspectors, workspace opening and retained role motion. No new clipping, text overlap, page overflow or browser errors were found. QA dark mode was staged without changing saved preferences. See `VERIFICATION.json` and the reports.

Reviewed final previews: `compact.png`, `original.png`, `dark.png` and `viewport.png`. QA browser closed; product servers remain running. No PDF export or commit.
