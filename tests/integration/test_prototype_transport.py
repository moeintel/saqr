"""Actual workflow/accounting boundary, with an offline HTTP response only."""
from io import BytesIO
import json
from decimal import Decimal
from urllib.error import HTTPError

import pytest

from saqr.controls.operations import acting_as
from saqr.model_service.providers.openai_compatible import OpenAICompatibleProvider
from saqr.model_service.service import ModelRequest, ModelUnavailable
from saqr.prototype import PrototypeModelService
from saqr.prototype_workspace import workspace, seed


def configured(tmp_path, monkeypatch, *, content=None, error=False, usage=True):
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION', '1')
    monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION', '2')
    app = workspace(tmp_path); manifest = seed(app)
    allowance = app.state.prototype; allowance.arm_once()
    provider = OpenAICompatibleProvider(base_url='https://offline.invalid', api_key='offline',
                                        model_id='IFM/K2-Horizon-375B-A23B')
    app.state.flow.model = PrototypeModelService(app.state.repository, provider, allowance)
    sent = []

    class Response(BytesIO):
        status = 200
        headers = {'x-request-id': 'authored-response'}

    def transport(request, **kwargs):
        sent.append(json.loads(request.data))
        answer = content(sent[-1]) if callable(content) else content
        payload = {'error': {'code': 'wrong_api_format'}} if error else {
            'choices': [{'finish_reason': 'stop', 'message': {'content': answer if isinstance(answer, str) else json.dumps(answer or {})}}]}
        if usage:
            payload['usage'] = {'prompt_tokens': 17, 'completion_tokens': 19, 'total_tokens': 36}
        raw = json.dumps(payload).encode()
        if error:
            raise HTTPError('https://offline.invalid', 400, 'Rejected', {}, BytesIO(raw))
        return Response(raw)

    monkeypatch.setattr('saqr.model_service.providers.openai_compatible.urlopen', transport)
    return app, manifest, sent


@pytest.mark.parametrize('body,expected', [
    ({'text': 'Please confirm the requested chair terms.', 'source_ids': []}, 'proposed'),
    ({'text': 'Missing the mandatory source array.'}, 'failed'),
])
def test_native_rfq_uses_supported_wire_and_keeps_reported_failure_cost(tmp_path, monkeypatch, body, expected):
    app, manifest, sent = configured(tmp_path, monkeypatch, content=body)
    repo = app.state.repository; case = manifest['cases']['outreach']
    supplier = repo.suppliers(case)[0]['id']
    with app.state.prototype.validation_scope(), acting_as(manifest['actor']):
        result = app.state.flow.generate_draft(case, {'surface': 'rfq', 'supplier_id': supplier, 'request_key': 'wire-proof'})
    assert result['status'] == expected
    assert len(sent) == 1 and sent[0]['response_format'] == {'type': 'json_object'}
    assert sent[0]['stream_options'] == {'include_usage': True}
    row = repo.database.fetch_one('SELECT * FROM model_calls')
    assert row['status'] == ('succeeded' if expected == 'proposed' else 'failed')
    assert row['usage_state'] == 'reported' and row['usage_receipt_sha256']
    state = app.state.prototype.snapshot()
    assert state['unsettled_requests'] == 0
    assert Decimal(state['charged_aed']) == Decimal('0.000055')
    assert repo.database.fetch_one('SELECT count(*) n FROM outbox')['n'] == 0


def test_research_reported_usage_settles_global_envelope_before_native_caller_settlement(tmp_path, monkeypatch):
    from saqr.controls.budget import reserve, settle, policy_binding
    from saqr.storage.database import json_text,utc_now
    from datetime import datetime,UTC,timedelta
    app, manifest, sent = configured(tmp_path, monkeypatch)
    repo = app.state.repository; case = manifest['cases']['research']
    request = ModelRequest('research_plan', 'Constructed research input', {'type': 'object'},
                           case_id=case, agent='research')
    with repo.database.transaction() as con:
        original=policy_binding(['0','1','2'],rounding='research-ceiling-six')
        reservation = reserve(con, case, 'research-proof', 'research_plan', '0.1',binding=original)
        con.execute('INSERT INTO market_research(case_id,request_key,requirement_version,status,reason,state_json,lease_token,lease_until,created_at,updated_at) VALUES (?,?,1,?,?,?,?,?,?,?)',
            (case,'research-proof','running','Authored native caller',json_text({'price_rates':['0','1','2'],'operating_policy':original}),'fixture',(datetime.now(UTC)+timedelta(minutes=1)).isoformat(),utc_now(),utc_now()))
        con.execute("INSERT INTO research_actions(id,case_id,request_key,kind,status,input_json,started_at,budget_reservation_id) VALUES (?,?,?,'model','running','{}',?,?)",('research-proof',case,'research-proof',utc_now(),reservation))
    with app.state.prototype.validation_scope(), acting_as(manifest['actor']):
        result = app.state.flow.model.complete(request, operation_key='research-proof',
                                               origin='market_research', reservation_id=reservation)
    assert result.cost_aed is None  # Research, not _with_budget, owns this native reservation.
    assert app.state.prototype.snapshot()['unsettled_requests'] == 0
    assert Decimal(app.state.prototype.snapshot()['charged_aed']) == Decimal('0.000055')
    with repo.database.transaction() as con:
        settle(con, reservation, '0.000055',binding=original)
    assert len(sent) == 1


