"""Exact account preparation uses native review, draft, validation and activation."""
from datetime import UTC,datetime,timedelta

from test_mailbox_controls import PROFILE
from saqr.contracts.schemas import OperatingConfigInput


def prepare(client):
    snapshot=client.get('/api/settings/administration').json()
    active=next(c for c in snapshot['configurations'] if c['status']=='active')
    preview=client.post('/api/settings/mailbox/preview',json=PROFILE)
    assert preview.status_code==200,preview.text
    native=preview.json()
    payload=dict(request_key='settings-mail-profile',profile=native['profile'],expected_binding=native['binding'],expires_at=(datetime.now(UTC)+timedelta(hours=1)).isoformat(),reason='Fictional provider terms and exact test account profile reviewed. No real account exists or may be contacted.',terms_and_source_rights_confirmed=True)
    saved=client.post('/api/settings/mailbox/releases',json=payload)
    assert saved.status_code==201,saved.text
    return active,saved.json(),payload


def test_profile_cannot_reference_other_application_secrets_or_accept_a_secret_value(client):
    for reference in ('SAQR_MODEL_API_KEY','SAQR_OIDC_CLIENT_SECRET','SAQR_TEST_MAIL_PASSWORD'):
        response=client.post('/api/settings/mailbox/preview',json={**PROFILE,'password_env':reference})
        assert response.status_code==422,response.text
    assert client.post('/api/settings/mailbox/preview',json={**PROFILE,'password':'fictional-not-a-real-secret'}).status_code==422
    assert not client.app.state.repository.database.fetch_all('SELECT * FROM mailbox_releases')


def test_mail_profile_preview_approval_draft_and_activation_send_nothing(client,monkeypatch):
    monkeypatch.setenv('SAQR_MAILBOX_TEST_PASSWORD','fictional-secret-must-never-be-returned')
    active,release,payload=prepare(client)
    repo=client.app.state.repository
    assert client.post('/api/settings/mailbox/releases',json=payload).json()==release
    request=dict(expected_config_id=active['id'],release_id=release['id'],reason='Review exact mail configuration for offline software test only.')
    draft=client.post('/api/settings/mailbox/configurations',json=request)
    assert draft.status_code==201,draft.text
    saved=draft.json();config=OperatingConfigInput.model_validate(active['config']).model_dump(mode='json');config['integrations']['mailbox']=saved['config']['integrations']['mailbox']
    assert saved['config']==config
    before=client.get('/api/settings/administration').json()
    assert before['integrations']['mailbox']['enabled'] is False
    assert before['integrations']['mailbox']['releases'][0]['status']=='current'
    assert client.post(f"/api/settings/configurations/{saved['id']}/validate",json={}).json()['status']=='validated'
    assert client.post(f"/api/settings/configurations/{saved['id']}/activate",json={}).status_code==200
    after=client.get('/api/settings/administration')
    mail=after.json()['integrations']['mailbox']
    assert mail['provider']=='smtp_imap' and mail['active'] and mail['credential_configured']
    assert 'fictional-secret-must-never-be-returned' not in after.text
    assert after.json()['operations']['mailbox']=='smtp_imap'
    assert not repo.database.fetch_all('SELECT * FROM outbox')
    assert not repo.database.fetch_all('SELECT * FROM mailbox_operations')
    assert not repo.database.fetch_all('SELECT * FROM model_calls')
    assert saved['config']['release']['external_actions']=='disabled'


def test_revoked_profile_cannot_prepare_enablement_and_disabled_draft_is_separate(client):
    active,release,_=prepare(client)
    assert client.post(f"/api/settings/mailbox/releases/{release['id']}/revoke",json={}).status_code==200
    blocked=client.post('/api/settings/mailbox/configurations',json=dict(expected_config_id=active['id'],release_id=release['id'],reason='This revoked approval must remain blocked.'))
    assert blocked.status_code==403,blocked.text
    disabled=client.post('/api/settings/mailbox/configurations',json=dict(expected_config_id=active['id'],release_id=None,reason='Prepare the explicit disabled sandbox configuration.'))
    assert disabled.status_code==201,disabled.text
    assert disabled.json()['config']['integrations']['mailbox']=={'provider':'sandbox','enabled':False}


def test_mail_draft_rejects_stale_active_version_and_changed_profile_binding(client):
    active,release,payload=prepare(client)
    bad=client.post('/api/settings/mailbox/releases',json={**payload,'request_key':'changed','profile':{**payload['profile'],'sender':'different@example.test'}})
    assert bad.status_code in {400,409},bad.text
    draft=client.post('/api/settings/mailbox/configurations',json=dict(expected_config_id=active['id'],reason='Prepare another disabled configuration for the stale version test.')).json()
    client.post(f"/api/settings/configurations/{draft['id']}/validate",json={})
    assert client.post(f"/api/settings/configurations/{draft['id']}/activate",json={}).status_code==200
    stale=client.post('/api/settings/mailbox/configurations',json=dict(expected_config_id=active['id'],release_id=release['id'],reason='Stale account draft must not overwrite the current version.'))
    assert stale.status_code in {400,409},stale.text
