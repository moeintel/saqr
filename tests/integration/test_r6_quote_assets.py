"""Synthetic R6 assets through Engage review and deterministic Comparison."""
import hashlib
import json
from pathlib import Path

from PIL import Image

from test_goal_first_intake import enable


FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "fall-2026-r6-quotes"
REQUIREMENTS = [
    ("model", "Product model", "R6 Scholar", "contains", None),
    ("quantity", "Order quantity", 2, "equals", "arms"),
    ("payload", "Payload", 5, "gte", "kg"),
    ("reach", "Reach", 900, "gte", "mm"),
    ("sdk", "SDK", "ROS 2 Jazzy SDK", "contains", None),
    ("warranty", "Warranty", 24, "equals", "months"),
    ("location", "Delivery and commissioning location", "Deliver and commission in Abu Dhabi", "contains", None),
    ("delivery", "Delivery and commissioning deadline", 42, "lte", "calendar days"),
    ("freight", "Freight inclusion", "freight", "contains", None),
    ("installation", "Installation inclusion", "installation", "contains", None),
    ("training", "Training inclusion", "operator training", "contains", None),
    ("vat", "VAT inclusion", "VAT", "contains", None),
]


def check(response, status=200):
    assert response.status_code == status, response.text
    return response.json()


def prepare_case(client):
    enable(client)
    goal = ("Buy 2 R6 Scholar research arms with at least 5 kg payload and 900 mm reach, "
            "ROS 2 Jazzy SDK and 24 months of warranty. Deliver and commission in Abu Dhabi "
            "within 42 calendar days. Include freight, installation, operator training and VAT. "
            "Buyer budget: AED 160,000.")
    record = check(client.post("/api/sourcing-tasks", json={
        "goal": goal, "request_key": "r6-asset-case",
    }), 201)
    base = f"/api/cases/{record['id']}"
    citation = [{"kind": "goal", "id": record["id"], "passage": goal}]
    facts = [
        dict(key=key, label=label, role="supplier_requirement", value=value, origin="buyer_statement",
             sources=citation, requirement=dict(key=key, label=label, value=value, mandatory=True,
                 operator=op, unit=unit, value_type="number" if unit else "text"))
        for key, label, value, op, unit in REQUIREMENTS
    ]
    facts.append(dict(key="purchase_budget", label="Buyer budget", role="buyer_fact",
                      value="160000", value_type="money", currency="AED", origin="buyer_statement", sources=citation))
    patch = check(client.patch(base + "/working-brief", json={
        "request_key": "r6-asset-brief", "expected_draft_version": 1, "facts": facts,
    }))
    brief = check(client.get(base + "/working-brief"))
    confirmation = dict(expected_draft_version=patch["draft_version"],
        expected_confirmed_requirement_version=None, expected_native_requirement_version=1,
        selected_fact_ids=[f["id"] for f in brief["facts"] if f["role"] == "supplier_requirement"])
    decision = check(client.post(base + "/working-brief/decisions", json={
        **confirmation, "request_key": "r6-asset-propose",
    }))
    check(client.post(base + "/working-brief/confirm", json={
        **confirmation, "request_key": "r6-asset-confirm", "decision_id": decision["decision_id"],
        "expected_decision_version": decision["decision_version"], "correction_note": "Confirm the synthetic R6 brief.",
    }))
    check(client.put(base + "/authority", json={
        "mandate": {"allowed_actions": ["compare_offers"], "purchase_authority": False},
        "completion": {"minimum_qualified_suppliers": 2, "minimum_comparable_quotes": 2},
        "reason": "The fixture permits deterministic comparison.", "expected_version": 1,
    }))
    assert check(client.get(base))["purchase_budget_aed"] == "160000"
    return base


def source(line):
    return {"page": 1, "excerpt": line}


def offer_payload(quote, body):
    unit_price = quote["unit_price"]
    amount = quote["expected_total_aed"]
    pricing = [
        dict(id="arms", description="R6 Scholar arms", category="Goods", unit="arms", quantity="2",
             rate_basis="quantity", unit_rate=str(unit_price), quoted_total=str(unit_price * 2),
             source=source(f"2 arms {unit_price} rate {unit_price * 2} total")),
    ]
    conditions = []
    for field, label in (("freight", "Freight"), ("installation", "Installation"), ("training", "Operator training")):
        cost = quote[field]
        if cost is None:
            term = "Freight at cost; amount unconfirmed."
            conditions.append(dict(kind="exclusion", text=term, source=source(term)))
        else:
            pricing.append(dict(id=field, description=label, category="Services",
                rate_basis="fixed", unit_rate=str(cost), quoted_total=str(cost),
                source=source(f"{label} fixed price AED {cost}")))
    if quote["sdk"] is None:
        term = "ROS 2 compatibility stated; distribution and SDK unconfirmed."
        conditions.append(dict(kind="other", text=term, source=source(term)))
    structured = dict(currency="AED", currency_source=source("AED"), lines=pricing,
        charges=[dict(kind="tax", description="VAT", percent="5", base="subtotal",
                      base_status="stated", source=source("VAT 5% on subtotal"))],
        conditions=conditions, quoted_grand_total=amount,
        quoted_total_basis="including_tax" if amount else "unknown",
        total_source=source(f"Grand total {amount} including tax") if amount else None)
    excerpts = {
        "model": ("R6 Scholar", "R6 Scholar research robot arms"),
        "quantity": ("2", "Order quantity: 2 arms."),
        "payload": (str(quote["payload_kg"]), f"Payload: {quote['payload_kg']} kg."),
        "reach": (str(quote["reach_mm"]), f"Reach: {quote['reach_mm']} mm."),
        "warranty": ("24", "Warranty: 24 months."),
        "location": ("Deliver and commission in Abu Dhabi", "Deliver and commission in Abu Dhabi."),
        "delivery": (str(quote["delivery_days"]),
                     f"Delivery and commissioning: {quote['delivery_days']} calendar days from purchase order."),
        "installation": ("installation", "Installation and operator training included."),
        "training": ("operator training", "Installation and operator training included."),
        "vat": ("VAT", "VAT 5% on subtotal"),
    }
    if quote["sdk"]:
        excerpts["sdk"] = (quote["sdk"], f"{quote['sdk']} included.")
    if quote["freight"] is not None:
        excerpts["freight"] = ("freight", f"Freight fixed price AED {quote['freight']}")
    for line in [*(entry["source"]["excerpt"] for entry in pricing),
                 *(passage for _, passage in excerpts.values())]:
        assert line in body.splitlines(), line
    evidence = [dict(requirement_key=key, value=value, passage=passage)
                for key, (value, passage) in excerpts.items()]
    return structured, evidence


