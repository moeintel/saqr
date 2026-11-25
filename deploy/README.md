# Local container deployment

## R5 candidate financial-write compatibility · 24 November 2026

**Source candidate, pending final acceptance; no deployment authorized.** A fully received data-only Brief function frame remains terminal under its existing declared provider contract; unrelated tool frames, fragments and nonterminal usage remain held. The [architecture](../docs/architecture.md#r5-operating-accounting-candidate--24-november-2026), [status](../docs/implementation-status.md#r5-operating-accounting-candidate--24-november-2026) and [runbook](../docs/runbook.md#r5-operating-accounting-candidate--24-november-2026) define one `operating-aed-exact-v1` contract. New financial authority is an exact ASCII string (4,096 raw characters; 512 normalized digits; input exponent ±1,000,000); exact operations are bounded to 512 working digits and exponent ±1,000,128. Original role limits remain, with no universal Research/collection rate floor. Research retains one final six-place ceiling. Over-limit results are unsupported/HOLD, never zero or rounded authority.

Existing transactions/audit/state bind each attempt to original case, policy digest and rates. Receipts, unknown charges and exact overruns survive interruption/restart. Historical unsupported raw configuration stays inspectable but cannot initiate paid work. No schema, migration, dependency, model configuration, repricing or frozen-asset change is part of this candidate.

After successor Money or operating-policy writes, the recovery boundary is **successor-capable inspection and reviewed lossless roll-forward only**. An old binary must not write the upgraded financial store, even with provider dispatch disabled. Keep coordinated DB/receipt/owner-proof backups; never overwrite later charges with an older backup. Earlier rollback rehearsal records below retain their historical scope and do not authorize old writable code against successor data. A source-only checkpoint establishes no deployment, historical-data cleanliness or live-action permission.

Build once from the repository root, then select that exact local image for both
services. Compose refuses to start without `SAQR_IMAGE` and never pulls or builds
an unverified replacement.

```bash
docker build --target production -f deploy/Dockerfile -t saqr-accounting:local .
export SAQR_IMAGE=$(docker image inspect saqr-accounting:local --format '{{.Id}}')
docker compose -f deploy/docker-compose.yml config
docker compose -f deploy/docker-compose.yml up
```

This starts the API and recovery worker with shared local state under `var/`.
The API and worker must use the same validated image ID. Verification and history
checks below must pass before starting against saved product data. Stop both
existing writers and make a consistent backup first.

This configuration is an operating artifact for local verification. It is not an external deployment, does not provide production authentication/TLS, and keeps supplier communication in the filesystem sandbox.

The image starts the `create_app` factory. It imports the copied backend source through `PYTHONPATH` so migrations and repository-relative configuration, assessment and evaluation resources resolve inside `/app`. Runtime data and local credentials are excluded from the build context; the image creates empty runtime directories, and Compose mounts the existing `var/` directory. Back up that directory before using real saved records. The API port is published on host loopback only.

Document navigation packages the root course map and the specific source/asset files listed in `backend/src/saqr/api/documentation-files.json`. The build-context rules admit those files explicitly; they do not include private runtime folders or the whole history tree. Source responses use the existing authenticated API boundary, while legacy PDF and image URLs retain their paths through the same finite publisher. Relative web aliases require the explicitly admitted originals in `docs/exports/` and `brand/`; copy those files with the web tree.

Development authentication still accepts only loopback requests. Docker bridge clients do not gain a development identity. Authenticated container use requires the existing OIDC settings passed explicitly to the API container, with `SAQR_ENV=production`, `SAQR_AUTH_MODE=oidc`, issuer, client ID/secret and redirect URI. Do not bypass this boundary to make a container test pass. Health and startup checks can run without an authenticated user; real OIDC/TLS and external integrations remain separate release checks.


## Patched SQLite runtime for Model Service accounting

The isolated Docker recipe builds SQLite 3.51.3 from its official archive with
pinned SHA-256 `81f5be397049b0cae1b167f2225af7646fc0f82e4a9b3c48c9ea3a533e21d77a`.
The downloaded archive was checked locally; its sqlite3.c SHA3-256 matches the
official 3.51.3 release value. The final Python image loads that library explicitly
and a build assertion checks the actual Python SQLite binding. The app also has
a startup guard. Python image version alone is not a SQLite guarantee.

The base image is pinned to the verified official Python 3.14.3 digest
`sha256:5e59aae31ff0e87511226be8e2b94d78c58f05216efda3b07dbbed938ec8583b`.
SQLite is compiled with FTS5 for the existing source-search migrations. The build
asserts both the Python binding version and creation of an FTS5 table. Runtime
packages use hashed exports of the unchanged `backend/uv.lock`; the verification
stage adds the frozen test packages, and the production target excludes them.
Build tooling and OS packages are not fully frozen, so retain the tested image
ID rather than assuming a future rebuild produces identical bytes.

```bash
docker build --target verification -f deploy/Dockerfile -t saqr-accounting-check:local .
docker run --rm --network none \
  --mount type=bind,src="$PWD",dst=/app,readonly --tmpfs /app/var \
  -w /app/backend saqr-accounting-check:local python -m pytest -p no:cacheprovider
```

The complete source mount supplies the existing test fixtures and controlled
assessment files excluded from production. Test transport is blocked and private
runtime directories are hidden by the temporary mount. Container verification
must confirm the actual API and worker binding, FTS5, migration 030, offline tests
and identical Compose image IDs. These are local checks; OIDC/TLS and any external
activation remain separate release work.

The earlier pre-successor rehearsal used previous source on the patched runtime
with model dispatch disabled; the current R5 financial-write restriction above supersedes that procedure for successor data. Retain the upgraded database and receipt directory so new reported and
unknown calls survive. Never overwrite new usage history with an older backup.


## Execution ownership and restart recovery

API and worker retain their process-lifetime owner locks under the shared private
`var/model-usage-receipts/owners/` directory. Keep these proof files with the database
and receipt archive; never delete or replace a live owner's file. Use the existing
local filesystem/same-host volume arrangement required by SQLite WAL and file
locking. No network filesystem or cross-host ownership coordination is introduced.
The worker now reuses one runtime. Full receipt checks run at startup; normal
polling recovers only indexed unfinished work. Rebuild and validate the changed
image, then select its exact immutable ID for both services as above.

Drain both old writers before the current migrations. Historical open rows without owner
metadata need explicit quiesced review; a timestamp is not sufficient. Current recovery
retains upgraded DB/receipts/ownership proof on successor-capable code with dispatch
disabled. Previous code does not provide successor financial/lifecycle protection;
repair forward before re-enabling model work.


## Current admission and shutdown release

Migration 030 and `controls/operations.py` coordinate local model, collection and cache admission in the same SQLite database. The optional Compose profiles do not authorize new jobs or live controls. All services retain the same immutable `SAQR_IMAGE`; API/worker exit limits are bounded and Compose allows a short outer margin. A forced process exit retains native reservations/receipts and proves no remote cancellation. A failed store may prevent persisting a drain; stop all writers externally and inspect their retained state.

Use the current [upgrade/runbook](../docs/runbook.md#controlled-upgrade-for-migration-030). The isolated `scripts/rehearse_course_runtime.py` checks predecessor-schema migration and DB/receipt restore without reading the private runtime. It refuses an existing restore destination so an older backup cannot overwrite post-upgrade usage. It is not a target-host deployment or an old-binary rollback result. Build and validate the actual candidate image before selecting it for any host.
