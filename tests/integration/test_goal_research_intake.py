"""Goal-first language intake precedes discovery scope; all execution stays native."""
from datetime import UTC, datetime, timedelta

import pytest

from saqr.controls.budget import reserve, settle
from saqr.controls.operations import RuntimeControl
from saqr.controls.provider_data import ProviderDataPermissions
from saqr.integrations.search.replay import ReplaySearchAdapter
from saqr.model_service.service import AccountedModelService, ModelResponse, ReplayModelService
from saqr.storage.database import json_text, read_json
from saqr.workflows.goal_runner import research_block
from test_goal_first_intake import create, enable
from test_shared_budget import PaidFixture, mandate


MESSAGE = 'Find two photographers for five hours each for a university event in Abu Dhabi.'
INTAKE = dict(goal=MESSAGE, mode='suppliers', category_group='Marketing & Media',
              specific_purchase='Event photography', location='Abu Dhabi',
              known_details=[dict(label='Crew', value='two photographers', passage='two photographers', role='supplier_requirement')],
              questions=[], unknowns=['Event date', 'Budget'])


class IntakeModel(ReplayModelService):
    def __init__(self):
        super().__init__({})
        self.calls = []

    def complete(self, request):
        self.calls.append(request)
        assert request.task == 'research_intake'
        return ModelResponse(INTAKE, 'development_replay', 'intake-fixture', '1', 1, 100, 50)


class NoDiscovery(ReplaySearchAdapter):
    def __init__(self):
        super().__init__([])

    def execute(self, *args, **kwargs):
        raise AssertionError('Language intake must not search, read or collect sources')


def start_intake_state(client):
    actor = enable(client)
    case = create(client)['id']
    flow = client.app.state.flow
    flow.model = IntakeModel()
    flow.search = NoDiscovery()
    flow.research.start(case, dict(goal=MESSAGE, location='', mode='overview', depth='quick',
        request_key='intake-state', max_requests=4, minutes=2, _intake_only=True), principal_id=actor)
    row = flow.repository.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (case,))
    state = read_json(row['state_json'])
    state['pending'] = dict(action='intake', task='research_intake')
    return actor, case, state


def test_goal_intake_interprets_before_scope_without_search_or_requirement_confirmation(client):
    enable(client)
    case = create(client)['id']
    model = IntakeModel()
    client.app.state.flow.model = model
    client.app.state.flow.search = NoDiscovery()
    body = dict(message=MESSAGE, request_key='intake-only', max_requests=4, minutes=2)
    response = client.post(f'/api/cases/{case}/agents/research/prepare', json=body)
    assert response.status_code == 200, response.text
    research = response.json()
    assert research['status'] == 'prepared'
    assert research['state']['intake_proposal']['location'] == 'Abu Dhabi'
    assert len(model.calls) == 1 and research['usage']['requests'] == 1
    assert not (research['state'].get('order') or {}).get('confirmed')
    assert client.post(f'/api/cases/{case}/agents/research/prepare', json=body).status_code == 200
    assert len(model.calls) == 1
    assert client.app.state.flow.research.step(case) is None
    view = client.get(f'/api/cases/{case}').json()
    assert view['goal_first']['confirmed_requirement_version'] is None
    assert view['mandate']['allowed_actions'] == [] and view['mandate']['operating_budget'] == '0'
    assert len(view['research']['actions']) == 1 and view['research']['actions'][0]['kind'] == 'model'
    for table in ('suppliers', 'evidence', 'quotations', 'messages', 'outbox'):
        assert client.app.state.database.fetch_all(f'SELECT * FROM {table} WHERE case_id=?', (case,)) == []


