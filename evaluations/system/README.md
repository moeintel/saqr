# AI in Production local replay

This runner exercises the real repository, workflow, event, outbox, restart, backup and transaction paths using labelled development fixtures.

Run from the repository root with a fresh private output path. The default invocation rewrites the published `results/local_replay_results.json`; an explicit output keeps that historical result intact. The runner also overwrites an existing chosen destination, so use a new filename.

```bash
PYTHONPATH=backend/src backend/.venv/bin/python evaluations/system/run.py --output /absolute/private/local-replay-results.json
```

The output separates system processing time from supplier waiting time. Supplier waiting time is unmeasured because no real supplier was contacted.
