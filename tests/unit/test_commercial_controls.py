from decimal import Decimal
from saqr.storage.database import utc_now
import pytest

from saqr.agents.commercial_comparison import compare
from saqr.controls.mandate import validate_action
from saqr.domain.models import QuoteValue
from saqr.language.matching.gates import evaluate_gate


def reviewed_terms(quotations, evidence):
    """Positive ranking fixtures need reviewed terms, not legacy flat quotes."""
    for row in evidence:
        if row['claim_key'] == 'available':
            row['observed_at'] = utc_now()
    for quote in quotations:
        price, quantity = quote['unit_price'], quote['quantity']
        amount = str(Decimal(price) * quantity)
        line = f'{quantity} units at AED {price} each, total {amount}.'
        passage = f'{line} Tax AED 0. Grand total AED {amount} including tax. Payment due on delivery. Valid until 2999-12-31T00:00:00+00:00.'
        quote['commercial'] = {
            'currency': 'AED', 'currency_source': {'page': 1, 'excerpt': f'AED {price}'},
            'quoted_grand_total': amount, 'quoted_total_basis': 'including_tax',
            'total_source': {'page': 1, 'excerpt': f'Grand total AED {amount} including tax.'},
            'lines': [{'id': 'goods', 'category': 'Goods', 'description': 'Goods',
                       'quantity': str(quantity), 'unit': 'units', 'unit_rate': price, 'quoted_total': amount,
                       'rate_basis': 'quantity', 'source': {'page': 1, 'excerpt': line}}],
            'charges': [{'description': 'Explicit zero tax', 'kind': 'tax', 'amount': '0',
                         'source': {'page': 1, 'excerpt': 'Tax AED 0.'}}],
            'conditions': [{'kind': 'other', 'text': 'Payment due on delivery.', 'source': {'page': 1, 'excerpt': 'Payment due on delivery.'}},
                           {'kind': 'validity', 'text': 'Valid until 2999-12-31T00:00:00+00:00.', 'source': {'page': 1, 'excerpt': 'Valid until 2999-12-31T00:00:00+00:00.'}}],
        }
        next(row for row in evidence if row['id'] == quote['source_evidence_id'])['passage'] = passage
    return quotations, evidence


def test_unknown_delivery_charge_never_becomes_zero() -> None:
    value = QuoteValue("AED", Decimal("10"), 5, None)
    assert value.total is None


def test_cheapest_supplier_cannot_bypass_mandatory_gate() -> None:
    quotations, evidence = reviewed_terms([
            {"supplier_id": "cheap", "revision": 1, "currency": "AED", "unit_price": "1", "quantity": 10, "delivery_charge": "0", "lead_time_days": 30, "minimum_order_quantity": 1, "source_evidence_id": "cheap-source"},
            {"supplier_id": "eligible", "revision": 1, "currency": "AED", "unit_price": "2", "quantity": 10, "delivery_charge": "0", "lead_time_days": 8, "minimum_order_quantity": 1, "source_evidence_id": "eligible-source"},
        ], [
            {"id": f"{supplier}-source", "supplier_id": supplier, "claim_key": "quotation", "value": {}, "evidence_status": "supplier_stated"}
            for supplier in ["cheap", "eligible"]
        ])
    result = compare(
        requirements=[
            {"key": "lead_time_days", "label": "Lead time", "value": 10, "mandatory": True, "operator": "lte"}
        ],
        suppliers=[{"id": "cheap", "name": "Cheap"}, {"id": "eligible", "name": "Eligible"}],
        quotations=quotations, evidence=evidence,
        minimum_comparable_quotes=1, minimum_qualified_suppliers=1,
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
        {"id": supplier["id"], "supplier_id": supplier["id"], "claim_key": "licence", "value": True, "evidence_status": "supported",
         "observed_at": utc_now(), "passage": supplier["name"] + " holds the required licence.",
         "review_origin": {"family": "issuer", "verified": True, "supplier_name": supplier["name"]}}
        for supplier in suppliers
    ]
    evidence.extend(
        {"id": f"quotation-{supplier['id']}", "supplier_id": supplier['id'], "claim_key": "quotation", "value": {}, "evidence_status": "supplier_stated"}
        for supplier in suppliers
    )
    reviewed_terms(quotes, evidence)
    result = compare(requirements=requirements, suppliers=suppliers, quotations=quotes, evidence=evidence, minimum_comparable_quotes=1, minimum_qualified_suppliers=1)
    assert result["recommendation"]["supplier_id"] == "free"
    for answer, expected_status in [("false", "fail"), ("unconfirmed", "unknown")]:
        evidence[0]["value"] = answer
        result = compare(requirements=requirements, suppliers=suppliers, quotations=quotes, evidence=evidence, minimum_comparable_quotes=1, minimum_qualified_suppliers=1)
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


def test_flat_quote_with_missing_material_terms_stays_on_hold():
    result = compare(
        requirements=[{'key': 'available', 'label': 'Availability', 'value': True, 'mandatory': True, 'operator': 'true'}],
        suppliers=[{'id': 'one', 'name': 'Supplier'}],
        quotations=[{'supplier_id': 'one', 'currency': 'AED', 'unit_price': '100', 'quantity': 1,
                     'delivery_charge': '0', 'lead_time_days': 1, 'source_evidence_id': 'source', 'terms': {}}],
        evidence=[{'id': 'source', 'supplier_id': 'one', 'claim_key': 'available', 'value': True, 'evidence_status': 'supported'}],
        minimum_comparable_quotes=1,
    )
    assert result['status'] == 'incomplete'
    assert result['recommendation']['supplier_id'] is None
    assert result['comparison'][0]['commercial_action'] == 'HOLD'
    assert any('material commercial terms' in text for text in result['comparison'][0]['unknowns'])


def test_unevaluated_preference_blocks_even_a_reviewed_comparable_offer():
    quotes, evidence = reviewed_terms(
        [{'supplier_id': 'one', 'currency': 'AED', 'unit_price': '100', 'quantity': 1,
          'delivery_charge': '0', 'lead_time_days': 1, 'source_evidence_id': 'source'}],
        [{'id': 'source', 'supplier_id': 'one', 'claim_key': 'available', 'value': True, 'evidence_status': 'supported'}],
    )
    inputs = dict(suppliers=[{'id': 'one', 'name': 'Supplier'}], quotations=quotes, evidence=evidence, minimum_comparable_quotes=1, minimum_qualified_suppliers=1)
    mandatory = {'key': 'available', 'label': 'Availability', 'value': True, 'mandatory': True, 'operator': 'true'}
    assert compare(requirements=[mandatory], **inputs)['status'] == 'decision_ready'
    preference = {'key': 'quality', 'label': 'Premium quality', 'value': 'premium', 'mandatory': False, 'operator': 'equals'}
    result = compare(requirements=[mandatory, preference], **inputs)
    assert result['status'] == 'incomplete'
    assert result['recommendation']['supplier_id'] is None
    assert result['comparison'][0]['commercial_action'] == 'HOLD'
    assert any('Buyer preferences have not been evaluated' in text for text in result['comparison'][0]['unknowns'])
