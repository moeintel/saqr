from copy import deepcopy

from saqr.agents.pricing_intelligence import analyse_history


QUERY = dict(product_id='product', product_version=1, stage='quoted', quantity='10',
             unit='units', currency='AED', terms={'payment':'invoice'}, max_age_days=365)


def point(ident, supplier, day, price, evidence=None):
    return {'id':ident, 'case_id':'case', 'record':{'supplier_id':supplier,
        'source_date':day, 'unit_price':price, 'stage':'quoted',
        'source':{'evidence_id':evidence or 'evidence-'+ident, 'source_digest':'a'*64}}}


def test_exact_supplier_series_and_source_linked_conditional_price_gap():
    result = analyse_history([point('a','supplier-a','2026-11-01','0.10000000000000001'),
        point('b','supplier-a','2026-11-20','0.20000000000000002'),
        point('c','supplier-b','2026-11-20','0.10000000000000001')], QUERY)
    a, b = result['trends']
    assert a['status'] == 'increased' and a['unit_price_change'] == '0.10000000000000001'
    assert a['change_percent'] == '100'
    assert b['status'] == 'one_source_date' and b['unit_price_change'] is None
    opportunity, = result['negotiation_opportunities']
    assert opportunity['quantity_price_gap'] == '1.00000000000000010'
    assert opportunity['observation_ids'] == ['b'] and opportunity['reference_observation_ids'] == ['c']
    assert 'no current offer' in opportunity['outcome']


def test_repeated_record_is_not_independent_support_and_date_ambiguity_is_visible():
    row = point('a','supplier','2026-11-01','10', evidence='same-native-source')
    repeat = deepcopy(row); repeat['id'] = 'duplicate-record'
    result = analyse_history([row, repeat, point('b','supplier','2026-11-20','12'),
        point('c','supplier','2026-11-20','14')], QUERY)
    assert result['eligible_records'] == 4 and result['distinct_native_observations'] == 3
    trend, = result['trends']
    assert trend['status'] == 'ambiguous_endpoint_prices' and trend['unit_price_change'] is None
    assert not result['negotiation_opportunities']


def test_zero_baseline_never_becomes_a_percentage_or_an_infinite_gain():
    result = analyse_history([point('a','supplier','2026-11-01','0'),
        point('b','supplier','2026-11-20','12')], QUERY)
    trend, = result['trends']
    assert trend['status'] == 'increased' and trend['change_percent'] is None


def test_full_series_is_not_reduced_to_a_search_page():
    rows = [point(str(i),'supplier','2026-11-01', '10') for i in range(150)]
    result = analyse_history(rows, QUERY)
    assert result['distinct_native_observations'] == 150
    assert len(result['trends'][0]['dates'][0]['observation_ids']) == 150
