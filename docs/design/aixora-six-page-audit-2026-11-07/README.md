# AIXORA six-page presentation audit · 7 November 2026

The user requested a complete live six-page formatting/readability review and authorized presentation fixes while preserving wording/core and keeping PDF generation paused. [Bounded change](SCOPE.json). The previous edition remains preserved at main `b92ca7b5` and private code release `e8f01aaf`.

All six pages were captured from the actual running app and reviewed at their native page size, including tables, references, diagram hierarchy, connectors, icons and the full architecture. Independent text-range, overflow, clipping and footer-clearance checks supplement the native page bounds. The one inconsistency found is architecture running-header/footer furniture: its side insets and caption sizes differ from the other five pages. Three scoped CSS rules align those horizontal margins and use the common 17px brand / 9px footer caption. The wider technical diagram and its vertical clearance remain unchanged.

The six preview body HTML strings, headings, body font sizes and geometry match the previous live app exactly. All 51 architecture details and six references remain. No wording, core, study protocol, diagram component or PDF changes are included.
