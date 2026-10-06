# Saqr repository migration record

Recorded: 6 October 2026

## Authorization

The user approved a private `MoeIntel/saqr` repository and the dedicated local folder `/Users/moe/Desktop/MoeIntel/02 UNIVERSITY/Saqr` after reviewing the bounded migration plan.

## Applied scope

1. Preserve the tracked history of the former `AIBrain_2026_Fall/SAQR` subtree as the new repository history.
2. Make the new private repository the active source for application code, current proposal copies, governance records, official exports and locked brand assets.
3. Preserve the local `.env` and runtime state as ignored local files without publishing credentials or buyer data.
4. Leave academic history and historical review prototypes frozen in `AIBrain_2026_Fall` and replace the former active subtree with a repository pointer.
5. Update repository-relative operating paths and verify the standalone application before retiring the old runtime.

## Exclusions

- No product redesign, feature, model routing, research method or architecture change.
- No proposal, research-question, agent-role or assessment-content change.
- No API key, database, mailbox or runtime record committed to Git.
- No rewrite of historical StudyBook reviews or archives.

## Verification

- Backend package/syntax and tests: passed, 44 tests with one dependency deprecation warning.
- Web syntax, tests and build: passed, 17 tests.
- NLP development-fixture runner: completed; generated timestamp-only output was not committed.
- API health from the new checkout: passed; SQLite, sandbox mailbox and configured IFM/K2 model reported healthy while external actions remained disabled.
- Live intake boundary: returned `Powered by K2`, produced a validated proposal and created no case before buyer confirmation.
- Current proposal and the three active brand assets match their locked SHA-256 values.
- System evaluation runner: blocked by an existing fixture incompatibility because its staged-message payload omits the now-required `subject`. No workflow behavior was changed under this repository-only approval.
