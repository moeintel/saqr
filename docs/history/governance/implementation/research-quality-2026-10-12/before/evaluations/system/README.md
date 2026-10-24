# AI in Production local replay

This runner exercises the real repository, workflow, event, outbox, restart, backup and transaction paths using labelled development fixtures.

Run from the repository root:

```bash
PYTHONPATH=backend/src backend/.venv/bin/python evaluations/system/run.py
```

The output separates system processing time from supplier waiting time. Supplier waiting time is unmeasured because no real supplier was contacted.
