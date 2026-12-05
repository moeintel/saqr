"""Final chat publication retains current control and original consent authority."""
from datetime import datetime, timedelta
from decimal import Decimal
import json
from uuid import uuid4

import pytest

from saqr.controls.access import AccessService
from saqr.model_service.providers import openai_compatible as transport
from saqr.workflows import specialist_chat
from saqr.workflows.goal_runner import GoalRunner
from test_goal_first_intake import enable
from test_specialist_continuity import case, chat, offline_model


def _accounting(client):
    db = client.app.state.database
    return {
        'calls': db.fetch_all('SELECT * FROM model_calls ORDER BY rowid'),
        'budget': db.fetch_all('SELECT * FROM budget_reservations ORDER BY rowid'),
        'receipts': {path.name: path.read_bytes() for path in
                     (db.path.parent / 'model-usage-receipts').glob('model_*.json')},
    }


def _permissions(client):
    return client.app.state.database.fetch_all(
        "SELECT * FROM audit_log WHERE event_type=? ORDER BY rowid", (specialist_chat.EVENT,))


def _expire_clock(monkeypatch):
    class ExpiredClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.now(tz) + timedelta(seconds=61)
    monkeypatch.setattr(specialist_chat, 'datetime', ExpiredClock)


@pytest.mark.parametrize('change', [
    'none', 'stop', 'pause', 'expired', 'processing_role_revoked',
    'operating_grant_revoked', 'actor_disabled', 'replacement_permission',
])
def test_case_reply_final_gate_preserves_completed_model_and_charge(client, monkeypatch, change):
    actor = enable(client)
    repo = client.app.state.repository
    view, _ = case(client)
    ident = view['id']
    thread = view['specialist_chats']['research']['id']
    sent = offline_model(client, monkeypatch)
    for key in ('SAQR_MODEL_INPUT_AED_PER_MILLION', 'SAQR_MODEL_OUTPUT_AED_PER_MILLION'):
        monkeypatch.setenv(key, '0.50')
    repo.revise_authority(ident, {**view['mandate'], 'operating_budget': '1'},
                          view['completion'], 'Finite fictional chat test allowance',
                          view['active_authority_version'])
    model = client.app.state.flow.model
    record_outcome = model.record_outcome
    observed = {}

    def after_model(*args, **kwargs):
        result = record_outcome(*args, **kwargs)
        if args[2] != 'succeeded':
            return result
        observed['accounting'] = _accounting(client)
        observed['permissions'] = _permissions(client)
        if change == 'stop':
            repo.stop_case(ident, 'Buyer stopped before final chat publication')
        elif change == 'pause':
            GoalRunner(client.app.state.flow).control(ident, {
                'request_key': 'pause-before-publication', 'expected_draft_version': 1,
                'action': 'pause', 'reason': 'Buyer paused before final publication'}, actor)
        elif change == 'expired':
            _expire_clock(monkeypatch)
        elif change == 'processing_role_revoked':
            AccessService(repo.database).remove_role(actor, 'data_owner')
        elif change == 'operating_grant_revoked':
            AccessService(repo.database).grant_case(actor, ident, 'view', granted_by=actor)
        elif change == 'actor_disabled':
            repo.database.execute("UPDATE principals SET status='disabled' WHERE id=?", (actor,))
        elif change == 'replacement_permission':
            # A successor cannot stand in for the exact original consent ID.
            repo.database.execute('UPDATE audit_log SET id=? WHERE id=?',
                                  ('audit_' + uuid4().hex[:16], observed['permissions'][0]['id']))
        return result

    monkeypatch.setattr(model, 'record_outcome', after_model)
    request_key = str(uuid4())
    response = chat(client, 'Explain evidence review generally', thread,
                    case_id=ident, terms_confirmed=True, use_model=True, request_key=request_key)
    if change == 'none':
        assert response.status_code == 200, response.text
        assert set(response.json()) == {'intent', 'reply', 'search_subject', 'search_items',
                                        'provider', 'model', 'model_call_id', 'conversation'}
    else:
        assert response.status_code in {403, 409}, response.text
        assert 'We can keep talking here.' not in response.text
    turn = repo.database.fetch_one('SELECT * FROM specialist_chat_turns ORDER BY rowid DESC LIMIT 1')
    assert turn['status'] == ('succeeded' if change == 'none' else 'failed')
    assert bool(turn['reply']) is (change == 'none')
    assert _accounting(client) == observed['accounting']
    call = observed['accounting']['calls'][0]
    reservation = observed['accounting']['budget'][0]
    assert (call['status'], call['input_units'], call['output_units']) == ('succeeded', 40, 20)
    assert reservation['status'] == 'settled' and Decimal(reservation['charged_aed']) > 0
    assert len(observed['accounting']['receipts']) == 1
    if change != 'replacement_permission':
        assert _permissions(client) == observed['permissions']
    assert len(sent) == 1
    assert not repo.database.fetch_all('SELECT * FROM outbox')
    assert not repo.database.fetch_all('SELECT * FROM decision_packages')
    if change not in {'actor_disabled', 'processing_role_revoked', 'operating_grant_revoked'}:
        again = chat(client, 'Explain evidence review generally', thread,
                     case_id=ident, terms_confirmed=True, use_model=True, request_key=request_key)
        assert again.status_code == 409
        assert len(sent) == 1 and _accounting(client) == observed['accounting']


