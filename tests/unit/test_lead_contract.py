"""Buffered transport, complete schema and stable native decision identities."""
from dataclasses import replace
import json

import pytest
from jsonschema import Draft202012Validator

from saqr.contracts.lead import bind_options, decision_key, response_schema, PROMPT_VERSION, REVIEW_PROMPT_VERSION
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import ModelRequest, ModelUnavailable


def request():
    return ModelRequest('lead_decision', 'Choose from the native options.',
        response_schema(['option_one'], ['source_one'], 'basis'), agent='lead', capability='coordination',
        prompt_version=PROMPT_VERSION, timeout_seconds=60, max_output_tokens=2048, reasoning_effort='low')


def decision():
    return {'kind': 'execute', 'basis': 'basis', 'option_id': 'option_one', 'claims': [],
            'buyer_question': None, 'reason': 'Check the current evidence.'}


@pytest.mark.parametrize('model_id', ['fixture', 'ifm/k2-horizon'])
@pytest.mark.parametrize('task,prompt_version', [('lead_decision', PROMPT_VERSION), ('lead_review', REVIEW_PROMPT_VERSION)])
def test_lead_wire_is_one_buffered_json_object(model_id, task, prompt_version):
    provider = OpenAICompatibleProvider(base_url='https://offline.invalid', api_key='fixture', model_id=model_id)
    body = provider.request_body(replace(request(), task=task, prompt_version=prompt_version))
    assert body['response_format'] == {'type': 'json_object'}
    assert body['max_tokens'] == 2048
    assert not {'stream', 'stream_options', 'tools', 'tool_choice'} & body.keys()
    assert json.loads(body['messages'][0]['content'].split(': ', 1)[1]) == request().response_schema


@pytest.mark.parametrize('task,prompt_version', [('lead_decision', REVIEW_PROMPT_VERSION), ('lead_review', PROMPT_VERSION)])
def test_lead_tasks_reject_each_others_prompt_versions(task, prompt_version):
    provider = OpenAICompatibleProvider(base_url='https://offline.invalid', api_key='fixture', model_id='fixture')
    with pytest.raises(ModelUnavailable, match='Invalid bounded Lead request'):
        provider.request_body(replace(request(), task=task, prompt_version=prompt_version))


@pytest.mark.parametrize('defect', ['multiple', 'length', 'unfinished', 'tools', 'extra', 'wrong_basis',
                                  'wrong_option', 'fact_without_source', 'question_on_execute', 'fenced'])
def test_lead_rejects_incomplete_or_invalid_response_once_with_usage(monkeypatch, defect):
    content = decision()
    if defect == 'extra': content['arguments'] = {'supplier': 'invented'}
    if defect == 'wrong_basis': content['basis'] = 'other'
    if defect == 'wrong_option': content['option_id'] = 'invented'
    if defect == 'fact_without_source': content['claims'] = [{'kind': 'fact', 'text': 'Unsupported claim', 'source_refs': []}]
    if defect == 'question_on_execute': content['buyer_question'] = 'Confirm something?'
    raw = json.dumps(content)
    if defect == 'fenced': raw = '```json\n' + raw + '\n```'
    choice = {'index': 0, 'finish_reason': 'length' if defect == 'length' else None if defect == 'unfinished' else 'stop',
              'message': {'content': raw}}
    if defect == 'tools': choice['message']['tool_calls'] = [{'function': 'invented'}]
    payload = {'choices': [choice, choice] if defect == 'multiple' else [choice],
               'usage': {'prompt_tokens': 17, 'completion_tokens': 23}}
    sent, captured = [], []
    class Reply:
        status = 200
        headers = {}
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def read(self, size): return json.dumps(payload).encode()
    def transport(http_request, **kwargs):
        sent.append(http_request)
        assert kwargs['timeout'] == 60
        return Reply()
    monkeypatch.setattr('saqr.model_service.providers.openai_compatible.urlopen', transport)
    provider = OpenAICompatibleProvider(base_url='https://offline.invalid', api_key='fixture', model_id='fixture')
    with pytest.raises(ModelUnavailable) as failed:
        provider._complete(request(), capture_usage=lambda data, **kwargs: captured.append(data))
    assert len(sent) == len(captured) == 1
    assert failed.value.attribution['input_units'] == 17 and failed.value.attribution['output_units'] == 23


@pytest.mark.parametrize('changes', [{'max_output_tokens': 2049}, {'timeout_seconds': 61},
                                    {'prompt_version': 'arbitrary'}, {'session_id': 'f' * 64}])
def test_lead_bounds_reject_before_transport(changes):
    provider = OpenAICompatibleProvider(base_url='https://offline.invalid', api_key='fixture', model_id='fixture')
    with pytest.raises(ModelUnavailable):
        provider.request_body(replace(request(), **changes))


@pytest.mark.parametrize('task,version', [('lead_decision', PROMPT_VERSION), ('lead_review', REVIEW_PROMPT_VERSION)])
def test_ifm_lead_budget_includes_reasoning_and_keeps_finite_limits(repository, task, version):
    from saqr.model_service.service import AccountedModelService
    provider = OpenAICompatibleProvider(base_url='https://offline.invalid', api_key='fixture', model_id='IFM/K2-Horizon-375B-A23B')
    model = AccountedModelService(repository, provider)
    bounded = replace(request(), task=task, prompt_version=version, **model.lead_profile)
    body = provider.request_body(bounded)
    assert body['max_tokens'] == 32768 and bounded.timeout_seconds == 120
    assert body['chat_template_kwargs']['reasoning_effort'] == 'high'
    for changed in [replace(bounded, max_output_tokens=32769), replace(bounded, timeout_seconds=121)]:
        with pytest.raises(ModelUnavailable):
            provider.request_body(changed)


def test_empty_choices_allow_hold_but_no_invented_execution_or_fact():
    validator = Draft202012Validator(response_schema([], [], 'basis'))
    result = {**decision(), 'kind': 'hold', 'option_id': None}
    assert validator.is_valid(result)
    assert not validator.is_valid(decision())
    assert not validator.is_valid({**result, 'claims': [{'kind': 'fact', 'text': 'Invented', 'source_refs': ['source_one']}]})


def test_native_option_order_does_not_change_identity_but_material_changes_do():
    options = [{'action': 'qualify_supplier', 'supplier_id': 'one'}, {'action': 'compare_offers', 'supplier_id': None}]
    basis, bound = bind_options('case', 'run', {'requirements': 1, 'rights': 'current'}, options)
    assert (basis, bound) == bind_options('case', 'run', {'rights': 'current', 'requirements': 1}, list(reversed(options)))
    assert decision_key('case', 'run', basis) == decision_key('case', 'run', basis)
    for field, value in [('requirements', 2), ('rights', 'changed')]:
        assert bind_options('case', 'run', {'requirements': 1, 'rights': 'current', field: value}, options)[0] != basis
    assert bind_options('case', 'different-run', {'requirements': 1, 'rights': 'current'}, options)[0] != basis
    with pytest.raises(ValueError, match='24'):
        bind_options('case', 'run', {}, [{'action': 'qualify_supplier', 'supplier_id': str(n)} for n in range(25)])
