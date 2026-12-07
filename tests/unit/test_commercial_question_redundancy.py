"""Authored commercial controls; no provider or semantic-quality assertion."""
from copy import deepcopy
from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from saqr.agents.commercial_analysis import analyse_offer
from saqr.contracts.commercial import CommercialOffer
from saqr.domain.validity import quotation_validity

NOW = datetime(2026, 12, 6, 12, tzinfo=UTC)
VALIDITY_QUESTION = 'Please confirm the quotation validity and expiry.'
TAX_QUESTION = 'Confirm whether the quoted grand total includes tax'


def source(text):
    return {'page': 1, 'excerpt': text}


def offer(*, expiry='Valid until 2027-01-01 UTC.', basis='including_tax', taxes=None, total='100'):
    total_text = 'Grand total GBP ' + total + (' including tax.' if basis == 'including_tax' else '.')
    return CommercialOffer.model_validate({
        'currency': 'GBP', 'currency_source': source('GBP'), 'quoted_grand_total': total,
        'quoted_total_basis': basis, 'total_source': source(total_text),
        'lines': [{'id': 'goods', 'category': 'Goods', 'description': 'Goods', 'rate_basis': 'fixed',
                   'unit_rate': '100', 'quoted_total': '100', 'source': source('Goods fixed price GBP 100.')}],
        'charges': taxes if taxes is not None else [
            {'kind': 'tax', 'description': 'Tax', 'amount': '0', 'source': source('Tax GBP 0.')}],
        'conditions': [{'kind': 'validity', 'text': expiry, 'source': source(expiry)}] if expiry else [],
    })


def test_current_explicit_validity_keeps_cited_flag_without_redundant_question():
    value = offer()
    before = deepcopy(value.model_dump())
    result = analyse_offer(value, as_of=NOW, source_context={})
    assert result['validity']['status'] == 'valid'
    assert VALIDITY_QUESTION not in result['questions']
    flag = next(f for f in result['flags'] if f['code'] == 'validity')
    assert flag['text'] == value.conditions[0].text and flag['source'] == value.conditions[0].source.model_dump()
    assert flag['question'] is None and result['commercial_action'] == 'HOLD'
    assert any(f['code'] == 'price_applicability_unresolved' for f in result['flags'])
    assert value.model_dump() == before


@pytest.mark.parametrize('expiry,status', [
    ('Valid until 2027-01-01 UTC.', 'valid'),
    ('Valid until 2027-01-01 UTC if stock remains available.', 'unresolved'),
    ('Valid until 2027-01-01 UTC. Valid until 2028-01-01 UTC.', 'unresolved'),
])
def test_literal_context_does_not_span_classified_expiry_but_retains_every_uncovered_word(expiry,status):
    from saqr.language.extraction.commercial import _retain_source_context
    value=offer(expiry=expiry,basis='unknown')
    before='FICTIONAL QUOTATION — source header.'
    after='Drawing on the following page has additional notes.'
    pages=[{'page':1,'text':'\n'.join([before,expiry,after])}]
    conditions,retained=_retain_source_context([c.model_dump() for c in value.conditions],pages,[])
    assert retained
    assert [c['text'] for c in conditions if c['kind']=='other']==[before,after]
    assert conditions[0]['text']==expiry
    raw=value.model_dump();raw['conditions']=conditions
    result=analyse_offer(CommercialOffer.model_validate(raw),as_of=NOW)
    assert result['validity']['status']==status
    assert (VALIDITY_QUESTION in result['questions'])==(status!='valid')
    assert result['commercial_action']=='HOLD'


@pytest.mark.parametrize('expiry,status', [
    ('Valid until 2020-01-01 UTC.', 'expired'),
    ('Valid until 2027-01-01 UTC if stock remains available.', 'unresolved'),
    ('Valid until 2027-01-01.', 'unresolved'),
    ('Valid until 2027-01-01 UTC. Valid until 2028-01-01 UTC.', 'unresolved'),
])
def test_expired_conditional_timezone_or_conflicting_validity_keeps_question(expiry, status):
    result = analyse_offer(offer(expiry=expiry), as_of=NOW)
    assert result['validity']['status'] == status
    assert VALIDITY_QUESTION in result['questions'] and result['commercial_action'] == 'HOLD'


