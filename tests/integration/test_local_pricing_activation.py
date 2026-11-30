"""Actual local-policy composition, using only synthetic temporary native data."""
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from conftest import create_case
from test_goal_first_intake import create, enable
from test_pricing_history import TEXT, TERMS
from saqr.api.local_workspace import LocalBuyerPolicy
from saqr.controls.local_workspace import buyer_write


def local(client):
    enable(client)
    case = create(client)['id']
    client.app.state.local_workspace_policy = LocalBuyerPolicy(client.app.state.database,
        operator_token='synthetic-operator-only', fixture_case=case, review_message='message_fixture')
    return case


def test_local_buyer_can_record_reviewed_identity_price_reuse_and_revision(client, monkeypatch):
    fixed = datetime(2026,11,30,12,tzinfo=UTC)
    monkeypatch.setattr('saqr.storage.pricing.clock',lambda:fixed)
    monkeypatch.setattr('saqr.domain.validity.clock',lambda:fixed)
    case = local(client)
    base = '/api/cases/' + case
    headers = {'Origin':'http://127.0.0.1:4310','X-Saqr-Money-Contract':'decimal-v1'}
    with TestClient(client.app,base_url='http://127.0.0.1:4310') as browser:
        response = browser.post(base+'/suppliers',json={'name':'Fictional pricing supplier'},headers=headers)
        assert response.status_code==201,response.text
        supplier = response.json()['id']
        response = browser.post(base+'/documents',params={'agent':'comparison','supplier_id':supplier},
            files={'file':('fictional-pricing.txt',TEXT.encode(),'text/plain')},headers=headers)
        assert response.status_code==201,response.text
        document = response.json()['id']
        state = browser.get(base+'/working-brief').json()
        response = browser.post(base+'/working-brief/inputs/finalize',headers=headers,json={
            'request_key':'pricing-settle','expected_draft_version':state['draft_version'],
            'expected_input_version':state['input_version'],'document_ids':[document]})
        assert response.status_code==200,response.text
        response = browser.post(base+'/evidence',headers=headers,json=dict(supplier_id=supplier,
            document_id=document,claim_key='pricing_history',claim_type='sourcing_claim',value='Fictional source',
            evidence_status='supported',source_label='Fictional pricing evidence',passage=TEXT,
            confidentiality='reusable',valid_until='2099-12-31T23:59:59+00:00'))
        assert response.status_code==201,response.text
        evidence = response.json()['id']
        source = browser.get(base+'/pricing/sources/'+evidence)
        assert source.status_code==200,source.text
        review = dict(evidence_id=evidence,source_digest=source.json()['source_digest'],excerpt=TEXT,
            reviewed_until='2099-12-31T23:59:59+00:00',complete_source_reviewed=True)
        product = dict(request_key='local-product',expected_version=0,kind='product',identity='CAT-001',
            name='Widget',unit='units',specifications={'material':'steel'},source=review)
        response = browser.post(base+'/pricing/products',json=product,headers=headers)
        assert response.status_code==201,response.text
        ident = response.json()['id']
        price = dict(request_key='local-price',product_id=ident,product_version=1,stage='quoted',
            supplier_id=supplier,source_date='2026-11-01',quantity='10',unit='units',currency='AED',
            unit_price='0.10000000000000001',terms=TERMS,
            stage_excerpt='Stage: quoted supplier quotation, not an executed purchase.',
            price_excerpt='Price AED 0.10000000000000001 per units.',source=review)
        response = browser.post(base+'/pricing/observations',json=price,headers=headers)
        assert response.status_code==201,response.text
        query = {key:price[key] for key in ('product_id','product_version','stage','quantity','unit','currency','terms')}
        response = browser.post(base+'/pricing/reuse',json={**query,'max_age_days':365},headers=headers)
        assert response.status_code==200,response.text
        assert response.json()['returned']==1 and not response.json()['financial_use_authorized']
        response = browser.post(base+'/pricing/products/'+ident+'/revisions',headers=headers,
            json={**product,'request_key':'local-revision','expected_version':1})
        assert response.status_code==201,response.text
        assert response.json()['version']==2
        assert browser.get(base+'/pricing').json()['observations'][0]['source_status']=='recheck_required'
    assert not client.app.state.database.fetch_all('SELECT * FROM model_calls')
    assert not client.app.state.database.fetch_all('SELECT * FROM outbox')


@pytest.mark.parametrize('suffix',['evidence','pricing/products','pricing/observations','pricing/reuse',
    'pricing/products/product_0123456789abcdef/revisions'])
def test_local_pricing_routes_never_grant_foreign_case_authority(client,suffix):
    own = local(client)
    foreign = create_case(client.app.state.repository)
    assert buyer_write(client.app.state.database,'POST',f'/api/cases/{own}/{suffix}')
    assert not buyer_write(client.app.state.database,'POST',f'/api/cases/{foreign}/{suffix}')


@pytest.mark.parametrize('suffix',['pricing/products/fake/revisions','pricing/products/product_0123456789abcdef/delete',
    'pricing/activate','messages','agents/research/collection-jobs'])
def test_local_pricing_does_not_open_other_actions(client,suffix):
    own = local(client)
    assert not buyer_write(client.app.state.database,'POST',f'/api/cases/{own}/{suffix}')
