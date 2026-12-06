"""A currency token in unrelated text is not a monetary declaration."""
import pytest

from saqr.language.extraction.commercial import extract_table_offer, validate_sources
from unit.test_explicit_price_columns import pages


def price_pages(extra):
    return pages([[(10, 'Qty'), (120, 'Description'), (450, 'Price')],
                  [(10, '1'), (120, 'An authored source item'), (450, '£100.00')]]) + [
        {'page': 2, 'text': extra, 'rows': []}]


@pytest.mark.parametrize('footer', ['Footer aed ix', 'Product reference SAR follows',
                                  'USD is printed in a catalogue note'])
def test_unrelated_code_or_noisy_footer_does_not_assign_currency(footer):
    source = price_pages(footer)
    offer = extract_table_offer(source)
    assert offer.currency is None and offer.currency_source is None
    assert offer.lines[0].quoted_total == '100.00'
    validate_sources(offer, source)


@pytest.mark.parametrize('declaration', ['Currency: GBP', 'Currency | GBP', 'Price GBP 100.00'])
def test_an_explicit_source_currency_remains_supported(declaration):
    source = price_pages(declaration)
    offer = extract_table_offer(source)
    assert offer.currency == 'GBP' and offer.currency_source.excerpt == declaration
    validate_sources(offer, source)


def test_two_explicit_currencies_are_not_silently_merged_into_one_offer():
    source = price_pages('Price GBP 100.00; alternative USD 125.00')
    offer = extract_table_offer(source)
    with pytest.raises(ValueError, match='currencies conflict'):
        validate_sources(offer, source)
