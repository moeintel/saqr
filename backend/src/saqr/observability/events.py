"""Persist compact operational events without logging protected payloads."""

from __future__ import annotations

from typing import Any

from saqr.storage.repository import CaseRepository


def record(repository: CaseRepository, case_id: str, event_type: str, detail: dict[str, Any]) -> None:
    repository.audit(case_id, "operator", event_type, detail)
