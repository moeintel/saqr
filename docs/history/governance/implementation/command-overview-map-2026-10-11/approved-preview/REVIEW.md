# Command overview and full-map control — approval preview

Production is unchanged. The baseline is byte-preserved in `before/`; file digests and Git revision are in `BASELINE.json`. The comparison selector shows current vs proposed rendering from copied source. Only the separate review files changed.

| Area | Before | Proposed |
|---|---|---|
| Right column | Attention above a decorative falcon | Falcon overview above attention; three existing portfolio counts, with Needs you most prominent |
| Figures | Separate strip above the map | Move those same definitions into the overview once; scope label says all regions |
| Map | Fixed scale; shallow initial canvas | Full map at 100%; zoom to 300%, drag to pan, +/− and Home/arrow keys, Full map reset; compact and expanded share view |
| Falcon flight | 28 poses in 3.8 seconds + 220ms entry delay | 38 poses, 100ms per pose, same 3.8 seconds and 220ms delay; original 28 assets and character preserved |

The preview has working layout, map zoom/pan, region selection, enlargement and motion preferences. Its flight still uses the original 28 poses. Ten new poses are explicitly pending, not duplicates or a claimed completed interpolation.

Required synchronization is listed in `PROPOSED_SCOPE.json`. `PROPOSED_DIFF.patch` shows the copied renderer and geometry diff; `viewport.js` and `review.css` provide the interactive review implementation. Production integration will reuse the existing map controller. No new map provider or framework.

The existing agents, actions, saved-case semantics, supplier evidence, backend and locked research proposal stay unchanged. Pending badge revision 14 is separate.

Run focused behavior tests plus web syntax, unit and build checks after approval and application. Check original artwork hashes, decoded frame readiness, total timing, completion removal, refresh continuity, Quiet/system reduced motion, compact/expanded parity, keyboard and drag controls, all themes, empty and unavailable states. No production readiness claim is made from this preview.