def test_validity_uses_callers_reviewed_timezone_and_recorded_conflict():
    value = offer(expiry='Valid until 2027-01-01.')
    quote = {'commercial': value.model_dump(), 'terms': {'validity_timezone': 'Asia/Dubai'}}
    valid = quotation_validity(quote, as_of=NOW)
    assert valid['status'] == 'valid'
    result = analyse_offer(value, as_of=NOW, validity=valid)
    assert result['validity'] == valid and VALIDITY_QUESTION not in result['questions']
    quote['valid_until'] = '2027-01-03T00:00:00+00:00'
    conflict = quotation_validity(quote, as_of=NOW)
    assert conflict['status'] == 'unresolved'
    result = analyse_offer(value, as_of=NOW, validity=conflict)
    assert result['validity'] == conflict and VALIDITY_QUESTION in result['questions']


def test_known_zero_tax_omits_inclusion_question_without_classifying_basis_or_clearing_hold():
    value = offer(basis='unknown')
    before = deepcopy(value.model_dump())
    pages = [{'page': 1, 'text': '\n'.join([value.lines[0].source.excerpt, value.total_source.excerpt,
        value.charges[0].source.excerpt, value.conditions[0].text])}]
    result = analyse_offer(value, as_of=NOW, source_context={'pages': pages})
    assert result['before_tax'] == result['conditional_total'] == '100.00' and result['tax'] == '0.00'
    assert TAX_QUESTION not in result['questions']
    assert result['quoted_total_basis'] == 'unknown' and result['commercial_action'] == 'HOLD'
    assert not any(f['code'] == 'price_applicability_unresolved' for f in result['flags'])
    assert any('zero tax' in u and 'not classified' in u for u in result['unknowns'])
    assert value.model_dump() == before


@pytest.mark.parametrize('taxes', [
    [],
    [{'kind': 'tax', 'description': 'Tax', 'amount': '5', 'source': source('Tax GBP 5.')}],
    [{'kind': 'tax', 'description': 'Tax', 'source': source('Tax to be confirmed.')}],
    [{'kind': 'tax', 'description': 'Tax', 'percent': '0', 'source': source('Tax 0%.')}],
    [{'kind': 'tax', 'description': 'Tax', 'amount': '0.00001', 'source': source('Tax GBP 0.00001.')}],
    [{'kind': 'tax', 'description': 'Tax', 'amount': '0', 'source': source('Tax GBP 0 if exemption applies.')}],
    [{'kind': 'tax', 'description': 'Tax', 'amount': '0', 'source': source('Tax GBP 0 or GBP 5.')}],
    [{'kind': 'tax', 'description': 'Tax', 'amount': '0', 'source': source('Tax 5% GBP 0.')}],
    [{'kind': 'tax', 'description': 'Tax', 'amount': '0', 'source': source('Tax GBP 5.')}],
    [{'kind': 'tax', 'description': 'Tax', 'amount': '0', 'source': source('Tax GBP 0.')},
     {'kind': 'tax', 'description': 'VAT', 'percent': '5', 'base': 'subtotal', 'base_status': 'stated',
      'source': source('VAT 5% on subtotal.')}],
])
def test_missing_nonzero_percentage_conditional_or_ambiguous_tax_keeps_inclusion_question(taxes):
    result = analyse_offer(offer(basis='unknown', taxes=taxes), as_of=NOW)
    assert TAX_QUESTION in result['questions'] and result['commercial_action'] == 'HOLD'


