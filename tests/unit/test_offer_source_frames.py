"""Generic native geometry and governing clauses; never independent quality gold."""
from copy import deepcopy
import pytest
from saqr.contracts.commercial import CommercialOffer
from saqr.language.extraction.commercial import extract_table_offer,validate_sources,source_terms


def pages(rows):
    native=[dict(y=y,cells=[dict(x=x,text=text) for x,text in cells],text=' | '.join(t for _,t in cells)) for y,cells in rows]
    return [dict(page=1,text='\n'.join(row['text'] for row in native),rows=native)]


def package():
    return pages([(100,[(10,'Qty'),(50,'Ref'),(100,'Equipment'),(450,'Price')]),
        (90,[(100,'Exercise bundle:')]),(80,[(100,'1x Walker')]),
        (70,[(10,'1'),(50,'A'),(100,'1x Bicycle'),(450,'£600.00')]),
        (60,[(100,'1x Rower')]),(50,[(100,'Installation')]),
        (35,[(10,'1'),(50,'B'),(100,'Table'),(450,'£200.00')]),
        (20,[(350,'Sub Total'),(450,'£800.00')])])


def test_one_printed_group_price_retains_parent_and_all_unpriced_components():
    p=package();before=deepcopy(p);offer=extract_table_offer(p);validate_sources(offer,p)
    parent=offer.lines[0];children=[line for line in offer.lines if line.parent_id==parent.id]
    assert parent.description=='Exercise bundle:' and parent.quoted_total=='600.00'
    assert parent.unit_rate is None and parent.unit is None and parent.rate_basis=='unknown'
    assert [c.description for c in children]==['1x Walker','1x Bicycle','1x Rower']
    assert all(c.rate_basis=='component' and c.unit_rate is None and c.quoted_total is None for c in children)
    assert 'Installation' in parent.source.excerpt and parent.source.excerpt in p[0]['text']
    assert [line.quoted_total for line in offer.lines if not line.parent_id]==['600.00','200.00']
    assert p==before
    altered=offer.model_dump();altered['lines'][1]['quoted_total']='200'
    with pytest.raises(ValueError):validate_sources(CommercialOffer.model_validate(altered),p)
    altered=offer.model_dump();altered['lines'].pop(1)
    with pytest.raises(ValueError,match='match the explicit table fields'):validate_sources(CommercialOffer.model_validate(altered),p)
    altered=offer.model_dump();altered['lines'][0]['source']['excerpt']=p[0]['rows'][3]['text']
    with pytest.raises(ValueError):validate_sources(CommercialOffer.model_validate(altered),p)


@pytest.mark.parametrize('change',['multiple_prices','wrong_column','missing_heading'])
def test_ambiguous_group_layout_does_not_infer_parent_or_allocations(change):
    p=package()
    if change=='multiple_prices':p[0]['rows'][2]['cells']=[dict(x=10,text='1'),dict(x=100,text='1x Walker'),dict(x=450,text='£100.00')]
    elif change=='wrong_column':p[0]['rows'][1]['cells'][0]['x']=600
    else:p[0]['rows'][1]['cells'][0]['text']='Exercise bundle'
    for row in p[0]['rows']:row['text']=' | '.join(c['text'] for c in row['cells'])
    p[0]['text']='\n'.join(row['text'] for row in p[0]['rows'])
    offer=extract_table_offer(p);validate_sources(offer,p)
    assert not any(line.parent_id for line in offer.lines)
    assert all(line.rate_basis=='unknown' and line.unit_rate is None for line in offer.lines)
    if change=='multiple_prices':assert [line.quoted_total for line in offer.lines]==['100.00','600.00','200.00']


def test_centred_price_retains_full_optional_and_site_dependent_scope():
    p=pages([(100,[(10,'Qty'),(100,'Description'),(450,'Price')]),
        (90,[(100,'Optional removal of waste material creat-')]),(85,[(10,'1'),(450,'£400.00')]),
        (80,[(100,'ed during installation.')]),
        (65,[(100,'Secure storage, or split deliveries, for the dura-')]),(60,[(10,'1'),(450,'£90.00')]),
        (55,[(100,'tion of the contract (Site/Access Dependent)')]),
        (40,[(350,'Sub Total'),(450,'£490.00')])])
    offer=extract_table_offer(p);validate_sources(offer,p)
    assert offer.lines[0].allowance and 'Optional removal' in offer.lines[0].description
    assert 'ed during installation.' in offer.lines[0].source.excerpt
    assert 'Site/Access Dependent' in offer.lines[1].description
    assert not offer.lines[1].allowance and offer.lines[1].quoted_total=='90.00'
    assert all(line.source.excerpt in p[0]['text'] for line in offer.lines)


