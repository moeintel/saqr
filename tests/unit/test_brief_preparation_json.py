"""Exact v6 preparation syntax contract; all response bytes are authored fixtures."""
from io import BytesIO
import json

import pytest

from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.providers.transport import read_stream
from saqr.model_service.service import ModelRequest, ModelUnavailable
from saqr.workflows.goal_first import PreparationProposal


def request(**changes):
    values = dict(task='intake', prompt='Source office chairs; no live actions.', agent='brief',
        response_schema=PreparationProposal.model_json_schema(), prompt_version='goal-first-brief-v6',
        max_output_tokens=32768, timeout_seconds=120, reasoning_effort='low')
    return ModelRequest(**(values | changes))


def provider(model_id='IFM/K2-Horizon-375B-A23B'):
    return module.OpenAICompatibleProvider(base_url='https://fixture.invalid', api_key='offline', model_id=model_id)


def canonical():
    return PreparationProposal.model_validate({'facts': [{
        'key': 'product', 'label': 'Product', 'role': 'buyer_fact', 'value': 'office chairs',
        'origin': 'buyer_statement', 'sources': [{'kind': 'goal', 'id': 'case-authored', 'passage': 'Source office chairs'}],
    }], 'questions': []}).model_dump(mode='json')


def stream_transport(monkeypatch, content, *, reported=True):
    sent, captured = [], []

    class Response(BytesIO):
        status = 200
        headers = {'x-request-id': 'authored-v6-request'}

    def transport(http_request, *, timeout):
        sent.append((json.loads(http_request.data), timeout))
        events = [{'id': 'authored-v6-response', 'choices': [
            {'index': 0, 'delta': {'content': content}, 'finish_reason': 'stop'}]}]
        if reported:
            events.append({'choices': [], 'usage': {'prompt_tokens': 31, 'completion_tokens': 47,
                'total_tokens': 78, 'completion_tokens_details': {'reasoning_tokens': 9}}})
        raw = ''.join('data: ' + json.dumps(event) + '\n\n' for event in events) + 'data: [DONE]\n\n'
        payload = read_stream(Response(raw.encode()), lambda _: None)
        return Response(json.dumps(payload).encode())

    monkeypatch.setattr(module, 'urlopen', transport)
    return sent, captured


def test_exact_v6_preparation_declares_canonical_json_and_the_full_original_contract():
    req = request()
    body = provider().request_body(req)
    assert body['response_format'] == {'type': 'json_object'}
    assert body['stream'] is True and body['stream_options'] == {'include_usage': True}
    assert body['max_tokens'] == req.max_output_tokens == 32768 and req.timeout_seconds == 120
    assert body['chat_template_kwargs'] == {'reasoning_effort': 'low'}
    assert json.loads(body['messages'][0]['content'].split(': ', 1)[1]) == req.response_schema
    assert body['messages'][1]['content'] == req.prompt
    assert not provider()._brief_records_request(req)


@pytest.mark.parametrize('defect', [None, 'truncated', 'records', 'extra_field', 'duplicate_key',
    'malformed_fact', 'nonfinite', 'invented_identity', 'invalid_source_kind'])
def test_v6_accepts_only_complete_canonical_schema_and_captures_terminal_usage_before_rejection(monkeypatch, defect):
    proposal = canonical()
    content = json.dumps(proposal)
    if defect == 'truncated': content = content[:-1]
    elif defect == 'records': content = '{"record":"end"}'
    elif defect == 'extra_field': content = json.dumps(proposal | {'approve_purchase': True})
    elif defect == 'duplicate_key': content = '{"facts":[],"facts":[],"questions":[]}'
    elif defect == 'malformed_fact': content = '{"facts":[true],"questions":[]}'
    elif defect == 'nonfinite': content = '{"facts":NaN,"questions":[]}'
    elif defect == 'invented_identity':
        proposal['facts'][0]['id'] = 'fact-invented'
        content = json.dumps(proposal)
    elif defect == 'invalid_source_kind':
        proposal['facts'][0]['sources'][0]['kind'] = 'invented-source'
        content = json.dumps(proposal)
    sent, captured = stream_transport(monkeypatch, content)

    def run():
        return provider()._complete(request(), capture_usage=lambda value, **kwargs: captured.append(value))

    if defect is None:
        result = run()
        assert result.content == proposal
        assert result.input_units == 31 and result.output_units == 47 and result.reasoning_units == 9
        assert result.provider_total_units == 78 and result.finish_reason == 'stop'
    else:
        with pytest.raises(ModelUnavailable) as failure:
            run()
        assert failure.value.attribution['input_units'] == 31 and failure.value.attribution['output_units'] == 47
        assert failure.value.attribution['reasoning_units'] == 9 and failure.value.attribution['finish_reason'] == 'stop'
    assert len(sent) == len(captured) == 1
    assert captured[0]['input_units'] == 31 and captured[0]['output_units'] == 47
    assert sent[0][0]['response_format'] == {'type': 'json_object'} and sent[0][1] == 120


def test_v6_missing_terminal_usage_stays_unknown_without_an_extra_request(monkeypatch):
    sent, captured = stream_transport(monkeypatch, json.dumps(canonical()), reported=False)
    result = provider()._complete(request(), capture_usage=lambda value, **kwargs: captured.append(value))
    assert result.content == canonical()
    assert result.input_units is None and result.output_units is None and result.provider_total_units is None
    assert len(sent) == len(captured) == 1
    assert captured[0]['input_units'] is None and captured[0]['output_units'] is None


@pytest.mark.parametrize('version', ['goal-first-brief-v4', 'goal-first-brief-v5'])
def test_legacy_record_versions_keep_their_declared_record_wire(version):
    req = request(prompt_version=version)
    body = provider().request_body(req)
    assert body['stream'] is True and body['stream_options'] == {'include_usage': True}
    assert 'response_format' not in body
    assert 'Last row MUST be exactly' in body['messages'][0]['content']
    assert provider()._brief_records_request(req) and not provider()._brief_json_request(req)


@pytest.mark.parametrize('changes', [
    {'agent': 'qualification'}, {'task': 'research_intake'},
    {'task': 'agent_conversation'}, {'prompt_version': 'goal-first-brief-v16'},
])
def test_v6_syntax_mode_cannot_escape_its_exact_role_task_and_version(changes):
    if changes.get('agent') == 'qualification' or changes.get('task') == 'research_intake':
        with pytest.raises(ValueError): request(**changes)
        return
    req = request(**changes)
    body = provider().request_body(req)
    assert not provider()._brief_json_request(req)
    assert 'stream' not in body and 'stream_options' not in body
    assert body['response_format']['type'] == 'json_schema'


def test_v6_does_not_change_other_provider_transport():
    body = provider('other-model').request_body(request(max_output_tokens=4096))
    assert body['response_format'] == {'type': 'json_object'}
    assert body['max_tokens'] == 4096 and 'stream' not in body and 'stream_options' not in body
