"""Goal-first language turns preserve time; only explicit minutes extend it."""
from datetime import UTC, datetime, timedelta

import pytest

from saqr.storage.database import json_text, read_json
from test_goal_first_intake import create, enable
from test_goal_research_intake import IntakeModel, NoDiscovery, MESSAGE


def setup_case(client, *, goal_first=True):
    if goal_first:
        enable(client)
        case = create(client)['id']
    else:
        case = client.post('/api/demo').json()['id']
    model = IntakeModel()
    client.app.state.flow.model = model
    client.app.state.flow.search = NoDiscovery()
    response = prepare(client, case, 'first-interpretation')
    assert response.status_code == 200 and response.json()['status'] == 'prepared', response.text
    return case, model


def prepare(client, case, key, minutes=2):
    return client.post(f'/api/cases/{case}/agents/research/prepare', json=dict(
        message=MESSAGE, request_key=key, max_requests=4, minutes=minutes))


def saved(client, case):
    return read_json(client.app.state.database.fetch_one(
        'SELECT state_json FROM market_research WHERE case_id=?', (case,))['state_json'])


def set_window(client, case, seconds, remaining=90):
    state = saved(client, case)
    state['deadline'] = (datetime.now(UTC) + timedelta(seconds=seconds)).isoformat()
    state['remaining_seconds'] = remaining
    client.app.state.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?', (json_text(state), case))
    return state


def test_goal_first_research_accepts_one_longer_initial_window_without_refill(client):
    enable(client)
    case = create(client)['id']
    model = IntakeModel()
    client.app.state.flow.model = model
    client.app.state.flow.search = NoDiscovery()
    assert prepare(client, case, 'invalid-window', minutes=61).status_code == 422
    assert prepare(client, case, 'initial-window', minutes=60).json()['status'] == 'prepared'
    before = saved(client, case)
    assert before['initial_minutes'] == 60
    assert 3590 < before['remaining_seconds'] <= 3600
    assert prepare(client, case, 'another-turn', minutes=60).json()['status'] == 'prepared'
    after = saved(client, case)
    assert after['deadline'] == before['deadline']
    assert after['limits'] == before['limits']
    assert after['remaining_seconds'] <= before['remaining_seconds']
    assert len(model.calls) == 2


def test_expired_goal_intake_cannot_reopen_time_or_spend_by_sending_another_message(client):
    case, model = setup_case(client)
    before = set_window(client, case, -20)
    db = client.app.state.database
    calls = db.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (case,))
    charges = db.fetch_all('SELECT * FROM budget_reservations WHERE case_id=?', (case,))
    response = prepare(client, case, 'after-expiry')
    assert response.status_code == 200 and response.json()['status'] == 'needs_review'
    after = saved(client, case)
    assert after['deadline'] == before['deadline'] and after['remaining_seconds'] == 0
    assert after['limits'] == before['limits']
    assert len(model.calls) == 1
    assert db.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (case,)) == calls
    assert db.fetch_all('SELECT * FROM budget_reservations WHERE case_id=?', (case,)) == charges
    assert len(after['conversation']) == len(before['conversation']) + 1


def test_unexpired_goal_intake_clips_stale_balance_and_keeps_exact_deadline(client):
    case, model = setup_case(client)
    before = set_window(client, case, 50, remaining=110)
    response = prepare(client, case, 'within-original-window')
    assert response.status_code == 200 and response.json()['status'] == 'prepared', response.text
    after = saved(client, case)
    assert after['deadline'] == before['deadline']
    assert 0 < after['remaining_seconds'] <= 50
    assert after['limits'] == before['limits'] and len(model.calls) == 2


def test_legacy_intake_keeps_existing_conversation_time_renewal(client):
    case, model = setup_case(client, goal_first=False)
    before = set_window(client, case, -20)
    response = prepare(client, case, 'legacy-conversation')
    assert response.status_code == 200 and response.json()['status'] == 'prepared', response.text
    after = saved(client, case)
    assert after['deadline'] > before['deadline']
    assert datetime.fromisoformat(after['deadline']) > datetime.now(UTC)
    assert 0 < after['remaining_seconds'] <= 90 and len(model.calls) == 2


@pytest.mark.parametrize('expired', [False, True])
def test_only_explicit_added_minutes_extend_goal_time_without_restoring_old_balance(client, expired):
    case, model = setup_case(client)
    before = set_window(client, case, -20 if expired else 45, remaining=90)
    db = client.app.state.database
    calls = db.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (case,))
    started = datetime.now(UTC)
    response = client.post(f'/api/cases/{case}/agents/research/control', json=dict(
        action='increase', reason='Explicit one-minute synthetic allowance', additional_minutes=1))
    ended = datetime.now(UTC)
    assert response.status_code == 200, response.text
    after = saved(client, case)
    if expired:
        assert started + timedelta(seconds=60) <= datetime.fromisoformat(after['deadline']) <= ended + timedelta(seconds=60)
        assert after['remaining_seconds'] == 60
    else:
        assert datetime.fromisoformat(after['deadline']) == datetime.fromisoformat(before['deadline']) + timedelta(seconds=60)
        assert 60 < after['remaining_seconds'] <= 105
    assert after['limits'] == before['limits']
    assert db.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (case,)) == calls
    assert len(model.calls) == 1 and response.json()['status'] == 'prepared'
    assert prepare(client, case, 'after-explicit-minutes').json()['status'] == 'prepared'
    assert len(model.calls) == 2 and saved(client, case)['deadline'] == after['deadline']


def test_request_only_increase_cannot_reopen_expired_goal_time(client):
    case, model = setup_case(client)
    before = set_window(client, case, -20)
    response = client.post(f'/api/cases/{case}/agents/research/control', json=dict(
        action='increase', reason='Add only request capacity without more time', max_requests=5, additional_minutes=0))
    assert response.status_code == 200, response.text
    after = saved(client, case)
    assert after['deadline'] == before['deadline'] and after['remaining_seconds'] == 0
    assert after['limits']['max_requests'] == 5
    assert prepare(client, case, 'no-added-time').json()['status'] == 'needs_review'
    assert len(model.calls) == 1
