# Main navigation falcon · 20% enlargement

User approval: “bigger mainlogo falcon 20%”.

Before/after: `brand-home.css` changes the expanded main-navigation falcon transform from `translateX(-50%) scale(1.35)` to `translateX(-50%) scale(1.62)`, exactly 20% larger. Its centre and all text positioning remain fixed. Required synchronization is this one CSS value and this approval/verification record.

Excluded: SAQR wordmark and Sourcing team text, their fonts/sizing/alignment, logo artwork, colours, animation, centre-circle falcon, collapsed-sidebar symbol, settings previews, agent portraits and workspace behavior. Existing uncommitted work remains intact. The exact prior CSS is backed up at `/Users/moe/.codex/backups/saqr/20261018-main-falcon-120/brand-home.css`.

Verification: syntax check, all 465 frontend tests and build pass; `git diff --check` is clean. Live falcon bounds increased from 98.766×98.766 px to 118.5192×118.5192 px (ratio 1.2). SAQR text, caption and sidebar-toggle bounds are identical before/after; the falcon centre stays fixed. The existing `saqr-signature-light` animation remains active, and no horizontal overflow or browser console errors is present. The mask's native top padding keeps visible artwork within the viewport despite transparent box overflow. Proof and measurements are saved under `/Users/moe/.codex/visualizations/2026/10/18/saqr-main-falcon-120/`. No backend or runtime data changes.

## Approved downward adjustment

User requested “put it a bit down”. The expanded main falcon alone moves from `top:-11px` to `top:-6px`, a 5 px local adjustment (5.9 px on screen through the existing 1.18 lockup scale). The approved 1.62 falcon scale, horizontal position, wordmark, caption, animation and all other work remain unchanged. Required synchronization is one CSS position value and this record. Exact previous CSS is preserved as `before-down.brand-home.css` in the existing backup folder.

Downward refinement verified: the live falcon moves 5.9 px down; its 118.5192 px size and horizontal bounds remain fixed. Wordmark and caption bounds are identical. Shared light animation remains active and no horizontal overflow occurs. Syntax check, all 465 frontend tests and build pass; diff whitespace check is clean. Updated proof: `main-logo-lowered.png`; measurements: `lowered-audit.json` in the existing visualization folder.

## Approved second downward adjustment

User requested “a bit more”. The expanded main falcon moves from `top:-6px` to `top:-2px`, another 4 px locally (4.72 px on screen through the existing lockup scale). Only this CSS position and this record change. Size, horizontal position, wordmark, caption and animation stay unchanged; all previous local work is retained. The prior CSS is saved as `before-down-again.brand-home.css` in the same backup folder.

Second downward refinement verified: another 4.72 px downward movement on screen, with identical size, horizontal bounds and lettering bounds. Animation remains active and no horizontal overflow occurs. Syntax check, 465 frontend tests and build pass; diff whitespace check is clean. Updated proof and audit are saved as `main-logo-lowered-again.png` and `lowered-again-audit.json`.
