"""Constructed/offline preparation bounds; no provider or native runtime data."""
from decimal import Decimal
from io import BytesIO
import json

import pytest

from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.service import AccountedModelService, ReplayModelService, UnavailableModelService, request_cost
from saqr.storage.database import json_text
from saqr.workflows.goal_first import PreparationProposal


@pytest.mark.parametrize(('model_id', 'expected'), [
    ('IFM/K2-Horizon-375B-A23B', 32768),
    ('ifm/k2-horizon-fixture', 32768),
    ('other-model', 4096),
])
def test_only_ifm_provider_advertises_the_larger_preparation_bound(repository, model_id, expected):
    provider = module.OpenAICompatibleProvider(base_url='https://fixture.invalid', api_key='offline', model_id=model_id)
    assert provider.brief_preparation_output_tokens == expected
    assert AccountedModelService(repository, provider).brief_preparation_output_tokens == expected


@pytest.mark.parametrize('provider', [ReplayModelService({}), UnavailableModelService()])
def test_nonlive_preparation_retains_its_original_bound(repository, provider):
    assert AccountedModelService(repository, provider).brief_preparation_output_tokens == 4096


def setup_preparation(client, monkeypatch, model_id, *, exhausted=False, malformed=False, proposal_defect=None):
    from test_goal_first_intake import enable, create, model_proposal
    enable(client)
    case = create(client)
    repo = client.app.state.repository
    # This entire case is authored in the disposable test database, not recorded data.
    repo.database.execute("UPDATE cases SET data_label='development_fixture' WHERE id=?", (case['id'],))
    for name in ('SAQR_MODEL_INPUT_AED_PER_MILLION', 'SAQR_MODEL_OUTPUT_AED_PER_MILLION'):
        monkeypatch.setenv(name, '0')
    proposal = PreparationProposal.model_validate(model_proposal(case['id'])).model_dump(mode='json')
    if proposal_defect == 'page': proposal['facts'][0]['sources'][0]['page'] = '2'
    elif proposal_defect == 'source': proposal['facts'][0]['sources'][0]['id'] = 'case-other'
    elif proposal_defect in {'text_value', 'numeric_value'}:
        value = 'changed value' if proposal_defect == 'text_value' else 999
        proposal['facts'][0]['value'] = proposal['facts'][0]['requirement']['value'] = value
    elif proposal_defect == 'unknown_question':
        proposal['facts'][0].update(value=None,state='unknown',role='buyer_unknown',requirement=None)
    sent = []
    class Response(BytesIO):
        status = 200
        headers = {'content-type': 'text/event-stream' if exhausted else 'application/json'}
    def transport(request, *, timeout):
        body = json.loads(request.data)
        sent.append((body, timeout))
        if exhausted:
            events = [
                {'id': 'authored-length-fixture', 'choices': [{'index': 0, 'delta': {'reasoning_content': 'Authored fixture reasoning'}, 'finish_reason': 'length'}]},
                {'choices': [], 'usage': {'prompt_tokens': 1512, 'completion_tokens': 32768, 'total_tokens': 34280,
                                        'completion_tokens_details': {'reasoning_tokens': 32768}}},
            ]
            raw = ''.join('data: ' + json.dumps(event) + '\n\n' for event in events) + 'data: [DONE]\n\n'
            from saqr.model_service.providers.transport import read_stream
            return Response(json.dumps(read_stream(Response(raw.encode()), lambda _: None)).encode())
        if body.get('stream') and 'response_format' not in body:
            answer = '\n'.join([*(json.dumps({'record': 'fact', 'fact': fact}) for fact in proposal['facts']), '{"record":"end"}'])
        else:
            if body.get('response_format', {}).get('type') == 'json_schema' and body.get('stream'):
                from test_brief_extraction import wire
                answer = json.dumps(wire(proposal))
            else:
                answer = json.dumps(proposal)
        if malformed:
            answer = '{"facts":'
        return Response(json.dumps({'id': 'authored-complete-fixture',
            'choices': [{'message': {'content': answer}, 'finish_reason': 'stop'}],
            'usage': {'prompt_tokens': 19, 'completion_tokens': 31, 'total_tokens': 50}}).encode())
    monkeypatch.setattr(module, 'urlopen', transport)
    provider = module.OpenAICompatibleProvider(base_url='https://fixture.invalid', api_key='offline', model_id=model_id)
    model = AccountedModelService(repo, provider)
    client.app.state.flow.model = model
    return case, repo, sent


