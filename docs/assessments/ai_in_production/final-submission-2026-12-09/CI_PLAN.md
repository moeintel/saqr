# First hosted validation

The source baseline has no hosted CI run for this commit. The proposed workflow is manual-only and does not run on push or pull requests. It uses source-pinned official actions, Node22.22.3, the existing verified-engine Dockerfile and the full backend suite in a network-disabled container. It uploads only local validation output and publishes no image or deployment. No private workspace or provider secret is mounted.

The first run requires applying/publishing the workflow and approving one hosted run, with a 75-minute maximum. Any runner, dependency, architecture or portability failure must be retained and resolved explicitly before claiming a CI pass. The Linux arm64 receipt is not a hosted amd64 result.
