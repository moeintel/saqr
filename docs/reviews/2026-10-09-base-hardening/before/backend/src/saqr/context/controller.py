"""Transparent rule-based Adaptive Context Controller."""

from __future__ import annotations

from typing import Any

from saqr.domain.models import ACCResponse


def select_response(assessment: dict[str, Any]) -> dict[str, str]:
    types = {item["type"] for item in assessment["flags"]}
    if "stopped" in types:
        response = ACCResponse.STOP
        reason = "Buyer stop state overrides further work."
    elif "authority_exception" in types:
        response = ACCResponse.ESCALATE
        reason = "Only the buyer can approve the exception."
    elif "stale_context" in types:
        response = ACCResponse.RECONSTRUCT
        reason = "Rebuild context from the current requirement version."
    elif "stale_evidence" in types:
        response = ACCResponse.RETRIEVE
        reason = "Re-ground the affected claim in current permitted evidence."
    elif "stale_proposal" in types or "unsupported_action" in types or "conflict" in types:
        response = ACCResponse.REVISE
        reason = "Revise the proposed action against current supported evidence."
    elif "missing_fact" in types:
        response = ACCResponse.CLARIFY
        reason = "A material fact is missing; ask for that fact instead of rebuilding context."
    else:
        response = ACCResponse.CONTINUE
        reason = "Context is current and no blocking defect was found."
    return {"response": response.value, "reason": reason}