@pytest.mark.parametrize('expired', [False, True])
def test_pre_case_reply_checks_original_consent_without_creating_case(client, monkeypatch, expired):
    enable(client)
    sent = offline_model(client, monkeypatch)
    model = client.app.state.flow.model
    original = model.record_outcome
    saved = {}

    def after_model(*args, **kwargs):
        result = original(*args, **kwargs)
        saved['accounting'] = _accounting(client)
        saved['permissions'] = _permissions(client)
        if expired:
            _expire_clock(monkeypatch)
        return result

    monkeypatch.setattr(model, 'record_outcome', after_model)
    response = chat(client, 'Explain BM25', terms_confirmed=True, use_model=True)
    assert response.status_code == (403 if expired else 200), response.text
    db = client.app.state.database
    turn = db.fetch_one('SELECT * FROM specialist_chat_turns')
    assert turn['status'] == ('failed' if expired else 'succeeded')
    assert bool(turn['reply']) is not expired
    assert _accounting(client) == saved['accounting']
    assert _permissions(client) == saved['permissions']
    assert len(sent) == 1 and not db.fetch_all('SELECT * FROM cases')
    assert not db.fetch_all('SELECT * FROM budget_reservations')


@pytest.mark.parametrize('saved_evidence', [False, True])
def test_local_replies_retain_their_local_path_without_model_consent(client, monkeypatch, saved_evidence):
    enable(client)
    view, _ = case(client)
    repo = client.app.state.repository
    repo.stop_case(view['id'], 'Keep already saved local evidence inspectable')
    if saved_evidence:
        monkeypatch.setattr(specialist_chat, '_saved_evidence_reply',
                            lambda *_: {'reply': 'Current saved local evidence.'})
    response = chat(client, 'Thanks for helping', view['specialist_chats']['research']['id'],
                    case_id=view['id'], use_model=saved_evidence, terms_confirmed=saved_evidence)
    assert response.status_code == 200, response.text
    assert response.json()['provider'] == 'local'
    assert response.json()['conversation']['turns'][-1]['status'] == 'local'
    assert not repo.database.fetch_all('SELECT * FROM model_calls')
    assert not repo.database.fetch_all('SELECT * FROM budget_reservations')
    assert not _permissions(client)


def test_original_consent_check_runs_under_native_publication_write_lock(client, monkeypatch):
    enable(client)
    offline_model(client, monkeypatch)
    model = client.app.state.flow.model
    original = model.record_outcome
    require_permission = specialist_chat.require_permission
    checked = []

    def after_model(*args, **kwargs):
        result = original(*args, **kwargs)
        def final_check(repository, request, provider, *, approval_id=None):
            connection = repository.database._read_connection.get()
            assert connection is not None and connection.in_transaction
            assert approval_id == _permissions(client)[0]['id']
            checked.append(approval_id)
            return require_permission(repository, request, provider, approval_id=approval_id)
        monkeypatch.setattr(specialist_chat, 'require_permission', final_check)
        return result

    monkeypatch.setattr(model, 'record_outcome', after_model)
    response = chat(client, 'Explain BM25', terms_confirmed=True, use_model=True)
    assert response.status_code == 200, response.text
    assert len(checked) == 1
    assert 'publish_check' not in response.text and 'check_permission' not in response.text


def test_withheld_reply_keeps_unknown_usage_and_original_reservation(client, monkeypatch):
    enable(client)
    view, _ = case(client)
    repo = client.app.state.repository
    offline_model(client, monkeypatch)
    exchange = transport.urlopen

    def without_usage(*args, **kwargs):
        response = exchange(*args, **kwargs)
        body = json.loads(response.getvalue())
        body.pop('usage')
        return type(response)(json.dumps(body).encode())

    monkeypatch.setattr(transport, 'urlopen', without_usage)
    model = client.app.state.flow.model
    record_outcome = model.record_outcome
    saved = {}

    def after_model(*args, **kwargs):
        result = record_outcome(*args, **kwargs)
        saved.update(_accounting(client))
        repo.stop_case(view['id'], 'Stop after a complete reply with unreported usage')
        return result

    monkeypatch.setattr(model, 'record_outcome', after_model)
    response = chat(client, 'Explain evidence review generally', view['specialist_chats']['research']['id'],
                    case_id=view['id'], terms_confirmed=True, use_model=True)
    assert response.status_code == 409, response.text
    assert _accounting(client) == saved
    assert saved['calls'][0]['status'] == 'succeeded'
    assert saved['calls'][0]['input_units'] is None and saved['calls'][0]['output_units'] is None
    assert saved['budget'][0]['status'] == 'uncertain'
    assert saved['budget'][0]['charged_aed'] == saved['budget'][0]['reserved_aed']
    assert len(saved['receipts']) == 1
    assert repo.database.fetch_one('SELECT reply FROM specialist_chat_turns ORDER BY rowid DESC LIMIT 1')['reply'] is None