@pytest.mark.parametrize(('model_id', 'expected'), [('IFM/K2-Horizon-375B-A23B', 32768), ('other-model', 4096)])
def test_native_preparation_checks_and_reserves_its_exact_bound_once(client, monkeypatch, model_id, expected):
    from test_goal_first_intake import prepare
    from saqr.workflows import goal_first
    case, repo, sent = setup_preparation(client, monkeypatch, model_id)
    checked = []
    original = goal_first.require_assistance
    def check(*args, **kwargs):
        checked.append(kwargs['request'])
        return original(*args, **kwargs)
    monkeypatch.setattr(goal_first, 'require_assistance', check)
    result = prepare(client, case['id'])
    assert result.status_code == 200 and result.json()['status'] == 'succeeded', result.text
    assert len(sent) == len(checked) == 1
    body, timeout = sent[0]
    request = checked[0]
    assert request.prompt_version == 'goal-first-brief-v11'
    assert request.max_output_tokens == body['max_tokens'] == expected
    assert timeout == request.timeout_seconds == 120
    effort = 'medium' if expected == 32768 else 'low'
    assert request.reasoning_effort == effort and body['chat_template_kwargs'] == {'reasoning_effort': effort}
    if expected == 32768:
        assert body['stream'] is True and body['stream_options'] == {'include_usage': True}
        assert body['response_format']['type'] == 'json_schema'
        assert body['response_format']['json_schema']['schema'] == request.response_schema
        assert json.loads(body['messages'][0]['content'].split(': ', 1)[1]) == request.response_schema
    else:
        assert 'stream' not in body and body['response_format'] == {'type': 'json_object'}
    input_bound = len(request.prompt.encode()) + len(json_text(request.response_schema).encode()) + 2048
    operation = repo.database.fetch_one("SELECT * FROM runtime_operations WHERE kind='model'")
    assert operation['reserved_units'] == input_bound + expected
    assert request_cost(request, (Decimal('0'), Decimal('1'))) == Decimal(expected) / 1_000_000
    assert operation['state'] == 'completed' and operation['actual_units'] == '50'
    before = repo.database.fetch_one('SELECT * FROM model_calls')
    from saqr.storage.database import json_digest
    assert before['request_fingerprint'] == json_digest([client.app.state.flow.model.binding_id, body])
    repeated = client.post(f"/api/cases/{case['id']}/working-brief/prepare", json={
        'request_key': 'prepare-one', 'expected_draft_version': 1, 'expected_input_version': 1})
    assert repeated.status_code == 200 and repeated.json()['id'] == result.json()['id']
    assert len(sent) == 1 and repo.database.fetch_one('SELECT * FROM model_calls') == before


def test_length_failure_keeps_terminal_reported_usage_and_never_replays(client, monkeypatch):
    from test_goal_first_intake import prepare
    case, repo, sent = setup_preparation(client, monkeypatch, 'IFM/K2-Horizon-375B-A23B', exhausted=True)
    result = prepare(client, case['id'])
    assert result.status_code == 200 and result.json()['status'] == 'fallback'
    row = repo.database.fetch_one('SELECT * FROM model_calls')
    assert row['prompt_version'] == 'goal-first-brief-v11' and row['status'] == 'failed'
    assert row['input_units'] == 1512 and row['output_units'] == row['reasoning_units'] == 32768
    assert row['provider_total_units'] == 34280 and row['finish_reason'] == 'length'
    assert row['usage_state'] == 'reported' and row['usage_receipt_sha256']
    operation = repo.database.fetch_one("SELECT * FROM runtime_operations WHERE kind='model'")
    assert operation['state'] == 'failed' and operation['actual_units'] == '34280'
    repeated = client.post(f"/api/cases/{case['id']}/working-brief/prepare", json={
        'request_key': 'prepare-one', 'expected_draft_version': 1, 'expected_input_version': 1})
    assert repeated.status_code == 200 and repeated.json()['id'] == result.json()['id']
    assert len(sent) == 1 and repo.database.fetch_one('SELECT * FROM model_calls') == row


def test_invalid_v6_json_keeps_native_usage_receipt_and_original_goal_without_replay(client, monkeypatch):
    from test_goal_first_intake import prepare
    from saqr.storage.working_brief import WorkingBrief
    case, repo, sent = setup_preparation(client, monkeypatch, 'IFM/K2-Horizon-375B-A23B', malformed=True)
    result = prepare(client, case['id'])
    assert result.status_code == 200 and result.json()['status'] == 'fallback'
    row = repo.database.fetch_one('SELECT * FROM model_calls')
    assert row['prompt_version'] == 'goal-first-brief-v11' and row['status'] == 'failed'
    assert row['input_units'] == 19 and row['output_units'] == 31 and row['provider_total_units'] == 50
    assert row['finish_reason'] == 'stop' and row['usage_state'] == 'reported' and row['usage_receipt_sha256']
    state = WorkingBrief(repo).projection(case['id'])
    assert state['confirmed_requirement_version'] is None
    assert [(fact['key'], fact['value']) for fact in state['facts']] == [('goal', case['description'])]
    repeated = client.post(f"/api/cases/{case['id']}/working-brief/prepare", json={
        'request_key': 'prepare-one', 'expected_draft_version': 1, 'expected_input_version': 1})
    assert repeated.status_code == 200 and repeated.json()['id'] == result.json()['id']
    assert len(sent) == 1 and repo.database.fetch_one('SELECT * FROM model_calls') == row
