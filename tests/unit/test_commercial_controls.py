from decimal import Decimal
import pytest

from saqr.agents.commercial_comparison import compare
from saqr.controls.mandate import validate_action
from saqr.domain.models import QuoteValue
from saqr.language.matching.gates import evaluate_gate


def test_unknown_delivery_charge_never_becomes_zero() -> None:
    value = QuoteValue("AED", Decimal("10"), 5, None)
    assert value.total is None


def test_cheapest_supplier_cannot_bypass_mandatory_gate() -> None:
    result = compare(
        requirements=[
            {"key": "lead_time_days", "label": "Lead time", "value": 10, "mandatory": True, "operator": "lte"}
        ],
        suppliers=[{"id": "cheap", "name": "Cheap"}, {"id": "eligible", "name": "Eligible"}],
        quotations=[
            {"supplier_id": "cheap", "revision": 1, "currency": "AED", "unit_price": "1", "quantity": 10, "delivery_charge": "0", "lead_time_days": 30, "minimum_order_quantity": 1, "source_evidence_id": "cheap-source"},
            {"supplier_id": "eligible", "revision": 1, "currency": "AED", "unit_price": "2", "quantity": 10, "delivery_charge": "0", "lead_time_days": 8, "minimum_order_quantity": 1, "source_evidence_id": "eligible-source"},
        ],
        evidence=[
            {"id": f"{supplier}-source", "supplier_id": supplier, "claim_key": "quotation", "value": {}, "evidence_status": "supplier_stated"}
            for supplier in ["cheap", "eligible"]
        ],
        minimum_comparable_quotes=1,
    )

    assert result["recommendation"]["supplier_id"] == "eligible"
    cheap = next(row for row in result["comparison"] if row["supplier_id"] == "cheap")
    assert cheap["eligible"] is False
    assert cheap["gates"][0]["status"] == "fail"


def test_purchase_is_always_blocked() -> None:
    decision = validate_action(action_type="purchase", mandate={"allowed_actions": ["purchase"]})
    assert decision.allowed is False
    assert "buyer authority" in decision.reason


@pytest.mark.parametrize("answer,status", [
    (True, "pass"), (False, "fail"), (" yes ", "pass"), ("TRUE", "pass"),
    ("no", "fail"), (" false ", "fail"), ("unconfirmed", "unknown"),
    (1, "unknown"), (None, "unknown"),
])
def test_mandatory_confirmation_requires_an_explicit_answer(answer, status) -> None:
    requirement = {"key": "licence", "label": "Required licence", "operator": "true", "value": True}
    assert evaluate_gate(requirement, answer, "source").status.value == status


def test_zero_total_is_cheapest_and_unconfirmed_licence_blocks_selection() -> None:
    suppliers = [{"id": "free", "name": "Free"}, {"id": "paid", "name": "Paid"}]
    quotes = [
        {"supplier_id": supplier["id"], "revision": 1, "currency": "AED", "unit_price": price,
         "quantity": 1, "delivery_charge": "0", "lead_time_days": 1, "minimum_order_quantity": 1,
         "source_evidence_id": f"quotation-{supplier['id']}"}
        for supplier, price in zip(suppliers, ["0", "100"])
    ]
    requirements = [{"key": "licence", "label": "Required licence", "operator": "true", "value": True, "mandatory": True},
                    {"key": "quantity", "label": "Quantity", "operator": "gte", "value": 1.0, "mandatory": True}]
    evidence = [
        {"id": supplier["id"], "supplier_id": supplier["id"], "claim_key": "licence", "value": True, "evidence_status": "supported"}
        for supplier in suppliers
    ]
    evidence.extend(
        {"id": f"quotation-{supplier['id']}", "supplier_id": supplier['id'], "claim_key": "quotation", "value": {}, "evidence_status": "supplier_stated"}
        for supplier in suppliers
    )
    result = compare(requirements=requirements, suppliers=suppliers, quotations=quotes, evidence=evidence, minimum_comparable_quotes=1)
    assert result["recommendation"]["supplier_id"] == "free"
    for answer, expected_status in [("false", "fail"), ("unconfirmed", "unknown")]:
        evidence[0]["value"] = answer
        result = compare(requirements=requirements, suppliers=suppliers, quotations=quotes, evidence=evidence, minimum_comparable_quotes=1)
        assert result["recommendation"]["supplier_id"] == "paid"
        blocked = next(row for row in result["comparison"] if row["supplier_id"] == "free")
        assert blocked["eligible"] is False
        assert blocked["gates"][0]["status"] == expected_status


@pytest.mark.parametrize("answer", ["unconfirmed", {}, "NaN", "Infinity", True])
def test_non_numeric_answers_remain_unknown_without_crashing(answer) -> None:
    result = evaluate_gate({"key": "lead", "value": 10, "operator": "lte"}, answer)
    assert result.status.value == "unknown"


def test_numeric_gate_does_not_round_an_exceeding_value_down() -> None:
    result = evaluate_gate({"key": "max", "value": "9007199254740992", "operator": "lte"}, "9007199254740993")
    assert result.status.value == "fail"
