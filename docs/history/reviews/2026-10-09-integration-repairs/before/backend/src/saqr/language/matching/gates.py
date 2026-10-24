"""Mandatory-condition evaluation with explicit unknowns."""

from __future__ import annotations

from typing import Any
from decimal import Decimal, InvalidOperation

from saqr.domain.models import GateResult, GateStatus


def evaluate_gate(requirement: dict[str, Any], actual: Any, evidence_id: str | None = None) -> GateResult:
    expected = requirement.get("value")
    label = requirement.get("label", requirement["key"])
    if actual is None:
        return GateResult(requirement["key"], label, GateStatus.UNKNOWN, expected, None, "No supported value is available", evidence_id)

    operator = requirement.get("operator", "equals")
    passed = False
    if operator == "equals":
        passed = str(actual).casefold() == str(expected).casefold()
    elif operator in {"lte", "gte"}:
        try:
            actual_number, expected_number = Decimal(str(actual)), Decimal(str(expected))
            if not actual_number.is_finite() or not expected_number.is_finite():
                raise InvalidOperation
        except (InvalidOperation, ValueError):
            return GateResult(requirement["key"], label, GateStatus.UNKNOWN, expected, actual, "Supported numeric values are required for this comparison", evidence_id)
        passed = actual_number <= expected_number if operator == "lte" else actual_number >= expected_number
    elif operator == "contains":
        passed = str(expected).casefold() in str(actual).casefold()
    elif operator == "true":
        confirmed = actual if isinstance(actual, bool) else None
        if isinstance(actual, str):
            confirmed = {"true": True, "yes": True, "false": False, "no": False}.get(actual.strip().casefold())
        if confirmed is None:
            return GateResult(requirement["key"], label, GateStatus.UNKNOWN, expected, actual, "A confirmed yes/no answer is required", evidence_id)
        passed = confirmed

    status = GateStatus.PASS if passed else GateStatus.FAIL
    explanation = f"Actual value {actual!r} {'meets' if passed else 'does not meet'} {operator} {expected!r}"
    return GateResult(requirement["key"], label, status, expected, actual, explanation, evidence_id)
