from copy import deepcopy
from datetime import UTC, datetime

import pytest

from saqr.workflows.action_readiness import DISABLED, evaluate_action


def snapshot():
    return dict(can_operate=True, stopped=False, paused=False, inputs_settled=True,
                useful_query=True, research_scope_confirmed=True, index_checkpoint_current=True,
                research_window_open=True, research_accounting_ready=True,
                source_policy_current=True, confirmed_requirements_current=True,
                supplier_available=True, draft_authority=True, compare_authority=True,
                quotations_available=True, accessible_attachment=True,
                ai_assistance={'can_send': True}, basis_versions={'draft': 3, 'requirements': 2},
                questions=[dict(id='question_budget', status='open', mapped=True,
                                blocks=['check_affordability'], reason='Purchase budget is unknown.')])


def test_budget_and_date_do_not_block_general_permitted_record_exploration():
    state = snapshot()
    assert evaluate_action(state, 'buyer', 'explore_records')['eligible']
    assert not evaluate_action(state, 'buyer', 'check_affordability')['eligible']
    assert not evaluate_action(state, 'buyer', 'check_availability')['eligible']
    # A valid native qualification may report unknowns; readiness does not invent coverage.
    assert evaluate_action(state, 'buyer', 'qualify_supplier')['eligible']


@pytest.mark.parametrize('missing,action,code', [
    ('can_operate', 'edit_brief', 'case_access'),
    ('research_scope_confirmed', 'explore_records', 'research_scope_required'),
    ('index_checkpoint_current', 'explore_records', 'index_checkpoint_required'),
    ('source_policy_current', 'explore_records', 'source_policy_required'),
    ('confirmed_requirements_current', 'qualify_supplier', 'confirmed_requirements_required'),
    ('confirmed_requirements_current', 'compare_offers', 'confirmed_requirements_required'),
    ('draft_authority', 'draft_outreach', 'draft_authority_required'),
    ('compare_authority', 'compare_offers', 'compare_authority_required'),
    ('inputs_settled', 'parse_attachment', 'inputs_pending'),
])
def test_action_specific_hard_gates_remain(missing, action, code):
    state = snapshot(); state[missing] = False
    result = evaluate_action(state, 'buyer', action)
    assert not result['eligible']
    assert code in [b['code'] for b in result['blockers']]


def test_ai_block_does_not_disable_local_edit_or_parse():
    state = snapshot(); state['ai_assistance'] = {'can_send': False, 'blockers': [{'detail': 'Uncertain usage needs recovery.'}]}
    assert evaluate_action(state, 'buyer', 'edit_brief')['eligible']
    assert evaluate_action(state, 'buyer', 'parse_attachment')['eligible']
    assert not evaluate_action(state, 'buyer', 'summarize_attachment')['eligible']


@pytest.mark.parametrize('action', ['lookup_records', 'explore_records'])
@pytest.mark.parametrize('proof', ['missing', None, False, True])
def test_original_research_window_requires_explicit_native_proof(action, proof):
    state = snapshot()
    if proof == 'missing':
        state.pop('research_window_open')
    else:
        state['research_window_open'] = proof
    result = evaluate_action(state, 'buyer', action)
    assert result['eligible'] is (proof is True)
    assert ('original_research_limits' in [b['code'] for b in result['blockers']]) is (proof is not True)


@pytest.mark.parametrize('action', ['lookup_records', 'explore_records', 'save_candidates'])
@pytest.mark.parametrize('proof', ['missing', None, False, True])
def test_research_accounting_requires_explicit_native_proof(action, proof):
    state = snapshot()
    state['reviewed_candidates_current'] = True
    if proof == 'missing':
        state.pop('research_accounting_ready')
    else:
        state['research_accounting_ready'] = proof
    result = evaluate_action(state, 'buyer', action)
    assert result['eligible'] is (proof is True)
    assert ('research_accounting' in [b['code'] for b in result['blockers']]) is (proof is not True)


def test_complete_reviewed_candidate_handoff_keeps_its_original_window_boundary():
    state = snapshot()
    state.update(research_window_open=False, reviewed_candidates_current=True)
    assert evaluate_action(state, 'buyer', 'save_candidates')['eligible']
    assert not evaluate_action(state, 'buyer', 'explore_records')['eligible']


def test_unmapped_native_question_cannot_disappear_from_the_gate():
    state = snapshot(); state['questions'] = [{'id': 'legacy', 'mapped': False, 'status': 'open'}]
    assert not evaluate_action(state, 'buyer', 'explore_records')['eligible']
    assert evaluate_action(state, 'buyer', 'edit_brief')['eligible']


def test_stop_pause_and_passive_evaluation():
    state = snapshot(); before = deepcopy(state)
    now = datetime(2026, 10, 27, tzinfo=UTC)
    result = evaluate_action(state, 'buyer', 'explore_records', now)
    assert state == before
    assert result['evaluated_at'] == now.isoformat()
    assert result['basis_versions'] == {'draft': 3, 'requirements': 2}
    state['paused'] = True
    assert not evaluate_action(state, 'buyer', 'explore_records')['eligible']
    assert evaluate_action(state, 'buyer', 'edit_brief')['eligible']
    state['stopped'] = True
    assert not evaluate_action(state, 'buyer', 'edit_brief')['eligible']


@pytest.mark.parametrize('action', sorted(DISABLED) + ['invented_tool'])
def test_no_disabled_or_unknown_capability_is_enabled(action):
    result = evaluate_action(snapshot(), 'buyer', action)
    assert not result['eligible']
    assert result['blockers'][0]['code'] in {'capability_disabled', 'unsupported_action'}
