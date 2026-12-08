# Local container deployment

## DEP-07 TSV output config · follow-up source candidate, 7 December 2026

The engine-only runtime copy omitted Tesseract's `configs/tsv` output file. The follow-up adds exactly that file from the same hash-checked 5.5.3 compiler stage to the runtime's existing `TESSDATA_PREFIX`; the reader already requests it. No distribution CLI, new dependency, Python lock, reader logic or reading format is added. The build's COPY fails if the source config is missing. The unchanged offline smoke and OCR regressions remain the operational acceptance checks.

[Implementation status](../docs/implementation-status.md) records the exact final-image failure and read-only mounted-file control. The one-file control is diagnostic evidence; the corrected production/verification recipe still needs fresh builds and the same checks after approval. Preserve prior failed images and all saved readings. No application activation, ledger closure or independent quality claim follows from this candidate.


## DEP-07 Linux engine pin · source candidate, 7 December 2026

The follow-up candidate replaces the distribution Tesseract CLI with a source-built 5.5.3 binary from the SHA-256-checked upstream archive. A separate compiler stage supplies only that executable to the runtime; runtime packages supply Leptonica, archive, C++ and OpenMP libraries plus the existing English data. The build rejects an unexpected engine version or English-data hash. PDFium, Python locks, the bounded reader and its reading format remain unchanged. OS dependency repositories are still mutable; retain the tested image ID, binary/data hashes and package manifest.

The exact Linux failure, identical-input control and 107 passing existing checks are recorded in [Implementation status](../docs/implementation-status.md). Those checks used a disposable engine-only control. This proposed production/verification recipe still requires fresh exact-image builds, offline smoke and regression checks after approval. Runtime startup and queries download nothing. No service activation, saved-source reread, ledger closure or unfamiliar-source qualification follows from this candidate.


## DEP-07 container OCR candidate · 7 December 2026

The bounded source candidate adds the existing locked `pypdfium2==5.15.2` dependency and Debian Tesseract/English data to the runtime image. The build calls the existing engine-identity check after installation. Runtime startup and document queries download nothing. Reader logic, source review, finite bounds, financial HOLD and native operating permissions retain their existing contracts.

This source candidate has no Linux image qualification yet. After approval, build production and verification targets for an explicit platform, retain their immutable IDs and actual OS/package/engine/data identities, then run `deploy/verify_ocr.py` against the production image with network disabled, a read-only root and temporary scratch space. Run the existing OCR/source-authority tests against the verification image using only a source-only test bundle, never the private checkout/runtime tree. Reject skipped required OCR checks. Keep the live localhost service and its stores outside these containers.

A passing local Linux arm64 image check closes only that image's prerequisite and bounded synthetic-operation subcheck. Receiving hosts/platforms, target MoVA image capability, unfamiliar-source completeness and independent human quality remain open under DEP-07. No master-checklist completion or UI publication is part of this source candidate. OS repository contents are not fully frozen; retain the exact tested image ID and package manifest rather than assuming identical rebuilds.


## Current container source and unclosed qualification · 5 December 2026

The [5 December v3 status companion](../docs/reference/fall-2026-software-status-2026-12-05/index.html) records the six approved repairs and seven remaining groups across 17 delivery/evaluation areas. The container now invokes `saqr-api --container`: it shares native drain, process-owner and bounded shutdown handling, binds on the container interface, and refuses personal local-login/workspace modes. Production OIDC rejects `SAQR_COOKIE_SECURE=false` before opening or migrating storage. Real HTTPS, identity-provider, secret and target-host qualification remain separate.

The finite build-context allowlist now includes the current approved v0.10 / Architecture r1 and status/publication targets, including the [paired proposal/status reading package](../docs/exports/fall-2026-status-2026-12-05/EXPORT.json). Private stores, keys and unrelated history remain excluded. The Docker daemon was stopped during this review, so source/process/publication checks establish no exact-image build, image-level blocked-provider/worker shutdown or deployment result. Build and qualify that exact image before selecting it for an approved host. Stock-image OCR is unavailable without the separately approved PDFium/Tesseract engine/data prerequisites; the optional macOS installation does not qualify it here.

The retained ordinary buyer profile still blocks finite Engagement creation, its `clarification` model task and new price analysis. These repairs do not widen that profile, enable services or change the locked sourcing architecture. The [26 November closeout](../docs/refactor-closeout.json) and dated sections below retain their own source, acceptance and publication scope.

## Release Gate 08 exact source and proposal boundary · 25 November 2026

The user-accepted bounded offline core is source manifest `503028cedc7a28e9e5e4b18cccf100e530555811f093dee08af8753c424c4274`, preserved at completed local checkpoint `c3c8b5a0d6375ff558c65ef46f765d53012d76c0`; its parent and unchanged main are `16152915742f0875ce074142a512823e167476b6`. The checkpoint contains exactly 131 source/test/support/guide paths. Same-source engineering evidence is 4,458 backend passes with two existing skips, 1,425 frontend passes, syntax/check and isolated build, plus 126 Gate08 native TXT/PDF/DOCX validity/charge checks. C1 and B1/B2 are corrected bounded engineering controls; R5 is bounded engineering correctness, not measured total operating cost. Bounded offline user acceptance and the one local source-only checkpoint are complete. Independent academic/operational validation remains unestablished. Gate09 editorial wording adoption is approved under the [actual adoption receipt](../docs/governance/fall-2026-successor-v0.10/APPROVAL.json); the exact manuscript retains its pre-adoption preparation status as dated history. Publication requires separate explicit approval. Earlier dated candidate or pending-acceptance wording below is retained history and does not supersede this bounded acceptance record. The v0.10 source and original frozen methods are distinct from publication: the original PDF/native reader remains until approved successor design/export synchronization. Dated predecessor sections below retain the authority and evidence they described at that date; the successor source/adoption receipt governs current editorial wording. F33 real-data inventory and F47/F48 canonical commodity/pricing foundations are not started; future live engagement, independent studies and target-host acceptance remain unverified. No runtime cutover follows. Old writable binaries remain unsupported after successor monetary/accounting writes; preserve successor-capable inspection and lossless roll-forward.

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

The image starts the native `saqr-api --container` entrypoint, which constructs `create_app` only after its container/identity checks and installs the shared shutdown handler. It imports the copied backend source through `PYTHONPATH` so migrations and repository-relative configuration, assessment and evaluation resources resolve inside `/app`. Runtime data and local credentials are excluded from the build context; the image creates empty runtime directories, and Compose mounts the existing `var/` directory. Back up that directory before using real saved records. The API port is published on host loopback only.

Document navigation packages the root course map and the specific source/asset files listed in `backend/src/saqr/api/documentation-files.json`. The build-context rules admit those files explicitly; they do not include private runtime folders or the whole history tree. Source responses use the existing authenticated API boundary, while legacy PDF and image URLs retain their paths through the same finite publisher. Relative web aliases require the explicitly admitted originals in `docs/exports/` and `brand/`; copy those files with the web tree.

Development authentication still accepts only loopback requests. Docker bridge clients do not gain a development identity. Authenticated container use requires the existing OIDC settings passed explicitly to the API container, with `SAQR_ENV=production`, `SAQR_AUTH_MODE=oidc`, `SAQR_COOKIE_SECURE=true`, issuer, client ID/secret and an HTTPS redirect URI. Insecure production OIDC cookie settings fail before storage opens. Do not bypass this boundary to make a container test pass. Health and startup checks can run without an authenticated user; real OIDC/TLS and external integrations remain separate release checks.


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
