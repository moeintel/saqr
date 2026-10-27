"""Action admission over native case runs and tools, without a second executor."""
from datetime import UTC, datetime, timedelta

from saqr.contracts.goal_first import GoalControl, PreparationRecovery, ResearchScope
from saqr.controls.access import AccessService
from saqr.controls.mandate import validate_action
from saqr.controls.operations import ACTOR, RuntimeControl, actor_for, acting_as
from saqr.model_service.lifecycle import owner_has_exited
from saqr.model_service.readiness import assistance_status
from saqr.storage.database import json_digest, json_text, read_json, utc_now
from saqr.storage.goal_first import SourcingEntry
from saqr.storage.repository import new_id
from saqr.storage.working_brief import BriefConflict, WorkingBrief, workspace
from saqr.workflows.action_readiness import SUPPORTED, evaluate_action
from saqr.workflows import research_order
from saqr.workflows.research_policy import POLICY_VERSION


def queue_check(repository, con, case_id, actor):
    """Commit intent with its input mutation; process wake is only an optimization."""
    state = workspace(repository.database, case_id, con)
    if not state:
        return
    old = con.execute('SELECT * FROM case_runs WHERE case_id=?', (case_id,)).fetchone()
    if state['input_state'] != 'ready' or state['control_state'] != 'active':
        if old and old['status'] != 'running':
            con.execute('UPDATE case_runs SET status=?,reason=?,updated_at=? WHERE case_id=?',
                        ('paused' if state['control_state'] == 'paused' else 'needs_buyer', 'Case is paused or selected inputs need settlement.', utc_now(), case_id))
        return
    runtime = RuntimeControl(repository.database)
    control = runtime.control(con)
    intent = dict(id=new_id('goal_check'), actor=actor, config_id=runtime.config_id(con), policy_version=control['policy_version'])
    saved = read_json(old['state_json'], {}) if old else {}
    if old and old['status'] == 'running':
        saved['goal_pending'] = intent
        con.execute('UPDATE case_runs SET state_json=?,updated_at=? WHERE case_id=?', (json_text(saved), utc_now(), case_id))
        return
    if old and old['queue_operation_id']:
        con.execute("UPDATE runtime_operations SET state='cancelled',actual_units='0',finished_at=? WHERE id=? AND kind='case_queue' AND state='queued'", (utc_now(), old['queue_operation_id']))
    saved['goal_check'] = intent
    con.execute("""INSERT INTO case_runs(case_id,status,stage,reason,state_json,created_at,updated_at,requested_by)
        VALUES (?,'queued','brief','A bounded current-state check is queued.',?,?,?,?)
        ON CONFLICT(case_id) DO UPDATE SET status='queued',state_json=excluded.state_json,
        reason=excluded.reason,requested_by=excluded.requested_by,queue_operation_id=NULL,
        lease_token=NULL,lease_until=NULL,next_due_at=NULL,updated_at=excluded.updated_at""",
        (case_id, json_text(saved), utc_now(), utc_now(), actor))


def permissions(repository, case_id, actor):
    if actor == 'fixture:' + case_id and repository.require_case(case_id)['data_label'] == 'development_fixture':
        return {'can_view': True, 'can_operate': True, 'can_control': True, 'can_recover': True}
    try:
        access = AccessService(repository.database); principal = access.get_principal(actor)
        return dict(can_view=access.permits(principal, 'case:view', case_id)[0],
                    can_operate=access.permits(principal, 'case:operate', case_id)[0],
                    can_control=access.permits(principal, 'case:control', case_id)[0],
                    can_recover=access.permits(principal, 'recovery:run')[0])
    except (KeyError, TypeError):
        return {'can_view': False, 'can_operate': False, 'can_control': False, 'can_recover': False}


