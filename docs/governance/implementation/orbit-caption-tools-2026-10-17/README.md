# Caption controls: vertical right alignment

The user requested edit-avatar and plug controls below the agent caption, clarified that the vertical right-side stack must remain, then requested one shared right edge with the main icon and final autonomy dot.

The edit SVG, plug, main icon and final dot now end at x152, leaving the same 4px right inset. The caption ends at y68; edit and connection targets occupy y70–94 and y94–106. The footer stays at y108 and the badge remains 156×130px. Metrics and captions move up to make room without adding height. Both Orbits use the same rules.

Required synchronization is limited to `web/src/agents/orbit.css` and its cache version in `web/src/index.html`. `before/` preserves the task baseline. Intermediate interpretations are preserved separately. `approved-change.diff` contains the exact final two-file change. All exclusions in `APPROVED_SCOPE.json` were preserved and their recorded file hashes match.

Verification: 30 badges across Compact and Original at 1200, 1384 and 1440px; no clipping, overlap or horizontal page overflow. All 28 ordinary click checks passed. Dark presentation, focus and premium hover remain intact. No browser page errors. Focused tests: 24 passed; frontend tests: 399 passed; syntax checks and build passed. No backend changes, PDF generation or commits.

Final screenshots: `compact.png`, `original.png`, `dark.png` and `viewport.png`. Detailed results and logs are saved alongside this record.
