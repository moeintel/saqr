# DECIDE resting and active colors

Direct request: DECIDE should match the step-number color at rest and use its previous darker color only when hovered or selected. DECIDE now uses the same role pigment and35% opacity as05. Whole-badge hover or the existing launch button aria-expanded=true restores the original75% role/ink mix at full opacity. Keyboard focus alone leaves it pale; activation selects it. Other headings, x52 placement and all badge layout/content remain unchanged.

Only the two CSS color states and stylesheet cache version changed. No selection state or navigation behavior was added. Native selection opens the existing focused workspace, which hides the Orbit; its hidden badge has the correct selected computed color, while visible hover screenshots show the same active appearance. Closing restores pale state.

Verified24 state checks across Compact/Original and light/dark, real mouse and keyboard selection, plus six desktop fits at1200/1384/1440px. No position changes, overlap, clipping, horizontal overflow or browser errors. All25 focused/400 frontend tests, check and build passed. Before files, exact diff, state records and screenshots are saved here. Protected hashes match. No backend change, PDF or commit. QA browser closed; servers retained.
