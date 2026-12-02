from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json

import pytest

from test_pricing_history import seed, TERMS
from conftest import market_feed_record as record
from saqr.storage.supplier_index import SupplierIndex
from saqr.workflows.supplier_collection import SupplierCollection


class FeedReader:
    def __init__(self, raw):self.raw=raw;self.calls=[]
    def execute(self, kind, *, url, **kwargs):
        self.calls.append(kind)
        text='User-agent: *\nAllow: /\n' if kind=='robots' else self.raw
        assert kind in {'robots','market_feed'},kind
        return {'response_bytes':len(text.encode()),'sources':[{'url':url,'title':'Fictional price feed',
            'text':text,'original_text':text}],'links':[]}


def collect_feed(client, *, rows=None):
    repo,cid,base,product,price,query,_=seed(client)
    case=repo.require_case(cid);index=SupplierIndex(repo.database)
    actor=client.app.state.access.ensure_development_principal().id
    supplier=repo.require_supplier(cid,price['supplier_id'])
    first=record();first['supplier_name']=supplier['name']
    rows=[first] if rows is None else rows
    profile=dict(id='test-price-feed',version=1,label='Fictional prices',kind='supplier_site',family='supplier',
        permission='permitted',permission_basis='Fictional source; injected offline reader only',
        category=case['category'],area=case['jurisdiction'],language=case['language'],fixture=True,
        seed_urls=['https://prices.example.com/catalogue'],allowed_hosts=['prices.example.com'],terms=['Widget'],market_feed={'format':'json'})
    # Native draft/validation/activation in this isolated fictional workspace.
    # Live collection remains off; only the injected fixture reader can run.
    from saqr.controls.settings import SettingsService
    from saqr.contracts.schemas import OperatingConfigInput
    scope=dict(category=case['category'],jurisdiction=case['jurisdiction'],primary_language=case['language'])
    settings=SettingsService(repo.database,scope)
    config=OperatingConfigInput(operating_scope=scope,integrations={'supplier_index':{
        'category':case['category'],'area':case['jurisdiction'],'language':case['language'],'sources':[profile]}})
    draft=settings.create_draft(actor,config,'Offline fictional feed integration scope')
    checked=settings.validate(draft['id'],actor)
    assert checked['validation']['valid'],checked
    settings.activate(draft['id'],actor)
    reader=FeedReader(json.dumps(rows))
    collection=SupplierCollection(repo.database,reader=reader)
    job=collection.start(dict(source_id=profile['id'],expected_config_id=index.configuration()[0],request_key='collect-feed',
        max_depth=0,max_domains=1,max_pages_per_domain=1,max_requests=3,max_bytes=1048576,seconds=60,fixture=True),actor=actor)
    for _ in range(5):
        job=collection.step(job['id'])
        if job['status'] not in {'queued','running'}:break
    assert job['status']=='completed',job
    item=repo.database.fetch_one('SELECT id,content_hash FROM index_documents WHERE source_id=? AND current=1',(profile['id'],))
    assert item and reader.calls==['robots','market_feed']
    return repo,cid,base,product,price,query,item,profile


def attach(client, base, price, item, *, key='review-feed'):
    result=client.post(base+'/pricing/feed-records',json=dict(request_key=key,index_document_id=item['id'],
        expected_content_hash=item['content_hash'],record_id='catalogue-1',supplier_id=price['supplier_id'],
        reviewed_until=(datetime.now(UTC)+timedelta(hours=1)).isoformat(),complete_source_reviewed=True))
    assert result.status_code==201,result.text
    return result


