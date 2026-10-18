"""Small background worker for outbound delivery and restart recovery."""

from __future__ import annotations

import argparse
import os
import time
from pathlib import Path

from saqr.integrations.mailbox.sandbox import SandboxMailbox
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository
from saqr.workflows.recovery import recover
from saqr.workflows.case_flow import CaseFlow


ROOT = Path(__file__).parents[3]


def _open_flow() -> CaseFlow:
    database = Database(os.getenv("SAQR_DATABASE_PATH", ROOT / "var" / "saqr.db"))
    database.migrate()
    repository = CaseRepository(database)
    mailbox = SandboxMailbox(os.getenv("SAQR_MAILBOX_PATH", ROOT / "var" / "mailbox"))
    return CaseFlow(repository, mailbox=mailbox)


def run_once(*, flow: CaseFlow | None = None) -> dict:
    workflow = flow if flow is not None else _open_flow()
    accounting = 'ready'
    try:
        workflow.model.recover()
    except Exception:
        # Existing outbox/authority controls remain in force; model work blocks.
        accounting = 'blocked'
    return {**recover(workflow.repository, workflow.mailbox, flow=workflow),
            'model_accounting': accounting}


def run() -> None:
    parser = argparse.ArgumentParser(description="Run the Saqr durable-workflow worker")
    parser.add_argument("--once", action="store_true", help="Process current work then exit")
    parser.add_argument('--mode', choices=['cases','collection'], default='cases')
    parser.add_argument('--job-id', help='Explicit approved collection job; collection mode never opens a mailbox')
    parser.add_argument("--interval", type=float, default=2.0, help="Polling interval in seconds")
    args = parser.parse_args()
    if args.mode == 'collection':
        from saqr.workflows.supplier_collection import SupplierCollection
        if not args.job_id: parser.error('Collection mode requires an approved --job-id')
        database=Database(os.getenv('SAQR_DATABASE_PATH',ROOT/'var'/'saqr.db')); database.migrate()
        collection=SupplierCollection(database)
        while True:
            result=collection.step(args.job_id)
            if args.once or result['status'] not in {'queued','running'}:
                print(result); return
            time.sleep(max(0.1,args.interval))
    workflow = _open_flow()
    if args.once:
        print(run_once(flow=workflow))
        return
    while True:
        run_once(flow=workflow)
        time.sleep(args.interval)


if __name__ == "__main__":
    run()