def source_changed(repository, con, case_id, actor=None):
    """An existing, explicitly requested goal can recheck changed native inputs."""
    if not workspace(repository.database, case_id, con):
        return
    candidate = actor or ACTOR.get()
    if not candidate or not permissions(repository, case_id, candidate)['can_operate']:
        run = con.execute('SELECT requested_by FROM case_runs WHERE case_id=?', (case_id,)).fetchone()
        candidate = run['requested_by'] if run else None
    if candidate and permissions(repository, case_id, candidate)['can_operate']:
        queue_check(repository, con, case_id, candidate)


def snapshot(repository, case_id, actor, *, model=None, research_state=None):
    rights = permissions(repository, case_id, actor)
    if not rights['can_view']:
        return dict(**rights, stopped=True, paused=True, inputs_settled=False, questions=[], basis_versions={})
    case = repository.require_case(case_id); db = repository.database
    brief = WorkingBrief(repository).projection(case_id)
    questions = [{**q, 'mapped': True} for q in brief['questions']]
    mapped = {q['id'] for q in questions}
    questions += [{'id': q['id'], 'status': q['status'], 'mapped': False, 'reason': q['question']}
                  for q in db.fetch_all("SELECT id,status,question FROM unresolved_questions WHERE case_id=? AND supplier_id IS NULL AND status='open'", (case_id,)) if q['id'] not in mapped]
    row = db.fetch_one('SELECT * FROM market_research WHERE case_id=?', (case_id,))
    research = research_state if research_state is not None else read_json(row['state_json'], {}) if row else {}
    scope_current = bool(row and row['requirement_version'] == case['active_requirement_version'] and
                         (research.get('order') or {}).get('confirmed') is True and
                         (research.get('order') or {}).get('confirmed_scope_hash') == research_order.scope_hash(repository, case_id, research))
    receipt = research_order.receipt(db, case_id, research) if scope_current else None
    requirements = repository.requirement_versions(case_id)[-1]['requirements']
    facts = brief['facts']
    from saqr.controls.budget import budget_view
    from saqr.workflows.market_research import usage
    with db.read_snapshot() as con:
        budget = budget_view(con, case_id)
        totals = usage(con, case_id) if research else None
    return dict(**rights, stopped=case['status'] == 'stopped', paused=brief['control_state'] == 'paused',
        inputs_settled=brief['input_state'] == 'ready', questions=questions,
        accessible_attachment=bool(db.fetch_one("SELECT id FROM documents WHERE case_id=? AND extraction_status='extracted'", (case_id,))),
        ai_assistance=assistance_status(repository, model, case_id, actor=actor, task='intake') if model else None,
        draft_assistance=assistance_status(repository, model, case_id, actor=actor, task='rfq') if model else None,
        useful_query=bool(research.get('goal') and len(research['goal']) >= 10),
        research_scope_confirmed=scope_current, index_checkpoint_current=bool(receipt),
        research_window_open=bool(research and research.get('deadline', '') > utc_now()
                                  and research.get('remaining_seconds', 0) > 0
                                  and totals['requests'] < research['limits']['max_requests']),
        source_policy_current=bool(research.get('source_policy', {}).get('version') == POLICY_VERSION),
        research_accounting_ready=not (budget['legacy_usage_unknown'] or any(r['status'] in {'uncertain', 'overrun'} for r in budget['reservations'])),
        confirmed_requirements_current=bool(requirements and brief['confirmed_requirement_version'] == case['active_requirement_version']),
        supplier_available=bool(repository.suppliers(case_id)), quotations_available=bool(repository.latest_quotations(case_id)),
        draft_authority=validate_action(action_type='draft_rfq', mandate=case['mandate']).allowed,
        compare_authority=bool(case['completion'] and validate_action(action_type='compare_offers', mandate=case['mandate']).allowed),
        confirmed_date=any(f['state'] == 'confirmed' and f['key'] in {'date', 'event_date', 'delivery_date', 'required_timing'} for f in facts),
        purchase_budget_known=brief['context_fields']['purchase_budget']['status'] == 'known',
        # No new availability/affordability engine: native evidence rules still own claims.
        availability_evidence=False, affordability_evidence=False,
        basis_versions={'draft': brief['draft_version'], 'requirements': brief['confirmed_requirement_version'],
                        'native_requirements': case['active_requirement_version'], 'authority': case['active_authority_version'],
                        'inputs': brief['input_version'], 'control': brief['control_version']})


