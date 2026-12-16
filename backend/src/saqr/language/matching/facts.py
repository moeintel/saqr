"""Small source-bound fact checks; neither relevance nor recency grants truth."""
from dataclasses import replace
from decimal import Decimal, InvalidOperation
import json
import re

from saqr.domain.models import GateStatus
from saqr.contracts.money import MoneyError, decimal_string, currency_code, identity, source_amount
from saqr.language.matching.gates import evaluate_gate


UNIT_FORMS = {
    'units': 'unit', 'days': 'day', 'months': 'month', 'hours': 'hour',
    'weeks': 'week', 'years': 'year', 'people': 'person', 'persons': 'person',
    'pieces': 'piece', 'items': 'item', 'users': 'user',
}


def unit_name(value):
    text = ' '.join((value or '').strip().casefold().split())
    return UNIT_FORMS.get(text, text)


def finite_scalar(requirement, value):
    """Keep legacy literal yes/no comparison, but reject Boolean numeric facts."""
    numeric = requirement.get('value_type') == 'number' or requirement.get('operator') in {'gte', 'lte'}
    if numeric:
        try:
            return not isinstance(value, bool) and isinstance(value, (str, int, float)) and Decimal(str(value)).is_finite()
        except (InvalidOperation, ValueError):
            return False
    return value is None or isinstance(value, (str, bool, int, float))


NUMBER = re.compile(r'(?<![\w.,+-])[-+]?\d+(?:\.\d+)?(?!\w|[.,]\d)')


def check_number_and_unit(passage, value, unit):
    """Check the adjacent unit. Never borrow a number from another measurement."""
    expected = unit_name(unit)
    matches = []
    for number in NUMBER.finditer(passage):
        tail = passage[number.end():]
        if not expected:
            if not re.match(r'\s*(?:$|[.,;:])', tail):
                continue
        else:
            # Match the full basis. A weight per desk is not a total weight.
            word = re.match(r'[\s-]*([^\W\d_]+)', tail)
            if word and unit_name(word.group(1)) == expected:
                end = word.end()
            else:
                exact = re.match(r'[\s-]*' + re.escape(expected) + r'(?!\w)', tail.casefold())
                if not exact:
                    continue
                end = exact.end()
            if re.match(r'\s*(?:/|per\b)', tail[end:], re.I):
                continue
        matches.append(Decimal(number.group()))
    if not matches or any(amount != Decimal(str(value)) for amount in matches):
        raise ValueError('Check the exact number and its unit in the source passage')


def measurement_error(rule, value, passage, *, reviewing=False):
    """A key such as warranty_years constrains an otherwise unlabelled number."""
    if rule.get('value_type') == 'money':
        return None
    if rule.get('value_type') != 'number' and rule.get('operator') not in ('gte', 'lte'):
        return None
    suffix = rule['key'].removeprefix('req:').casefold().rpartition('_')[2]
    keyed = unit_name(suffix) if suffix in UNIT_FORMS or suffix in UNIT_FORMS.values() else ''
    declared = unit_name(rule.get('unit'))
    if declared and keyed and declared != keyed:
        return 'Confirm the conflicting units in this requirement'
    unit = declared or keyed
    text = passage or ''
    if not reviewing:
        # Existing structured facts retain their own binding. Check for an
        # incompatible measurement, including legacy keys without a unit field.
        if not unit:
            for match in NUMBER.finditer(text):
                word = re.match(r'[\s-]*([^\W\d_]+)', text[match.end():])
                if word and unit_name(word.group(1)) in UNIT_FORMS.values():
                    return 'Confirm the missing unit before comparing a measured value'
            return None
        # Typed native records can carry the unit in a separate field. The
        # comparators still require that exact field. A contradictory inline
        # measurement blocks reuse, and a new passage review always needs proof.
        if declared and not any(re.match(r'[\s-]*[^\W\d_]', text[m.end():]) for m in NUMBER.finditer(text)):
            return None
        if not NUMBER.search(text):
            if keyed and not declared and not any(unit_name(w) == keyed for w in re.findall(r'[^\W\d_]+', text)):
                return 'The source does not establish the unit required by this condition'
            return None
    if not finite_scalar(rule, value):
        return 'Confirm an exact finite number'
    try:
        check_number_and_unit(text, value, unit)
    except (InvalidOperation, ValueError):
        return 'Check the exact number and its unit in the source passage'
    return None


