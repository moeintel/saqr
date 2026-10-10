# Approved transparent, themed branding — 10 October 2026

The final user-supplied `saqr-selected-concept.html` is byte-identical to the preserved `web/src/branding/original-paper-relief-concept.html`. Its embedded original artwork, rather than the later v2 UI image, was supplied to built-in image generation. The selected regeneration removes the ring and paper background. Its RGBA bytes are preserved unchanged in the application asset and neutral relief-detail SVG.

The shared logo now uses the selected palette accent for the falcon and palette ink for the fixed Cinzel name. Swap reverses the roles. Dark mode derives readable light tints from the same palette. Transparent wrappers replace the prior ivory backing plates and multiply/brightness treatment. Relief tint is subdued so the centered name stays legible. Compact and Soft falcon retain the original locked core pixels.

## Verification

- `npm run check`: passed.
- `npm test`: 138 passed, zero failed.
- `npm run build`: passed.
- `git diff --check`: passed.
- Browser: four treatments in light/dark plus all three palettes in both modes with Swap on/off. All 20 checks have transparent logo/banner backgrounds and distinct image/name color roles. All 20 Appearance controls fit in the 308 × 608 px panel without internal scrolling at the observed desktop viewport. See `BROWSER_AUDIT.json`.
- Branding preview, standalone embedded HTML, AI project outer sidebar and collapsed navigation were checked. Cancel restored preview preferences. No browser errors or warnings were reported on the final checked pages. See `BROWSER_SURFACES.json`.

## Scope audit

Only the approved logo artwork/rendering, current Branding wording/copy, cache references, asset checks and corresponding brand authority/history were changed. Previous artwork, formal research sources, academic document contents, exports, saved preferences, backend and agent behavior remain unchanged. Primary checkout's pre-existing untracked files were excluded. Backend tests were not applicable to this presentation-only change.

The isolated preview proxies read-only API requests and does not save profile changes. Publication and a final check on the primary application follow these checks.
