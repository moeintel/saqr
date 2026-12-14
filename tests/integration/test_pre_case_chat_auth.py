"""Offline HTTP responses. No model or private workspace is used."""
from io import BytesIO
from urllib.error import HTTPError
from uuid import uuid4

import pytest

from saqr.controls.operations import AdmissionDenied, RuntimeControl
from saqr.model_service.providers import openai_compatible
from saqr.model_service.providers.openai import OpenAIProvider
from saqr.model_service.service import AccountedModelService
from test_goal_first_intake import enable


def reject(client, monkeypatch, *, status=401, request_id=True, capability='research', case_id=None):
    actor = enable(client)
    repo = client.app.state.repository
    for name in ('SAQR_MODEL_INPUT_AED_PER_MILLION', 'SAQR_MODEL_OUTPUT_AED_PER_MILLION'):
        monkeypatch.setenv(name, '0.50')
    provider = OpenAIProvider(base_url='https://api.openai.com', api_key='offline')
    client.app.state.flow.model = AccountedModelService(repo, provider)
    sent = []

    def exchange(request, **kwargs):
        sent.append(request.get_header('X-client-request-id'))
        raise HTTPError(request.full_url, status, 'Offline rejection',
                        {'x-request-id':'offline-id'} if request_id else {},
                        BytesIO(b'{"error":{"type":"invalid_request_error","message":"secret provider text"}}'))

    monkeypatch.setattr(openai_compatible, 'urlopen', exchange)
    result = client.post('/api/specialists/chat', json=dict(message='hi', capability=capability,
        request_key=str(uuid4()), terms_confirmed=True, case_id=case_id))
    assert result.status_code >= 400 and 'secret provider text' not in result.text
    call = repo.database.fetch_one('SELECT * FROM model_calls ORDER BY rowid DESC LIMIT 1')
    assert call and sent == [call['id']], result.text
    return repo.database, actor, call


@pytest.mark.parametrize('capability', ['research', 'brief', 'comparison', 'outreach', 'qualification'])
def test_pre_case_rejection_releases_only_slot(client, monkeypatch, capability):
    db, actor, call = reject(client, monkeypatch, capability=capability)
    op = db.fetch_one('SELECT * FROM runtime_operations')
    assert op['state'] == 'failed' and op['actual_units'] is None and op['reserved_units'] > 0
    assert call['usage_state'] == 'unknown' and call['cost'] is None and call['http_status'] == 401
    assert call['status'] == 'failed' and call['case_id'] is None and call['usage_receipt_sha256']
    assert db.fetch_one('SELECT status FROM specialist_chat_turns')['status'] == 'failed'
    assert not RuntimeControl(db).snapshot()['active_operations']
    # The next action is still subject to the entire original rolling reservation.
    runtime = RuntimeControl(db)
    with db.read_snapshot() as con:
        policy = runtime.snapshot()['policy']
        runtime.check_capacity(con, actor, 'model', 1, policy)
        with pytest.raises(AdmissionDenied, match='rolling'):
            runtime.check_capacity(con, actor, 'model', 1, dict(policy, buyer_units_24h=op['reserved_units']))


@pytest.mark.parametrize('code,has_id', [(401,False), (403,True), (429,True), (500,True)])
def test_other_failures_stay_held(client, monkeypatch, code, has_id):
    db, _, _ = reject(client, monkeypatch, status=code, request_id=has_id)
    assert db.fetch_one('SELECT state FROM runtime_operations')['state'] == 'uncertain'


def historical_hold(client, monkeypatch):
    db, actor, call = reject(client, monkeypatch)
    # Recreate the predecessor's saved disposition without changing its receipt.
    db.execute("UPDATE runtime_operations SET state='uncertain'")
    op = db.fetch_one('SELECT * FROM runtime_operations')
    runtime = RuntimeControl(db)
    runtime.set_draining(actor=actor,expected_version=runtime.control()['version'],reason='Offline recovery test')
    def review(**changes):
        options = dict(actor=actor, reason='Review exact rejected specialist request',
                       completion_evidence_id=call['usage_receipt_sha256'])
        runtime.reconcile(op['id'], **(options | changes))
    return db, op, call, review