def research_block(repository, case_id, actor, state):
    current = snapshot(repository, case_id, actor, research_state=state)
    if (state.get('pending') or {}).get('action') == 'intake':
        # Language interpretation precedes scope confirmation and does not
        # search or plan discovery. Native execution and accounting still gate it.
        checks = (
            ('can_operate', True, 'case_access', 'Current case operating access is required.'),
            ('stopped', False, 'case_stopped', 'The buyer stopped this case.'),
            ('paused', False, 'case_paused', 'Resume this case before interpreting the research request.'),
            ('inputs_settled', True, 'inputs_pending', 'Settle selected inputs before interpreting the research request.'),
            ('research_window_open', True, 'original_research_limits', 'The original research deadline and request allowance must be verified before continuing.'),
            ('research_accounting_ready', True, 'research_accounting', 'Current research accounting must be verified before continuing.'),
        )
        return next((dict(code=code, detail=detail) for key, expected, code, detail in checks
                     if current.get(key) is not expected), None)
    action = 'lookup_records' if (state.get('pending') or {}).get('action') == 'search' else 'explore_records'
    result = evaluate_action(current, actor, action)
    return result['blockers'][0] if not result['eligible'] else None


class GoalRunner:
    def __init__(self, flow):
        self.flow = flow; self.repository = flow.repository; self.database = flow.repository.database
        self.brief = WorkingBrief(self.repository)

    def candidate_review_current(self, view):
        research = view.get('research')
        return bool(research and research['status'] == 'ready_for_qualification' and not research['is_stale']
                    and bool(research['state'].get('review_fingerprint'))
                    and research['state'].get('model_binding') == self.flow.research._model_binding())

    def scope(self, case_id, payload, actor):
        payload = ResearchScope.model_validate(payload)
        def apply(con, actor, case, state, body):
            if state['control_state'] != 'active' or state['input_state'] != 'ready':
                raise BriefConflict('Resume and settle selected inputs before confirming research scope')
            if case['active_requirement_version'] != body['expected_native_requirement_version']:
                raise BriefConflict('Confirmed requirements changed. Review the scope again.')
            return self.flow.research.start(case_id, {'goal': body['goal'], 'location': body['location'],
                'source_mode': body['source_mode'], 'automatic_public': False, 'mode': 'suppliers',
                'contract_version': 'request-candidate-v1', 'depth': 'quick', 'request_key': body['request_key'],
                'max_requests': body['max_requests'], 'minutes': body['minutes']}, principal_id=actor, _connection=con)
        return self.brief._command(case_id, actor, 'research_scope', payload, apply, control=True)

    def control(self, case_id, payload, actor):
        payload = GoalControl.model_validate(payload)
        def apply(con, actor, case, state, body):
            target = 'paused' if body['action'] == 'pause' else 'active'
            if state['control_state'] == target:
                return {'control_state': target, 'control_version': state['control_version']}
            version = state['control_version'] + 1
            con.execute('UPDATE working_briefs SET control_state=?,control_version=?,updated_at=? WHERE case_id=?', (target, version, utc_now(), case_id))
            research = con.execute('SELECT * FROM market_research WHERE case_id=?', (case_id,)).fetchone()
            if research:
                saved = read_json(research['state_json'])
                saved['remaining_seconds'] = min(saved['remaining_seconds'], max(0, (datetime.fromisoformat(saved['deadline']) - datetime.now(UTC)).total_seconds()))
                if target == 'paused' and research['status'] in {'queued', 'running'}:
                    saved['goal_case_pause'] = True
                    con.execute("UPDATE market_research SET status='paused',reason='The sourcing case is paused.',state_json=? WHERE case_id=?", (json_text(saved), case_id))
                elif target == 'active' and saved.pop('goal_case_pause', False):
                    saved['goal_control_version'] = version
                    in_flight = bool(research['lease_token'] or con.execute("SELECT id FROM research_actions WHERE case_id=? AND status='running'", (case_id,)).fetchone())
                    fresh = not in_flight and saved['deadline'] > utc_now()
                    con.execute('UPDATE market_research SET status=?,reason=?,state_json=? WHERE case_id=?',
                                ('queued' if fresh else 'needs_review', 'Resumed within the original deadline and allowance.' if fresh else 'Review the in-flight outcome or expired original deadline before continuing.', json_text(saved), case_id))
            return {'control_state': target, 'control_version': version}
        return self.brief._command(case_id, actor, 'control', payload, apply, control=True)

    def recover_preparation(self, case_id, payload, actor):
        payload = PreparationRecovery.model_validate(payload)
        if not permissions(self.repository, case_id, actor)['can_recover']:
            raise PermissionError('Current recovery responsibility and buyer control are required')
        self.flow.model.recover()  # Existing owner/receipt rules; never clear a marker or unknown charge here.
        def apply(con, actor, case, state, body):
            row = con.execute("SELECT * FROM sourcing_preparations WHERE id=? AND case_id=? AND status='pending'", (body['preparation_id'], case_id)).fetchone()
            try: exited = bool(row and owner_has_exited(self.database.path, row['owner_id']))
            except (OSError, RuntimeError): exited = False
            if not exited:
                raise BriefConflict('The exact prior execution owner must have proven exit before recovery')
            if con.execute("SELECT id FROM model_calls WHERE case_id=? AND operation_key=? AND status IN ('running','returned')", (case_id, row['id'])).fetchone():
                raise BriefConflict('The native model outcome still requires recovery')
            con.execute("UPDATE sourcing_preparations SET status='stale',error='Owner exit proven; unavailable output was not replayed. Original usage remains.',updated_at=? WHERE id=?", (utc_now(), row['id']))
            return {'preparation_id': row['id'], 'status': 'stale', 'replayed': False}
        return self.brief._command(case_id, actor, 'recover_preparation', payload, apply, control=True)

    def project(self, case_id, actor, view=None):
        if not permissions(self.repository, case_id, actor)['can_view']:
            raise PermissionError('Current case view access is required')
        g = SourcingEntry(self.repository).projection(case_id)
        if not g:
            return None
        view = view or self.repository.get_case_view(case_id)
        state = snapshot(self.repository, case_id, actor, model=self.flow.model)
        state['reviewed_candidates_current'] = self.candidate_review_current(view)
        readiness = [evaluate_action(state, actor, action) for action in sorted(SUPPORTED)]
        g.update(readiness=readiness, permissions={k: state[k] for k in ('can_operate', 'can_control', 'can_recover')},
                 controls={'pause': state['can_control'] and not state['stopped'], 'recover_preparation': state['can_control'] and state['can_recover']},
                 research_scope={'confirmed': state['research_scope_confirmed'], 'checkpoint_current': state['index_checkpoint_current']})
        pending = next((p for p in g['preparations'] if p['status'] == 'pending'), None)
        if pending:
            row = self.database.fetch_one('SELECT owner_id FROM sourcing_preparations WHERE id=? AND case_id=?', (pending['id'], case_id))
            try: exited = bool(row and owner_has_exited(self.database.path, row['owner_id']))
            except (OSError, RuntimeError): exited = False
            g['pending_preparation'] = {'id': pending['id'], 'owner_exited': exited,
                                        'can_recover': bool(exited and g['controls']['recover_preparation'])}
        relevant = {'lookup_records', 'explore_records', 'save_candidates'}
        if state['supplier_available']: relevant |= {'qualify_supplier', 'draft_outreach'}
        if state['quotations_available']: relevant |= {'compare_offers', 'check_affordability'}
        next_question = next((q for q in state['questions'] if q['status'] == 'open' and
                              (not q.get('mapped') or set(q.get('blocks', [])) & relevant)), None)
        g['next_question_id'] = next_question['id'] if next_question else None
        if state['stopped']: status, label, detail = 'stopped', 'Stopped', 'Saved work and usage remain available; this case cannot resume.'
        elif state['paused']: status, label, detail = 'paused', 'Paused', 'No further case work will dispatch. In-flight usage remains accounted for.'
        elif not state['inputs_settled']: status, label, detail = 'preparing_context', 'Inputs need attention', 'Settle each selected file or explicitly continue without failed inputs.'
        elif pending: status, label, detail = 'preparing_context', 'Preparation pending', 'An interrupted or uncertain preparation needs native recovery; it is never automatically replayed.'
        elif (view.get('run') or {}).get('status') in {'running', 'queued'}:
            status, label, detail = 'working', 'Checking eligible work', (view.get('run') or {}).get('reason', 'A bounded current-state check is queued.')
        elif next_question:
            status, label, detail = 'waiting_for_answer', 'Waiting for your answer', 'Only the dependent actions wait; other eligible work can continue.'
        elif any(f['role'] == 'supplier_requirement' and f['state'] == 'proposed' for f in g['facts']):
            status, label, detail = 'needs_confirmation', 'Requirements need review', 'Review the exact proposed constraints; confirmed requirements remain authoritative.'
        elif view.get('latest_decision_package') and not view['latest_decision_package']['is_stale']:
            ready = view['latest_decision_package']['status'] == 'ready'
            status, label, detail = ('ready', 'Ready for buyer review', 'Review the deterministic comparison and its limitations.') if ready else ('partial', 'Partial comparison', 'The saved comparison retains its missing evidence and conditions.')
        elif not state['research_scope_confirmed']:
            status, label, detail = 'needs_confirmation', 'Confirm a research scope', 'Choose the exact saved-record scope and finite limits. Purchase budget and date can remain unknown.'
        elif view.get('research'):
            blocked = view['research']['status'] in {'needs_review', 'failed', 'unavailable', 'limit', 'changed'}
            status, label, detail = ('blocked' if blocked else 'partial'), ('Research needs review' if blocked else 'Research saved'), view['research'].get('reason', 'Saved research remains provisional until its complete native review.')
        else: status, label, detail = 'blocked', 'Work needs review', 'No eligible native action is available. Review current inputs and controls.'
        g['progress'] = {'status': status, 'label': label, 'detail': detail}
        return g

    def advance(self, case_id):
        runtime = RuntimeControl(self.database)
        if runtime.control()['state'] != 'accepting':
            return {'status': 'draining'}
        token = new_id('goal_lease'); actor = None
        with self.database.transaction() as con:
            row = con.execute('SELECT * FROM case_runs WHERE case_id=?', (case_id,)).fetchone()
            if not row or row['status'] not in {'queued', 'running'}:
                return {'status': row['status'] if row else 'not_running'}
            if row['lease_until'] and row['lease_until'] > utc_now():
                return {'status': 'already_running'}
            saved = read_json(row['state_json'], {}); intent = saved.get('goal_check')
            if not intent:
                return {'status': 'needs_review', 'reason': 'An explicit goal-first check intent is required.'}
            try:
                if not row['requested_by']:
                    raise PermissionError('A current requesting account is required; historical ownership is not inferred.')
                actor = actor_for(self.repository, case_id, row['requested_by'])
            except (ValueError, PermissionError, KeyError):
                con.execute("UPDATE case_runs SET status='blocked',reason='Current requesting-account permission needs review.' WHERE case_id=?", (case_id,))
                return {'status': 'blocked'}
            goal = workspace(self.database, case_id, con)
            if goal['control_state'] != 'active' or goal['input_state'] != 'ready':
                con.execute("UPDATE case_runs SET status=?,reason=?,lease_token=NULL,lease_until=NULL WHERE case_id=?",
                            ('paused' if goal['control_state'] == 'paused' else 'needs_buyer', 'Case is paused or inputs need settlement.', case_id))
                return {'status': 'paused' if goal['control_state'] == 'paused' else 'needs_buyer'}
            if intent['config_id'] != runtime.config_id(con) or intent['policy_version'] != runtime.control(con)['policy_version']:
                con.execute("UPDATE case_runs SET status='blocked',reason='Operating configuration changed; review and continue explicitly.' WHERE case_id=?", (case_id,))
                return {'status': 'blocked'}
            operation = row['queue_operation_id'] or runtime.acquire(self.repository, kind='case_queue', key=intent['id'], actor=actor, case_id=case_id, queued=True, connection=con)
            con.execute("UPDATE runtime_operations SET state='completed',actual_units='0',finished_at=? WHERE id=? AND state='queued'", (utc_now(), operation))
            con.execute("UPDATE case_runs SET status='running',reason='Checking the next eligible native action.',lease_token=?,lease_until=?,queue_operation_id=?,updated_at=? WHERE case_id=?",
                        (token, (datetime.now(UTC) + timedelta(minutes=5)).isoformat(), operation, utc_now(), case_id))
        status, reason, action = 'needs_buyer', 'Review the next question, scope or confirmed constraints.', None
        try:
            with acting_as(actor):
                view = self.repository.get_case_view(case_id)
                state = snapshot(self.repository, case_id, actor, model=self.flow.model)
                state['reviewed_candidates_current'] = self.candidate_review_current(view)
                research = view.get('research')
                if research and research['status'] == 'paused' and research['state'].get('goal_waiting_question'):
                    if not research_block(self.repository, case_id, actor, research['state']) and research['state']['deadline'] > utc_now():
                        with self.database.transaction() as con:
                            self.brief._authorize(con, case_id, actor)
                            con.execute("UPDATE market_research SET status='queued',reason='The dependent answer is saved; original limits remain.' WHERE case_id=? AND status='paused'", (case_id,))
                        research['status'] = 'queued'
                if research and research['status'] in {'queued', 'running'}:
                    action = 'lookup_records' if (research['state'].get('pending') or {}).get('action') == 'search' else 'explore_records'
                    eligibility = evaluate_action(state, actor, action)
                    if eligibility['eligible']:
                        result = self.flow.research.step(case_id) or {}
                        latest = self.database.fetch_one('SELECT status,reason FROM market_research WHERE case_id=?', (case_id,))
                        status = 'queued' if latest['status'] in {'queued', 'running'} else 'blocked'
                        reason = latest['reason']
                    else: status, reason = 'needs_buyer', eligibility['blockers'][0]['detail']
                elif evaluate_action(state, actor, 'save_candidates')['eligible'] and any(
                        json_digest({k:c[k] for k in ('source_id','name','website','passage')}) not in
                        ((view.get('run') or {}).get('steps') or {}).get('goal_handoffs', {}).get(research['state'].get('review_fingerprint'), [])
                        for c in research['state']['candidates']):
                    action = 'save_candidates'; review = research['state'].get('review_fingerprint')
                    done = read_json(self.database.fetch_one('SELECT steps_json FROM case_runs WHERE case_id=?', (case_id,))['steps_json'], {}).get('goal_handoffs', {}).get(review, [])
                    for candidate in research['state']['candidates']:
                        identity = json_digest({k:candidate[k] for k in ('source_id','name','website','passage')})
                        if identity in done: continue
                        self.flow.research.save_candidate(case_id, expected_review_fingerprint=review,
                            **{k:candidate[k] for k in ('source_id','name','website','passage')})
                        done.append(identity)
                    with self.database.transaction() as con:
                        row = con.execute('SELECT steps_json FROM case_runs WHERE case_id=? AND lease_token=?', (case_id, token)).fetchone()
                        if row:
                            steps = read_json(row['steps_json'], {}); steps['goal_handoffs'] = {review: done}
                            con.execute('UPDATE case_runs SET steps_json=? WHERE case_id=? AND lease_token=?', (json_text(steps), case_id, token))
                    status, reason = 'queued', 'Current reviewed candidates are saved; qualification remains separate.'
                elif evaluate_action(state, actor, 'qualify_supplier')['eligible'] and any(not s.get('qualification_checked_at') or s['qualification_is_stale'] for s in view['suppliers']):
                    action = 'qualify_supplier'; self.flow.qualify_case(case_id)
                    status, reason = 'queued', 'Current deterministic supplier checks are saved.'
                elif evaluate_action(state, actor, 'compare_offers')['eligible'] and (not view['latest_decision_package'] or view['latest_decision_package']['is_stale']):
                    action = 'compare_offers'; self.flow.compare_case(case_id)
                    status, reason = 'queued', 'Current deterministic comparison is saved for buyer review.'
                elif evaluate_action(state, actor, 'draft_outreach')['eligible']:
                    supplier = next((s for s in view['suppliers'] if not self.database.fetch_one('SELECT id FROM generation_drafts WHERE case_id=? AND request_key=?', (case_id, 'goal-rfq:' + s['id'] + ':' + view['context_fingerprint']))), None)
                    if supplier:
                        action = 'draft_outreach'
                        draft = self.flow.generate_draft(case_id, {'surface': 'rfq', 'supplier_id': supplier['id'], 'input_text': '', 'request_key': 'goal-rfq:' + supplier['id'] + ':' + view['context_fingerprint']})
                        status, reason = ('queued', 'An unsent outreach draft is saved.') if draft['status'] == 'proposed' else ('blocked', 'The outreach draft needs review; no automatic retry was issued.')
        except (ValueError, PermissionError, KeyError) as exc:
            status, reason = 'blocked', str(exc)[:500]
        finally:
            with self.database.transaction() as con:
                row = con.execute('SELECT * FROM case_runs WHERE case_id=? AND lease_token=?', (case_id, token)).fetchone()
                if row:
                    goal = workspace(self.database, case_id, con)
                    saved = read_json(row['state_json'], {})
                    pending = saved.pop('goal_pending', None)
                    if pending:
                        saved['goal_check'] = pending
                        status, reason = 'queued', 'Changed case inputs have a committed current-state check.'
                    elif status == 'queued':
                        saved['goal_check'] = {**saved['goal_check'], 'id': new_id('goal_check')}
                    current_case = con.execute('SELECT status FROM cases WHERE id=?', (case_id,)).fetchone()[0]
                    if current_case == 'stopped': status, reason = 'stopped', 'The buyer stopped the case.'
                    elif goal['control_state'] == 'paused': status, reason = 'paused', 'The sourcing case is paused.'
                    elif goal['input_state'] != 'ready': status, reason = 'needs_buyer', 'Selected inputs need settlement.'
                    con.execute('UPDATE case_runs SET status=?,reason=?,state_json=?,requested_by=?,queue_operation_id=NULL,lease_token=NULL,lease_until=NULL,updated_at=? WHERE case_id=? AND lease_token=?',
                                (status, reason, json_text(saved), pending['actor'] if pending else row['requested_by'], utc_now(), case_id, token))
                    if action and current_case != 'stopped':
                        stage = {'lookup_records': 'research', 'explore_records': 'research', 'save_candidates': 'research', 'qualify_supplier': 'qualification', 'compare_offers': 'comparison', 'draft_outreach': 'outreach'}[action]
                        con.execute('UPDATE cases SET phase=?,updated_at=? WHERE id=?', (stage, utc_now(), case_id))
                    self.repository._audit(con, case_id, actor, 'goal_state_checked', {'action': action, 'status': status})
        return {'status': status, 'reason': reason, 'action': action}