@pytest.mark.parametrize('boundary,code', [
    ('actor', 'case_access'), ('stop', 'case_stopped'), ('pause', 'case_paused'),
    ('inputs', 'inputs_pending'), ('deadline', 'original_research_limits'),
    ('accounting', 'research_accounting'),
])
def test_intake_keeps_native_common_boundaries(client, boundary, code):
    actor, case, state = start_intake_state(client)
    repo = client.app.state.repository
    if boundary == 'actor':
        client.app.state.access.revoke_case(actor, case)
    elif boundary == 'stop':
        repo.stop_case(case, 'Synthetic stop before language intake')
    elif boundary == 'pause':
        repo.database.execute("UPDATE working_briefs SET control_state='paused' WHERE case_id=?", (case,))
    elif boundary == 'inputs':
        repo.database.execute("UPDATE working_briefs SET input_state='awaiting_inputs' WHERE case_id=?", (case,))
    elif boundary == 'deadline':
        state['deadline'] = (datetime.now(UTC) - timedelta(seconds=1)).isoformat()
    else:
        with repo.database.transaction() as connection:
            reservation = reserve(connection, case, 'synthetic-uncertain', 'model', '0')
            settle(connection, reservation, None)
    assert research_block(repo, case, actor, state)['code'] == code
    assert repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (case,)) == []


def test_discovery_still_requires_confirmed_scope_after_intake_gate_fix(client):
    actor, case, state = start_intake_state(client)
    assert research_block(client.app.state.repository, case, actor, state) is None
    state['pending'] = None
    assert research_block(client.app.state.repository, case, actor, state)['code'] == 'research_scope_required'


def test_intake_cannot_reset_or_exceed_original_request_allowance(client):
    enable(client)
    case = create(client)['id']
    model = IntakeModel()
    client.app.state.flow.model = model
    client.app.state.flow.search = NoDiscovery()
    for index in range(5):
        response = client.post(f'/api/cases/{case}/agents/research/prepare', json=dict(
            message=MESSAGE, request_key='intake-'+str(index), max_requests=4, minutes=2))
        assert response.status_code == 200, response.text
    assert response.json()['status'] == 'needs_review'
    research = client.get(f'/api/cases/{case}').json()['research']
    assert len(model.calls) == 4 and research['usage']['requests'] == 4
    assert research['state']['limits']['max_requests'] == 4


class PaidIntake(PaidFixture):
    def complete(self, request):
        self.calls += 1
        assert request.task == 'research_intake'
        return ModelResponse(INTAKE, 'openai_compatible', self.model_id, '1', 1, 100, 50)


@pytest.mark.parametrize('boundary', ['provider_permission', 'budget', 'drain', 'capacity'])
def test_intake_retains_provider_budget_and_shared_admission(client, monkeypatch, boundary):
    actor = enable(client)
    case = create(client)['id']
    repo = client.app.state.repository
    provider = PaidIntake()
    model = AccountedModelService(repo, provider)
    client.app.state.flow.model = model
    client.app.state.flow.search = NoDiscovery()
    for key in ('SAQR_MODEL_INPUT_AED_PER_MILLION', 'SAQR_MODEL_OUTPUT_AED_PER_MILLION'):
        monkeypatch.setenv(key, '1')
    if boundary != 'budget':
        mandate(repo, case, '1')
    if boundary != 'provider_permission':
        ProviderDataPermissions(repo).approve(case_id=case, provider_binding=model.binding_id,
            tasks=['research_intake'], approved_by=actor, terms_confirmed=True, hours=1,
            reason='Synthetic intake data, exact receiving service and purpose reviewed for offline tests.')
    if boundary == 'drain':
        runtime = RuntimeControl(repo.database)
        runtime.set_draining(actor=actor, expected_version=runtime.snapshot()['version'], reason='Synthetic intake admission fence')
    held = None
    if boundary == 'capacity':
        held = RuntimeControl(repo.database).acquire(repo, kind='model', key='synthetic-held-slot', case_id=case, actor=actor, units=1)
    response = client.post(f'/api/cases/{case}/agents/research/prepare', json=dict(
        message=MESSAGE, request_key='blocked-'+boundary, max_requests=4, minutes=2))
    assert response.status_code == 409, response.text
    assert provider.calls == 0
    assert repo.database.fetch_all('SELECT * FROM model_calls WHERE case_id=?', (case,)) == []
    assert repo.database.fetch_all('SELECT * FROM research_actions WHERE case_id=?', (case,)) == []
    if held:
        RuntimeControl(repo.database).finish(held, units=0)
