"""Outreach & Negotiation Agent: prepare bounded supplier correspondence."""

from __future__ import annotations

from saqr.contracts.roles import ROLE_GUIDANCE_LABELS

from typing import Any


ROLE = ROLE_GUIDANCE_LABELS['outreach']
AUTHORITY = "Send routine sandbox messages within mandate; escalate commitments and exceptions."


def draft_rfq(case: dict[str, Any], supplier: dict[str, Any], requirements: list[dict[str, Any]]) -> dict[str, Any]:
    lines = [f"Request for quotation: {case['title']}", "", "Please quote against these requirements:"]
    for item in requirements:
        marker = "Mandatory" if item.get("mandatory") else "Preference"
        monetary = item.get("value_type") == "money"
        value = f"{item.get('currency') or 'currency unknown'} {item.get('value')}" if monetary else item.get('value')
        unit = (" / " if monetary else " ") + item['unit'] if item.get("unit") else ""
        if monetary:
            operator = {'equals':'exactly ', 'lte':'at most ', 'gte':'at least '}.get(item.get('operator', 'equals'), '')
            tolerance = f" (absolute tolerance {item['tolerance']})" if item.get('tolerance') is not None else ''
            value = operator + value
        else:
            tolerance = ''
        lines.append(f"- {marker}: {item['label']} — {value}{unit}{tolerance}")
    lines.extend(["", "Please state price, delivery charge, lead time, quotation validity, MOQ and every condition."])
    return {
        "role": ROLE,
        "supplier_id": supplier["id"],
        "subject": f"RFQ — {case['title']}",
        "body": "\n".join(lines),
        "authority": AUTHORITY,
    }


def draft_clarification(case: dict[str, Any], supplier: dict[str, Any], missing: list[str]) -> dict[str, Any]:
    bullets = "\n".join(f"- {item}" for item in missing)
    return {
        "role": ROLE,
        "supplier_id": supplier["id"],
        "subject": f"Clarification — {case['title']}",
        "body": f"Thank you for your quotation. Please confirm:\n{bullets}\n\nNo purchase commitment is made by this message.",
        "authority": AUTHORITY,
    }
