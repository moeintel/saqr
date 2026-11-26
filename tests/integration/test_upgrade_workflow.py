"""Reject stale drafts, lost questions, duplicate dispatch and unsafe resume."""

import json
from saqr.contracts.schemas import CompletionInput, MandateInput
from saqr.model_service.service import ReplayModelService
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository
from saqr.workflows.recovery import recover


def setup_case(client):
    case = client.post("/api/demo").json()
    return case, f"/api/cases/{case['id']}"


def test_case_list_exposes_read_only_buyer_desk_summary(client):
    case, url = setup_case(client)
    repository = client.app.state.repository
    repository.database.execute(
        """INSERT INTO unresolved_questions(
            id,case_id,supplier_id,question,materiality,status,created_at
        ) VALUES (?,?,?,?,?,'open',?)""",
        (
            "question-supplier-only",
            case["id"],
            case["suppliers"][0]["id"],
            "Please confirm the supplier condition",
            "material",
            "2026-10-06T12:00:00+00:00",
        ),
    )
    client.post(url + "/compare")
    client.post(url + "/continue")
    listed = next(item for item in client.get("/api/cases").json() if item["id"] == case["id"])
    assert listed["current_requirements"] == case["requirements"]["requirements"]
    assert listed["original_requirements"] == case["requirements"]["requirements"]
    assert listed["run"]["status"] == "waiting"
    assert listed["run"]["state"]["waiting"]
    assert listed["latest_decision_package"]["id"]
    assert listed["latest_decision_package"]["is_stale"] is False
    assert listed["latest_activity"]["event_type"]
    assert listed["replies_needing_review"] == 0
    assert listed["open_question_count"] == 0


def test_case_list_keeps_missing_run_and_stale_decision_explicit(client):
    case, url = setup_case(client)
    revised = [
        {**requirement, "value": 250}
        if requirement["key"] == "quantity"
        else requirement
        for requirement in case["requirements"]["requirements"]
    ]
    client.put(
        url + "/requirements",
        json={
            "requirements": revised,
            "correction_note": "Buyer corrected quantity",
            "expected_version": 1,
        },
    )
    listed = next(item for item in client.get("/api/cases").json() if item["id"] == case["id"])
    assert listed["run"] is None
    assert listed["latest_decision_package"]["is_stale"] is True
    assert next(r for r in listed["current_requirements"] if r["key"] == "quantity")["value"] == 250


def use_model(client, sources=None):
    client.app.state.flow.model = ReplayModelService(
        {"brief": {"text": "Review current requirements.", "source_ids": sources or []}}
    )


def test_intake_uses_model_service_then_waits_for_buyer_confirmation(client):
    requests = []

    class RecordingReplayModelService(ReplayModelService):
        def complete(self, request):
            requests.append(request)
            return super().complete(request)

    client.app.state.flow.model = RecordingReplayModelService(
        {
            "intake": {
                "title": "Leadership event photography",
                "category": "professional-services",
                "jurisdiction": "UAE",
                "requirements": [
                    {
                        "key": "photographer_count",
                        "label": "Professional photographers",
                        "value": 2,
                        "mandatory": True,
                        "operator": "gte",
                        "unit": "people",
                    },
                    {
                        "key": "usage_rights",
                        "label": "Event image usage rights",
                        "value": True,
                        "mandatory": True,
                        "operator": "true",
                        "unit": None,
                    },
                ],
                "unresolved_questions": [
                    {
                        "key": "maximum_budget",
                        "label": "Maximum budget",
                        "question": "What is the maximum budget, if fixed?",
                        "mandatory": True,
                        "operator": "lte",
                        "unit": "AED",
                    }
                ],
            }
        }
    )
    interpretation = client.post(
        "/api/intake/interpret",
        json={
            "description": "We need two professional photographers for a leadership event in Abu Dhabi with image usage rights."
        },
    )
    assert interpretation.status_code == 200
    proposal = interpretation.json()
    assert proposal["interpretation_mode"] == "model"
    assert proposal["attribution"]["label"] == "Development replay"
    assert proposal["requirements"][0]["value"] == 2
    assert requests[0].max_output_tokens == 4096
    assert requests[0].timeout_seconds == 30
    assert requests[0].reasoning_effort == "low"
    assert requests[0].response_schema["properties"]["requirements"]["items"]["$ref"] == "#/$defs/RequirementInput"
    assert requests[0].prompt_version == "sourcing-intake-v4-exact-money"
    assert client.get("/api/cases").json() == []

    created = client.post(
        "/api/cases",
        json={
            "title": proposal["title"],
            "description": proposal["description"],
            "category": proposal["category"],
            "jurisdiction": proposal["jurisdiction"],
            "mandate": MandateInput().model_dump(),
            "completion": CompletionInput().model_dump(),
            "requirements": proposal["requirements"],
            "unresolved_questions": [
                proposal["unresolved_questions"][0]["question"]
            ],
        },
    )
    assert created.status_code == 201
    case = created.json()
    assert case["active_requirement_version"] == 1
    assert [q["question"] for q in case["questions"] if q["status"] == "open"] == [
        "What is the maximum budget, if fixed?"
    ]
    assert not case["suppliers"] and not case["messages"]