def test_five_r6_quote_assets_run_through_engage_qualification_and_comparison(client):
    manifest = json.loads((FIXTURES / "assets" / "manifest.json").read_text())
    quotes = {row["id"]: row for row in json.loads((FIXTURES / "quotes.json").read_text())}
    assert set(quotes) == {row["id"] for row in manifest} and len(manifest) == 5
    source_text = {}
    for item in manifest:
        image = FIXTURES / "assets" / item["image"]
        transcript = FIXTURES / "assets" / item["transcription"]
        assert hashlib.sha256(image.read_bytes()).hexdigest() == item["image_sha256"]
        assert hashlib.sha256(transcript.read_bytes()).hexdigest() == item["transcription_sha256"]
        with Image.open(image) as asset:
            assert asset.format == "PNG" and asset.size == (1240, 1460)
            asset.verify()
        source_text[item["id"]] = transcript.read_text()

    base = prepare_case(client)
    suppliers = {name: check(client.post(base + "/suppliers", json={"name": name}), 201)["id"]
                 for name in dict.fromkeys(q["supplier"] for q in quotes.values())}
    cases = client.app.state.database

    def accept(quote_id):
        quote = quotes[quote_id]
        sid = suppliers[quote["supplier"]]
        thread = base + "/engage/" + sid
        body = source_text[quote_id]
        check(client.post(base + "/events", json={"event_id": quote_id, "event_type": "supplier_reply",
            "payload": {"supplier_id": sid, "subject": f"Fictional quotation {quote_id}", "body": body}}))
        message = next(m for m in check(client.get(thread))["messages"] if m["status"] == "needs_review")
        if quote["revision"] == 2:
            blocked = check(client.post(base + "/compare"))
            assert blocked["recommendation"]["commercial_action"] == "HOLD"
            falcon = next(row for row in blocked["comparison"] if row["supplier_id"] == sid)
            assert any("buyer review" in reason for reason in falcon["unknowns"])
        structured, evidence = offer_payload(quote, body)
        check(client.post(base + "/messages/" + message["id"] + "/review", json={
            "note": "Reviewed the transcribed clauses from the synthetic quotation.",
            "quotation": {"supplier_id": sid, "commercial": structured},
            "expected_requirement_version": check(client.get(base))["active_requirement_version"],
            "requirement_evidence": evidence,
        }))
        assert check(client.get(thread))["quotations"][0]["revision"] == quote["revision"]

    for quote_id in ("cedar-01", "falcon-01", "dune-01", "amber-01"):
        accept(quote_id)
    qualification = check(client.post(base + "/qualify"))
    outcomes = {row["supplier_name"]: row["qualification_status"] for row in qualification["assessments"]}
    assert outcomes == {"Cedar Automation Lab": "qualified", "Falcon Lab Robotics": "qualified",
                        "Dune Motion Lab": "unknown", "Amber Bench Systems": "failed"}
    ready = check(client.post(base + "/compare"))
    assert ready["status"] == "decision_ready"
    assert ready["recommendation"]["supplier_name"] == "Cedar Automation Lab"
    assert ready["completion"]["comparable_offer_count"] == 2
    assert {row["supplier_name"]: row["total"] for row in ready["comparison"] if row["eligible"]} == {
        "Cedar Automation Lab": "145950.00", "Falcon Lab Robotics": "152250.00",
    }

    accept("falcon-02")
    hold = check(client.post(base + "/compare"))
    assert hold["recommendation"]["commercial_action"] == "HOLD"
    assert hold["completion"]["comparable_offer_count"] == 1
    falcon = next(row for row in hold["comparison"] if row["supplier_name"] == "Falcon Lab Robotics")
    assert falcon["total"] == "169050.00"
    assert falcon["purchase_budget"]["status"] == "over_budget"
    assert falcon["quote_revision"] == 2
    assert cases.fetch_all("SELECT * FROM model_calls") == []
    assert cases.fetch_all("SELECT * FROM outbox") == []
