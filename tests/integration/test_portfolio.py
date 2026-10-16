"""Portfolio reads stay truthful, bounded and separate from case commands."""

from datetime import UTC, datetime, timedelta

from saqr.contracts.schemas import CompletionInput, MandateInput


def create_recorded_case(
    client, title="Abu Dhabi event services", unresolved_questions=None
):
    response = client.post("/api/cases", json={
        "title": title,
        "description": "Source controlled services for an Abu Dhabi event.",
        "category": "professional-services",
        "jurisdiction": "Abu Dhabi, UAE",
        "language": "en",
        "mandate": MandateInput().model_dump(),
        "completion": CompletionInput().model_dump(),
        "requirements": [{
            "key": "supplier_count", "label": "Qualified suppliers", "value": 2,
            "mandatory": True, "operator": "gte", "unit": "suppliers",
        }],
        "unresolved_questions": unresolved_questions or [],
    })
    assert response.status_code == 201
    return response.json()


def test_portfolio_separates_recorded_and_fixture_and_does_not_infer_role_execution(client):
    recorded = create_recorded_case(client)
    fixture = client.post("/api/demo").json()
    future = (datetime.now(UTC) + timedelta(minutes=5)).isoformat(timespec="seconds")
    repository = client.app.state.repository
    repository.database.execute(
        """INSERT INTO case_runs(
           case_id,status,stage,reason,state_json,steps_json,lease_until,lease_token,created_at,updated_at
           ) VALUES (?,?,?,?,?,?,?,?,?,?)""",
        (
            recorded["id"], "running", "research", "Processing the case", "{}",
            '{"brief":{"status":"complete"}}', future, "lease-test",
            recorded["created_at"], recorded["updated_at"],
        ),
    )

    response = client.get("/api/portfolio", params={"data_class": "recorded"})
    assert response.status_code == 200
    portfolio = response.json()
    assert [item["id"] for item in portfolio["items"]] == [recorded["id"]]
    assert fixture["id"] not in str(portfolio)
    assert portfolio["counts"]["processing_cases"] == 1
    item = portfolio["items"][0]
    assert item["location"]["region"] == "abu_dhabi"
    assert item["execution"]["case_processing"] is True
    assert item["execution"]["confirmed_executing_role"] is None
    assert "last recorded stage" in item["execution"]["label"]
    assert next(role for role in portfolio["roles"] if role["stage"] == "research")["confirmed_running"] == 0

    fixtures = client.get("/api/portfolio", params={"data_class": "fixture"}).json()
    assert fixture["id"] in {item["id"] for item in fixtures["items"]}
    assert recorded["id"] not in {item["id"] for item in fixtures["items"]}
    assert client.get("/api/portfolio", params={"region": "unknown"}).status_code == 422


def test_buyer_attention_is_independent_of_execution_state(client):
    case = create_recorded_case(
        client,
        "Executive event photography",
        ["What is the confirmed event access window?"],
    )

    portfolio = client.get("/api/portfolio").json()
    assert portfolio["counts"]["needs_buyer_cases"] == 1
    item = portfolio["items"][0]
    assert item["execution"]["state"] == "not_started"
    assert item["buyer_attention"] == {
        "needs_buyer": True,
        "reason": "1 sourcing question remains unresolved.",
    }

    attention = client.get("/api/portfolio", params={"state": "needs_buyer"}).json()
    assert attention["total"] == 1
    assert attention["items"][0]["id"] == case["id"]
    assert client.get(
        "/api/portfolio", params={"state": "not_started"}
    ).json()["total"] == 1