def test_intake_labels_deterministic_fallback_when_model_is_unavailable(client):
    response = client.post(
        "/api/intake/interpret",
        json={"description": "Please find suitable chairs for our team."},
    )
    assert response.status_code == 200
    proposal = response.json()
    assert proposal["interpretation_mode"] == "deterministic_fallback"
    assert proposal["attribution"]["label"] == "Deterministic extraction"
    assert "K2 was unavailable" in proposal["notice"]
    assert proposal["unresolved_questions"]
    assert client.get("/api/cases").json() == []


def test_draft_persistence_idempotency_and_fact_preservation(client, app_paths):
    case, url = setup_case(client)
    use_model(client)
    request = {"surface": "brief", "request_key": "generation-one"}
    draft = client.post(url + "/drafts", json=request).json()
    assert (
        draft["status"] == "proposed"
        and draft["model"]["label"] == "Development replay"
    )
    assert client.post(url + "/drafts", json=request).json()["id"] == draft["id"]
    reopened = CaseRepository(Database(app_paths["database"]))
    assert reopened.require_draft(case["id"], draft["id"])["body"] == draft["body"]
    assert (
        client.patch(
            url + "/drafts/" + draft["id"],
            json={"action": "apply", "body": "Buyer-edited narrative."},
        ).status_code
        == 200
    )
    after = client.get(url).json()
    assert (
        after["requirements"] == case["requirements"]
        and after["quotations"] == case["quotations"]
    )
    assert (
        not after["messages"]
        and after["drafts"][0]["body"] == "Buyer-edited narrative."
    )


def test_changed_requirements_reject_apply_but_preserve_edited_draft(client):
    case, url = setup_case(client)
    use_model(client)
    draft = client.post(
        url + "/drafts", json={"surface": "brief", "request_key": "stale-draft"}
    ).json()
    revised = [
        {**r, "value": 250} if r["key"] == "quantity" else r
        for r in case["requirements"]["requirements"]
    ]
    payload = {
        "requirements": revised,
        "correction_note": "Buyer corrected quantity",
        "expected_version": 1,
    }
    assert client.put(url + "/requirements", json=payload).status_code == 200
    assert (
        client.patch(
            url + "/drafts/" + draft["id"],
            json={"action": "apply", "body": "Keep my edit"},
        ).status_code
        == 409
    )
    assert (
        client.patch(
            url + "/drafts/" + draft["id"],
            json={"action": "save", "body": "Keep my edit"},
        ).status_code
        == 200
    )
    assert client.get(url).json()["drafts"][0]["body"] == "Keep my edit"
    assert client.put(url + "/requirements", json=payload).status_code == 409


def test_unavailable_model_and_unsupported_citation_cannot_fake_success(client):
    case, url = setup_case(client)
    failed = client.post(
        url + "/drafts", json={"surface": "brief", "request_key": "not-configured"}
    ).json()
    assert failed["status"] == "failed" and "No runtime model" in failed["error"]
    use_model(client, ["another-case-source"])
    failed = client.post(
        url + "/drafts", json={"surface": "brief", "request_key": "bad-citation"}
    ).json()
    assert failed["status"] == "failed" and "unsupported source" in failed["error"]
    assert client.get(url).json()["requirements"] == case["requirements"]