def test_equidistant_description_is_not_assigned_to_either_price():
    p=pages([(100,[(10,'Qty'),(100,'Description'),(450,'Price')]),
        (80,[(10,'1'),(450,'£100.00')]),(70,[(100,'Uncertain scope')]),
        (60,[(10,'1'),(450,'£200.00')]),(40,[(350,'Sub Total'),(450,'£300.00')])])
    offer=extract_table_offer(p);validate_sources(offer,p)
    assert all('Uncertain scope' not in line.description for line in offer.lines)


def payment(change=None):
    p=pages([(100,[(20,'Discounted Prompt Payment Terms: 25% deposit and balance in-')]),
        (85,[(20,'voice payable after delivery.')])])
    if change=='column':p[0]['rows'][1]['cells'][0]['x']=200
    if change=='ambiguous':
        p[0]['text']+='\n'+p[0]['rows'][1]['text']
    if change=='page':
        following=p[0]['rows'].pop();p[0]['text']=p[0]['rows'][0]['text']
        p.append(dict(page=2,text=following['text'],rows=[following]))
    return p


def test_prompt_payment_and_deposit_keep_exact_complete_clause_without_charge_inference():
    p=payment();terms=list(source_terms(p));assert [term['excerpt'] for term in terms]==[p[0]['text']]
    offer=extract_table_offer(p);validate_sources(offer,p)
    assert offer.conditions[0].text==p[0]['text'] and offer.conditions[0].percent=='25'
    assert not offer.charges and offer.quoted_grand_total is None


@pytest.mark.parametrize('change',['column','page','ambiguous'])
def test_payment_continuation_requires_unique_same_page_and_column(change):
    p=payment(change);offer=extract_table_offer(p);validate_sources(offer,p)
    assert not any('in-\nvoice' in c.text for c in offer.conditions)
    assert any('unresolved wrapped continuation' in text for text in offer.unresolved)


def test_conditional_discount_price_is_retained_separately_from_unconditional_total():
    p=pages([(100,[(10,'Qty'),(100,'Description'),(450,'Price')]),
        (80,[(10,'1'),(100,'Chair'),(450,'GBP 200')]),
        (60,[(10,'Grand total GBP 200 including tax.')]),
        (40,[(10,'Prompt Payment Offer: GBP 180')])])
    offer=extract_table_offer(p);validate_sources(offer,p)
    assert offer.quoted_grand_total=='200'
    assert any(c.text=='Prompt Payment Offer: GBP 180' for c in offer.conditions)
    assert [line.quoted_total for line in offer.lines]==['200']


def test_unknown_governing_context_stays_complete_literal_and_explicitly_unresolved():
    from saqr.language.extraction.commercial import source_blocks,compact
    p=package()
    clauses=['Ownership remains with the supplier until payment in full.',
             'Warranty excludes improper use and accidental damage.',
             'The 15 day payment plan replaces the discounted prompt payment amount.']
    p[0]['text']+='\n'+'\n'.join(clauses)
    offer=extract_table_offer(p);validate_sources(offer,p)
    assert all(any(compact(text) in compact(c.text) for c in offer.conditions) for text in clauses)
    assert any('not as interpreted legal clauses or financial approval' in text for text in offer.unresolved)
    assert all(len(c.text)<=4000 and c.source.excerpt==c.text for c in offer.conditions)
    assert '6407' not in ''.join(c.text for c in offer.conditions)


def test_complete_unclassified_block_over_bound_fails_without_truncation():
    p=package();p[0]['text']+='\n'+'Unclassified'+('x'*4001)
    with pytest.raises(ValueError,match='exceeds the native condition bound; no text was truncated'):
        extract_table_offer(p)


def test_classified_conditions_cannot_be_dropped_to_fit_context_frames():
    p=package();p[0]['text']+='\n'+'\n'.join('Scope '+str(i)+' excluded.' for i in range(101))
    with pytest.raises(ValueError,match='100|too_long'):
        extract_table_offer(p)
