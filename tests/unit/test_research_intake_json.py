"""Versioned language-intake transport, isolated from collection and discovery."""
from dataclasses import replace
from io import BytesIO
import json

import pytest

from saqr.integrations.search.replay import ReplaySearchAdapter
from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.providers.transport import read_stream
from saqr.model_service.service import ModelUnavailable, ReplayModelService
from saqr.workflows.market_research import ResearchFlow
from saqr.workflows.research_intake import intake_request
from saqr.contracts.research import ResearchIntake
from saqr.workflows.conversation_title import with_conversation_title


MESSAGE = 'Find two photographers for five hours each in Abu Dhabi.'
ANSWER = {'goal': MESSAGE, 'mode': 'suppliers', 'category_group': 'Marketing & Media',
    'specific_purchase': 'Event photography', 'location': 'Abu Dhabi',
    'known_details': [{'label': 'Crew', 'value': 'two photographers', 'passage': 'two photographers', 'role': 'supplier_requirement'}],
    'questions': [], 'unknowns': ['Event date', 'Budget']}


def request(*, title=False, historical=True):
    result = intake_request('case-authored', {'conversation': [{'role': 'buyer', 'text': MESSAGE}]},
        {'jurisdiction': 'Abu Dhabi'}, categories=['Marketing & Media'])
    if historical:
        # Preserve the exact v3 definition/annotation wire independently of v4.
        schema = ResearchIntake.model_json_schema()
        detail = schema['$defs']['ResearchDetail']
        detail['required'] = [*detail['required'], 'role']
        detail['properties']['role']['enum'] = ['buyer_fact', 'buyer_unknown', 'research_instruction', 'supplier_requirement']
        result = replace(result, response_schema=schema, prompt_version='research-intake-v3-fact-roles')
    return with_conversation_title(result) if title else result


def provider(model_id='IFM/K2-Horizon-375B-A23B'):
    return module.OpenAICompatibleProvider(base_url='https://fixture.invalid', api_key='offline', model_id=model_id)


@pytest.mark.parametrize('title', [False, True])
def test_v3_declares_exact_research_identity_schema_and_canonical_syntax(title):
    req = request(title=title)
    body = provider().request_body(req)
    assert req.task == 'research_intake' and req.agent == 'supplier_intelligence' and req.capability == 'research' and req.reasoning_effort == 'low'
    assert req.prompt_version == 'research-intake-v3-fact-roles' + ('-title-v1' if title else '')
    assert req.max_output_tokens == 1800 and req.timeout_seconds == 30
    assert body['stream'] is True and body['stream_options'] == {'include_usage': True}
    assert body['response_format'] == {'type': 'json_object'}
    assert json.loads(body['messages'][0]['content'].split(': ', 1)[1]) == req.response_schema
    assert body['messages'][1]['content'] == req.prompt and body['chat_template_kwargs'] == {'reasoning_effort': 'low'}
    detail = req.response_schema['$defs']['ResearchDetail']
    assert 'role' in detail['required'] and 'unclassified' not in detail['properties']['role']['enum']


@pytest.mark.parametrize('model_id,expected', [('IFM/K2-Horizon-375B-A23B', (32768, 60)), ('other-model', (1800, 30))])
def test_native_intake_assembly_selects_supported_effort_without_changing_provider_bounds(repository, model_id, expected):
    from conftest import create_case
    case = create_case(repository)
    flow = ResearchFlow(repository, provider(model_id), ReplaySearchAdapter([]))
    req = flow._model_request_native(case, {'pending': {'action': 'intake'}, 'conversation': [{'role': 'buyer', 'text': MESSAGE}]})
    assert (req.max_output_tokens, req.timeout_seconds) == expected
    assert req.reasoning_effort == ('high' if model_id.startswith('IFM/') else 'low')
    if model_id.startswith('IFM/'):
        assert flow.model_reasoning_effort == 'high'  # The planning/review capability itself was not changed.


def test_replay_intake_keeps_its_original_small_bounds(repository):
    from conftest import create_case
    flow = ResearchFlow(repository, ReplayModelService({}), ReplaySearchAdapter([]))
    req = flow._model_request_native(create_case(repository), {'pending': {'action': 'intake'}, 'conversation': []})
    assert (req.max_output_tokens, req.timeout_seconds, req.reasoning_effort) == (1800, 30, 'low')


