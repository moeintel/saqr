"""Buyer authority is explicit, durable and honest in academic projections."""

import hashlib
import shutil

from saqr.contracts.schemas import CompletionInput, MandateInput
from saqr.integrations.mailbox.sandbox import SandboxMailbox
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository
from saqr.workflows.outbox import deliver_pending, stage_message


def payload():
    return {
        "title": "Office chairs",
        "description": "Source ergonomic chairs for the current office requirement.",
        "mandate": MandateInput().model_dump(),
        "completion": CompletionInput().model_dump(),
    }


def test_creation_requires_explicit_authority_and_never_delegates_purchase(client):
    request = payload()
    assert client.post("/api/cases", json={"title": request["title"], "description": request["description"]}).status_code == 422
    assert client.post("/api/cases", json={**request, "mandate": {**request["mandate"], "purchase_authority": True}}).status_code == 422
    assert client.post("/api/cases", json={**request, "mandate": {**request["mandate"], "allowed_actions": ["award"]}}).status_code == 422
    created = client.post("/api/cases", json=request)
    assert created.status_code == 201
    case = created.json()
    assert case["active_authority_version"] == 1
    assert case["authority_versions"][0]["mandate"] == request["mandate"]
    assert case["authority_versions"][0]["completion"] == request["completion"]


def test_authority_revision_stales_decision_and_rejects_conflict(client):
    case = client.post("/api/demo").json()
    url = f"/api/cases/{case['id']}"
    assert case["latest_decision_package"]["is_stale"] is False
    mandate = {**case["mandate"], "max_follow_ups": 0}
    response = client.put(url + "/authority", json={
        "mandate": mandate, "completion": case["completion"],
        "reason": "Buyer removed follow-up permission", "expected_version": 1,
    })
    assert response.status_code == 200
    changed = response.json()["case"]
    assert changed["active_authority_version"] == 2
    assert changed["status"] == "active"
    assert changed["latest_decision_package"]["is_stale"] is True
    assert [item["version"] for item in changed["authority_versions"]] == [1, 2]
    assert changed["authority_versions"][1]["reason"] == "Buyer removed follow-up permission"
    assert client.put(url + "/authority", json={
        "mandate": mandate, "completion": case["completion"],
        "reason": "Stale edit must fail", "expected_version": 1,
    }).status_code == 409


def test_authority_change_cancels_queued_sandbox_send(client, app_paths):
    case = client.post("/api/demo").json()
    repository = client.app.state.repository
    supplier = case["suppliers"][0]
    stage_message(
        repository, case_id=case["id"], supplier_id=supplier["id"],
        intent_key="authority-change-pending-send",
        payload={"to": supplier["name"], "subject": "RFQ", "body": "Please quote."},
    )
    changed = client.put(f"/api/cases/{case['id']}/authority", json={
        "mandate": {**case["mandate"], "allowed_actions": ["compare_offers"]},
        "completion": case["completion"], "reason": "Pause routine correspondence",
        "expected_version": 1,
    })
    assert changed.status_code == 200
    assert deliver_pending(repository, SandboxMailbox(app_paths["mailbox"]))[0]["status"] == "cancelled"
    row = repository.database.fetch_one("SELECT status FROM outbox WHERE intent_key=?", ("authority-change-pending-send",))
    assert row["status"] == "cancelled"


def test_restoring_authority_does_not_revive_old_work_after_restart(client, app_paths):
    case = client.post("/api/demo").json()
    repository = client.app.state.repository
    supplier = case["suppliers"][0]
    stage_message(
        repository, case_id=case["id"], supplier_id=supplier["id"],
        intent_key="original-authority-send",
        payload={"to": supplier["name"], "subject": "RFQ", "body": "Please quote."},
    )
    for version, mandate in (
        (1, {**case["mandate"], "allowed_actions": ["compare_offers"]}),
        (2, case["mandate"]),
    ):
        response = client.put(f"/api/cases/{case['id']}/authority", json={
            "mandate": mandate, "completion": case["completion"],
            "reason": "Buyer revised the permitted routine work", "expected_version": version,
        })
        assert response.status_code == 200
    reopened = CaseRepository(Database(app_paths["database"]))
    current = reopened.get_case_view(case["id"])
    assert current["active_authority_version"] == 3
    assert current["mandate"] == case["mandate"]
    assert current["latest_decision_package"]["is_stale"] is True
    assert deliver_pending(reopened, SandboxMailbox(app_paths["mailbox"]))[0]["status"] == "cancelled"


def test_system_and_research_views_are_source_linked_without_supplier_payloads(client):
    case = client.post("/api/demo").json()
    record = client.get("/api/system-record", params={"case_id": case["id"]})
    assert record.status_code == 200
    assert record.json()["case"]["authority_version"] == 1
    assert "messages" not in record.json()
    assert "evidence" not in record.json()
    assert "input_json" not in str(record.json())
    research = client.get("/api/research-evidence")
    assert research.status_code == 200
    tracks = {item["id"]: item for item in research.json()["tracks"]}
    assert tracks["nlp"]["metrics"]["lexical_recall_at_3"] > tracks["nlp"]["metrics"]["concept_recall_at_3"]
    assert tracks["production"]["metrics"]["model_calls"] == 0
    assert tracks["production"]["protocol_status"] == "protocol_prepared_not_executed"
    artifact = client.get(research.json()["artifacts"]["nlp-result"]["url"])
    assert artifact.status_code == 200
    assert hashlib.sha256(artifact.content).hexdigest() == research.json()["artifacts"]["nlp-result"]["sha256"]
    assert client.get("/api/research-evidence/artifacts/../../var/saqr.db").status_code in {404, 405}


def test_migration_backfills_existing_case_authority(tmp_path):
    source = __import__("pathlib").Path(__file__).parents[2] / "backend/migrations"
    migrations = tmp_path / "migrations"
    migrations.mkdir()
    for name in ("001_init.sql", "002_drafts_and_runs.sql"):
        shutil.copy2(source / name, migrations / name)
    database = Database(tmp_path / "old.db", migrations)
    database.migrate()
    database.execute(
        """INSERT INTO cases(id,title,description,category,jurisdiction,language,status,phase,data_label,
           mandate_json,completion_json,active_requirement_version,created_at,updated_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        ("old", "Old case", "Prior version", "goods", "UAE", "en", "active", "brief",
         "user_supplied", '{"allowed_actions":["compare_offers"]}',
         '{"minimum_comparable_quotes":2}', 1, "2026-10-06T00:00:00Z", "2026-10-06T00:00:00Z"),
    )
    shutil.copy2(source / "003_authority_versions.sql", migrations / "003_authority_versions.sql")
    database.migrate()
    row = database.fetch_one("SELECT * FROM authority_versions WHERE case_id='old'")
    assert row["version"] == 1
    assert row["created_by"] == "legacy_migration"
    assert row["reason"] == "Migrated effective authority; explicit buyer confirmation was not recorded"
    assert database.fetch_one("SELECT active_authority_version FROM cases WHERE id='old'")["active_authority_version"] == 1
