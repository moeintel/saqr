"""Create stable action records before execution."""

from __future__ import annotations

from typing import Any

from saqr.storage.database import json_text, utc_now
from saqr.storage.repository import CaseRepository, new_id


def record_action(
    repository: CaseRepository,
    *,
    case_id: str,
    action_type: str,
    actor_role: str,
    input_data: dict[str, Any],
    authority_check: str,
    idempotency_key: str,
    supplier_id: str | None = None,
    status: str = "proposed",
) -> str:
    case = repository.require_case(case_id)
    action_id = new_id("action")
    with repository.database.transaction() as connection:
        existing = connection.execute(
            "SELECT id FROM actions WHERE idempotency_key=?", (idempotency_key,)
        ).fetchone()
        if existing:
            return str(existing[0])
        connection.execute(
            """INSERT INTO actions(
                id,case_id,supplier_id,action_type,actor_role,status,input_json,output_json,
                authority_check,requirement_version,idempotency_key,created_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                action_id,
                case_id,
                supplier_id,
                action_type,
                actor_role,
                status,
                json_text(input_data),
                "{}",
                authority_check,
                case["active_requirement_version"],
                idempotency_key,
                utc_now(),
            ),
        )
    return action_id


def complete_action(repository: CaseRepository, action_id: str, *, status: str, output: dict[str, Any]) -> None:
    repository.database.execute(
        "UPDATE actions SET status=?, output_json=?, completed_at=? WHERE id=?",
        (status, json_text(output), utc_now(), action_id),
    )
