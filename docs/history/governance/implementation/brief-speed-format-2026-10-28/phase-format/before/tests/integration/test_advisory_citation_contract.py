"""Exact advisory citation contracts, using synthetic cases and no network."""
from hashlib import sha256
import json

from jsonschema import Draft202012Validator
import pytest

from conftest import create_case
from saqr.controls.operations import acting_as
from saqr.model_service.service import ModelResponse, ReplayModelService
from saqr.workflows import agent_conversation
from test_ai_assistance_readiness import approve, setup


def evidence(repository, case, label):
    return repository.add_evidence(case, {
        'claim_key': label, 'claim_type': 'statement', 'evidence_status': 'unknown',
        'source_label': 'Synthetic buyer note', 'passage': 'A constructed note for isolated testing.',
    })


@pytest.mark.parametrize('agent', ['brief', 'qualification', 'outreach', 'comparison'])
def test_empty_citation_pool_accepts_only_an_empty_array_without_changing_role_limits(repository, agent):
    case = create_case(repository)
    request, allowed = agent_conversation.conversation_request(repository, case, agent, 'Help with this case', None)
    Draft202012Validator.check_schema(request.response_schema)
    validator = Draft202012Validator(request.response_schema)
    assert allowed == set()
    assert request.response_schema['properties']['source_ids'] == {
        'type': 'array', 'items': {'type': 'string'}, 'maxItems': 0, 'uniqueItems': True,
    }
    assert validator.is_valid({'reply': 'A proposed next step.', 'source_ids': []})
    assert not validator.is_valid({'reply': 'An unsupported claim.', 'source_ids': [case]})
    assert request.prompt_version == 'agent-conversation-v7'
    assert request.max_output_tokens == 1024 and request.timeout_seconds == 35


def test_schema_uses_exact_current_sources_and_preserves_the_existing_evidence_selection(repository):
    case = create_case(repository)
    recorded = [evidence(repository, case, f'claim-{number}') for number in range(22)]
    request, allowed = agent_conversation.conversation_request(repository, case, 'qualification', 'Explain the sources', None)
    expected = {item['id'] for item in repository.get_case_view(case)['evidence'][:20]}
    assert allowed == expected and len(allowed) == 20
    assert len(set(recorded) - allowed) == 2
    source_schema = request.response_schema['properties']['source_ids']
    assert source_schema == {'type': 'array', 'items': {'type': 'string', 'enum': sorted(expected)},
                             'maxItems': 20, 'uniqueItems': True}
    context = json.loads(request.prompt.split('\n', 1)[1])['case']
    assert context['allowed_citation_ids'] == sorted(expected)
    assert {item['id'] for item in context['evidence']} == expected
    validator = Draft202012Validator(request.response_schema)
    assert validator.is_valid({'reply': 'These are the permitted notes.', 'source_ids': sorted(expected)})
    for bad in ([case], [sorted(expected)[0]] * 2, sorted(expected) + [sorted(expected)[0]]):
        assert not validator.is_valid({'reply': 'Invalid citations.', 'source_ids': bad})


def test_goal_specialists_share_exact_buyer_citations_without_widening_the_pool(client):
    from test_goal_first_intake import enable, create
    enable(client)
    case = create(client)['id']
    repository = client.app.state.repository
    statement = client.post(f'/api/cases/{case}/working-brief/statements', json={
        'request_key': 'citation-context', 'expected_draft_version': 1,
        'message': 'Only a synthetic office purchase is being considered.',
    }).json()['statement_id']
    request, allowed = agent_conversation.conversation_request(repository, case, 'qualification', 'What is still unknown?', None)
    assert allowed == {case, statement}
    assert request.response_schema['properties']['source_ids']['items']['enum'] == sorted(allowed)
    assert 'do not establish supplier capability' in request.prompt
    brief, brief_allowed = agent_conversation.conversation_request(repository, case, 'brief', 'Explain the brief', None)
    assert brief_allowed == allowed
    assert brief.prompt_version == 'goal-first-brief-conversation-v7'
    assert brief.response_schema['properties']['source_ids'] == request.response_schema['properties']['source_ids']
    assert 'do not establish supplier capability' in brief.prompt
    assert set(brief.response_schema['properties']) == {'reply', 'source_ids'}
    assert brief.reasoning_effort == 'low' and brief.max_output_tokens == 4096 and brief.timeout_seconds == 120


