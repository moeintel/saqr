from saqr.storage.repository import CaseRepository


def test_case_register_ready_filter_requires_a_current_decision_ready_package():
    as_of = "2026-11-14T00:00:00+00:00"
    for package, state, label in [
        ({"status": "decision_ready", "is_stale": False}, "ready", "Decision ready"),
        ({"status": "incomplete", "is_stale": False}, "recorded", "Comparison incomplete"),
        ({"status": "decision_ready", "is_stale": True}, "not_started", "Not Started"),
    ]:
        result = CaseRepository._portfolio_state({"latest_decision_package": package}, as_of)
        assert (result["state"], result["label"]) == (state, label)
