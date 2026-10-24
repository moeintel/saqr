"""Validate action authority before the workflow executes anything."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


NEVER_AUTONOMOUS = {"purchase", "award", "payment", "sign_contract", "change_requirement"}


@dataclass(frozen=True)
class AuthorityDecision:
    allowed: bool
    reason: str


def validate_action(
    *,
    action_type: str,
    mandate: dict[str, Any],
    recipient: str | None = None,
    follow_up_count: int = 0,
    negotiation_round: int = 0,
) -> AuthorityDecision:
    if action_type in NEVER_AUTONOMOUS:
        return AuthorityDecision(False, f"{action_type} always requires buyer authority")
    if action_type not in set(mandate.get("allowed_actions", [])):
        return AuthorityDecision(False, f"{action_type} is outside the buyer mandate")
    allowed_recipients = set(mandate.get("allowed_recipients", []))
    if recipient and allowed_recipients and recipient not in allowed_recipients:
        return AuthorityDecision(False, "recipient is outside the buyer mandate")
    if action_type == "follow_up" and follow_up_count >= int(mandate.get("max_follow_ups", 0)):
        return AuthorityDecision(False, "follow-up limit reached")
    if action_type == "request_revision" and negotiation_round >= int(mandate.get("max_negotiation_rounds", 0)):
        return AuthorityDecision(False, "negotiation-round limit reached")
    return AuthorityDecision(True, "action is within the recorded buyer mandate")
