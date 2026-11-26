"""Offline synthetic working-brief commands; no provider or runtime DB."""
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta

import pytest
from pydantic import ValidationError

from conftest import create_case
from saqr.contracts.goal_first import ConfirmationProposal, DraftPatch
from saqr.controls.access import AccessService
from saqr.controls.provider_data import source_digest
from saqr.storage.database import json_text
from saqr.storage.working_brief import BriefConflict, WorkingBrief


@pytest.fixture
def brief(repository):
    case_id = create_case(repository)
    actor = AccessService(repository.database).ensure_development_principal().id
    service = WorkingBrief(repository)
    with repository.database.transaction() as con:
        service.initialize(con, case_id, 'Buy two GPUs in Abu Dhabi, within 10 days.', actor)
    return service, case_id, actor


def proposal(case_id, *, key='patch-one', version=1):
    source = dict(kind='goal', id=case_id, passage='Buy two GPUs in Abu Dhabi, within 10 days.')
    return dict(request_key=key, expected_draft_version=version, facts=[dict(
        key='lead_time', label='Delivery within 10 days', role='supplier_requirement', value=10,
        origin='buyer_statement', sources=[source], requirement=dict(key='lead_time', label='Delivery time',
            value=10, mandatory=True, operator='lte', value_type='number', unit='days')),
        dict(key='purchase_budget', label='Purchase budget', role='buyer_unknown', value=None,
             state='unknown', origin='buyer_statement', sources=[source])],
        questions=[dict(fact_key='purchase_budget', text='What is the purchase budget?',
                        reason='Needed for an affordability claim.', blocks=['check_affordability'], deferrable=True)])


def confirmation(service, case_id):
    state = service.projection(case_id)
    return dict(request_key='decision-one', expected_draft_version=state['draft_version'],
                expected_confirmed_requirement_version=state['confirmed_requirement_version'],
                expected_native_requirement_version=service.repository.require_case(case_id)['active_requirement_version'],
                selected_fact_ids=[state['facts'][0]['id']])


def test_proposals_keep_native_requirements_and_authority_unchanged(brief):
    service, case_id, actor = brief
    old = service.repository.require_case(case_id)
    assert service.patch(case_id, proposal(case_id), actor) == {'draft_version': 2}
    state = service.projection(case_id)
    assert state['confirmed_requirement_version'] is None
    assert state['facts'][1]['value'] is None
    assert state['facts'][0]['state'] == 'proposed'
    new = service.repository.require_case(case_id)
    assert old['active_requirement_version'] == new['active_requirement_version']
    assert old['mandate'] == new['mandate']
    assert not service.database.fetch_one('SELECT * FROM case_runs WHERE case_id=?', (case_id,))


def test_retries_and_stale_edits_never_duplicate_or_overwrite(brief):
    service, case_id, actor = brief
    payload = proposal(case_id)
    first = service.patch(case_id, payload, actor)
    assert service.patch(case_id, payload, actor) == first
    with pytest.raises(BriefConflict):
        service.patch(case_id, proposal(case_id, key='other-key'), actor)
    changed = deepcopy(payload); changed['facts'][0]['label'] = 'Different shown label'
    with pytest.raises(BriefConflict):
        service.patch(case_id, changed, actor)
    assert service.projection(case_id)['draft_version'] == 2
    assert len(service.database.fetch_all('SELECT * FROM working_brief_commands WHERE case_id=?', (case_id,))) == 1


@pytest.mark.parametrize('bad', [True, '1', 1.0, 0, None])
def test_new_versions_are_strict(bad):
    with pytest.raises(ValidationError):
        DraftPatch.model_validate(dict(request_key='strict-key', expected_draft_version=bad, facts=[]))


def test_nullable_confirmed_version_must_be_explicit():
    body = dict(request_key='strict-key', expected_draft_version=1,
                expected_native_requirement_version=1, selected_fact_ids=['fact_one'])
    with pytest.raises(ValidationError):
        ConfirmationProposal.model_validate(body)
    assert ConfirmationProposal.model_validate({**body, 'expected_confirmed_requirement_version': None}).expected_confirmed_requirement_version is None
    with pytest.raises(ValidationError):
        ConfirmationProposal.model_validate({**body, 'expected_confirmed_requirement_version': None, 'grant_authority': True})


