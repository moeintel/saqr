from __future__ import annotations

from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest
from fastapi.testclient import TestClient

from conftest import create_case
from saqr.api.app import create_app
from saqr.controls.identity import AuthSettings, CSRF_COOKIE, SESSION_COOKIE
from saqr.storage.repository import CaseRepository


def production_settings(**overrides) -> AuthSettings:
    values = {
        "environment": "production",
        "mode": "oidc",
        "issuer": "https://identity.example",
        "client_id": "saqr-test",
        "client_secret": "test-secret",
        "redirect_uri": "https://saqr.example/api/auth/callback",
        "session_minutes": 60,
        "cookie_secure": True,
    }
    values.update(overrides)
    return AuthSettings(**values)


def secure_client(tmp_path: Path, **settings) -> TestClient:
    app = create_app(
        database_path=tmp_path / "saqr.db",
        document_path=tmp_path / "documents",
        mailbox_path=tmp_path / "mailbox",
        web_path=tmp_path / "missing-web",
        auth_settings=production_settings(**settings),
    )
    return TestClient(app, base_url="https://testserver", headers={"X-Saqr-Money-Contract":"decimal-v1"})


def sign_in(
    client: TestClient,
    *,
    subject: str,
    role: str,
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
    access.assign_role(principal.id, role, assigned_by="test")
    if case_id:
        access.grant_case(
            principal.id, case_id, access_level, granted_by="test"
        )
    principal = access.get_principal(principal.id)
    session, csrf, _expires = identity.issue_session(principal)
    client.cookies.set(SESSION_COOKIE, session)
    client.cookies.set(CSRF_COOKIE, csrf)
    return session, csrf


def test_protected_api_fails_closed_without_identity_configuration(tmp_path) -> None:
    client = secure_client(
        tmp_path,
        issuer=None,
        client_id=None,
        client_secret=None,
        redirect_uri=None,
    )
    response = client.get("/api/cases")
    assert response.status_code == 503
    assert response.json()["code"] == "authentication_required"

    health = client.get("/api/health").json()
    assert health == {
        "status": "ok",
        "product": "Saqr",
        "authentication": {"mode": "oidc", "ready": False},
    }


def test_production_refuses_the_loopback_development_identity(tmp_path) -> None:
    client = secure_client(tmp_path, mode="development")

    status = client.get("/api/auth/status").json()
    assert status["authenticated"] is False
    assert status["ready"] is False
    assert status["reason"] == "Development identity is disabled in production"
    assert client.get("/api/cases").status_code == 503


def test_buyer_sees_only_granted_case_and_csrf_protects_writes(tmp_path) -> None:
    client = secure_client(tmp_path)
    repository = CaseRepository(client.app.state.database)
    visible = create_case(repository, title="Visible request")
    hidden = create_case(repository, title="Other buyer request")
    _session, csrf = sign_in(
        client,
        subject="assigned-buyer",
        role="buyer",
        case_id=visible,
        access_level="owner",
    )

    listed = client.get("/api/cases")
    assert listed.status_code == 200
    assert [case["id"] for case in listed.json()] == [visible]
    portfolio = client.get("/api/portfolio?data_class=fixture")
    assert portfolio.status_code == 200
    assert portfolio.json()["counts"]["cases"] == 1
    assert portfolio.json()["total"] == 1
    assert client.get(f"/api/cases/{hidden}").status_code == 403

    missing_csrf = client.post(
        f"/api/cases/{visible}/stop", json={"reason": "Buyer requested stop"}
    )
    assert missing_csrf.status_code == 403
    assert missing_csrf.json()["code"] == "csrf_failed"
    stopped = client.post(
        f"/api/cases/{visible}/stop",
        json={"reason": "Buyer requested stop"},
        headers={"X-CSRF-Token": csrf},
    )
    assert stopped.status_code == 200
    assert stopped.json()["status"] == "stopped"


def test_workspace_admin_does_not_inherit_case_or_recovery_authority(tmp_path) -> None:
    client = secure_client(tmp_path)
    repository = CaseRepository(client.app.state.database)
    case_id = create_case(repository)
    _session, csrf = sign_in(
        client,
        subject="workspace-admin",
        role="workspace_admin",
        case_id=case_id,
        access_level="owner",
    )

    assert client.get("/api/cases").status_code == 403
    assert client.get(f"/api/cases/{case_id}").status_code == 403
    assert client.post(
        "/api/recovery/run", json={}, headers={"X-CSRF-Token": csrf}
    ).status_code == 403


def test_operator_recovery_is_limited_to_granted_cases(tmp_path) -> None:
    client = secure_client(tmp_path)
    repository = CaseRepository(client.app.state.database)
    visible = create_case(repository, title="Supported request")
    hidden = create_case(repository, title="Unassigned request")
    _session, csrf = sign_in(
        client,
        subject="case-operator",
        role="operator",
        case_id=visible,
        access_level="operate",
    )

    recovery = client.post(
        "/api/recovery/run", json={}, headers={"X-CSRF-Token": csrf}
    )
    assert recovery.status_code == 200
    assert {row["id"] for row in recovery.json()["resumable_cases"]} == {visible}
    assert hidden not in str(recovery.json())
    assert client.post(
        f"/api/cases/{visible}/stop",
        json={"reason": "Operator cannot make the buyer decision"},
        headers={"X-CSRF-Token": csrf},
    ).status_code == 403


@pytest.mark.parametrize(('role','level','expected'),[('operator','operate',403),('buyer','operate',403),('buyer','owner',200)])
def test_budget_reconciliation_requires_buyer_ownership_and_csrf(tmp_path,role,level,expected):
    from saqr.controls.budget import reserve,settle
    client=secure_client(tmp_path);repository=CaseRepository(client.app.state.database)
    case=create_case(repository)
    repository.add_evidence(case,{'claim_key':'billing','claim_type':'billing','value':'0 AED','evidence_status':'supported','source_label':'Reviewed fixture invoice','passage':'The final billed charge for this fixture is AED 0.'})
    source=repository.evidence(case)[0]['id']
    with repository.database.transaction() as connection:
        reservation=reserve(connection,case,'fixture-uncertain','fixture','0');settle(connection,reservation)
    _session,csrf=sign_in(client,subject='billing-reviewer',role=role,case_id=case,access_level=level)
    url=f'/api/cases/{case}/operating-budget/{reservation}/reconcile'
    payload={'actual_aed':'0','billing_evidence_id':source,'note':'Reviewed fixture final invoice'}
    assert client.post(url,json=payload).status_code==403
    assert client.post(url,json=payload,headers={'X-CSRF-Token':csrf}).status_code==expected
    status=repository.database.fetch_one('SELECT status FROM budget_reservations WHERE id=?',(reservation,))['status']
    assert status==('settled' if expected==200 else 'uncertain')


def test_logout_requires_csrf_and_revokes_the_server_session(tmp_path) -> None:
    client = secure_client(tmp_path)
    _session, csrf = sign_in(client, subject="researcher", role="researcher")
    assert client.get("/api/research-evidence").status_code == 200
    assert client.post("/api/auth/logout").status_code == 403
    assert client.post(
        "/api/auth/logout", headers={"X-CSRF-Token": csrf}
    ).status_code == 204
    assert client.get("/api/research-evidence").status_code == 401


def test_oidc_login_records_state_nonce_and_pkce_server_side(tmp_path, monkeypatch) -> None:
    client = secure_client(tmp_path)
    identity = client.app.state.identity

    async def metadata():
        return {
            "issuer": "https://identity.example",
            "authorization_endpoint": "https://identity.example/authorize",
            "token_endpoint": "https://identity.example/token",
            "jwks_uri": "https://identity.example/jwks",
        }

    monkeypatch.setattr(identity, "metadata", metadata)
    response = client.get(
        "/api/auth/login?return_to=//outside.example", follow_redirects=False
    )
    assert response.status_code == 302
    query = parse_qs(urlparse(response.headers["location"]).query)
    assert query["code_challenge_method"] == ["S256"]
    assert query["response_type"] == ["code"]
    assert query["nonce"][0]
    assert query["state"][0]
    assert query["code_challenge"][0]

    rows = client.app.state.database.fetch_all("SELECT * FROM oidc_transactions")
    assert len(rows) == 1
    assert rows[0]["return_to"] == "/?view=desk"
    assert rows[0]["state_hash"] != query["state"][0]
    assert rows[0]["code_verifier"] != query["code_challenge"][0]


def test_access_denials_are_audited_without_exposing_case_content(tmp_path) -> None:
    client = secure_client(tmp_path)
    repository = CaseRepository(client.app.state.database)
    hidden = create_case(repository, title="Confidential request")
    sign_in(client, subject="unassigned-buyer", role="buyer")

    response = client.get(f"/api/cases/{hidden}")
    assert response.status_code == 403
    assert "Confidential" not in response.text
    row = client.app.state.database.fetch_one(
        "SELECT action,resource_id,decision,reason FROM access_audit ORDER BY rowid DESC LIMIT 1"
    )
    assert row == {
        "action": "case:view",
        "resource_id": hidden,
        "decision": "deny",
        "reason": "No access grant for this case",
    }
