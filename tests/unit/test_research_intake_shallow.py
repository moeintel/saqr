"""Exact shallow intake wire, complete native constraints and retained usage."""
from copy import deepcopy
from dataclasses import replace
from io import BytesIO
import json

import pytest

from saqr.model_service.providers.openai_compatible import _local_response_schema
from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.providers.transport import read_stream
from test_research_intake_json import ANSWER, provider, request as versioned_request

def request(*, title=False, historical=True):
    result = versioned_request(title=title, historical=historical)
    return result if historical else replace(result, prompt_version="research-intake-v4-fact-roles" + ("-title-v1" if title else ""))


@pytest.mark.parametrize('title', [False, True])
def test_v4_declares_the_same_native_constraints_without_refs_or_invalid_annotations(title):
    current = request(title=title, historical=False)
    previous = request(title=title)
    assert current.prompt_version == 'research-intake-v4-fact-roles' + ('-title-v1' if title else '')
    assert current.prompt == previous.prompt
    assert (current.max_output_tokens, current.timeout_seconds, current.reasoning_effort) == (1800, 30, 'low')
    detail = current.response_schema['properties']['known_details']['items']
    assert set(detail['required']) == {'label', 'value', 'passage', 'role'}
    assert detail['properties']['role'] == {'type': 'string', 'enum': [
        'buyer_fact', 'buyer_unknown', 'research_instruction', 'supplier_requirement']}
    for text in ('$defs', '$ref', '"default"', '"title"', 'unclassified'):
        assert text not in json.dumps(current.response_schema)
    body = provider().request_body(current)
    assert body['stream'] is True and body['stream_options'] == {'include_usage': True}
    assert body['response_format'] == {'type': 'json_schema', 'json_schema': {
        'name': 'saqr_response', 'strict': True, 'schema': current.response_schema}}
    assert json.loads(body['messages'][0]['content'].split(': ', 1)[1]) == current.response_schema
    assert body['messages'][1]['content'] == current.prompt
    assert body['chat_template_kwargs'] == {'reasoning_effort': 'low'}
    assert body['temperature'] == 1.0 and body['top_p'] == .95


@pytest.mark.parametrize('defect', [None, 'minimal', 'other_role', 'missing_goal', 'short_goal',
    'missing_role', 'unclassified', 'null_role', 'extra_field', 'extra_detail', 'too_many_details',
    'short_label', 'long_value', 'empty_passage', 'invalid_mode', 'too_many_questions', 'too_many_unknowns'])
def test_shallow_and_retained_full_schemas_accept_exactly_the_same_payloads(defect):
    content = deepcopy(ANSWER)
    if defect == 'minimal': content = {'goal': ANSWER['goal']}
    elif defect == 'other_role': content['known_details'][0]['role'] = 'research_instruction'
    elif defect == 'missing_goal': del content['goal']
    elif defect == 'short_goal': content['goal'] = 'short'
    elif defect == 'missing_role': del content['known_details'][0]['role']
    elif defect == 'unclassified': content['known_details'][0]['role'] = 'unclassified'
    elif defect == 'null_role': content['known_details'][0]['role'] = None
    elif defect == 'extra_field': content['start_search'] = True
    elif defect == 'extra_detail': content['known_details'][0]['supplier_passed'] = True
    elif defect == 'too_many_details': content['known_details'] *= 13
    elif defect == 'short_label': content['known_details'][0]['label'] = 'x'
    elif defect == 'long_value': content['known_details'][0]['value'] = 'x' * 241
    elif defect == 'empty_passage': content['known_details'][0]['passage'] = ''
    elif defect == 'invalid_mode': content['mode'] = 'collect'
    elif defect == 'too_many_questions': content['questions'] = ['One?', 'Two?', 'Three?']
    elif defect == 'too_many_unknowns': content['unknowns'] = ['Unknown'] * 11
    old = _local_response_schema(request().response_schema)
    current = _local_response_schema(request(historical=False).response_schema)
    expected = defect in (None, 'minimal', 'other_role')
    assert old.is_valid(content) == current.is_valid(content) == expected


@pytest.mark.parametrize('changes', [
    {'agent': 'brief'}, {'agent': 'unknown'}, {'task': 'agent_conversation'},
    {'prompt_version': 'research-intake-v6-fact-roles'},
])
def test_v4_streamed_schema_requires_its_exact_task_role_and_version(changes):
    if 'agent' in changes:
        with pytest.raises(ValueError): replace(request(historical=False), **changes)
        return
    current = replace(request(historical=False), **changes)
    selected = provider()
    assert not selected._research_intake_schema_request(current)
    body = selected.request_body(current)
    assert 'stream' not in body and 'stream_options' not in body


