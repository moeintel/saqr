"""Financial evidence cannot borrow capacity-only completion authority."""
from copy import deepcopy

import pytest

from conftest import create_case
from saqr.controls.budget import reconcile, reconcile_legacy, reserve, settle
from saqr.storage.database import json_text, read_json


def held(repository, case, key='fixture-attempt', maximum='0.5'):
    with repository.database.transaction() as con:
        mandate = read_json(con.execute('SELECT mandate_json FROM cases WHERE id=?', (case,)).fetchone()[0])
        con.execute('UPDATE cases SET mandate_json=? WHERE id=?', (json_text({**mandate, 'operating_budget': '2'}), case))
        reservation = reserve(con, case, key, 'fixture_model', maximum)
        settle(con, reservation)
    model = 'fixture-model-' + key
    repository.database.execute('''INSERT INTO model_calls
        (id,case_id,provider,model_id,prompt_version,status,created_at,budget_reservation_id,usage_state,role_contract_version,agent,capability,task)
        VALUES (?,?,'fixture-provider','fixture-model','fixture-v1','failed','2026-10-01',?,'unknown',2,'lead','brief','intake')''',
        (model, case, reservation))
    return reservation, model


def evidence(repository, case, value, *, status='supported', claim_type='billing'):
    return repository.add_evidence(case, dict(claim_key='fixture-billing', claim_type=claim_type,
        value=value, evidence_status=status, source_label='Reviewed synthetic invoice',
        passage='Synthetic provider invoice for this exact fixture; no external request occurred.'))


def unchanged(repository):
    return {table: repository.database.fetch_all('SELECT * FROM ' + table + ' ORDER BY rowid')
            for table in ['budget_reservations', 'model_calls', 'evidence', 'audit_log']}


def invoice(case, reservation, model, **changes):
    return dict(case_id=case, budget_reservation_id=reservation, model_call_id=model,
                actual_aed='0.1', currency='AED', provider_invoice_observed=True, **changes)


@pytest.mark.parametrize('value', [
    {'provider_completed': True, 'provider_invoice_observed': False, 'provider_usage_observed': False},
    {'provider_completed': True},
    {'provider_completed': True, 'actual_aed': '0.1'},
    None, True, False, [], ['0.1 AED'], 'Provider operation completed', '',
])
def test_completion_or_noninvoice_value_cannot_release_held_money(repository, value):
    case = create_case(repository); reservation, model = held(repository, case)
    source = evidence(repository, case, value)
    before = unchanged(repository)
    with pytest.raises(ValueError):
        reconcile(repository, case, reservation, '0.1', source, 'Explicit fixture billing review')
    assert unchanged(repository) == before


@pytest.mark.parametrize('change', [
    {'budget_reservation_id': 'different-reservation'}, {'case_id': 'different-case'},
    {'operation_key': 'different-operation'}, {'model_call_id': 'missing-model'},
    {'model_call_id': {}}, {'model_call_id': None}, {'actual_aed': '0'},
    {'actual_aed': '-1'}, {'actual_aed': 'NaN'}, {'currency': 'USD'},
    {'provider_invoice_observed': False}, {'provider_invoice_observed': 'true'},
    {'provider_invoice_observed': 1}, {'provider_invoice_observed': None},
])
def test_structured_invoice_must_match_exact_native_target_and_amount(repository, change):
    case = create_case(repository); reservation, model = held(repository, case)
    value = invoice(case, reservation, model); value.update(change)
    source = evidence(repository, case, value); before = unchanged(repository)
    with pytest.raises(ValueError):
        reconcile(repository, case, reservation, '0.1', source, 'Explicit fixture invoice review')
    assert unchanged(repository) == before


@pytest.mark.parametrize('missing', ['actual_aed', 'budget_reservation_id'])
def test_structured_financial_evidence_needs_explicit_amount_and_reservation(repository, missing):
    case = create_case(repository); reservation, model = held(repository, case)
    value = invoice(case, reservation, model); value.pop(missing)
    source = evidence(repository, case, value)
    with pytest.raises(ValueError):
        reconcile(repository, case, reservation, '0.1', source, 'Explicit fixture invoice review')
    assert repository.database.fetch_one('SELECT status FROM budget_reservations WHERE id=?', (reservation,))['status'] == 'uncertain'


def test_another_model_in_same_case_cannot_supply_exact_attempt_binding(repository):
    case = create_case(repository); reservation, model = held(repository, case, 'one')
    _other_reservation, other_model = held(repository, case, 'two', maximum='0')
    source = evidence(repository, case, invoice(case, reservation, other_model)); before = unchanged(repository)
    with pytest.raises(ValueError, match='different model attempt'):
        reconcile(repository, case, reservation, '0.1', source, 'Review correct model identity')
    assert unchanged(repository) == before


