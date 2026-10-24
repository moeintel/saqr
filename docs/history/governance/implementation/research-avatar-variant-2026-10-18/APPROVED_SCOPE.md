# Research workspace portrait variant

Approved request: the user selected the Research header portrait and asked for it to be bigger and for a different variant of the same avatar.

Before: the selected Maryam portrait used the original front-facing cutout at 72×88 px. After: the Research header reserves 96×112 px for its selected portrait. Maryam has a separate workspace pose with the same face, navy hijab, robotic anatomy and Saqr pin. Connections remain in the column immediately beside the portrait. Other specialist header sizes retain their existing dimensions.

Required synchronization: the new versioned WebP asset; Maryam's optional `workspaceSrc` catalogue metadata; workspace-context rendering in `personas.js`; Research-only size variables in `workspace.css`; focused identity/context tests; and `GENERATION.json` containing the exact prompt, source, output hashes and encoding details.

Original assets, all 15 persona IDs and choices, compact badge and chat artwork, the avatar picker, roles, authority and saved profile data are preserved. No new preference or backend behavior is introduced. The optional workspace source follows the selected persona wherever that persona is used in a workspace; it does not assign Maryam to another specialist.

Previous source: merge commit `4c101a7ff73d18302695ef904e89704a8850b31e`, with exact pre-change source and the existing local table-padding diff preserved under `/Users/moe/.codex/backups/saqr/20261018-research-avatar/`. The original PNG remains in the built-in generation output folder. Existing approved 24 px table padding is retained.

Verification also exposed an existing condensed-board CSS selector that unintentionally hid the workspace header's already-rendered avatar-edit button. Following the user's standing request to check the agent experience for bugs, the hide rule is narrowed to the badge board (`>.agent-orbit`). Compact badge controls remain hidden in the condensed rail; the existing header edit control is restored. This correction was reported to the user before application. It adds no new control, route or preference. The previous `orbit.css` is included in the local source backup.

Verification: frontend syntax check, all 465 tests and build passed. The encoded asset retains the generated PNG's alpha channel exactly, including transparent corners. In the live Research header the image loads at 96×112 px with 12 px gaps to the title and Connections, no horizontal overflow and no console errors. The compact badge still loads the original Maryam asset. The header edit button opens the existing chooser with `gen-7` selected and its original thumbnail; closing it saves no preference. Switching to another specialist and back preserves the other portrait's 72×88 px dimensions and returns to the new Research pose. The preview and UI audit are saved under `/Users/moe/.codex/visualizations/2026/10/18/saqr-research-avatar/`.

## Approved border and cutout alignment refinement

The user requested the badge edge treatment for the workspace portrait: straight bottoms sit on the border, the portrait moves slightly right, and the header bottom border matches its top. The shared header now has matching 2 px theme-coloured top and bottom strokes. Its original partial bottom separator is removed. Workspace portraits reuse each selected persona's flat/natural edge and measured native padding metadata. Flat cutouts sit flush at the inner rim with no spill; shaped cutouts may overlap it by 1 px. Portraits shift 5 px right; role-symbol choices retain their previous alignment. Maryam's new workspace pose explicitly records its flat edge and zero bottom inset.

Required synchronization is limited to `personas.js` edge metadata/rendering, `workspace.css` header and portrait rules, the existing context tests, and this approval record. Artwork, portrait sizes, table spacing, preferences and sourcing behavior are unchanged. Exact previous local files and diff are preserved as `before-border-alignment.*` in the existing source backup folder.

Verified: frontend syntax, all 465 tests and build passed. Live measurements confirm a zero-pixel gap between the flat Research cutout and the inner bottom rim, a 5 px horizontal shift, matching 2 px solid border colours, and a 7 px gap to Connections. A natural-edge portrait uses the 1 px overlap without clipping; its edit button remains available. Switching between both portraits causes no horizontal overflow. `border-alignment.png` and `border-alignment-audit.json` are retained in the existing visualization folder.

## Approved 25% portrait enlargement

The user requested the Research portrait to move slightly farther right and become 25% larger, allowing it to extend above the header border. Before: 96×112 px, 5 px right shift. After: 120×140 px, 10 px right shift. A 28 px negative top margin compensates for the added image height, keeping its bottom seated on the rim without making the header taller. The portrait column accommodates the added width; Connections remain alongside it.

Required synchronization: only the Research sizing variables and image alignment rule in `workspace.css`, plus this record. Other agents retain their portrait dimensions and 5 px shift. No artwork, preferences, content, table spacing, transitions or data changes. Exact pre-refinement source, approval record and existing local diff are preserved as `before-size-125.*` in the existing backup folder.

Verified: syntax check, all 465 frontend tests and build passed. Live measurements confirm 120×140 px, 10 px right shift, zero gap at the inner bottom rim, unchanged 147.6875 px header height, matching border colours and no horizontal overflow. The portrait and edit control remain 2 px clear of the Connections separator, with transparent artwork adding visual breathing room. The avatar chooser still opens and closes without changing preferences. Browser console contains no warnings or errors. Proof and before/after measurements are saved as `portrait-125.png` and `portrait-125-audit.json` in the existing visualization folder.
