# Consistent Orbit badge grid — 17 October 2026

Applied the user’s four browser comments to all five specialists in both Compact and Original Orbit.

- Unassigned agents now display 0 figures. Failed loads, missing assigned collections and stale records continue to display —. Badge and inspector agree.
- One shared text grid beside the portrait: step title, two fixed metric columns with labels beneath, bold role caption on two common lines, then status/limits. The text stays within x66–168 and y44–141 on the existing 174×150 canvas.
- The plug has a fixed slot directly below the edit SVG; count and note remain 2px to its left. Hover changes plug opacity without moving it.
- Badge contents are inset. Hover/focus reveals a layered role-tinted surface with a subtle edge, restrained shadow and brief opacity fade. The badge does not move. Quiet and OS reduced motion retain the color feedback with no animation or fade.

The prior version is preserved under `before/`. `SCOPED_DIFF.patch` contains this task’s exact change. Existing caption identity tests now compare caption text through presentation markup; empty-state behavior has focused regression coverage.

All 399 frontend tests, syntax checks and build passed. Browser verification covers both layouts at 1200/1384/1440px, all badge controls, zero figures in the inspector, longer status/count/connection text, light/dark, keyboard focus, alternate avatars, Quiet and OS reduced motion. A 30-second exploratory pass observed every role in both layouts. No clipping, overlap, tool drift or browser errors were found.

Orbit geometry and role drawings, assigned-case counting rules, authority, connections, backend and other pre-existing changes are preserved. No PDF or commit was created. Full evidence is in `VERIFICATION.json` and its reports; final screenshots include `compact.png`, `original.png`, `compact-hover.png`, `compact-dark-hover.png` and the two minimum-width viewport captures.
