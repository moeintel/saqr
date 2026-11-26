"""Atomic AED reservation shared by research and case language tools.

Uncertain usage is held across restart. It is never released by a retry.
"""
from decimal import Decimal, InvalidOperation, Context, Inexact, Overflow, Underflow, ROUND_CEILING, localcontext
import re
from uuid import uuid4

from saqr.storage.database import read_json, utc_now, json_text, json_digest


# This identity includes input, operation and rounding semantics. Changing any
# of them requires a successor identity, never repricing an existing attempt.
OPERATING_POLICY = {'id':'operating-aed-exact-v1', 'characters':4096, 'digits':512,
    'input_exponent':1000000, 'operation_exponent':1000128,
    'counts':9223372036854775807, 'model':'exact-per-million',
    'collection':'exact-binary-MiB', 'research':'one-final-six-place-ceiling'}
OPERATING_POLICY_DIGEST = json_digest(OPERATING_POLICY)
_OPERATING_LITERAL = re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?', re.ASCII)


class OperatingAccountingError(ValueError):
    """An unavailable exact result never becomes zero or spending authority."""
    def __init__(self, code):
        self.code=code
        super().__init__('Accounting unavailable — review required ('+code+')')


def _canonical(value, *, derived=False, signed=False):
    if not value.is_finite() or (not signed and value < 0):
        raise OperatingAccountingError('invalid_amount')
    sign,digits,exponent=value.as_tuple()
    if not any(digits):return Decimal(0)
    end=len(digits)
    while digits[end-1]==0:end-=1
    exponent+=len(digits)-end;digits=digits[:end]
    bound=OPERATING_POLICY['operation_exponent' if derived else 'input_exponent']
    if len(digits)>512 or abs(exponent)>bound or (derived and abs(exponent+len(digits)-1)>bound):
        raise OperatingAccountingError('precision_or_exponent_unsupported')
    return Decimal((sign,digits,exponent))


def operating_amount(value, *, internal=False, derived=False, common=False):
    """One operating domain; only explicit internal callers may pass Decimal.

    Documentary Money and the legacy commercial amount() below are separate.
    """
    if type(value) is str:
        if len(value)>4096 or not value.isascii() or not _OPERATING_LITERAL.fullmatch(value.strip()):
            raise OperatingAccountingError('invalid_exact_string')
        try:value=Decimal(value.strip())
        except InvalidOperation:raise OperatingAccountingError('invalid_exact_string') from None
    elif not (internal and type(value) is Decimal):
        raise OperatingAccountingError('exact_string_required')
    _canonical(value,derived=derived)
    if common and (value>Decimal('1e12') or value and value<Decimal('1e-12')):
        raise OperatingAccountingError('existing_role_limit')
    return value


def _operand(value):
    if type(value) is int:
        if not 0<=value<=OPERATING_POLICY['counts']:raise OperatingAccountingError('invalid_count')
        return Decimal(value)
    if type(value) is Decimal:return _canonical(value,derived=True,signed=True)
    return _canonical(operating_amount(value,derived=True),derived=True)


def _context(precision):
    if not 1<=precision<=512:raise OperatingAccountingError('operation_precision_unsupported')
    return Context(prec=precision,Emin=-1000128,Emax=1000128,
                   traps=[Inexact,InvalidOperation,Overflow,Underflow])


def exact_sum(values):
    operands=[_operand(v) for v in values]
    active=[v for v in operands if v]
    if not active:return Decimal(0)
    low=min(v.as_tuple().exponent for v in active)
    high=max(v.adjusted() for v in active)
    precision=high-low+1+(len(str(len(active))) if len(active)>1 else 0)
    try:
        with localcontext(_context(precision)):
            result=sum(active,Decimal(0))
        return _canonical(result,derived=True,signed=True)
    except (Inexact,InvalidOperation,Overflow,Underflow):
        raise OperatingAccountingError('inexact_operation') from None


def exact_difference(left,right):
    return exact_sum([_operand(left),_operand(right).copy_negate()])