def test_separate_conditional_tax_clause_keeps_inclusion_question():
    value = offer(basis='unknown')
    value.conditions.append(type(value.conditions[0])(kind='other', text='Tax depends on exemption if approved.',
        source=source('Tax depends on exemption if approved.')))
    result = analyse_offer(value, as_of=NOW)
    assert TAX_QUESTION in result['questions']


def test_zero_tax_unknown_basis_still_detects_grand_total_mismatch_with_original_citation():
    value = offer(basis='unknown', total='101')
    result = analyse_offer(value, as_of=NOW)
    mismatch = next(f for f in result['flags'] if f['code'] == 'grand_total_mismatch')
    assert mismatch['source'] == value.total_source.model_dump() and mismatch['severity'] == 'High'
    assert result['commercial_action'] == 'HOLD' and result['quoted_total_basis'] == 'unknown'


def test_zero_tax_does_not_hide_line_arithmetic_mismatch():
    raw = offer(basis='unknown').model_dump()
    raw['lines'][0].update(rate_basis='quantity', quantity='2', unit_rate='100', quoted_total='100')
    result = analyse_offer(CommercialOffer.model_validate(raw), as_of=NOW)
    assert {'arithmetic_mismatch', 'grand_total_mismatch'} <= {f['code'] for f in result['flags']}
    assert result['commercial_action'] == 'HOLD'


def test_fixed_amount_and_percentage_are_not_combined_into_zero_tax():
    raw = offer(basis='unknown').model_dump()
    raw['charges'][0]['percent'] = '5'
    with pytest.raises(ValidationError, match='either a quoted fixed amount or percentage'):
        CommercialOffer.model_validate(raw)


def test_validity_question_returns_at_the_actual_timezone_expiry_boundary():
    value = offer(expiry='Valid until 2026-12-06 UTC+04:00.')
    before = deepcopy(value.model_dump())
    current = analyse_offer(value, as_of=datetime(2026, 12, 6, 19, 59, 59, tzinfo=UTC))
    expired = analyse_offer(value, as_of=datetime(2026, 12, 6, 20, tzinfo=UTC))
    assert current['validity']['status'] == 'valid' and VALIDITY_QUESTION not in current['questions']
    assert expired['validity']['status'] == 'expired' and VALIDITY_QUESTION in expired['questions']
    assert expired['commercial_action'] == 'HOLD' and value.model_dump() == before


@pytest.mark.parametrize('status', ['expired', 'unresolved', 'unspecified'])
def test_explicit_whole_quote_validity_does_not_inherit_a_future_clauses_status(status):
    value = offer()
    override = {'status': status, 'reason': 'Caller resolves the complete native quotation',
                'effective_valid_until': None, 'sources': [value.conditions[0].source.model_dump()]}
    result = analyse_offer(value, as_of=NOW, validity=override)
    assert result['validity'] == override and VALIDITY_QUESTION in result['questions']


@pytest.mark.parametrize('wording', [
    'Tax GBP 0 provided the exemption is approved.',
    'Tax GBP 0 pending exemption approval.',
    'Tax GBP 0 only for exempt buyers.',
])
def test_unparsed_zero_tax_qualifier_is_not_an_unconditional_zero_tax_equivalence(wording):
    value = offer(basis='unknown', taxes=[{'kind': 'tax', 'description': 'Tax',
                                         'amount': '0', 'source': source(wording)}])
    before = deepcopy(value.model_dump())
    pages = [{'page': 1, 'text': '\n'.join([value.lines[0].source.excerpt,
        value.total_source.excerpt, wording, value.conditions[0].text])}]
    result = analyse_offer(value, as_of=NOW, source_context={'pages': pages})
    assert TAX_QUESTION in result['questions']
    assert not any('explicit zero tax does not change' in text for text in result['unknowns'])
    assert result['quoted_total_basis'] == 'unknown' and result['commercial_action'] == 'HOLD'
    assert any(f['code'] == 'price_applicability_unresolved' and f['source']['excerpt'] == wording
               for f in result['flags'])
    assert value.model_dump() == before
