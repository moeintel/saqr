"""Native authored controls; real model completion is separately validated."""
from copy import deepcopy
import json
import pytest
from saqr.model_service.service import accounted_model
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.workflows.research_authorization import guard
from saqr.workflows.research_methods import final_review_items
from saqr.storage.database import read_json, json_text
from test_long_source_review import long_draft
from test_evidence_correction import setup_flow
from test_hybrid_retrieval import hybrid


def test_direct_scan_and_joint_review_use_gateway_streaming_without_evidence_loss(repository):
    case, flow, _, _, state = long_draft(repository)
    source_before = deepcopy(state['sources'])
    items_before = final_review_items(state)[0]
    limits, deadline = deepcopy(state['limits']), state['deadline']
    provider = OpenAICompatibleProvider(base_url='https://fixture.invalid', api_key='fixture', model_id='IFM/K2-Horizon-375B-A23B')
    flow.model = accounted_model(provider, repository)
    state['model_binding'] = flow._model_binding()
    flow._begin_review(case, state)
    stages = set()
    for index, step in enumerate(state['review']['plan']['steps']):
        request = flow._review_request(case, deepcopy(state), index, capacity=True)
        body = provider.request_body(request)
        stages.add(step['stage'])
        assert [m['role'] for m in body['messages']]==['system','user']
        assert body['stream'] is True
        assert 'add_generation_prompt' not in body and 'continue_final_message' not in body
        assert body['messages'][1]['content'] == request.prompt
        assert body['response_format']['json_schema']['strict'] is True
        assert request.max_output_tokens == 32768 and request.timeout_seconds == 60
        assert len(request.prompt.encode()) <= 25000
    assert stages == {'direct','scan','adjudicate'}
    assert final_review_items(state)[0] == items_before and state['sources'] == source_before
    assert state['limits'] == limits and state['deadline'] == deadline
    assert not repository.database.fetch_all("SELECT id FROM model_calls WHERE dispatch_state='attempted'")


def test_previous_v6_run_cannot_dispatch_or_inherit_current_review_authority(hybrid, repository):
    case, flow, _ = setup_flow(hybrid, repository)
    state = read_json(flow.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (case,))['state_json'])
    state['unified']['authorization']['report_review'] = 'complete-report-review-v6-evidence-roles'
    flow.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?', (json_text(state), case))
    with pytest.raises(ValueError, match='complete report-review'):
        guard(flow.database, case, state['unified']['authorization_hash'], state['unified']['authorization']['config_id'], 'public_index')
    result = flow.drive(case)
    assert not result['actions']
    assert result['status'] not in {'ready_for_qualification','answer_ready'}
    assert not result['report']['recommendation']['handover_available']
    assert not flow.database.fetch_all('SELECT * FROM index_requests')
    assert not flow.database.fetch_all('SELECT * FROM outbox')