@pytest.mark.parametrize('valid', [True, False])
def test_native_saved_research_requests_json_and_terminal_usage(tmp_path, monkeypatch, valid):
    from saqr.contracts.research import ResearchStart
    from test_market_research_loop import fixture_assessment
    schema_issues = []
    def answer(body):
        if not valid:
            return {'unexpected': 'An invalid answer must remain rejected.'}
        context = json.loads(body['messages'][1]['content'].split('\n', 1)[1])
        source = next(s for s in context['sources'] if s['type'] == 'saved_record')
        result = fixture_assessment({'action':'finish', 'outcome':'diminishing_returns',
            'rationale':'The constructed passage leaves date and availability unresolved.',
            'plan':context['plan'],
            'coverage':[{'area':context['plan'][0],'status':'needs_supplier',
                'source_ids':[source['id']], 'requirement_keys':[]}],
            'findings':[{'statement':'The constructed source states photography services in Abu Dhabi.',
                'source_id':source['id'], 'passage':source['text']}],
            'gaps':['Confirm date and availability before supplier qualification.']}, context)
        result.update(action={'kind':'finish'}, candidates={}, finding_updates=[])
        from jsonschema import Draft202012Validator
        schema = json.loads(body['messages'][0]['content'].split(': ', 1)[1])
        schema_issues.extend(f'{error.json_path}: {error.message}' for error in Draft202012Validator(schema).iter_errors(result))
        return result
    app, manifest, sent = configured(tmp_path, monkeypatch, content=answer)
    case = manifest['cases']['research']; repo = app.state.repository
    from saqr.integrations.search.replay import DisabledSearchAdapter
    app.state.flow.search = DisabledSearchAdapter()  # Preserve the earlier nonunified wire regression.
    with app.state.prototype.validation_scope(), acting_as(manifest['actor']):
        app.state.flow.research.start(case, ResearchStart(goal=repo.require_case(case)['description'],
            location='Abu Dhabi', source_mode='case', automatic_public=False,
            request_key='native-wire', max_requests=12, minutes=10, max_cost_aed='3').model_dump(mode='json'), manifest['actor'])
        result = app.state.flow.research.drive(case)
    assert not schema_issues, schema_issues
    assert result['status'] == ('diminishing_returns' if valid else 'failed')
    assert len(sent) == 1
    assert sent[0]['response_format'] == {'type':'json_object'}
    assert sent[0]['stream_options'] == {'include_usage':True}
    call = repo.database.fetch_one('SELECT * FROM model_calls')
    assert call['prompt_version'] == 'market-research-structured-v6-json'
    assert call['usage_state'] == 'reported'
    assert app.state.prototype.snapshot()['unsettled_requests'] == 0
    assert Decimal(app.state.prototype.snapshot()['charged_aed']) == Decimal('0.000055')
    historical = ModelRequest('research_plan', 'Historical request', {'type':'object'},
        case_id=case, agent='supplier_intelligence', capability='research',
        prompt_version='market-research-structured-v5-draft-format')
    old_body = app.state.flow.model._provider.request_body(historical)
    assert 'stream_options' not in old_body and 'response_format' not in old_body


def test_unknown_http400_cannot_be_zeroed_or_retried(tmp_path, monkeypatch):
    app, manifest, sent = configured(tmp_path, monkeypatch, error=True, usage=False)
    repo = app.state.repository; case = manifest['cases']['outreach']
    request = ModelRequest('rfq', 'Constructed RFQ', {}, case_id=case, agent='outreach')
    with app.state.prototype.validation_scope(), acting_as(manifest['actor']):
        with pytest.raises(ModelUnavailable):
            app.state.flow.model.complete(request, operation_key='rejected')
        with pytest.raises(ModelUnavailable, match='Unsettled'):
            app.state.flow.model.complete(request, operation_key='no-retry')
    assert len(sent) == 1
    assert app.state.prototype.snapshot()['unsettled_requests'] == 1
    row = repo.database.fetch_one('SELECT * FROM model_calls')
    assert row['provider_outcome'] == 'request_format_rejected' and row['usage_state'] == 'unknown'


def test_browser_text_and_changed_sources_cannot_enter_or_refresh_the_allowance(tmp_path, monkeypatch):
    app, manifest, sent = configured(tmp_path, monkeypatch)
    repo = app.state.repository; case = manifest['cases']['brief']
    request = ModelRequest('rfq', 'Unapproved browser text', {}, case_id=case, agent='outreach')
    with pytest.raises(ModelUnavailable, match='authored synthetic validation'):
        app.state.flow.model.complete(request, operation_key='browser')
    before = repo.database.fetch_one('SELECT * FROM prototype_inputs WHERE case_id=?', (case,))
    repo.database.execute("UPDATE cases SET description='Unapproved changed source' WHERE id=?", (case,))
    with pytest.raises(Exception):
        app.state.prototype.approve_synthetic_inputs(case)
    with app.state.prototype.validation_scope(), pytest.raises(ModelUnavailable, match='inputs changed'):
        app.state.flow.model.complete(request, operation_key='changed')
    assert repo.database.fetch_one('SELECT * FROM prototype_inputs WHERE case_id=?', (case,)) == before
    assert not sent and app.state.prototype.snapshot()['requests'] == 0