def exact_multiply(left,right):
    left,right=_operand(left),_operand(right)
    if not left or not right:return Decimal(0)
    if left==1:return right
    if right==1:return left
    precision=len(left.as_tuple().digits)+len(right.as_tuple().digits)
    try:
        with localcontext(_context(precision)):result=left*right
        return _canonical(result,derived=True,signed=True)
    except (Inexact,InvalidOperation,Overflow,Underflow):
        raise OperatingAccountingError('inexact_operation') from None


def exact_divide(value,divisor):
    # Both approved denominators terminate. Shift tuples exactly, without
    # ambient scaleb/unary arithmetic or an unrestricted division facility.
    if divisor==1000000:factor,shift=1,-6
    elif divisor==1048576:factor,shift=5**20,-20
    else:raise OperatingAccountingError('unsupported_divisor')
    value=exact_multiply(value,factor) if factor!=1 else _operand(value)
    sign,digits,exponent=value.as_tuple()
    return _canonical(Decimal((sign,digits,exponent+shift)),derived=True,signed=True)


def model_charge(input_rate,output_rate,input_units,output_units):
    for count in (input_units,output_units):
        if type(count) is not int or not 0<=count<=OPERATING_POLICY['counts']:
            raise OperatingAccountingError('invalid_count')
    rates=[operating_amount(v,internal=True) for v in (input_rate,output_rate)]
    return exact_divide(exact_sum([exact_multiply(rates[0],input_units),exact_multiply(rates[1],output_units)]),1000000)


def collection_charge(request_rate,mib_rate,requests,byte_count):
    for count in (requests,byte_count):
        if type(count) is not int or not 0<=count<=OPERATING_POLICY['counts']:
            raise OperatingAccountingError('invalid_count')
    rates=[operating_amount(v,internal=True) for v in (request_rate,mib_rate)]
    return exact_sum([exact_multiply(rates[0],requests),exact_divide(exact_multiply(rates[1],byte_count),1048576)])


def research_charge(tool_rate,input_rate,output_rate,credits,input_units,output_units):
    if type(credits) is not int or not 0<=credits<=OPERATING_POLICY['counts']:
        raise OperatingAccountingError('invalid_count')
    value=exact_sum([exact_multiply(operating_amount(tool_rate,internal=True),credits),
                     model_charge(input_rate,output_rate,input_units,output_units)])
    precision=max(1,value.adjusted()+7)
    context=_context(precision);context.traps[Inexact]=False
    try:
        with localcontext(context):result=value.quantize(Decimal('.000001'),rounding=ROUND_CEILING)
        _canonical(result,derived=True)
        return result
    except (InvalidOperation,Overflow,Underflow):
        raise OperatingAccountingError('research_ceiling_unsupported') from None


def policy_binding(rates=(),*,rounding='exact'):
    if rounding not in {'exact','research-ceiling-six'}:raise OperatingAccountingError('unknown_rounding')
    if not isinstance(rates,(list,tuple)) or len(rates) not in {0,2,3}:
        raise OperatingAccountingError('invalid_original_rates')
    return {'policy':OPERATING_POLICY['id'],'contract':OPERATING_POLICY_DIGEST,
            'rates':[str(operating_amount(v,internal=True)) for v in rates],'rounding':rounding}


