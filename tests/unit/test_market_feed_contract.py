from copy import deepcopy
import csv
import io
import json

import pytest

from saqr.integrations.search.market_feed import parse_feed, MAX_FEED_BYTES
from saqr.contracts.supplier_index import SourceProfile


from conftest import market_feed_record as record


def test_json_price_number_token_and_selected_original_survive_without_binary_float():
    raw = json.dumps([record()]).replace('"0.10000000000000001"','0.10000000000000001')
    result = parse_feed(raw, {'format':'json'})
    selected, = result['records']
    assert selected['record']['unit_price'] == '0.10000000000000001'
    assert '0.10000000000000001' in selected['raw'] and '0.10000000000000001' in selected['text']
    assert parse_feed(selected['raw'], {'format':'json'})['records'][0]['record'] == selected['record']


def test_csv_explicit_aliases_and_complete_multiline_rows_are_inspected():
    row=record();row['specifications']=json.dumps(row['specifications']);row['source_note']='First line\nSecond line'
    row['provider_sku']=row.pop('product_identity')
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=list(row));writer.writeheader();writer.writerow(row)
    result=parse_feed('\ufeff'+stream.getvalue(), {'format':'csv','fields':{'product_identity':'provider_sku'}})
    selected,=result['records']
    assert selected['record']['product_identity']=='CAT-001'
    assert selected['record']['source_note']=='First line\nSecond line'
    assert 'Second line' in selected['text']
    assert parse_feed(selected['raw'], {'format':'csv','fields':{'product_identity':'provider_sku'}})['records'][0]['record']==selected['record']


@pytest.mark.parametrize('bad',[
    lambda r:[r,r], lambda r:[{**r,'unknown_provider_field':'ignored?'}],
    lambda r:[{k:v for k,v in r.items() if k!='source_date'}],
    lambda r:[{**r,'currency':'XXX'}],lambda r:[{**r,'valid_until':'2099-12-31T23:59:59'}],
])
def test_malformed_unknown_missing_or_duplicate_records_never_become_a_partial_success(bad):
    with pytest.raises(ValueError):parse_feed(json.dumps(bad(record())), {'format':'json'})


def test_duplicate_json_keys_nonfinite_and_oversized_input_are_rejected():
    raw=json.dumps([record()]).replace('"currency": "AED"','"currency":"USD","currency":"AED"')
    with pytest.raises(ValueError,match='Duplicate JSON'):parse_feed(raw,{'format':'json'})
    with pytest.raises(ValueError):parse_feed(json.dumps([record()]).replace('"0.10000000000000001"','NaN'),{'format':'json'})
    with pytest.raises(ValueError,match='bound'):parse_feed(' '*MAX_FEED_BYTES+'[]',{'format':'json'})


def test_unknown_dates_and_amounts_remain_unknown_and_are_not_capture_dates_or_zero():
    row=record();row.update(source_date=None,valid_until=None,quantity=None,currency=None,unit_price=None,price_excerpt=None)
    result=parse_feed(json.dumps([row]),{'format':'json'})['records'][0]['record']
    for key in ['source_date','valid_until','quantity','currency','unit_price']:assert result[key] is None


def test_source_profile_default_bytes_and_feed_endpoint_scope_are_explicit():
    base=dict(id='test-feed',label='Test feed',kind='supplier_site',seed_urls=['https://prices.example.com/catalogue'],
        allowed_hosts=['prices.example.com'],permission='permitted',permission_basis='Fictional offline test contract')
    original=SourceProfile.model_validate(base).model_dump()
    assert 'market_feed' not in original
    feed=SourceProfile.model_validate({**base,'market_feed':{'format':'json'}})
    assert feed.market_feed.format=='json'
    with pytest.raises(ValueError):SourceProfile.model_validate({**base,'market_feed':{'format':'json'},'catalogue_paths':['/products/']})


def test_reviewed_flat_provider_specification_and_condition_columns_are_not_guessed_or_dropped():
    row=record();row.pop('specifications');row['Material']='steel';row['Warranty']='24 months'
    result=parse_feed(json.dumps([row]),{'format':'json','specification_fields':{'material':'Material'},
        'condition_fields':{'warranty':'Warranty'}})['records'][0]
    assert result['record']['specifications']=={'material':'steel'}
    assert result['record']['additional_terms']=={'warranty':'24 months'}
    assert '/Warranty: 24 months' in result['text']
    with pytest.raises(ValueError,match='missing'):
        parse_feed(json.dumps([{key:value for key,value in row.items() if key!='Material'}]),{'format':'json','specification_fields':{'material':'Other'},'condition_fields':{'warranty':'Warranty'}})


def test_explicit_unknown_additional_conditions_and_source_dates_stay_unknown():
    result=parse_feed(json.dumps([record(additional_terms=None,source_date=None,valid_until=None)]),{'format':'json'})
    assert result['records'][0]['record']['additional_terms'] is None
    with pytest.raises(ValueError,match='timestamp'):
        parse_feed(json.dumps([record(valid_until='1796251552')]),{'format':'json'})
    with pytest.raises(ValueError,match='control character'):
        parse_feed(json.dumps([record(source_note='Not\x00readable')]),{'format':'json'})
