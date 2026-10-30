"""Finite buyer delegation in the existing case run and action records.

This module admits and checks work. GoalRunner remains the case executor and the
existing Research driver remains the only executor of a native investigation.
"""
from datetime import UTC, datetime

from saqr.contracts.goal_first import CloseDelegation, DelegateCase
from saqr.contracts.roles import OWNERS
from saqr.controls.operations import RuntimeControl, actor_for
from saqr.storage.database import json_digest, json_text, read_json, utc_now
from saqr.storage.repository import CaseRepository, new_id
from saqr.storage.working_brief import BriefConflict, WorkingBrief, workspace

WORK_CAPABILITIES = {'research': 'research', 'save_candidates': 'research',
                     'qualify_supplier': 'qualification', 'compare_offers': 'comparison',
                     'draft_outreach': 'outreach', 'draft_clarification': 'outreach'}


def _save(con, case_id, saved):
    con.execute('UPDATE case_runs SET state_json=?,updated_at=? WHERE case_id=?', (json_text(saved), utc_now(), case_id))


def state(con, case_id):
    row = con.execute('SELECT * FROM case_runs WHERE case_id=?', (case_id,)).fetchone()
    saved = read_json(row['state_json'], {}) if row else {}
    return row, saved, saved.get('coordination')


def lifecycle(parent, *, paused=False):
    """Effective finite-envelope state, without changing counters on a read."""
    if parent['status'] != 'active':
        return parent['status']
    if datetime.fromisoformat(parent['deadline']) <= datetime.now(UTC):
        return 'expired'
    if paused:
        return 'paused'
    if any(item['status'] in {'admitted', 'running'} for item in parent['work_items'].values()):
        return 'active'
    if parent['work_items_used'] >= parent['max_work_items'] or parent['decisions_used'] >= parent['max_decisions']:
        return 'exhausted'
    return 'active'


def require_idle(repository, con, case_id, *, allow_queued=False):
    """Time expiry is not owner exit or settlement; keep uncertain work held."""
    run = con.execute('SELECT * FROM case_runs WHERE case_id=?', (case_id,)).fetchone()
    if run and (run['lease_token'] or run['status'] == 'running' or run['status'] == 'queued' and not allow_queued):
        raise BriefConflict('Pause and reconcile the case executor before changing its working mode')
    checks = [
        ('model_calls', "status IN ('running','returned')"),
        ('budget_reservations', "status IN ('reserved','uncertain','overrun')"),
        ('research_actions', "status IN ('running','interrupted')"),
        ('outbox', "status IN ('pending','sending','uncertain') OR uncertain=1"),
        ('runtime_operations', "state IN ('running','uncertain') OR (state='queued' AND kind!='case_queue')"),
    ]
    for table, condition in checks:
        if con.execute(f'SELECT 1 FROM {table} WHERE case_id=? AND ({condition}) LIMIT 1', (case_id,)).fetchone():
            raise BriefConflict('Reconcile unfinished or uncertain work and accounting before changing the working mode')
    research = con.execute('SELECT * FROM market_research WHERE case_id=?', (case_id,)).fetchone()
    if research and (research['lease_token'] or research['status'] in {'queued', 'running', 'paused'}
                     or not children_idle(con, read_json(research['state_json'], {}))):
        raise BriefConflict('Stop and settle the current Research investigation and its children before changing the working mode')


