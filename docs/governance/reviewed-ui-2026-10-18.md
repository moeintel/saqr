# Reviewed UI implementation · 18 October 2026

Approval: the user asked to check all work after the last push, test, perform housekeeping, then push and merge without losing work. This follows the concrete portfolio, category, agent styling and Settings previews reviewed in this conversation.

Approved scope: compact inline portfolio rows with a 15% inset on each side of expanded content; category art with its name underneath; stable PR case references and record references; editable shared categories and recorded supplier logos; the reviewed Settings navigation, names, icons and integrated layout; system-font agent captions and a restrained darker specialist header gradient.

Required synchronization: migration and lossless backfill, repository and API projections, category assignment and Settings controls, shared intake category menus, portfolio renderers and focused tests. Existing IDs, original text, authority, permissions, draft guards, source inspection, research diagrams and case actions remain in use.

Excluded: changes to the proposal, research methods or claims, commercial authority, supplier enrolment, external messaging, model routing, mobile layouts, and preview fixture insertion. CRISP source remains untouched.

Preservation: Git bundle, clean status, runtime SQLite backup and complete editable review artifacts saved outside the repository before implementation. No runtime data is committed.

## Verification

- Backend suite: 546 passed; focused catalogue/access tests: 8 passed after the final reference-search change.
- Frontend: syntax checks, 463 tests and build passed.
- Live desktop inspection: all 18 Settings destinations, four portfolio views and five specialist workspaces showed no horizontal overflow or broken images; connections remain beside each avatar.
- Inline row opening, shared editor mounting, deep-link restoration and sizing were exercised on an isolated copy. A temporary browser-native unsaved-edits prompt prevented completing the browser cancellation interaction; the cancelled-navigation and late-response paths are covered by focused automated tests. No actual sourcing record was edited for UI testing.
- Original case, supplier, evidence, quotation and requirement rows were compared across the live additive migration and remained unchanged. The prior version, editable previews and private runtime snapshots are retained outside Git.
- Locked proposal/brand sources and CRISP source files have no changes. No secrets, databases, mailbox contents or preview fixture records enter this change.
