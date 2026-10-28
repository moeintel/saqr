"""Supported effort is bound before dispatch; old protocols remain exact."""
from dataclasses import replace
import json

import pytest

from saqr.integrations.search.replay import ReplaySearchAdapter
from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.service import AccountedModelService, ModelRequest, ReplayModelService, UnavailableModelService
from saqr.workflows import market_research
from saqr.workflows.conversation_title import with_conversation_title


def provider(model_id='IFM/K2-Horizon-375B-A23B'):
    return module.OpenAICompatibleProvider(base_url='https://fixture.invalid', api_key='offline', model_id=model_id)


@pytest.mark.parametrize('model_id,effort', [('IFM/K2-Horizon-375B-A23B', 'medium'), ('ifm/k2-horizon-fixture', 'medium'), ('other-model', 'low')])
def test_preparation_effort_is_provider_advertised_without_changing_other_protocols(repository, model_id, effort):
    selected = provider(model_id)
    model = AccountedModelService(repository, selected)
    assert selected.brief_preparation_reasoning_effort == model.brief_preparation_reasoning_effort == effort
    if model_id.casefold().startswith('ifm/k2-horizon'):
        assert model.research_protocol['reasoning_effort'] == 'high'
        assert model.research_protocol['intake_reasoning_effort'] == 'high'
        assert model.research_protocol['draft_reasoning_effort'] == 'low'
        assert model.research_protocol['review_reasoning_effort'] == 'low'


@pytest.mark.parametrize('selected', [ReplayModelService({}), UnavailableModelService()])
def test_nonlive_cannot_promote_preparation_effort(repository, selected):
    selected.brief_preparation_reasoning_effort = 'high'
    assert AccountedModelService(repository, selected).brief_preparation_reasoning_effort == 'low'


@pytest.mark.parametrize('version', ['research-intake-v3-fact-roles', 'research-intake-v4-fact-roles', 'research-intake-v5-fact-roles'])
@pytest.mark.parametrize('title', [False, True])
def test_native_research_effort_adapter_is_exact_version_bound(repository, monkeypatch, version, title):
    from conftest import create_case
    from test_research_intake_json import request
    original = replace(request(historical=False), prompt_version=version)
    if title: original = with_conversation_title(original)
    monkeypatch.setattr(market_research, 'intake_request', lambda *args, **kwargs: original)
    flow = market_research.ResearchFlow(repository, provider(), ReplaySearchAdapter([]))
    bound = flow._model_request_native(create_case(repository), {'pending': {'action': 'intake'}})
    effort = 'high' if version == 'research-intake-v5-fact-roles' else 'low'
    assert (bound.max_output_tokens, bound.timeout_seconds, bound.reasoning_effort) == (32768, 60, effort)
    assert bound.prompt_version == original.prompt_version and bound.response_schema == original.response_schema
    body = provider().request_body(bound)
    assert body['chat_template_kwargs'] == {'reasoning_effort': effort}
    assert body['response_format']['type'] == ('json_object' if version.startswith('research-intake-v3') else 'json_schema')
    assert body['stream_options'] == {'include_usage': True}


@pytest.mark.parametrize('version,task,agent,wire', [
    ('goal-first-brief-v6', 'intake', 'brief', 'json_object'),
    ('goal-first-brief-v7', 'intake', 'brief', 'json_object'),
    ('goal-first-brief-conversation-v6', 'agent_conversation', 'brief', 'json_object'),
    ('goal-first-brief-conversation-v7', 'agent_conversation', 'brief', 'json_object'),
    ('agent-conversation-v6', 'agent_conversation', 'qualification', 'json_object'),
    ('agent-conversation-v7', 'agent_conversation', 'qualification', 'json_object'),
    ('research-intake-v4-fact-roles', 'research_intake', 'research', 'json_schema'),
    ('research-intake-v5-fact-roles', 'research_intake', 'research', 'json_schema'),
])
@pytest.mark.parametrize('title', [False, True])
def test_new_versions_preserve_exact_wire_and_old_declared_effort(version, task, agent, wire, title):
    if task == 'intake' and title: pytest.skip('Preparation has no display-title derivative')
    current = version in {'goal-first-brief-v7', 'goal-first-brief-conversation-v7', 'agent-conversation-v7', 'research-intake-v5-fact-roles'}
    effort = 'high' if current else 'low'
    request = ModelRequest(task, 'Authored instructions.\n{"source":"authored offline data"}', {'type': 'object', 'properties': {}, 'required': [], 'additionalProperties': False}, agent=agent,
        prompt_version=version, reasoning_effort=effort, max_output_tokens=32768, timeout_seconds=60 if task == 'research_intake' else 120)
    if title: request = with_conversation_title(request)
    body = provider().request_body(request)
    assert body['chat_template_kwargs'] == {'reasoning_effort': effort}
    assert body['stream_options'] == {'include_usage': True} and body['response_format']['type'] == wire
    assert body['max_tokens'] == 32768 and request.timeout_seconds == (60 if task == 'research_intake' else 120)
    assert json.loads(body['messages'][0]['content'].split(': ', 1)[1]) == request.response_schema


@pytest.mark.parametrize('version', ['agent-conversation-v5', 'agent-conversation-v6'])
@pytest.mark.parametrize('title', [False, True])
def test_historical_generic_forced_low_wire_is_not_reinterpreted(version, title):
    request = ModelRequest('agent_conversation', 'Authored instructions.\n{"source":"authored historical data"}', {'type': 'object', 'properties': {}, 'required': [], 'additionalProperties': False}, agent='qualification',
        prompt_version=version, reasoning_effort=None, max_output_tokens=1024, timeout_seconds=35)
    if title: request = with_conversation_title(request)
    body = provider().request_body(request)
    assert request.reasoning_effort is None and body['chat_template_kwargs'] == {'reasoning_effort': 'low'}
    assert body['max_tokens'] == 1024 and request.timeout_seconds == 35


@pytest.mark.parametrize('title', [False, True])
@pytest.mark.parametrize('defect', [None, 'unknown_source', 'unexpected_patch'])
def test_current_generic_high_keeps_native_citations_title_fallback_and_terminal_usage(repository, monkeypatch, title, defect):
    from test_generic_advisory_json import request, transport_fixture
    req = replace(request(repository), prompt_version='agent-conversation-v7', reasoning_effort='high', max_output_tokens=32768, timeout_seconds=120)
    if title: req = with_conversation_title(req)
    answer = {'reply': 'No recorded supplier evidence establishes qualification.', 'source_ids': []}
    if title: answer['conversation_title'] = None  # Display fallback is separate from substantive validation.
    if defect == 'unknown_source': answer['source_ids'] = ['product-requirement-key']
    elif defect == 'unexpected_patch': answer['proposed_patch'] = None
    sent, captured = transport_fixture(monkeypatch, json.dumps(answer))
    run = lambda: provider()._complete(req, capture_usage=lambda value, **kwargs: captured.append(value))
    if defect:
        with pytest.raises(module.ModelUnavailable) as failed: run()
        assert failed.value.attribution['input_units'] == 31 and failed.value.attribution['output_units'] == 47
    else:
        assert run().content == answer
    assert len(sent) == len(captured) == 1 and captured[0]['provider_total_units'] == 78
    assert sent[0][0]['chat_template_kwargs'] == {'reasoning_effort': 'high'} and sent[0][1] == 120
