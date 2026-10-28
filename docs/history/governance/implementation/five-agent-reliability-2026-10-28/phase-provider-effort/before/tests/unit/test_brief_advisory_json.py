"""Brief v5 advisory canonical syntax and unchanged native source custody."""
from dataclasses import replace
from io import BytesIO
import json

import pytest

from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.providers.transport import read_stream
from saqr.model_service.service import ModelResponse, ReplayModelService
from saqr.workflows.agent_conversation import conversation_request
from saqr.workflows.conversation_title import with_conversation_title
from saqr.workflows.goal_first import BriefProposal


def case_request(client, *, title=False, historical=True):
    from test_goal_first_intake import enable, create
    enable(client)
    case = create(client)['id']
    request, allowed = conversation_request(client.app.state.repository, case, 'brief', 'Help clarify this purchase', None)
    assert request.prompt_version == 'goal-first-brief-conversation-v6'
    if historical:
        # Bind this predecessor fixture to its complete original proposal wire.
        proposal = BriefProposal.model_json_schema()
        schema = {**request.response_schema, '$defs': proposal.pop('$defs', {}),
            'properties': {**request.response_schema['properties'], 'proposed_patch': {'anyOf': [proposal, {'type': 'null'}]}}}
        prompt = request.prompt.split('\nFor this goal-first case', 1)[0] + (
            '\nFor this goal-first case, a concrete brief amendment belongs only in proposed_patch (otherwise null). '
            'Quote the original goal using source kind goal and this case ID, or a retained buyer_statement using kind statement and its native ID. '
            'Use exact supplied passages. Never confirm or apply a patch, grant authority, or treat a conversational yes as permission. '
            'The buyer reviews and applies proposals separately.')
        request = replace(request, response_schema=schema, prompt_version='goal-first-brief-conversation-v5', prompt=prompt)
    return case, with_conversation_title(request) if title else request, allowed


def provider():
    return module.OpenAICompatibleProvider(base_url='https://fixture.invalid', api_key='offline', model_id='IFM/K2-Horizon-375B-A23B')


def stream_transport(monkeypatch, content, *, reported=True):
    sent, captured = [], []

    class Response(BytesIO):
        status = 200
        headers = {'x-request-id': 'authored-advisory-request'}

    def transport(http_request, *, timeout):
        sent.append((json.loads(http_request.data), timeout))
        events = [{'id': 'authored-advisory-response', 'choices': [
            {'index': 0, 'delta': {'content': content}, 'finish_reason': 'stop'}]}]
        if reported:
            events.append({'choices': [], 'usage': {'prompt_tokens': 31, 'completion_tokens': 47,
                'total_tokens': 78, 'completion_tokens_details': {'reasoning_tokens': 9}}})
        raw = ''.join('data: ' + json.dumps(event) + '\n\n' for event in events) + 'data: [DONE]\n\n'
        return Response(json.dumps(read_stream(Response(raw.encode()), lambda _: None)).encode())

    monkeypatch.setattr(module, 'urlopen', transport)
    return sent, captured


@pytest.mark.parametrize('title', [False, True])
def test_exact_v5_advisory_declares_canonical_syntax_full_schema_and_finite_original_bounds(client, title):
    case, request, allowed = case_request(client, title=title)
    body = provider().request_body(request)
    assert allowed == {case}
    assert body['response_format'] == {'type': 'json_object'}
    assert body['stream'] is True and body['stream_options'] == {'include_usage': True}
    assert body['max_tokens'] == request.max_output_tokens == 4096 and request.timeout_seconds == 120
    assert body['chat_template_kwargs'] == {'reasoning_effort': 'low'}
    assert json.loads(body['messages'][0]['content'].split(': ', 1)[1]) == request.response_schema
    assert body['messages'][1]['content'] == request.prompt
    assert json.loads(request.prompt.split('\n', 1)[1].split('\nFor this goal-first case', 1)[0])['case']['allowed_citation_ids'] == [case]
    assert 'do not establish supplier capability' in request.prompt
    assert request.prompt_version.endswith('-title-v1') is title
    assert not provider()._brief_records_request(request)


@pytest.mark.parametrize('defect', [None, 'truncated', 'records', 'extra_field', 'duplicate_key',
    'missing_reply', 'unknown_source', 'duplicate_source', 'invalid_source_type', 'malformed_patch'])
