# Local container deployment

From `deploy/`, run `docker compose up --build`. This starts the API and recovery worker with shared local state under `var/`.

This configuration is an operating artifact for local verification. It is not an external deployment, does not provide production authentication/TLS, and keeps supplier communication in the filesystem sandbox.

The image starts the `create_app` factory. It imports the copied backend source through `PYTHONPATH` so migrations and repository-relative configuration, assessment and evaluation resources resolve inside `/app`. Runtime data and local credentials are excluded from the build context; the image creates empty runtime directories, and Compose mounts the existing `var/` directory. Back up that directory before using real saved records. The API port is published on host loopback only.

Development authentication still accepts only loopback requests. Docker bridge clients do not gain a development identity. Authenticated container use requires the existing OIDC settings passed explicitly to the API container, with `SAQR_ENV=production`, `SAQR_AUTH_MODE=oidc`, issuer, client ID/secret and redirect URI. Do not bypass this boundary to make a container test pass. Health and startup checks can run without an authenticated user; real OIDC/TLS and external integrations remain separate release checks.