@pytest.mark.parametrize('change', ['foreign_source', 'foreign_fact', 'duplicate_key', 'fabricated_number', 'unknown_without_question', 'coerced_rule'])
def test_malformed_or_invented_proposals_reject_atomically(brief, change):
    service, case_id, actor = brief
    body = proposal(case_id)
    if change == 'foreign_source': body['facts'][0]['sources'][0]['id'] = 'case_other'
    if change == 'foreign_fact': body['facts'][0]['id'] = 'fact_other'
    if change == 'duplicate_key': body['facts'].append(deepcopy(body['facts'][0]))
    if change == 'fabricated_number':
        body['facts'][0]['value'] = 99; body['facts'][0]['requirement']['value'] = 99
    if change == 'unknown_without_question': body['questions'] = []
    if change == 'coerced_rule': body['facts'][0]['requirement']['mandatory'] = 'true'
    with pytest.raises((ValueError, ValidationError)):
        service.patch(case_id, body, actor)
    assert service.projection(case_id)['draft_version'] == 1
    assert not service.database.fetch_all('SELECT * FROM working_brief_commands WHERE case_id=?', (case_id,))


def test_deferral_retains_unknown_and_confirmation_is_exact_and_idempotent(brief):
    service, case_id, actor = brief
    service.patch(case_id, proposal(case_id), actor)
    question = service.projection(case_id)['questions'][0]
    answer = dict(request_key='answer-one', expected_draft_version=2, expected_question_version=1,
                  answer='Not decided', defer=True)
    result = service.answer(case_id, question['id'], answer, actor)
    assert service.answer(case_id, question['id'], answer, actor) == result
    assert service.projection(case_id)['facts'][1]['value'] is None
    assert service.projection(case_id)['confirmed_requirement_version'] is None
    body = confirmation(service, case_id)
    decision = service.propose_confirmation(case_id, body, actor)
    confirm = {**body, **decision, 'request_key': 'confirm-one',
               'expected_decision_version': decision['decision_version'], 'correction_note': 'Buyer reviewed the exact shown constraints'}
    confirm.pop('parameters_digest'); confirm.pop('decision_version')
    outcome = service.confirm(case_id, confirm, actor)
    assert outcome['confirmed_requirement_version'] == 2
    assert service.confirm(case_id, confirm, actor) == outcome
    state = service.projection(case_id)
    assert state['facts'][0]['state'] == 'confirmed'
    assert state['facts'][1]['value'] is None
    assert state['questions'][0]['status'] == 'deferred'
    assert state['decisions'][0]['status'] == 'accepted'
    assert state['decisions'][0]['version'] == 2
    assert len(service.repository.requirement_versions(case_id)) == 2


def test_answer_updates_proposal_only_and_binds_resource_identity(brief):
    service, case_id, actor = brief
    service.patch(case_id, proposal(case_id), actor)
    question = service.projection(case_id)['questions'][0]
    body = dict(request_key='answer-one', expected_draft_version=2, expected_question_version=1,
                answer='The purchase budget is 200 AED.', value="200", value_type="money", currency="AED")
    result = service.answer(case_id, question['id'], body, actor)
    assert result['status'] == 'answered'
    state = service.projection(case_id)
    assert state['facts'][1]['value'] == '200'
    assert state['facts'][1]['state'] == 'proposed'
    assert state['confirmed_requirement_version'] is None
    with pytest.raises(BriefConflict):
        service.answer(case_id, 'question_other', body, actor)


@pytest.mark.parametrize('change', ['expiry', 'authority', 'source', 'native_revision', 'parameters', 'stop'])
def test_stale_decision_cannot_confirm_or_grant_authority(brief, change):
    service, case_id, actor = brief
    service.patch(case_id, proposal(case_id), actor)
    body = confirmation(service, case_id)
    decision = service.propose_confirmation(case_id, body, actor)
    confirm = {**body, 'request_key': 'confirm-one', 'decision_id': decision['decision_id'],
               'expected_decision_version': 1, 'correction_note': 'Buyer reviewed constraints'}
    if change == 'expiry':
        service.database.execute('UPDATE working_decisions SET expires_at=? WHERE id=?',
            ((datetime.now(UTC) - timedelta(seconds=1)).isoformat(), decision['decision_id']))
    if change == 'authority': service.database.execute('UPDATE cases SET active_authority_version=2 WHERE id=?', (case_id,))
    if change == 'source': service.database.execute('UPDATE working_briefs SET original_goal=? WHERE case_id=?', ('A changed source goal', case_id))
    if change == 'native_revision':
        service.repository.revise_requirements(case_id, [], None, 'Separate buyer edit', 1)
    if change == 'parameters': confirm['selected_fact_ids'] = ['fact_other']
    if change == 'stop': service.repository.stop_case(case_id, 'Buyer stopped the test')
    with pytest.raises((ValueError, PermissionError)):
        service.confirm(case_id, confirm, actor)
    assert service.projection(case_id)['confirmed_requirement_version'] is None


def test_current_rights_override_saved_key_and_decision(brief):
    service, case_id, actor = brief
    payload = proposal(case_id)
    service.patch(case_id, payload, actor)
    AccessService(service.database).revoke_case(actor, case_id)
    with pytest.raises((ValueError, PermissionError)):
        service.patch(case_id, payload, actor)