def reservation_policy(connection,row):
    bindings=[read_json(r[0]) for r in connection.execute("SELECT detail_json FROM audit_log WHERE case_id=? AND event_type='operating_cost_policy_bound' AND json_extract(detail_json,'$.reservation_id')=?",(row['case_id'],row['id']))]
    if len(bindings)!=1:raise OperatingAccountingError('missing_or_ambiguous_original_policy')
    binding=bindings[0]
    if (not isinstance(binding,dict) or not isinstance(binding.get('binding'),dict)
            or binding.get('operation_key')!=row['operation_key'] or binding.get('case_id')!=row['case_id']
            or binding.get('binding',{}).get('policy')!=OPERATING_POLICY['id']
            or binding['binding'].get('contract')!=OPERATING_POLICY_DIGEST):
        raise OperatingAccountingError('original_policy_mismatch')
    if binding['binding']!=policy_binding(binding['binding'].get('rates',()),rounding=binding['binding'].get('rounding')):
        raise OperatingAccountingError('original_rates_mismatch')
    return binding['binding']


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
    raw_limit = read_json(case['mandate_json'], {}).get('operating_budget', '0')
    rows = [dict(r) for r in connection.execute('SELECT * FROM budget_reservations WHERE case_id=? ORDER BY rowid', (case_id,))]
    # Old usage cannot silently disappear when this ledger is introduced.
    legacy_models = connection.execute("SELECT id FROM model_calls WHERE case_id=? AND budget_reservation_id IS NULL AND provider NOT IN ('development_replay','deterministic_table_extraction','UnavailableModelService') AND (cost IS NULL OR cost!='0') AND NOT (COALESCE(dispatch_state,'')='not_sent' AND cost IS NULL AND input_units IS NULL AND output_units IS NULL AND provider_request_id IS NULL AND provider_response_id IS NULL AND usage_receipt_sha256 IS NULL)", (case_id,)).fetchall()
    legacy_research = connection.execute('SELECT cost_aed FROM research_actions WHERE case_id=? AND budget_reservation_id IS NULL', (case_id,)).fetchall()
    unknown = bool(legacy_models) or any(r['cost_aed'] is None for r in legacy_research)
    held = any(r['status'] in {'reserved', 'uncertain', 'overrun'} for r in rows)
    errors={r['id']:read_json(event[0]).get('error') for r in rows if r['status']=='uncertain'
            for event in connection.execute("SELECT detail_json FROM audit_log WHERE case_id=? AND event_type='operating_accounting_held' AND json_extract(detail_json,'$.reservation_id')=? ORDER BY rowid DESC LIMIT 1",(case_id,r['id']))}
    for row in rows:
        if row['id'] in errors:row['accounting_error']=errors[row['id']]
    result={'currency':'AED','limit_aed':raw_limit,'committed_aed':None,'remaining_aed':None,
            'needs_reconciliation':True,'legacy_usage_unknown':unknown,'reservations':rows,
            'accounting_status':'unknown' if unknown else 'supported','accounting_error':None}
    try:
        limit=operating_amount(raw_limit,common=True)
        if errors:raise OperatingAccountingError(next(iter(errors.values())))
        for row in rows:
            if row['status']=='reserved':reservation_policy(connection,row)
        charged=exact_sum(operating_amount(r['charged_aed'],derived=True) for r in rows)
        legacy=exact_sum(operating_amount(r['cost_aed'],derived=True) for r in legacy_research if r['cost_aed'] is not None)
        committed=exact_sum([charged,legacy])
        remaining=max(Decimal(0),exact_difference(limit,committed))
        result.update(limit_aed=str(limit),known_committed_aed=str(committed),needs_reconciliation=unknown or held)
        if not unknown:result.update(committed_aed=str(committed),remaining_aed=str(remaining))
    except OperatingAccountingError as exc:
        result.update(accounting_status='unsupported',accounting_error=exc.code)
    return result


