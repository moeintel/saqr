"""Small background worker for outbound delivery and restart recovery."""

from __future__ import annotations

import argparse
import os
import time
from pathlib import Path

from saqr.integrations.mailbox.configured import ConfiguredMailbox
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository
from saqr.workflows.recovery import recover
from saqr.workflows.case_flow import CaseFlow


ROOT = Path(__file__).parents[3]


def _require_worker_workspace():
    from saqr.controls.local_workspace import SELECTION
    if os.getenv(SELECTION):
        raise RuntimeError('Background workers are disabled for the confirmed local buyer workspace.')


def _open_flow() -> CaseFlow:
    _require_worker_workspace()
    database = Database(os.getenv("SAQR_DATABASE_PATH", ROOT / "var" / "saqr.db"))
    database.migrate()
    repository = CaseRepository(database)
    mailbox = ConfiguredMailbox(repository,os.getenv("SAQR_MAILBOX_PATH", ROOT / "var" / "mailbox"))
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
    import signal
    previous={sig:signal.getsignal(sig) for sig in (signal.SIGTERM,signal.SIGINT)}
    try:_run()
    finally:
        for sig,handler in previous.items():signal.signal(sig,handler)


def _run() -> None:
    _require_worker_workspace()
    parser = argparse.ArgumentParser(description="Run the Saqr durable-workflow worker")
    parser.add_argument("--once", action="store_true", help="Process current work then exit")
    parser.add_argument('--mode', choices=['cases','collection','retrieval','research'], default='cases')
    parser.add_argument('--queued',action='store_true',help='Run only approved saved collection jobs; creates no recurring jobs')
    parser.add_argument('--job-id', help='Explicit approved collection job; collection mode never opens a mailbox')
    parser.add_argument("--interval", type=float, default=2.0, help="Polling interval in seconds")
    args = parser.parse_args()
    from saqr.controls.shutdown import install_worker_shutdown
    from saqr.controls.operations import RuntimeControl
    if args.mode=='research':
        if not args.queued or args.job_id:parser.error('Research recovery requires --queued; it admits no new runs')
        # Research recovery constructs no mailbox and never enters delivery recovery.
        from saqr.storage.database import read_json,utc_now
        database=Database(os.getenv('SAQR_DATABASE_PATH',ROOT/'var'/'saqr.db'));database.migrate()
        stopping=install_worker_shutdown(database)
        flow=CaseFlow(CaseRepository(database),mailbox=None).research
        while not stopping.is_set():
            row=database.fetch_one("SELECT case_id FROM market_research WHERE status IN ('queued','running') AND json_extract(state_json,'$.unified.version')=2 AND (lease_until IS NULL OR lease_until<=?) ORDER BY updated_at LIMIT 1",(utc_now(),))
            result=flow.drive(row['case_id']) if row else {'status':'idle'}
            if args.once:return
            time.sleep(max(.1,args.interval))
        RuntimeControl(database).wait_drained()
        return
    if args.mode == 'retrieval':
        from saqr.workflows.embedding_build import EmbeddingBuilds
        if bool(args.job_id)==bool(args.queued):parser.error('Retrieval mode requires exactly one of --job-id or --queued')
        database=Database(os.getenv('SAQR_DATABASE_PATH',ROOT/'var'/'saqr.db'));database.migrate()
        stopping=install_worker_shutdown(database)
        builds=EmbeddingBuilds(database)
        while not stopping.is_set():
            ident=builds.next_job() if args.queued else args.job_id
            result=builds.step(ident) if ident else {'status':'idle','reason':'No explicitly approved finite local build is queued'}
            if args.once or (not args.queued and result['status'] not in {'queued','running'}):
                print(result);return
            time.sleep(max(0.1,args.interval))
        RuntimeControl(database).wait_drained()
        return
    if args.mode == 'collection':
        from saqr.workflows.supplier_collection import SupplierCollection
        if bool(args.job_id)==bool(args.queued):parser.error('Collection mode requires exactly one of --job-id or --queued')
        database=Database(os.getenv('SAQR_DATABASE_PATH',ROOT/'var'/'saqr.db'));database.migrate()
        stopping=install_worker_shutdown(database)
        collection=SupplierCollection(database)
        while not stopping.is_set():
            ident=collection.next_job() if args.queued else args.job_id
            result=collection.step(ident) if ident else {'status':'idle','reason':'No approved recorded collection job is queued'}
            if args.once or (not args.queued and result['status'] not in {'queued','running'}):
                print(result);return
            time.sleep(max(0.1,args.interval))
        RuntimeControl(database).wait_drained()
        return
    if args.queued or args.job_id:parser.error('Collection flags require --mode collection')
    workflow = _open_flow()
    stopping=install_worker_shutdown(workflow.repository.database)
    if args.once:
        print(run_once(flow=workflow))
        return
    while not stopping.is_set():
        run_once(flow=workflow)
        time.sleep(max(.1,args.interval))
    RuntimeControl(workflow.repository.database).wait_drained()


if __name__ == "__main__":
    run()
