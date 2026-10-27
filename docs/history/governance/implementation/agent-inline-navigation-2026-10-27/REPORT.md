# Inline agent navigation · delivered 27 October 2026

New sourcing now stays inside the Brief agent panel. Its specialist header and five-agent navigation remain visible through first Send, saved-case conversations and specialist switches. The updated entry is open in Codex's existing browser tab; no tab was created during the repair.

## What was wrong and changed

The previous entry explicitly hid the shared Command canvas and mounted a detached welcome host. Goal-first saved cases were also excluded from the inline agent canvas. Every specialist's New case action used that detached path. Separately, AI setup used `window.open` for native Settings/limits, and its goal-first budget URL did not reach the actual inline editor.

The first-message host is now mounted in the existing Brief slot. Before any panel replacement, the same node is parked and then restored, retaining unsent wording and selected files. Re-selecting New sourcing focuses that draft. First Send mounts the actual saved case in the same panel; there is no placeholder case or duplicate active composer. All five saved-case specialist views keep the same durable identity. Legacy overview links normalize goal-first cases to Brief while portfolio and legacy record handling retain their guarded paths. Native navigation selection updates when switching roles.

Your cases returns to Brief's own list. The browser audit found an additional break: newly saved goals without model/agent activity were omitted. Exact native goal-save or goal-check metadata now includes these links in Brief only, labelled **Request saved**, without inventing AI work or progress. Existing failure/work events still own their status.

Internal AI setup destinations now call native same-tab Settings or the existing limits editor. Existing navigation guards, exact data approval, roles, case access, limits, accounting and buyer confirmation remain enforced. The other specialist return row now shares available height with its conversation, so the composer stays inside the panel.

## Verification

[Link audit](LINK-AUDIT.json) distinguishes native browser coverage from deterministic controller tests. Inside Codex, all four other specialist lobbies opened; their New case buttons returned to the same Brief composer with the unsent test message retained. Sidebar New sourcing, Your cases, Back and Forward retained that message. The existing-case picker opened original PR-039 in Outreach; Research, Qualification, Outreach and Commercial case links retained case identity in the shared panel. Back to Brief restored PR-039's original completed conversation and three readable bullet lists. The same two original Codex browser tabs remained; no PC browser opened.

A single synthetic local **PR-040** (`case_85dd7bb7b1bf483e`) tested first Send with an explicit navigation-only request. It saved and reopened inside Brief, appeared as Request saved before preparation, and its Continue case link worked. No AI approval, preparation, conversation, research or live action was submitted. Read-only AI setup was opened and closed unchanged. All three internal setup destinations passed behavior tests; the native case only exposed its data-approval blocker, so unavailable blocker destinations were not artificially activated.

The final empty entry and saved Brief both have one active chat composer, no main navigation dialog and no horizontal overflow. The Commercial composer was measured inside its panel after the return-row height correction. Text/history behavior was checked in the browser; selected-file preservation was checked through exact node/file identity regression coverage without uploading a document.

[Checks](CHECKS.json): syntax check, **792 web tests**, build, **76 focused frontend tests** including nine new navigation regressions, and **23 documentation-route checks** passed. Full backend source is unchanged by this repair; no service restart or migration was required. The last backend full-suite result remains owned by the preceding completion-lifecycle report, not a new execution claim here. All nine protected authority hashes remain exact; dated input bytes are retained through the existing historical-test reference mechanism.

## Usage, history and boundaries

[Sanitized native audit](NATIVE-AUDIT.json): original **218 model rows, 179 receipt files, 251 budget records and 18 provider approvals** remain exact. All old case, audit, access, requirement, working-brief and conversation records remain. Only one local navigation case was added; **zero model requests** ran. Native configuration12 and runtime116 remain current with zero active operations/writer leases. Live public reads, collection, discovery, search, mailbox and external actions remain disabled. Collection and case-delivery workers remain stopped. No model allowance, role, provider approval or authoritative requirement was changed. Private database snapshots and credentials remain outside the repository.

Required architecture/status/runbook and shared About/Settings/AI Project Brief guide are synchronized. [Scope](SCOPE.md), [exact predecessors](BEFORE-SHA256.json), [reviewable diff](CHANGE.patch) and [source hashes](SOURCE-SHA256.json) record this bounded successor. No proposal, brand, locked course material, export or deployment changed.

No navigation repair remains pending. PR-040 is intentionally an unprepared navigation-only saved request. Historical unknown usage and genuine failures remain unchanged; this audit grants no AI retry, supplier collection/contact, purchase, external sharing or deployment authority. External company websites and dedicated resource readers retain their intended behavior and were not visited as live collection.

Local browser evidence: [inline new case](/Users/moe/.codex/visualizations/2026/10/27/saqr-inline-navigation/final-inline-entry.png), [first Send in the same panel](/Users/moe/.codex/visualizations/2026/10/27/saqr-inline-navigation/first-send.png), [original completed Brief in the same panel](/Users/moe/.codex/visualizations/2026/10/27/saqr-inline-navigation/saved-brief-inline.png).