def reserve(connection, case_id, operation_key, kind, maximum_aed, *, binding=None):
    if not connection.in_transaction:raise OperatingAccountingError('reservation_transaction_required')
    maximum = operating_amount(maximum_aed,internal=True,derived=True)
    binding=policy_binding() if binding is None else binding
    if not isinstance(binding,dict) or binding!=policy_binding(binding.get('rates',()),rounding=binding.get('rounding')):
        raise OperatingAccountingError('invalid_policy_binding')
    if connection.execute('SELECT id FROM budget_reservations WHERE case_id=? AND operation_key=?', (case_id, operation_key)).fetchone():
        raise ValueError('This operation already reserved budget; use its saved result instead of calling the provider again')
    case = connection.execute('SELECT status FROM cases WHERE id=?', (case_id,)).fetchone()
    if not case or case['status'] == 'stopped':
        raise ValueError('Stopped or missing cases cannot reserve operating budget')
    view = budget_view(connection, case_id)
    # Outstanding reservations are counted in committed cost. Unknown charges
    # require reconciliation; concurrent known reservations may share the rest.
    uncertain = view['legacy_usage_unknown'] or any(r['status'] in {'uncertain','overrun'} for r in view['reservations'])
    if view['accounting_status']=='unsupported':raise OperatingAccountingError(view['accounting_error'])
    if maximum and (uncertain or view['remaining_aed'] is None or maximum > operating_amount(view['remaining_aed'],derived=True)):
        raise ValueError('Case operating budget is exhausted or has uncertain charges requiring reconciliation')
    reservation = 'budget_' + uuid4().hex[:16]
    connection.execute("INSERT INTO budget_reservations(id,case_id,operation_key,kind,status,reserved_aed,charged_aed,created_at) VALUES (?,?,?,?,'reserved',?,?,?)",
                       (reservation,case_id,operation_key,kind,str(maximum),str(maximum),utc_now()))
    from saqr.controls.operations import ACTOR
    connection.execute('INSERT INTO audit_log(id,case_id,actor,event_type,detail_json,created_at) VALUES (?,?,?,?,?,?)',
        ('audit_'+uuid4().hex[:16],case_id,ACTOR.get() or 'system','operating_cost_policy_bound',
         json_text({'reservation_id':reservation,'case_id':case_id,'operation_key':operation_key,'binding':binding}),utc_now()))
    return reservation


def settle(connection, reservation_id, actual_aed=None, *, binding=None, error=None):
    if not connection.in_transaction:raise OperatingAccountingError('settlement_transaction_required')
    row = connection.execute('SELECT * FROM budget_reservations WHERE id=?', (reservation_id,)).fetchone()
    if not row or row['status'] != 'reserved':
        return
    try:
        original=reservation_policy(connection,row)
        if (binding is not None and binding!=original) or (binding is None and original['rates']):
            raise OperatingAccountingError('original_rates_mismatch')
        actual=operating_amount(actual_aed,internal=True,derived=True) if actual_aed is not None else None
        reserved=operating_amount(row['reserved_aed'],derived=True)
    except OperatingAccountingError as exc:
        actual=None;error=exc.code
    if error:
        actual=None
        connection.execute('INSERT INTO audit_log(id,case_id,actor,event_type,detail_json,created_at) VALUES (?,?,?,?,?,?)',
            ('audit_'+uuid4().hex[:16],row['case_id'],'system','operating_accounting_held',
             json_text({'reservation_id':reservation_id,'operation_key':row['operation_key'],'error':error,
                        'actual_aed':actual_aed if type(actual_aed) is str else None}),utc_now()))
    status = 'uncertain' if actual is None else 'overrun' if actual > reserved else 'settled'
    held = row['charged_aed'] if actual is None else str(max(reserved,actual) if status=='overrun' else actual)
    connection.execute('UPDATE budget_reservations SET status=?,charged_aed=?,settled_at=? WHERE id=?',
                       (status,held,utc_now(),reservation_id))
    return status


def _reviewed_charge(connection, source, case_id, actual, reservation=None):
    """Keep buyer-reviewed scalar invoices; bind structured financial assertions."""
    from saqr.domain.validity import expired
    if expired(source['valid_until']):raise ValueError('Reviewed billing evidence is expired or unresolved')
    value = read_json(source['value_json'])
    if not isinstance(value, dict):
        if isinstance(value, str):
            value = value.strip()
            if value.startswith('AED '):
                value = value[4:]
            elif value.endswith(' AED'):
                value = value[:-4]
        else:
            raise ValueError('Reviewed billing evidence must state a final AED amount')
        if operating_amount(value,derived=True) != actual:
            raise ValueError('Reviewed billing amount does not match this reconciliation')
        return
    if ('provider_invoice_observed' in value and value['provider_invoice_observed'] is not True) or (
            'provider_completed' in value and value.get('provider_invoice_observed') is not True):
        raise ValueError('Completion evidence does not establish the final billed charge')
    if 'actual_aed' not in value or operating_amount(value['actual_aed'],derived=True) != actual:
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
    repository.require_case(case_id)
    actual = operating_amount(actual_aed,derived=True)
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
    repository.require_case(case_id)
    actual = operating_amount(actual_aed,derived=True)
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
