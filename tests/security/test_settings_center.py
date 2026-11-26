from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from conftest import create_case
from saqr.api.app import create_app
from saqr.controls.identity import AuthSettings, CSRF_COOKIE, SESSION_COOKIE
from saqr.storage.repository import CaseRepository


def client_for(tmp_path: Path) -> TestClient:
    app = create_app(
        database_path=tmp_path / "saqr.db",
        document_path=tmp_path / "documents",
        mailbox_path=tmp_path / "mailbox",
        web_path=tmp_path / "missing-web",
        auth_settings=AuthSettings(
            environment="production",
            mode="oidc",
            issuer="https://identity.example",
            client_id="saqr-test",
            client_secret="test-secret",
            redirect_uri="https://saqr.example/api/auth/callback",
            session_minutes=60,
            cookie_secure=True,
        ),
    )
    return TestClient(app, base_url="https://testserver", headers={"X-Saqr-Money-Contract":"decimal-v1"})


def sign_in(
    client: TestClient,
    subject: str,
    *roles: str,
    case_id: str | None = None,
    access_level: str = "view",
) -> tuple[str, str]:
    access = client.app.state.access
    identity = client.app.state.identity
    principal = access.upsert_oidc_principal(
        issuer="https://identity.example",
        subject=subject,
        display_name=subject.replace("-", " ").title(),
        email=f"{subject}@example.test",
    )
    for role in roles:
        access.assign_role(principal.id, role, assigned_by="test")
    if case_id:
        access.grant_case(principal.id, case_id, access_level, granted_by="test")
    principal = access.get_principal(principal.id)
    session, csrf, _expires = identity.issue_session(principal)
    client.cookies.set(SESSION_COOKIE, session)
    client.cookies.set(CSRF_COOKIE, csrf)
    return principal.id, csrf


def active_config(client: TestClient, csrf: str) -> dict:
    response = client.get("/api/settings/administration")
    assert response.status_code == 200
    return next(
        item for item in response.json()["configurations"] if item["status"] == "active"
    )


