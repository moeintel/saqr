def test_development_case_preserves_revisions_unknowns_and_recommendation(client) -> None:
    response = client.post("/api/demo")
    assert response.status_code == 201
    case = response.json()

    assert case["data_label"] == "development_fixture"
    assert len(case["suppliers"]) == 3
    assert len(case["quotations"]) == 5
    assert len(case["evidence"]) == 8
    assert case["latest_decision_package"]["recommendation"]["supplier_name"] == "Fixture Supplier B"

    rows = case["latest_decision_package"]["comparison"]
    supplier_a = next(row for row in rows if row["supplier_name"] == "Fixture Supplier A")
    supplier_c = next(row for row in rows if row["supplier_name"] == "Fixture Supplier C")
    assert "Lead time is unknown" in supplier_a["unknowns"]
    assert "Delivery charge is unknown" in supplier_c["unknowns"]


def test_requirement_correction_creates_a_new_version(client) -> None:
    case = client.post("/api/demo").json()
    response = client.put(
        f"/api/cases/{case['id']}/requirements",
        json={
            "requirements": [
                {"key": "quantity", "label": "Requested quantity", "value": 250, "mandatory": True, "operator": "gte", "unit": "units"}
            ],
            "unresolved_questions": ["Is split delivery acceptable?"],
            "correction_note": "Buyer corrected the requested quantity.",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["version"] == 2
    assert len(body["case"]["requirement_versions"]) == 2
    assert body["case"]["requirements"]["requirements"][0]["value"] == 250
    assert body["case"]["status"] == "active"
    assert body["case"]["phase"] == "brief"


def test_new_quotation_marks_an_existing_decision_for_refresh(client) -> None:
    case = client.post("/api/demo").json()
    supplier = case["suppliers"][0]

    response = client.post(
        f"/api/cases/{case['id']}/quotations",
        json={
            "supplier_id": supplier["id"],
            "currency": "AED",
            "unit_price": "375",
            "quantity": 200,
            "delivery_charge": "800",
            "lead_time_days": 9,
            "minimum_order_quantity": 200,
        },
    )

    assert response.status_code == 201
    assert response.json()["revision"] == 3
    assert response.json()["case"]["status"] == "active"
    assert response.json()["case"]["phase"] == "clarification"


def test_text_document_upload_records_hash_and_extraction(client) -> None:
    case = client.post("/api/demo").json()
    response = client.post(
        f"/api/cases/{case['id']}/documents",
        files={"file": ("terms.txt", b"Delivery charge AED 1,200", "text/plain")},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["extraction_status"] == "extracted"
    assert body["text_preview"] == "Delivery charge AED 1,200"
    assert len(body["sha256"]) == 64


def test_unsupported_document_is_preserved_with_recoverable_status(client) -> None:
    case = client.post("/api/demo").json()
    response = client.post(
        f"/api/cases/{case['id']}/documents",
        files={"file": ("archive.bin", b"raw-data", "application/octet-stream")},
    )
    assert response.status_code == 201
    assert response.json()["extraction_status"].startswith("unsupported:")
    assert len(response.json()["sha256"]) == 64


def test_stop_is_persisted_and_blocks_comparison(client) -> None:
    case = client.post("/api/demo").json()
    stopped = client.post(f"/api/cases/{case['id']}/stop", json={"reason": "Buyer stopped this case."})
    assert stopped.status_code == 200
    assert stopped.json()["status"] == "stopped"
    assert client.post(f"/api/cases/{case['id']}/compare").status_code == 409


def test_duplicate_event_is_idempotent(client) -> None:
    case = client.post("/api/demo").json()
    payload = {"event_id": "mail-123", "event_type": "supplier_reply", "payload": {"subject": "Re: RFQ"}}
    first = client.post(f"/api/cases/{case['id']}/events", json=payload)
    second = client.post(f"/api/cases/{case['id']}/events", json=payload)
    assert first.json()["status"] == "processed"
    assert second.json()["status"] == "duplicate_ignored"
