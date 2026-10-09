"""Mandatory-condition evaluation with explicit unknowns."""

from __future__ import annotations

from typing import Any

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
    elif operator == "lte":
        passed = float(actual) <= float(expected)
    elif operator == "gte":
        passed = float(actual) >= float(expected)
    elif operator == "contains":
        passed = str(expected).casefold() in str(actual).casefold()
    elif operator == "true":
        passed = bool(actual)

    status = GateStatus.PASS if passed else GateStatus.FAIL
    explanation = f"Actual value {actual!r} {'meets' if passed else 'does not meet'} {operator} {expected!r}"
    return GateResult(requirement["key"], label, status, expected, actual, explanation, evidence_id)