def test_audit_failure_rolls_back_answer_and_all_versions(brief, monkeypatch):
    service, case_id, actor = brief
    service.patch(case_id, proposal(case_id), actor)
    state = service.projection(case_id)
    def fail(*args, **kwargs): raise RuntimeError('Injected before commit')
    monkeypatch.setattr(service.repository, '_audit', fail)
    with pytest.raises(RuntimeError):
        service.answer(case_id, state['questions'][0]['id'], dict(request_key='rollback-one',
            expected_draft_version=2, expected_question_version=1, answer='200 AED', value="200", value_type="money", currency="AED"), actor)
    assert service.projection(case_id) == state
    assert service.database.fetch_one('SELECT answer FROM unresolved_questions WHERE id=?', (state['questions'][0]['id'],))['answer'] is None


def test_working_state_changes_provider_binding_without_a_model_call(brief):
    service, case_id, actor = brief
    first = source_digest(service.repository, case_id)
    service.patch(case_id, proposal(case_id), actor)
    assert source_digest(service.repository, case_id) != first
    assert service.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (case_id,)) == []


def test_two_writers_with_the_same_key_commit_one_draft(brief):
    service, case_id, actor = brief
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: service.patch(case_id, proposal(case_id), actor), range(2)))
    assert results == [{'draft_version': 2}, {'draft_version': 2}]
    assert len(service.database.fetch_all('SELECT * FROM working_brief_versions WHERE case_id=?', (case_id,))) == 2


def test_confirmation_failure_rolls_back_native_and_working_versions(brief, monkeypatch):
    service, case_id, actor = brief
    service.patch(case_id, proposal(case_id), actor)
    body = confirmation(service, case_id)
    decision = service.propose_confirmation(case_id, body, actor)
    old = service.projection(case_id)
    write = service.repository.write_requirement_revision
    def fail_after_native_write(*args, **kwargs):
        write(*args, **kwargs)
        raise RuntimeError('Injected after native requirement write')
    monkeypatch.setattr(service.repository, 'write_requirement_revision', fail_after_native_write)
    with pytest.raises(RuntimeError):
        service.confirm(case_id, {**body, 'request_key': 'confirm-rollback',
            'decision_id': decision['decision_id'], 'expected_decision_version': 1,
            'correction_note': 'Exact buyer reviewed constraints'}, actor)
    assert service.projection(case_id) == old
    assert len(service.repository.requirement_versions(case_id)) == 1


@pytest.mark.parametrize('value', ['TBD', 'Unknown', 'Not decided', ' '])
def test_unknown_wording_cannot_be_saved_as_a_known_fact(brief, value):
    service, case_id, actor = brief
    body = proposal(case_id); body['facts'][0]['value'] = value; body['facts'][0]['requirement'] = None
    with pytest.raises(ValidationError): service.patch(case_id, body, actor)
    service.patch(case_id, proposal(case_id), actor)
    state=service.projection(case_id); question=state['questions'][0]
    with pytest.raises(ValidationError):
        service.answer(case_id,question['id'], {'request_key':'unknown-answer','expected_draft_version':2,
            'expected_question_version':1,'answer':value,'value':value},actor)
    assert service.projection(case_id)['questions'][0]['status']=='open'


def test_operational_approval_or_lookup_questions_cannot_be_deferred(brief):
    service, case_id, actor = brief
    for change in ({'kind':'operational_approval'}, {'blocks':['lookup_records']}):
        body=proposal(case_id);body['questions'][0].update(change)
        with pytest.raises(ValidationError):service.patch(case_id,body,actor)


def test_replacing_the_confirmed_set_demotes_an_unselected_working_fact(brief):
    service, case_id, actor = brief
    body=proposal(case_id); second=deepcopy(body['facts'][0]);second['key']='delivery_window';second['requirement']['key']='delivery_window';body['facts'].insert(1,second)
    service.patch(case_id,body,actor)
    def confirm_ids(ids,key):
        state=service.projection(case_id)
        command=dict(request_key=key,expected_draft_version=state['draft_version'],
            expected_confirmed_requirement_version=state['confirmed_requirement_version'],
            expected_native_requirement_version=service.repository.require_case(case_id)['active_requirement_version'],selected_fact_ids=ids)
        decision=service.propose_confirmation(case_id,command,actor)
        return service.confirm(case_id,{**command,'request_key':key+':confirm','decision_id':decision['decision_id'],
            'expected_decision_version':decision['decision_version'],'correction_note':'Reviewed the exact selected set'},actor)
    ids=[f['id'] for f in service.projection(case_id)['facts'] if f['role']=='supplier_requirement']
    confirm_ids(ids,'both')
    confirm_ids(ids[:1],'one')
    facts={f['id']:f for f in service.projection(case_id)['facts']}
    assert facts[ids[0]]['state']=='confirmed'
    assert facts[ids[1]]['state']=='proposed'
    assert len(service.repository.requirement_versions(case_id)[-1]['requirements'])==1
