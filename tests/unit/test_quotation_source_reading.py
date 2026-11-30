"""Fictional source examples: reading repairs must preserve financial rejection."""
import pytest

from saqr.contracts.commercial import CommercialOffer, OfferLine
from saqr.language.extraction.commercial import stated_currencies, validate_sources
from saqr.language.matching.facts import line_units


def line(text, *, quantity='1000', unit='User', **changes):
    values=dict(id='licenses', category='Software', description='Licenses',
        quantity=quantity, unit=unit, rate_basis='quantity', unit_rate='5', quoted_total='5000',
        source={'page':1, 'excerpt':text})
    return OfferLine.model_validate({**values, **changes})


@pytest.mark.parametrize('text', [
    '1000\nIdentity service subscription Per User\n5 rate 5000 total',
    '1000\nOther product name per user\n5 rate 5000 total',
    '1000\r\nWrapped product description PER USER\r\n5 rate 5000 total',
])
def test_explicit_per_unit_is_not_replaced_by_wrapped_product_name(text):
    assert line_units(line(text)) == {'quantity':'user'}


def test_wrapped_product_name_without_a_stated_unit_is_unknown():
    assert line_units(line('1000\nProduct description\n5 rate 5000 total')) == {'quantity':''}


def test_conflicting_explicit_unit_labels_are_not_guessed():
    with pytest.raises(ValueError, match='unit'):
        line_units(line('1000\nPer User or per Device\n5 rate 5000 total'))


def test_quantity_and_duration_keep_their_own_units():
    row=line('1000 users 2 months 5 per user 10000 total', duration='2', rate_basis='quantity_duration')
    assert line_units(row) == {'quantity':'user', 'duration':'month'}


@pytest.mark.parametrize('text,expected', [
    ('5.9 All leaflets and particulars are approximate.', set()),
    ('3.2 Try another supplier before ordering.', set()),
    ('4.1 Top surface measurements are nominal.', set()),
    ('ALL 100.00', {'ALL'}),
    ('100.00 ALL', {'ALL'}),
    ('Currency: all', {'ALL'}),
    ('Price 100.00 All', {'ALL'}),
    ('Unit price usd 100.00 per user', {'USD'}),
    ('100.00 usd per user', {'USD'}),
    ('usd 100.00', {'USD'}),
    ('100.00 usd', {'USD'}),
    ('USD 100.00 and EUR 20.00', {'USD','EUR'}),
    ('100 USD per unit; 20 EUR delivery', {'USD','EUR'}),
])
def test_currency_requires_a_code_or_unambiguous_monetary_context(text, expected):
    assert stated_currencies(text) == expected


def fixed_offer(text='Item USD 100.00', *, currency='USD'):
    return CommercialOffer.model_validate(dict(currency=currency,
        currency_source={'page':1,'excerpt':text}, lines=[dict(id='item', category='Goods',
            description='Item', rate_basis='fixed', unit_rate='100', quoted_total='100',
            source={'page':1,'excerpt':text})]))


@pytest.mark.parametrize('metadata', ['Elevated Activities Total: 15', 'Floor Activities Total: 4',
    'Inspection count total: 8', '5.9 All leaflets and specifications are approximate.'])
def test_nonfinancial_counts_and_section_prose_are_not_missing_price_rows(metadata):
    validate_sources(fixed_offer(), [{'page':1,'text':'Item USD 100.00\n'+metadata}])


@pytest.mark.parametrize('missing', ['Additional service USD 20.00', 'Additional service price 20.00',
    'Service total USD 20.00', 'Package 20.00', '20.00 each', 'Allowance 20.00'])
def test_genuine_omitted_prices_still_reject(missing):
    with pytest.raises(ValueError, match='price occurrence'):
        validate_sources(fixed_offer(), [{'page':1,'text':'Item USD 100.00\n'+missing}])


@pytest.mark.parametrize('other', ['ALL 20.00', '20.00 ALL', 'Currency: all',
    'Delivery price 20.00 eur', '20.00 eur per item', 'EUR 20.00'])
def test_genuine_currency_conflicts_still_reject(other):
    with pytest.raises(ValueError, match='currencies conflict'):
        validate_sources(fixed_offer(), [{'page':1,'text':'Item USD 100.00\n'+other}])


def test_legitimate_all_currency_is_not_removed_to_fix_the_english_word():
    validate_sources(fixed_offer('Item ALL 100.00',currency='ALL'),
                     [{'page':1,'text':'Item ALL 100.00'}])


def test_wrong_declared_unit_still_rejects():
    raw=line('1000 users 5 rate 5000 total',unit='Device')
    offer=CommercialOffer.model_validate({'lines':[raw.model_dump()]})
    with pytest.raises(ValueError, match='unit must match'):
        validate_sources(offer,[{'page':1,'text':raw.source.excerpt}])
