"""Production configuration cannot issue bearer cookies without Secure."""
from dataclasses import replace

import pytest
from starlette.responses import Response

from saqr.api.app import create_app
from saqr.controls.identity import AuthSettings, IdentityService


def production(**changes):
    return AuthSettings(environment='production', mode='oidc',
                        issuer='https://identity.invalid', client_id='constructed',
                        client_secret='constructed-not-real',
                        redirect_uri='https://saqr.invalid/api/auth/callback',
                        cookie_secure=True, **changes)


def test_production_oidc_rejects_insecure_direct_configuration():
    with pytest.raises(ValueError, match='Production OIDC requires secure cookies'):
        replace(production(), cookie_secure=False)


@pytest.mark.parametrize('value', ['false', '0', 'off', ''])
def test_insecure_production_environment_is_rejected_before_store_open(tmp_path, monkeypatch, value):
    monkeypatch.setenv('SAQR_ENV', 'production')
    monkeypatch.setenv('SAQR_AUTH_MODE', 'oidc')
    monkeypatch.setenv('SAQR_COOKIE_SECURE', value)
    database = tmp_path / 'not-created' / 'case.db'
    with pytest.raises(ValueError, match='Production OIDC requires secure cookies'):
        create_app(database_path=database)
    assert not database.parent.exists()


def test_production_secure_default_and_all_bearer_cookies_remain_secure(monkeypatch):
    monkeypatch.setenv('SAQR_ENV', 'production')
    monkeypatch.setenv('SAQR_AUTH_MODE', 'oidc')
    monkeypatch.delenv('SAQR_COOKIE_SECURE', raising=False)
    assert AuthSettings.from_env().cookie_secure
    # Cookie construction itself needs no session, credential or database.
    service = object.__new__(IdentityService)
    service.settings = production()
    response = Response()
    service.set_session_cookies(response, 'constructed-session', 'constructed-csrf')
    cookies = response.headers.getlist('set-cookie')
    assert len(cookies) == 2 and all('; Secure' in cookie for cookie in cookies)
    assert service.settings.ready


@pytest.mark.parametrize('mode', ['development', 'local'])
def test_personal_and_development_cookie_semantics_are_preserved(mode):
    settings = AuthSettings(environment='development', mode=mode, cookie_secure=False)
    assert settings.ready
    assert not AuthSettings(environment='production', mode=mode).ready