@pytest.mark.parametrize('defect,category', [
    ('unknown', 'unavailable source'), ('duplicate', 'unavailable source'),
    ('too_many', 'unavailable source'), ('non_string_source', 'unavailable source'),
    ('missing_sources', 'unavailable source'), ('extra_field', 'invalid reply'),
    ('non_object', 'invalid reply'), ('missing_reply', 'invalid reply'), ('empty_reply', 'invalid reply'),
    ('unexpected_title', 'invalid reply'),
])
def test_malformed_advice_is_withheld_without_repair_retry_or_case_changes(repository, defect, category):
    case = create_case(repository)
    source = evidence(repository, case, 'permitted-note')
    body = {'reply': 'A proposed next step.', 'source_ids': [source]}
    if defect == 'unknown': body['source_ids'] = ['private-unavailable-source-marker']
    elif defect == 'duplicate': body['source_ids'] = [source, source]
    elif defect == 'too_many': body['source_ids'] = [source] * 21
    elif defect == 'non_string_source': body['source_ids'] = [True]
    elif defect == 'missing_sources': del body['source_ids']
    elif defect == 'extra_field': body['silently_confirm'] = 'private-invalid-payload-marker'
    elif defect == 'non_object': body = ['private-invalid-payload-marker']
    elif defect == 'missing_reply': del body['reply']
    elif defect == 'empty_reply': body['reply'] = '  '
    elif defect == 'unexpected_title': body['conversation_title'] = 'Unexpected metadata'

    class CountingReplay(ReplayModelService):
        calls = 0

        def complete(self, request):
            self.calls += 1
            return ModelResponse(body, 'development_replay', 'citation-fixture', '1', 1, 11, 7)

    before = repository.get_case_view(case)
    model = CountingReplay({})
    payload = {'message': 'Explain the recorded facts', 'request_key': 'malformed-advice'}
    turn = agent_conversation.converse(repository, model, case, 'qualification', payload)
    assert turn['status'] == 'failed' and not turn['reply'] and turn['source_ids'] == []
    assert category in turn['error']
    assert 'private-' not in turn['error'] and source not in turn['error'] and case not in turn['error']
    assert agent_conversation.converse(repository, model, case, 'qualification', payload)['id'] == turn['id']
    assert model.calls == 1
    calls = repository.database.fetch_all('SELECT status,input_units,output_units FROM model_calls WHERE case_id=?', (case,))
    assert calls == [{'status': 'failed', 'input_units': 11, 'output_units': 7}]
    after = repository.get_case_view(case)
    for key in ('requirements', 'suppliers', 'evidence', 'documents', 'quotations', 'messages', 'mandate', 'completion'):
        assert after[key] == before[key]


def test_valid_exact_citations_publish_once_without_rewriting_the_ids(repository):
    case = create_case(repository)
    sources = [evidence(repository, case, label) for label in ('one', 'two')]
    model = ReplayModelService({'agent_conversation': {'reply': 'These notes describe the buyer need.', 'source_ids': sources}})
    turn = agent_conversation.converse(repository, model, case, 'qualification', {
        'message': 'Explain these notes', 'request_key': 'valid-citations'})
    assert turn['status'] == 'succeeded' and turn['source_ids'] == sources


@pytest.mark.parametrize('defect', ['citation', 'extra_field'])
@pytest.mark.parametrize('units', [(100, 50), (None, None)], ids=['reported', 'unknown'])
def test_adapter_bypassing_hosted_schema_still_preserves_exact_receipt_and_charge_on_rejection(repository, setup, monkeypatch, defect, units):
    case, actor, model, provider = setup
    approve(repository, case, actor, model)
    body = {'reply': 'A complete but invalid answer.', 'source_ids': []}
    if defect == 'citation': body['source_ids'] = ['not-permitted']
    else: body['unexpected_decision'] = True

    def complete(request):
        provider.calls += 1
        return ModelResponse(body, 'openai_compatible', provider.model_id, '1', 1, *units, finish_reason='stop')

    monkeypatch.setattr(provider, 'complete', complete)
    original = agent_conversation._record_model_call
    observed = {}

    def capture_before_rejection(*args, **kwargs):
        observed['receipts'] = {p.name: sha256(p.read_bytes()).hexdigest() for p in model.receipts.path.glob('*.json')}
        observed['budget'] = repository.database.fetch_all('SELECT * FROM budget_reservations ORDER BY id')
        return original(*args, **kwargs)

    monkeypatch.setattr(agent_conversation, '_record_model_call', capture_before_rejection)
    payload = {'message': 'Explain the next step', 'request_key': 'adapter-rejection'}
    with acting_as(actor):
        turn = agent_conversation.converse(repository, model, case, 'qualification', payload)
        assert agent_conversation.converse(repository, model, case, 'qualification', payload)['id'] == turn['id']
    assert turn['status'] == 'failed' and not turn['reply']
    assert provider.calls == 1
    calls = repository.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (case,))
    assert len(calls) == 1 and calls[0]['status'] == 'failed' and calls[0]['dispatch_state'] == 'attempted'
    assert (calls[0]['input_units'], calls[0]['output_units']) == units
    assert calls[0]['usage_state'] == ('reported' if units[0] is not None else 'unknown')
    assert calls[0]['finish_reason'] == 'stop'
    assert observed['receipts'] == {p.name: sha256(p.read_bytes()).hexdigest() for p in model.receipts.path.glob('*.json')}
    assert observed['receipts'] and observed['budget'] == repository.database.fetch_all('SELECT * FROM budget_reservations ORDER BY id')
    if units[0] is None:
        assert observed['budget'][0]['charged_aed'] == observed['budget'][0]['reserved_aed']
    else:
        assert observed['budget'][0]['charged_aed'] == '0.00015'


def test_optional_title_metadata_does_not_hide_valid_advice_or_admit_unknown_fields(repository):
    from test_conversation_titles import new_task, MESSAGE
    case = new_task(repository)
    model = ReplayModelService({'agent_conversation': {'reply': 'Which specifications do you need?', 'source_ids': []}})
    turn = agent_conversation.converse(repository, model, case, 'brief', {'message': MESSAGE, 'request_key': 'missing-title'})
    assert turn['status'] == 'succeeded'
    assert turn['model']['prompt_version'] == 'agent-conversation-v7-title-v1'
    assert repository.require_case(case)['title'] == MESSAGE and repository.automatic_title_pending(case)
    model.responses['agent_conversation']['unknown_field'] = True
    rejected = agent_conversation.converse(repository, model, case, 'brief', {'message': MESSAGE, 'request_key': 'extra-with-title'})
    assert rejected['status'] == 'failed' and 'invalid reply' in rejected['error']
