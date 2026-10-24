"""Build the smallest current, permitted context for one proposed action."""

from __future__ import annotations

from typing import Any

from saqr.storage.repository import CaseRepository


def build_current_context(repository: CaseRepository, case_id: str, supplier_id: str | None = None) -> dict[str, Any]:
    view = repository.get_case_view(case_id)
    requirements = dict(view["requirements"] or {"version": 0, "requirements": [], "unresolved": []})
    # The saved version remains immutable; current questions reflect later buyer answers.
    requirements["unresolved"] = [item["question"] for item in view["questions"]
        if item["status"] == "open" and item.get("supplier_id") is None]
    evidence = view["evidence"]
    quotations = view["quotations"]
    if supplier_id:
        repository.require_supplier(case_id, supplier_id)
        evidence = [item for item in evidence if item.get("supplier_id") in (None, supplier_id)]
        quotations = [item for item in quotations if item["supplier_id"] == supplier_id]
    return {
        "case": {key: view[key] for key in ("id", "title", "status", "phase", "active_requirement_version", "mandate", "completion")},
        "requirements": requirements,
        "evidence": evidence,
        "quotations": quotations,
        "open_questions": [item for item in view["questions"] if item["status"] == "open" and item.get("supplier_id") in (None, supplier_id)],
        "buyer_answers": [
            {key: item.get(key) for key in ("id", "question", "answer", "answered_requirement_version", "resolved_at")}
            for item in view["questions"]
            if item["status"] == "resolved" and item.get("answer")
            and item.get("supplier_id") in (None, supplier_id)
        ],
        "supplier_id": supplier_id,
    }
