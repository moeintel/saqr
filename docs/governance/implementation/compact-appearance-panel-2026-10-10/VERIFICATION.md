# Compact Appearance panel verification

Approved request: reduce the entire Command Appearance panel by 30%.

- Workspace panel width: 440 → 308px (30% smaller).
- Panel height capped at 544px, approximately 30% below its previous 777px natural height; the existing viewport limit still applies. At the 1280×720 test viewport, the old panel was already clamped to 619px.
- Header, section spacing, controls, swatches and all four falcon previews are compacted. Internal scrolling retains every option, with Save and Cancel fixed at the bottom.
- All three visual styles in light and dark: no horizontally clipped labels or content. Larger reading size and comfortable density also fit.
- All four falcon previews work. Cancel, Escape (including focus return) and outside dismissal roll back.
- The shared Settings Appearance panel uses the same width and fits within the viewport.
- Focused Appearance, Settings and academic-copy tests: 31 passed.
- Required frontend syntax check, all 136 tests and build: passed. `git diff --check`: passed.
- Backend tests not applicable: only workspace Appearance CSS and its entry cache URL changed.

Scope audit: no JavaScript, persistence, app/logo artwork, wordmark identity, backend, research documents, academic viewer files, exports or brand lock changed. The previous CSS and HTML are preserved in `before/` and Git. Existing main-checkout untracked files remain untouched. Browser measurements and screenshots containing runtime records are kept outside the repository.
