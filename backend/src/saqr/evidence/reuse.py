"""Find internal knowledge that is permitted and safe to reconsider.

Reuse returns candidates, never current truth. Every candidate carries its
freshness and condition checks so the workflow can re-ground it for the new
request before using it.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from saqr.storage.repository import CaseRepository


def find_reusable_knowledge(repository: CaseRepository, case_id: str, *, category=None, jurisdiction=None) -> list[dict[str, Any]]:
    case = repository.require_case(case_id)
    rows = repository.database.fetch_all(
        """
        SELECT e.id,e.claim_key,e.claim_type,e.value_json,e.evidence_status,e.source_label,
               e.passage,e.scope,e.observed_at,e.valid_until,e.version,e.confidentiality,
               s.name AS supplier_name,s.identity_key,c.id AS source_case_id,c.category,c.jurisdiction
        FROM evidence e
        LEFT JOIN suppliers s ON s.id=e.supplier_id
        JOIN cases c ON c.id=e.case_id
        WHERE e.case_id<>?
          AND e.confidentiality='reusable'
          AND e.evidence_status IN ('supported','supplier_stated')
          AND c.category=?
          AND c.jurisdiction=?
          AND (c.data_label='development_fixture')=?
          AND (s.id IS NULL OR s.data_label<>'development_fixture' OR ?=1)
        ORDER BY e.observed_at DESC
        """,
        (case_id, category or case["category"], jurisdiction or case["jurisdiction"],int(case["data_label"]=="development_fixture"),int(case["data_label"]=="development_fixture")),
    )
    candidates: list[dict[str, Any]] = []
    for row in rows:
        if not repository.allows_case(row["source_case_id"]):
            continue
        valid_until = row.get("valid_until")
        try:
            expiry = datetime.fromisoformat(valid_until) if valid_until else None
            fresh = expiry is None or expiry.replace(tzinfo=expiry.tzinfo or UTC) >= datetime.now(UTC)
        except (TypeError, ValueError):
            fresh = False
        candidates.append(
            {
                **repository._decode_json_fields(row, "value_json"),
                "fresh": fresh,
                "relevant": True,
                "request_conditions_match": False,
                "usage": "candidate_only_recheck_required",
                "current_claim": False,
                "disclosure": "internal_buyer_only",
            }
        )
    return candidates
