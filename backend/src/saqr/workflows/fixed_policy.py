"""Legacy fixed policy selects native steps; GoalRunner owns all execution and leases.

This policy preserves queued/waiting case behavior and bounded sandbox follow-ups.
It has no queue writer, lease acquisition, model transport or execution loop.
"""
from datetime import UTC, datetime, timedelta
from saqr.agents.outreach_negotiation import draft_clarification, draft_rfq
from saqr.controls.mandate import validate_action
from saqr.integrations.search.replay import DisabledSearchAdapter
from saqr.workflows.market_research import research_view


def fixed_policy(flow, case_id, state, steps, now):
    def checkpoint(stage, status, reason, due=None, *, handoff_from=None):
        steps[stage] = {'status': status, 'detail': reason}
        return {'kind': 'progress', 'stage': stage, 'status': status, 'reason': reason,
                'due': due, 'handoff_from': handoff_from, 'steps': steps, 'state': state}

    def work(action, *args, **kwargs):
        return {'kind': 'work', 'action': action, 'args': args, 'kwargs': kwargs}

    try:
        view = flow.repository.get_case_view(case_id)
        if view['status'] == 'stopped':
            return {'status': 'stopped'}
        requirements = view['requirements']['requirements']
        questions = [q for q in view['questions'] if q['status'] == 'open' and (not q['supplier_id'])]
        if questions or not requirements:
            return checkpoint('brief', 'needs_buyer', 'Review the structured brief and answer its material questions before supplier action.')
        yield checkpoint('brief', 'running', 'Current buyer requirements are available.')
        steps['brief']['status'] = 'complete'
        if not isinstance(flow.search, DisabledSearchAdapter):
            investigation = research_view(flow.repository, case_id)
            if not investigation or investigation['is_stale']:
                investigation = (yield work('research_start', {'goal': view['description'], 'location': view['jurisdiction'], 'depth': 'standard', 'request_key': f"flow-research-v{view['active_requirement_version']}", 'max_requests': investigation['state']['limits']['max_requests'] if investigation else 12, 'minutes': 5}))
            if investigation['status'] in {'queued', 'running'}:
                yield work('research_drive')
                return checkpoint('research', 'waiting', 'Supplier investigation continues in its saved workspace.', (datetime.now(UTC) + timedelta(seconds=1)).isoformat(), handoff_from='brief')
            if investigation['status'] != 'ready_for_qualification':
                return checkpoint('research', 'needs_buyer', investigation.get('reason', 'Review incomplete supplier research.'), handoff_from='brief')
            for candidate in investigation['state']['candidates']:
                yield work('save_candidate', expected_review_fingerprint=investigation['state'].get('review_fingerprint'), **{key: candidate[key] for key in ('source_id', 'name', 'website', 'passage')})
            view = flow.repository.get_case_view(case_id)
            steps['research'] = {'status': 'complete', 'detail': 'The saved investigation established source-linked candidates and documented coverage and open questions. Qualification remains separate.'}
        else:
            investigation = research_view(flow.repository, case_id)
            if not investigation or investigation['is_stale']:
                investigation = (yield work('research_start', {'goal': view['description'], 'location': view['jurisdiction'], 'depth': 'standard', 'request_key': f"flow-records-v{view['active_requirement_version']}", 'max_requests': investigation['state']['limits']['max_requests'] if investigation else 12, 'minutes': 5}))
            if not view['suppliers']:
                return checkpoint('research', 'blocked', 'Live search is not connected. Add permitted supplier candidates and their sources, or connect research, to continue.', handoff_from='brief')
            steps['research'] = {'status': 'complete', 'detail': 'Internal record review only. Continuing with supplied candidates; external research, wider market coverage and current suitability remain unconfirmed.'}
        yield checkpoint('qualification', 'running', 'Checking mandatory requirements against current supplier evidence.', handoff_from='research')
        yield work('qualify')
        steps['qualification'] = {'status': 'complete', 'detail': 'Mandatory gates evaluated. Unsupported terms remain unknown.'}
        comparison_authority = validate_action(action_type='compare_offers', mandate=view['mandate'])
        if not comparison_authority.allowed:
            return checkpoint('comparison', 'needs_buyer', comparison_authority.reason, handoff_from='qualification')
        outcome = (yield work('compare'))
        steps['comparison'] = {'status': 'complete' if outcome['status'] == 'decision_ready' else 'incomplete', 'detail': outcome['recommendation']['reason']}
        yield checkpoint('outreach', 'running', 'Preparing the next permitted supplier action.', handoff_from='qualification')
        waits = state.setdefault('waiting', {})
        due_dates = []
        exceptions = []
        for supplier in view['suppliers']:
            if flow.repository.context_fingerprint(case_id) != outcome['context_fingerprint']:
                return checkpoint('qualification', 'queued', 'Case inputs changed during this run. Rechecking the current versions.', handoff_from='outreach')
            row = next((r for r in outcome['comparison'] if r['supplier_id'] == supplier['id']))
            unreviewed = flow.repository.database.fetch_one("SELECT id FROM messages WHERE case_id=? AND supplier_id=? AND direction='inbound' AND status='needs_review' LIMIT 1", (case_id, supplier['id']))
            if unreviewed:
                exceptions.append(f"{supplier['name']}: review the received reply and record its quotation/claims.")
                continue
            if row['eligible']:
                waits.pop(supplier['id'], None)
                continue
            fingerprint = flow.repository.context_fingerprint(case_id, supplier['id'])
            wait = waits.get(supplier['id'])
            if wait and wait['fingerprint'] == fingerprint:
                if wait['due'] > now.isoformat():
                    due_dates.append(wait['due'])
                    continue
                action_type = 'follow_up'
                followups = wait.get('followups', 0) + 1
            else:
                action_type = 'clarify_terms' if row['quote_revision'] else 'sandbox_send'
                followups = 0
            missing = list(dict.fromkeys(row['unknowns'] + [gate['explanation'] for gate in row['gates'] if gate['status'] != 'pass']))
            current_case = {**view, 'title': f"Sourcing case {case_id[-6:]} · requirements v{view['active_requirement_version']}"}
            draft = draft_clarification(current_case, supplier, missing) if row['quote_revision'] else draft_rfq(current_case, supplier, requirements)
            if action_type == 'follow_up':
                draft['subject'] = 'Follow-up — ' + draft['subject']
            key = f"{case_id}:{supplier['id']}:{action_type}:{fingerprint[:16]}:{followups}"
            try:
                yield work('queue_message', supplier['id'], action_type=action_type, subject=draft['subject'], body=draft['body'], intent_key=key, expected_context=fingerprint)
            except (PermissionError, ValueError) as exc:
                exceptions.append(f"{supplier['name']}: {exc}")
                continue
            due = (now + timedelta(hours=24)).isoformat()
            waits[supplier['id']] = {'fingerprint': fingerprint, 'intent_key': key, 'due': due, 'followups': followups}
            due_dates.append(due)
        if flow.mailbox:
            yield work('deliver_pending')
        uncertain = flow.repository.database.fetch_all("SELECT id FROM outbox WHERE case_id=? AND status='uncertain'", (case_id,))
        if uncertain:
            return checkpoint('outreach', 'blocked', 'A delivery outcome is uncertain. Reconcile it before any retry.')
        if exceptions:
            return checkpoint('outreach', 'needs_buyer', ' '.join(exceptions))
        if due_dates:
            return checkpoint('outreach', 'waiting', 'Routine correspondence is recorded in the sandbox. Waiting for supplier replies; follow-ups are bounded by the mandate.', min(due_dates))
        if outcome['status'] == 'decision_ready':
            steps['outreach'] = {'status': 'complete', 'detail': 'No additional supplier action is required by the current gates.'}
            return checkpoint('comparison', 'complete', 'The current decision package is ready for the buyer. No purchase is authorized.', handoff_from='outreach')
        return checkpoint('comparison', 'needs_buyer', outcome['recommendation']['reason'], handoff_from='outreach')
    except Exception as exc:
        return checkpoint('outreach', 'blocked', f'The run stopped safely: {type(exc).__name__}. Review the case activity before continuing.')