def test_concurrent_preference_patches_preserve_each_field(tmp_path, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor, TimeoutError
    from threading import Event, current_thread
    from saqr.contracts.schemas import PersonalPreferencesInput
    from saqr.controls import settings as settings_module
    from saqr.controls.settings import SettingsService

    client = client_for(tmp_path)
    principal, _csrf = sign_in(client, "concurrent-preferences", "buyer")
    service = SettingsService(client.app.state.database, {})
    service.update_preferences(principal, PersonalPreferencesInput(appearance="light"))
    first_read, release = Event(), Event()
    original = settings_module.read_json

    def delayed_read(value, default=None):
        if current_thread().name.endswith("_0") and not first_read.is_set():
            first_read.set()
            assert release.wait(5)
        return original(value, default)

    monkeypatch.setattr(settings_module, "read_json", delayed_read)
    with ThreadPoolExecutor(max_workers=2, thread_name_prefix="preference") as pool:
        first = pool.submit(service.update_preferences, principal, PersonalPreferencesInput(last_workspace="cases"))
        assert first_read.wait(5)
        second = pool.submit(service.update_preferences, principal, PersonalPreferencesInput(appearance="dark"))
        try:
            second.result(timeout=.2)
        except TimeoutError:
            pass
        finally:
            release.set()
        first.result(timeout=5)
        second.result(timeout=5)
    values = service.preferences(principal)["values"]
    assert values["appearance"] == "dark"
    assert values["last_workspace"] == "cases"


def test_active_session_policy_applies_to_new_sessions_and_survives_restart(tmp_path):
    from datetime import datetime
    client = client_for(tmp_path)
    principal, csrf = sign_in(client, "session-policy-admin", "workspace_admin", "operator", "release_owner")
    config = active_config(client, csrf)["config"]
    config["session_minutes"] = 15
    headers = {"X-CSRF-Token":csrf}
    draft = client.post("/api/settings/configurations", json={"config":config,"reason":"Shorter sessions"}, headers=headers).json()
    assert client.post(f"/api/settings/configurations/{draft['id']}/validate", headers=headers).json()["status"] == "validated"
    assert client.post(f"/api/settings/configurations/{draft['id']}/activate", headers=headers).status_code == 200
    assert client.get("/api/settings/administration").json()["runtime"]["session_minutes"] == 15
    identity = client.app.state.identity
    _, _, expiry = identity.issue_session(client.app.state.access.get_principal(principal))
    remaining = (datetime.fromisoformat(expiry)-datetime.now(datetime.fromisoformat(expiry).tzinfo)).total_seconds()
    assert 895 <= remaining <= 901
    reopened = client_for(tmp_path)
    assert reopened.app.state.auth_settings.session_minutes == 15
    config["operating_scope"]["category"] = "An unvalidated category"
    draft = client.post("/api/settings/configurations", json={"config":config,"reason":"Scope must stay locked"}, headers=headers).json()
    validation = client.post(f"/api/settings/configurations/{draft['id']}/validate", headers=headers).json()
    assert validation["status"] == "draft" and validation["validation"]["errors"]


def test_reusable_endpoint_cannot_read_an_ungranted_source_case(tmp_path):
    client = client_for(tmp_path)
    repo = CaseRepository(client.app.state.database)
    target, source = create_case(repo), create_case(repo)
    supplier = repo.add_supplier(source, name="Private fixture supplier", website=None)
    repo.add_evidence(source, dict(supplier_id=supplier,claim_key="capability",claim_type="sourcing_claim",value="Private fixture",
        evidence_status="supported",source_label="Fixture source",passage="Private fixture source passage",confidentiality="reusable"))
    sign_in(client,"scoped-reuse-buyer","buyer",case_id=target,access_level="owner")
    assert client.get(f"/api/cases/{source}").status_code == 403
    response = client.get(f"/api/cases/{target}/knowledge")
    assert response.status_code == 200 and response.json()["candidates"] == []


def test_preferences_are_per_person_import_legacy_once_and_reset_only_preferences(
    tmp_path: Path,
) -> None:
    client = client_for(tmp_path)
    repository = CaseRepository(client.app.state.database)
    case_id = create_case(repository, title="Retained case")
    _principal_id, csrf = sign_in(client, "buyer-one", "buyer", case_id=case_id)

    imported = client.put(
        "/api/settings/preferences",
        json={"visual_style": "editorial", "assistant": "rami", "legacy_import": True},
        headers={"X-CSRF-Token": csrf},
    )
    assert imported.status_code == 200
    assert imported.json()["legacy_imported"] is True
    assert imported.json()["values"]["visual_style"] == "editorial"

    ignored_repeat = client.put(
        "/api/settings/preferences",
        json={"visual_style": "command", "legacy_import": True},
        headers={"X-CSRF-Token": csrf},
    )
    assert ignored_repeat.json()["values"]["visual_style"] == "editorial"

    saved = client.put(
        "/api/settings/preferences",
        json={"text_scale": "larger", "start_destination": "last_workspace"},
        headers={"X-CSRF-Token": csrf},
    )
    assert saved.json()["values"]["text_scale"] == "larger"
    assert saved.json()["values"]["start_destination"] == "last_workspace"

    reset = client.delete(
        "/api/settings/preferences", headers={"X-CSRF-Token": csrf}
    )
    assert reset.json()["values"]["visual_style"] == "precision"
    assert reset.json()["values"]["text_scale"] == "standard"
    assert repository.get_case(case_id)["title"] == "Retained case"

    _other_id, other_csrf = sign_in(client, "buyer-two")
    other = client.get("/api/settings/preferences")
    assert other.json()["values"]["assistant"] == "mira"
    assert other.json()["legacy_imported"] is False
    assert other_csrf


def test_workspace_admin_manages_membership_without_inheriting_case_visibility(
    tmp_path: Path,
) -> None:
    client = client_for(tmp_path)
    repository = CaseRepository(client.app.state.database)
    case_id = create_case(repository, title="Confidential sourcing case")
    target_id, _ = sign_in(client, "target-user")
    admin_id, csrf = sign_in(client, "membership-admin", "workspace_admin")

    snapshot = client.get("/api/settings/administration")
    assert snapshot.status_code == 200
    assert snapshot.json()["cases"] == []
    assert "Confidential sourcing case" not in snapshot.text

    role_change = client.put(
        f"/api/settings/memberships/{target_id}/role",
        json={"role": "researcher", "enabled": True},
        headers={"X-CSRF-Token": csrf},
    )
    assert role_change.status_code == 200
    target = next(item for item in role_change.json()["people"] if item["id"] == target_id)
    assert "researcher" in target["roles"]

    denied_case_grant = client.put(
        f"/api/settings/memberships/{target_id}/case",
        json={"case_id": case_id, "access_level": "view"},
        headers={"X-CSRF-Token": csrf},
    )
    assert denied_case_grant.status_code == 403

    client.app.state.access.assign_role(admin_id, "buyer", assigned_by="test")
    client.app.state.access.grant_case(admin_id, case_id, "owner", granted_by="test")
    allowed_case_grant = client.put(
        f"/api/settings/memberships/{target_id}/case",
        json={"case_id": case_id, "access_level": "view"},
        headers={"X-CSRF-Token": csrf},
    )
    assert allowed_case_grant.status_code == 200


def test_configuration_requires_draft_validation_and_release_roles(tmp_path: Path) -> None:
    client = client_for(tmp_path)
    admin_id, admin_csrf = sign_in(client, "config-admin", "workspace_admin")
    base = active_config(client, admin_csrf)

    secret_attempt = client.post(
        "/api/settings/configurations",
        json={
            "reason": "Should be rejected",
            "config": {**base["config"], "api_key": "must-not-be-stored"},
        },
        headers={"X-CSRF-Token": admin_csrf},
    )
    assert secret_attempt.status_code == 422
    assert "must-not-be-stored" not in str(
        client.app.state.database.fetch_all("SELECT config_json FROM operating_config_versions")
    )

    draft_response = client.post(
        "/api/settings/configurations",
        json={"reason": "Test the controlled lifecycle", "config": base["config"]},
        headers={"X-CSRF-Token": admin_csrf},
    )
    assert draft_response.status_code == 201
    draft = draft_response.json()
    assert draft["status"] == "draft"
    assert client.post(
        f"/api/settings/configurations/{draft['id']}/validate",
        headers={"X-CSRF-Token": admin_csrf},
    ).status_code == 403

    _operator_id, operator_csrf = sign_in(client, "config-operator", "operator")
    validated = client.post(
        f"/api/settings/configurations/{draft['id']}/validate",
        headers={"X-CSRF-Token": operator_csrf},
    )
    assert validated.status_code == 200
    assert validated.json()["status"] == "validated"

    _release_id, release_csrf = sign_in(client, "release-owner", "release_owner")
    activated = client.post(
        f"/api/settings/configurations/{draft['id']}/activate",
        headers={"X-CSRF-Token": release_csrf},
    )
    assert activated.status_code == 200
    assert activated.json()["status"] == "active"
    assert activated.json()["config"]["release"]["external_actions"] == "disabled"

    # The separate roles are durable; changing browser identity cannot bypass them.
    assert admin_id != _operator_id != _release_id


def test_configuration_validation_keeps_external_adapters_behind_p4_gate(
    tmp_path: Path,
) -> None:
    client = client_for(tmp_path)
    _admin_id, admin_csrf = sign_in(client, "external-config-admin", "workspace_admin")
    base = active_config(client, admin_csrf)
    base["config"]["integrations"]["search"] = {
        "provider": "sandbox",
        "enabled": True,
    }
    base["config"]["integrations"]["mailbox"] = {
        "provider": "sandbox",
        "enabled": True,
    }
    draft = client.post(
        "/api/settings/configurations",
        json={"reason": "Attempt external activation before P4", "config": base["config"]},
        headers={"X-CSRF-Token": admin_csrf},
    ).json()

    _operator_id, operator_csrf = sign_in(client, "external-config-operator", "operator")
    validation = client.post(
        f"/api/settings/configurations/{draft['id']}/validate",
        headers={"X-CSRF-Token": operator_csrf},
    )

    assert validation.status_code == 200
    assert validation.json()["status"] == "draft"
    assert validation.json()["validation"]["valid"] is False
    assert validation.json()["validation"]["errors"] == [
        "The legacy discovery setting is retired; configure the owned supplier index instead.",
        "Live mailbox activity remains disabled until the P4 mailbox gate is satisfied.",
    ]


def test_academic_dataset_permission_reviewer_and_run_lifecycle(tmp_path: Path) -> None:
    client = client_for(tmp_path)
    researcher_id, researcher_csrf = sign_in(client, "academic-researcher", "researcher")

    requested = client.post(
        "/api/settings/academic/datasets",
        json={
            "track": "applied_nlp",
            "name": "NLP development fixture snapshot",
            "source_key": "nlp-fixture",
            "permission_basis": "Author-created labelled development fixture",
            "intended_use": "Development baseline comparison only",
        },
        headers={"X-CSRF-Token": researcher_csrf},
    )
    assert requested.status_code == 201
    dataset = requested.json()
    assert dataset["permission_status"] == "requested"
    assert len(dataset["sha256"]) == 64

    reviewer_id, _reviewer_csrf = sign_in(client, "independent-reviewer", "reviewer")
    _researcher_id, researcher_csrf = sign_in(
        client, "academic-researcher", "researcher"
    )
    assigned = client.post(
        "/api/settings/academic/reviewers",
        json={
            "track": "applied_nlp",
            "principal_id": reviewer_id,
            "review_role": "independent_reviewer",
        },
        headers={"X-CSRF-Token": researcher_csrf},
    )
    assert assigned.status_code == 201

    draft = client.post(
        "/api/settings/academic/runs",
        json={
            "track": "applied_nlp",
            "job_key": "nlp_development_fixture",
            "dataset_snapshot_id": dataset["id"],
            "reviewer_assignment_ids": [assigned.json()["id"]],
            "objective": "Compare fixed retrieval and extraction baselines",
            "limitations": "Development fixture only; no authentic-case claim",
            "random_seed": 42,
        },
        headers={"X-CSRF-Token": researcher_csrf},
    )
    assert draft.status_code == 201
    blocked = client.post(
        f"/api/settings/academic/runs/{draft.json()['id']}/freeze",
        headers={"X-CSRF-Token": researcher_csrf},
    )
    assert blocked.status_code == 200
    assert blocked.json()["status"] == "draft"
    assert blocked.json()["validation"]["errors"] == [
        "The selected dataset is not permitted for this run."
    ]

    _owner_id, owner_csrf = sign_in(client, "academic-data-owner", "data_owner")
    approved = client.post(
        f"/api/settings/academic/datasets/{dataset['id']}/decision",
        json={
            "decision": "permitted",
            "permission_basis": "Permitted for the labelled development comparison only",
        },
        headers={"X-CSRF-Token": owner_csrf},
    )
    assert approved.status_code == 200

    _researcher_id, researcher_csrf = sign_in(
        client, "academic-researcher", "researcher"
    )
    frozen = client.post(
        f"/api/settings/academic/runs/{draft.json()['id']}/freeze",
        headers={"X-CSRF-Token": researcher_csrf},
    )
    assert frozen.json()["status"] == "frozen"
    assert frozen.json()["validation"]["held_constant"]["dataset_sha256"] == dataset["sha256"]
    queued = client.post(
        f"/api/settings/academic/runs/{draft.json()['id']}/queue",
        headers={"X-CSRF-Token": researcher_csrf},
    )
    assert queued.json()["status"] == "queued"
    completed = client.post(
        f"/api/settings/academic/runs/{draft.json()['id']}/attach-result",
        headers={"X-CSRF-Token": researcher_csrf},
    )
    assert completed.json()["status"] == "completed"
    assert completed.json()["result_outcome"] == "negative"
    assert "did not beat" in completed.json()["result"]["summary"]
    assert completed.json()["result"]["artifact_sha256"] == completed.json()["result_sha256"]
    assert researcher_id != reviewer_id


def test_academic_registry_preserves_unrun_acc_as_inconclusive_and_blocks_capstone(
    tmp_path: Path,
) -> None:
    client = client_for(tmp_path)
    _researcher_id, csrf = sign_in(client, "acc-researcher", "researcher")
    invalid = client.post(
        "/api/settings/academic/runs",
        json={
            "track": "acc",
            "job_key": "capstone_training",
            "objective": "Must remain blocked",
            "limitations": "Later capstone only",
        },
        headers={"X-CSRF-Token": csrf},
    )
    assert invalid.status_code == 422

    draft = client.post(
        "/api/settings/academic/runs",
        json={
            "track": "acc",
            "job_key": "acc_protocol_check",
            "reviewer_assignment_ids": [],
            "objective": "Freeze the four-arm protocol metadata",
            "limitations": "Protocol check only; no ACC experiment is executed",
            "random_seed": 42,
        },
        headers={"X-CSRF-Token": csrf},
    ).json()
    assert client.post(
        f"/api/settings/academic/runs/{draft['id']}/freeze",
        headers={"X-CSRF-Token": csrf},
    ).json()["status"] == "frozen"
    assert client.post(
        f"/api/settings/academic/runs/{draft['id']}/queue",
        headers={"X-CSRF-Token": csrf},
    ).json()["status"] == "queued"
    result = client.post(
        f"/api/settings/academic/runs/{draft['id']}/attach-result",
        headers={"X-CSRF-Token": csrf},
    ).json()
    assert result["status"] == "inconclusive"
    assert result["result_outcome"] == "inconclusive"
    assert "has not run" in result["result"]["summary"]

    registry = client.get("/api/settings/academic")
    assert registry.status_code == 200
    assert registry.json()["capstone_training"] == "disabled"
    assert {item["key"] for item in registry.json()["allowed_jobs"]} == {
        "nlp_development_fixture",
        "production_local_replay",
        "acc_protocol_check",
    }
