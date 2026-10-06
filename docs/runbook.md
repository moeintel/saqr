# Saqr operating and recovery runbook

## Normal start

1. `cd SAQR/backend && uv sync --all-extras`
2. `uv run saqr-api`
3. In a second terminal, use `uv run saqr-worker --once` for one recovery cycle, or `uv run saqr-worker` for local polling.
4. Check `GET /api/health`; expected external-action status is `disabled` and mailbox is `sandbox`.

## Backup and restore

1. Stop the API and worker so the backup is easy to reason about.
2. Copy `SAQR/var/saqr.db`, `SAQR/var/documents/` and `SAQR/var/mailbox/` together into a timestamped restricted backup directory.
3. Restore those three paths together. Start the API, call `/api/health`, open several cases, and run `uv run pytest ../tests/recovery`.
4. Keep the failed database until the cause and affected actions are understood.

## Failure handling

| Symptom | Meaning | Response |
|---|---|---|
| Document status starts with `unsupported:` | Original file was saved but the parser does not support its type. | Convert through an approved path or add a reviewed parser; do not invent extracted text. |
| Model service unavailable/malformed | No valid structured model result exists. | Keep the case recoverable, retain the error, and retry only after configuration or provider repair. |
| Outbox item is `uncertain` | The provider outcome is not known. | Reconcile provider/sandbox state before retry; never send again blindly. |
| Case is `needs_buyer` | A deadline, authority exception or material ambiguity requires buyer input. | Resolve or explicitly leave incomplete. |
| Comparison is `incomplete` | Too few fully supported comparable offers exist. | Inspect listed unknowns; do not fill missing charges with zero. |

## Rollback

Code rollback uses the prior tested Git revision. Data migrations are forward-only in this initial build, so restore the coordinated backup when database rollback is required. Run the integration, recovery and security tests before resuming actions.

## External action boundary

This repository is configured for a filesystem sandbox mailbox and replay search. Do not add real mailbox/search credentials or contact suppliers without explicit authorization and a destination/mandate review.