def test_v3_and_other_providers_keep_their_previous_wire():
    previous = request()
    old_body = provider().request_body(previous)
    assert old_body['response_format'] == {'type': 'json_object'}
    assert old_body['stream_options'] == {'include_usage': True}
    assert json.loads(old_body['messages'][0]['content'].split(': ', 1)[1]) == previous.response_schema
    other = provider('other-model').request_body(request(historical=False))
    assert other['response_format'] == {'type': 'json_object'}
    assert 'stream' not in other and 'stream_options' not in other


@pytest.mark.parametrize('reported', [False, True])
@pytest.mark.parametrize('defect', [None, 'missing_role', 'unknown_role', 'extra_field',
    'truncated', 'duplicate_key', 'length'])
def test_v4_preserves_terminal_usage_on_success_or_rejection_without_an_extra_request(monkeypatch, reported, defect):
    answer = deepcopy(ANSWER)
    if defect == 'missing_role': del answer['known_details'][0]['role']
    elif defect == 'unknown_role': answer['known_details'][0]['role'] = 'unclassified'
    elif defect == 'extra_field': answer['start_search'] = True
    raw = json.dumps(answer)
    if defect == 'truncated': raw = raw[:-1]
    elif defect == 'duplicate_key': raw = '{"goal":"Original goal","goal":"Duplicate goal"}'
    sent, captured = [], []
    output = 32768 if defect == 'length' else 47

    class Response(BytesIO):
        status = 200
        headers = {'x-request-id': 'authored-shallow-intake'}

    def transport(http_request, *, timeout):
        sent.append((json.loads(http_request.data), timeout))
        events = [{'choices': [{'index': 0,
            'delta': {'reasoning_content': 'Authored bounded reasoning'} if defect == 'length' else {'content': raw},
            'finish_reason': 'length' if defect == 'length' else 'stop'}]}]
        if reported:
            events.append({'choices': [], 'usage': {'prompt_tokens': 31, 'completion_tokens': output,
                'total_tokens': 31 + output, 'completion_tokens_details': {
                    'reasoning_tokens': output if defect == 'length' else 9}}})
        wire = ''.join('data: ' + json.dumps(item) + '\n\n' for item in events) + 'data: [DONE]\n\n'
        return Response(json.dumps(read_stream(Response(wire.encode()), lambda _: None)).encode())

    monkeypatch.setattr(module, 'urlopen', transport)
    current = replace(request(historical=False), max_output_tokens=32768, timeout_seconds=60)
    run = lambda: provider()._complete(current, capture_usage=lambda value, **kwargs: captured.append(value))
    if defect is None:
        response = run()
        assert response.content == answer
        assert response.input_units == (31 if reported else None)
        assert response.output_units == (output if reported else None)
    else:
        with pytest.raises(module.ModelUnavailable) as failed:
            run()
        assert failed.value.attribution['input_units'] == (31 if reported else None)
        assert failed.value.attribution['output_units'] == (output if reported else None)
        assert failed.value.attribution['finish_reason'] == ('length' if defect == 'length' else 'stop')
    assert len(sent) == len(captured) == 1
    assert sent[0][0]['response_format']['type'] == 'json_schema' and sent[0][1] == 60
    assert captured[0]['provider_total_units'] == (31 + output if reported else None)


@pytest.mark.parametrize('title_value, accepted', [('A clear research request', True), (None, False)])
def test_v4_title_metadata_retains_the_complete_requested_schema(monkeypatch, title_value, accepted):
    answer = {**ANSWER, 'conversation_title': title_value}
    sent, captured = [], []

    class Response(BytesIO):
        status = 200
        headers = {}

    def transport(http_request, *, timeout):
        sent.append(json.loads(http_request.data))
        return Response(json.dumps({'choices': [{'message': {'content': json.dumps(answer)}, 'finish_reason': 'stop'}],
            'usage': {'prompt_tokens': 31, 'completion_tokens': 47}}).encode())

    monkeypatch.setattr(module, 'urlopen', transport)
    run = lambda: provider()._complete(request(title=True, historical=False), capture_usage=lambda value, **kwargs: captured.append(value))
    if accepted: assert run().content == answer
    else:
        with pytest.raises(module.ModelUnavailable): run()
    assert len(sent) == len(captured) == 1
