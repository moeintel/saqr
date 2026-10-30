"""Sourcing Brief Agent: turn a request into an inspectable brief."""

from __future__ import annotations

from saqr.contracts.roles import ROLE_GUIDANCE_LABELS

from typing import Any

from saqr.language.extraction.requirements import extract_requirements


ROLE = ROLE_GUIDANCE_LABELS['brief']
PERMITTED_TOOLS = ("document_parser", "model_service")
AUTHORITY = "Propose a brief and RFQ wording; never release or change buyer requirements."


def prepare_brief(description: str, jurisdiction: str) -> dict[str, Any]:
    requirements, unresolved = extract_requirements(description, jurisdiction)
    return {
        "role": ROLE,
        "responsibility": "Extract specifications, timing, mandate and material unknowns.",
        "requirements": requirements,
        "unresolved_questions": unresolved,
        "supplier_request_summary": description.strip(),
        "permitted_tools": list(PERMITTED_TOOLS),
        "authority": AUTHORITY,
    }
