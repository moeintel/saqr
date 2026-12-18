"""Compare from the uploaded transcriptions without a structured price fixture."""

from pathlib import Path

import pytest
from saqr.controls.local_workspace import buyer_write
from saqr.language.extraction.commercial import validate_sources
from saqr.language.extraction.prose_quote import METHOD, read_rates
from test_goal_first_intake import enable

ASSETS = Path(__file__).resolve().parents[1] / "fixtures/fall-2026-r6-quotes/assets"
CEDAR = (ASSETS / "cedar-01.txt").read_text()
PAIR = "pair-00000000-1111-2222-3333-444444444444"


def page(text):
    return {"page": 1, "text": text}


@pytest.mark.parametrize(
    "name,amount",
    [("cedar-01", "145950.00"), ("falcon-01", "152250.00"), ("falcon-02", "169050.00")],
)
def test_original_text_explains_prices_and_facts(name, amount):
    original = (ASSETS / (name + ".txt")).read_text()
    pages = [page(original)]
    offer, review = read_rates(pages)
    validate_sources(offer, pages)
    assert len(offer.lines) == 4 and offer.quoted_grand_total == amount
    assert review["arithmetic_agrees"] and len(review["facts"]) == 12
    for fact in review["facts"].values():
        assert fact["source"]["excerpt"] in original.splitlines()


def test_supplier_rate_freight_and_vat_come_from_the_file():
    text = (
        CEDAR.replace("Cedar Automation Lab", "Test Supplier")
        .replace("65000 rate 130000", "61,000 rate 122,000")
        .replace("Freight fixed price AED 2000", "Freight fixed price AED 1500")
        .replace("5%", "4%")
        .replace("145950.00", "135720.00")
    )
    offer, review = read_rates([page(text)])
    validate_sources(offer, [page(text)])
    assert (
        offer.supplier_name == "Test Supplier" and offer.lines[0].unit_rate == "61000"
    )
    assert offer.lines[1].quoted_total == "1500" and offer.charges[0].percent == "4"
    assert review["arithmetic_agrees"]
    for changed in (
        text.replace("122,000", "122,010"),
        text.replace("4%", "5%"),
        text.replace("135720", "136000"),
    ):
        assert read_rates([page(changed)])[1]["arithmetic_agrees"] is False


@pytest.mark.parametrize(
    "text",
    [
        (ASSETS / "amber-01.txt").read_text(),
        (ASSETS / "dune-01.txt").read_text(),
        CEDAR.replace("ROS 2 Jazzy", "No ROS 2 Jazzy"),
        CEDAR + "Warranty: 48 months.",
        CEDAR + "Freight fixed price AED 500",
        CEDAR + "Extra travel payable after delivery.",
        CEDAR.replace("Order quantity: 2", "Order quantity: 3"),
        CEDAR.replace("price AED", "price USD", 1),
        CEDAR.replace("65000", "-65000"),
        CEDAR.replace("65000", "1" * 80),
        CEDAR.replace("VAT 5% on subtotal", ""),
    ],
    ids=[
        "ambiguous-sdk",
        "unpriced-freight",
        "negated-sdk",
        "duplicate",
        "duplicate-service",
        "additional-term",
        "quantity",
        "mixed",
        "negative",
        "excess",
        "vat",
    ],
)
def test_uncertain_text_does_not_auto_advance(text):
    assert read_rates([page(text)]) is None
    assert read_rates([page(CEDAR), page(text)]) is None


@pytest.mark.parametrize("suffix", ["-case", "-r6-case"])
def test_saved_reviews_bound_to_opt_in_and_complete_originals(client, suffix):
    enable(client)
    data = client.post(
        "/api/sourcing-tasks",
        json={
            "goal": "Compare two fictional robot quotes",
            "entry_capability": "comparison",
            "entry_intent": "specialist_task",
            "request_key": PAIR + suffix,
        },
    ).json()
    base = "/api/cases/" + data["id"]
    db = client.app.state.database
    path = base + "/working-brief/document-coverage"
    assert not buyer_write(db, "POST", path)
    texts = [CEDAR, (ASSETS / "falcon-01.txt").read_text()]
    ids = [
        client.post(base + "/suppliers", json={"name": t.splitlines()[0]}).json()["id"]
        for t in texts
    ]
    docs = []
    for i, text in enumerate(texts):
        doc = client.post(
            base + "/documents",
            params={
                "agent": "commercial_intelligence",
                "capability": "comparison",
                "supplier_id": ids[i],
                "request_key": PAIR + "-file-" + str(i),
            },
            files={"file": (f"uploaded-{i}.txt", text.encode(), "text/plain")},
        )
        assert doc.status_code == 201, doc.text
        docs.append(doc.json()["id"])
    brief = client.get(base + "/working-brief").json()
    result = client.post(
        base + "/working-brief/inputs/finalize",
        json={
            "request_key": PAIR + "-inputs",
            "expected_draft_version": brief["draft_version"],
            "expected_input_version": brief["input_version"],
            "document_ids": docs,
        },
    )
    assert result.status_code == 200, result.text
    for i, doc_id in enumerate(docs):
        response = client.post(
            base + "/agents/commercial_intelligence/analyses",
            json={
                "capability": "comparison",
                "supplier_id": ids[i],
                "document_id": doc_id,
                "method": "deterministic",
                "request_key": PAIR + "-" + str(i),
            },
        )
        assert response.status_code == 201, response.text
        saved = client.get(base + "/agent-analyses/" + response.json()["id"]).json()
        assert not saved["is_stale"] and saved["model"]["fact_method"] == METHOD
        assert saved["body"]["classroom_pair"] == (suffix == "-r6-case")
        assert (
            saved["body"]["assessment"]["before_tax"] == ["139000.00", "145000.00"][i]
        )
    assert not buyer_write(db, "POST", path)  # still missing the buyer-confirmed brief
    assert not client.get(base).json()["quotations"]
    assert not db.fetch_all("SELECT * FROM outbox")
    calls = db.fetch_all("SELECT * FROM model_calls")
    assert len(calls) == 2 and all(
        call["provider"] == "deterministic_table_extraction" for call in calls
    )
    assert saved["model"]["not_sent"] is True
    db.execute(
        "UPDATE agent_analyses SET body_json=json_set(body_json,'$.rate_review.facts.payload.value','999') WHERE id=?",
        (saved["id"],),
    )
    assert client.get(base + "/agent-analyses/" + saved["id"]).json()["is_stale"]
