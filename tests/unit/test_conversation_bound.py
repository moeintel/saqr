"""Finite advisory envelopes exercised through native guards; transport is offline."""
from dataclasses import replace
from decimal import Decimal
from io import BytesIO
import json

import pytest

from conftest import create_case
from saqr.controls.operations import RuntimeControl, acting_as
from saqr.controls.provider_data import ProviderDataPermissions
from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.providers.transport import read_stream
from saqr.model_service.readiness import AssistanceBlocked
from saqr.model_service.service import (
    AccountedModelService, ReplayModelService, UnavailableModelService, request_cost,
)
from saqr.storage.database import json_text
from saqr.workflows import agent_conversation


PROFILE = {'max_output_tokens': 32768, 'timeout_seconds': 120, 'reasoning_effort': 'high'}
ROLES = ['brief', 'qualification', 'outreach', 'comparison']


def provider(model_id='IFM/K2-Horizon-375B-A23B'):
    return module.OpenAICompatibleProvider(base_url='https://fixture.invalid', api_key='offline', model_id=model_id)


def setup(client, monkeypatch, *, goal=True, model_id='IFM/K2-Horizon-375B-A23B',
          outcome='success', reported=True, operating_budget='1'):
    from test_goal_first_intake import enable, create
    actor = enable(client)
    repo = client.app.state.repository
    case = create(client)['id'] if goal else create_case(repo)
    if not goal:
        client.app.state.access.grant_case(actor, case, 'owner', granted_by='authored-test')
    repo.database.execute("UPDATE cases SET data_label='development_fixture' WHERE id=?", (case,))
    mandate = repo.require_case(case)['mandate']
    mandate['operating_budget'] = operating_budget
    repo.database.execute('UPDATE cases SET mandate_json=? WHERE id=?', (json_text(mandate), case))
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION', '1')
    monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION', '2')
    sent = []

    class Response(BytesIO):
        status = 200
        headers = {'x-request-id': 'authored-conversation-bound'}

    def transport(http_request, *, timeout):
        body = json.loads(http_request.data)
        sent.append((body, timeout))
        content = {'reply': 'The buyer must review the proposed requirement before it is confirmed.', 'source_ids': []}
        if goal and 'proposed_patch' in body['messages'][0]['content']:
            content['proposed_patch'] = None
        if outcome == 'invalid_citation': content['source_ids'] = ['invented-requirement-key']
        answer = '{"reply":' if outcome == 'malformed' else json.dumps(content)
        exhausted = outcome == 'length'
        output = body['max_tokens'] if exhausted else 5000 if body['max_tokens'] >= 5000 else 31
        events = [{'id': 'authored-response', 'choices': [{'index': 0,
            'delta': {'reasoning_content': 'Authored fixture reasoning'} if exhausted else {'content': answer},
            'finish_reason': 'length' if exhausted else 'stop'}]}]
        if reported:
            events.append({'choices': [], 'usage': {'prompt_tokens': 19, 'completion_tokens': output,
                'total_tokens': 19 + output, 'completion_tokens_details': {'reasoning_tokens': output if exhausted else 9}}})
        wire = ''.join('data: ' + json.dumps(event) + '\n\n' for event in events) + 'data: [DONE]\n\n'
        return Response(json.dumps(read_stream(Response(wire.encode()), lambda _: None)).encode())

    monkeypatch.setattr(module, 'urlopen', transport)
    model = AccountedModelService(repo, provider(model_id))
    RuntimeControl(repo.database).control()
    return case, repo, actor, model, sent


@pytest.mark.parametrize('model_id, expected', [
    ('IFM/K2-Horizon-375B-A23B', PROFILE), ('ifm/k2-horizon-fixture', PROFILE), ('other-model', {}),
])
def test_profile_is_a_live_provider_capability_and_is_copied(repository, model_id, expected):
    selected = provider(model_id)
    model = AccountedModelService(repository, selected)
    assert selected.conversation_profile == model.conversation_profile == expected
    profile = model.conversation_profile
    profile['max_output_tokens'] = 999999
    assert model.conversation_profile == selected.conversation_profile == expected


@pytest.mark.parametrize('selected', [ReplayModelService({}), UnavailableModelService()])
def test_nonlive_cannot_advertise_a_larger_conversation_envelope(repository, selected):
    selected.conversation_profile = PROFILE
    assert AccountedModelService(repository, selected).conversation_profile == {}


