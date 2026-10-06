"""Transactional outbound intent and uncertain-send reconciliation."""

from __future__ import annotations

from typing import Any

from saqr.integrations.mailbox.sandbox import SandboxMailbox
from saqr.storage.database import json_text, read_json, utc_now
from saqr.storage.repository import CaseRepository, new_id


def stage_message(
    repository: CaseRepository,
    *,
    case_id: str,
    supplier_id: str,
    intent_key: str,
    payload: dict[str, Any],
) -> str:
    repository.require_supplier(case_id, supplier_id)
    now = utc_now()
    with repository.database.transaction() as connection:
        existing = connection.execute("SELECT id FROM outbox WHERE intent_key=?", (intent_key,)).fetchone()
        if existing:
            return str(existing[0])
        outbox_id = new_id("outbox")
        connection.execute(
            """INSERT INTO outbox(
                id,case_id,supplier_id,intent_key,payload_json,status,created_at,updated_at
            ) VALUES (?,?,?,?,?,'pending',?,?)""",
            (outbox_id, case_id, supplier_id, intent_key, json_text(payload), now, now),
        )
        repository._audit(connection, case_id, "workflow", "outbound_intent_saved", {"intent_key": intent_key})
    return outbox_id


def deliver_pending(repository: CaseRepository, mailbox: SandboxMailbox, *, limit: int = 20) -> list[dict[str, Any]]:
    rows = repository.database.fetch_all(
        "SELECT * FROM outbox WHERE status='pending' ORDER BY created_at LIMIT ?", (limit,)
    )
    results: list[dict[str, Any]] = []
    for row in rows:
        payload = read_json(row["payload_json"], {})
        result = mailbox.send(intent_key=row["intent_key"], payload=payload)
        now = utc_now()
        if result["status"] == "sent":
            status, uncertain = "sent", 0
        else:
            status, uncertain = "uncertain", 1
        repository.database.execute(
            """UPDATE outbox SET status=?, uncertain=?, provider_id=?, attempt_count=attempt_count+1,
               updated_at=? WHERE id=?""",
            (status, uncertain, result.get("provider_id"), now, row["id"]),
        )
        results.append({"intent_key": row["intent_key"], **result})
    return results


def reconcile_uncertain(repository: CaseRepository, mailbox: SandboxMailbox) -> list[dict[str, Any]]:
    rows = repository.database.fetch_all("SELECT * FROM outbox WHERE status='uncertain'")
    results: list[dict[str, Any]] = []
    for row in rows:
        result = mailbox.reconcile(intent_key=row["intent_key"])
        if result["status"] == "sent":
            repository.database.execute(
                "UPDATE outbox SET status='sent', uncertain=0, provider_id=?, updated_at=? WHERE id=?",
                (result.get("provider_id"), utc_now(), row["id"]),
            )
        results.append({"intent_key": row["intent_key"], **result})
    return results