def test_complete_finite_feed_to_native_review_to_exact_benchmark_and_analysis(client):
    repo,cid,base,product,price,query,item,profile=collect_feed(client)
    before={t:repo.database.fetch_one(f'SELECT count(*) AS n FROM {t}')['n'] for t in ['model_calls','outbox','quotations']}
    inventory=client.get(base+'/pricing/feeds');assert inventory.status_code==200,inventory.text
    assert inventory.json()['feeds'][0]['record_count']==1
    preview=client.get(base+'/pricing/feeds/'+item['id']);assert preview.status_code==200,preview.text
    assert preview.json()['records'][0]['record']['unit_price']=='0.10000000000000001'
    response=attach(client,base,price,item);source=response.json()['source']
    assert response.json()['financial_use_authorized'] is False
    body=deepcopy(price);body.update(request_key='record-external-benchmark',stage='benchmark',
        stage_excerpt='/record_type: catalogue_price',source={**price['source'],'evidence_id':source['evidence_id'],
        'source_digest':source['source_digest'],'excerpt':source['text'],'reviewed_until':response.json()['reviewed_until']})
    saved=client.post(base+'/pricing/observations',json=body);assert saved.status_code==201,saved.text
    analysis=client.post(base+'/pricing/analysis',json={**query,'stage':'benchmark'})
    assert analysis.status_code==200,analysis.text
    assert analysis.json()['distinct_native_observations']==1 and analysis.json()['financial_use_authorized'] is False
    assert before=={t:repo.database.fetch_one(f'SELECT count(*) AS n FROM {t}')['n'] for t in before}
    link=repo.database.fetch_one('SELECT * FROM market_feed_sources')
    assert link['index_document_id']==item['id'] and link['evidence_id']==source['evidence_id']


def test_changed_hash_supplier_or_missing_explicit_review_is_rejected(client):
    repo,cid,base,product,price,query,item,profile=collect_feed(client)
    body=dict(request_key='review-feed',index_document_id=item['id'],expected_content_hash='0'*64,
        record_id='catalogue-1',supplier_id=price['supplier_id'],reviewed_until=(datetime.now(UTC)+timedelta(hours=1)).isoformat(),complete_source_reviewed=True)
    assert client.post(base+'/pricing/feed-records',json=body).status_code==409
    assert client.post(base+'/pricing/feed-records',json={**body,'complete_source_reviewed':False}).status_code==422
    assert not repo.database.fetch_all('SELECT * FROM market_feed_sources')


def test_profile_withdrawal_fences_native_feed_source_and_preview(client):
    repo,cid,base,product,price,query,item,profile=collect_feed(client)
    source=attach(client,base,price,item).json()['source']
    profile.update(version=2,permission='withdrawn')
    SupplierIndex(repo.database).save_profile(profile,actor=client.app.state.access.ensure_development_principal().id)
    preview=client.get(base+'/pricing/feeds/'+item['id'])
    assert preview.status_code==409 and 'records' not in preview.json()
    withheld=client.get(base+'/pricing/sources/'+source['evidence_id'])
    assert withheld.status_code==409 and 'text' not in withheld.json()
    assert client.get(base+'/pricing/feeds').json()['feeds']==[]


def test_full_feed_with_separate_currencies_retains_a_complete_selected_source_chain(client):
    from test_integrity_remediation import sourcing_case
    # The helper's first supplier is fixed by the authored sourcing-case fixture.
    a=record(supplier_name='Authored supplier')
    b=record(record_id='catalogue-2',supplier_name='Authored supplier',currency='USD',
             unit_price='12',price_excerpt='Price USD 12 per units.')
    repo,cid,base,product,price,query,item,profile=collect_feed(client,rows=[a,b])
    preview=client.get(base+'/pricing/feeds/'+item['id']).json()
    assert len(preview['records'])==2 and 'USD' in preview['text'] and 'AED' in preview['text']
    result=attach(client,base,price,item).json()
    assert 'USD' not in result['source']['text']
    link=repo.database.fetch_one('SELECT * FROM market_feed_sources WHERE evidence_id=?',(result['evidence_id'],))
    assert link['index_document_id']==item['id']
    assert json.loads(repo.database.fetch_one('SELECT document_json FROM index_documents WHERE id=?',(item['id'],))['document_json'])['discovery']['market_feed']['record_count']==2