@pytest.mark.parametrize('changes', [
    {'prompt_version': 'research-intake-v2-fact-roles'}, {'prompt_version': 'research-intake-v2-fact-roles-title-v1'},
    {'prompt_version': 'research-intake-v6-fact-roles'}, {'agent': 'qualification'}, {'agent': 'unknown'}, {'task': 'agent_conversation'},
])
def test_new_intake_syntax_cannot_change_other_versions_roles_or_tasks(changes):
    if 'agent' in changes:
        with pytest.raises(ValueError): replace(request(), **changes)
        return
    req = replace(request(), **changes)
    body = provider().request_body(req)
    assert not provider()._research_intake_json_request(req)
    assert 'stream' not in body and 'stream_options' not in body and body['response_format']['type'] == 'json_schema'


def test_other_provider_transport_is_unchanged():
    body = provider('other-model').request_body(request())
    assert body['response_format'] == {'type': 'json_object'} and 'stream' not in body and 'stream_options' not in body


@pytest.mark.parametrize('defect', [None, 'truncated', 'duplicate_key', 'extra_field', 'missing_role', 'unclassified_role', 'bad_type'])
def test_intake_complete_schema_is_checked_after_terminal_usage_once(monkeypatch, defect):
    answer = json.loads(json.dumps(ANSWER))
    if defect == 'extra_field': answer['start_collection'] = True
    elif defect == 'missing_role': del answer['known_details'][0]['role']
    elif defect == 'unclassified_role': answer['known_details'][0]['role'] = 'unclassified'
    elif defect == 'bad_type': answer['known_details'] = True
    raw = json.dumps(answer)
    if defect == 'truncated': raw = raw[:-1]
    elif defect == 'duplicate_key': raw = '{"goal":"One authored goal","goal":"Another authored goal"}'
    sent, captured = [], []

    class Response(BytesIO): status = 200; headers = {}

    def transport(http_request, *, timeout):
        sent.append(json.loads(http_request.data))
        events = [{'choices': [{'index': 0, 'delta': {'content': raw}, 'finish_reason': 'stop'}]},
            {'choices': [], 'usage': {'prompt_tokens': 13, 'completion_tokens': 21, 'total_tokens': 34}}]
        wire = ''.join('data: ' + json.dumps(event) + '\n\n' for event in events) + 'data: [DONE]\n\n'
        return Response(json.dumps(read_stream(Response(wire.encode()), lambda _: None)).encode())

    monkeypatch.setattr(module, 'urlopen', transport)
    run = lambda: provider()._complete(request(), capture_usage=lambda value, **kwargs: captured.append(value))
    if defect is None:
        assert run().content == answer
    else:
        with pytest.raises(ModelUnavailable) as failed: run()
        assert failed.value.attribution['input_units'] == 13 and failed.value.attribution['output_units'] == 21
    assert len(sent) == len(captured) == 1
    assert captured[0]['provider_total_units'] == 34 and sent[0]['response_format'] == {'type': 'json_object'}


@pytest.mark.parametrize('title_value,accepted', [('Event photography in Abu Dhabi', True), (None, False)])
def test_title_derivative_retains_its_declared_full_contract(monkeypatch, title_value, accepted):
    answer = {**ANSWER, 'conversation_title': title_value}
    sent, captured = [], []
    class Response(BytesIO): status = 200; headers = {}
    def transport(http_request, **kwargs):
        sent.append(json.loads(http_request.data))
        return Response(json.dumps({'choices': [{'message': {'content': json.dumps(answer)}, 'finish_reason': 'stop'}],
            'usage': {'prompt_tokens': 13, 'completion_tokens': 21}}).encode())
    monkeypatch.setattr(module, 'urlopen', transport)
    run = lambda: provider()._complete(request(title=True), capture_usage=lambda value, **kwargs: captured.append(value))
    if accepted: assert run().content == answer
    else:
        with pytest.raises(ModelUnavailable): run()
    assert len(sent) == len(captured) == 1
