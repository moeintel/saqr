from decimal import Decimal

from saqr.agents.commercial_comparison import compare
from saqr.controls.mandate import validate_action
from saqr.domain.models import QuoteValue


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
            {"supplier_id": "cheap", "revision": 1, "currency": "AED", "unit_price": "1", "quantity": 10, "delivery_charge": "0", "lead_time_days": 30, "minimum_order_quantity": 1},
            {"supplier_id": "eligible", "revision": 1, "currency": "AED", "unit_price": "2", "quantity": 10, "delivery_charge": "0", "lead_time_days": 8, "minimum_order_quantity": 1},
        ],
        evidence=[],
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
