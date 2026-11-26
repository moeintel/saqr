"""Compact Brief conversation; proposal preparation stays explicit and native."""
from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
import json

import pytest
from jsonschema import Draft202012Validator

from saqr.controls.operations import acting_as
from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.service import AccountedModelService, ModelResponse, ReplayModelService
from saqr.storage.database import json_text, utc_now
from saqr.storage.working_brief import WorkingBrief
from saqr.workflows.agent_conversation import conversation_fingerprint, conversation_request, converse
from saqr.workflows.conversation_title import with_conversation_title


@pytest.mark.parametrize('title', [False, True])
def test_current_brief_reply_has_only_the_compact_contract_and_existing_finite_profile(client, monkeypatch, title):
    from test_conversation_bound import setup
    from test_brief_advisory_json import provider, stream_transport
    case, repo, _, model, _ = setup(client, monkeypatch)
    request, allowed = conversation_request(repo, case, 'brief', 'Summarize the current brief.', None, model=model)
    if title: request = with_conversation_title(request)
    assert request.prompt_version == 'goal-first-brief-conversation-v8' + ('-title-v1' if title else '')
    assert set(request.response_schema['properties']) == {'reply', 'source_ids'} | ({'conversation_title'} if title else set())
    assert '$defs' not in request.response_schema and len(json.dumps(request.response_schema).encode()) < 1024
    assert allowed == {case}
    assert request.response_schema['properties']['source_ids']['items']['enum'] == [case]
    assert 'Prepare a revised proposal in this same conversation' in request.prompt
    assert 'saved buyer messages and selected documents' in request.prompt
    assert (request.max_output_tokens, request.timeout_seconds, request.reasoning_effort) == (32768, 120, 'high')
    content = {'reply': 'Your saved goal defines the purchase. Requirements still need buyer review.', 'source_ids': [case]}
    if title: content['conversation_title'] = 'A useful GPU sourcing brief'
    validator = Draft202012Validator(request.response_schema)
    assert validator.is_valid(content)
    assert not validator.is_valid(content | {'proposed_patch': None})
    sent, captured = stream_transport(monkeypatch, json.dumps(content))
    result = provider()._complete(request, capture_usage=lambda value, **kwargs: captured.append(value))
    assert result.content == content and result.input_units == 31 and result.output_units == 47
    assert len(sent) == len(captured) == 1
    body, timeout = sent[0]
    assert body['max_tokens'] == 32768 and timeout == 120
    assert body['response_format'] == {'type': 'json_object'} and body['stream_options'] == {'include_usage': True}
    assert body['chat_template_kwargs'] == {'reasoning_effort': 'high'}
    assert json.loads(body['messages'][0]['content'].split(': ', 1)[1]) == request.response_schema


@pytest.mark.parametrize('defect', ['patch_null', 'patch_object', 'unknown_source', 'duplicate_source', 'extra_field', 'truncated'])
def test_hosted_current_contract_rejects_undeclared_patch_and_bad_sources_with_terminal_usage(client, monkeypatch, defect):
    from test_brief_advisory_json import case_request, provider, stream_transport
    case, request, _ = case_request(client, historical=False)
    content = {'reply': 'The saved buyer request describes this need.', 'source_ids': [case]}
    if defect == 'patch_null': content['proposed_patch'] = None
    elif defect == 'patch_object': content['proposed_patch'] = {'facts': [], 'questions': []}
    elif defect == 'unknown_source': content['source_ids'] = ['product']
    elif defect == 'duplicate_source': content['source_ids'] = [case, case]
    elif defect == 'extra_field': content['confirm_requirements'] = True
    raw = json.dumps(content)
    if defect == 'truncated': raw = raw[:-1]
    sent, captured = stream_transport(monkeypatch, raw)
    with pytest.raises(module.ModelUnavailable) as failed:
        provider()._complete(request, capture_usage=lambda value, **kwargs: captured.append(value))
    assert failed.value.attribution['input_units'] == 31 and failed.value.attribution['output_units'] == 47
    assert failed.value.attribution['finish_reason'] == 'stop'
    assert len(sent) == len(captured) == 1 and captured[0]['provider_total_units'] == 78


