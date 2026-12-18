"""Fictional price tables. No private supplier data or independent labels."""

from copy import deepcopy
from decimal import Decimal

import pytest
from saqr.agents.commercial_analysis import analyse_offer
from saqr.domain.validity import quotation_validity
from saqr.language.extraction.commercial import extract_table_offer, validate_sources


def page(n, *lines):
    rows = []
    for i, line in enumerate(lines):
        cells = [{'x': x, 'text': v} for x, v in ([(10, line)] if isinstance(line, str) else line)]
        rows.append({'cells': cells, 'text': ' | '.join(c['text'] for c in cells), 'y': 900 - i * 10})
    return {'page': n, 'rows': rows, 'text': '\n'.join(r['text'] for r in rows)}


def schedule(n, *lines):
    return page(
        n,
        [(600, 'Unit'), (700, 'Total')],
        'Item Description Qty Unit',
        [(600, 'Price (GBP)'), (700, 'Price (GBP)')],
        *lines,
    )


def read(pages):
    offer = extract_table_offer(pages)
    validate_sources(offer, pages)
    return offer, analyse_offer(offer, source_context={}, review_pages=pages)


def test_package_preserves_one_price_and_verifies_stated_tax():
    p = page(
        1,
        [(10, 'No'), (500, 'Unit Price'), (600, 'Total Amount')],
        [(200, 'Description'), (400, 'Qty')],
        [(500, '(USD)'), (600, '(USD)')],
        [(120, 'A bench kit')],
        [(120, 'Spare parts and service')],
        [(10, '01'), (400, '1'), (500, '20.00'), (600, '20.00')],
        [(120, '12 months onsite service')],
        [(500, 'Total Price in USD'), (600, '20.00')],
        [(500, 'VAT 10%'), (600, '2.00')],
        [(500, 'Grand Total in USD'), (600, '22.00')],
        'Delivery: 2-3 weeks',
        'Payment terms: 14 days',
    )
    offer, a = read([p])
    (line,) = offer.lines
    assert line.description == 'A bench kit' and 'Spare parts' in line.source.excerpt
    assert 'onsite service' in line.source.excerpt and not line.unit
    review = a['table_review']
    assert review['tax_check']['agrees'] and review['candidates'] == review['matched'] == 1
    assert set(review['terms']) >= {'Delivery', 'Payment', 'Support'}
    assert offer.currency == 'USD' and offer.quoted_subtotal == '20.00' and a['conditional_total'] == '22.00'
    p['rows'][-4]['text'] = 'VAT 10% | 3.00'
    p['text'] = p['text'].replace('10% | 2.00', '10% | 3.00')
    p['rows'][-4]['cells'][1]['text'] = '3.00'
    _, a = read([p])
    assert not a['table_review']['tax_check']['agrees'] and a['conditional_total'] is None


def test_repeated_sections_do_not_create_a_payable_or_a_second_stock_charge():
    pages = [
        schedule(1, 'Section 1: Lab', '1.2 Mounting 2 LOT GBP 5 GBP 10', '2 PC 1 EA 18 GBP 18'),
        schedule(2, 'Section 1: Lab', '1 Mounts 2 LOT GBP 4 GBP 8', '2 PC 1 EA GBP 18 GBP 18', 'TOTAL | 26'),
        schedule(3, '1 Freight 1 LOT GBP 2 GBP 2', 'TOTAL GBP 2'),
    ]
    offer, a = read(pages)
    r = a['table_review']
    assert len(offer.lines) == r['candidates'] == r['matched'] == 5
    assert r['scenario'] == {'groups': [2, 3], 'amount': '28.00'}
    assert r['overlaps'][0]['difference'] == '2.00'
    assert [g['amount'] for g in r['schedules']] == ['28.00', '26.00', '2.00']
    assert a['commercial_action'] == 'HOLD' and a['category_totals'] == {}
    assert a['known_subtotal'] is a['before_tax'] is a['conditional_total'] is None
    wrong = deepcopy(pages)
    wrong[1] = schedule(2, 'Section 1: Lab', '1 Mounts 2 LOT GBP 4 GBP 8', 'TOTAL | 9')
    assert 'scenario' not in read(wrong)[1]['table_review']
    offer.lines[0].quantity = '20'
    with pytest.raises(ValueError):
        validate_sources(offer, pages)


