from saqr.controls.operations import RuntimeControl

from test_portfolio import create_recorded_case


def add_reply(client, case, supplier, key, subject="Revised quotation"):
    response = client.post(f"/api/cases/{case}/events", json={
        "event_id": f"engage-test-{key}", "event_type": "supplier_reply",
        "payload": {"supplier_id": supplier, "subject": subject, "body": "Freight included. Installation is pending."},
    })
    assert response.status_code == 200, response.text


def test_engage_is_scoped_and_links_native_reply_review_quotes_and_unsent_drafts(client):
    first = create_recorded_case(client, "Research robot arms")["id"]
    second = create_recorded_case(client, "Robotics test bench")["id"]
    hidden = create_recorded_case(client, "Private inaccessible case")["id"]
    app = client.app.state
    actor = app.access.ensure_development_principal().id

    def supplier(case, website):
        response = client.post(f"/api/cases/{case}/suppliers", json={"name": "Falcon Lab Robotics", "website": website})
        assert response.status_code == 201
        return response.json()["id"]

    a = supplier(first, "https://falcon.example")
    b = supplier(second, "https://falcon.example/")
    c = supplier(second, "https://other-falcon.example")
    d = supplier(hidden, "https://falcon.example")
    for case, sid, key in [(first,a,"revision"), (second,b,"bench"), (second,c,"different"), (hidden,d,"hidden")]:
        add_reply(client, case, sid, key)
    app.access.revoke_case(actor, hidden)
    repo = app.repository
    inbox_url = "/api/portfolio/engage"
    listing = client.get(inbox_url).json()
    assert listing["total"] == listing["counts"]["replies_needing_review"] == 3
    rows = {item["supplier_id"]: item for item in listing["items"]}
    assert set(rows) == {a,b,c}
    assert rows[a]["supplier_group"] == rows[b]["supplier_group"] != rows[c]["supplier_group"]
    assert rows[b]["case_id"] == rows[c]["case_id"] != rows[a]["case_id"]
    assert client.get(inbox_url, params={"data_class":"fixture"}).json()["items"] == []

    page = client.get(inbox_url, params={"limit":1}).json()
    next_page = client.get(inbox_url, params={"limit":1,"cursor":page["next_cursor"]}).json()
    assert page["items"][0]["id"] != next_page["items"][0]["id"]
    assert client.get(inbox_url, params={"limit":1,"cursor":page["next_cursor"],"folder":"drafts"}).status_code == 422
    assert client.get(f"/api/cases/{hidden}/engage/{d}").status_code == 403
    base = f"/api/cases/{first}"
    thread_url = f"{base}/engage/{a}"
    assert client.get(f"{base}/engage/{b}").status_code in {403,404}
    reply, = client.get(thread_url).json()["messages"]

    response = client.post(f"{base}/messages/{reply['id']}/review", json={
        "note": "Freight confirmed. Installation remains open.",
        "quotation": {"supplier_id":a,"currency":"AED","unit_price":"1500","quantity":2},
    })
    assert response.status_code == 200, response.text
    assert client.get(inbox_url).json()["total"] == 2
    result = client.get(thread_url).json()
    assert result["messages"][0]["status"] == "reviewed"
    assert result["quotations"][0]["source_message_id"] == reply["id"]
    assert client.get(inbox_url, params={"folder":"quotations"}).json()["items"][0]["supplier_id"] == a
    assert client.get(inbox_url, params={"folder":"quotations","q":result["quotations"][0]["id"]}).json()["total"] == 1
    first_offer = result["quotations"][0]
    assert first_offer["quoted_grand_total"] is None
    assert first_offer["validity"]["status"] == "unspecified"
    add_reply(client, first, a, "current-offer", "Updated terms")
    latest = next(row for row in client.get(thread_url).json()["messages"] if row["status"]=="needs_review")
    revised = client.post(f"{base}/messages/{latest['id']}/review", json={
        "note":"Reviewed the revised price and expiry.",
        "quotation":{"supplier_id":a,"currency":"AED","unit_price":"1600","quantity":2,
                     "lead_time_days":35,"valid_until":"2000-01-02T12:00:00+00:00"},
    })
    assert revised.status_code == 200, revised.text
    offers = client.get(inbox_url, params={"folder":"quotations"}).json()
    row, = offers["items"]
    assert row["offer"]["revision"] == 2 and row["offer"]["source_message_id"] == latest["id"]
    assert row["offer"]["lead_time_days"] == 35 and row["offer"]["validity"]["status"] == "expired"
    assert "commercial_json" not in row["offer"] and "terms_json" not in row["offer"]
    assert [quote["revision"] for quote in client.get(thread_url).json()["quotations"]] == [2,1]

    body = {"body":"Please confirm the installation date.", "request_key":"draft-test-key"}
    draft = client.post(thread_url+"/draft", json=body)
    assert draft.status_code == 201, draft.text
    assert client.post(thread_url+"/draft", json=body).json()["id"] == draft.json()["id"]
    assert client.post(thread_url+"/draft", json={**body,"body":"Changes."}).status_code in {400,409}
    saved, = client.get(thread_url).json()["drafts"]
    assert saved["body"] == body["body"] and saved["id"] == draft.json()["id"]
    edit_url = f"{thread_url}/draft/{saved['id']}"
    update = {"body":"Please confirm delivery and installation.", "edit_token":saved["edit_token"]}
    assert client.patch(f"{base}/engage/{b}/draft/{saved['id']}", json=update).status_code in {403,404}
    edited = client.patch(edit_url, json=update)
    assert edited.status_code == 200 and edited.json() == {"id":saved["id"],"status":"proposed"}
    assert client.patch(edit_url, json={**update,"body":"Stale edit."}).status_code == 409
    latest, = client.get(thread_url).json()["drafts"]
    assert latest["id"] == saved["id"] and latest["body"] == update["body"]
    assert repo.require_draft(first, saved["id"])["applied_at"] is None
    actions = client.get(inbox_url, params={"folder":"action"}).json()
    assert {item["supplier_id"] for item in actions["items"]} == {a,b,c}
    assert client.get(inbox_url, params={"folder":"drafts"}).json()["items"][0]["supplier_id"] == a
    assert not repo.database.fetch_all("SELECT id FROM messages WHERE direction='outbound'")
    assert not repo.database.fetch_all("SELECT id FROM outbox")
    assert not repo.database.fetch_all("SELECT id FROM model_calls")

    runtime = RuntimeControl(repo.database)
    runtime.set_draining(actor=actor, expected_version=runtime.snapshot()["version"],
                         reason="Verify that closed dispatch rejects an additional reply draft.")
    denied = client.post(thread_url+"/draft", json={**body,"request_key":"another-test-key"})
    assert denied.status_code == 503 and "draining" in denied.json()["detail"]
    assert client.patch(edit_url,json={**update,"edit_token":latest["edit_token"]}).status_code == 503
    app.access.grant_case(actor, first, "view", granted_by=actor)
    assert not client.get(thread_url).json()["can_write"]
    assert client.post(thread_url+"/draft", json=body).status_code == 403
