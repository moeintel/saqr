# Inline Orbit rows — 17 October 2026

Applied the user’s request to all five badges in Compact and Original Orbit.

- Each number and label shares one baseline, in two common 49px columns within the existing 102px text area.
- The full bold agent caption occupies one line. Type is slightly tighter so the longest role name fits.
- The text grid is 10px shorter. The caption stays aligned with the portrait bottom at y110; the footer moves up to y114.
- Metric rows expose their maximum digit count to CSS so larger values fit inline without changing the values or labels.

The previous version is preserved in `before/`; `SCOPED_DIFF.patch` contains the exact task diff. Counting and zero/unknown behavior, hover paint, edit/plug placement, Orbit geometry, role drawings and tests are unchanged. App/desk/index changes are asset-version references only.

All 399 frontend tests, syntax checks and build passed. Browser checks covered both layouts at 1200/1384/1440px; all five captions and metric pairs; 50 count/unknown fixtures through three digits; independent inspectors, avatar chooser and workspace launch; keyboard focus; dark mode; premium hover and reduced motion. No clipping, overlap or browser errors were found. See `VERIFICATION.json` and its reports. Final previews: `compact.png`, `original.png`, `dark-hover.png`, plus minimum-width viewport captures.

No backend changes, PDF export or commit.
