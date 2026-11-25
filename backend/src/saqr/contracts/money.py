"""Exact monetary boundaries. Strings are records; Decimal contexts admit calculations."""
from contextlib import contextmanager
from copy import deepcopy
from decimal import (Context, Decimal, DecimalException, DivisionByZero, FloatOperation,
                     Inexact, InvalidOperation, Overflow, ROUND_HALF_EVEN, ROUND_HALF_UP,
                     Underflow, localcontext)
import re

VERSION = 'decimal-v1'
HEADER = 'X-Saqr-Money-Contract'
BUDGET_KEYS = frozenset({'purchase_budget', 'budget', 'event_budget'})
PLAIN = re.compile(r'[+-]?[0-9]+(?:\.[0-9]+)?', re.ASCII)
SOURCE_NUMBER = r'[+−-]?(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?'


class MoneyError(ValueError):
    def __init__(self, message, code='invalid_money', status=422):
        super().__init__(message)
        self.code, self.status = code, status


class MoneyPrecision(MoneyError):
    def __init__(self, message='Monetary precision is unsupported; review the exact source amount.'):
        super().__init__(message, 'unsupported_money_precision')


def currency_code(value, *, required=False):
    if value is None and not required:
        return None
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z]{3}', value, re.ASCII):
        raise MoneyError('State the exact three-letter currency code; no currency is assumed.')
    return value.upper()


def admitted(value):
    """Count meaningful coefficient digits without context-sensitive normalize()."""
    number = value if isinstance(value, Decimal) else Decimal(value)
    digits = list(number.as_tuple().digits)
    while digits and digits[-1] == 0:
        digits.pop()
    if not number.is_finite() or len(digits) > 28:
        raise MoneyPrecision()
    return number


def decimal_string(value, *, usable=False, nonnegative=False):
    if type(value) is not str or len(value) > 100 or not PLAIN.fullmatch(value):
        raise MoneyError('Use an exact plain decimal string of at most 100 characters; no exponent, grouping or symbol.')
    number = Decimal(value)
    if nonnegative and number < 0:
        raise MoneyError('This monetary amount must be nonnegative.')
    return admitted(number) if usable else number


@contextmanager
def financial_context():
    context = Context(prec=28, rounding=ROUND_HALF_EVEN, Emin=-999999, Emax=999999)
    for signal in (Inexact, InvalidOperation, Overflow, Underflow, DivisionByZero, FloatOperation):
        context.traps[signal] = True
    try:
        with localcontext(context):
            yield
    except DecimalException as exc:
        raise MoneyPrecision() from exc


def cents(value):
    if value is None:
        return None
    try:
        with localcontext(Context(prec=28, rounding=ROUND_HALF_UP)):
            return format(value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP), 'f')
    except DecimalException as exc:
        raise MoneyPrecision() from exc


def ratio(numerator, denominator):
    """Dimensionless observations retain the original rounded 28-digit policy."""
    with localcontext(Context(prec=28, rounding=ROUND_HALF_EVEN)):
        return numerator / denominator


def identity(value):
    number = decimal_string(value)
    sign, digits, exponent = number.as_tuple()
    digits = list(digits)
    while digits and digits[-1] == 0:
        digits.pop(); exponent += 1
    return (sign if digits else 0, tuple(digits), exponent if digits else 0)


# The supported literal vocabulary is deliberately closed. Other units/prose
# remain retained source material for review, never an inferred exact price.
PRICE_UNIT = (r'(?:maximum\s+demand\s+kW|container\s+from\s+dock|'
              r'hours?|days?|weeks?|months?|years?|minutes?|seconds?|'
              r'person|persons|people|kg|g|tonnes?|litres?|liters?|ml|'
              r'kWh|kW|m2|m3|mm|cm|m|units?|items?|pieces?|arms?|'
              r'containers?|packages?|sets?|lots?|trips?|sessions?|nights?)')
PRICE_BASIS = rf'{PRICE_UNIT}(?:\s*(?:/|\bper\b)\s*{PRICE_UNIT})*'
COMPARISON = r'(?:at\s+least|at\s+most|up\s+to|from|minimum|maximum|exactly|equals|<=|>=|≤|≥|=)'
COMPARISONS = {'at least':'gte', 'from':'gte', 'minimum':'gte', '>=':'gte', '≥':'gte',
               'at most':'lte', 'up to':'lte', 'maximum':'lte', '<=':'lte', '≤':'lte',
               'exactly':'equals', 'equals':'equals', '=':'equals'}


