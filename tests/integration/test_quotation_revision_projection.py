from test_integrity_remediation import record_offer, sourcing_case, structured_offer
from test_portfolio import create_recorded_case


def test_current_offer_carries_only_the_preceding_quote_for_its_supplier_and_case(client):
    repo, case, _path, supplier = sourcing_case(client)
    other_supplier = repo.add_supplier(case, name="Other fictional supplier", website=None)
    other_case = create_recorded_case(client, title="Other fictional purchasing case")["id"]
    other_case_supplier = repo.add_supplier(other_case, name="Authored supplier", website=None)
    for target, vendor, quantity in [
        (case, supplier, 4),
        (case, supplier, 7),
        (case, other_supplier, 3),
        (case, supplier, 6),
    ]:
        offer, text = structured_offer(quantity)
        record_offer(repo, target, vendor, offer, text)
    base = f"/api/cases/{other_case}"
    offer, text = structured_offer(1)
    evidence = client.post(base + "/evidence", json={
        "supplier_id": other_case_supplier, "claim_key": "quotation", "claim_type": "commercial_terms",
        "value": {}, "evidence_status": "supplier_stated", "source_label": "Fictional offer",
        "passage": text, "scope": "quotation",
    })
    assert evidence.status_code == 201
    quote = client.post(base + "/quotations", json={
        "supplier_id": other_case_supplier, "currency": "AED", "commercial": offer,
        "source_evidence_id": evidence.json()["id"],
    })
    assert quote.status_code == 201

    response = client.get("/api/portfolio/engage", params={"folder": "quotations", "data_class": "fixture"})
    assert response.status_code == 200
    items = {row["supplier_id"]: row["offer"] for row in response.json()["items"]}
    assert set(items) == {supplier, other_supplier}
    assert items[supplier]["revision"] == 3
    assert items[supplier]["quoted_grand_total"] == "600"
    assert items[supplier]["prior_quote"] == {
        "revision": 2, "currency": "AED", "quoted_grand_total": "700", "quoted_total_basis": "including_tax",
    }
    assert "prior_quote" not in items[other_supplier]
    recorded = client.get("/api/portfolio/engage", params={"folder": "quotations"}).json()["items"]
    assert [row["supplier_id"] for row in recorded] == [other_case_supplier]
    assert "prior_quote" not in recorded[0]["offer"]
    assert "prior_commercial_json" not in items[supplier]
