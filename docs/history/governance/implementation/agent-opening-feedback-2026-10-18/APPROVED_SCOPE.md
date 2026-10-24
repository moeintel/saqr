# Agent workspace opening feedback — 18 October 2026

Approved by the user: “ok apply this to all five agents, keep it premium and subtle and make sure its clear the workspace is opening through the whole transition”.

Before: an unlabeled 1.15 px rotating ring lived in the falcon layer and faded before the incoming workspace finished revealing.

After: one 1.8 px destination-coloured arc rotates over a quiet track, with “Opening [agent]…” beneath the circle. The shared feedback stays mounted during closing, connector travel, panel replacement and reveal, then fades during the final 140 ms of the existing reveal. Return actions say “Returning to all agents…”. All five labels derive from the existing specialist names. The destination tint inside the falcon remains unchanged.

Required synchronization:

- `web/src/agents/orbit.js`: one feedback surface aligned to the existing seal geometry; one external live status outside the inert canvas.
- `web/src/agents/orbit.css`: subtle track, rotating arc, compact label and reduced-motion-safe animation.
- `web/src/app.js`: lifecycle, destination colour, opening text, busy state and cleanup through completion, cancellation or interruption.
- `web/tests/agent-orbit.test.js` and `web/tests/inline-agent-panel.test.js`: alignment, all five names/themes, persistent feedback, cleanup, return and reduced motion.

Exclusions: no changes to layout, workspace contents, connector direction or handoff durations; no added wait, percentage, backend operation, case data, authority, branding or governance locks. “Opening” describes the visual handoff; it does not claim that a model or supplier operation is running. Data-fetch timing is unchanged.

Previous version: Git commit `598efd20ffa09174d570329db9c32df82a4f0c54`. Exact prior source and focused tests are also preserved locally under `/Users/moe/.codex/backups/saqr/20261018-agent-opening-feedback/before/`.

Verification:

- Focused transition and orbit tests passed, including all five labels and themes, interruption/cancellation, panel replacement, full-board return and reduced motion.
- Frontend syntax check, complete 464-test suite and build passed.
- Live browser audit covered all five agents from opening through travel, reveal and cleanup. Ring-to-seal centre error was below 0.01 px at the tested desktop width; no horizontal overflow.
- Accessible progress is outside the inert frame; the canvas reports busy until the reveal completes.
- Screenshot and browser audit are retained under `/Users/moe/.codex/visualizations/2026/10/18/saqr-agent-opening/`.
- Backend was not changed; browser checks only opened existing workspaces and did not edit saved records.

## Approved table spacing and merge follow-up

The user subsequently requested: “pad the table without the wsection name, apply this to all tables”, followed by verification of all five agents and transitions, housekeeping, push and merge without work loss.

Before: table-style work lists and shared tables reached their section edges. After: column headings and records receive matching 16 px side gutters while section headings retain their previous position. This is a shared desktop presentation rule in `web/src/workspace-appearance.css`, covering native tables, scroll wrappers, all five agent work lists, and portfolio row lists. The existing horizontal-scroll behavior and data/actions are retained. This explicitly extends the earlier layout exclusion only for table spacing.

The prior stylesheet is preserved beside the earlier source backup. Focused browser layout checks and full repository verification are required before merging the combined approved scope. No saved records or runtime files belong in the commit.

Completed verification: all 546 backend tests and 464 frontend tests passed, plus frontend syntax and build checks. The backend reports the existing Starlette/httpx deprecation warning. Live checks confirmed matching column tracks and 16 px gutters for populated agent lists and all four portfolio views, unchanged section-heading margins, a native Settings table, no horizontal overflow or browser console errors, first opening, full-board return/resume, all five specialist switches, and switching within the same saved sourcing case. Feedback remained visible during inward travel and the incoming reveal, then cleared its label and busy state. The final screenshot and audit are `final-table-inset.png` and `final-validation.json` in the existing local visualization folder.

## Approved side-padding refinement

The user requested “a bit more side padding for the tables, keep the section names where they are and make sure the column headers stay aligned with the rows”. The shared `--data-table-inset` increases from 16 px to 24 px. Only the common inset value changes; section headings, column definitions, table contents, actions and transitions remain unchanged. It synchronizes the existing native-table, wrapper, agent-list and portfolio-list gutters. Previous version: merge commit `4c101a7ff73d18302695ef904e89704a8850b31e`; the prior stylesheet is also preserved in the local backup folder as `before-table-padding-24.css`.

Verified: section-heading position and width are identical before and after; all six column starts match the row below exactly. Populated lists across the five agents, all four portfolio views and a native Settings table use 24 px gutters with aligned columns and no horizontal overflow. Empty agent views remain intact. Frontend syntax check, all 464 tests and build passed; no browser console errors observed. Screenshot and audit: `table-padding-24.png` and `table-padding-24-audit.json` in the existing visualization folder. Backend is unchanged.
