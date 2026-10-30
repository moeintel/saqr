"""Atomic parent work-item admission and native Research entry guards."""
from datetime import UTC, datetime, timedelta

import pytest

from test_goal_first_intake import enable, create
from test_goal_first_workflow import scope_payload
from saqr.storage.database import read_json, json_text
from saqr.workflows.coordination import delegate, bind_research, guard_research, admit_work
from saqr.workflows.goal_runner import GoalRunner


def setup(client, *, max_work_items=1, actions=None):
    actor = enable(client)
    view = create(client)
    repo = client.app.state.repository
    brief = view['goal_first']
    payload = dict(request_key='delegation-one', expected_draft_version=brief['draft_version'],
        expected_input_version=brief['input_version'], expected_control_version=brief['control_version'],
        expected_native_requirement_version=view['active_requirement_version'],
        expected_authority_version=view['active_authority_version'], scope='Research the saved case within these limits.',
        actions=actions or ['research', 'qualify_supplier'], deadline=(datetime.now(UTC) + timedelta(minutes=3)).isoformat(),
        max_decisions=3, max_work_items=max_work_items)
    result = delegate(repo, view['id'], payload, actor)
    assert delegate(repo, view['id'], payload, actor) == result
    return repo, view, actor, payload, result


def parent(repo, case):
    return read_json(repo.database.fetch_one('SELECT state_json FROM case_runs WHERE case_id=?', (case,))['state_json'])['coordination']


def test_one_research_investigation_is_one_work_item_even_at_ceiling(client):
    repo, view, actor, _, delegation = setup(client)
    case = view['id']
    runner = GoalRunner(client.app.state.flow)
    payload = {**scope_payload(view), 'execution': 'delegated'}
    result = runner.scope(case, payload, actor)
    assert runner.scope(case, payload, actor) == result
    research = read_json(repo.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (case,))['state_json'])
    before = parent(repo, case)
    assert before['work_items_used'] == before['max_work_items'] == 1
    assert research['execution_scope']['parent_run_id'] == delegation['run_id']
    assert datetime.fromisoformat(research['deadline']) <= datetime.fromisoformat(delegation['deadline'])
    for _ in range(3):
        assert guard_research(repo.database, case, research)['run_id'] == delegation['run_id']
    with repo.database.transaction() as con:
        assert bind_research(repo, con, case, research, delegation['run_id']) == research['execution_scope']
    assert parent(repo, case) == before
    with pytest.raises(ValueError, match='ceiling'):
        with repo.database.transaction() as con:
            admit_work(repo, con, case, delegation['run_id'], 'qualify_supplier', {}, key='next')
    assert parent(repo, case) == before
    assert len(repo.database.fetch_all("SELECT * FROM actions WHERE action_type='research'")) == 1


def test_native_start_cannot_detach_delegated_research(client):
    repo, view, actor, _, _ = setup(client)
    runner = GoalRunner(client.app.state.flow)
    runner.scope(view['id'], {**scope_payload(view), 'execution': 'delegated'}, actor)
    with pytest.raises(ValueError, match='cannot silently'):
        runner.scope(view['id'], {**scope_payload(view, 'new-independent'), 'execution': 'independent'}, actor)
    assert parent(repo, view['id'])['work_items_used'] == 1


@pytest.mark.parametrize('change', ['pause', 'stop', 'expire', 'wrong_run', 'wrong_action', 'changed_scope'])
def test_every_native_guard_rechecks_parent_and_exact_binding(client, change):
    repo, view, actor, _, _ = setup(client)
    case = view['id']
    GoalRunner(client.app.state.flow).scope(case, {**scope_payload(view), 'execution': 'delegated'}, actor)
    research = read_json(repo.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (case,))['state_json'])
    if change in {'pause', 'stop'}:
        repo.database.execute('UPDATE case_runs SET status=? WHERE case_id=?', ('paused' if change == 'pause' else 'stopped', case))
    elif change == 'expire':
        row = repo.database.fetch_one('SELECT state_json FROM case_runs WHERE case_id=?', (case,))
        saved = read_json(row['state_json'])
        saved['coordination']['deadline'] = '2000-01-01T00:00:00+00:00'
        repo.database.execute('UPDATE case_runs SET state_json=? WHERE case_id=?', (json_text(saved), case))
    elif change == 'wrong_run': research['execution_scope']['parent_run_id'] = 'another-run'
    elif change == 'wrong_action': research['execution_scope']['work_action_id'] = 'another-action'
    else: research['order']['confirmed_scope_hash'] = 'changed'
    with pytest.raises((ValueError, PermissionError)):
        guard_research(repo.database, case, research)
    assert parent(repo, case)['work_items_used'] == 1


def test_failed_atomic_admission_rolls_back_counter_and_action(client):
    repo, view, _, _, delegation = setup(client)
    case = view['id']
    before = parent(repo, case)
    with pytest.raises(RuntimeError, match='fixture rollback'):
        with repo.database.transaction() as con:
            admit_work(repo, con, case, delegation['run_id'], 'qualify_supplier', {}, key='fixture')
            raise RuntimeError('fixture rollback')
    assert parent(repo, case) == before
    assert repo.database.fetch_all('SELECT * FROM actions WHERE case_id=?', (case,)) == []


def test_direct_research_has_no_parent_charge_and_cannot_be_implicitly_adopted(client):
    actor = enable(client)
    view = create(client)
    runner = GoalRunner(client.app.state.flow)
    repo = client.app.state.repository
    with pytest.raises(ValueError, match='delegation'):
        runner.scope(view['id'], {**scope_payload(view), 'execution': 'delegated'}, actor)
    runner.scope(view['id'], scope_payload(view), actor)
    research = read_json(repo.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (view['id'],))['state_json'])
    assert research['execution_scope'] == {'kind': 'independent'}
    assert repo.database.fetch_all("SELECT * FROM actions WHERE action_type='research'") == []
