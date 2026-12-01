"""Aggregates and shipping do not require duplicated fictional product rows."""
import pytest
from saqr.contracts.commercial import CommercialOffer
from saqr.language.extraction.commercial import validate_sources


def example(symbol="$ "):
    row='Item | 2 | $7.00 | $14.00'
    total='Sub Total: | $14.00\nTotal | $14.00'
    shipping='Shipping and Handling: | $0.00'
    row=row.replace('$',symbol);total=total.replace('$',symbol);shipping=shipping.replace('$',symbol)
    text=row+'\nNotes: | '+total.splitlines()[0]+'\n'+shipping+'\n'+total.splitlines()[1]
    source=lambda excerpt:{'page':1,'excerpt':excerpt}
    return CommercialOffer.model_validate({'lines':[{'id':'one','category':'Goods','description':'Item',
        'quantity':'2','unit_rate':'7','quoted_total':'14','rate_basis':'unknown','source':source(row)}],
        'quoted_subtotal':'14','quoted_grand_total':'14','total_source':source(text[text.index('Sub Total:'):]),
        'charges':[{'kind':'fee','description':'Shipping and handling','amount':'0','source':source(shipping)}],
        'unresolved':['Currency, unit and charging basis require confirmation.']}),[{'page':1,'text':text}]


@pytest.mark.parametrize("symbol",["$","USD "])
def test_source_linked_aggregates_and_zero_shipping_are_not_duplicated_as_products(symbol):
    offer,pages=example(symbol);validate_sources(offer,pages)


def test_a_separate_omitted_product_price_still_rejects():
    offer,pages=example();pages[0]['text']+='\nAnother item | $20.00'
    with pytest.raises(ValueError,match='price occurrence'):validate_sources(offer,pages)


def test_unretained_ordinary_total_still_requires_review():
    offer,pages=example();offer.quoted_subtotal=None;offer.quoted_grand_total=None;offer.total_source=None
    with pytest.raises(ValueError,match='price occurrence'):validate_sources(offer,pages)


@pytest.mark.parametrize('duplicate',[False,True])
def test_freight_keeps_its_existing_service_line_without_a_duplicate_charge(duplicate):
    excerpt='Freight fixed price AED 12'
    source={'page':1,'excerpt':excerpt}
    raw={'lines':[{'id':'freight','description':'Freight','category':'Services',
        'rate_basis':'fixed','unit_rate':'12','quoted_total':'12','source':source}]}
    if duplicate:
        raw['charges']=[{'kind':'fee','description':'Freight','amount':'12','source':source}]
    offer=CommercialOffer.model_validate(raw);pages=[{'page':1,'text':excerpt}]
    if duplicate:
        with pytest.raises(ValueError,match='both a priced line and a charge'):validate_sources(offer,pages)
    else:
        validate_sources(offer,pages)


@pytest.mark.parametrize('retained',[False,True])
def test_conditional_freight_line_does_not_bypass_its_governing_clause(retained):
    excerpt='Freight fixed price AED 12 subject to site access'
    source={'page':1,'excerpt':excerpt}
    raw={'lines':[{'id':'freight','description':'Freight','category':'Services',
        'rate_basis':'fixed','unit_rate':'12','quoted_total':'12','source':source}]}
    if retained:raw['conditions']=[{'kind':'other','text':excerpt,'source':source}]
    offer=CommercialOffer.model_validate(raw);pages=[{'page':1,'text':excerpt}]
    if retained:
        validate_sources(offer,pages)
    else:
        with pytest.raises(ValueError,match='governing condition'):validate_sources(offer,pages)
