import pytest

from saqr.context.controller import select_response
from saqr.context.assessment import assess_context


@pytest.mark.parametrize(
    ("flag", "expected"),
    [
        (None, "continue"),
        ("stale_evidence", "retrieve_re_ground"),
        ("stale_context", "reconstruct_context"),
        ("conflict", "revise_action"),
        ("missing_fact", "clarify"),
        ("authority_exception", "escalate"),
        ("stopped", "stop"),
    ],
)
def test_all_seven_controller_responses(flag: str | None, expected: str) -> None:
    flags = [] if flag is None else [{"type": flag, "detail": "test"}]
    assert select_response({"acceptable": not flags, "flags": flags})["response"] == expected


def test_unresolved_evidence_requests_clarification() -> None:
    context = {
        "case": {"status": "active", "active_requirement_version": 1},
        "requirements": {"version": 1},
        "evidence": [
            {"claim_key": "lead_time_days", "evidence_status": "unresolved", "valid_until": None}
        ],
        "open_questions": [],
    }
    assessment = assess_context(context)
    assert select_response(assessment)["response"] == "clarify"