def value_signature(value, unit=None):
    if not isinstance(value, bool) and isinstance(value, (str, int, float)):
        try:
            number = Decimal(str(value))
            if number.is_finite():
                return ('number', number, unit_name(unit))
        except (InvalidOperation, ValueError):
            pass
    return (type(value).__name__, json.dumps(value, sort_keys=True), unit_name(unit))


def unknown_gate(requirement, reason, evidence_ids=(), *, as_of=None):
    if requirement.get('value_type') == 'money':
        reason += f"; expected {requirement.get('operator','equals')} {requirement.get('currency') or 'currency unresolved'} {requirement.get('value')}" + (f" / {requirement['unit']}" if requirement.get('unit') else '')
        if requirement.get('tolerance') is not None:
            reason += f"; absolute tolerance {requirement['tolerance']}"
    gate = evaluate_gate(requirement, None, next(iter(evidence_ids), None), as_of=as_of)
    return replace(gate, explanation=reason, evidence_ids=list(evidence_ids), resolution_reason=reason)


def bound_value(row, *, case_id, requirement_version, quote=None, source_context=None):
    """Resolve only the existing narrow native structured-evidence vocabulary."""
    raw, scope = row.get('value'), row.get('scope', 'case')
    if not isinstance(raw, dict):
        if scope not in {'case', 'company'}:
            raise ValueError('Evidence needs an explicit subject/context binding')
        return raw, None
    allowed = {'value', 'unit', 'subject_kind', 'subject_ref', 'case_id', 'requirement_version'}
    if raw.get('value_type') == 'money':
        allowed |= {'value_type', 'currency'}
        decimal_string(raw.get('value'), usable=True)
        currency_code(raw.get('currency'), required=True)
    if set(raw) - allowed or not {'value', 'subject_kind', 'subject_ref'} <= raw.keys():
        raise ValueError('Evidence needs a supported scalar fact and exact context')
    if raw.get('unit') is not None and not isinstance(raw['unit'], str):
        raise ValueError('Evidence unit must be text or absent; review the original fact')
    kind, ref = raw['subject_kind'], raw['subject_ref']
    if kind == 'company':
        valid = scope == 'company' and ref == row.get('supplier_id')
    else:
        valid = (case_id is not None and raw.get('case_id') == case_id
                 and type(raw.get('requirement_version')) is int
                 and raw['requirement_version'] == requirement_version)
        if kind == 'case':
            valid = valid and scope == 'case' and ref == row.get('supplier_id')
        elif kind == 'offer':
            valid = valid and bool(quote and quote.get('id') == ref) and scope == 'offer:' + str(ref)
        else:
            valid = False  # Item facts need a confirmed item mapping, never a supplier-wide guess.
    if not valid:
        raise ValueError('Evidence subject, case or requirement version does not match')
    if raw.get('value_type') == 'money':
        if (not source_context or not isinstance(source_context.get('text'), str) or not source_context['text']
                or source_context.get('case_id') != case_id
                or source_context.get('supplier_id') != row.get('supplier_id')
                or source_context.get('requirement_version') != requirement_version
                or (raw.get('subject_kind') == 'offer' and
                    (not quote or source_context.get('quotation_id') != quote['id']
                     or source_context.get('source_evidence_id') != quote.get('source_evidence_id')))
                or not source_amount(raw['value'], raw['currency'], raw.get('unit'), row.get('passage', ''),
                                     source=source_context.get('text'))):
            raise MoneyError('The exact source amount, currency and basis are not supported')
    return raw['value'], raw.get('unit')


