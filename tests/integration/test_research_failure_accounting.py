"""Failed answers can have exact known usage; every transport is authored offline."""
from decimal import Decimal
from io import BytesIO
import json

import pytest

from conftest import create_case
from saqr.controls.budget import reserve, settle
from saqr.model_service.providers import openai_compatible as module
from saqr.model_service.providers.transport import read_stream
from saqr.model_service.receipts import AccountingUnavailable
from saqr.model_service.service import AccountedModelService, valid_usage_count
from saqr.storage.database import json_text, read_json
from test_goal_first_intake import enable, create
from test_goal_research_intake import MESSAGE, NoDiscovery


def setup(client, monkeypatch, *, counts=(974, 32768), outcome='length', rate='1', mutate=None, change_current_rates=False):
    enable(client)
    case = create(client)['id']
    repo = client.app.state.repository
    repo.database.execute("UPDATE cases SET data_label='development_fixture' WHERE id=?", (case,))
    mandate = repo.require_case(case)['mandate']
    repo.database.execute('UPDATE cases SET mandate_json=? WHERE id=?', (json_text({**mandate, 'operating_budget': '1'}), case))
    monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION', rate)
    monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION', rate)
    sent = []

    class Response(BytesIO):
        status = 200
        headers = {'x-request-id': 'authored-failed-intake'}

    def transport(http_request, *, timeout):
        sent.append((json.loads(http_request.data), timeout))
        if change_current_rates:
            monkeypatch.setenv('SAQR_MODEL_INPUT_AED_PER_MILLION', '99')
            monkeypatch.setenv('SAQR_MODEL_OUTPUT_AED_PER_MILLION', '99')
        usage = {'prompt_tokens': counts[0], 'completion_tokens': counts[1]}
        if all(valid_usage_count(n) for n in counts):
            usage['total_tokens'] = sum(counts)
        if outcome == 'nonterminal':
            error = TimeoutError('Authored interrupted stream')
            error.progress = {'phase': 'generating_reasoning', 'http_status': 200,
                'provider_request_id': 'authored-failed-intake', 'partial_response': {'usage': usage, 'choices': []}}
            raise error
        raw = '{"known_details":' if outcome == 'invalid_json' else '{"unexpected_decision":true}'
        events = [{'id': 'authored-failed-response', 'choices': [{'index': 0,
            'delta': {'reasoning_content': 'Authored bounded reasoning'} if outcome == 'length' else {'content': raw},
            'finish_reason': 'length' if outcome == 'length' else 'stop'}]}, {'choices': [], 'usage': usage}]
        wire = ''.join('data: ' + json.dumps(event) + '\n\n' for event in events) + 'data: [DONE]\n\n'
        return Response(json.dumps(read_stream(Response(wire.encode()), lambda _: None)).encode())

    monkeypatch.setattr(module, 'urlopen', transport)
    model = AccountedModelService(repo, module.OpenAICompatibleProvider(
        base_url='https://fixture.invalid', api_key='offline', model_id='IFM/K2-Horizon-375B-A23B'))
    client.app.state.flow.model = model
    client.app.state.flow.search = NoDiscovery()
    if mutate:
        complete = model.complete
        def changed_failure(*args, **kwargs):
            try:
                return complete(*args, **kwargs)
            except module.ModelUnavailable as error:
                mutate(repo, model, error)
                raise
        monkeypatch.setattr(model, 'complete', changed_failure)
    payload = {'message': MESSAGE, 'request_key': 'one-failed-intake', 'max_requests': 4, 'minutes': 2}
    return case, repo, model, sent, payload


