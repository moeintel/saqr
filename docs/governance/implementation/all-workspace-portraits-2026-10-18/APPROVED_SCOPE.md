# All specialist workspace portraits

User approval: “apply the same size and border treatment to all five agents, keep each agent’s own avatar and connections beside it. and generate pics for all avatars, doesnt always have to be the same pose, be creative but professional”.

Before: Research alone has a 120×140 px workspace portrait, a 10 px right shift and 28 px top overhang compensation. Other roles have smaller portraits. Only Maryam has a separately generated workspace pose. After: all five workspace headers share the approved Research sizing and edge treatment; all 15 selectable identities have professional alternate workspace portraits. The approved Maryam pose is retained and the remaining 14 are generated individually from their identity masters.

Required synchronization: shared sizing in `workspace.css`; optional workspace asset and edge metadata for every persona in `personas.js`; 14 new versioned WebP assets; selected-identity/context tests; generation prompts, hashes and alpha verification; and this scope record. The existing rendering path is reused. Flat cutouts meet the inner rim; shaped cutouts may pass it by 1 px. Header height stays compact, with top overflow allowed. Connections remain beside the portrait.

Excluded: original badge/chat/picker artwork, persona IDs, saved selections, role names, connection behavior, table padding, transitions, navigation, backend and sourcing data. No preference rewriting. No push or merge in this request. All previous approved local work is retained. Exact pre-change files and the existing tracked diff are preserved under `/Users/moe/.codex/backups/saqr/20261018-all-workspace-portraits/`; previous original assets are not overwritten.

Approved palette refinement during generation: “give them other variant of the theme color for the clorthes instead of always blue navy jacket”. Remaining workspace outfits use a varied muted palette: oxblood, graphite, warm stone, copper, olive and plum. The first two completed variants retain navy; traditional white garments and the already approved Maryam pose stay recognisable. This changes workspace clothing only, preserving the originals and all selected identities. No outfit/credit theme metadata is changed because badge and chat artwork retain their original clothing.

## Verification

Frontend syntax check, all 465 tests and build pass; `git diff --check` is clean. The selected-identity/context test covers all 15 personas across all five specialist roles, including default choices, preserved original badge/reply/chooser artwork, unique existing workspace assets and unchanged preferences. Three existing header checks were synchronized from original filenames to their corresponding workspace variants, preserving their role and connection assertions. The compact role-symbol fallback retains its previous 72×88 px presentation.

All 14 newly generated WebP assets preserve the generated PNG alpha bytes exactly. Each has a zero bottom inset and a straight lower crop. Original assets are untouched. Full prompt set, source/output hashes, native dimensions and alpha checks are recorded in `GENERATION.json`; Maryam's previously approved provenance is linked there. Encoding introduces no cropping, resizing or content edits.

Live desktop checks completed for Research, Brief, Qualification, Outreach and Commercial, then returned to Research. All five measure 120×140 px with a 10 px right shift, zero inner-rim gap, matching 2 px top/bottom border colours, 147.6875 px compact header height and 2 px clearance to the Connections separator. No horizontal overflow or broken images is present. All five avatar-edit controls open and close their existing chooser; no preferences were saved. Live original compact badge sources match the selected workspace identities: Ethan, Maryam, Alex, Rashid and Dima. Browser console has no warnings or errors. Existing role-specific Web search and Supplier email connections remain alongside the relevant portraits.

Visual proofs and measurements: `/Users/moe/.codex/visualizations/2026/10/18/saqr-all-workspace-portraits/`. Backend behavior and runtime data were not changed; frontend verification is applicable to this presentation-only scope. Existing local work remains preserved and uncommitted.

## Combined release approval and final checks

The subsequent user instruction “make sure all ok just push merge” authorizes committing, pushing and merging all pending approved refinements: shared 24 px table gutters; all workspace portrait variants and matching header borders; the restored existing avatar edit control; and the enlarged, lowered main falcon. This supersedes the earlier no-push boundary for the portrait-only request. Original data, selections, source artwork and prior changes remain preserved.

Final full verification: 546 backend tests passed (one existing Starlette/httpx deprecation warning), 465 frontend tests passed, syntax and build checks passed, and diff whitespace checks passed. All 15 encoded portrait assets match their recorded hashes and retain transparent alpha with zero bottom inset. Existing live checks cover the five roles, transitions, selected identities, role-specific Connections, avatar edit controls, aligned table headers/rows and the final logo position.

A complete pre-commit recovery copy of all 30 pending files, their SHA-256 hashes, original HEAD/branch and tracked patch is preserved at `/Users/moe/.codex/backups/saqr/pre-push-workspace-portraits-20261018T062856Z/`. No runtime data, credentials, databases, original asset replacements or unrelated files are included.