def test_explicit_recovery_keeps_original_usage_and_requires_exit(client, monkeypatch):
    db, op, call, review = historical_hold(client, monkeypatch)
    with pytest.raises(AdmissionDenied, match='exit'):
        review()
    monkeypatch.setattr('saqr.model_service.lifecycle.owner_has_exited', lambda *a: True)
    with pytest.raises(AdmissionDenied):
        review(completion_evidence_id='wrong')
    review()
    assert db.fetch_one('SELECT * FROM runtime_operations') == dict(op, state='failed')
    assert db.fetch_one('SELECT * FROM model_calls') == call
    with pytest.raises(AdmissionDenied):
        review()
    assert db.fetch_one("SELECT COUNT(*) n FROM audit_log WHERE event_type='runtime_capacity_reconciled'")['n'] == 1


@pytest.mark.parametrize('change', ['receipt','approval','account','owner','status','fingerprint','identity','open','revoked'])
def test_unverified_recovery_stays_held(client, monkeypatch, change):
    db, op, call, review = historical_hold(client, monkeypatch)
    monkeypatch.setattr('saqr.model_service.lifecycle.owner_has_exited', lambda *a: True)
    if change == 'receipt':
        (db.path.parent / 'model-usage-receipts' / (call['id'] + '.json')).write_bytes(b'{}')
    elif change == 'approval':
        db.execute("DELETE FROM audit_log WHERE event_type='specialist_message_approved'")
    elif change == 'account':
        db.execute("UPDATE runtime_operations SET actor_id='other'")
    elif change == 'owner':
        db.execute("UPDATE model_calls SET execution_owner_id='different'")
    elif change == 'status':
        db.execute('UPDATE model_calls SET http_status=500')
    elif change == 'fingerprint':
        db.execute("UPDATE model_calls SET request_fingerprint='different'")
    elif change == 'identity':
        db.execute("DELETE FROM audit_log WHERE event_type='model_request_identity_prepared'")
    elif change == 'open':
        db.execute("UPDATE runtime_control SET state='accepting',version=version+1")
    else:
        db.execute("DELETE FROM workspace_roles WHERE role='operator'")
    with pytest.raises((AdmissionDenied, PermissionError)):
        review()
    assert db.fetch_one('SELECT state FROM runtime_operations')['state'] == 'uncertain'


def test_case_bound_rejection_keeps_its_hold(client, monkeypatch):
    from test_specialist_continuity import case
    enable(client)
    view, _ = case(client)
    client.app.state.repository.revise_authority(
        view['id'], {**view['mandate'], 'operating_budget': '1'}, view['completion'],
        'Offline case-bound rejection', view['active_authority_version'])
    db, _, call = reject(client, monkeypatch, case_id=view['id'])
    assert call['case_id'] == view['id'] and call['usage_state'] == 'unknown'
    assert db.fetch_one('SELECT state FROM runtime_operations')['state'] == 'uncertain'
    assert db.fetch_one('SELECT status FROM budget_reservations')['status'] == 'uncertain'


def test_new_message_after_rejection_uses_same_thread_without_replaying_the_first(client, monkeypatch):
    db, _, first = reject(client, monkeypatch)
    ident = db.fetch_one('SELECT id FROM specialist_conversations')['id']
    sent = []

    class Reply(BytesIO):
        status = 200
        headers = {'x-request-id': 'offline-success'}

    def success(request, **kwargs):
        sent.append(request.get_header('X-client-request-id'))
        return Reply(b'{"choices":[{"finish_reason":"stop","message":{"content":'
                     b'"{\\"intent\\":\\"conversation\\",\\"reply\\":\\"Welcome\\"}"}}],'
                     b'"usage":{"prompt_tokens":10,"completion_tokens":5}}')

    monkeypatch.setattr(openai_compatible, 'urlopen', success)
    result = client.post('/api/specialists/chat', json=dict(message='Hello again', capability='research',
        conversation_id=ident, request_key=str(uuid4()), terms_confirmed=True))
    assert result.status_code == 200 and result.json()['reply'] == 'Welcome'
    assert len(sent) == 1 and sent[0] != first['id']
    assert db.fetch_one('SELECT * FROM model_calls WHERE id=?', (first['id'],)) == first
    assert [r['status'] for r in db.fetch_all('SELECT status FROM specialist_chat_turns ORDER BY rowid')] == [
        'failed', 'succeeded']
    assert RuntimeControl(db).snapshot()['active_operations'] == 0
