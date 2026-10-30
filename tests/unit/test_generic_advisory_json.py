"""Generic v6 IFM syntax transport, exact citations and optional title custody."""
from dataclasses import replace
from io import BytesIO
import json

import pytest

from conftest import create_case
from saqr.controls.operations import RuntimeControl, acting_as
from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.providers.transport import read_stream
from saqr.model_service.service import AccountedModelService, ModelUnavailable
from saqr.workflows.agent_conversation import conversation_request, converse
from saqr.workflows.conversation_title import with_conversation_title


def request(repository, *, agent='qualification', title=False):
    case = create_case(repository)
    req, _ = conversation_request(repository, case, agent, 'Explain what evidence is missing', None)
    req = replace(req, prompt_version='agent-conversation-v6')
    return with_conversation_title(req) if title else req


def provider(model_id='IFM/K2-Horizon-375B-A23B'):
    return module.OpenAICompatibleProvider(base_url='https://fixture.invalid', api_key='offline', model_id=model_id)


def transport_fixture(monkeypatch, raw, *, reported=True):
    sent, captured = [], []
    class Response(BytesIO): status = 200; headers = {}
    def transport(http_request, *, timeout):
        sent.append((json.loads(http_request.data), timeout))
        events = [{'choices': [{'index': 0, 'delta': {'content': raw}, 'finish_reason': 'stop'}]}]
        if reported:
            events.append({'choices': [], 'usage': {'prompt_tokens': 31, 'completion_tokens': 47, 'total_tokens': 78}})
        wire = ''.join('data: ' + json.dumps(event) + '\n\n' for event in events) + 'data: [DONE]\n\n'
        return Response(json.dumps(read_stream(Response(wire.encode()), lambda _: None)).encode())
    monkeypatch.setattr(module, 'urlopen', transport)
    return sent, captured


@pytest.mark.parametrize('agent', ['brief', 'qualification', 'outreach', 'comparison'])
@pytest.mark.parametrize('title', [False, True])
def test_exact_generic_v6_roles_use_json_terminal_usage_low_and_original_bounds(repository, agent, title):
    req = request(repository, agent=agent, title=title)
    body = provider().request_body(req)
    assert req.prompt_version == 'agent-conversation-v6' + ('-title-v1' if title else '')
    assert body['stream'] is True and body['stream_options'] == {'include_usage': True}
    assert body['response_format'] == {'type': 'json_object'} and body['chat_template_kwargs'] == {'reasoning_effort': 'low'}
    assert body['max_tokens'] == req.max_output_tokens == 1024 and req.timeout_seconds == 35
    assert json.loads(body['messages'][0]['content'].split(': ', 1)[1]) == req.response_schema
    assert body['messages'][1]['content'] == req.prompt


@pytest.mark.parametrize('changes', [
    {'prompt_version': 'agent-conversation-v4'}, {'prompt_version': 'agent-conversation-v4-title-v1'},
    {'prompt_version': 'agent-conversation-v8'}, {'task': 'intake'}, {'agent': 'research'}, {'agent': 'unknown'},
])
def test_generic_route_cannot_change_legacy_other_tasks_or_roles(repository, changes):
    if 'agent' in changes or 'task' in changes:
        with pytest.raises(ValueError): replace(request(repository), **changes)
        return
    req = replace(request(repository), **changes)
    body = provider().request_body(req)
    assert not provider()._generic_advisory_json_request(req)
    assert 'stream' not in body and 'stream_options' not in body
    assert body['response_format']['type'] == 'json_schema' and 'chat_template_kwargs' not in body


def test_other_provider_request_is_unchanged(repository):
    body = provider('other-model').request_body(request(repository))
    assert body['response_format'] == {'type': 'json_object'} and 'stream' not in body
    assert 'chat_template_kwargs' not in body and body['temperature'] == 0


