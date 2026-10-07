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
    return TestClient(app, base_url="https://testserver")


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
        "Live search remains disabled until the P4 provider gate is satisfied.",
        "Live mailbox activity remains disabled until the P4 mailbox gate is satisfied.",
    ]
