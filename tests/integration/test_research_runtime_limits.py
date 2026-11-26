from test_market_research_loop import fixture_assessment
"""Approved output headroom preserves budgets and exact coverage validation."""
from copy import deepcopy
from decimal import Decimal, ROUND_CEILING

import pytest

from conftest import create_case
from saqr.contracts.research import ResearchDecision
from saqr.integrations.search.replay import ReplaySearchAdapter
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import ModelResponse, ModelUnavailable
from saqr.storage.database import json_text
from saqr.workflows.market_research import ResearchFlow
from test_market_research_loop import start
from test_research_review import drafted


def test_planning_and_review_headroom_preserve_total_limits_and_release_checks(repository):
    case, flow, _, model, state = drafted(repository)
    assert all(request.max_output_tokens == 4096 for request in model.calls)
    assert flow._model_request(case, state).max_output_tokens == 4096
    assert state['limits']['max_requests'] == 12
    assert state['limits']['max_model_units'] == 216000
    assert state['initial_minutes'] == 5
    assert state['review']['complete'] is False
    done = flow.drive(case)
    assert done['status'] == 'ready_for_qualification'
    assert done['state']['review_current'] is True


@pytest.mark.parametrize('task,output_limit', [('research_plan',4096), ('research_intake',1800)])
@pytest.mark.parametrize('lost_response', [False, True])
def test_each_request_reserves_its_output_ceiling_at_the_output_price(
        repository, monkeypatch, task, output_limit, lost_response):
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION', '1')
    monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION', '7')
    case = create_case(repository)
    mandate = {**repository.require_case(case)['mandate'], 'operating_budget':'1'}
    repository.database.execute('UPDATE cases SET mandate_json=? WHERE id=?', (json_text(mandate),case))

    class MeteredFixture(OpenAICompatibleProvider):
        def __init__(self):
            super().__init__(base_url='https://fixture.example.com', api_key='fixture-only', model_id='budget-fixture')
            self.calls = 0

        def complete(self, request):
            self.calls += 1
            assert request.task == task and request.max_output_tokens == output_limit
            bound = len(request.prompt.encode()) + len(json_text(request.response_schema).encode()) + 2048
            expected = ((Decimal(bound) + 7 * output_limit) / 1_000_000).quantize(
                Decimal('.000001'), rounding=ROUND_CEILING)
            reservation = repository.database.fetch_one(
                "SELECT * FROM budget_reservations WHERE case_id=? AND status='reserved'", (case,))
            assert reservation and Decimal(reservation['reserved_aed']) == expected
            if lost_response:
                raise ModelUnavailable('Fixture response lost after dispatch')
            body = ({'goal':'Find photography suppliers in Abu Dhabi', 'location':'Abu Dhabi'}
                    if task == 'research_intake' else
                    {'action':'finish','outcome':'diminishing_returns','plan':['Capability'],
                     'rationale':'Current evidence remains incomplete.'})
            if request.task=='research_plan':body=fixture_assessment(body,__import__('json').loads(request.prompt.split('\n',1)[1]))
            return ModelResponse(body, 'openai_compatible', self.model_id, '1', 1, 100, 50,finish_reason='stop')

    model = MeteredFixture()
    flow = ResearchFlow(repository, model, ReplaySearchAdapter([]))
    if task == 'research_intake':
        result = flow.prepare(case, {'message':'Find photography suppliers in Abu Dhabi',
            'request_key':'intake-ceiling','max_requests':12,'minutes':5})
    else:
        flow.start(case, {'goal':'Find photography suppliers in Abu Dhabi','location':'Abu Dhabi',
            'depth':'standard','request_key':'planner-ceiling','max_requests':12,'minutes':5})
        flow.step(case) # required local retrieval precedes a paid planning request
        result = flow.step(case)
    row = repository.database.fetch_one("SELECT * FROM budget_reservations WHERE case_id=? AND kind='research_model'", (case,))
    assert model.calls == 1
    if lost_response:
        assert result['status'] == 'failed'
        assert row['status'] == 'uncertain' and row['charged_aed'] == row['reserved_aed']
        action = repository.database.fetch_one("SELECT * FROM research_actions WHERE case_id=? AND kind='model'", (case,))
        assert action['cost_aed'] == row['reserved_aed']
        assert flow.step(case) is None and model.calls == 1
    else:
        assert result['status'] == ('prepared' if task == 'research_intake' else 'diminishing_returns')
        assert row['status'] == 'settled'
        assert Decimal(row['charged_aed']) == Decimal('0.000450')


@pytest.mark.parametrize('include_finish,expected_output', [(True,16384), (False,12288)])
def test_closing_reservation_covers_each_larger_response(repository, include_finish, expected_output):
    case, flow, _, _, _ = start(repository)
    state = flow.repository.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (case,))
    import json
    state = json.loads(state['state_json'])
    state['price_rates'] = ['0','0','1']
    state['review'] = {'batches':[[],[],[]]}
    closing = flow._closure_allowance(state, include_finish=include_finish)
    assert Decimal(closing['cost_aed']) == Decimal(expected_output) / 1_000_000


@pytest.mark.parametrize('field', ['coverage','coverage_updates'])
@pytest.mark.parametrize('area,accepted', [('Capability',True), ('Supplier capability',False)])
def test_coverage_still_requires_an_exact_plan_label(repository, field, area, accepted):
    case, flow, _, _, _ = start(repository)
    from saqr.workflows.market_research import research_view
    state = deepcopy(research_view(repository, case)['state'])
    decision = ResearchDecision.model_validate({'action':'search','query':'Abu Dhabi photography',
        'plan':['Capability'],'rationale':'Inspect stated supplier capability.',
        field:[{'area':area,'status':'open','requirement_keys':['lead_time_days']} ]})
    if accepted:
        flow._apply_decision(case, state, decision)
        assert state['coverage'][0]['area'] == 'Capability'
    else:
        with pytest.raises(ValueError, match='current plan'):
            flow._apply_decision(case, state, decision)
