# Local container deployment

From `SAQR/deploy/`, run `docker compose up --build`. This starts the API and recovery worker with shared local state under `SAQR/var/`.

This configuration is an operating artifact for local verification. It is not an external deployment, does not provide production authentication/TLS, and keeps supplier communication in the filesystem sandbox.