def combine_gates(requirement, candidates, *, as_of=None):
    """Keep all current conflict references; supersession is resolved upstream."""
    ids = list(dict.fromkeys(ref for row, *_ in candidates
                             for ref in [row['id'], *row.get('review_source_ids', [])]))
    if not candidates:
        return unknown_gate(requirement, 'No current applicable evidence is available', as_of=as_of)
    reasons = list(dict.fromkeys(reason for _row, _value, _unit, reason in candidates if reason))
    if reasons:
        values = {value_signature(value, unit) for _, value, unit, _ in candidates if value is not None}
        if len(values) > 1:
            reasons.insert(0, 'Current evidence conflicts')
        return unknown_gate(requirement, '; '.join(reasons), ids, as_of=as_of)
    if requirement.get('value_type') == 'money':
        try:
            signatures = set()
            for row, value, unit, _reason in candidates:
                raw = row.get('value')
                if not isinstance(raw, dict) or raw.get('value_type') != 'money' or currency_code(raw.get('currency'), required=True) != currency_code(requirement.get('currency'), required=True):
                    raise ValueError('Evidence currency is missing or different; no conversion is assumed')
                decimal_string(value, usable=True)
                signatures.add((identity(value), raw['currency'], unit_name(unit)))
        except ValueError as exc:
            return unknown_gate(requirement, str(exc), ids, as_of=as_of)
    else:
        signatures = {value_signature(value, unit) for _row, value, unit, _reason in candidates}
    if len(signatures) != 1:
        return unknown_gate(requirement, 'Current evidence conflicts; review or explicitly supersede the conflicting claims', ids, as_of=as_of)
    _row, value, unit, _reason = candidates[0]
    if unit_name(requirement.get('unit')) != unit_name(unit):
        return unknown_gate(requirement, 'Evidence units are missing or different; confirm the exact applicability', ids, as_of=as_of)
    if not finite_scalar(requirement, value):
        return unknown_gate(requirement, 'A finite supported scalar of the required type is needed', ids, as_of=as_of)
    gate = evaluate_gate(requirement, value, ids[0], as_of=as_of)
    return replace(gate, evidence_ids=ids, resolution_reason='Current facts agree in the exact native context')


def line_units(line):
    """Units adjacent to the ordered quantity/duration fields, without conversion."""
    text = line.source.excerpt
    fields = list(re.finditer(r'(?<![\w.])-?\d[\d,]*(?:\.\d+)?(?!\w|\.\d)', text))
    cursor = 0
    result = {}
    for name in ('quantity', 'duration'):
        value = getattr(line, name)
        if value is None:
            continue
        match = next(((i, m) for i, m in enumerate(fields[cursor:], cursor)
                      if Decimal(m.group().replace(',', '')) == Decimal(value)), None)
        if match is None:
            raise ValueError('Quantity or duration has no retained source field')
        cursor, found = match[0] + 1, match[1]
        # A wrapped product name is not the unit of the preceding quantity.
        word = re.match(r'[ \t]+([A-Za-z]+)\b', text[found.end():])
        unit = unit_name(word.group(1)) if word else ''
        if name == 'quantity' and line.rate_basis == 'quantity':
            labelled = {unit_name(value) for value in re.findall(r'\bper[ \t]+([A-Za-z]+)\b', text, re.I)}
            if len(labelled) > 1 or labelled and unit and unit not in labelled:
                raise ValueError('The source has conflicting quantity unit labels')
            if labelled:
                unit = next(iter(labelled))
        result[name] = unit
    return result


def structured_quantity(offer):
    """One explicitly quantified priced line; never sum bundles or components."""
    priced = [line for line in offer.lines if line.rate_basis != 'component']
    quantified = [line for line in priced if line.quantity is not None]
    if len(quantified) != 1:
        raise ValueError('Offer quantity needs an explicit purchase-subject mapping; quantities were not summed')
    line = quantified[0]
    if line.allowance or line.rate_basis not in {'quantity', 'quantity_duration'}:
        raise ValueError('An allowance or ambiguous charging basis cannot establish purchase quantity')
    if any(other.rate_basis != 'fixed' or other.allowance for other in priced if other is not line):
        raise ValueError('Mixed offer lines need an explicit purchase-subject mapping')
    units = line_units(line)
    quantity_unit = unit_name(line.unit) if line.rate_basis == 'quantity' and line.unit else units.get('quantity', '')
    if not quantity_unit or quantity_unit in {'at', 'rate', 'total', 'each', 'aed', 'usd', 'eur'}:
        raise ValueError('The quantity unit is not explicit in its retained source')
    return line.quantity, quantity_unit, line.id