def test_drafts_are_case_bound_and_cannot_overwrite_newly_applied_text(client):
    case, url = setup_case(client)
    other, other_url = setup_case(client)
    use_model(client)
    a = client.post(
        url + "/drafts", json={"surface": "brief", "request_key": "parent-draft-a"}
    ).json()
    b = client.post(
        url + "/drafts", json={"surface": "brief", "request_key": "parent-draft-b"}
    ).json()
    assert (
        client.patch(
            other_url + "/drafts/" + a["id"], json={"action": "apply"}
        ).status_code
        == 404
    )
    assert (
        client.patch(url + "/drafts/" + a["id"], json={"action": "apply"}).status_code
        == 200
    )
    assert (
        client.patch(url + "/drafts/" + b["id"], json={"action": "apply"}).status_code
        == 409
    )


def test_continue_sends_once_and_waits_across_restart(client, app_paths):
    case, url = setup_case(client)
    assert client.post(url + "/continue").status_code == 202
    waiting = client.get(url).json()
    assert waiting["run"]["status"] == "waiting", waiting["run"]
    assert len(waiting["messages"]) == 2 and all(
        m["status"] == "sent" for m in waiting["messages"]
    )
    assert len(waiting["run"]["steps"]) == 5
    assert waiting["agent_entries"]["qualification"]["first"]["source_agent"] == "supplier_intelligence"
    assert waiting["agent_entries"]["outreach"]["first"]["source_agent"] == "supplier_intelligence"
    assert "brief" not in waiting["agent_entries"]
    client.post(url + "/continue")
    continued = client.get(url).json()
    assert len(continued["messages"]) == 2
    assert continued["agent_entries"] == waiting["agent_entries"]  # Rechecking is not a new handover.
    reopened = CaseRepository(Database(app_paths["database"]))
    recover(reopened, client.app.state.mailbox)
    assert len(reopened.get_case_view(case["id"])["messages"]) == 2


def test_reply_resumes_without_duplicate_quote_on_callback_retry(client):
    case, url = setup_case(client)
    client.post(url + "/continue")
    supplier = next(s for s in case["suppliers"] if s["name"].endswith("A"))
    payload = {
        "event_id": "supplier-a-reply-1",
        "event_type": "supplier_reply",
        "payload": {
            "supplier_id": supplier["id"],
            "subject": "Revised offer",
            "body": "200 units, AED 400 each, delivery 800, lead 8 days, minimum 100.",
            "quotation": {
                "currency": "AED",
                "quantity": 200,
                "unit_price": "400",
                "delivery_charge": "800",
                "lead_time_days": 8,
                "minimum_order_quantity": 100,
            },
        },
    }
    assert client.post(url + "/events", json=payload).json()["status"] == "processed"
    assert (
        client.post(url + "/events", json=payload).json()["status"]
        == "duplicate_ignored"
    )
    after = client.get(url).json()
    assert len(after["quotations"]) == 6
    assert len([m for m in after["messages"] if m["direction"] == "inbound"]) == 1
    assert (
        after["latest_decision_package"]["recommendation"]["supplier_name"]
        == "Fixture Supplier B"
    )
    row = next(r for r in after['latest_decision_package']['comparison'] if r['supplier_id'] == supplier['id'])
    assert row['commercial_action'] == 'HOLD'
    assert any('material commercial terms' in text for text in row['unknowns'])
    assert after["run"]["status"] == "waiting", after["run"]


def test_follow_up_limit_and_stop_override_recovery(client, repository):
    case, url = setup_case(client)
    client.post(url + "/continue")
    for _ in range(3):
        run = client.get(url).json()["run"]
        for wait in run["state"]["waiting"].values():
            wait["due"] = "2000-01-01T00:00:00+00:00"
        repository.database.execute(
            "UPDATE case_runs SET state_json=?,next_due_at='2000-01-01T00:00:00+00:00',status='waiting' WHERE case_id=?",
            (json.dumps(run["state"]), case["id"]),
        )
        recover(repository, client.app.state.mailbox)
    after = client.get(url).json()
    assert after["run"]["status"] == "needs_buyer", after["run"]
    assert len([m for m in after["messages"] if m["direction"] == "outbound"]) == 6
    assert "follow-up limit" in after["run"]["reason"]
    client.post(url + "/stop", json={"reason": "Buyer stops the run"})
    assert client.post(url + "/continue").status_code == 409
    recover(repository, client.app.state.mailbox)
    assert client.get(url).json()["status"] == "stopped"


