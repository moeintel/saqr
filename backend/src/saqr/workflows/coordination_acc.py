"""Task-scoped ACC interventions over existing native work, never new authority."""
from saqr.context.assessment import assess_context
from saqr.context.builder import build_current_context
from saqr.context.controller import select_response
from saqr.context.interventions import record_intervention
from saqr.workflows.action_readiness import evaluate_action


def inspect(repository, case_id, option, current):
    action, args = option['action'], option['arguments']
    context = build_current_context(repository, case_id, args.get('supplier_id'))
    relevant = {q['id'] for q in current['questions'] if not q.get('mapped') or action in q.get('blocks', [])}
    context['open_questions'] = [q for q in context['open_questions'] if q['id'] in relevant]
    # These tools calculate and record uncertainty. Missing supplier evidence is
    # an input to their result, not an assertion of qualification or readiness.
    if action in {'save_candidates', 'qualify_supplier', 'compare_offers', 'draft_clarification'}:
        context['evidence'] = []
    eligibility = evaluate_action(current, 'native_operator' if current['can_operate'] else None, action)
    proposal = {'requirement_version': option['versions']['native_requirements'],
                'outside_mandate': any('authority' in b['code'] for b in eligibility['blockers'])}
    assessment = assess_context(context, proposal)
    return assessment, select_response(assessment), eligibility


def intervene(runner, case_id, actor, option, *, decision_action_id=None):
    """Return a current native option, or a visible hold. Reconstruct at most once."""
    from saqr.workflows.goal_runner import snapshot, research_block
    repository = runner.repository
    current = snapshot(repository, case_id, actor, model=runner.flow.model)
    current['reviewed_candidates_current'] = runner.candidate_review_current(repository.get_case_view(case_id))
    assessment, decision, eligibility = inspect(repository, case_id, option, current)
    response = decision['response']
    result = {'status': 'held', 'response': response, 'reason': decision['reason'], 'option': None}
    if response == 'reconstruct_context':
        # A fresh native read is the intervention, not another provider call.
        current = snapshot(repository, case_id, actor, model=runner.flow.model)
        current['reviewed_candidates_current'] = runner.candidate_review_current(repository.get_case_view(case_id))
        assessment, reassessed, eligibility = inspect(repository, case_id, option, current)
        result['reassessment'] = reassessed
        if reassessed['response'] == 'continue' and eligibility['eligible']:
            result.update(status='completed', option=option)
    elif response == 'continue' and eligibility['eligible']:
        result.update(status='completed', option=option)
    elif response == 'retrieve_re_ground':
        row = repository.get_case_view(case_id).get('research')
        if row and row['status'] in {'queued', 'running'} and not research_block(repository, case_id, actor, row['state']):
            # The persisted native investigation already owns its allowance.
            runner.flow.research.drive(case_id)
            result.update(status='completed', reason='The existing bounded Research job was advanced; review its native outcome.')
        else:
            result['reason'] = 'Current evidence is required. Review the native Research scope or its retained outcome.'
    elif response == 'revise_action' and option['action'] in {'qualify_supplier', 'compare_offers'}:
        # Recompute a deterministic result only when it is still a complete
        # eligible native option. Other stale proposals need a new material basis.
        fresh = runner._lead_packet(case_id, actor)
        replacement = next((o for o in fresh['bound'].values() if o['action'] == option['action']
                            and o['arguments'] == option['arguments']), None)
        if replacement:
            result.update(status='completed', option=replacement, revised=True)
    elif response == 'clarify':
        fresh = runner._lead_packet(case_id, actor)
        draft = next((o for o in fresh['bound'].values() if o['action'] == 'draft_clarification'
                      and o['arguments'].get('supplier_id') == option['arguments'].get('supplier_id')), None)
        if draft:
            result.update(status='completed', option=draft)
        else:
            result['reason'] = next((b['detail'] for b in eligibility['blockers'] if b['code'] == 'buyer_question'),
                                    'A material fact is missing. Review the saved buyer or supplier question before continuing.')
    if response == 'continue' and not eligibility['eligible']:
        result['reason'] = eligibility['blockers'][0]['detail']
    record_intervention(repository, case_id=case_id, action_id=decision_action_id,
                        response=response, reason=decision['reason'], assessment=assessment,
                        result={k: v for k, v in result.items() if k != 'option'})
    return result
