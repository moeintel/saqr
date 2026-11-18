"""A catalogue offer amount is not evidence of a per-piece price."""
import json

from saqr.integrations.search.supplier_preview import supplier_facts


def product_page():
    offer = {'@type': 'Product', 'name': 'Coffee Mugs', 'offers': {
        '@type': 'Offer', 'priceCurrency': 'AED', 'price': 200.0,
    }}
    return ('<h1>Coffee Mugs</h1><select><option>10 Pcs</option></select>'
            '<script type="application/ld+json">' + json.dumps(offer) + '</script>')


def test_product_offer_preserves_amount_without_inventing_a_unit_basis():
    facts = supplier_facts(product_page(), 'Coffee Mugs\nPlain White / 10 Pcs\nAED 200.00')
    assert facts['price'] == 'AED 200.0 (listed offer)'
    assert '/ piece' not in facts['price']


def test_explicit_published_unit_price_takes_precedence_over_a_pack_offer():
    facts = supplier_facts(product_page(), 'AED 20 per piece')
    assert facts['price'] == 'AED 20 / piece'