def test_requirement_revision_preserves_questions_unless_explicitly_corrected(client):
    case = client.post(
        "/api/cases",
        json={
            "title": "Unspecified chairs",
            "description": "Please find suitable chairs for our team.",
            "mandate": MandateInput().model_dump(),
            "completion": CompletionInput().model_dump(),
        },
    ).json()
    url = f"/api/cases/{case['id']}"
    before = [q["question"] for q in case["questions"] if q["status"] == "open"]
    assert before
    revised = client.put(
        url + "/requirements",
        json={
            "requirements": case["requirements"]["requirements"],
            "correction_note": "Preserve unknowns",
        },
    ).json()["case"]
    assert [
        q["question"] for q in revised["questions"] if q["status"] == "open"
    ] == before
    client.post(url + "/continue")
    assert client.get(url).json()["run"]["status"] == "needs_buyer"


def test_case_evidence_invalidates_supplier_draft_and_queued_message(
    client, repository
):
    from saqr.workflows.outbox import deliver_pending

    case, url = setup_case(client)
    supplier = case["suppliers"][0]
    client.app.state.flow.model = ReplayModelService(
        {"rfq": {"text": "Please confirm applicable terms.", "source_ids": []}}
    )
    draft = client.post(
        url + "/drafts",
        json={
            "surface": "rfq",
            "supplier_id": supplier["id"],
            "request_key": "case-evidence",
        },
    ).json()
    key = client.app.state.flow.queue_message(
        case["id"],
        supplier["id"],
        action_type="clarify_terms",
        subject="Current terms",
        body="Please confirm current terms.",
    )
    client.post(
        url + "/evidence",
        json={
            "claim_key": "buyer_condition",
            "claim_type": "requirement",
            "value": "No substitutions",
            "evidence_status": "supported",
            "source_label": "Buyer clarification",
            "passage": "No substitutions are permitted.",
        },
    )
    assert (
        client.patch(
            url + "/drafts/" + draft["id"], json={"action": "apply"}
        ).status_code
        == 409
    )
    assert client.get(url).json()["latest_decision_package"]["is_stale"]
    assert (
        deliver_pending(repository, client.app.state.mailbox)[0]["status"]
        == "cancelled"
    )
    assert (
        repository.database.fetch_one(
            "SELECT status FROM messages WHERE dedupe_key=?", (key,)
        )["status"]
        == "cancelled"
    )


def test_stop_cancels_all_pending_representations(client, repository):
    case, url = setup_case(client)
    supplier = case["suppliers"][0]
    key = client.app.state.flow.queue_message(
        case["id"],
        supplier["id"],
        action_type="clarify_terms",
        subject="Current terms",
        body="Please confirm current terms.",
    )
    assert (
        client.post(
            url + "/stop", json={"reason": "Buyer stopped before dispatch"}
        ).status_code
        == 200
    )
    for table, field in [
        ("outbox", "intent_key"),
        ("messages", "dedupe_key"),
        ("actions", "idempotency_key"),
    ]:
        assert (
            repository.database.fetch_one(
                f"SELECT status FROM {table} WHERE {field}=?", (key,)
            )["status"]
            == "cancelled"
        )
    assert recover(repository, client.app.state.mailbox)["delivered"] == []