def _close(repository, con, case_id, saved, parent, actor, reason):
    require_idle(repository, con, case_id)
    for decision in parent['decisions'].values():
        if decision['status'] != 'pending':
            continue
        from saqr.model_service.lifecycle import owner_has_exited
        from saqr.workflows.goal_runner import permissions
        if not permissions(repository, case_id, actor)['can_recover']:
            raise PermissionError('Current recovery responsibility is required to retire an interrupted Lead decision')
        try:
            exited = bool(decision.get('execution_owner_id') and owner_has_exited(repository.database.path, decision['execution_owner_id']))
        except (OSError, RuntimeError):
            exited = False
        if not exited:
            raise BriefConflict('Proven prior-owner exit is required before retiring the pending Lead decision')
        action = con.execute("SELECT * FROM actions WHERE id=? AND case_id=? AND action_type='lead_decision' AND status='model_pending'",
                             (decision['action_id'], case_id)).fetchone()
        if not action or read_json(action['input_json'], {}).get('run_id') != parent['run_id']:
            raise BriefConflict('The exact pending Lead action must be reconciled before closing')
        decision.update(status='withheld', reason='Buyer closed the delegation after proven owner exit and native settlement; no replay.', retired_at=utc_now())
        con.execute("UPDATE actions SET status='held',output_json=?,completed_at=? WHERE id=? AND case_id=? AND status='model_pending'",
                    (json_text(decision), utc_now(), decision['action_id'], case_id))
        repository._audit(con, case_id, actor, 'lead_decision_retired', {'key': decision['key'], 'reason': reason})
    for item in parent['work_items'].values():
        if item['status'] in {'admitted', 'running'}:
            action = con.execute('SELECT * FROM actions WHERE id=? AND case_id=?', (item['action_id'], case_id)).fetchone()
            research = con.execute('SELECT * FROM market_research WHERE case_id=?', (case_id,)).fetchone()
            binding = (read_json(research['state_json'], {}).get('execution_scope') or {}) if research else {}
            if not action or action['action_type'] != 'research' or binding.get('work_action_id') != item['action_id']:
                raise BriefConflict('Reconcile the admitted native work outcome before closing its delegation')
            # A native terminal Research record is proof of stopping, not success.
            outcome = {'status': 'held', 'native_status': research['status'], 'reason': research['reason']}
            item['status'] = 'held'
            con.execute('UPDATE actions SET status=?,output_json=?,completed_at=? WHERE id=?',
                        ('held', json_text(outcome), utc_now(), item['action_id']))
    parent.update(status='closed', closed_at=utc_now(), closed_by=actor, close_reason=reason)
    saved['entry_intent'] = 'specialist_task'
    _save(con, case_id, saved)
    repository._audit(con, case_id, actor, 'delegation_closed',
                      {'run_id': parent['run_id'], 'reason': reason, 'decisions_used': parent['decisions_used'],
                       'work_items_used': parent['work_items_used']})


def close(repository, case_id, payload, actor):
    command = CloseDelegation.model_validate(payload)
    def apply(con, actor, case, brief, body):
        _, saved, parent = state(con, case_id)
        if not parent or parent['run_id'] != body['run_id'] or brief['control_version'] != body['expected_control_version']:
            raise BriefConflict('The delegation or case controls changed; review again')
        if parent['status'] != 'closed':
            _close(repository, con, case_id, saved, parent, actor, body['reason'])
        return {'run_id': parent['run_id'], 'status': 'closed', 'entry_intent': 'specialist_task'}
    return WorkingBrief(repository)._command(case_id, actor, 'close_delegation', command, apply, control=True)


def delegate(repository, case_id, payload, actor):
    command = DelegateCase.model_validate(payload)
    def apply(con, actor, case, brief, body):
        if (brief['input_state'] != 'ready' or brief['control_state'] != 'active'
                or brief['input_version'] != body['expected_input_version']
                or brief['control_version'] != body['expected_control_version']
                or case['active_requirement_version'] != body['expected_native_requirement_version']
                or case['active_authority_version'] != body['expected_authority_version']):
            raise BriefConflict('Inputs, requirements or authority changed. Review delegation again.')
        try:
            deadline = datetime.fromisoformat(body['deadline'])
            if deadline.tzinfo is None or deadline <= datetime.now(UTC):
                raise ValueError()
        except ValueError as exc:
            raise ValueError('Choose a future absolute deadline with its time zone') from exc
        row, saved, old = state(con, case_id)
        if old and old.get('status') == 'active':
            if body['replaces_run_id'] != old['run_id'] or lifecycle(old) not in {'expired', 'exhausted'}:
                raise BriefConflict('This case already has a delegation; close it or explicitly review its expired/exhausted replacement')
            _close(repository, con, case_id, saved, old, actor, 'Explicitly replaced after review of the original finite envelope')
        elif body['replaces_run_id'] and (not old or old['run_id'] != body['replaces_run_id']):
            raise BriefConflict('The previous delegation changed; review the replacement again')
        require_idle(repository, con, case_id, allow_queued=True)
        if row and row['lease_token']:
            raise BriefConflict('Reconcile the current executor before changing delegation')
        if con.execute("SELECT id FROM model_calls WHERE case_id=? AND status IN ('running','returned')", (case_id,)).fetchone():
            raise BriefConflict('Reconcile unfinished model work before delegating')
        if old:
            saved.setdefault('coordination_history', []).append(old)
        runtime = RuntimeControl(repository.database)
        saved['entry_intent'] = 'delegate_case'
        saved['coordination'] = {
            'version': 1, 'run_id': new_id('delegation'), 'actor': actor, 'status': 'active',
            'scope': body['scope'], 'actions': sorted(body['actions']),
            'deadline': deadline.astimezone(UTC).isoformat(),
            'max_decisions': body['max_decisions'], 'max_work_items': body['max_work_items'],
            'decisions_used': 0, 'work_items_used': 0, 'decisions': {}, 'work_items': {},
            'versions': {'draft': brief['draft_version'], 'inputs': brief['input_version'],
                         'control': brief['control_version'], 'requirements': case['active_requirement_version'],
                         'authority': case['active_authority_version']},
            'config_id': runtime.config_id(con), 'policy_version': runtime.control(con)['policy_version']}
        if not row:
            con.execute("""INSERT INTO case_runs(case_id,status,stage,reason,state_json,created_at,updated_at,requested_by)
                VALUES (?,'queued','brief','The buyer delegated bounded case work.',?,?,?,?)""",
                (case_id, json_text(saved), utc_now(), utc_now(), actor))
        else:
            _save(con, case_id, saved)
        return {'run_id': saved['coordination']['run_id'], 'deadline': saved['coordination']['deadline'],
                'max_decisions': body['max_decisions'], 'max_work_items': body['max_work_items']}
    return WorkingBrief(repository)._command(case_id, actor, 'delegate_case', command, apply, control=True)


