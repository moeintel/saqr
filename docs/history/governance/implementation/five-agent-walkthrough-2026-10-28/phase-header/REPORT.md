# Truthful specialist requirement metadata

Goal-first specialist headers no longer call an unconfirmed placeholder requirements version **Brief v1**. They show the actual working version and **Requirements not confirmed**. Once confirmation exists, they display the current native requirements version, using the recorded confirmed version only when the current native version is absent. Legacy Brief version labels retain their existing behavior.

The change is confined to metadata in shared `renderAgentHeader` and three focused all-five-role tests. Inline Brief metadata, lobby, saved reports/historical version labels, source controls, permissions and native state are unchanged. [SCOPE.md](SCOPE.md), exact [before hashes](BEFORE-SHA256.json), [isolated diff](CHANGE.patch) and [after hashes](SOURCE-SHA256.json) retain the bounded correction.

**63 focused workspace/research/Brief tests passed**, zero failures, plus syntax checking. New tests cover unconfirmed working v4, confirmed/current native requirements, recorded fallback and unchanged legacy behavior. Root owns actual Codex rendering and final complete checks/build. No native/browser/model/action occurred in this delegated source phase.