@pytest.mark.parametrize('version', ['goal-first-brief-conversation-v4', 'goal-first-brief-conversation-v5'])
@pytest.mark.parametrize('title', [False, True])
def test_exact_historical_json_advisory_still_accepts_its_full_typed_proposal(client, monkeypatch, version, title):
    from test_brief_advisory_json import case_request, provider, stream_transport
    from test_goal_first_intake import model_proposal
    case, request, _ = case_request(client, title=title)
    request = replace(request, prompt_version=version + ('-title-v1' if title else ''))
    content = {'reply': 'These are proposed requirements for buyer review.', 'source_ids': [case], 'proposed_patch': model_proposal(case)}
    if title: content['conversation_title'] = 'Historical authored GPU proposal'
    sent, captured = stream_transport(monkeypatch, json.dumps(content))
    result = provider()._complete(request, capture_usage=lambda value, **kwargs: captured.append(value))
    assert result.content == content and len(sent) == len(captured) == 1
    assert 'proposed_patch' in request.response_schema['properties'] and '$defs' in request.response_schema
    assert result.input_units == 31 and result.output_units == 47


@pytest.mark.parametrize('reported', [True, False])
@pytest.mark.parametrize('defect', [None, 'patch_null', 'patch_object', 'unknown_source', 'duplicate_source', 'missing_sources'])
def test_native_contract_is_strict_even_for_an_adapter_bypassing_hosted_schema_and_retains_usage(client, monkeypatch, reported, defect):
    from test_conversation_bound import setup
    case, repo, actor, _, _ = setup(client, monkeypatch)
    content = {'reply': 'The saved buyer request describes the desired purchase.', 'source_ids': [case]}
    if defect == 'patch_null': content['proposed_patch'] = None
    elif defect == 'patch_object': content['proposed_patch'] = {'facts': [], 'questions': []}
    elif defect == 'unknown_source': content['source_ids'] = ['product']
    elif defect == 'duplicate_source': content['source_ids'] = [case, case]
    elif defect == 'missing_sources': del content['source_ids']
    requests = []

    class SchemaBypass(module.OpenAICompatibleProvider):
        def complete(self, request):
            requests.append(request)
            return ModelResponse(content, 'openai_compatible', self.model_id, 'authored', 1,
                11 if reported else None, 7 if reported else None, finish_reason='stop')

    model = AccountedModelService(repo, SchemaBypass(base_url='https://fixture.invalid', api_key='offline', model_id='IFM/K2-Horizon-375B-A23B'))
    before = repo.get_case_view(case)
    brief_before = WorkingBrief(repo).projection(case)
    native_before = repo.database.fetch_one('SELECT * FROM working_briefs WHERE case_id=?', (case,))
    preparations = repo.database.fetch_all('SELECT * FROM sourcing_preparations')
    payload = {'message': 'Summarize the current brief.', 'request_key': 'one-compact-reply'}
    with acting_as(actor):
        turn = converse(repo, model, case, 'brief', payload)
        old_row = repo.database.fetch_one('SELECT * FROM model_calls')
        old_budget = repo.database.fetch_one('SELECT * FROM budget_reservations')
        receipts = {p.name: sha256(p.read_bytes()).hexdigest() for p in model.receipts.path.glob('model_*.json')}
        assert converse(repo, model, case, 'brief', payload)['id'] == turn['id']
    expected = 'failed' if defect else 'succeeded'
    assert turn['status'] == expected and len(requests) == 1
    assert requests[0].prompt_version == 'goal-first-brief-conversation-v8'
    assert set(requests[0].response_schema['properties']) == {'reply', 'source_ids'}
    assert 'proposed_patch' not in turn['model']
    assert old_row == repo.database.fetch_one('SELECT * FROM model_calls')
    assert old_budget == repo.database.fetch_one('SELECT * FROM budget_reservations')
    assert receipts and receipts == {p.name: sha256(p.read_bytes()).hexdigest() for p in model.receipts.path.glob('model_*.json')}
    assert old_row['status'] == expected and old_row['usage_state'] == ('reported' if reported else 'unknown')
    assert old_row['input_units'] == (11 if reported else None) and old_row['output_units'] == (7 if reported else None)
    assert old_budget['status'] == ('settled' if reported else 'uncertain')
    if reported: assert Decimal(old_budget['charged_aed']) == Decimal('0.000025')
    else: assert old_budget['charged_aed'] == old_budget['reserved_aed']
    assert repo.database.fetch_all('SELECT * FROM sourcing_preparations') == preparations
    after = repo.get_case_view(case)
    brief_after = WorkingBrief(repo).projection(case)
    for field in ('facts', 'draft_version', 'confirmed_requirement_version'):
        assert brief_after[field] == brief_before[field]
    assert repo.database.fetch_one('SELECT * FROM working_briefs WHERE case_id=?', (case,)) == native_before
    for field in ('requirements', 'mandate', 'completion', 'suppliers', 'quotations', 'messages'):
        assert after[field] == before[field]


