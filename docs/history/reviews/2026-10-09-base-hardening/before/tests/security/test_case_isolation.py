def test_supplier_from_another_case_cannot_receive_evidence(client) -> None:
    first = client.post("/api/demo").json()
    second = client.post("/api/demo").json()
    foreign_supplier = first["suppliers"][0]["id"]

    response = client.post(
        f"/api/cases/{second['id']}/evidence",
        json={
            "supplier_id": foreign_supplier,
            "claim_key": "standard",
            "claim_type": "product_compliance",
            "value": "EN 1335",
            "evidence_status": "supplier_stated",
            "source_label": "Isolation test",
            "passage": "This record belongs to a different case.",
        },
    )
    assert response.status_code == 403


def test_purchase_action_is_rejected_at_api_boundary(client) -> None:
    case = client.post("/api/demo").json()
    response = client.post(
        f"/api/cases/{case['id']}/messages",
        json={
            "supplier_id": case["suppliers"][0]["id"],
            "subject": "Purchase",
            "body": "Place the order.",
            "action_type": "purchase",
        },
    )
    assert response.status_code == 422