@pytest.mark.parametrize('defect', [None, 'unknown_source', 'duplicate_source', 'missing_reply', 'extra_field', 'unexpected_title', 'truncated', 'duplicate_key'])
def test_full_substantive_contract_stays_strict_and_preserves_terminal_usage(repository, monkeypatch, defect):
    req = request(repository)
    # This authored provider packet declares one exact source ID; no mapping is inferred.
    source = 'source-authored'
    schema = {**req.response_schema, 'properties': {**req.response_schema['properties'],
        'source_ids': {'type': 'array', 'items': {'type': 'string', 'enum': [source]}, 'maxItems': 20, 'uniqueItems': True}}}
    req = replace(req, response_schema=schema)
    body = {'reply': 'The recorded evidence is still incomplete.', 'source_ids': [source]}
    if defect == 'unknown_source': body['source_ids'] = ['a-requirement-key']
    elif defect == 'duplicate_source': body['source_ids'] = [source, source]
    elif defect == 'missing_reply': del body['reply']
    elif defect == 'extra_field': body['silently_qualify'] = True
    elif defect == 'unexpected_title': body['conversation_title'] = 'Unrequested metadata'
    raw = json.dumps(body)
    if defect == 'truncated': raw = raw[:-1]
    elif defect == 'duplicate_key': raw = '{"reply":"One","reply":"Two","source_ids":[]}'
    sent, captured = transport_fixture(monkeypatch, raw)
    run = lambda: provider()._complete(req, capture_usage=lambda value, **kwargs: captured.append(value))
    if defect is None: assert run().content == body
    else:
        with pytest.raises(ModelUnavailable) as failed: run()
        assert failed.value.attribution['input_units'] == 31 and failed.value.attribution['output_units'] == 47
    assert len(sent) == len(captured) == 1 and captured[0]['provider_total_units'] == 78


@pytest.mark.parametrize('metadata', ['missing', None, 'x', '<script>invalid display title</script>'])
def test_requested_title_is_preserved_as_optional_metadata_without_weakening_substantive_fields(repository, monkeypatch, metadata):
    req = request(repository, title=True)
    body = {'reply': 'Which requirement needs evidence?', 'source_ids': []}
    if metadata != 'missing': body['conversation_title'] = metadata
    sent, captured = transport_fixture(monkeypatch, json.dumps(body))
    result = provider()._complete(req, capture_usage=lambda value, **kwargs: captured.append(value))
    assert result.content == body and len(sent) == len(captured) == 1


def test_requested_title_fallback_cannot_hide_an_unknown_substantive_field(repository, monkeypatch):
    req = request(repository, title=True)
    sent, captured = transport_fixture(monkeypatch, json.dumps({
        'reply': 'Advice remains proposed.', 'source_ids': [], 'conversation_title': None, 'approve_purchase': True}))
    with pytest.raises(ModelUnavailable):
        provider()._complete(req, capture_usage=lambda value, **kwargs: captured.append(value))
    assert len(sent) == len(captured) == 1 and captured[0]['input_units'] == 31 and captured[0]['output_units'] == 47


def test_unreported_terminal_usage_remains_unknown(repository, monkeypatch):
    sent, captured = transport_fixture(monkeypatch, '{"reply":"Which requirement needs evidence?","source_ids":[]}', reported=False)
    response = provider()._complete(request(repository), capture_usage=lambda value, **kwargs: captured.append(value))
    assert response.input_units is None and response.output_units is None and len(sent) == len(captured) == 1


@pytest.mark.parametrize('metadata', ['missing', None, 'x', 'A useful purchasing title'])
def test_native_generic_title_fallback_saves_valid_advice_and_exact_usage_once(repository, monkeypatch, metadata):
    from test_conversation_titles import new_task, MESSAGE
    from test_course_runtime_controls import owner
    case = new_task(repository, agent='qualification')
    actor = owner(repository, case)
    for name in ('SAQR_MODEL_INPUT_AED_PER_MILLION', 'SAQR_MODEL_OUTPUT_AED_PER_MILLION'):
        monkeypatch.setenv(name, '0')
    body = {'reply': 'Which product specification needs confirmation?', 'source_ids': []}
    if metadata != 'missing': body['conversation_title'] = metadata
    sent, _ = transport_fixture(monkeypatch, json.dumps(body))
    model = AccountedModelService(repository, provider())
    RuntimeControl(repository.database).control()
    payload = {'message': MESSAGE, 'request_key': 'one-generic-v5'}
    with acting_as(actor):
        turn = converse(repository, model, case, 'qualification', payload)
        assert converse(repository, model, case, 'qualification', payload)['id'] == turn['id']
    assert turn['status'] == 'succeeded' and turn['reply'] == body['reply'] and len(sent) == 1
    assert repository.require_case(case)['title'] == (metadata if metadata == 'A useful purchasing title' else MESSAGE)
    rows = repository.database.fetch_all('SELECT input_units,output_units,usage_state,usage_receipt_sha256 FROM model_calls WHERE case_id=?', (case,))
    assert len(rows) == 1 and rows[0]['input_units'] == 31 and rows[0]['output_units'] == 47
    assert rows[0]['usage_state'] == 'reported' and rows[0]['usage_receipt_sha256']
