"""Derived distinct-source counts keep original decimal strings and ledger rows."""
from copy import deepcopy

from test_pricing_history import seed, save
from test_pricing_intelligence import add_price


def test_same_native_fact_with_equivalent_decimal_spelling_counts_once(client):
    repo,cid,base,_,price,query,_=seed(client)
    first=save(client,base,price)
    second=save(client,base,{**price,'request_key':'same-fact-other-spelling','unit_price':price['unit_price']+'0'})
    before=deepcopy(repo.database.fetch_all('SELECT * FROM price_observations WHERE case_id=?',(cid,)))
    result=client.post(base+'/pricing/analysis',json=query)
    assert result.status_code==200,result.text
    data=result.json()
    assert data['eligible_records']==2 and data['distinct_native_observations']==1
    assert len(data['observations'])==1
    assert data['observations'][0]['unit_price'] in {first['record']['unit_price'],second['record']['unit_price']}
    assert data['observations'][0]['evidence_id']==first['record']['source']['evidence_id']
    assert repo.database.fetch_all('SELECT * FROM price_observations WHERE case_id=?',(cid,))==before
    assert data['financial_use_authorized'] is False
    assert repo.database.fetch_all('SELECT * FROM outbox')==[]


def test_equal_numeric_prices_from_different_native_sources_remain_distinct(client):
    repo,cid,base,_,price,query,_=seed(client)
    first=save(client,base,price)
    second=add_price(client,repo,cid,base,price,date=price['source_date'],amount=price['unit_price']+'0',key='different-original')
    result=client.post(base+'/pricing/analysis',json=query)
    assert result.status_code==200,result.text
    data=result.json()
    assert data['eligible_records']==data['distinct_native_observations']==2
    assert {row['evidence_id'] for row in data['observations']}=={
        first['record']['source']['evidence_id'],second['record']['source']['evidence_id']}
    assert data['negotiation_opportunities']==[] and data['financial_use_authorized'] is False
