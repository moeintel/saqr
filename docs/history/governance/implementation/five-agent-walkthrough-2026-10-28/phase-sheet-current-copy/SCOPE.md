# Truthful empty/current specialist sheet copy

The parent explicitly authorizes the last two observed saved-page copy corrections in the user's autonomous UI audit. Native proof supplied by the parent: the goal-first case has confirmed_requirement_version2 and four confirmed supplier requirements but no qualification gates; Outreach has zero suppliers/messages/drafts yet says Saved. Read-only source inspection confirms both are unconditional frontend fallback labels.

Before: no qualification gates always selects “Confirm the brief…” despite an existing native confirmation. Outreach with no open inbound review always says Saved, even with no saved correspondence or wording.

After: without gates, the Qualification reminder applies only when unconfirmed. Goal-first uses its native confirmed_requirement_version marker; legacy uses the existing requirements list. Confirmed cases say to review evidence against confirmed requirements. Outreach says Not started with no selected messages or saved proposed/applied rfq/clarification wording. Actual saved messages/wording retain Saved; inbound replies needing review retain Needs review. Supplier selection stays scoped; unrelated, failed, generating or discarded wording is not promoted to saved correspondence.

Affected representations: two presentation branches in working-sheet.js, focused behavior/render tests and this checkpoint. The actual native saved wording array is data.drafts, verified in repository.py and k2-action.js. No source/control/navigation/layout/model/native gate, permission, allowance, record, usage, live action, restart or deployment change. Exact predecessors saved before implementation; parent owns final browser and documentation synchronization.
