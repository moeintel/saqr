# Plain statuses and aligned sections — 17 October 2026

Applied the user’s four browser comments in Compact and Original Orbit.

- Status labels keep their uppercase Lilita face and meaningful colors, now with larger 8.5px text and 13px icons. The background, border and tile padding are removed. The plain label remains an actionable work inspector.
- Metric values and labels are slightly larger. Shared 45px columns with a 2px gap keep the pairs inline. The second value retains its prior logical x-position. Limits text, including Set per case, increases from 5px to 6px.
- The name stack is 10px shorter so the two-line caption ends at the portrait bottom. Larger statuses and working limits share the existing y114 footer centerline. Content uses four-pixel side padding inside the unchanged 156px badge width.
- Agents and landscape now share centered outer edges, up to the existing 1100px limit. Their headings use Source Serif in natural case and align to those edges. Focused workspace presentation retains its existing important rules.

`before/` preserves the prior source. `SCOPED_DIFF.patch` contains the final two-file diff. No changes to figures, role names, status meaning, connections, portraits, falcon, main icon palette, drawings, animation timing, behavior, backend or controlled viewer source. Unrelated working edits are preserved.

24 focused tests, all 399 frontend tests, syntax checks and build passed. Browser checks covered both layouts at 1200/1384/1440px, exact section and heading edges, 86 count/status/limit fixtures, ten control interactions, dark mode, visible focus and retained hover/motion. No wrapping, text overlap, badge overflow or browser errors were found. See `VERIFICATION.json` and its reports.

Final reviewed previews: `compact.png`, `original.png`, `dark.png`, `viewport.png`. QA appearance changes were local; saved preferences were not changed. QA browser closed and product servers remain running. No PDF export or commit.
