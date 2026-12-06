"""Authored source-reading neighbors; no independent language-quality labels."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta

import pytest

from saqr.agents.commercial_analysis import analyse_offer
from saqr.contracts.commercial import material_source_conditions, stated_condition_kinds
from saqr.domain.validity import quotation_validity
from saqr.language.extraction.commercial import extract_table_offer, validate_sources


NOW = datetime(2026, 12, 6, tzinfo=UTC)
UNVERIFIED = 'No supported quotation expiry has been verified; review the retained source terms.'
CONTRACT = ('This Quote shall not become a binding contract until signed and delivered by both Customer and PlayPower LT\n'
            'Farmington Inc ("PPLT"). Sales Representative is not authorized to sign this Quote on behalf of PPLT or Customer.')


def quote(text, kind='validity'):
    return {'commercial': {'conditions': [
        {'kind': kind, 'text': text, 'source': {'page': 1, 'excerpt': text}},
    ]}}


def native_offer(text):
    rows = []
    for y, values in [(100, [(10, 'Qty'), (120, 'Description'), (450, 'Price')]),
                      (85, [(10, '1'), (120, 'Authored source item'), (450, 'AED 100.00')])]:
        rows.append({'y': y, 'cells': [{'x': x, 'y': y, 'text': value} for x, value in values],
                     'text': ' | '.join(value for _, value in values)})
    pages = [{'page': 1, 'text': '\n'.join(row['text'] for row in rows), 'rows': rows},
             {'page': 2, 'text': text, 'rows': []}]
    offer = extract_table_offer(pages)
    assert len(offer.lines) == 1
    validate_sources(offer, pages)
    return offer


def assert_complete_source_retained(text, offer):
    spans = []
    for condition in offer.conditions:
        if condition.source.page != 2:
            continue
        assert condition.text == condition.source.excerpt
        start = text.index(condition.text)
        spans.append((start, start + len(condition.text)))
    assert all(char.isspace() or any(start <= i < end for start, end in spans)
               for i, char in enumerate(text))


@pytest.mark.parametrize('text', [
    'Quote Date 10/25/2024\nExpires 12/20/2024\nCertification EXP Date 12/19/2024\nTerms NET 30',
    'Quotation expires 12/20/2024; certification expires 12/19/2024.',
    'Certification expiry 2099-12-31 UTC.',
])
def test_unsupported_or_unclassified_expiry_never_claims_original_absence(text):
    # A supported ISO date in a certification clause is not quotation expiry.
    source = quote(text, 'other')
    before = deepcopy(source)
    result = quotation_validity(source, as_of=NOW)
    assert result['status'] in {'unspecified', 'unresolved'}
    assert result['effective_valid_until'] is None
    assert 'No validity term is stated' not in result['reason']
    assert source == before


def test_slash_date_header_is_retained_without_guessing_expiry_or_granting_approval():
    text = ('Quotation\nQuote Date | 10/25/2024\nExpires | 12/20/2024\n'
            'Certification EXP Date 12/19/2024\nTerms | NET 30')
    offer = native_offer(text)
    assert any('Expires | 12/20/2024' in c.text for c in offer.conditions)
    result = quotation_validity({'commercial': offer.model_dump()}, as_of=NOW)
    assert result == {'status': 'unspecified', 'reason': UNVERIFIED,
                      'effective_valid_until': None, 'sources': []}
    assessment = analyse_offer(offer, as_of=NOW, source_context={})
    assert assessment['commercial_action'] == 'HOLD'
    assert assessment['validity'] == result


@pytest.mark.parametrize('source', [{}, {'commercial': {'conditions': []}}])
def test_empty_terms_stay_unspecified_with_neutral_unverified_wording(source):
    assert quotation_validity(source, as_of=NOW) == {
        'status': 'unspecified', 'reason': UNVERIFIED,
        'effective_valid_until': None, 'sources': [],
    }


@pytest.mark.parametrize('text,status,boundary', [
    ('Valid until 2099-12-31 UTC.', 'valid', '2100-01-01T00:00:00+00:00'),
    ('Valid until 2024-12-31 UTC.', 'expired', '2025-01-01T00:00:00+00:00'),
    ('Valid for 30 days from the quotation date.', 'unresolved', None),
    ('Valid until 2099-12-31.', 'unresolved', None),
    ('Valid until 2099-12-31T12:00:00+04 UTC.', 'unresolved', None),
    ('Offer valid until 2099-12-31 UTC if signed.', 'unresolved', None),
])
def test_supported_expiry_and_unresolved_neighbors_keep_status_sources_and_boundaries(text, status, boundary):
    source = quote(text)
    result = quotation_validity(source, as_of=NOW)
    assert result['status'] == status
    assert result['effective_valid_until'] == boundary
    assert result['sources'] == [source['commercial']['conditions'][0]['source']]


def test_timestamp_equality_and_date_only_exclusive_boundary_are_unchanged():
    boundary = datetime(2026, 12, 7, tzinfo=UTC)
    explicit = quote('Valid until 2026-12-07T00:00:00+00:00.')
    assert quotation_validity(explicit, as_of=boundary)['status'] == 'valid'
    assert quotation_validity(explicit, as_of=boundary + timedelta(microseconds=1))['status'] == 'expired'
    whole_day = quote('Valid until 2026-12-06 UTC.')
    assert quotation_validity(whole_day, as_of=boundary - timedelta(microseconds=1))['status'] == 'valid'
    assert quotation_validity(whole_day, as_of=boundary)['status'] == 'expired'


@pytest.mark.parametrize('text', [
    CONTRACT,
    'The agreement is signed and delivered by both parties.',
    'The contract must be signed and delivered by each party.',
    'The quotation shall be signed and delivered within five days.',
    'The agreement is not binding until signed and delivered by both parties.',
    'The document shall not become effective until signed and delivered by its parties.',
    'A contract signed and delivered by both parties takes effect on receipt.',
])
def test_explicit_document_execution_does_not_create_goods_delivery_question(text):
    before = text
    assert 'delivery' not in stated_condition_kinds(text)
    assert 'delivery' not in material_source_conditions(text)
    assert 'other' in stated_condition_kinds(text)
    assert 'unresolved condition' in material_source_conditions(text)
    offer = native_offer(text)
    assert all(c.kind != 'delivery' for c in offer.conditions)
    assert_complete_source_retained(text, offer)
    assert text == before
    assessment = analyse_offer(offer, as_of=NOW, source_context={})
    assert assessment['commercial_action'] == 'HOLD'
    assert any('Clarify unresolved condition:' in unknown for unknown in assessment['unknowns'])
    assert 'Please confirm the delivery deadline and the event that starts its clock.' not in assessment['questions']


@pytest.mark.parametrize('text', [
    'Goods delivered by 2099-12-01.',
    'Equipment delivered within 30 days.',
    'Delivery deadline is subject to confirmation.',
    'Goods under this contract must be signed and delivered by Friday.',
    'The contract requires equipment to be signed and delivered by Friday.',
    'The contract goods must be signed and delivered by Friday.',
    'A signed agreement does not change the delivery date.',
    'Goods delivered by the supplier after the contract is signed.',
])
def test_goods_and_ambiguous_delivery_are_not_suppressed_by_document_words(text):
    assert 'delivery' in stated_condition_kinds(text)
    assert 'delivery' in material_source_conditions(text)


@pytest.mark.parametrize('text', [
    'The agreement must be signed and delivered by both parties. Goods delivered by 2099-12-01.',
    'Goods delivered by 2099-12-01; the contract is signed and delivered by both parties.',
    'The document is signed and delivered within five days. Equipment delivered within ten days.',
    CONTRACT + '\nDelivery deadline is subject to confirmation.',
])
def test_each_physical_delivery_occurrence_survives_document_execution_in_same_block(text):
    assert 'delivery' in stated_condition_kinds(text)
    offer = native_offer(text)
    assert any(c.kind == 'delivery' for c in offer.conditions)
    # Exact original words survive; classification masking is never saved text.
    assert all(c.text == c.source.excerpt for c in offer.conditions)
    assert_complete_source_retained(text, offer)
    assessment = analyse_offer(offer, as_of=NOW, source_context={})
    assert assessment['commercial_action'] == 'HOLD'
    assert 'Please confirm the delivery deadline and the event that starts its clock.' in assessment['questions']


def test_other_material_kinds_survive_document_execution_classification():
    text = 'The agreement is signed and delivered by both parties. Availability is unknown; cancellation fees apply.'
    assert stated_condition_kinds(text) == {'availability', 'cancellation', 'other'}
    assert material_source_conditions(text) == {'availability', 'unresolved condition'}


@pytest.mark.parametrize('text', [
    'The agreement must be signed and delivered by both parties.',
    'The contract is not binding until signed and delivered by both parties.',
    'The document shall be signed and delivered within five days.',
])
def test_unpriced_fallback_keeps_execution_as_exact_unresolved_source(text):
    pages = [{'page': 1, 'text': text, 'rows': []}]
    offer = extract_table_offer(pages)
    validate_sources(offer, pages)
    assert offer.lines == []
    assert any(c.kind == 'other' and c.text == text and c.source.excerpt == text for c in offer.conditions)
    assessment = analyse_offer(offer, as_of=NOW, source_context={})
    assert assessment['commercial_action'] == 'HOLD'
    assert any('Clarify unresolved condition:' in unknown for unknown in assessment['unknowns'])
    assert 'Please confirm the delivery deadline and the event that starts its clock.' not in assessment['questions']


def test_unpriced_mixed_source_keeps_document_and_physical_delivery_separately():
    execution = 'The agreement must be signed and delivered by both parties.'
    goods = 'Goods delivered by 2099-12-01.'
    pages = [{'page': 1, 'text': execution + '\n' + goods, 'rows': []}]
    offer = extract_table_offer(pages)
    validate_sources(offer, pages)
    assert any(c.kind == 'other' and c.text == execution for c in offer.conditions)
    assert any(c.kind == 'delivery' and c.text == goods for c in offer.conditions)
    assessment = analyse_offer(offer, as_of=NOW, source_context={})
    assert assessment['commercial_action'] == 'HOLD'
    assert 'Please confirm the delivery deadline and the event that starts its clock.' in assessment['questions']