@pytest.mark.parametrize('goal', [False, True])
@pytest.mark.parametrize('agent', ROLES)
def test_each_role_checks_and_reserves_the_same_final_profile_once(client, monkeypatch, goal, agent):
    case, repo, actor, model, sent = setup(client, monkeypatch, goal=goal)
    checked, permitted, rechecked = [], [], []
    import saqr.model_service.readiness as readiness
    original_check = readiness.require_assistance
    original_permission = ProviderDataPermissions.require

    def check(*args, **kwargs):
        assert not repo.database.fetch_all('SELECT * FROM agent_conversations')
        assert not repo.database.fetch_all('SELECT * FROM budget_reservations')
        checked.append(kwargs['request'])
        return original_check(*args, **kwargs)

    def permission(self, request, binding, *, approval_id=None):
        permitted.append(request)
        if approval_id is not None:
            rechecked.append(approval_id)
        return original_permission(self, request, binding, approval_id=approval_id)

    monkeypatch.setattr(readiness, 'require_assistance', check)
    monkeypatch.setattr(ProviderDataPermissions, 'require', permission)
    before = repo.get_case_view(case)
    payload = {'message': 'Explain the next useful step for this purchase.', 'request_key': 'one-bounded-advisory'}
    with acting_as(actor):
        turn = agent_conversation.converse(repo, model, case, agent, payload)
        repeated = agent_conversation.converse(repo, model, case, agent, payload)
    assert turn['status'] == 'succeeded' and repeated['id'] == turn['id'], turn
    assert len(sent) == len(checked) == 1 and permitted
    assert len(rechecked) >= 2 and set(rechecked) == {'constructed-fixture'}
    request = checked[0]
    assert request.prompt_version == ('goal-first-brief-conversation-v8' if goal and agent == 'brief' else 'agent-conversation-v7')
    assert all((r.max_output_tokens, r.timeout_seconds, r.reasoning_effort) == (32768, 120, 'high') for r in [request, *permitted])
    body, timeout = sent[0]
    assert body['max_tokens'] == 32768 and timeout == 120
    assert body['chat_template_kwargs'] == {'reasoning_effort': 'high'}
    assert body['response_format'] == {'type': 'json_object'} and body['stream_options'] == {'include_usage': True}
    assert json.loads(body['messages'][0]['content'].split(': ', 1)[1]) == request.response_schema
    input_bound = len(request.prompt.encode()) + len(json_text(request.response_schema).encode()) + 2048
    operation = repo.database.fetch_one("SELECT * FROM runtime_operations WHERE kind='model'")
    reservation = repo.database.fetch_one('SELECT * FROM budget_reservations')
    assert operation['reserved_units'] == input_bound + 32768
    assert operation['actual_units'] == '5019' and operation['state'] == 'completed'
    assert Decimal(reservation['reserved_aed']) == request_cost(request, (Decimal('1'), Decimal('2')))
    assert reservation['status'] == 'settled' and Decimal(reservation['charged_aed']) == Decimal('0.010019')
    row = repo.database.fetch_one('SELECT * FROM model_calls')
    from saqr.storage.database import json_digest
    assert row['request_fingerprint'] == json_digest([model.binding_id, body])
    assert row['input_units'] == 19 and row['output_units'] == 5000 and row['usage_state'] == 'reported'
    assert row['usage_receipt_sha256'] and row['status'] == 'succeeded'
    after = repo.get_case_view(case)
    for key in ('requirements', 'suppliers', 'quotations', 'messages', 'mandate'):
        assert after[key] == before[key]


@pytest.mark.parametrize('goal', [False, True])
@pytest.mark.parametrize('agent', ROLES)
def test_other_providers_keep_original_role_defaults(client, monkeypatch, goal, agent):
    case, repo, actor, model, sent = setup(client, monkeypatch, goal=goal, model_id='other-model')
    with acting_as(actor):
        request, _ = agent_conversation.conversation_request(repo, case, agent, 'Explain this purchase.', None, model=model)
    brief = goal and agent == 'brief'
    assert (request.max_output_tokens, request.timeout_seconds, request.reasoning_effort) == ((4096, 120, 'low') if brief else (1024, 35, None))
    assert not sent


