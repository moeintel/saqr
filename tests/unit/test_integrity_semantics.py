"""Deterministic semantic boundaries and their supported neighboring cases."""
from copy import deepcopy
from datetime import datetime, UTC

import pytest

from saqr.domain.validity import quotation_validity
from saqr.agents.commercial_ranking import lifecycle_cost
from saqr.contracts.commercial import CommercialOffer
from saqr.language.extraction.commercial import validate_sources
from saqr.language.matching.facts import structured_quantity


def test_plain_text_duration_unit_is_grounded():
    from test_commercial_intelligence import offer, TEXT
    raw = offer()
    validate_sources(CommercialOffer.model_validate(raw), [{'page': 1, 'text': TEXT}])
    raw['lines'][1]['unit'] = 'Day'
    with pytest.raises(ValueError, match='unit'):
        validate_sources(CommercialOffer.model_validate(raw), [{'page': 1, 'text': TEXT}])
    with pytest.raises(ValueError, match='unit'):
        validate_sources(CommercialOffer.model_validate(raw), [{'page': 1, 'text': TEXT,
            'rows': [{'cells': [{'text':'Unrelated'}, {'text':'table'}], 'text': 'Unrelated | table'}]}])


def test_date_only_needs_confirmed_zone_and_covers_the_whole_day():
    text = 'Valid until 2026-11-01 Asia/Dubai.'
    quote = {'commercial': {'conditions': [{'kind': 'validity', 'text': text, 'source': {'page': 1, 'excerpt': text}}]}}
    assert quotation_validity(quote, as_of=datetime(2026, 11, 1, 19, 59, 59, tzinfo=UTC))['status'] == 'valid'
    assert quotation_validity(quote, as_of=datetime(2026, 11, 1, 20, tzinfo=UTC))['status'] == 'expired'
    quote['commercial']['conditions'][0]['text'] = 'Valid until 2026-11-01.'
    assert quotation_validity(quote, as_of=datetime(2026, 11, 1, tzinfo=UTC))['status'] == 'unresolved'


def test_explicit_timestamp_equality_and_conflict_preserve_boundaries():
    text = 'Valid until 2026-11-01T20:00:00+00:00.'
    quote = {'commercial': {'conditions': [{'kind': 'validity', 'text': text}]}}
    boundary = datetime(2026, 11, 1, 20, tzinfo=UTC)
    assert quotation_validity(quote, as_of=boundary)['status'] == 'valid'
    quote['valid_until'] = '2026-11-02T20:00:00+00:00'
    assert quotation_validity(quote, as_of=boundary)['status'] == 'unresolved'
    assert quotation_validity(quote, as_of=boundary.replace(second=1))['status'] == 'expired'
    assert quotation_validity({})['status'] == 'unspecified'


def test_multi_line_quantity_is_not_summed_and_duration_unit_is_not_quantity_unit():
    from test_commercial_intelligence import offer
    raw = offer()
    with pytest.raises(ValueError, match='not summed'):
        structured_quantity(CommercialOffer.model_validate(raw))
    raw['lines'] = [raw['lines'][1]]
    quantity, unit, line = structured_quantity(CommercialOffer.model_validate(raw))
    assert (quantity, unit, line) == ('1', 'person', 'manager')


def test_tco_conflict_is_not_silently_selected():
    scope = {'years': 2, 'components': [{'key': 'maintenance', 'label': 'Maintenance', 'period': 'annual'}]}
    row = dict(id='one', supplier_id='supplier', claim_key='maintenance', evidence_status='supported',
               case_id='unit-case', scope='offer:unit-offer', observed_at='2026-01-01T00:00:00+00:00',
               value=dict(amount='20', currency='AED', period='annual', included_in_offer=False))
    other = deepcopy(row); other['id'] = 'two'; other['value']['amount'] = '80'
    # This arithmetic unit test injects reviewed native contexts. API journeys
    # independently prove reconstruction; a bare generic record has no cost authority.
    contexts={r['id']:dict(evidence_id=r['id'],case_id=r['case_id'],supplier_id=r['supplier_id'],
        version=1,subject_quotation_id='unit-offer',observed_at=r['observed_at'],
        costs={'maintenance':deepcopy(r['value'])}) for r in (row,other)}
    from decimal import Decimal
    result, unknowns = lifecycle_cost(scope, 'supplier', [row, other], Decimal('100'), 'AED', financial_source_contexts=contexts)
    assert result['total'] is None and 'conflicts' in unknowns[0]
    other['evidence_status'] = 'superseded'
    result, unknowns = lifecycle_cost(scope, 'supplier', [row, other], Decimal('100'), 'AED', financial_source_contexts=contexts)
    assert result['total'] == '140' and not unknowns
    other['evidence_status'] = 'supported'; other['value']['amount'] = '20.00'
    contexts['two']['costs']['maintenance']['amount']='20.00'
    result, unknowns = lifecycle_cost(scope, 'supplier', [row, other], Decimal('100'), 'AED', financial_source_contexts=contexts)
    assert result['total'] == '140' and not unknowns
    assert result['components'][0]['evidence_ids'] == ['one', 'two']


def test_deterministic_extraction_retains_explicit_validity():
    from saqr.language.extraction.commercial import extract_table_offer
    text = 'AED\nValid until 2026-11-01T20:00:00+00:00.'
    extracted = extract_table_offer([{'page': 1, 'text': text}])
    assert extracted.conditions[0].kind == 'validity'
    assert extracted.conditions[0].text == text.splitlines()[1]


@pytest.mark.parametrize('key,value,unit', [('lead_time_days',5,'weeks'), ('quantity',4,'kg')])
def test_native_flat_units_cannot_satisfy_a_different_measure(key, value, unit):
    from saqr.agents.qualification import evidence_gates
    source = dict(id='source',supplier_id='supplier',claim_key='quotation',evidence_status='supported')
    quote = dict(id='quote',supplier_id='supplier',source_evidence_id='source',**{key:value})
    rule = dict(key=key,label=key,value=value,operator='gte',mandatory=True,value_type='number',unit=unit)
    gates, _ = evidence_gates([rule],'supplier',[source],quote)
    assert gates[0].status.value == 'unknown'
    rule['unit'] = 'days' if key == 'lead_time_days' else 'units'
    gates, _ = evidence_gates([rule],'supplier',[source],quote)
    assert gates[0].status.value == 'pass'


def test_omitted_qualified_minimum_keeps_two_supplier_default():
    from saqr.agents.commercial_comparison import compare
    result = compare(requirements=[], suppliers=[], quotations=[], evidence=[], minimum_comparable_quotes=2)
    assert result['completion']['minimum_qualified_suppliers'] == 2
    assert result['completion']['minimum_comparable_quotes'] == 2
