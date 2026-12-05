"""Authored source-routing checks, not independent language-quality labels."""
from copy import deepcopy

import pytest

from saqr.language.extraction.offer_selection import catalogue, selection_schema
from saqr.language.extraction.reply import ReplySelection, assemble_reply


TEXT = ('Please confirm the finish; a site survey is needed before scheduling.\n'
        'No samples are required unless the specification changes.\n'
        'Our engineer will obtain the access permit.\n'
        'We may be able to start next month.')


def fixture():
    pages = [dict(page=1, text=TEXT, rows=[])]
    raw = dict(kind='clarification', basis=dict(first=0, last=3), changed_terms=[],
        buyer_requests=[dict(first=0, last=0)], prerequisites=[dict(first=0, last=2)],
        questions=[], offer=None)
    return pages, catalogue(pages), raw


def test_neutral_prerequisites_preserve_mixed_clauses_actors_and_negation_without_inference():
    pages, refs, raw = fixture(); before = deepcopy((pages, refs, raw))
    interpretation, offer = assemble_reply(raw, pages, refs)
    expected = '\n'.join(TEXT.splitlines()[:3])
    assert interpretation['prerequisites'] == [dict(text=expected, source=dict(page=1, excerpt=expected))]
    assert interpretation['buyer_requests'][0]['text'] == TEXT.splitlines()[0]
    assert interpretation['uncategorized'] == [dict(text=TEXT.splitlines()[3], source=dict(page=1, excerpt=TEXT.splitlines()[3]))]
    assert offer is None and interpretation['status'] == 'buyer_review_required'
    assert not {'responsible_actor', 'buyer_required', 'satisfied', 'approved', 'requirements', 'action'} & set(interpretation)
    assert set(interpretation['prerequisites'][0]) == {'text', 'source'}
    assert (pages, refs, raw) == before


def test_type_basis_and_question_citations_cannot_hide_an_uncategorized_condition():
    pages, refs, raw = fixture()
    raw.update(buyer_requests=[], prerequisites=[], questions=[dict(source=1, dimension='terms', question='What specification changes affect this clause?')])
    interpretation, _ = assemble_reply(raw, pages, refs)
    assert interpretation['prerequisites'] == []
    assert [item['text'] for item in interpretation['uncategorized']] == TEXT.splitlines()


@pytest.mark.parametrize('change', ['missing', 'null', 'text', 'empty_object', 'unknown', 'reversed',
    'duplicate', 'overlap', 'boolean', 'extra', 'cross_page', 'too_many'])
def test_invalid_prerequisite_selections_fail_without_repair_or_truncation(change):
    pages, refs, raw = fixture()
    if change == 'missing': raw.pop('prerequisites')
    elif change == 'null': raw['prerequisites'] = None
    elif change == 'text': raw['prerequisites'] = 'site survey'
    elif change == 'empty_object': raw['prerequisites'] = [{}]
    elif change == 'unknown': raw['prerequisites'] = [dict(first=999, last=999)]
    elif change == 'reversed': raw['prerequisites'] = [dict(first=2, last=0)]
    elif change == 'duplicate': raw['prerequisites'] *= 2
    elif change == 'overlap': raw['prerequisites'].append(dict(first=2, last=3))
    elif change == 'boolean': raw['prerequisites'][0]['first'] = True
    elif change == 'extra': raw['prerequisites'][0]['responsible_actor'] = 'buyer'
    elif change == 'cross_page': refs[2]['page'] = 2
    else: raw['prerequisites'] = [dict(first=0, last=0)] * 101
    with pytest.raises(ValueError): assemble_reply(raw, pages, refs)


def test_empty_categories_are_required_and_do_not_claim_complete_understanding():
    pages = [dict(page=1, text='Thank you for your message.', rows=[])]
    raw = dict(kind='acknowledgement', basis=dict(first=0, last=0), changed_terms=[],
        buyer_requests=[], prerequisites=[], questions=[], offer=None)
    interpretation, offer = assemble_reply(raw, pages, catalogue(pages))
    assert interpretation['prerequisites'] == [] and interpretation['buyer_requests'] == []
    assert interpretation['uncategorized'][0]['text'] == pages[0]['text']
    assert offer is None and interpretation['status'] == 'buyer_review_required'
    schema = selection_schema(catalogue(pages), ReplySelection.model_json_schema())
    assert 'prerequisites' in schema['required'] and schema['properties']['prerequisites']['maxItems'] == 100
    assert schema['$defs']['ConditionSelection']['additionalProperties'] is False


def test_a_large_unselected_clause_is_rejected_instead_of_hidden_or_shortened():
    pages = [dict(page=1, text='Acknowledged.\n' + 'x' * 4001, rows=[])]
    raw = dict(kind='acknowledgement', basis=dict(first=0, last=0), changed_terms=[],
        buyer_requests=[], prerequisites=[], questions=[], offer=None)
    with pytest.raises(ValueError, match='complete reply clause exceeds'):
        assemble_reply(raw, pages, catalogue(pages))


def test_optional_offer_selection_accounts_for_its_exact_fields_without_changing_money():
    text = 'Revised offer.\nChair: 2 units GBP 100 GBP 200\nSubtotal GBP 200\nGrand total GBP 200\nTax GBP 0.\nAccess is needed before installation.'
    pages = [dict(page=1, text=text, rows=[])]
    packet = dict(lines=[dict(source=1, description_source=None, description_cell=None, parent_source=None,
        quantity=0, duration=None, rate=1, total=2)], conditions=[], subtotal_source=2, total_source=3, observations=[])
    raw = dict(kind='counteroffer', basis=dict(first=0, last=1), changed_terms=[],
        buyer_requests=[], prerequisites=[dict(first=5, last=5)], questions=[], offer=packet)
    interpretation, offer = assemble_reply(raw, pages, catalogue(pages))
    assert (offer.lines[0].quantity, offer.lines[0].unit_rate, offer.quoted_grand_total) == ('2', '100', '200')
    assert [item['text'] for item in interpretation['uncategorized']] == ['Revised offer.', 'Tax GBP 0.']
    assert interpretation['prerequisites'][0]['text'] == text.splitlines()[-1]
