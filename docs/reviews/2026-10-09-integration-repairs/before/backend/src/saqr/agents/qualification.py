"""Qualification Agent: apply mandatory requirements before preferences."""

from __future__ import annotations

from typing import Any

from saqr.domain.models import GateStatus
from saqr.language.matching.gates import evaluate_gate


ROLE = "Qualification Agent"
AUTHORITY = "Assess suitability from evidence; never infer unsupported capability."


def qualify_supplier(requirements: list[dict[str, Any]], supported_values: dict[str, Any]) -> dict[str, Any]:
    gates = [evaluate_gate(item, supported_values.get(item["key"])) for item in requirements if item.get("mandatory")]
    if any(gate.status is GateStatus.FAIL for gate in gates):
        status = "failed"
    elif any(gate.status is GateStatus.UNKNOWN for gate in gates):
        status = "unknown"
    else:
        status = "qualified"
    return {
        "role": ROLE,
        "qualification_status": status,
        "gates": [
            {
                "key": gate.key,
                "label": gate.label,
                "status": gate.status.value,
                "expected": gate.expected,
                "actual": gate.actual,
                "explanation": gate.explanation,
            }
            for gate in gates
        ],
        "authority": AUTHORITY,
    }