def test_v5_rejects_malformed_canonical_advice_and_retains_terminal_usage_once(client, monkeypatch, defect):
    case, request, _ = case_request(client)
    content = {'reply': 'Your goal describes the purchase. Which product details matter?', 'source_ids': [case], 'proposed_patch': None}
    raw = json.dumps(content)
    if defect == 'truncated': raw = raw[:-1]
    elif defect == 'records': raw = '{"record":"reply","reply":"Advice","source_ids":[]}\n{"record":"proposal","present":false}\n{"record":"end"}'
    elif defect == 'extra_field': raw = json.dumps(content | {'approve_purchase': True})
    elif defect == 'duplicate_key': raw = '{"reply":"One","reply":"Two","source_ids":[]}'
    elif defect == 'missing_reply': raw = '{"source_ids":[],"proposed_patch":null}'
    elif defect == 'unknown_source': raw = json.dumps(content | {'source_ids': ['product_requirement_key']})
    elif defect == 'duplicate_source': raw = json.dumps(content | {'source_ids': [case, case]})
    elif defect == 'invalid_source_type': raw = json.dumps(content | {'source_ids': [True]})
    elif defect == 'malformed_patch': raw = json.dumps(content | {'proposed_patch': {'facts': True}})
    sent, captured = stream_transport(monkeypatch, raw)
    run = lambda: provider()._complete(request, capture_usage=lambda value, **kwargs: captured.append(value))
    if defect is None:
        result = run()
        assert result.content == content and result.input_units == 31 and result.output_units == 47
    else:
        with pytest.raises(module.ModelUnavailable) as failed:
            run()
        assert failed.value.attribution['input_units'] == 31 and failed.value.attribution['output_units'] == 47
        assert failed.value.attribution['finish_reason'] == 'stop'
    assert len(sent) == len(captured) == 1
    assert captured[0]['provider_total_units'] == 78 and captured[0]['reasoning_units'] == 9
    assert sent[0][1] == 120


@pytest.mark.parametrize('title_value, accepted', [('A clear GPU brief', True), (None, False), ('x', False)])
def test_exact_title_derivative_keeps_its_declared_complete_schema(client, monkeypatch, title_value, accepted):
    _, request, _ = case_request(client, title=True)
    content = {'reply': 'Which GPU specification matters?', 'source_ids': [], 'proposed_patch': None,
               'conversation_title': title_value}
    sent, captured = stream_transport(monkeypatch, json.dumps(content))
    run = lambda: provider()._complete(request, capture_usage=lambda value, **kwargs: captured.append(value))
    if accepted:
        assert run().content == content
    else:
        with pytest.raises(module.ModelUnavailable): run()
    assert len(sent) == len(captured) == 1


def test_requested_but_missing_advisory_usage_stays_unknown_without_an_extra_request(client, monkeypatch):
    _, request, _ = case_request(client)
    sent, captured = stream_transport(monkeypatch, '{"reply":"Which product detail matters?","source_ids":[],"proposed_patch":null}', reported=False)
    result = provider()._complete(request, capture_usage=lambda value, **kwargs: captured.append(value))
    assert result.input_units is None and result.output_units is None and result.provider_total_units is None
    assert len(sent) == len(captured) == 1


@pytest.mark.parametrize('title', [False, True])
def test_previous_v3_advisory_record_wire_remains_exact(client, title):
    from dataclasses import replace
    _, request, _ = case_request(client, title=title)
    request = replace(request, prompt_version='goal-first-brief-conversation-v3' + ('-title-v1' if title else ''))
    body = provider().request_body(request)
    assert 'response_format' not in body and body['stream_options'] == {'include_usage': True}
    assert 'Last row MUST be exactly' in body['messages'][0]['content']
    assert provider()._brief_records_request(request) and not provider()._brief_json_request(request)


@pytest.mark.parametrize('citation, expected', [('goal', 'succeeded'), ('statement', 'succeeded'),
    ('unknown_fact_key', 'failed'), ('duplicate_goal', 'failed')])
def test_native_v6_citations_keep_exact_goal_and_statement_ids_without_repair_or_implicit_patch(client, citation, expected):
    case, _, _ = case_request(client, historical=False)
    repository = client.app.state.repository
    statement = client.post(f'/api/cases/{case}/working-brief/statements', json={
        'request_key': 'advisory-context', 'expected_draft_version': 1,
        'message': 'The required product is GPUs.',
    }).json()['statement_id']
    sources = {'goal': [case], 'statement': [statement], 'unknown_fact_key': ['product'], 'duplicate_goal': [case, case]}[citation]
    body = {'reply': 'The saved buyer message describes the proposed product requirement.', 'source_ids': sources}

    class ObservedReplay(ReplayModelService):
        calls = 0
        def complete(self, request):
            self.calls += 1
            assert request.prompt_version == 'goal-first-brief-conversation-v6'
            return ModelResponse(body, 'development_replay', 'advisory-fixture', '1', 1, 11, 7)

    model = ObservedReplay({})
    client.app.state.flow.model = model
    before = client.get(f'/api/cases/{case}/working-brief').json()
    payload = {'message': 'Help with the product requirement.', 'request_key': 'native-advisory'}
    url = f'/api/cases/{case}/agents/brief/conversation'
    result = client.post(url, json=payload)
    assert result.status_code == 200 and result.json()['status'] == expected, result.text
    turn = result.json()
    if expected == 'succeeded':
        assert turn['source_ids'] == sources and 'proposed_patch' not in turn['model']
    else:
        assert not turn['reply'] and not turn['source_ids'] and 'unavailable source' in turn['error']
    assert client.post(url, json=payload).json()['id'] == turn['id'] and model.calls == 1
    after = client.get(f'/api/cases/{case}/working-brief').json()
    assert after['facts'] == before['facts'] and after['confirmed_requirement_version'] is None
    calls = repository.database.fetch_all('SELECT input_units,output_units,status FROM model_calls WHERE case_id=?', (case,))
    assert calls == [{'input_units': 11, 'output_units': 7, 'status': expected}]
