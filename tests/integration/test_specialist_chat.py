"""Specialist chat exercises real dispatch and accounting with offline OpenAI responses."""
import json
from io import BytesIO
from uuid import uuid4

from saqr.model_service.providers import openai_compatible as transport
from saqr.model_service.providers.openai import OpenAIProvider
from saqr.model_service.service import AccountedModelService

from test_goal_first_intake import enable


def test_greetings_use_each_specialist_without_creating_cases_or_searches(client, monkeypatch):
    actor = enable(client)
    repository = client.app.state.repository
    database = repository.database
    before = database.fetch_one('SELECT count(*) AS total FROM cases')
    roles = {
        'brief': 'Sourcing Lead',
        'research': 'Supplier Intelligence',
        'comparison': 'Commercial Intelligence',
        'outreach': 'Supplier Engagement & Negotiation',
    }
    sent = []
    for name in ('SAQR_MODEL_INPUT_AED_PER_MILLION', 'SAQR_MODEL_OUTPUT_AED_PER_MILLION'):
        monkeypatch.setenv(name, '0.50')

    class Reply(BytesIO):
        status = 200
        headers = {'x-request-id': 'offline-chat'}

    def exchange(request, **options):
        payload = json.loads(request.data)
        sent.append(payload)
        content = json.dumps({'intent': 'conversation', 'reply': 'Hi! Doing well. What’s on your mind?'})
        response = {'model': 'offline-chat', 'choices': [
            {'index': 0, 'message': {'content': content}, 'finish_reason': 'stop'},
        ], 'usage': {'prompt_tokens': 40, 'completion_tokens': 22, 'total_tokens': 62}}
        return Reply(json.dumps(response).encode())

    monkeypatch.setattr(transport, 'urlopen', exchange)
    client.app.state.flow.model = AccountedModelService(repository, OpenAIProvider(
        base_url='https://api.openai.com', api_key='offline'))
    route = '/api/specialists/chat'
    for stage, name in roles.items():
        body = {'message': 'hi how are you', 'capability': stage, 'request_key': str(uuid4())}
        denied = client.post(route, json={**body, 'terms_confirmed': False})
        assert denied.status_code == 403
        result = client.post(route, json={**body, 'terms_confirmed': True})
        assert result.status_code == 200, result.text
        assert result.json()['intent'] == 'conversation'
        assert result.json()['reply'].startswith('Hi!')
        assert sent[-1]['messages'][1]['content'].startswith(f'You are {name},')
        assert sent[-1]['store'] is False
        assert sent[-1]['max_completion_tokens'] == (512 if stage == 'research' else 256)
        assert client.post(route, json={**body, 'terms_confirmed': True}).status_code==409
    assert len(sent) == 4
    assert database.fetch_one('SELECT count(*) AS total FROM cases') == before
    assert database.fetch_all('SELECT id FROM index_jobs') == []
    assert database.fetch_all('SELECT id FROM outbox') == []
    rows = database.fetch_all('SELECT case_id, requested_by, capability, status FROM model_calls')
    assert sorted(row['capability'] for row in rows) == sorted(roles)
    assert all((row['case_id'], row['requested_by'], row['status'])==(None, actor, 'succeeded') for row in rows)
