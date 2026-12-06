"""Action admission over native case runs and tools, without a second executor."""
from datetime import UTC, datetime, timedelta

from saqr.contracts.goal_first import GoalControl, PreparationRecovery, ResearchScope
from saqr.controls.access import AccessService
from saqr.controls.mandate import validate_action
from saqr.controls.operations import ACTOR, AdmissionDenied, RuntimeControl, actor_for, acting_as
from saqr.model_service.lifecycle import owner_has_exited
from saqr.model_service.readiness import assistance_status
from saqr.storage.database import json_digest, json_text, read_json, utc_now
from saqr.storage.goal_first import SourcingEntry
from saqr.storage.repository import new_id
from saqr.storage.working_brief import purchase_budget_aed, BriefConflict, WorkingBrief, workspace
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
    if 'entry_intent' not in saved:
        entry = con.execute("SELECT detail_json FROM audit_log WHERE case_id=? AND event_type='sourcing_goal_saved' ORDER BY rowid LIMIT 1", (case_id,)).fetchone()
        saved['entry_intent'] = read_json(entry['detail_json'], {}).get('entry_intent', 'legacy_unassigned') if entry else 'legacy_unassigned'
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


def snapshot(repository, case_id, actor, *, model=None, research_state=None, view=None):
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
    quotations_available = bool(repository.latest_quotations(case_id))
    package = (view or repository.get_case_view(case_id))['latest_decision_package'] if quotations_available else None
    affordability_evidence = bool(package and not package['is_stale'] and any(
        row.get('purchase_budget', {}).get('status') in {'within_budget', 'over_budget'}
        for row in package['comparison']
    ))
    return dict(**rights, stopped=case['status'] == 'stopped', paused=brief['control_state'] == 'paused',
        inputs_settled=brief['input_state'] == 'ready', questions=questions,
        accessible_attachment=bool(db.fetch_one("SELECT id FROM documents WHERE case_id=? AND extraction_status='extracted'", (case_id,))),
        ai_assistance=assistance_status(repository, model, case_id, actor=actor, task='intake') if model else None,
        draft_assistance=assistance_status(repository, model, case_id, actor=actor, task='rfq') if model else None,
        clarification_assistance=assistance_status(repository, model, case_id, actor=actor, task='clarification') if model else None,
        useful_query=bool(research.get('goal') and len(research['goal']) >= 10),
        research_scope_confirmed=scope_current, index_checkpoint_current=bool(receipt),
        research_window_open=bool(research and research.get('deadline', '') > utc_now()
                                  and research.get('remaining_seconds', 0) > 0
                                  and totals['requests'] < research['limits']['max_requests']),
        source_policy_current=bool(research.get('source_policy', {}).get('version') == POLICY_VERSION),
        research_accounting_ready=budget['accounting_status']=='supported' and not (budget['legacy_usage_unknown'] or any(r['status'] in {'uncertain', 'overrun'} for r in budget['reservations'])),
        confirmed_requirements_current=bool(requirements and brief['confirmed_requirement_version'] == case['active_requirement_version']),
        supplier_available=bool(repository.suppliers(case_id)), quotations_available=quotations_available,
        draft_authority=validate_action(action_type='draft_rfq', mandate=case['mandate']).allowed,
        clarification_authority=validate_action(action_type='clarify_terms', mandate=case['mandate']).allowed,
        compare_authority=bool(case['completion'] and validate_action(action_type='compare_offers', mandate=case['mandate']).allowed),
        confirmed_date=any(f['state'] == 'confirmed' and f['key'] in {'date', 'event_date', 'delivery_date', 'required_timing'} for f in facts),
        purchase_budget_known=purchase_budget_aed(repository, case_id) is not None,
        availability_evidence=False, affordability_evidence=affordability_evidence,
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
            run_id = None
            if body['execution'] == 'delegated':
                from saqr.workflows.coordination import guard
                _, parent = guard(self.repository, con, case_id)
                if parent['actor'] != actor:
                    raise PermissionError('The delegation owner must bind this Research scope')
                run_id = parent['run_id']
            return self.flow.research.start(case_id, {'goal': body['goal'], 'location': body['location'],
                'source_mode': body['source_mode'], 'automatic_public': False, 'mode': 'suppliers',
                'contract_version': 'request-candidate-v1', 'depth': 'quick', 'request_key': body['request_key'],
                'max_requests': body['max_requests'], 'minutes': body['minutes']}, principal_id=actor, _connection=con,
                _delegation_run_id=run_id)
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
            if con.execute("SELECT 1 FROM sqlite_master WHERE name='sourcing_preparation_batches'").fetchone():
                if con.execute("SELECT m.id FROM model_calls m JOIN sourcing_preparation_batches b ON b.id=m.operation_key WHERE b.preparation_id=? AND m.status IN ('running','returned')", (row['id'],)).fetchone():
                    raise BriefConflict('A packet model outcome still requires native recovery')
                con.execute("UPDATE sourcing_preparation_batches SET status='failed',error='Owner exit proven; packet was not replayed',updated_at=? WHERE preparation_id=? AND status IN ('planned','running')", (utc_now(), row['id']))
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
        state = snapshot(self.repository, case_id, actor, model=self.flow.model, view=view)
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
                                        'can_recover': bool(exited and g['controls']['recover_preparation']),
                                        'active_here': bool(not exited and row and row['owner_id'] == self.flow.model.execution_owner_id),
                                        'packet_count': (pending.get('result') or {}).get('packet_count'),
                                        'accepted_packets': (pending.get('result') or {}).get('accepted_packets', 0)}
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
            ready = view['latest_decision_package']['status'] == 'decision_ready'
            status, label, detail = ('ready', 'Ready for buyer review', 'Review the deterministic comparison and its limitations.') if ready else ('partial', 'Partial comparison', 'The saved comparison retains its missing evidence and conditions.')
        elif not state['research_scope_confirmed']:
            status, label, detail = 'needs_confirmation', 'Confirm a research scope', 'Choose the exact saved-record scope and finite limits. Purchase budget and date can remain unknown.'
        elif view.get('research'):
            blocked = view['research']['status'] in {'needs_review', 'failed', 'unavailable', 'limit', 'changed'}
            status, label, detail = ('blocked' if blocked else 'partial'), ('Research needs review' if blocked else 'Research saved'), view['research'].get('reason', 'Saved research remains provisional until its complete native review.')
        else: status, label, detail = 'blocked', 'Work needs review', 'No eligible native action is available. Review current inputs and controls.'
        g['progress'] = {'status': status, 'label': label, 'detail': detail}
        return g

    def _goal_options(self, case_id, actor, parent):
        view = self.repository.get_case_view(case_id)
        current = snapshot(self.repository, case_id, actor, model=self.flow.model, view=view)
        current['reviewed_candidates_current'] = self.candidate_review_current(view)
        if parent['work_items_used'] >= parent['max_work_items']:
            return current, []
        research = view.get('research')
        options = []
        def add(action, arguments):
            if action in parent['actions'] and evaluate_action(current, actor, action)['eligible']:
                options.append({'action': action, 'arguments': arguments,
                                'versions': current['basis_versions'], 'context_fingerprint': view['context_fingerprint']})
        if research and current['reviewed_candidates_current']:
            review = research['state']['review_fingerprint']
            done = ((view.get('run') or {}).get('steps') or {}).get('goal_handoffs', {}).get(review, [])
            for candidate in research['state']['candidates']:
                exact = {k: candidate[k] for k in ('source_id', 'name', 'website', 'passage')}
                if json_digest(exact) not in done:
                    add('save_candidates', {'review_fingerprint': review, 'candidate': exact})
        if any(not s.get('qualification_checked_at') or s['qualification_is_stale'] for s in view['suppliers']):
            add('qualify_supplier', {})
        if not view['latest_decision_package'] or view['latest_decision_package']['is_stale']:
            add('compare_offers', {})
        for supplier in view['suppliers']:
            for action, surface in [('draft_outreach', 'rfq'), ('draft_clarification', 'clarification')]:
                if action == 'draft_clarification' and not any(q['supplier_id'] == supplier['id'] and q['status'] == 'open' for q in view['questions']):
                    continue
                key = 'goal-' + surface + ':' + supplier['id'] + ':' + view['context_fingerprint']
                if not self.database.fetch_one('SELECT id FROM generation_drafts WHERE case_id=? AND request_key=?', (case_id, key)):
                    add(action, {'surface': surface, 'supplier_id': supplier['id'], 'request_key': key})
        return current, options

    def _lead_packet(self, case_id, actor):
        from saqr.workflows.coordination import guard
        from saqr.workflows.lead_decision import packet
        with self.database.read_snapshot() as con:
            _, parent = guard(self.repository, con, case_id)
            if actor != parent['actor']:
                raise PermissionError('The current check does not belong to the delegation owner')
            current, options = self._goal_options(case_id, actor, parent)
            return packet(self.repository, case_id, parent, current, options, model_binding=self.flow.model.binding_id)

    def _execute_goal_option(self, case_id, option, *, execution_guard, deadline):
        action, args = option['action'], option['arguments']
        if self.repository.context_fingerprint(case_id) != option['context_fingerprint']:
            raise BriefConflict('Native action inputs changed after selection')
        if action == 'qualify_supplier':
            self.flow.qualify_case(case_id, _guard=execution_guard)
            return {'status': 'completed', 'reason': 'Current deterministic supplier checks are saved.'}
        if action == 'compare_offers':
            result = self.flow.compare_case(case_id, _guard=execution_guard)
            return {'status': 'completed' if result['status'] == 'decision_ready' else 'partial',
                    'reason': 'The deterministic comparison is saved with its native conditions.',
                    'native_status': result['status']}
        if action in {'draft_outreach', 'draft_clarification'}:
            result = self.flow.generate_draft(case_id, {**args, 'input_text': ''}, _guard=execution_guard, _deadline=deadline)
            return {'status': 'completed' if result['status'] == 'proposed' else 'blocked',
                    'reason': 'An unsent draft is saved for buyer review.' if result['status'] == 'proposed' else 'The unsent draft needs review.',
                    'draft_id': result['id']}
        if action == 'save_candidates':
            view = self.repository.get_case_view(case_id)
            research = view['research']
            review = args['review_fingerprint']
            if not self.candidate_review_current(view) or research['state']['review_fingerprint'] != review:
                raise ValueError('Complete current native candidate review is required')
            done = ((view.get('run') or {}).get('steps') or {}).get('goal_handoffs', {}).get(review, [])
            for candidate in [args['candidate']]:
                if not any(all(candidate[k] == c[k] for k in candidate) for c in research['state']['candidates']):
                    raise ValueError('The exact reviewed candidate is unavailable')
                digest = json_digest({k: candidate[k] for k in ('source_id', 'name', 'website', 'passage')})
                if digest in done:
                    continue
                self.flow.research.save_candidate(case_id, expected_review_fingerprint=review,
                    _guard=execution_guard,
                    **{k: candidate[k] for k in ('source_id', 'name', 'website', 'passage')})
                done.append(digest)
                with self.database.transaction() as con:
                    row = con.execute('SELECT steps_json FROM case_runs WHERE case_id=?', (case_id,)).fetchone()
                    steps = read_json(row['steps_json'], {})
                    steps.setdefault('goal_handoffs', {})[review] = done
                    con.execute('UPDATE case_runs SET steps_json=? WHERE case_id=?', (json_text(steps), case_id))
            return {'status': 'completed', 'reason': 'Reviewed candidates are saved; qualification remains separate.'}
        raise ValueError('Unsupported native delegated action')

    def _delegated_step(self, case_id, actor):
        from saqr.workflows.coordination import guard, admit_work, finish_work, _save
        from saqr.workflows.lead_decision import decide
        from saqr.controls.provider_data import source_digest
        with self.database.read_snapshot() as con:
            _, parent = guard(self.repository, con, case_id)
            if parent['work_items_used'] >= parent['max_work_items']:
                return 'needs_buyer', 'The original delegated work-item ceiling is reached. Saved work and usage remain.', None
        prepared = self._lead_packet(case_id, actor)
        with self.database.read_snapshot() as con:
            _, parent = guard(self.repository, con, case_id)
            continuation = parent.get('continuation') or {}
            eligible = [option for option in prepared['bound'].values() if option['action'] in continuation.get('actions', [])]
            continues = bool(eligible and continuation.get('source_digest') == source_digest(self.repository, case_id)
                             and continuation.get('model_binding') == self.flow.model.binding_id)
        if continues:
            option = min(eligible, key=lambda item: continuation['actions'].index(item['action']))
            work_key = 'continuation:' + json_digest([parent['run_id'], prepared['basis'], option])
            decision = None
        else:
            decision = decide(self.flow, case_id, prepared, current_packet=lambda: self._lead_packet(case_id, actor))
            if decision['status'] != 'reviewed':
                return 'blocked', 'The Lead decision needs review; it was not retried.', None
            content = decision['content']
            if content['kind'] != 'execute':
                return 'needs_buyer', content['buyer_question'] or content['reason'], None
            option = prepared['bound'][content['option_id']]
            work_key = decision['key']
        from saqr.workflows.coordination_acc import intervene
        intervention = intervene(self, case_id, actor, option,
                                 decision_action_id=decision.get('action_id') if decision else None)
        if intervention['option'] is None:
            return 'needs_buyer', intervention['reason'], None
        option = intervention['option']
        if intervention.get('revised'):
            prepared = self._lead_packet(case_id, actor)
            work_key = 'deterministic-revision:' + json_digest([parent['run_id'], prepared['basis'], option])
            if decision:
                with self.database.transaction() as con:
                    con.execute("UPDATE actions SET status='stale' WHERE id=? AND status='proposed'", (decision['action_id'],))
        with self.database.transaction() as con:
            _, parent = guard(self.repository, con, case_id)
            if self._lead_packet(case_id, actor)['basis'] != prepared['basis']:
                raise BriefConflict('Native decision options changed before action admission')
            action_id = admit_work(self.repository, con, case_id, parent['run_id'], option['action'], option['arguments'], key=work_key)
            prior = con.execute('SELECT status,output_json FROM actions WHERE id=?', (action_id,)).fetchone()
            if prior['status'] not in {'admitted'}:
                outcome = read_json(prior['output_json'], {})
                return 'needs_buyer', outcome.get('reason', 'Review the saved work item.'), option['action']
            con.execute("UPDATE actions SET status='running' WHERE id=?", (action_id,))
            if decision and not intervention.get('revised'):
                con.execute("UPDATE actions SET status='action_admitted' WHERE id=? AND status='proposed'", (decision['action_id'],))
        run_id, deadline = parent['run_id'], parent['deadline']
        def execution_guard(con):
            guard(self.repository, con, case_id, run_id=run_id)
            brief = workspace(self.database, case_id, con)
            versions = option['versions']
            if (brief['control_version'] != versions['control'] or brief['input_version'] != versions['inputs']
                    or brief['draft_version'] != versions['draft']):
                raise BriefConflict('Delegated inputs or controls changed; late work is withheld')
            row = con.execute('SELECT status FROM actions WHERE id=? AND case_id=?', (action_id, case_id)).fetchone()
            if not row or row['status'] != 'running':
                raise BriefConflict('The admitted work item changed; no second execution is allowed')
        try:
            outcome = self._execute_goal_option(case_id, option, execution_guard=execution_guard, deadline=deadline)
        except Exception:
            with self.database.transaction() as con:
                finish_work(self.repository, con, case_id, action_id,
                            {'status': 'blocked', 'reason': 'Native work needs review; no automatic retry ran.'})
                if decision:
                    con.execute("UPDATE actions SET status='held',completed_at=? WHERE id=? AND status='action_admitted'",
                                (utc_now(), decision['action_id']))
            raise
        with self.database.transaction() as con:
            finish_work(self.repository, con, case_id, action_id, outcome)
            if decision and not intervention.get('revised'):
                con.execute("UPDATE actions SET status='completed',completed_at=? WHERE id=? AND status='action_admitted'",
                            (utc_now(), decision['action_id']))
            from saqr.workflows.coordination import state as run_state
            _, saved, parent = run_state(con, case_id)
            successors = {'save_candidates': ['save_candidates', 'qualify_supplier'], 'qualify_supplier': ['compare_offers'],
                          'draft_outreach': ['draft_outreach'], 'draft_clarification': ['draft_clarification']}
            parent['continuation'] = {'actions': successors.get(option['action'], []) if outcome['status'] == 'completed' else [],
                                      'source_digest': source_digest(self.repository, case_id), 'model_binding': self.flow.model.binding_id}
            _save(con, case_id, saved)
        return ('queued' if outcome['status'] in {'completed', 'partial'} else 'blocked'), outcome['reason'], option['action']

    def _goal_step(self, case_id, actor, saved):
        view = self.repository.get_case_view(case_id)
        current = snapshot(self.repository, case_id, actor, model=self.flow.model)
        current['reviewed_candidates_current'] = self.candidate_review_current(view)
        research = view.get('research')
        if research and research['status'] == 'paused' and research['state'].get('goal_waiting_question'):
            if not research_block(self.repository, case_id, actor, research['state']) and research['state']['deadline'] > utc_now():
                with self.database.transaction() as con:
                    self.brief._authorize(con, case_id, actor)
                    con.execute("UPDATE market_research SET status='queued',reason='The dependent answer is saved; original limits remain.' WHERE case_id=? AND status='paused'", (case_id,))
                research['status'] = 'queued'
        if research and research['status'] in {'queued', 'running'}:
            action = 'lookup_records' if (research['state'].get('pending') or {}).get('action') == 'search' else 'explore_records'
            eligibility = evaluate_action(current, actor, action)
            if eligibility['eligible']:
                self.flow.research.drive(case_id)
                latest = self.database.fetch_one('SELECT status,reason FROM market_research WHERE case_id=?', (case_id,))
                status = 'queued' if latest['status'] in {'queued', 'running', 'ready_for_qualification', 'answer_ready', 'diminishing_returns', 'no_candidates', 'internal_only'} else 'blocked'
                reason = latest['reason']
            else:
                status, reason = 'needs_buyer', eligibility['blockers'][0]['detail']
        elif saved.get('coordination') and saved.get('entry_intent') == 'delegate_case':
            status, reason, action = self._delegated_step(case_id, actor)
        else:
            status, reason, action = 'needs_buyer', 'Use a specialist directly or review a bounded case delegation.', None
        stage = {'lookup_records': 'research', 'explore_records': 'research', 'save_candidates': 'research',
                 'qualify_supplier': 'qualification', 'compare_offers': 'comparison',
                 'draft_outreach': 'outreach', 'draft_clarification': 'outreach'}.get(action, 'brief')
        return {'kind': 'progress', 'status': status, 'reason': reason, 'action': action, 'stage': stage}

    def _goal_policy(self, case_id, actor, saved):
        result = yield {'kind': 'work', 'action': 'goal_step', 'args': (actor, saved), 'kwargs': {}}
        return result

    def _execute_work(self, case_id, actor, selection):
        RuntimeControl(self.database).require_accepting()
        actor_for(self.repository, case_id, actor)
        if self.repository.require_case(case_id)['status'] == 'stopped':
            raise ValueError('The buyer stopped this case')
        action, args, kwargs = selection['action'], selection['args'], selection['kwargs']
        handlers = {'research_start': self.flow.research.start, 'research_drive': self.flow.research.drive,
                    'save_candidate': self.flow.research.save_candidate, 'qualify': self.flow.qualify_case,
                    'compare': self.flow.compare_case, 'queue_message': self.flow.queue_message,
                    'goal_step': self._goal_step}
        if action == 'deliver_pending':
            from saqr.workflows.outbox import deliver_pending
            return deliver_pending(self.repository, self.flow.mailbox)
        if action not in handlers:
            raise ValueError('Unknown native case work')
        return handlers[action](case_id, *args, **kwargs)

    def _publish(self, case_id, token, actor, result, *, goal_mode, terminal):
        from saqr.controls.operations import timestamp
        with self.database.transaction() as con:
            row = con.execute('SELECT * FROM case_runs WHERE case_id=? AND lease_token=?', (case_id, token)).fetchone()
            if not row:
                return {'status': 'not_running', 'reason': 'The current case executor changed.'}
            saved = read_json(row['state_json'], {})
            if not goal_mode:
                # The fixed policy only owns its old wait map, never coordination.
                selected = result.get('state', {})
                if 'waiting' in selected: saved['waiting'] = selected['waiting']
            status, reason = result['status'], result.get('reason', 'Review the saved case.')
            stage = result.get('stage', row['stage'])
            steps = result.get('steps', read_json(row['steps_json'], {}))
            due = result.get('due')
            pending = saved.pop('goal_pending', None) if terminal and goal_mode else None
            if pending:
                saved['goal_check'] = pending
                status, reason = 'queued', 'Changed case inputs have a committed current-state check.'
            elif terminal and goal_mode and status == 'queued':
                saved['goal_check'] = {**saved['goal_check'], 'id': new_id('goal_check')}
            current_case = con.execute('SELECT status FROM cases WHERE id=?', (case_id,)).fetchone()[0]
            goal = workspace(self.database, case_id, con) if goal_mode else None
            if current_case == 'stopped': status, reason = 'stopped', 'The buyer stopped this case.'
            elif goal and goal['control_state'] == 'paused': status, reason = 'paused', 'The sourcing case is paused.'
            elif goal and goal['input_state'] != 'ready': status, reason = 'needs_buyer', 'Selected inputs need settlement.'
            keep_lease = not terminal and status == 'running'
            con.execute("""UPDATE case_runs SET stage=?,status=?,reason=?,state_json=?,steps_json=?,next_due_at=?,
                lease_token=?,lease_until=?,requested_by=?,queue_operation_id=?,updated_at=? WHERE case_id=? AND lease_token=?""",
                (stage, status, reason, json_text(saved), json_text(steps), due,
                 token if keep_lease else None, (datetime.now(UTC) + timedelta(minutes=5)).isoformat() if keep_lease else None,
                 pending['actor'] if pending else row['requested_by'], None if terminal else row['queue_operation_id'], utc_now(), case_id, token))
            if result.get('handoff_from') and current_case != 'stopped':
                version = con.execute('SELECT active_requirement_version FROM cases WHERE id=?', (case_id,)).fetchone()[0]
                source = result['handoff_from']
                self.repository.record_agent_entry(con, case_id, stage, 'workflow_handoff', source_agent=source,
                    reference=f'pipeline:{source}:{stage}:v{version}', requirement_version=version)
            if not goal_mode and current_case != 'stopped':
                case_status = {'running': 'active', 'queued': 'active', 'waiting': 'waiting', 'blocked': 'needs_buyer',
                               'needs_buyer': 'needs_buyer', 'complete': 'decision_ready', 'paused': 'needs_buyer'}[status]
                con.execute("UPDATE cases SET status=?,phase=?,updated_at=? WHERE id=? AND status!='stopped'",
                            (case_status, 'discovery' if stage == 'research' else stage, utc_now(), case_id))
            elif goal_mode and result.get('action') and current_case != 'stopped':
                con.execute('UPDATE cases SET phase=?,updated_at=? WHERE id=?', (stage, utc_now(), case_id))
            if status == 'waiting':
                con.execute("INSERT INTO operation_spans(id,case_id,operation_key,stage,started_at) VALUES (?,?,?,'external_wait',?)",
                            (new_id('span'), case_id, token, timestamp()))
            self.repository._audit(con, case_id, actor if goal_mode else 'workflow',
                'goal_state_checked' if goal_mode else 'case_progress',
                {'action': result.get('action'), 'stage': stage, 'status': status, 'reason': reason})
            return {'status': status, 'stage': stage, 'reason': reason, **({'action': result.get('action')} if goal_mode else {})}

    def advance(self, case_id):
        """The one case executor: shared admission, ownership, dispatch and publication."""
        from saqr.controls.operations import timestamp, end_span
        from saqr.workflows.fixed_policy import fixed_policy
        runtime = RuntimeControl(self.database)
        if runtime.control()['state'] != 'accepting':
            return {'status': 'draining'}
        token, now = new_id('case_lease'), datetime.now(UTC)
        with self.database.transaction() as con:
            runtime.require_accepting(con)
            row = con.execute('SELECT * FROM case_runs WHERE case_id=?', (case_id,)).fetchone()
            if not row:
                return {'status': 'not_running'}
            case = self.repository.require_case(case_id)
            if case['status'] == 'stopped' or row['status'] == 'stopped':
                return {'status': 'not_running'}
            if row['lease_until'] and row['lease_until'] > now.isoformat():
                return {'status': 'already_running'}
            if row['status'] not in {'queued', 'running', 'waiting'}:
                return {'status': row['status']}
            if row['status'] == 'waiting' and row['next_due_at'] and row['next_due_at'] > now.isoformat():
                return {'status': 'waiting'}
            saved = read_json(row['state_json'], {})
            if row['status'] == 'running':
                try: exited = owner_has_exited(self.database.path, saved.get('executor_owner_id'))
                except (OSError, RuntimeError): exited = False
                if not exited:
                    return {'status': 'needs_review', 'reason': 'The exact expired executor needs proven owner exit before recovery.'}
            try:
                if not row['requested_by'] and case['data_label'] != 'development_fixture':
                    raise PermissionError('Historical requesting-account ownership is unknown')
                actor = actor_for(self.repository, case_id, row['requested_by'])
            except (ValueError, PermissionError, KeyError):
                return {'status': 'needs_review', 'reason': 'The requesting account or current case permission needs review.'}
            try:
                runtime.require_case_available(con, case_id)
            except AdmissionDenied:
                reason = 'This case has uncertain work; review the retained operation before automated work continues.'
                con.execute("UPDATE case_runs SET status='blocked',reason=?,updated_at=? WHERE case_id=?",
                            (reason, utc_now(), case_id))
                return {'status': 'blocked', 'stage': row['stage'], 'reason': reason}
            goal = workspace(self.database, case_id, con)
            intent = saved.get('goal_check')
            if goal:
                if not intent:
                    return {'status': 'needs_review', 'reason': 'An explicit goal-first check intent is required.'}
                if goal['control_state'] != 'active' or goal['input_state'] != 'ready':
                    status = 'paused' if goal['control_state'] == 'paused' else 'needs_buyer'
                    con.execute('UPDATE case_runs SET status=?,reason=? WHERE case_id=?', (status, 'Case is paused or inputs need settlement.', case_id))
                    return {'status': status}
                if intent['config_id'] != runtime.config_id(con) or intent['policy_version'] != runtime.control(con)['policy_version']:
                    con.execute("UPDATE case_runs SET status='blocked',reason='Operating configuration changed; review and continue explicitly.' WHERE case_id=?", (case_id,))
                    return {'status': 'blocked'}
            operation = row['queue_operation_id']
            if goal and not operation:
                operation = runtime.acquire(self.repository, kind='case_queue', key=intent['id'], actor=actor, case_id=case_id, queued=True, connection=con)
            if operation:
                con.execute("UPDATE runtime_operations SET state='completed',actual_units='0',finished_at=? WHERE id=? AND state='queued'", (utc_now(), operation))
                con.execute("UPDATE operation_spans SET finished_at=?,outcome='completed' WHERE operation_key=? AND stage='queue' AND finished_at IS NULL", (timestamp(), operation))
            con.execute("UPDATE operation_spans SET finished_at=?,outcome='completed' WHERE case_id=? AND stage='external_wait' AND finished_at IS NULL", (timestamp(), case_id))
            saved['executor_owner_id'] = self.flow.model.execution_owner_id
            con.execute("UPDATE case_runs SET status='running',state_json=?,lease_token=?,lease_until=?,updated_at=? WHERE case_id=?",
                        (json_text(saved), token, (now + timedelta(minutes=5)).isoformat(), utc_now(), case_id))
            span = new_id('span')
            con.execute("INSERT INTO operation_spans(id,case_id,operation_key,stage,started_at) VALUES (?,?,?,'workflow',?)", (span, case_id, token, timestamp()))
            steps = read_json(row['steps_json'], {})
        result = {'status': 'blocked', 'stage': row['stage'], 'reason': 'Native work needs review.'}
        try:
            with acting_as(actor):
                policy = self._goal_policy(case_id, actor, saved) if goal else fixed_policy(self.flow, case_id, saved, steps, now)
                try:
                    selection = next(policy)
                    while True:
                        if selection['kind'] == 'progress':
                            self._publish(case_id, token, actor, selection, goal_mode=bool(goal), terminal=False)
                            selection = policy.send(None)
                            continue
                        try:
                            outcome = self._execute_work(case_id, actor, selection)
                        except Exception as exc:
                            selection = policy.throw(exc)
                        else:
                            selection = policy.send(outcome)
                except StopIteration as completed:
                    result = completed.value or result
        except (ValueError, PermissionError, KeyError) as exc:
            result = {'status': 'blocked', 'stage': row['stage'], 'reason': str(exc)[:500]}
        except Exception as exc:
            result = {'status': 'blocked', 'stage': row['stage'], 'reason': f'Native execution needs review ({type(exc).__name__}); no automatic retry ran.'}
        finally:
            result = self._publish(case_id, token, actor, result, goal_mode=bool(goal), terminal=True)
            end_span(self.repository, span, 'failed' if result['status'] == 'blocked' else 'completed')
        return result