def test_uncompleted_collection_never_supplies_a_current_feed_review(client):
    repo,cid,base,product,price,query,item,profile=collect_feed(client)
    repo.database.execute("UPDATE index_jobs SET status='partial'")
    response=client.get(base+'/pricing/feeds/'+item['id'])
    assert response.status_code==409 and 'records' not in response.json()


def test_native_case_access_is_required_before_feed_body_and_repeated_retention_is_idempotent(client):
    repo,cid,base,product,price,query,item,profile=collect_feed(client)
    body=dict(request_key='same-review',index_document_id=item['id'],expected_content_hash=item['content_hash'],
        record_id='catalogue-1',supplier_id=price['supplier_id'],reviewed_until=(datetime.now(UTC)+timedelta(hours=1)).isoformat(),complete_source_reviewed=True)
    first=client.post(base+'/pricing/feed-records',json=body)
    assert first.status_code==201,first.text
    assert client.post(base+'/pricing/feed-records',json=body).json()['document_id']==first.json()['document_id']
    assert repo.database.fetch_one('SELECT count(*) AS n FROM market_feed_sources')['n']==1
    actor=client.app.state.access.ensure_development_principal().id
    client.app.state.access.revoke_case(actor,cid)
    assert client.get(base+'/pricing/feeds/'+item['id']).status_code==403
    assert client.post(base+'/pricing/feed-records',json=body).status_code==403


def test_structured_per_unit_columns_keep_all_conditions_without_an_invented_price_phrase(client):
    row=record(supplier_name='Authored supplier',price_excerpt=None,additional_terms={'warranty':'24 months'},source_note='First line\nSecond line')
    repo,cid,base,product,price,query,item,profile=collect_feed(client,rows=[row])
    retained=attach(client,base,price,item).json();source=retained['source']
    assert source['market_feed']['record']['additional_terms']=={'warranty':'24 months'}
    body=deepcopy(price);body.update(request_key='record-structured-benchmark',stage='benchmark',
        stage_excerpt=retained['stage_excerpt'],price_excerpt=source['text'],
        source={**price['source'],'evidence_id':source['evidence_id'],'source_digest':source['source_digest'],
                'excerpt':source['text'],'reviewed_until':retained['reviewed_until']})
    omitted=client.post(base+'/pricing/observations',json=body)
    assert omitted.status_code==409 and 'every condition' in omitted.text
    body['terms'].update(warranty='24 months',source_note='First line\nSecond line')
    response=client.post(base+'/pricing/observations',json=body)
    assert response.status_code==201,response.text
    assert response.json()['record']['unit_price']=='0.10000000000000001'
    incomplete=client.post(base+'/pricing/analysis',json={**query,'stage':'benchmark'})
    assert incomplete.status_code==200 and incomplete.json()['eligible_records']==0
    complete=client.post(base+'/pricing/analysis',json={**query,'stage':'benchmark','terms':body['terms']})
    assert complete.status_code==200 and complete.json()['eligible_records']==1,complete.text
    altered=client.post(base+'/pricing/observations',json={**body,'request_key':'changed-price','unit_price':'10'})
    assert altered.status_code==409


def test_cached_feed_review_still_rechecks_mutated_provenance(client):
    from saqr.storage.market_feeds import MarketFeeds
    repo,cid,base,product,price,query,item,profile=collect_feed(client)
    actor=client.app.state.access.ensure_development_principal().id
    service=MarketFeeds(repo,actor,client.app.state.documents)
    service.preview(cid,item['id'])
    document=json.loads(repo.database.fetch_one('SELECT document_json FROM index_documents WHERE id=?',(item['id'],))['document_json'])
    document['discovery']['market_feed']['record_count']=1000
    repo.database.execute('UPDATE index_documents SET document_json=? WHERE id=?',(json.dumps(document),item['id']))
    with pytest.raises(ValueError,match='disagree'):service.preview(cid,item['id'])