def test_exact_invoice_settles_money_without_rewriting_unknown_model_observation(repository):
    case = create_case(repository); reservation, model = held(repository, case)
    original = deepcopy(repository.database.fetch_one('SELECT * FROM model_calls WHERE id=?', (model,)))
    source = evidence(repository, case, {**invoice(case, reservation, model), 'operation_key': 'fixture-attempt',
                                     'provider_completed': True, 'provider_usage_observed': False})
    reconcile(repository, case, reservation, '0.10', source, 'Reviewed actual invoice; token usage remains unknown')
    settled = repository.database.fetch_one('SELECT * FROM budget_reservations WHERE id=?', (reservation,))
    assert settled['status'] == 'settled' and settled['charged_aed'] == '0.10'
    assert repository.database.fetch_one('SELECT * FROM model_calls WHERE id=?', (model,)) == original
    assert original['usage_state'] == 'unknown' and original['input_units'] is None
    assert repository.database.fetch_one("SELECT id FROM audit_log WHERE event_type='budget_reconciled'")


@pytest.mark.parametrize('value', ['0.1 AED', 'AED 0.1', '0.10'])
def test_existing_reviewed_invoice_amounts_remain_supported(repository, value):
    case = create_case(repository); reservation, _model = held(repository, case)
    source = evidence(repository, case, value)
    reconcile(repository, case, reservation, '0.1', source, 'Reviewed explicit final invoice amount')
    assert repository.database.fetch_one('SELECT status FROM budget_reservations WHERE id=?', (reservation,))['status'] == 'settled'


@pytest.mark.parametrize('value', ['0 AED', 0, 0.1, '0.2 AED', 'USD 0.1', float('inf')])
def test_scalar_invoice_amount_cannot_be_changed_or_taken_from_another_currency(repository, value):
    case = create_case(repository); reservation, _model = held(repository, case)
    source = evidence(repository, case, value); before = unchanged(repository)
    with pytest.raises(ValueError):
        reconcile(repository, case, reservation, '0.1', source, 'Do not infer an invoice amount')
    assert unchanged(repository) == before


def legacy(repository, case):
    repository.database.execute('''INSERT INTO model_calls
        (id,case_id,provider,model_id,prompt_version,status,created_at,usage_state)
        VALUES ('fixture-legacy',?,'old-provider','old-model','old-v1','failed','2026-10-01','unknown')''', (case,))


@pytest.mark.parametrize('value', [
    {'provider_completed': True, 'provider_invoice_observed': False},
    {'actual_aed': '2', 'billing_scope': 'legacy_case_total', 'budget_reservation_id': 'per-attempt'},
    {'actual_aed': '2', 'billing_scope': 'legacy_case_total', 'model_call_id': 'fixture-legacy'},
    {'actual_aed': '2', 'billing_scope': 'legacy_case_total', 'operation_key': 'per-attempt'},
    {'actual_aed': '2', 'billing_scope': 'one_request'},
    {'actual_aed': '3', 'billing_scope': 'legacy_case_total'},
])
def test_legacy_aggregate_cannot_reuse_completion_or_per_attempt_evidence(legacy_repository, value):
    repository = legacy_repository
    case = create_case(repository); legacy(repository, case)
    repository.database.migrate()
    source = evidence(repository, case, value); before = unchanged(repository)
    with pytest.raises(ValueError):
        reconcile_legacy(repository, case, '2', source, 'Review every historical charge first')
    assert unchanged(repository) == before


def test_explicit_structured_historical_total_keeps_original_unknown_usage(legacy_repository):
    repository = legacy_repository
    case = create_case(repository); legacy(repository, case)
    repository.database.migrate()
    source = evidence(repository, case, {'actual_aed': '2', 'currency': 'AED', 'case_id': case,
                                     'billing_scope': 'legacy_case_total', 'provider_invoice_observed': True})
    reconcile_legacy(repository, case, '2', source, 'Reviewed aggregate historical invoice')
    model = repository.database.fetch_one("SELECT * FROM model_calls WHERE id='fixture-legacy'")
    assert model['usage_state'] == 'unknown' and model['input_units'] is None and model['output_units'] is None
    assert model['provider'] == 'old-provider' and model['budget_reservation_id']
    assert repository.database.fetch_one('SELECT charged_aed FROM budget_reservations')['charged_aed'] == '2'


def test_completion_only_financial_reconciliation_is_rejected_at_existing_api(client):
    case = client.post('/api/demo').json()['id']; repo = client.app.state.repository
    reservation, model = held(repo, case)
    source = evidence(repo, case, {'model_call_id': model, 'provider_completed': True,
                                 'provider_invoice_observed': False, 'provider_usage_observed': False})
    before = unchanged(repo)
    result = client.post(f'/api/cases/{case}/operating-budget/{reservation}/reconcile', json={
        'actual_aed': '0', 'billing_evidence_id': source, 'note': 'Completion-only evidence proves no bill'})
    assert result.status_code == 409, result.text
    assert 'Completion evidence' in result.json()['detail']
    assert unchanged(repo) == before
