"""Exact read-only preparation attribution using constructed native test records."""
import pytest

from conftest import create_case
from saqr.model_service.service import AccountedModelService, ModelRequest, ReplayModelService, UnavailableModelService
from saqr.storage.goal_first import SourcingEntry
from saqr.storage.model_usage import begin_attempt, finish_attempt
from test_goal_first_intake import enable, create, prepare


def preparation(client):
    enable(client)
    case = create(client)['id']
    result = prepare(client, case).json()
    assert result['status'] == 'fallback'
    return client.app.state.repository, case, result['id']


def attempt(repository, case, preparation_id, *, provider=None, task='intake', agent='brief', origin='case_assistance',
            input_units=1508, output_units=1443):
    model = AccountedModelService(repository, provider or ReplayModelService({}))
    ident = begin_attempt(repository, ModelRequest(task, 'Constructed source', {}, case_id=case, agent=agent,
        prompt_version='fixture-preparation', timeout_seconds=120), model, preparation_id, origin=origin)
    finish_attempt(repository, ident, {'model_id': 'IFM/K2-Horizon-375B-A23B', 'input_units': input_units,
        'output_units': output_units, 'finish_reason': 'stop'}, status='failed')
    return ident


def projected(repository, case):
    return SourcingEntry(repository).projection(case)['preparations'][0]


def test_exact_preparation_attempt_reports_counts_without_changing_ledger_or_history(client):
    repository, case, preparation_id = preparation(client)
    ident = attempt(repository, case, preparation_id)
    before_calls = repository.database.fetch_all('SELECT * FROM model_calls')
    before_preparations = repository.database.fetch_all('SELECT * FROM sourcing_preparations')
    result = projected(repository, case)
    assert result['id'] == preparation_id and result['status'] == 'fallback'
    assert result['model'] == {'attempt_id': ident, 'model_id': 'IFM/K2-Horizon-375B-A23B',
        'prompt_version': 'fixture-preparation', 'status': 'failed', 'usage_state': 'reported',
        'input_units': '1508', 'output_units': '1443', 'reasoning_units': None,
        'cached_input_units': None, 'provider_total_units': None}
    assert 'not_sent' not in result['model']
    assert repository.database.fetch_all('SELECT * FROM model_calls') == before_calls
    assert repository.database.fetch_all('SELECT * FROM sourcing_preparations') == before_preparations
    api_result = client.get(f'/api/cases/{case}/working-brief').json()['preparations'][0]
    assert api_result['model'] == result['model'] and api_result['created_at'] == result['created_at']


@pytest.mark.parametrize(('input_units', 'output_units', 'state'), [
    (None, None, 'unknown'), (1508, None, 'partial'), (None, 1443, 'partial'),
    (0, 0, 'reported'), (9007199254740993, 9223372036854775807, 'reported'),
])
def test_exact_native_partial_unknown_zero_and_large_counts_stay_distinct(client, input_units, output_units, state):
    repository, case, preparation_id = preparation(client)
    attempt(repository, case, preparation_id, input_units=input_units, output_units=output_units)
    model = projected(repository, case)['model']
    assert model['input_units'] == (str(input_units) if input_units is not None else None)
    assert model['output_units'] == (str(output_units) if output_units is not None else None)
    assert model['usage_state'] == state and 'not_sent' not in model


def test_out_of_native_range_report_remains_unavailable_with_its_original_invalid_flag(client):
    repository, case, preparation_id = preparation(client)
    ident = attempt(repository, case, preparation_id, output_units=18446744073709551621)
    model = projected(repository, case)['model']
    assert model['input_units'] == '1508' and model['output_units'] is None and model['usage_state'] == 'partial'
    row = repository.database.fetch_one('SELECT output_units,usage_flags_json FROM model_calls WHERE id=?', (ident,))
    assert row['output_units'] is None and 'invalid_output_units' in row['usage_flags_json']


def test_only_native_not_sent_dispatch_projects_unsent_proof(client):
    repository, case, preparation_id = preparation(client)
    attempt(repository, case, preparation_id, provider=UnavailableModelService(), input_units=None, output_units=None)
    assert projected(repository, case)['model']['not_sent'] is True


def test_no_exact_model_attempt_stays_unlinked_without_guessing_zero_or_unsent(client):
    repository, case, _ = preparation(client)
    assert projected(repository, case)['model'] is None


@pytest.mark.parametrize('mismatch', ['case', 'scope', 'origin', 'operation', 'task', 'agent'])
def test_unrelated_or_mismatched_attempt_cannot_supply_preparation_usage(client, mismatch):
    repository, case, preparation_id = preparation(client)
    other = create_case(repository, title='Another constructed case')
    if mismatch == 'agent':
        with pytest.raises(ValueError):
            attempt(repository, case, preparation_id, task='intake', agent='qualification')
        assert projected(repository, case)['model'] is None
        return
    ident = attempt(repository, other if mismatch == 'case' else case,
        'another-operation' if mismatch == 'operation' else preparation_id,
        task='agent_conversation' if mismatch == 'task' else 'intake',
        agent='qualification' if mismatch == 'agent' else 'brief',
        origin='market_research' if mismatch == 'origin' else 'case_assistance')
    if mismatch == 'scope':
        repository.database.execute('UPDATE model_calls SET scope_key=? WHERE id=?', (other, ident))
    assert projected(repository, case)['model'] is None


def test_ambiguous_native_mapping_is_unavailable_instead_of_selecting_an_attempt(client):
    repository, case, preparation_id = preparation(client)
    ident = attempt(repository, case, preparation_id)
    row = repository.database.fetch_one('SELECT * FROM model_calls WHERE id=?', (ident,))
    # The production unique index normally prevents this. Simulate damaged legacy custody fail-closed.
    repository.database.execute('DROP INDEX model_usage_operation')
    row['id'] = 'model_second_ambiguous_fixture'
    columns = ','.join(row)
    repository.database.execute(f"INSERT INTO model_calls ({columns}) VALUES ({','.join('?' for _ in row)})", tuple(row.values()))
    assert projected(repository, case)['model'] is None


def test_preparation_projection_retains_its_existing_ten_attempt_bound(client):
    repository, case, first = preparation(client)
    for number in range(10):
        assert prepare(client, case, key='another-preparation-' + str(number)).status_code == 200
    preparations = SourcingEntry(repository).projection(case)['preparations']
    assert len(preparations) == 10 and first not in {item['id'] for item in preparations}
    assert len(repository.database.fetch_all('SELECT * FROM sourcing_preparations WHERE case_id=?', (case,))) == 11