def source_amount(value, currency, basis, passage, *, operators=('equals',), source=None, buyer=False):
    """Verify a complete source expression and its exact, uniquely bound excerpt."""
    expected = decimal_string(value)
    code = currency_code(currency, required=True)
    source = passage if source is None else source
    if not isinstance(source, str) or not passage or source.count(passage) != 1:
        return False
    try:
        selected, _, literal_basis = selected_amount(source, currency=code, operators=operators, buyer=buyer)
    except MoneyError:
        return False
    return Decimal(selected) == expected and (
        basis is None and literal_basis is None or
        isinstance(basis, str) and literal_basis is not None and basis.casefold() == literal_basis.casefold())


def selected_amount(passage, *, currency=None, operators=None, buyer=True):
    """Full-match supported declarations; unknown wording has no point-price default.

    A buyer budget may sit among supported nonfinancial request sentences. It
    expresses a buyer limit, never supplier-price evidence.
    """
    if not isinstance(passage, str) or len(passage) > 10_000:
        raise MoneyError('Retain one complete monetary source expression.')
    text = passage.strip()
    if buyer:
        activity = re.match(r'[A-Za-z]+ in [A-Z][a-z]+(?: [A-Z][a-z]+)* with an event budget of ', text)
        if activity:
            text = 'Event budget of ' + text[activity.end():]
        if text.endswith('. Brief only.'):
            text = text[:-len(' Brief only.')]
    # Paired presentation wrappers do not alter the monetary expression.
    text = text.rstrip('.,;!?').rstrip()
    pairs = {'(':')', '[':']', '“':'”', '"':'"', "'":"'"}
    while text and text[0] in pairs and text.endswith(pairs[text[0]]):
        text = text[1:-1].strip()
    quantity = re.match(rf'Quantity:\s*{SOURCE_NUMBER}\s+(?:arms|units|items|pieces)\.\s*', text, re.I)
    if quantity:
        text = text[quantity.end():]
    label = r'(?:unit\s+price|unit\s+rate|quoted\s+price|quoted\s+total|net\s+price|grand\s+total|price|rate|fee|total|subtotal|amount)'
    if buyer:
        label = rf'(?:{label}|(?:(?:My|Our|The|Buyer)\s+)?(?:all-in\s+)?(?:(?:purchase|event|procurement)\s+)?budget|Buyer\s+(?:amount|requires|price))'
    pattern = (rf'(?:(?P<before>{COMPARISON})\s*)?'
               rf'(?:(?P<label>{label})(?:\s+(?:is|of))?\s*:?\s*)?'
               rf'(?:(?P<after>{COMPARISON})\s*)?'
               rf'(?:(?P<code>[A-Za-z]{{3}})\s+(?P<prefix>{SOURCE_NUMBER})|(?P<suffix>{SOURCE_NUMBER})\s+(?P<suffix_code>[A-Za-z]{{3}}))'
               rf'(?:\s*(?:/|\bper\b)\s*(?P<basis>{PRICE_BASIS}))?'
               r'(?:\s+(?:(?:including|inclusive of|incl\.)\s+(?:VAT|tax)|(?:VAT|tax)\s+included))?')
    match = re.fullmatch(pattern, text, re.I)
    if not match and buyer:
        # Only an explicit complete budget declaration can be scoped this way.
        # Every other sentence must have a supported nonfinancial request head;
        # unknown conditions and additional financial declarations stay pending.
        clauses = re.split(r'(?<!incl\.)(?<=[.!?])\s+', text, flags=re.I)
        candidates = [(i, re.fullmatch(pattern, clause.rstrip('.,;!?').rstrip(), re.I)) for i, clause in enumerate(clauses)]
        budgets = [(i, m) for i, m in candidates if m and m['label'] and re.search(r'\bbudget\b', m['label'], re.I)]
        if len(budgets) == 1:
            index, budget = budgets[0]
            context = (r'(?:(?:I need|We need|Each|Delivery date|Help me|Buy|Deliver|Include|Do not)\s+[^.!?]+'
                       r'|[A-Za-z0-9][A-Za-z0-9 -]+\s+for\s+(?:the\s+)?[A-Za-z][A-Za-z0-9 -]+)[.!?]?')
            if all(i == index or re.fullmatch(context, clause, re.I) for i, clause in enumerate(clauses)):
                match = budget
    if not match or match['before'] and match['after']:
        raise MoneyError('The complete monetary source expression is unsupported or ambiguous; retain it for review.')
    comparison = match['before'] or match['after']
    meaning = COMPARISONS[' '.join(comparison.casefold().split())] if comparison else 'equals'
    if operators is not None and meaning not in operators:
        raise MoneyError('The source comparison differs from the declared monetary meaning.')
    value = (match['prefix'] or match['suffix']).replace(',', '').replace('−', '-')
    decimal_string(value)
    code = currency_code(match['code'] or match['suffix_code'], required=True)
    if currency is not None and code != currency_code(currency):
        raise MoneyError('The source currency differs from the declared monetary currency.')
    basis = match['basis']
    if match['label'] and ' '.join(match['label'].casefold().split()) in {'unit price', 'unit rate'} and basis is None:
        raise MoneyError('A unit price needs its complete stated pricing basis.')
    if basis is not None and len(basis) > 100:
        raise MoneyError('The complete source basis exceeds the supported bound.')
    return value, code, basis


