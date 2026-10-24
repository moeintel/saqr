# Shared badge header and right-corner icon — 17 October 2026

Applied the user’s compact-header request and subsequent placement clarifications to both Orbit options.

- Header order is step number, step title, main icon. All three share one centerline. The number is centered above the portrait; the main icon sits 4px inside the top-right corner.
- Main icon, edit icon and plug share a vertical centerline at x138. Edit and plug are stacked below the header. The drawing remains 13px, with a 28 × 24px edit target. The main role drawing is 28px; title text remains 15px.
- Badge size is 156 × 130px before scaling, 20px shorter than the prior version. Portrait remains 52 × 64px. The two-line caption ends with the portrait at y104; the aligned footer starts at y108.
- The existing 128px falcon artwork and opacity remain; its vertical position moves up so it fits the shorter card. Existing colors, status styling, metrics, captions and section edges remain.
- CSS node height and Orbit geometry synchronize to the shorter cards. Existing formulas recompute paths, ports, masks and board heights. App/desk/index edits are cache-version references only.

`before/` preserves the starting version. `before-header-steering/` and `before-corner-steering/` preserve the intermediate layouts. `SCOPED_DIFF.patch` is the final bounded diff. No changes to data, identities, permissions, control behavior, role artwork, animation timing, backend or controlled viewer. Unrelated working edits are preserved.

24 focused tests, all 399 frontend tests, syntax checks and build passed. Browser checks covered all five badges in both layouts at 1200/1384/1440px; 86 metric/status/limit fixtures; twelve native control interactions; matched header/right-column centers; dark appearance; visible focus; retained role motion and static plugs. Final Compact and Original screenshots were visually reviewed. No clipping, wrapping, overlap or page errors were found. See `VERIFICATION.json` and the reports.

Final previews: `compact.png`, `original.png`, `dark.png`, `viewport.png`. Appearance was staged in isolated QA only. QA browser closed and product servers left running. No PDF export or commit.
