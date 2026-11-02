"""Atomic AED reservation shared by research and case language tools.

Uncertain usage is held across restart. It is never released by a retry.
"""
from decimal import Decimal, InvalidOperation
from uuid import uuid4

from saqr.storage.database import read_json, utc_now


def amount(value):
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError('A finite nonnegative AED amount is required') from None
    if not result.is_finite() or result < 0 or result > Decimal('1e12') or (result and result < Decimal('1e-12')):
        raise ValueError('Use zero or an AED amount between 0.000000000001 and 1000000000000')
    return result


def budget_view(connection, case_id):
    case = connection.execute('SELECT mandate_json FROM cases WHERE id=?', (case_id,)).fetchone()
    if not case:
        raise ValueError('Case not found')
    limit = amount(read_json(case['mandate_json'], {}).get('operating_budget', '0'))
    rows = [dict(r) for r in connection.execute('SELECT * FROM budget_reservations WHERE case_id=? ORDER BY rowid', (case_id,))]
    charged = sum((amount(r['charged_aed']) for r in rows), Decimal(0))
    # Old usage cannot silently disappear when this ledger is introduced.
    legacy_models = connection.execute("SELECT id FROM model_calls WHERE case_id=? AND budget_reservation_id IS NULL AND provider NOT IN ('development_replay','deterministic_table_extraction','UnavailableModelService') AND (cost IS NULL OR cost!='0') AND NOT (COALESCE(dispatch_state,'')='not_sent' AND cost IS NULL AND input_units IS NULL AND output_units IS NULL AND provider_request_id IS NULL AND provider_response_id IS NULL AND usage_receipt_sha256 IS NULL)", (case_id,)).fetchall()
    legacy_research = connection.execute('SELECT cost_aed FROM research_actions WHERE case_id=? AND budget_reservation_id IS NULL', (case_id,)).fetchall()
    unknown = bool(legacy_models) or any(r['cost_aed'] is None for r in legacy_research)
    legacy = sum((amount(r['cost_aed']) for r in legacy_research if r['cost_aed'] is not None), Decimal(0))
    held = any(r['status'] in {'reserved', 'uncertain', 'overrun'} for r in rows)
    return {'currency': 'AED', 'limit_aed': str(limit), 'committed_aed': str(charged + legacy),
            'remaining_aed': str(max(Decimal(0), limit - charged - legacy)),
            'needs_reconciliation': unknown or held, 'legacy_usage_unknown': unknown,
            'reservations': rows}


def reserve(connection, case_id, operation_key, kind, maximum_aed):
    maximum = amount(maximum_aed)
    if connection.execute('SELECT id FROM budget_reservations WHERE case_id=? AND operation_key=?', (case_id, operation_key)).fetchone():
        raise ValueError('This operation already reserved budget; use its saved result instead of calling the provider again')
    case = connection.execute('SELECT status FROM cases WHERE id=?', (case_id,)).fetchone()
    if not case or case['status'] == 'stopped':
        raise ValueError('Stopped or missing cases cannot reserve operating budget')
    view = budget_view(connection, case_id)
    # Outstanding reservations are counted in committed cost. Unknown charges
    # require reconciliation; concurrent known reservations may share the rest.
    uncertain = view['legacy_usage_unknown'] or any(r['status'] in {'uncertain','overrun'} for r in view['reservations'])
    if maximum and (uncertain or maximum > amount(view['remaining_aed'])):
        raise ValueError('Case operating budget is exhausted or has uncertain charges requiring reconciliation')
    reservation = 'budget_' + uuid4().hex[:16]
    connection.execute("INSERT INTO budget_reservations(id,case_id,operation_key,kind,status,reserved_aed,charged_aed,created_at) VALUES (?,?,?,?,'reserved',?,?,?)",
                       (reservation,case_id,operation_key,kind,str(maximum),str(maximum),utc_now()))
    return reservation


def settle(connection, reservation_id, actual_aed=None):
    row = connection.execute('SELECT * FROM budget_reservations WHERE id=?', (reservation_id,)).fetchone()
    if not row or row['status'] != 'reserved':
        return
    actual = amount(actual_aed) if actual_aed is not None else None
    status = 'uncertain' if actual is None else 'overrun' if actual > amount(row['reserved_aed']) else 'settled'
    held = max(amount(row['reserved_aed']), actual or Decimal(0)) if status != 'settled' else actual
    connection.execute('UPDATE budget_reservations SET status=?,charged_aed=?,settled_at=? WHERE id=?',
                       (status,str(held),utc_now(),reservation_id))


