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


ROOT = Path(__file__).parents[3]


def run_once() -> dict:
    database = Database(os.getenv("SAQR_DATABASE_PATH", ROOT / "var" / "saqr.db"))
    database.migrate()
    repository = CaseRepository(database)
    mailbox = SandboxMailbox(os.getenv("SAQR_MAILBOX_PATH", ROOT / "var" / "mailbox"))
    return recover(repository, mailbox)


def run() -> None:
    parser = argparse.ArgumentParser(description="Run the Saqr durable-workflow worker")
    parser.add_argument("--once", action="store_true", help="Process current work then exit")
    parser.add_argument("--interval", type=float, default=2.0, help="Polling interval in seconds")
    args = parser.parse_args()
    if args.once:
        print(run_once())
        return
    while True:
        run_once()
        time.sleep(args.interval)


if __name__ == "__main__":
    run()