def test_disjoint_sections_still_add_and_bad_candidates_are_not_repaired():
    p = schedule(
        1, 'Section 1: Paint', '1 Blue 3 EA GBP 10 GBP 30', 'Section 2: Wire', '2 Wire 2 EA GBP 2 GBP 4'
    )
    _, a = read([p])
    assert Decimal(a['known_subtotal']) == 34 and not a['table_review'].get('overlaps')
    malformed = schedule(2, '4.3 Pump 2 EA 90 180', '5.1 Pipe 3 EA GBP 5 GBP 15')
    o, a = read([malformed])
    assert len(o.lines) == 1 and a['table_review']['candidates'] == 2
    assert a['known_subtotal'] is None and a['commercial_action'] == 'HOLD'


def test_exact_inventory_and_quantity_conflicts_stay_visible():
    inventory = page(1, 'Equipment inventory', 'Item Qty', '1 Ceiling fan N/A 3', '2 Valve N/A 8')
    fees = schedule(
        2, 'Equipment inventory', '1 Ceiling fan N/A 5 EA GBP 4 GBP 20', '2 Other N/A 4 EA GBP 2 GBP 8'
    )
    _, a = read([inventory, fees])
    check = a['table_review']['inventory']
    assert check['checked'] == 1 and check['conflicts'][0]['listed'] == '3'
    assert check['conflicts'][0]['priced'] == '5' and a['before_tax'] is None


def test_certificate_is_retained_separately_from_offer_validity():
    docs = [
        schedule(1, '1 Box 2 EA GBP 4 GBP 8'),
        page(2, 'Certificate No.: | 451', 'Issue Date: | 01.02.2020', 'Valid Until: | 01.02.2021'),
    ]
    _, a = read(docs)
    assert a['validity']['status'] == 'unspecified'
    assert a['table_review']['terms']['Certificate expiry'][0]['page'] == 2
    assert 'Quote validity' not in a['table_review']['terms']
    docs.append(page(3, 'Quotation valid until 2020-01-02 UTC'))
    assert read(docs)[1]['validity']['status'] == 'expired'
    assert (
        quotation_validity(
            {'commercial': {'conditions': [{'kind': 'other', 'text': 'Valid until 2020-03-01 UTC'}]}}
        )['status']
        == 'expired'
    )


def test_unsectioned_duplicates_and_conflicting_room_markers_require_review():
    one = schedule(1, '1 Device 1 EA GBP 200 GBP 200')
    two = schedule(2, '1 Device 1 EA GBP 200 GBP 200')
    _, a = read([one, two])
    assert a['table_review']['overlaps'][0]['identical'] == 1
    assert a['before_tax'] is None and 'scenario' not in a['table_review']
    _, b = read([schedule(1, 'Section 1: 6-person meeting', '1 4-pax speaker 1 EA GBP 50 GBP 50')])
    assert b['table_review']['allocations'][0]['zone'] == '4'
    assert b['known_subtotal'] is None


def test_currency_needs_a_label_and_cannot_override_a_conflicting_price():
    p = page(
        1,
        [(10, 'No'), (500, 'Unit Price'), (600, 'Total Amount')],
        [(200, 'Description'), (400, 'Qty')],
        [(500, '(CAD)'), (600, '(CAD)')],
        [(10, '1'), (200, 'Parts'), (400, '2'), (500, '14'), (600, '28')],
    )
    offer, _ = read([p])
    assert offer.currency == 'CAD' and offer.currency_source.excerpt == '(CAD) | (CAD)'
    with pytest.raises(ValueError, match='currencies conflict'):
        validate_sources(offer, [p, page(2, 'Shipping USD 2')])