@pytest.mark.parametrize('outcome', ['length', 'invalid_json', 'invalid_schema'])
@pytest.mark.parametrize('rate', ['0', '0.5', '1'])
def test_terminal_known_failure_settles_original_configured_charge_and_never_accepts_or_retries_the_answer(client, monkeypatch, outcome, rate):
    case, repo, model, sent, payload = setup(client, monkeypatch, outcome=outcome, rate=rate, change_current_rates=True)
    url = f'/api/cases/{case}/agents/research/prepare'
    result = client.post(url, json=payload)
    assert result.status_code == 200 and result.json()['status'] == 'failed', result.text
    assert len(sent) == 1
    assert not result.json()['state'].get('intake') and not (result.json()['state'].get('order') or {}).get('confirmed')
    row = repo.database.fetch_one('SELECT * FROM model_calls WHERE case_id=?', (case,))
    action = repo.database.fetch_one("SELECT * FROM research_actions WHERE case_id=? AND kind='model'", (case,))
    budget = repo.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?', (action['budget_reservation_id'],))
    state = read_json(repo.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (case,))['state_json'])
    assert row['input_units'] == 974 and row['output_units'] == 32768 and row['usage_state'] == 'reported'
    assert row['usage_receipt_sha256'] and row['status'] == 'failed'
    assert action['status'] == 'failed' and action['usage_state'] == 'reported'
    assert action['charged_units'] == 33742 and action['reserved_units'] >= 33742
    assert action['model_call_id'] == row['id'] and row['operation_key'] == action['id']
    expected = (Decimal(rate) * 33742 / 1_000_000).quantize(Decimal('.000001'))
    assert budget['status'] == 'settled' and Decimal(budget['charged_aed']) == expected
    assert Decimal(action['cost_aed']) == expected and state['price_rates'] == ['0', rate, rate]
    assert sent[0][0]['max_tokens'] == 32768 and sent[0][1] == 60
    assert client.post(url, json=payload).status_code == 200 and len(sent) == 1
    assert client.app.state.flow.research.step(case) is None and len(sent) == 1
    assert repo.database.fetch_one('SELECT * FROM model_calls WHERE id=?', (row['id'],)) == row
    assert repo.database.fetch_one('SELECT * FROM research_actions WHERE id=?', (action['id'],)) == action
    assert repo.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?', (budget['id'],)) == budget
    assert read_json(repo.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (case,))['state_json'])['deadline'] == state['deadline']
    for table in ('suppliers', 'evidence', 'quotations', 'messages', 'outbox'):
        assert not repo.database.fetch_all(f'SELECT * FROM {table} WHERE case_id=?', (case,))


@pytest.mark.parametrize('counts', [(None, None), (974, None), (None, 32768), (True, 32768), (974, -1), ('974', 32768), (974, 1.5)])
@pytest.mark.parametrize('rate', ['0', '1'])
def test_missing_partial_or_invalid_failure_usage_keeps_the_original_full_hold(client, monkeypatch, counts, rate):
    case, repo, _, sent, payload = setup(client, monkeypatch, counts=counts, rate=rate)
    result = client.post(f'/api/cases/{case}/agents/research/prepare', json=payload)
    assert result.status_code == 200 and result.json()['status'] == 'failed', result.text
    action = repo.database.fetch_one("SELECT * FROM research_actions WHERE case_id=? AND kind='model'", (case,))
    budget = repo.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?', (action['budget_reservation_id'],))
    assert action['usage_state'] == 'estimated' and action['charged_units'] == action['reserved_units']
    assert budget['status'] == 'uncertain' and budget['charged_aed'] == budget['reserved_aed']
    assert len(sent) == 1


def test_known_but_nonterminal_stream_usage_stays_held(client, monkeypatch):
    case, repo, _, sent, payload = setup(client, monkeypatch, outcome='nonterminal')
    result = client.post(f'/api/cases/{case}/agents/research/prepare', json=payload)
    assert result.status_code == 200 and result.json()['status'] == 'failed', result.text
    row = repo.database.fetch_one('SELECT * FROM model_calls WHERE case_id=?', (case,))
    assert row['usage_state'] == 'reported' and row['provider_outcome'] == 'timeout_generating_reasoning'
    action = repo.database.fetch_one("SELECT * FROM research_actions WHERE case_id=? AND kind='model'", (case,))
    budget = repo.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?', (action['budget_reservation_id'],))
    assert action['usage_state'] == 'estimated' and budget['status'] == 'uncertain' and len(sent) == 1


