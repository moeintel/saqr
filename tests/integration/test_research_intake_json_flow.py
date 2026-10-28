"""Native language-intake custody; authored HTTP fixtures never acquire sources."""
from copy import deepcopy
from io import BytesIO
import json

import pytest

from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.providers.transport import read_stream
from saqr.model_service.service import AccountedModelService
from saqr.storage.database import read_json
from test_goal_first_intake import enable, create
from test_goal_research_intake import MESSAGE, INTAKE, NoDiscovery


@pytest.mark.parametrize('fault', [None, 'nonverbatim_value', 'unquoted_passage', 'missing_role'])
def test_v5_native_intake_preserves_role_quotes_usage_and_never_starts_discovery(client, monkeypatch, fault):
    enable(client)
    case = create(client)['id']
    repository = client.app.state.repository
    repository.database.execute("UPDATE cases SET data_label='development_fixture' WHERE id=?", (case,))
    for name in ('SAQR_MODEL_INPUT_AED_PER_MILLION', 'SAQR_MODEL_OUTPUT_AED_PER_MILLION'):
        monkeypatch.setenv(name, '0')
    answer = deepcopy(INTAKE)
    if fault == 'nonverbatim_value': answer['known_details'][0]['value'] = 'three photographers'
    elif fault == 'unquoted_passage':
        answer['known_details'][0].update(value='three photographers', passage='three photographers')
    elif fault == 'missing_role': del answer['known_details'][0]['role']
    sent = []
    class Response(BytesIO): status = 200; headers = {}
    def transport(http_request, *, timeout):
        body = json.loads(http_request.data)
        sent.append((body, timeout))
        events = [{'choices': [{'index': 0, 'delta': {'content': json.dumps(answer)}, 'finish_reason': 'stop'}]},
            {'choices': [], 'usage': {'prompt_tokens': 31, 'completion_tokens': 47, 'total_tokens': 78,
                'completion_tokens_details': {'reasoning_tokens': 9}}}]
        wire = ''.join('data: ' + json.dumps(event) + '\n\n' for event in events) + 'data: [DONE]\n\n'
        return Response(json.dumps(read_stream(Response(wire.encode()), lambda _: None)).encode())
    monkeypatch.setattr(module, 'urlopen', transport)
    provider = module.OpenAICompatibleProvider(base_url='https://fixture.invalid', api_key='offline', model_id='IFM/K2-Horizon-375B-A23B')
    client.app.state.flow.model = AccountedModelService(repository, provider)
    client.app.state.flow.search = NoDiscovery()
    payload = {'message': MESSAGE, 'request_key': 'v5-native-intake', 'max_requests': 4, 'minutes': 2}
    url = f'/api/cases/{case}/agents/research/prepare'
    result = client.post(url, json=payload)
    assert result.status_code == 200, result.text
    research = result.json()
    assert research['status'] == ('prepared' if fault is None else 'failed'), result.text
    assert len(sent) == 1
    body, timeout = sent[0]
    assert body['max_tokens'] == 32768 and timeout == 60
    assert body['chat_template_kwargs'] == {'reasoning_effort': 'high'}
    assert body['response_format']['type'] == 'json_schema' and body['stream_options'] == {'include_usage': True}
    assert 'role' in body['response_format']['json_schema']['schema']['properties']['known_details']['items']['required']
    assert research['usage']['requests'] == 1
    assert not (research['state'].get('order') or {}).get('confirmed')
    if fault is None:
        assert research['state']['intake']['known_details'][0]['role'] == 'supplier_requirement'
    else:
        assert not research['state'].get('intake')
    before_models = repository.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (case,))
    assert len(before_models) == 1
    row = before_models[0]
    assert row['prompt_version'] == 'research-intake-v5-fact-roles'
    assert row['input_units'] == 31 and row['output_units'] == 47 and row['reasoning_units'] == 9
    assert row['provider_total_units'] == 78 and row['usage_state'] == 'reported' and row['usage_receipt_sha256']
    deadline = read_json(repository.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (case,))['state_json'])['deadline']
    assert client.post(url, json=payload).status_code == 200 and len(sent) == 1
    assert repository.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (case,)) == before_models
    assert read_json(repository.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (case,))['state_json'])['deadline'] == deadline
    assert client.app.state.flow.research.step(case) is None
    assert len(sent) == 1
    view = client.get(f'/api/cases/{case}').json()
    assert view['goal_first']['confirmed_requirement_version'] is None
    for table in ('suppliers', 'evidence', 'quotations', 'messages', 'outbox'):
        assert repository.database.fetch_all(f'SELECT * FROM {table} WHERE case_id=?', (case,)) == []