def _reviewed_charge(connection, source, case_id, actual, reservation=None):
    """Keep buyer-reviewed scalar invoices; bind structured financial assertions."""
    value = read_json(source['value_json'])
    if not isinstance(value, dict):
        if isinstance(value, str):
            value = value.strip()
            if value.startswith('AED '):
                value = value[4:]
            elif value.endswith(' AED'):
                value = value[:-4]
        elif type(value) not in {int, float}:
            raise ValueError('Reviewed billing evidence must state a final AED amount')
        if amount(value) != actual:
            raise ValueError('Reviewed billing amount does not match this reconciliation')
        return
    if ('provider_invoice_observed' in value and value['provider_invoice_observed'] is not True) or (
            'provider_completed' in value and value.get('provider_invoice_observed') is not True):
        raise ValueError('Completion evidence does not establish the final billed charge')
    if 'actual_aed' not in value or amount(value['actual_aed']) != actual:
        raise ValueError('Structured billing evidence must state this exact final actual_aed amount')
    if value.get('currency', 'AED') != 'AED' or value.get('case_id', case_id) != case_id:
        raise ValueError('Billing currency or case does not match this reconciliation')
    if reservation is None:
        if value.get('billing_scope') != 'legacy_case_total' or any(
                key in value for key in ('budget_reservation_id', 'model_call_id', 'operation_key')):
            raise ValueError('Historical reconciliation needs reviewed aggregate case billing evidence')
        return
    if value.get('budget_reservation_id') != reservation['id']:
        raise ValueError('Billing evidence must name this exact budget_reservation_id')
    if 'operation_key' in value and value['operation_key'] != reservation['operation_key']:
        raise ValueError('Billing evidence names a different operation')
    if 'model_call_id' in value:
        if not isinstance(value['model_call_id'], str) or not value['model_call_id']:
            raise ValueError('Billing evidence needs an exact model attempt identity')
        model = connection.execute('SELECT case_id,budget_reservation_id FROM model_calls WHERE id=?',
                                   (value['model_call_id'],)).fetchone()
        if not model or model['case_id'] != case_id or model['budget_reservation_id'] != reservation['id']:
            raise ValueError('Billing evidence names a different model attempt or reservation')


def reconcile(repository, case_id, reservation_id, actual_aed, evidence_id, note):
    actual = amount(actual_aed)
    with repository.database.transaction() as connection:
        row = connection.execute('SELECT * FROM budget_reservations WHERE id=? AND case_id=?', (reservation_id,case_id)).fetchone()
        source = connection.execute('SELECT * FROM evidence WHERE id=? AND case_id=?', (evidence_id,case_id)).fetchone()
        if not row or row['status'] not in {'uncertain','overrun'}:
            raise ValueError('Only an uncertain or overrun reservation in this case can be reconciled')
        if not source or source['evidence_status'] != 'supported' or source['claim_type'] != 'billing':
            raise ValueError('Attach reviewed billing evidence from this case before reconciling')
        _reviewed_charge(connection, source, case_id, actual, row)
        connection.execute("UPDATE budget_reservations SET status='settled',charged_aed=?,settled_at=? WHERE id=?", (str(actual),utc_now(),reservation_id))
        repository._audit(connection,case_id,'buyer','budget_reconciled',{'reservation_id':reservation_id,'previous_status':row['status'],'previous_charge_aed':row['charged_aed'],'actual_aed':str(actual),'billing_evidence_id':evidence_id,'note':note})
        from saqr.workflows.goal_runner import source_changed
        source_changed(repository, connection, case_id)


def reconcile_legacy(repository, case_id, actual_aed, evidence_id, note):
    """Buyer attests the aggregate old AED spend; original usage stays retained."""
    actual = amount(actual_aed)
    with repository.database.transaction() as connection:
        source = connection.execute('SELECT * FROM evidence WHERE id=? AND case_id=? AND evidence_status=\'supported\' AND claim_type=\'billing\'', (evidence_id,case_id)).fetchone()
        if not source:
            raise ValueError('Attach reviewed billing evidence from this case before reconciling')
        _reviewed_charge(connection, source, case_id, actual)
        models = connection.execute("SELECT id FROM model_calls WHERE case_id=? AND budget_reservation_id IS NULL AND provider NOT IN ('development_replay','deterministic_table_extraction','UnavailableModelService') AND (cost IS NULL OR cost!='0') AND NOT (COALESCE(dispatch_state,'')='not_sent' AND cost IS NULL AND input_units IS NULL AND output_units IS NULL AND provider_request_id IS NULL AND provider_response_id IS NULL AND usage_receipt_sha256 IS NULL)", (case_id,)).fetchall()
        research = connection.execute('SELECT id FROM research_actions WHERE case_id=? AND budget_reservation_id IS NULL', (case_id,)).fetchall()
        if not models and not research:
            raise ValueError('Historical usage is already reconciled or absent')
        baseline = 'budget_' + uuid4().hex[:16]
        connection.execute("INSERT INTO budget_reservations(id,case_id,operation_key,kind,status,reserved_aed,charged_aed,created_at,settled_at) VALUES (?,?,?,'legacy_opening_balance','settled','0',?,?,?)", (baseline,case_id,baseline,str(actual),utc_now(),utc_now()))
        for row in models:
            connection.execute('UPDATE model_calls SET budget_reservation_id=? WHERE id=?', (baseline,row['id']))
        for row in research:
            connection.execute('UPDATE research_actions SET budget_reservation_id=? WHERE id=?', (baseline,row['id']))
        repository._audit(connection,case_id,'buyer','legacy_budget_reconciled',{'reservation_id':baseline,'actual_aed':str(actual),'billing_evidence_id':evidence_id,'note':note,'model_calls':[r['id'] for r in models],'research_actions':[r['id'] for r in research]})
        from saqr.workflows.goal_runner import source_changed
        source_changed(repository, connection, case_id)