def guard(repository, con, case_id, *, run_id=None, admission=False):
    row, saved, coordination = state(con, case_id)
    case = repository.require_case(case_id)
    brief = workspace(repository.database, case_id, con)
    if (not coordination or coordination.get('version') != 1 or coordination.get('status') != 'active'
            or saved.get('entry_intent') != 'delegate_case'
            or run_id is not None and coordination['run_id'] != run_id):
        raise ValueError('No matching active buyer delegation')
    if case['status'] == 'stopped' or row['status'] in {'stopped', 'paused', 'blocked', 'complete'}:
        raise ValueError('Delegated case work is stopped or paused')
    if not brief or brief['control_state'] != 'active' or brief['input_state'] != 'ready':
        raise ValueError('Delegated inputs or case controls need review')
    if datetime.fromisoformat(coordination['deadline']) <= datetime.now(UTC):
        raise ValueError('The original delegation deadline has expired')
    actor_for(repository, case_id, coordination['actor'])
    runtime = RuntimeControl(repository.database)
    control = con.execute('SELECT state,policy_version FROM runtime_control WHERE id=1').fetchone()
    if not control or control['state'] != 'accepting':
        raise ValueError('Saqr is draining; delegated work cannot dispatch')
    if (coordination['config_id'] != runtime.config_id(con)
            or coordination['policy_version'] != control['policy_version']):
        raise ValueError('Delegated operating configuration changed')
    if admission and coordination['work_items_used'] >= coordination['max_work_items']:
        raise ValueError('The delegated work-item ceiling has been reached')
    return saved, coordination


def admit_work(repository, con, case_id, run_id, action, arguments, *, key):
    saved, coordination = guard(repository, con, case_id, run_id=run_id)
    if action not in WORK_CAPABILITIES or action not in coordination['actions']:
        raise ValueError('This work is outside the exact delegated scope')
    digest = json_digest({'action': action, 'arguments': arguments})
    existing = coordination['work_items'].get(key)
    if existing:
        if existing['input_digest'] != digest:
            raise ValueError('This work key belongs to different native inputs')
        return existing['action_id']
    guard(repository, con, case_id, run_id=run_id, admission=True)
    action_id = new_id('delegated_work')
    capability = WORK_CAPABILITIES[action]
    case = repository.require_case(case_id)
    con.execute('''INSERT INTO actions
        (id,case_id,supplier_id,action_type,actor_role,status,input_json,output_json,authority_check,
         requirement_version,idempotency_key,created_at)
        VALUES (?,?,?,?,?,'admitted',?,'{}',?,?,?,?)''',
        (action_id, case_id, arguments.get('supplier_id'), action, OWNERS[capability],
         json_text({'run_id': run_id, 'capability': capability, 'arguments': arguments}),
         'Explicit finite buyer delegation; native controls still apply', case['active_requirement_version'],
         'delegated:' + json_digest([case_id, run_id, key]), utc_now()))
    coordination['work_items_used'] += 1
    coordination['work_items'][key] = {'action_id': action_id, 'input_digest': digest, 'status': 'admitted'}
    _save(con, case_id, saved)
    repository._audit(con, case_id, coordination['actor'], 'delegated_work_admitted',
                      {'run_id': run_id, 'action_id': action_id, 'capability': capability,
                       'work_items_used': coordination['work_items_used']})
    return action_id


def finish_work(repository, con, case_id, action_id, outcome):
    _, saved, parent = state(con, case_id)
    if not parent:
        raise ValueError('The delegated work owner is unavailable')
    entry = next((item for item in parent['work_items'].values() if item['action_id'] == action_id), None)
    if not entry:
        raise ValueError('Work item belongs to another delegation')
    status = outcome['status']
    entry['status'] = status
    con.execute('UPDATE actions SET status=?,output_json=?,completed_at=? WHERE id=? AND case_id=?',
                (status, json_text(outcome), utc_now(), action_id, case_id))
    _save(con, case_id, saved)