@pytest.mark.parametrize('fault', ['reservation', 'observed_count', 'origin', 'scope', 'operation', 'task', 'receipt', 'fingerprint', 'accounting_block'])
def test_untrusted_or_unbound_failure_observation_cannot_settle_a_reservation(client, monkeypatch, fault):
    def mutate(repo, model, error):
        if fault == 'reservation': error.attribution['budget_reservation_id'] = 'budget-unavailable'
        elif fault == 'observed_count': error.attribution['input_units'] = 975
        elif fault == 'accounting_block': model._fault = AccountingUnavailable('Authored receipt audit fault')
        else:
            column, value = {'origin': ('origin', 'case_assistance'), 'scope': ('scope_key', 'other-case'),
                'operation': ('operation_key', 'other-action'), 'task': ('task', 'research_plan'),
                'receipt': ('usage_receipt_sha256', None), 'fingerprint': ('request_fingerprint', None)}[fault]
            repo.database.execute(f'UPDATE model_calls SET {column}=? WHERE id=?', (value, error.attribution['attempt_id']))
    case, repo, _, sent, payload = setup(client, monkeypatch, mutate=mutate)
    result = client.post(f'/api/cases/{case}/agents/research/prepare', json=payload)
    assert result.status_code == 200 and result.json()['status'] == 'failed', result.text
    action = repo.database.fetch_one("SELECT * FROM research_actions WHERE case_id=? AND kind='model'", (case,))
    budget = repo.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?', (action['budget_reservation_id'],))
    assert action['usage_state'] == 'estimated' and action['charged_units'] == action['reserved_units']
    assert budget['status'] == 'uncertain' and budget['charged_aed'] == budget['reserved_aed'] and len(sent) == 1


def test_reported_failure_overrun_keeps_actual_units_and_charge_and_blocks_the_budget(client, monkeypatch):
    case, repo, _, sent, payload = setup(client, monkeypatch, counts=(1_000_000, 32768), rate='1')
    result = client.post(f'/api/cases/{case}/agents/research/prepare', json=payload)
    assert result.status_code == 200 and result.json()['status'] == 'failed', result.text
    action = repo.database.fetch_one("SELECT * FROM research_actions WHERE case_id=? AND kind='model'", (case,))
    budget = repo.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?', (action['budget_reservation_id'],))
    assert action['usage_state'] == 'reported' and action['charged_units'] == 1032768 > action['reserved_units']
    assert budget['status'] == 'overrun' and Decimal(budget['charged_aed']) == Decimal('1.032768')
    assert len(sent) == 1


def test_failed_terminal_usage_keeps_research_ceiling_rounding(client, monkeypatch):
    case, repo, _, sent, payload = setup(client, monkeypatch, counts=(1, 0), outcome='invalid_json', rate='0.5')
    result = client.post(f'/api/cases/{case}/agents/research/prepare', json=payload)
    assert result.status_code == 200 and result.json()['status'] == 'failed', result.text
    action = repo.database.fetch_one("SELECT * FROM research_actions WHERE case_id=? AND kind='model'", (case,))
    budget = repo.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?', (action['budget_reservation_id'],))
    assert action['usage_state'] == 'reported' and action['charged_units'] == 1
    assert action['cost_aed'] == budget['charged_aed'] == '0.000001' and budget['status'] == 'settled'
    assert len(sent) == 1