def test_saved_historical_proposal_stays_exact_through_a_new_reply_and_remains_explicitly_applyable(client):
    from test_goal_first_intake import enable, create, model_proposal
    enable(client); case = create(client)['id']; repo = client.app.state.repository
    statement = client.post(f'/api/cases/{case}/working-brief/statements', json={
        'request_key': 'previous-context', 'expected_draft_version': 1, 'message': 'The required product is GPUs.'}).json()['statement_id']
    patch = model_proposal(case)
    patch['facts'][0]['sources'] = [{'kind': 'statement', 'id': statement, 'passage': 'The required product is GPUs.'}]
    # An authored saved predecessor row, not a new execution of an old protocol.
    attribution = {'prompt_version': 'goal-first-brief-conversation-v5', 'proposed_patch': patch,
                   'proposed_draft_version': WorkingBrief(repo).projection(case)['draft_version']}
    repo.database.execute('''INSERT INTO agent_conversations
        (id,case_id,agent,request_key,message,reply,source_ids_json,model_json,context_fingerprint,status,created_at,role_contract_version,capability)
        VALUES (?,?,?,?,?,?,?,?,?,'succeeded',?,2,'brief')''', ('turn-authored-predecessor', case, 'lead', 'saved-predecessor',
        'Propose this product requirement.', 'A historical proposal for buyer review.', json_text([statement]), json_text(attribution),
        conversation_fingerprint(repo, case), utc_now()))
    previous = repo.database.fetch_one("SELECT * FROM agent_conversations WHERE id='turn-authored-predecessor'")
    client.app.state.flow.model = ReplayModelService({'agent_conversation': {'reply': 'The saved proposal remains available for review.', 'source_ids': [statement]}})
    result = client.post(f'/api/cases/{case}/agents/brief/conversation', json={
        'message': 'Summarize the saved proposal.', 'request_key': 'current-summary'})
    assert result.status_code == 200 and result.json()['status'] == 'succeeded', result.text
    assert repo.database.fetch_one("SELECT * FROM agent_conversations WHERE id='turn-authored-predecessor'") == previous
    saved = next(t for t in client.get(f'/api/cases/{case}').json()['agent_conversations'] if t['id'] == previous['id'])
    assert saved['model'] == attribution
    state = client.get(f'/api/cases/{case}/working-brief').json()
    assert state['facts'] == [] and state['confirmed_requirement_version'] is None
    applied = client.patch(f'/api/cases/{case}/working-brief', json={**saved['model']['proposed_patch'],
        'request_key': 'explicit-previous-apply', 'expected_draft_version': saved['model']['proposed_draft_version']})
    assert applied.status_code == 200, applied.text
    state = client.get(f'/api/cases/{case}/working-brief').json()
    assert state['facts'][0]['sources'][0]['id'] == statement and state['facts'][0]['state'] == 'proposed'
    assert state['confirmed_requirement_version'] is None