def test_portfolio_supplier_quote_reply_and_knowledge_destinations_are_source_linked(client):
    case = create_recorded_case(client, "Event photography")
    url = f"/api/cases/{case['id']}"
    supplier = client.post(url + "/suppliers", json={"name": "Bright Frame Studio"}).json()
    evidence = client.post(url + "/evidence", json={
        "supplier_id": supplier["id"], "claim_key": "quotation",
        "claim_type": "commercial_terms", "value": {"unit_price": "2500"},
        "evidence_status": "supplier_stated", "source_label": "Supplier quotation",
        "passage": "AED 2,500 for the event, subject to the stated hours.",
        "scope": "supplier_reply", "confidentiality": "reusable",
    }).json()
    quote = client.post(url + "/quotations", json={
        "supplier_id": supplier["id"], "currency": "AED", "unit_price": "2500",
        "quantity": 2, "source_evidence_id": evidence["id"],
    })
    assert quote.status_code == 201
    revised_quote = client.post(url + "/quotations", json={
        "supplier_id": supplier["id"], "currency": "AED", "unit_price": "2650",
        "quantity": 2, "source_evidence_id": evidence["id"],
    })
    assert revised_quote.status_code == 201
    repository = client.app.state.repository
    repository.database.execute(
        """INSERT INTO messages(
           id,case_id,supplier_id,direction,subject,body,status,dedupe_key,created_at
           ) VALUES (?,?,?,?,?,?,?,?,?)""",
        (
            "message-needs-review", case["id"], supplier["id"], "inbound",
            "Updated overtime condition", "Overtime is charged after eight hours.",
            "needs_review", "reply-portfolio-test", case["created_at"],
        ),
    )

    suppliers = client.get("/api/portfolio/suppliers").json()
    assert suppliers["counts"]["supplier_records"] == 1
    supplier_item = suppliers["items"][0]
    assert supplier_item["identity_status"] == "case_linked_record"
    assert supplier_item["pending_replies"] == 1
    assert supplier_item["destination"] == {
        "case_id": case["id"], "view": "suppliers", "supplier_id": supplier["id"]
    }

    summary = client.get("/api/portfolio").json()
    assert summary["counts"]["current_quotations"] == 1
    assert summary["counts"]["quotation_revisions"] == 2

    inbox = client.get("/api/portfolio/quotations").json()
    assert inbox["counts"] == {"quotations": 1, "replies_needing_review": 1}
    assert {item["item_type"] for item in inbox["items"]} == {"quotation", "raw_reply"}
    assert next(item for item in inbox["items"] if item["item_type"] == "quotation")["revision"] == 2
    assert next(item for item in inbox["items"] if item["item_type"] == "raw_reply")["id"] == "message-needs-review"

    knowledge = client.get("/api/portfolio/knowledge").json()
    assert knowledge["total"] == 1
    assert knowledge["items"][0]["id"] == evidence["id"]
    assert knowledge["items"][0]["freshness_warning"] == "No expiry supplied; recheck required."

    search = client.get("/api/search", params={"q": "Bright Frame"})
    assert search.status_code == 200
    assert next(group for group in search.json()["groups"] if group["kind"]=="suppliers")["total"] == 1
    assert next(group for group in search.json()["groups"] if group["kind"]=="suppliers")["items"][0]["target"]["supplier_id"] == supplier["id"]
    evidence_search = client.get("/api/search", params={"q": "Supplier quotation"}).json()
    knowledge_result = next(group for group in evidence_search["groups"] if group["kind"]=="knowledge")["items"][0]
    assert knowledge_result["excerpt"].startswith("AED 2,500")
    assert "passage" not in knowledge_result


def test_portfolio_cursor_rejects_filter_mismatch_without_mutating_records(client):
    for index in range(3):
        create_recorded_case(client, f"Recorded case {index}")
    first = client.get("/api/portfolio", params={"limit": 1}).json()
    assert first["total"] == 3 and first["next_cursor"]
    second = client.get("/api/portfolio", params={"limit": 1, "cursor": first["next_cursor"]})
    assert second.status_code == 200
    third = client.get("/api/portfolio", params={
        "limit": 1, "cursor": second.json()["next_cursor"],
    })
    assert third.status_code == 200
    paged_ids = [first["items"][0]["id"], second.json()["items"][0]["id"], third.json()["items"][0]["id"]]
    assert len(set(paged_ids)) == 3
    mismatch = client.get("/api/portfolio", params={
        "limit": 1, "state": "not_started", "cursor": first["next_cursor"],
    })
    assert mismatch.status_code == 422
    assert len(client.get("/api/cases").json()) == 3
