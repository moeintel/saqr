"""Mandatory-condition evaluation with explicit unknowns."""

from __future__ import annotations

from typing import Any
from decimal import Decimal, InvalidOperation
from datetime import UTC, datetime

from saqr.domain.models import GateResult, GateStatus
from saqr.domain.validity import clock
from saqr.contracts.money import decimal_string, financial_context, MoneyError


def evaluate_gate(requirement: dict[str, Any], actual: Any, evidence_id: str | None = None, *, as_of=None) -> GateResult:
    expected = requirement.get("value")
    label = requirement.get("label", requirement["key"])
    if requirement.get('valid_until'):
        try:
            valid_until = datetime.fromisoformat(requirement['valid_until'])
            if valid_until.replace(tzinfo=valid_until.tzinfo or UTC) < (as_of or clock()):
                return GateResult(requirement['key'],label,GateStatus.UNKNOWN,expected,actual,'The buyer requirement has expired; review its current applicability',evidence_id)
        except (ValueError,TypeError):
            return GateResult(requirement['key'],label,GateStatus.UNKNOWN,expected,actual,'The requirement validity date needs review',evidence_id)
    if actual is None:
        return GateResult(requirement["key"], label, GateStatus.UNKNOWN, expected, None, "No supported value is available", evidence_id)

    operator = requirement.get("operator", "equals")
    passed = False
    if requirement.get('value_type') == 'text' and not isinstance(actual,str):
        return GateResult(requirement['key'],label,GateStatus.UNKNOWN,expected,actual,'A supported text value is required',evidence_id)
    if requirement.get('value_type') == 'boolean' and not isinstance(actual,bool):
        return GateResult(requirement['key'],label,GateStatus.UNKNOWN,expected,actual,'A supported Boolean value is required',evidence_id)
    if requirement.get('value_type') == 'money':
        try:
            actual_number = decimal_string(actual, usable=True)
            expected_number = decimal_string(expected, usable=True)
            tolerance = decimal_string(requirement['tolerance'], usable=True, nonnegative=True) if requirement.get('tolerance') is not None else Decimal(0)
            with financial_context():
                passed = actual_number <= expected_number + tolerance if operator == 'lte' else actual_number >= expected_number - tolerance if operator == 'gte' else abs(actual_number - expected_number) <= tolerance if operator == 'equals' else None
            if passed is None: raise MoneyError('A supported monetary comparison is required')
        except MoneyError as exc:
            return GateResult(requirement['key'], label, GateStatus.UNKNOWN, expected, actual, str(exc), evidence_id)
    elif operator == "equals" and requirement.get('value_type') != 'number':
        passed = str(actual).casefold() == str(expected).casefold()
    elif operator in {"lte", "gte"} or operator == 'equals' and requirement.get('value_type') == 'number':
        try:
            actual_number, expected_number = Decimal(str(actual)), Decimal(str(expected))
            if not actual_number.is_finite() or not expected_number.is_finite():
                raise InvalidOperation
        except (InvalidOperation, ValueError):
            return GateResult(requirement["key"], label, GateStatus.UNKNOWN, expected, actual, "Supported numeric values are required for this comparison", evidence_id)
        tolerance = Decimal(str(requirement.get('tolerance') or 0))
        passed = actual_number <= expected_number + tolerance if operator == 'lte' else actual_number >= expected_number - tolerance if operator == 'gte' else abs(actual_number - expected_number) <= tolerance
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
    if requirement.get('value_type') == 'money':
        explanation += f"; currency {requirement.get('currency') or 'unresolved'}" + (f" / {requirement['unit']}" if requirement.get('unit') else '')
    if requirement.get('tolerance') is not None:
        explanation += f" with absolute tolerance {requirement['tolerance']} {requirement.get('unit') or ''}"
    return GateResult(requirement["key"], label, status, expected, actual, explanation, evidence_id)
