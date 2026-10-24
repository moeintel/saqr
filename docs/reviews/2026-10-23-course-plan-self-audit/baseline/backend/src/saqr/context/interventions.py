"""Record controller requests and their bounded results."""

from __future__ import annotations

from typing import Any

from saqr.storage.database import json_text, utc_now
from saqr.storage.repository import CaseRepository, new_id


def record_intervention(
    repository: CaseRepository,
    *,
    case_id: str,
    action_id: str | None,
    response: str,
    reason: str,
    assessment: dict[str, Any],
    result: dict[str, Any],
) -> str:
    intervention_id = new_id("intervention")
    with repository.database.transaction() as connection:
        connection.execute(
            """INSERT INTO interventions(
                id,case_id,action_id,response,reason,assessment_json,result_json,created_at
            ) VALUES (?,?,?,?,?,?,?,?)""",
            (intervention_id, case_id, action_id, response, reason, json_text(assessment), json_text(result), utc_now()),
        )
        repository._audit(connection, case_id, "Adaptive Context Controller", "intervention_recorded", {"intervention_id": intervention_id, "response": response})
    return intervention_id
