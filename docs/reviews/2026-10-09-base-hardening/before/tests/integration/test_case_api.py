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
    source = next(item for item in case["evidence"] if item["supplier_id"] == supplier["id"])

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
            "source_evidence_id": source["id"],
        },
    )

    assert response.status_code == 201
    assert response.json()["revision"] == 3
    assert response.json()["case"]["status"] == "active"
    assert response.json()["case"]["phase"] == "clarification"


def test_direct_quote_requires_source_and_does_not_clear_other_replies(client) -> None:
    case = client.post("/api/demo").json()
    supplier = case["suppliers"][0]
    url = f"/api/cases/{case['id']}"
    raw = client.post(
        url + "/events",
        json={
            "event_id": "raw-reply-before-quote",
            "event_type": "supplier_reply",
            "payload": {"supplier_id": supplier["id"], "body": "Please review revised terms."},
        },
    )
    assert raw.status_code == 200
    pending = next(
        item for item in client.get(url).json()["messages"]
        if item["direction"] == "inbound" and item["status"] == "needs_review"
    )
    quote = {"supplier_id": supplier["id"], "currency": "AED", "unit_price": "375"}
    assert client.post(url + "/quotations", json=quote).status_code == 422
    other_source = next(item for item in case["evidence"] if item["supplier_id"] != supplier["id"])
    assert client.post(
        url + "/quotations", json={**quote, "source_evidence_id": other_source["id"]}
    ).status_code == 403
    source = next(item for item in case["evidence"] if item["supplier_id"] == supplier["id"])
    recorded = client.post(
        url + "/quotations", json={**quote, "source_evidence_id": source["id"]}
    )
    assert recorded.status_code == 201
    still_pending = next(item for item in recorded.json()["case"]["messages"] if item["id"] == pending["id"])
    assert still_pending["status"] == "needs_review"
    other_case = client.post("/api/demo").json()
    assert client.post(
        f"/api/cases/{other_case['id']}/messages/{pending['id']}/review",
        json={"note": "Checked"},
    ).status_code == 404
    assert client.post(
        url + f"/messages/{pending['id']}/review", json={"note": "   "}
    ).status_code == 422
    reviewed = client.post(
        url + f"/messages/{pending['id']}/review",
        json={"note": "Read the original reply; this quote is recorded separately."},
    )
    assert reviewed.status_code == 200
    assert next(item for item in reviewed.json()["messages"] if item["id"] == pending["id"])["status"] == "reviewed"


def test_later_quote_review_uses_the_exact_original_reply(client) -> None:
    case = client.post("/api/demo").json()
    supplier = case["suppliers"][0]
    url = f"/api/cases/{case['id']}"
    for event_id, body in [
        ("raw-quote-source", "New offer: 200 chairs at AED 365 each; lead 9 days."),
        ("raw-unrelated", "Our warranty terms also changed; please check."),
    ]:
        assert client.post(url + "/events", json={
            "event_id": event_id,
            "event_type": "supplier_reply",
            "payload": {"supplier_id": supplier["id"], "subject": event_id, "body": body},
        }).status_code == 200
    before = client.get(url).json()
    source_reply = next(item for item in before["messages"] if item["subject"] == "raw-quote-source")
    other_reply = next(item for item in before["messages"] if item["subject"] == "raw-unrelated")
    assert client.post(url + f"/messages/{source_reply['id']}/review", json={
        "note": "Checked the reply.",
        "quotation": {"supplier_id": supplier["id"], "currency": "AED"},
    }).status_code == 409
    assert next(item for item in client.get(url).json()["messages"] if item["id"] == source_reply["id"])["status"] == "needs_review"
    response = client.post(url + f"/messages/{source_reply['id']}/review", json={
        "note": "Checked the new price and lead time against this original reply.",
        "quotation": {
            "supplier_id": supplier["id"], "currency": "AED", "unit_price": "365",
            "quantity": 200, "lead_time_days": 9,
        },
    })
    assert response.status_code == 200
    reviewed = response.json()
    assert next(item for item in reviewed["messages"] if item["id"] == source_reply["id"])["status"] == "reviewed"
    assert next(item for item in reviewed["messages"] if item["id"] == other_reply["id"])["status"] == "needs_review"
    quote = next(item for item in reviewed["quotations"] if item["supplier_id"] == supplier["id"] and item["revision"] == 3)
    source = next(item for item in reviewed["evidence"] if item["id"] == quote["source_evidence_id"])
    assert source["passage"] == source_reply["body"]
    assert source["scope"] == "supplier_reply"
    assert client.post(url + f"/messages/{source_reply['id']}/review", json={
        "note": "Repeat review"
    }).status_code == 409
    assert len(client.get(url).json()["quotations"]) == len(reviewed["quotations"])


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