def require_version(version):
    if version != VERSION:
        raise MoneyError('Upgrade this client to the exact monetary contract before continuing.', 'money_contract_required', 409)


def monetary_requirement(rule):
    if rule.get('value_type') != 'money':
        return
    decimal_string(rule['value'], usable=True)
    currency_code(rule.get('currency'), required=True)
    if rule.get('operator', 'equals') not in {'equals', 'lte', 'gte'}:
        raise MoneyError('Money needs an equals, at-most or at-least rule.')
    if rule.get('tolerance') is not None:
        decimal_string(rule['tolerance'], usable=True, nonnegative=True)


def project(data, version, *, safety=False):
    """Read-only typed DTO projection; original JSON/history never changes."""
    enabled = version == VERSION or safety
    result = deepcopy(data)
    legacy = []
    needs_version = False

    def walk(node, path='', financial=False):
        nonlocal needs_version
        if isinstance(node, list):
            for i, item in enumerate(node):
                walk(item, f'{path}/{i}', financial)
        elif isinstance(node, dict):
            money = node.get('value_type') == 'money'
            needs_version |= money
            name = node.get('key')
            known = financial or isinstance(name, str) and name.casefold() in BUDGET_KEYS
            for key, item in list(node.items()):
                where = path + '/' + str(key).replace('~', '~0').replace('/', '~1')
                scalar_money = key == 'value' and known
                unsafe = key in {'value', 'expected', 'actual'} and type(item) is int and abs(item) > 9007199254740991
                if type(item) in (int, float) and (scalar_money or unsafe):
                    needs_version |= unsafe
                    if enabled:
                        node[key] = str(item)
                        legacy.append({'path':where, 'record_id':node.get('id'), 'stored_kind':type(item).__name__,
                                       'original_input_precision':'unverified', 'editable':False})
                else:
                    walk(item, where, key in {'purchase_budget', 'purchase_budget_aed'})

    walk(result)
    if needs_version and not enabled:
        require_version(version)
    if enabled and isinstance(result, dict):
        if legacy or needs_version:
            result['_money_contract'] = {'version':VERSION, 'legacy_values':legacy}
        # These are display annotations, never native screening receipt fields.
        rules = {rule['key']: rule for rule in (result.get('requirements') or {}).get('requirements', [])} if isinstance(result.get('requirements'), dict) else {}
        report = (result.get('research') or {}).get('report')
        if report and report.get('request', {}).get('case_id') == result.get('id') and report['request'].get('brief_version') == result.get('active_requirement_version'):
            for supplier in report.get('suppliers', []):
                for check in supplier.get('requirement_checks', []):
                    rule = rules.get(check.get('requirement_key', '').removeprefix('req:'))
                    if rule and rule.get('value_type') == 'money':
                        check.update(expected_value_type='money', expected_currency=rule.get('currency'),
                                     expected_tolerance=rule.get('tolerance'))
    return result


def restore_legacy_values(incoming, originals):
    """An unchanged read-only echo retains the exact native value, never a guessed digit."""
    result = deepcopy(incoming)
    by_key = {item['key']: item for item in originals}
    for item in result:
        old = by_key.get(item.get('key'))
        if not old or item.get('value_type') == 'money':
            continue
        candidate = deepcopy(item)
        if type(old.get('value')) in (int, float) and item.get('value') == str(old['value']):
            candidate['value'] = old['value']
        if isinstance(candidate.get('requirement'), dict) and isinstance(old.get('requirement'), dict):
            rule, prior = candidate['requirement'], old['requirement']
            if type(prior.get('value')) in (int, float) and rule.get('value') == str(prior['value']):
                rule['value'] = prior['value']
        comparable = lambda row: {key: value for key, value in row.items() if key != 'state'}
        if comparable(candidate) == comparable(old):
            item.update(candidate)
    return result
