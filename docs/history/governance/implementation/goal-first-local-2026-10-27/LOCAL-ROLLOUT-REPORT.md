# Local goal-first rollout · completed 27 October 2026

The native app at **http://127.0.0.1:4310** is upgraded through migration **034** and runs operating configuration **12**, with goal-first entry enabled. API, research and retrieval services restarted and local dispatch reopened under the existing Release Owner. The authenticated native readiness check is true. Provider readiness remains unknown; no provider probe or generation ran.

## Completed

1. **Coordinated private backup.** Closed dispatch, verified no active capacity or writer leases, stopped all three existing services and proved their OS owner locks exited. The consistent SQLite backup plus documents, receipts, mailbox and environment contains 623 files / 460,721,698 bytes. The exact candidate source archive contains 10,616 entries / 671,384,455 bytes. All 159 pinned runtime source files were verified inside it. The prior native runtime's 148 pinned source files were reconstructed exactly for rollback. Everything remains in an owner-only private checkpoint outside Git: `/Users/moe/.codex/private/saqr-goal-first-local-20261027-125540`.
2. **Restore and migration rehearsal.** Restored the native backup into a private isolated database with networking disabled and without constructing Model Service. Applied only migrations 031–034. Integrity and foreign keys passed; every existing value in all 96 old tables was preserved. No case was enrolled or woken.
3. **Native migration and bounded activation.** Repeated the same checks on the stopped native store, persisted the OS-owner drain before startup, then created, validated and activated configuration 12. The only configuration-field change is `goal_first_entry: false → true`. Existing profile-update triggers advanced public-index receipt revision, and drain/resume appended native control history; those safeguards were retained, not reset. All business, access and accounting records remain exact.
4. **Restart and browser verification.** Started the same API, research and retrieval roles using the preserved environment and pinned source. Verified authenticated local readiness before and after reopening dispatch. In Codex's browser, the native “New sourcing case” action opens “What are you sourcing?” with a goal and optional files. No case or model request was created for this UI verification. Collection and case/delivery workers remain stopped.

## Native permissions preserved

The initial preflight caught that the local account has Operator and Release Owner responsibility but no Workspace Administrator/configuration-drafting grant. No broader role was added. The existing OS-owner CLI gained a narrow `activate-goal-first` command: strict enable/disable value, current active-config ID and reason; current Operator/Release Owner responsibility, OS-owned private store, current schema, drained state, no active/uncertain capacity or writer leases, and all live gates disabled. It uses the existing versioned validation/activation service and rechecks role, identity, CAS and the exact flag-only change at activation's write boundary. General configuration drafting and browser permissions retain their existing requirements. See [bounded change](BOUNDED-CHANGE.md).

The command also supports disabling new entry through a further reviewed version. It grants no case access, provider-data permission, operating allowance or dispatch resume.

## Preserved state and disabled actions

- All **26 existing cases**, requirements, authority versions, native roles/grants, credentials and source profiles are preserved. No historical case was auto-enrolled or queued.
- All **46 uncertain charge reservations** remain unchanged. Model-call count remains **198**; the rollout created **zero** model calls and zero outbox items. No allowance or original deadline was reset.
- Public reading, collection, live source approval, automatic discovery, retired external search and mailbox sending remain disabled. The native external-actions release remains disabled. No supplier message, purchase, private external sharing, GPU/model experiment or wider deployment occurred.
- Existing retrieval and model settings were preserved. Local readiness is an engineering check; it establishes neither provider inference readiness nor independent sourcing quality.

## Verification

The full backend suite passed **2,032 tests** with three existing warnings. The bounded local activation/research command tests passed **22 tests**. Frontend syntax, **739 tests** and build passed. Final guide/documentation checks and `git diff --check` are recorded in [VERIFICATION.json](VERIFICATION.json). Before-source copies, exact hashes and passing outputs are retained alongside this record; private native contents are not included.

The source-only [earlier delivery report](../goal-first-2026-10-27/FINAL-REPORT.md) remains a dated account of what had not yet been operated at that point. This record completes its local backup, migration, restart and goal-first activation items. Independent quality trials, actual provider/source processing permissions and target-host deployment evidence remain separate future work, with no new execution authority from this rollout.

The updated native app is shown in a new Codex browser tab; the user's existing tabs were retained. The entry modal is left open for the user's next sourcing goal.