def test_explicit_preparation_still_reads_every_saved_statement_and_selected_document(client):
    from test_goal_first_intake import enable, create, model_proposal, prepare
    enable(client); case = create(client, attachments=1)['id']; repo = client.app.state.repository
    document = client.post(f'/api/cases/{case}/documents?request_key=selected-source', files={
        'file': ('authored.txt', b'The requested delivery term is DDP.', 'text/plain')}).json()
    state = client.get(f'/api/cases/{case}/working-brief').json()
    settled = client.post(f'/api/cases/{case}/working-brief/inputs/finalize', json={
        'request_key': 'settled-source', 'expected_draft_version': state['draft_version'], 'expected_input_version': state['input_version'],
        'document_ids': [document['id']]})
    assert settled.status_code == 200, settled.text
    statements = []
    for index, body in enumerate(['Installation is required.', 'Budget remains undecided.']):
        state = client.get(f'/api/cases/{case}/working-brief').json()
        statement = client.post(f'/api/cases/{case}/working-brief/statements', json={
            'request_key': f'saved-context-{index}', 'expected_draft_version': state['draft_version'], 'message': body}).json()
        statements.append((statement['statement_id'], body))
    requests = []
    class ObservedReplay(ReplayModelService):
        def complete(self, request):
            requests.append(request)
            return super().complete(request)
    client.app.state.flow.model = ObservedReplay({'intake': model_proposal(case)})
    assert not requests
    result = prepare(client, case)
    assert result.status_code == 200 and result.json()['status'] == 'succeeded', result.text
    assert len(requests) == 1 and requests[0].task == 'intake' and requests[0].prompt_version == 'goal-first-brief-v22-exact-money'
    context = json.loads(requests[0].prompt.split('\n', 1)[1])
    assert {(s['id'], s['passage']) for s in context['sources'] if s['kind'] == 'statement'} == set(statements)
    assert any(s['kind'] == 'document' and s['id'] == document['id'] and s['passage'] == 'The requested delivery term is DDP.' for s in context['sources'])
    state = client.get(f'/api/cases/{case}/working-brief').json()
    assert state['facts'][0]['state'] == 'proposed' and state['confirmed_requirement_version'] is None


@pytest.mark.parametrize('text_size', [48000,65000])
def test_preparation_preserves_full_document_across_packets(client, text_size):
    from test_goal_first_intake import enable, create, model_proposal, prepare
    enable(client); case = create(client, attachments=1)['id']
    text = 'A' * text_size
    response = client.post(f'/api/cases/{case}/documents?request_key=long-source', files={
        'file': ('constructed.txt', text.encode(), 'text/plain')})
    assert response.status_code == 201, response.text
    document = response.json()
    state = client.get(f'/api/cases/{case}/working-brief').json()
    settled = client.post(f'/api/cases/{case}/working-brief/inputs/finalize', json={
        'request_key': 'settle-long-source', 'expected_draft_version': state['draft_version'],
        'expected_input_version': state['input_version'], 'document_ids': [document['id']]})
    assert settled.status_code == 200, settled.text
    requests = []
    class ObservedReplay(ReplayModelService):
        def complete(self, request):
            requests.append(request)
            packet=json.loads(request.prompt.rsplit('\n',1)[1])
            result=super().complete(request)
            return replace(result,content={'facts':model_proposal(case)['facts'] if len(requests)==1 else [],
                'questions':[], 'reviewed_segments':[packet['segment_id']]})
    client.app.state.flow.model = ObservedReplay({'intake': model_proposal(case)})
    result = prepare(client, case)
    assert result.status_code == 200 and result.json()['status'] == 'succeeded', result.text
    assert len(requests) == 1+(text_size+3999)//4000
    contexts=[json.loads(r.prompt.rsplit('\n',1)[1]) for r in requests]
    assert ''.join(c['text'] for c in contexts if c['sources'][-1]['id']==document['id']) == text
    state=client.get(f'/api/cases/{case}/working-brief').json()
    assert state['confirmed_requirement_version'] is None
    assert state['preparations'][0]['result']['text_traversal_complete'] is True
