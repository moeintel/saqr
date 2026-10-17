# Command section polish — 17 October 2026

Applied the user’s browser comments and latest status-tile steering in both Compact and Original Orbit.

- Badges are 156px wide before the existing shared scale. The full bold role caption takes two lines; the two metric pairs remain inline in common columns.
- Every work-state tile is exactly 52 × 15px, aligned beneath the 52px portrait with a 4px gap. Its label uses BadgeLilita, the same face as Define and Decide. State colors remain meaningful; all nine labels fit.
- Faint badge borders and the approved premium hover remain. The edit/plug column stays aligned and contained. Orbit anchors, animation design and badge behavior are preserved; paths synchronize to the narrower widths.
- Compact/Original buttons now sit inside the upper-right of the agents area. The same saved option and Appearance synchronization remain.
- Agents and map headings share the existing Cinzel face. The map section is named “Your sourcing landscape.” The original map title and controls remain.
- The sidebar logo deepens on hover, keyboard focus and press without movement or artwork changes.

`before/` preserves the starting version; `before-followup/` preserves the intermediate 162px version. `SCOPED_DIFF.patch` is the exact task diff. No data, specialist identities, business logic, API, backend, mobile layout or governance authority changes were made. An attempted document-viewer cache-reference edit was restored after its integrity check identified the HTML as controlled source. The manifest and viewer source remain intact; the shared stylesheet supplies logo feedback.

20 focused tests, all 399 frontend tests, syntax checks and the build passed. Browser verification covered all five badges in both layouts at 1200/1384/1440px, 59 count/status fixtures, 18 interaction checks, light/dark presentation, logo feedback, hover and reduced motion. No clipping, overlap or browser errors were found. See `VERIFICATION.json` and its linked reports.

Final previews: `compact.png`, `original.png`, `command-viewport.png`, minimum-width captures, `dark-orbit.png` and `logo-hover.png`. QA appearance preferences were mocked in the test browser. Both local servers remain running. No PDF export or commit.