def test_replies_complete_the_run_and_raw_reply_requires_review(client, repository):
    case, url = setup_case(client)
    reviewed_quote = next(q for q in case['quotations'] if q.get('commercial'))
    reviewed_passage = next(e['passage'] for e in case['evidence'] if e['id'] == reviewed_quote['source_evidence_id'])
    client.post(url + "/continue")
    a = case["suppliers"][0]["id"]
    raw = {
        "event_id": "raw-reply-check",
        "event_type": "supplier_reply",
        "payload": {
            "supplier_id": a,
            "body": "We revised our conditions; please review the attached terms.",
        },
    }
    client.post(url + "/events", json=raw)
    assert client.get(url).json()["run"]["status"] == "needs_buyer"
    for suffix, supplier in [("a", case["suppliers"][0]), ("c", case["suppliers"][2])]:
        reply = {
            "event_id": "reviewed-" + suffix,
            "event_type": "supplier_reply",
            "payload": {
                "supplier_id": supplier["id"],
                "body": reviewed_passage,
                "quotation": {
                    "currency": "AED",
                    "quantity": 200,
                    "unit_price": "410",
                    "delivery_charge": "1200",
                    "lead_time_days": 8,
                    "minimum_order_quantity": 100,
                    "valid_until": reviewed_quote['valid_until'],
                    "commercial": reviewed_quote['commercial'],
                },
            },
        }
        assert client.post(url + "/events", json=reply).status_code == 200
    pending = next(
        item for item in client.get(url).json()["messages"]
        if item["direction"] == "inbound" and item["status"] == "needs_review"
    )
    assert client.get(url).json()["run"]["status"] == "needs_buyer"
    assert client.post(
        url + f"/messages/{pending['id']}/review",
        json={"note": "Checked the earlier reply against the later sourced revision."},
    ).status_code == 200
    final = client.get(url).json()
    assert final["run"]["status"] == "complete", final["run"]
    assert final["latest_decision_package"]["status"] == "decision_ready"
    assert not final["latest_decision_package"]["is_stale"]
    message_count = len(final["messages"])
    recover(repository, client.app.state.mailbox)
    assert len(client.get(url).json()["messages"]) == message_count


def test_concurrent_workers_dispatch_one_saved_intent(client, repository):
    from concurrent.futures import ThreadPoolExecutor
    from saqr.workflows.outbox import deliver_pending

    case, _ = setup_case(client)
    client.app.state.flow.queue_message(
        case["id"],
        case["suppliers"][0]["id"],
        action_type="clarify_terms",
        subject="Terms",
        body="Please confirm applicable terms.",
    )
    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(
            executor.map(
                lambda _: deliver_pending(repository, client.app.state.mailbox),
                range(2),
            )
        )
    assert sum(len(result) for result in results) == 1
    outbox = repository.database.fetch_all(
        "SELECT * FROM outbox WHERE case_id=?", (case["id"],)
    )
    assert (
        len(outbox) == 1
        and outbox[0]["attempt_count"] == 1
        and outbox[0]["status"] == "sent"
    )


def test_date_only_evidence_is_normalized_before_acc(client):
    _, url = setup_case(client)
    evidence = {
        "claim_key": "dated_source",
        "claim_type": "source",
        "value": "Expired",
        "evidence_status": "supported",
        "source_label": "Dated passage",
        "passage": "Valid until 1 January 2000",
        "valid_until": "2000-01-01",
    }
    saved = client.post(url + "/evidence", json=evidence)
    assert saved.status_code == 201 and saved.json()["valid_until"].endswith("+00:00")
    assert client.post(url + "/controller").status_code == 200
    assert (
        client.post(
            url + "/evidence", json={**evidence, "valid_until": "invalid-date"}
        ).status_code
        == 422
    )


def test_intake_rejects_unknown_values_and_action_strings_as_known_facts(client):
    for value,operator in [('unconfirmed','equals'),('Review the offer','true')]:
        client.app.state.flow.model = ReplayModelService({'intake':{
            'title':'Synthetic offer review','category':'service review','jurisdiction':'Unconfirmed',
            'requirements':[{'key':'scope','label':'Required scope','value':value,'mandatory':True,'operator':operator,'unit':None}],
            'unresolved_questions':[],
        }})
        response=client.post('/api/intake/interpret',json={'description':'Review a service offer; required scope is unconfirmed.'})
        assert response.status_code == 200
        assert response.json()['interpretation_mode'] == 'deterministic_fallback'
        assert client.get('/api/cases').json() == []


def test_intake_fallback_never_infers_supplier_location_from_currency(client):
    response=client.post('/api/intake/interpret',json={'description':'Review an event offer. Use AED for planning; event location is unconfirmed.'})
    proposal=response.json()
    assert proposal['interpretation_mode']=='deterministic_fallback'
    assert proposal['jurisdiction']=='Unconfirmed'
    assert not any(r['key']=='jurisdiction' for r in proposal['requirements'])
    assert any(q['key']=='jurisdiction' and q['mandatory'] for q in proposal['unresolved_questions'])
    assert client.get('/api/cases').json()==[]