def test_a_new_known_failure_never_reclassifies_an_unrelated_historical_hold(client, monkeypatch):
    case, repo, _, sent, payload = setup(client, monkeypatch)
    other = create_case(repo, title='Separate historical case')
    with repo.database.transaction() as connection:
        budget = reserve(connection, other, 'historical-uncertain', 'research_model', '0')
        settle(connection, budget, None)
    repo.database.execute('''INSERT INTO model_calls(id,case_id,provider,model_id,prompt_version,status,created_at,dispatch_state,role_contract_version)
        VALUES ('model-historical-unknown',?,'old-provider','old-model','old-version','failed','2000-01-01','attempted',2)''', (other,))
    old_budget = repo.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?', (budget,))
    old_model = repo.database.fetch_one("SELECT * FROM model_calls WHERE id='model-historical-unknown'")
    result = client.post(f'/api/cases/{case}/agents/research/prepare', json=payload)
    assert result.status_code == 200 and result.json()['status'] == 'failed', result.text
    assert repo.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?', (budget,)) == old_budget
    assert repo.database.fetch_one("SELECT * FROM model_calls WHERE id='model-historical-unknown'") == old_model
    assert repo.database.fetch_one('SELECT status FROM budget_reservations WHERE case_id=?', (case,))['status'] == 'settled'
    assert len(sent) == 1


@pytest.mark.parametrize('prices', [None, [], ['0'], ['0', '1'], ['0', '1', '1', '1'], '0,1,1', {'input': '1'}, ['0', True, '1'], ['0', 'NaN', '1']])
def test_failed_usage_guard_requires_the_original_complete_finite_price_shape(client, monkeypatch, prices):
    from saqr.model_service.service import ModelRequest
    case, repo, model, sent, payload = setup(client, monkeypatch)
    result = client.post(f'/api/cases/{case}/agents/research/prepare', json=payload)
    assert result.status_code == 200 and result.json()['status'] == 'failed', result.text
    action = repo.database.fetch_one("SELECT * FROM research_actions WHERE case_id=? AND kind='model'", (case,))
    row = repo.database.fetch_one('SELECT * FROM model_calls WHERE case_id=?', (case,))
    attribution = read_json(action['result_json'])['model']
    state = read_json(repo.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?', (case,))['state_json'])
    request = ModelRequest('research_intake', '', {}, case_id=case, agent='research')
    guard = client.app.state.flow.research._reported_failure_charge
    assert guard(case, action['id'], request, action['budget_reservation_id'], attribution, state) == (33742, '0.033742')
    assert guard(case, action['id'], request, action['budget_reservation_id'], attribution, {**state, 'price_rates': prices}) is None
    assert guard(case, action['id'], request, None, {**attribution, 'budget_reservation_id': None}, state) is None
    assert guard(case, action['id'], request, action['budget_reservation_id'], {**attribution, 'attempt_id': 'model-unavailable'}, state) is None
    assert repo.database.fetch_one('SELECT * FROM model_calls WHERE id=?', (row['id'],)) == row
    assert repo.database.fetch_one('SELECT * FROM research_actions WHERE id=?', (action['id'],)) == action
    assert len(sent) == 1


def test_tiny_research_rate_has_native_terminal_receipt_and_positive_ceiling(client,monkeypatch):
    from fractions import Fraction
    case,repo,model,sent,payload=setup(client,monkeypatch,rate='1e-400',outcome='invalid_json')
    response=client.post(f'/api/cases/{case}/agents/research/prepare',json=payload)
    assert response.status_code==200,response.text
    assert len(sent)==1
    action=repo.database.fetch_one("SELECT * FROM research_actions WHERE case_id=? AND kind='model'",(case,))
    row=repo.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?',(action['budget_reservation_id'],))
    raw=(Fraction('1e-400')*33742)/1000000
    expected=Fraction(-(-raw.numerator*1000000//raw.denominator),1000000)
    assert Fraction(action['cost_aed'])==expected==Fraction('0.000001')
    assert row['status']=='settled' and Fraction(row['charged_aed'])==expected
    assert repo.database.fetch_one('SELECT usage_receipt_sha256 FROM model_calls WHERE case_id=?',(case,))['usage_receipt_sha256']
    assert repo.database.fetch_all('SELECT * FROM outbox')==[]
