"""Evidence access and freshness rules."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from saqr.storage.repository import CaseRepository


class EvidenceService:
    def __init__(self, repository: CaseRepository) -> None:
        self.repository = repository

    def list_for_case(self, case_id: str, supplier_id: str | None = None) -> list[dict[str, Any]]:
        return self.repository.evidence(case_id, supplier_id)

    def reusable_for_case(
        self,
        *,
        source_case_id: str,
        target_case_id: str,
        claim_key: str,
        at_time: datetime | None = None,
    ) -> list[dict[str, Any]]:
        """Return permitted candidates; callers still recheck request conditions."""
        self.repository.require_case(target_case_id)
        now = at_time or datetime.now(UTC)
        candidates = self.repository.evidence(source_case_id)
        reusable: list[dict[str, Any]] = []
        for item in candidates:
            if item["claim_key"] != claim_key or item["confidentiality"] != "reusable":
                continue
            if item["evidence_status"] in {"contradicted", "superseded", "unresolved"}:
                continue
            valid_until = item.get("valid_until")
            if valid_until and datetime.fromisoformat(valid_until) < now:
                continue
            reusable.append(item)
        return reusable

    @staticmethod
    def freshness(item: dict[str, Any], at_time: datetime | None = None) -> str:
        valid_until = item.get("valid_until")
        if not valid_until:
            return "unbounded"
        now = at_time or datetime.now(UTC)
        return "fresh" if datetime.fromisoformat(valid_until) >= now else "stale"
