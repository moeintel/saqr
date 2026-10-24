"""Controlled local replay for the AI in Production package."""

from __future__ import annotations

import json
import argparse
import resource
import statistics
import sqlite3
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path

from saqr.integrations.mailbox.sandbox import SandboxMailbox
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository
from saqr.workflows.case_flow import CaseFlow
from saqr.workflows.outbox import deliver_pending, reconcile_uncertain, stage_message


ROOT = Path(__file__).parent


def percentile(values: list[float], proportion: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, round((len(ordered) - 1) * proportion))]


def main(*, output_path: Path | None = None) -> None:
    case_count = 25
    started = time.perf_counter()
    latencies: list[float] = []
    duplicate_results = 0
    with tempfile.TemporaryDirectory(prefix="saqr-system-eval-") as directory:
        root = Path(directory)
        database = Database(root / "saqr.db")
        database.migrate()
        repository = CaseRepository(database)
        flow = CaseFlow(repository)
        mailbox = SandboxMailbox(root / "mailbox")
        staged: list[str] = []
        for index in range(case_count):
            case_started = time.perf_counter()
            case_id = flow.create_development_scenario()
            event = {"event_id": f"reply-{index}", "event_type": "supplier_reply", "payload": {"fixture": True}}
            flow.process_event(case_id, **event)
            if flow.process_event(case_id, **event)["status"] == "duplicate_ignored":
                duplicate_results += 1
            supplier_id = repository.suppliers(case_id)[0]["id"]
            intent_key = f"fixture-send-{index}"
            stage_message(repository, case_id=case_id, supplier_id=supplier_id, intent_key=intent_key,
                          payload={"subject": "Development fixture clarification",
                                   "body": "Development replay only. Please confirm the current quoted terms."})
            staged.append(intent_key)
            latencies.append((time.perf_counter() - case_started) * 1000)

        queue_depths = [len(repository.database.fetch_all("SELECT id FROM outbox WHERE status='pending'"))]
        while repository.database.fetch_one("SELECT id FROM outbox WHERE status='pending'"):
            deliver_pending(repository, mailbox, limit=5)
            queue_depths.append(len(repository.database.fetch_all("SELECT id FROM outbox WHERE status='pending'")))

        reopened = CaseRepository(Database(root / "saqr.db"))
        restart_case_count = len(reopened.list_cases())

        backup = root / "backup.db"
        with sqlite3.connect(root / "saqr.db") as source, sqlite3.connect(backup) as destination:
            source.backup(destination)
        restored = CaseRepository(Database(backup))
        restored_case_count = len(restored.list_cases())

        before = len(repository.list_cases())
        try:
            with repository.database.transaction() as connection:
                connection.execute("DELETE FROM cases")
                raise RuntimeError("deliberate rollback check")
        except RuntimeError:
            pass
        rollback_preserved = len(repository.list_cases()) == before

        elapsed = time.perf_counter() - started
        result = {
            "evaluated_at": datetime.now(UTC).isoformat(timespec="seconds"),
            "data_label": "development_fixture",
            "runtime_model": "not_used_structured_replay",
            "declared_load": {"cases": case_count, "execution": "single_process_local", "supplier_waiting_time_seconds": None},
            "processing": {
                "elapsed_seconds": round(elapsed, 4),
                "cases_per_second": round(case_count / elapsed, 4),
                "case_latency_ms_p50": round(statistics.median(latencies), 4),
                "case_latency_ms_p95": round(percentile(latencies, 0.95), 4),
                "peak_resident_memory_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024), 4),
                "database_bytes": (root / "saqr.db").stat().st_size,
            },
            "queue": {"initial_depth": queue_depths[0], "depth_after_each_batch": queue_depths[1:], "batch_size": 5},
            "reliability": {
                "duplicate_events_ignored": duplicate_results,
                "restart_case_count": restart_case_count,
                "backup_restored_case_count": restored_case_count,
                "rollback_preserved_cases": rollback_preserved,
                "uncertain_sends_remaining": len(reconcile_uncertain(repository, mailbox)),
            },
            "cost": {"model_calls": 0, "model_cost": "0", "mailbox": "local_sandbox"},
            "claim_limit": "Local structured replay only; no external deployment, provider load or supplier waiting time was measured.",
        }
    output = output_path if output_path is not None else ROOT / "results" / "local_replay_results.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the labelled local Production replay")
    parser.add_argument("--output", type=Path, help="Save verification output separately from published results")
    main(output_path=parser.parse_args().output)