@pytest.mark.parametrize('goal', [False, True])
@pytest.mark.parametrize('agent', ROLES)
def test_replay_keeps_original_role_defaults(client, monkeypatch, goal, agent):
    case, repo, actor, _, sent = setup(client, monkeypatch, goal=goal)
    model = AccountedModelService(repo, ReplayModelService({}))
    request, _ = agent_conversation.conversation_request(repo, case, agent, 'Explain this purchase.', None, model=model)
    brief = goal and agent == 'brief'
    assert (request.max_output_tokens, request.timeout_seconds, request.reasoning_effort) == ((4096, 120, 'low') if brief else (1024, 35, None))
    assert not sent


@pytest.mark.parametrize('agent', ['brief', 'qualification'])
@pytest.mark.parametrize('denial', ['capacity', 'budget', 'provider_permission', 'stopped'])
def test_larger_profile_cannot_bypass_native_preflight_or_admission(client, monkeypatch, agent, denial):
    case, repo, actor, model, sent = setup(client, monkeypatch)
    request, _ = agent_conversation.conversation_request(repo, case, agent, 'Explain this purchase.', None, model=model)
    input_bound = len(request.prompt.encode()) + len(json_text(request.response_schema).encode()) + 2048
    if denial == 'capacity':
        runtime = RuntimeControl(repo.database)
        state = runtime.snapshot()
        # The old envelope fits, but the actual new envelope cannot be admitted.
        limit = input_bound + 32767
        runtime.configure({**state['policy'], 'buyer_units_24h': limit}, actor=actor,
            expected_version=state['version'], reason='Authored finite profile capacity boundary')
    elif denial == 'budget':
        mandate = repo.require_case(case)['mandate']
        old = replace(request, max_output_tokens=4096 if agent == 'brief' else 1024)
        mandate['operating_budget'] = str(request_cost(old, (Decimal('1'), Decimal('2'))))
        repo.database.execute('UPDATE cases SET mandate_json=? WHERE id=?', (json_text(mandate), case))
    elif denial == 'provider_permission':
        repo.database.execute("UPDATE cases SET data_label='recorded' WHERE id=?", (case,))
    else:
        repo.database.execute("UPDATE cases SET status='stopped' WHERE id=?", (case,))
    with acting_as(actor), pytest.raises((AssistanceBlocked, ValueError)):
        agent_conversation.converse(repo, model, case, agent, {
            'message': 'Explain this purchase.', 'request_key': 'must-not-dispatch'})
    assert not sent
    for table in ('agent_conversations', 'budget_reservations', 'runtime_operations', 'model_calls'):
        assert not repo.database.fetch_all(f'SELECT * FROM {table}')


def test_capacity_change_after_preflight_still_rolls_back_native_money_admission(client, monkeypatch):
    import saqr.model_service.readiness as readiness
    case, repo, actor, model, sent = setup(client, monkeypatch)
    check = readiness.require_assistance
    complete = model.complete
    checked = []

    def capture_check(*args, **kwargs):
        result = check(*args, **kwargs)
        checked.append(kwargs['request'])
        return result

    def reduce_then_complete(request, **kwargs):
        assert checked == [request] and request.max_output_tokens == 32768
        assert repo.database.fetch_one('SELECT status FROM agent_conversations')['status'] == 'pending'
        input_bound = len(request.prompt.encode()) + len(json_text(request.response_schema).encode()) + 2048
        runtime = RuntimeControl(repo.database)
        state = runtime.snapshot()
        runtime.configure({**state['policy'], 'buyer_units_24h': input_bound + 32767}, actor=actor,
            expected_version=state['version'], reason='Authored admission race after exact preflight')
        return complete(request, **kwargs)

    monkeypatch.setattr(readiness, 'require_assistance', capture_check)
    monkeypatch.setattr(model, 'complete', reduce_then_complete)
    payload = {'message': 'Explain this purchase.', 'request_key': 'capacity-changed'}
    with acting_as(actor):
        turn = agent_conversation.converse(repo, model, case, 'brief', payload)
        assert agent_conversation.converse(repo, model, case, 'brief', payload)['id'] == turn['id']
    assert turn['status'] == 'failed' and turn['model']['not_sent'] is True and not sent
    assert not repo.database.fetch_all('SELECT * FROM budget_reservations')
    assert not repo.database.fetch_all('SELECT * FROM runtime_operations')
    row = repo.database.fetch_one('SELECT * FROM model_calls')
    assert row['dispatch_state'] == 'not_sent' and row['input_units'] == row['output_units'] == 0