def bind_research(repository, con, case_id, research, run_id):
    """Persist the binding and increment once, in the Research start transaction."""
    order = research.get('order') or {}
    if not order.get('confirmed') or not order.get('confirmed_scope_hash') or not order.get('investigation_key'):
        raise ValueError('Research needs its exact confirmed native scope before delegation')
    saved, parent = guard(repository, con, case_id, run_id=run_id)
    if research.get('directory_actor_id') != parent['actor']:
        raise PermissionError('The Research operator must own the reviewed delegation')
    arguments = {'investigation_key': order['investigation_key'], 'confirmed_scope_hash': order['confirmed_scope_hash']}
    ident = admit_work(repository, con, case_id, run_id, 'research', arguments, key='research:' + order['investigation_key'])
    research['execution_scope'] = {'kind': 'delegated', 'parent_run_id': run_id, 'work_action_id': ident, **arguments}
    research['deadline'] = min(datetime.fromisoformat(research['deadline']), datetime.fromisoformat(parent['deadline'])).isoformat()
    return research['execution_scope']


def guard_research(database, case_id, research, connection=None, *, allow_finished=False):
    """Every native entry and late publication rechecks the persisted parent.

    The admitted final work item can finish at the ceiling. Only new admission
    checks the remaining item count. Existing native time/request/cost guards stay.
    """
    binding = research.get('execution_scope')
    if not binding:
        return  # Historical metadata never implies delegation.
    if binding.get('kind') == 'independent':
        return
    if binding.get('kind') != 'delegated':
        raise ValueError('Unknown Research execution scope')
    if connection is None:
        with database.read_snapshot() as con:
            return guard_research(database, case_id, research, con, allow_finished=allow_finished)
    repository = CaseRepository(database)
    _, parent = guard(repository, connection, case_id, run_id=binding.get('parent_run_id'))
    order = research.get('order') or {}
    if (binding.get('investigation_key') != order.get('investigation_key')
            or binding.get('confirmed_scope_hash') != order.get('confirmed_scope_hash')
            or research.get('directory_actor_id') != parent['actor']):
        raise ValueError('Delegated Research identity or actor changed')
    item = parent['work_items'].get('research:' + order['investigation_key'])
    action = connection.execute('SELECT * FROM actions WHERE id=? AND case_id=?', (binding.get('work_action_id'), case_id)).fetchone()
    arguments = {'investigation_key': order['investigation_key'], 'confirmed_scope_hash': order['confirmed_scope_hash']}
    if (not item or not action or item['action_id'] != action['id'] or action['action_type'] != 'research'
            or action['status'] not in ({'admitted', 'running', 'completed', 'partial', 'held', 'failed'} if allow_finished else {'admitted', 'running'})
            or item['input_digest'] != json_digest({'action': 'research', 'arguments': arguments})
            or read_json(action['input_json']) != {'run_id': parent['run_id'], 'capability': 'research', 'arguments': arguments}):
        raise ValueError('Delegated Research has no matching admitted native work item')
    return parent


def finish_research(repository, case_id):
    """Record only a native terminal outcome; never infer qualification or completion."""
    with repository.database.transaction() as con:
        row = con.execute('SELECT * FROM market_research WHERE case_id=?', (case_id,)).fetchone()
        research = read_json(row['state_json'], {}) if row else {}
        binding = research.get('execution_scope') or {}
        if binding.get('kind') != 'delegated' or row['status'] in {'queued', 'running', 'paused'} or row['lease_token']:
            return
        action = con.execute('SELECT * FROM actions WHERE id=? AND case_id=?', (binding['work_action_id'], case_id)).fetchone()
        if not action or action['status'] not in {'admitted', 'running'}:
            return
        status = 'completed' if row['status'] in {'ready_for_qualification', 'answer_ready'} else 'partial' if row['status'] in {'diminishing_returns', 'no_candidates', 'internal_only'} else 'held'
        finish_work(repository, con, case_id, action['id'],
                    {'status': status, 'native_status': row['status'], 'reason': row['reason'],
                     'investigation_key': binding['investigation_key'],
                     'gaps': research.get('gaps', []), 'review_fingerprint': research.get('review_fingerprint')})


def children_idle(con, research):
    """Attaching existing independent work never steals an active finite child."""
    unified = research.get('unified') or {}
    for table, ids in [('index_jobs', [unified['collection_job']] if unified.get('collection_job') else []),
                       ('embedding_builds', unified.get('build_jobs', []))]:
        for ident in ids:
            row = con.execute(f'SELECT * FROM {table} WHERE id=?', (ident,)).fetchone()
            if not row or row['status'] in {'queued', 'running', 'uncertain'} or any(row[key] for key in row.keys() if key in {'lease_token', 'owner_id'}):
                return False
    return True
