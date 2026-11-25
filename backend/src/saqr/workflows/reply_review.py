"""Bind buyer-reviewed reply passages to the exact new offer and requirement version."""
from decimal import Decimal, InvalidOperation
import re

from saqr.language.extraction.commercial import source_blocks
from saqr.contracts.money import decimal_string, source_amount


def record_requirement_evidence(repository, connection, case_id, message, quote_id, version, rows):
    case = repository.require_case(case_id)
    if case['active_requirement_version'] != version:
        raise ValueError('Requirements changed. Reopen the reply and review the current version.')
    current = repository.requirement_versions(case_id)
    requirements = {row['key']: row for row in current[-1]['requirements']} if current else {}
    passages = set(source_blocks(message['body']))
    seen = set()
    for row in rows:
        key = row['requirement_key']
        requirement = requirements.get(key)
        if key in seen or requirement is None:
            raise ValueError('Each selected requirement must match one current requirement.')
        seen.add(key)
        label = requirement['label']
        passage = row['passage'].strip()
        value = row['value'] if requirement.get('value_type') == 'money' else row['value'].strip()
        if passage not in passages or not value:
            raise ValueError(f'{label}: copy a complete line or sentence from this reply and enter its stated value.')
        if re.search(r"\b(?:no|not|without|excluded|optional|unconfirmed|unavailable|TBD|if|unless)\b|n['’]t\b|subject to|to be confirmed", passage, re.I):
            raise ValueError(f'{label}: the passage is conditional or negative. Leave this fact unconfirmed.')
        unit = requirement.get('unit')
        if requirement.get('value_type') == 'money':
            decimal_string(value, usable=True)
            if not source_amount(value, requirement.get('currency'), unit, passage, source=message['body']):
                raise ValueError(f'{label}: retain the exact amount, stated currency and basis from this reply.')
        elif requirement.get('value_type') == 'number' or requirement['operator'] in {'gte', 'lte'}:
            pattern = r'(?<![\w.+,−-])([+−-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?)(?!\w|[.,]\d)'
            suffix = r'\s+' + re.escape(unit) + r'(?!\w)' if unit else ''
            try:
                matches = list(re.finditer(pattern + suffix, passage, re.I))
                number = Decimal(value)
                if len(matches) != 1 or not number.is_finite() or number != Decimal(
                    matches[0][1].replace(',', '').replace('−', '-')
                ):
                    raise ValueError
            except (InvalidOperation, ValueError):
                raise ValueError(f'{label}: the passage needs the exact stated number and unit.') from None
            value = str(number)
        else:
            if not re.search(r'(?<!\w)' + re.escape(value) + r'(?!\w)', passage, re.I):
                raise ValueError(f'{label}: the value must appear in the selected passage.')
            if requirement.get('value_type') == 'boolean' or requirement['operator'] == 'true':
                if value.casefold() not in {'true', 'false', 'yes'}:
                    raise ValueError(f'{label}: select an explicit yes or no answer.')
                value = value.casefold() != 'false'
        repository._add_evidence(connection, case_id, {
            'supplier_id': message['supplier_id'], 'claim_key': key, 'claim_type': 'commercial_terms',
            'value': {'value': value, 'unit': unit, 'subject_kind': 'offer', 'subject_ref': quote_id,
                      'case_id': case_id, 'requirement_version': version,
                      **({'value_type':'money', 'currency':requirement['currency']} if requirement.get('value_type') == 'money' else {})},
            'evidence_status': 'supplier_stated', 'source_label': message['subject'][:200],
            'passage': passage, 'page': '1', 'scope': 'offer:' + quote_id,
        })
