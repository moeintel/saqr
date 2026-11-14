"""A catalog's SDK statement applies to its own supplier's question pack."""
from copy import deepcopy
from dataclasses import replace

from jsonschema import Draft202012Validator

from saqr.model_service.providers.openai import OpenAIProvider
from saqr.workflows.market_research import research_view
from saqr.storage.database import utc_now
from saqr.workflows.research_methods import final_review_items
from saqr.workflows.research_order import SUPPLIER_FOLLOW_UP, SUPPLIER_QUESTION_POLICY, complete_supplier_questions
from test_draft_format_correction import format_flow, hybrid


def test_supported_sdk_by_cedar_remains_a_falcon_question():
    sdk = {'key': 'req:sdk', 'text': 'ROS 2 Jazzy SDK', 'expected': 'ROS 2 Jazzy SDK'}
    falcon = {'id': 'falcon', 'type': 'page', 'source_family': 'supplier',
              'text': 'Falcon lists ROS 2 Jazzy support.', 'supplier_name': 'Falcon',
              'url': 'https://falcon.example/', 'supplier_website': 'https://falcon.example/'}
    cedar = {'id': 'cedar', 'type': 'page', 'source_family': 'supplier',
             'text': 'Cedar lists the ROS 2 Jazzy SDK.', 'supplier_name': 'Cedar',
             'url': 'https://cedar.example/', 'supplier_website': 'https://cedar.example/'}
    for source in (falcon, cedar):
        source['retrieved_at'] = utc_now()
    state = {
        'unified': {'authorization': {'supplier_question_policy': SUPPLIER_QUESTION_POLICY}},
        'sources': [falcon, cedar], 'research_conditions': [sdk],
        'candidates': [dict(name=s['supplier_name'], website=s['supplier_website'], source_id=s['id'],
                            passage=s['text'], summary=s['text'], claims=[], questions=[]) for s in (falcon, cedar)],
    }
    conditions = [{'request_key': 'req:sdk', 'status': 'supported', 'source_refs': ['cedar']}]
    historical = deepcopy(state)
    historical['unified']['authorization'].clear()
    complete_supplier_questions(historical, conditions)
    assert all(not c['questions'] for c in historical['candidates'])

    complete_supplier_questions(state, conditions)
    complete_supplier_questions(state, conditions)
    falcon_lead, cedar_lead = state['candidates']
    assert cedar_lead['questions'] == []
    assert len(falcon_lead['questions']) == 1
    assert falcon_lead['questions'][0]['requirement_key'] == 'req:sdk'
    assert falcon_lead['questions'][0]['question'] == 'Can you confirm ROS 2 Jazzy SDK for the requested purchase?'
    items, _ = final_review_items(state)
    falcon_review = next(i for i in items if i['kind'] == 'candidate_summary' and i['entity']['name'] == 'Falcon')
    assert falcon_review['conditions']['questions'] == falcon_lead['questions']


def test_current_research_wire_requires_neutral_supplier_follow_up(hybrid, repository, monkeypatch):
    case_id, flow, calls = format_flow(hybrid, repository, monkeypatch)
    original = flow._model_request

    def request_for_policy(case, state):
        if state.get('unified'):
            # Exercise the wire from the saved-source fixture without changing its frozen receipt.
            local = deepcopy(state)
            local['unified']['authorization']['supplier_question_policy'] = SUPPLIER_QUESTION_POLICY
            request = original(case, local)
            for key in ('selected_source_ids', 'evidence_refs', 'plan'):
                if key in local:
                    state[key] = local[key]
            return request
        return original(case, state)

    monkeypatch.setattr(flow, '_model_request', request_for_policy)
    view = flow.drive(case_id)
    request = next(q for q, _ in calls if q.task == 'research_plan')
    assert request.prompt_version == 'market-research-structured-v7-supplier-questions', view['reason']
    assert 'price and stock' in request.prompt
    adapter = OpenAIProvider(base_url='https://api.openai.com', api_key='offline')
    wire = adapter.request_body(replace(request, session_id=None))['response_format']['json_schema']
    assert wire['strict']
    branches = wire['schema']['$defs']['ResearchOpenPoint']
    check = Draft202012Validator(branches)
    point = {'question': 'Can you confirm stock?', 'owner': 'supplier', 'material': True}
    assert check.is_valid(point | {'next_action': SUPPLIER_FOLLOW_UP})
    assert not check.is_valid(point | {'next_action': 'Confirm the stock already stated in the catalog.'})
    assert check.is_valid(point | {'owner': 'buyer', 'next_action': 'Ask when the requested window starts.'})
    assert research_view(repository, case_id)['state']['review_current']
