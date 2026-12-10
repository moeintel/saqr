# Reproduce the evaluated software

Use the pinned repository and the existing `README.md`, `backend/README.md`, `docs/runbook.md`, `deploy/README.md` and `docs/handoff/README.txt`. They own the complete configuration, SQLite/FTS5, identity, permission and recovery requirements. No private runtime data, credentials or original owner receipts belong in the submission.

## Fresh fictional demonstration

Run from the pinned source. The demo requires Python with SQLite >=3.51.3 and FTS5; use the documented OCR extra for scanned files.

```bash
uv run --project backend --frozen --extra document-ocr saqr-demo --doctor
SAQR_EVALUATOR_PARENT=$(mktemp -d)
uv run --project backend --frozen --extra document-ocr saqr-demo --workspace "$SAQR_EVALUATOR_PARENT/fictional-demo" --port 4314
```

The native demo uses `UnavailableModelService` and `DisabledSearchAdapter`; it creates an explicitly fictional workspace and opens no buyer store. Preserve the printed workspace path. After a normal stop and proven owner exit, use the same command with `--resume`. Never use the normal application port or private buyer workspace for this rehearsal.

## Test and deployment evidence

The published manual CI uses the existing pinned Docker verification target, with no network in the test container. The exact hosted run receipt determines the CI result. A current receiving-professor-Mac installation remains unverified. Linux arm64 OCR receipts apply only to their named 8 December images; they are not a new target-host or amd64 certificate. No GPU deployment is included in the fictional demo.
