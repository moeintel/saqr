"""Detect context defects without selecting the intervention."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any


def assess_context(context: dict[str, Any], proposal: dict[str, Any] | None = None) -> dict[str, Any]:
    flags: list[dict[str, str]] = []
    case = context["case"]
    if case["status"] == "stopped":
        flags.append({"type": "stopped", "detail": "The buyer stopped this case."})
    if context["requirements"]["version"] != case["active_requirement_version"]:
        flags.append({"type": "stale_context", "detail": "The requirement snapshot is not current."})
    for item in context["evidence"]:
        if item["evidence_status"] == "contradicted":
            flags.append({"type": "conflict", "detail": f"Claim {item['claim_key']} is contradicted."})
        if item["evidence_status"] == "unresolved":
            flags.append({"type": "missing_fact", "detail": f"Claim {item['claim_key']} is unresolved."})
        if item.get("valid_until") and datetime.fromisoformat(item["valid_until"]) < datetime.now(UTC):
            flags.append({"type": "stale_evidence", "detail": f"Claim {item['claim_key']} is past its validity date."})
    for question in context["open_questions"]:
        flags.append({"type": "missing_fact", "detail": question["question"]})
    if proposal and proposal.get("requirement_version") not in (None, case["active_requirement_version"]):
        flags.append({"type": "stale_proposal", "detail": "The proposal used an earlier requirement version."})
    if proposal and proposal.get("unsupported_claims"):
        flags.append({"type": "unsupported_action", "detail": "The proposed action contains unsupported material claims."})
    if proposal and proposal.get("outside_mandate"):
        flags.append({"type": "authority_exception", "detail": "The proposed action is outside the buyer mandate."})
    return {"acceptable": not flags, "flags": flags}