@pytest.mark.parametrize('agent', ['brief', 'qualification'])
@pytest.mark.parametrize('outcome', ['length', 'malformed', 'invalid_citation'])
@pytest.mark.parametrize('reported', [True, False])
def test_failed_bounded_response_preserves_exact_known_or_unknown_custody_without_retry(client, monkeypatch, agent, outcome, reported):
    case, repo, actor, model, sent = setup(client, monkeypatch, outcome=outcome, reported=reported)
    before = repo.get_case_view(case)
    payload = {'message': 'Explain what the current goal establishes.', 'request_key': 'one-failed-advisory'}
    with acting_as(actor):
        turn = agent_conversation.converse(repo, model, case, agent, payload)
        original_row = repo.database.fetch_one('SELECT * FROM model_calls')
        original_budget = repo.database.fetch_one('SELECT * FROM budget_reservations')
        repeated = agent_conversation.converse(repo, model, case, agent, payload)
    assert turn['status'] == 'failed' and not turn['reply'] and repeated['id'] == turn['id'] and len(sent) == 1
    assert repo.database.fetch_one('SELECT * FROM model_calls') == original_row
    assert repo.database.fetch_one('SELECT * FROM budget_reservations') == original_budget
    assert original_row['status'] == 'failed' and original_row['usage_receipt_sha256']
    output = 32768 if outcome == 'length' else 5000
    assert original_row['input_units'] == (19 if reported else None)
    assert original_row['output_units'] == (output if reported else None)
    assert original_row['usage_state'] == ('reported' if reported else 'unknown')
    assert original_row['finish_reason'] == ('length' if outcome == 'length' else 'stop')
    assert original_budget['status'] == ('settled' if reported else 'uncertain')
    if reported:
        assert Decimal(original_budget['charged_aed']) == Decimal(19 + 2 * output) / 1_000_000
    else:
        assert original_budget['charged_aed'] == original_budget['reserved_aed']
    operation = repo.database.fetch_one("SELECT * FROM runtime_operations WHERE kind='model'")
    assert operation['state'] == 'failed' and operation['actual_units'] == (str(19 + output) if reported else None)
    after = repo.get_case_view(case)
    for key in ('requirements', 'suppliers', 'quotations', 'messages', 'mandate'):
        assert after[key] == before[key]


@pytest.mark.parametrize('title', [False, True])
@pytest.mark.parametrize('goal', [False, True])
def test_exact_previous_json_transports_keep_their_original_envelope_and_schema(client, monkeypatch, title, goal):
    from saqr.workflows.conversation_title import with_conversation_title
    case, repo, _, _, sent = setup(client, monkeypatch, goal=goal)
    request, _ = agent_conversation.conversation_request(repo, case, 'brief', 'Explain this purchase.', None)
    request = replace(request, prompt_version='goal-first-brief-conversation-v4' if goal else 'agent-conversation-v5')
    if goal:
        from saqr.workflows.goal_first import BriefProposal
        proposal = BriefProposal.model_json_schema()
        request = replace(request, response_schema={**request.response_schema, '$defs': proposal.pop('$defs', {}),
            'properties': {**request.response_schema['properties'], 'proposed_patch': {'anyOf': [proposal, {'type': 'null'}]}}})
    if title: request = with_conversation_title(request)
    body = provider().request_body(request)
    assert request.max_output_tokens == body['max_tokens'] == (4096 if goal else 1024)
    assert request.timeout_seconds == (120 if goal else 35)
    assert body['response_format'] == {'type': 'json_object'} and body['stream_options'] == {'include_usage': True}
    assert json.loads(body['messages'][0]['content'].split(': ', 1)[1]) == request.response_schema
    assert not sent


def test_conversation_profile_does_not_change_other_model_tasks(repository):
    from saqr.model_service.service import ModelRequest
    model = AccountedModelService(repository, provider())
    for task in ('intake', 'research_intake', 'research_plan', 'research_review'):
        request = ModelRequest(task, 'Authored fixture prompt', {}, agent='brief' if task == 'intake' else 'research')
        body = provider().request_body(request)
        assert body['max_tokens'] == request.max_output_tokens == 2048
        assert request.timeout_seconds is None and request.reasoning_effort is None
    assert model.brief_preparation_output_tokens == 32768
    assert model.research_protocol['output_tokens'] == 32768 and model.research_protocol['timeout_seconds'] == 60
