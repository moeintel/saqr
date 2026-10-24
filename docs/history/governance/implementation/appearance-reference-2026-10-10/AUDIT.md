# Appearance reference follow-up — 10 October 2026

Current cases has 24px more separation and a divider below primary navigation. Its rows remain compact; the navigation buttons retain their positions.

Main Appearance now reuses the centered CRISP reference dialog: three interface characters, exactly Prussian Oxblood / Slate Mandarin / Obsidian Copper, light/dark/system, motion, reading size, density, swap, defaults, Cancel and Save. Supported fields use the existing ordered profile-save stream. Colour, density, swap and System selection stay browser-local. Main reading labels are Default / Large / Larger because they map directly to existing standard / large / larger profile values. CRISP viewer defaults remain Compact / Default / Large.

Preview is temporary. Cancel/Escape/close restore saved choices. Save waits for the profile response before storing local presentation extras, blocks duplicate actions, and reports errors without pretending success. Browser-storage failure explicitly reports the session-only extras. Settings remains synchronized and explicit Settings light/dark choices override local System mode.

Verification: 119 web tests, 221 backend tests, syntax checks, build and diff checks passed. Live desktop checks covered every option, swap, defaults, Save/reload, rollback/focus, Account navigation, Settings synchronization and the existing CRISP viewer. The 760px panel fits the 1265×713 viewport with no horizontal overflow; dark selections remain visible. Initial personal choices were restored after verification. See VERIFICATION.json and palette-proof.jpg.

Preservation: predecessor source snapshots are in before/ and the v14.0 lock is retained in brand/history. All implementation, testing, staging and publishing uses the isolated codex/appearance-reference worktree. The primary checkout code and index were not modified. Only our entry in the shared coordination file was updated; the other chat's ownership entry and all unsaved Market Research/v1.5 work were preserved. Backend/schema, research behavior, exact core geometry, map composition/animation, academic wording, exports, PDFs, authentication and mobile work are excluded.
