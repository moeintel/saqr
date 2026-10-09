"""Qualification Agent: apply mandatory requirements before preferences."""

from __future__ import annotations

from typing import Any
from dataclasses import asdict
from datetime import UTC, datetime

from saqr.domain.models import GateStatus
from saqr.language.matching.gates import evaluate_gate


ROLE = "Qualification Agent"
AUTHORITY = "Assess suitability from evidence; never infer unsupported capability."


def qualify_supplier(requirements: list[dict[str, Any]], supported_values: dict[str, Any]) -> dict[str, Any]:
    gates = [evaluate_gate(item, supported_values.get(item["key"])) for item in requirements if item.get("mandatory")]
    if any(gate.status is GateStatus.FAIL for gate in gates):
        status = "failed"
    elif not gates or any(gate.status is GateStatus.UNKNOWN for gate in gates):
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


def expired(value: str | None) -> bool:
    if not value:
        return False
    try:
        parsed = datetime.fromisoformat(value)
        return parsed.replace(tzinfo=parsed.tzinfo or UTC) < datetime.now(UTC)
    except ValueError:
        return True


def evidence_gates(requirements, supplier_id, evidence, quote=None):
    """One source/freshness rule for qualification and commercial comparison."""
    values = {}
    for item in reversed(evidence):
        if item.get("supplier_id") == supplier_id and item["evidence_status"] != "superseded":
            values[item["claim_key"]] = item
    source = next((item for item in evidence if quote and item["id"] == quote.get("source_evidence_id")), None)
    current_source = not quote or bool(source and source.get("supplier_id") == supplier_id
        and source["evidence_status"] in {"supported", "supplier_stated"} and not expired(source.get("valid_until")))
    current_quote = current_source and not expired(quote.get("valid_until") if quote else None)
    supported = {key: item["value"] if item["evidence_status"] in {"supported", "supplier_stated"}
        and not expired(item.get("valid_until")) else None for key, item in values.items()}
    quote_keys = {"quantity", "lead_time_days", "minimum_order_quantity"}
    if quote:
        supported.update({key: quote.get(key) if current_quote else None for key in quote_keys})
    gates = [evaluate_gate(item, supported.get(item["key"]),
        quote.get("source_evidence_id") if quote and item["key"] in quote_keys else values.get(item["key"], {}).get("id"))
        for item in requirements if item.get("mandatory")]
    return gates, current_source


def qualification_row(requirements, supplier, evidence, quote=None):
    gates, _ = evidence_gates(requirements, supplier["id"], evidence, quote)
    status = "failed" if any(g.status is GateStatus.FAIL for g in gates) else "unknown" if not gates or any(g.status is GateStatus.UNKNOWN for g in gates) else "qualified"
    return {"supplier_id": supplier["id"], "supplier_name": supplier["name"],
            "qualification_status": status, "gates": [asdict(gate) for gate in gates]}
