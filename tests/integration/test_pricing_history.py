"""Offline native product → price-stage → scoped history/reuse journeys."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
import sqlite3

import pytest

from test_commercial_source_journeys import financial_pair, retained_document
from conftest import create_case
from saqr.controls.access import AccessService
from saqr.controls.operations import acting_as
from saqr.storage.pricing import PricingHistory


TEXT = '''CAT-001 Widget steel units
Stage: quoted supplier quotation, not an executed purchase.
Source date 2026-11-01
Quantity 10
Price AED 0.10000000000000001 per units.
Tax included
Delivery included
Payment invoice
Scope domestic
Timing 30 days'''
TERMS = dict(tax_basis='Tax included', delivery='Delivery included', payment='Payment invoice',
             scope='Scope domestic', timing='Timing 30 days')


@pytest.fixture(autouse=True)
def dated_fixture_clock(monkeypatch):
    """Fixture age and validity must not drift with the machine's future date."""
    fixed = datetime(2026,11,30,12,tzinfo=UTC)
    monkeypatch.setattr('saqr.storage.pricing.clock',lambda:fixed)
    monkeypatch.setattr('saqr.domain.validity.clock',lambda:fixed)


def seed(client, *, text=TEXT, confidentiality='reusable', kind='product'):
    repo, cid, base, sids = financial_pair(client)
    sid = sids[0]
    doc = retained_document(client, base, sid, text)
    eid = repo.add_evidence(cid, dict(supplier_id=sid, document_id=doc, claim_key='history',
        claim_type='commercial_terms', value={}, evidence_status='supported', source_label='Fictional history',
        passage=text, confidentiality=confidentiality, valid_until='2099-12-31T23:59:59+00:00'))
    source = client.get(base + '/pricing/sources/' + eid)
    assert source.status_code == 200, source.text
    review = dict(evidence_id=eid, source_digest=source.json()['source_digest'], excerpt=text,
                  reviewed_until='2099-12-31T23:59:59+00:00', complete_source_reviewed=True)
    product = dict(request_key='new-product', expected_version=0, kind=kind, identity='CAT-001',
                   name='Widget', unit='units', specifications={'material':'steel'}, source=review)
    created = client.post(base + '/pricing/products', json=product)
    assert created.status_code == 201, created.text
    pid = created.json()['id']
    price = dict(request_key='new-price', product_id=pid, product_version=1, stage='quoted',
                 supplier_id=sid, source_date='2026-11-01', quantity='10', unit='units', currency='AED',
                 unit_price='0.10000000000000001', terms=deepcopy(TERMS),
                 stage_excerpt='Stage: quoted supplier quotation, not an executed purchase.',
                 price_excerpt='Price AED 0.10000000000000001 per units.', source=review)
    query = dict(product_id=pid, product_version=1, stage='quoted', quantity='10.0', unit='units',
                 currency='AED', terms=deepcopy(TERMS), max_age_days=365, limit=20)
    return repo, cid, base, product, price, query, doc


def save(client, base, price):
    result = client.post(base + '/pricing/observations', json=price)
    assert result.status_code == 201, result.text
    return result.json()


def test_price_round_trip_exact_and_no_action_or_financial_promotion(client):
    repo, cid, base, product, price, query, _ = seed(client)
    row = save(client, base, price)
    assert row['record']['unit_price'] == '0.10000000000000001'
    assert not row['financial_use_authorized']
    assert save(client, base, price)['id'] == row['id']
    reused = client.post(base + '/pricing/reuse', json=query)
    assert reused.status_code == 200, reused.text
    assert reused.json()['candidates'][0]['record']['unit_price'] == price['unit_price']
    assert not reused.json()['financial_use_authorized']
    assert not reused.json()['candidates'][0]['current_claim']
    assert not repo.database.fetch_all('SELECT * FROM outbox')
    assert not repo.database.fetch_all('SELECT * FROM model_calls')
    assert not repo.database.fetch_all('SELECT * FROM decision_packages')
    history = client.get(base + '/pricing').json()
    assert len(history['products']) == len(history['observations']) == 1


@pytest.mark.parametrize('stage', ['benchmark', 'quoted', 'negotiated', 'contracted', 'paid'])
def test_stages_are_distinct_documentary_observations(client, stage):
    text = TEXT.replace('quoted supplier quotation, not an executed purchase.', stage + ' documentary evidence.')
    repo, cid, base, product, price, query, _ = seed(client, text=text)
    price.update(stage=stage, stage_excerpt='Stage: ' + stage + ' documentary evidence.')
    row = save(client, base, price)
    query['stage'] = stage
    assert client.post(base + '/pricing/reuse', json=query).json()['returned'] == 1
    query['stage'] = 'paid' if stage != 'paid' else 'quoted'
    assert client.post(base + '/pricing/reuse', json=query).json()['returned'] == 0
    assert row['stage'] == stage and not row['financial_use_authorized']


@pytest.mark.parametrize('field,value', [
    ('currency','USD'), ('unit','kg'), ('quantity','11'), ('stage','paid'),
    ('terms',{**TERMS, 'scope':'Different scope'}), ('max_age_days',1)])
def test_reuse_never_equates_incompatible_conditions(client, field, value):
    _, _, base, _, price, query, _ = seed(client)
    save(client, base, price)
    query[field] = value
    response = client.post(base + '/pricing/reuse', json=query)
    assert response.status_code in {200,409}, response.text
    if response.status_code == 200:
        assert response.json()['returned'] == 0


@pytest.mark.parametrize('field,value', [('source_date',None), ('quantity',None), ('unit_price',None),
                                       ('terms',{**TERMS,'payment':None})])
def test_unknowns_stay_documentary_and_cannot_match(client, field, value):
    _, _, base, _, price, query, _ = seed(client)
    price[field] = value
    save(client, base, price)
    assert client.post(base + '/pricing/reuse', json=query).json()['returned'] == 0


@pytest.mark.parametrize('change', ['invented amount','float','wrong supplier','wrong unit','invented spec',
                                  'cropped source','changed digest','unknown field','missing terms','false review'])
def test_rejects_bad_price_or_review_without_partial_writes(client, change):
    repo, _, base, _, price, _, _ = seed(client)
    if change == 'invented amount': price['unit_price'] = '0.2'
    if change == 'float': price['unit_price'] = 0.1
    if change == 'wrong supplier': price['supplier_id'] = 'supplier_fake'
    if change == 'wrong unit': price['unit'] = 'kg'
    if change == 'invented spec': price['source']['excerpt'] = TEXT.replace('steel','gold')
    if change == 'cropped source': price['source']['excerpt'] = 'Price AED 0.10000000000000001 per units.'
    if change == 'changed digest': price['source']['source_digest'] = '0' * 64
    if change == 'unknown field': price['financial_use_authorized'] = True
    if change == 'missing terms': price['terms'].pop('timing')
    if change == 'false review': price['source']['complete_source_reviewed'] = False
    response = client.post(base + '/pricing/observations', json=price)
    assert response.status_code in {409,422}, response.text
    assert not repo.database.fetch_all('SELECT * FROM price_observations')


def test_optimistic_product_revision_stales_prices_preserves_originals(client):
    repo, _, base, product, price, query, _ = seed(client)
    first = save(client, base, price)
    pid = price['product_id']
    revision = {**product, 'request_key':'product-v2', 'expected_version':1}
    assert client.post(base+'/pricing/products/'+pid+'/revisions',json=revision).status_code == 201
    assert client.post(base+'/pricing/products/'+pid+'/revisions',json={**revision,'request_key':'stale'}).status_code == 409
    assert client.post(base+'/pricing/reuse',json=query).status_code == 409
    assert client.get(base+'/pricing').json()['observations'][0]['source_status'] == 'recheck_required'
    assert repo.database.fetch_one('SELECT body_json FROM price_observations WHERE id=?',(first['id'],))
    with pytest.raises(sqlite3.IntegrityError, match='append-only'):
        repo.database.execute('DELETE FROM price_observations WHERE id=?',(first['id'],))


def test_price_correction_is_append_only_and_cannot_change_stage(client):
    repo, _, base, _, price, query, _ = seed(client)
    first = save(client, base, price)
    correction = {**price, 'request_key':'correction', 'replaces_id':first['id']}
    second = save(client, base, correction)
    assert first['id'] != second['id']
    rows = client.get(base+'/pricing').json()['observations']
    assert [r['superseded'] for r in rows] == [True,False]
    assert client.post(base+'/pricing/reuse',json=query).json()['returned'] == 1
    assert client.post(base+'/pricing/observations',json={**correction,'request_key':'race'}).status_code == 409
    assert client.post(base+'/pricing/observations',json={**correction,'request_key':'stage','stage':'paid','replaces_id':second['id']}).status_code == 409


@pytest.mark.parametrize('mutation', ['original bytes','pages','status','confidentiality','expiry','unknown validity'])
def test_current_source_mutations_remove_reuse_and_preserve_history(client, mutation):
    repo, cid, base, _, price, query, doc = seed(client)
    save(client, base, price)
    target = create_case(repo)
    AccessService(repo.database).ensure_development_principal()
    repo.database.execute('UPDATE cases SET category=(SELECT category FROM cases WHERE id=?),jurisdiction=(SELECT jurisdiction FROM cases WHERE id=?) WHERE id=?',(cid,cid,target))
    if mutation == 'original bytes':
        from pathlib import Path
        row = repo.database.fetch_one('SELECT * FROM documents WHERE id=?',(doc,))
        Path(row['storage_path']).write_text('Changed original',encoding='utf-8')
    elif mutation == 'pages':
        repo.database.execute('UPDATE documents SET pages_json=? WHERE id=?',(json.dumps([{'page':1,'text':'Wrong'}]),doc))
    else:
        field, value = {'status':('evidence_status','superseded'), 'confidentiality':('confidentiality','case'),
                        'expiry':('valid_until','2000-01-01'), 'unknown validity':('valid_until',None)}[mutation]
        repo.database.execute(f'UPDATE evidence SET {field}=? WHERE id=?',(value,price['source']['evidence_id']))
    response = client.post('/api/cases/'+target+'/pricing/reuse',json=query)
    assert response.status_code in {200,409}, response.text
    if response.status_code == 200: assert response.json()['returned'] == 0
    assert len(repo.database.fetch_all('SELECT * FROM price_observations')) == 1


def test_cross_case_reuse_requires_every_destination_viewer(client):
    repo, cid, base, _, price, query, _ = seed(client)
    save(client, base, price)
    target = create_case(repo)
    repo.database.execute('UPDATE cases SET category=(SELECT category FROM cases WHERE id=?),jurisdiction=(SELECT jurisdiction FROM cases WHERE id=?) WHERE id=?',(cid,cid,target))
    access = AccessService(repo.database)
    owner = access.ensure_development_principal()
    viewer = access.upsert_oidc_principal(issuer='fixture',subject='viewer',display_name='Viewer',email=None)
    access.assign_role(viewer.id,'buyer',assigned_by=owner.id)
    access.grant_case(viewer.id,target,'view',granted_by=owner.id)
    store = PricingHistory(repo, owner.id)
    with acting_as(owner.id):
        with pytest.raises(PermissionError): store.reuse(target,query)
        access.grant_case(viewer.id,cid,'view',granted_by=owner.id)
        assert store.reuse(target,query)['returned'] == 1
        access.remove_role(viewer.id,'buyer')
        assert store.reuse(target,query)['returned'] == 1  # Inactive viewer cannot see target.


def test_late_permission_revocation_stops_comparison(client, monkeypatch):
    repo, cid, base, _, price, query, _ = seed(client)
    save(client, base, price)
    access = AccessService(repo.database)
    owner = access.ensure_development_principal()
    store = PricingHistory(repo, owner.id)
    original = store._review
    calls = 0
    def revoke(*args, **kwargs):
        nonlocal calls
        result = original(*args, **kwargs)
        calls += 1
        if calls == 2:
            repo.database.execute('DELETE FROM case_access WHERE principal_id=? AND case_id=?',(owner.id,cid))
        return result
    monkeypatch.setattr(store,'_review',revoke)
    with acting_as(owner.id), pytest.raises(PermissionError):
        store.reuse(cid,query)


@pytest.mark.parametrize('bad', ['review expiry','source expiry','new viewer','product revision','replacement','original file'])
def test_late_changes_never_publish_stale_candidates(client, monkeypatch, bad):
    repo, cid, base, product, price, query, doc = seed(client)
    first = save(client, base, price)
    access = AccessService(repo.database)
    owner = access.ensure_development_principal()
    store = PricingHistory(repo, owner.id)
    original = store._guard
    def interleave():
        if bad in {'review expiry','source expiry'}:
            future = datetime(2100,1,1,tzinfo=UTC)
            monkeypatch.setattr('saqr.domain.validity.clock',lambda:future)
        elif bad == 'new viewer':
            # Add a new target and viewer without access to the product's case.
            access.revoke_case(owner.id,cid)
        elif bad == 'product revision':
            with acting_as(owner.id):
                PricingHistory(repo,owner.id).save_product(cid,{**product,'expected_version':1,'request_key':'late-v2'},price['product_id'])
        elif bad == 'replacement':
            with acting_as(owner.id):
                PricingHistory(repo,owner.id).save_price(cid,{**price,'request_key':'late-correction','replaces_id':first['id']})
        else:
            from pathlib import Path
            native = repo.database.fetch_one('SELECT storage_path FROM documents WHERE id=?',(doc,))
            Path(native['storage_path']).write_text('Changed after source verification',encoding='utf-8')
        return original()
    monkeypatch.setattr(store,'_guard',interleave)
    with acting_as(owner.id), pytest.raises((ValueError,PermissionError)):
        store.reuse(cid,query)


def test_zero_is_a_known_price_and_limits_report_all_matches(client):
    text = TEXT.replace('0.10000000000000001','0')
    _, _, base, _, price, query, _ = seed(client,text=text)
    price.update(unit_price='0',price_excerpt='Price AED 0 per units.')
    save(client,base,price)
    save(client,base,{**price,'request_key':'second-zero'})
    result = client.post(base+'/pricing/reuse',json={**query,'limit':1}).json()
    assert result['returned'] == 1 and result['eligible_matches'] == 2
    assert result['candidates'][0]['record']['unit_price'] == '0'


@pytest.mark.parametrize('bound',['records','bytes','deadline'])
def test_exceeded_bounds_fail_explicitly_instead_of_zero(client,monkeypatch,bound):
    _, _, base, _, price, query, _ = seed(client)
    save(client,base,price)
    if bound == 'records':
        save(client,base,{**price,'request_key':'second-price'})
        monkeypatch.setattr('saqr.storage.pricing.MAX_RECORDS',1)
    elif bound == 'bytes': monkeypatch.setattr('saqr.storage.pricing.MAX_SOURCE_BYTES',1)
    else: monkeypatch.setattr('saqr.storage.pricing.LOOKUP_SECONDS',-1)
    result = client.post(base+'/pricing/reuse',json=query)
    assert result.status_code == 409, result.text
    assert 'candidates' not in result.json()
    if bound != 'records': assert result.json()['code'] == 'pricing_bound'


def test_an_existing_native_quote_cannot_be_recorded_as_paid(client):
    repo, cid, base, product, price, _, doc = seed(client)
    # Bind this complete original as a native quote origin, exactly the condition
    # which cannot be promoted just by changing a documentary-stage selector.
    native = repo.quotations(cid)[0]
    repo.database.execute('UPDATE evidence SET document_id=? WHERE id=?',(doc,native['source_evidence_id']))
    response = client.post(base+'/pricing/observations',json={**price,'stage':'paid'})
    assert response.status_code == 409 and 'separate stage evidence' in response.text


@pytest.mark.parametrize('bad',['currency conflict','conditional source'])
def test_unresolved_whole_source_never_matches_even_with_exact_excerpt(client,bad):
    text = TEXT + ('\nTax USD 10.' if bad=='currency conflict' else '\nOnly if another service is purchased.')
    _, _, base, _, price, query, _ = seed(client,text=text)
    save(client,base,price)
    assert client.post(base+'/pricing/reuse',json=query).json()['returned'] == 0


@pytest.mark.parametrize('bad',['unknown date','unknown expiry','fixture mismatch','category mismatch','jurisdiction mismatch'])
def test_no_implicit_cross_case_scope_or_freshness_promotion(client,bad):
    repo, cid, base, _, price, query, _ = seed(client)
    if bad == 'unknown date': price['source_date'] = None
    save(client,base,price)
    target = create_case(repo)
    repo.database.execute('UPDATE cases SET category=(SELECT category FROM cases WHERE id=?),jurisdiction=(SELECT jurisdiction FROM cases WHERE id=?) WHERE id=?',(cid,cid,target))
    AccessService(repo.database).ensure_development_principal()
    if bad == 'unknown expiry':
        repo.database.execute('UPDATE evidence SET valid_until=NULL WHERE id=?',(price['source']['evidence_id'],))
    elif bad.endswith('mismatch'):
        field,value = {'fixture mismatch':('data_label','user_supplied'),'category mismatch':('category','other'),'jurisdiction mismatch':('jurisdiction','other')}[bad]
        repo.database.execute(f'UPDATE cases SET {field}=? WHERE id=?',(value,target))
    response = client.post('/api/cases/'+target+'/pricing/reuse',json=query)
    assert response.status_code in {200,409}, response.text
    if response.status_code == 200: assert response.json()['returned'] == 0


def test_catalogue_reuses_one_exact_identity_without_copying_private_source(client):
    repo,cid,base,_,price,_,_ = seed(client)
    target=create_case(repo)
    repo.database.execute('UPDATE cases SET category=(SELECT category FROM cases WHERE id=?),jurisdiction=(SELECT jurisdiction FROM cases WHERE id=?) WHERE id=?',(cid,cid,target))
    AccessService(repo.database).ensure_development_principal()
    result=client.get('/api/cases/'+target+'/pricing/catalogue')
    assert result.status_code == 200,result.text
    assert result.json()['products'][0]['id'] == price['product_id']
    assert repo.database.fetch_one('SELECT count(*) AS n FROM product_revisions')['n'] == 1


@pytest.mark.parametrize('clause,eligible',[
    ('Valid until 2000-01-01 UTC.',False),('Valid until 2099-12-31 UTC.',True),
    ('Valid until 2099-12-31.',False),('Valid from 2099-12-31 UTC.',False),
    ('Not valid until 2099-12-31 UTC.',False)])
def test_source_expiry_cannot_be_overridden_by_a_later_recorded_review(client,clause,eligible):
    _,_,base,_,price,query,_=seed(client,text=TEXT+'\n'+clause)
    save(client,base,price)
    response=client.post(base+'/pricing/reuse',json=query)
    assert response.status_code==200,response.text
    assert bool(response.json()['returned']) is eligible


def test_native_case_scope_is_bound_to_source_review_and_late_publication(client,monkeypatch):
    repo,cid,base,_,price,query,_=seed(client)
    save(client,base,price)
    owner=AccessService(repo.database).ensure_development_principal()
    store=PricingHistory(repo,owner.id)
    guard=store._guard
    def interleave():
        repo.database.execute('UPDATE cases SET category=? WHERE id=?',('Changed category',cid))
        return guard()
    monkeypatch.setattr(store,'_guard',interleave)
    with acting_as(owner.id),pytest.raises(ValueError):store.reuse(cid,query)


@pytest.mark.parametrize('kind',['product','service','commodity'])
def test_subject_kinds_and_migration_replay_preserve_exact_history(client,kind):
    repo,_,base,product,price,_,_=seed(client,kind=kind)
    save(client,base,price)
    before=[repo.database.fetch_all('SELECT * FROM '+table) for table in ('product_revisions','price_observations')]
    repo.database.migrate()
    assert before==[repo.database.fetch_all('SELECT * FROM '+table) for table in ('product_revisions','price_observations')]
    assert repo.database.fetch_all('PRAGMA foreign_key_check')==[]
    response=client.post(base+'/pricing/products/'+price['product_id']+'/revisions',json=product)
    assert response.status_code==409


def test_runtime_consumers_use_the_guarded_successor_not_the_frozen_helper():
    import saqr.api.app as api
    import saqr.workflows.research_methods as research
    from saqr.evidence.controlled_reuse import find_reusable_knowledge
    assert api.find_reusable_knowledge is find_reusable_knowledge
    assert research.find_reusable_knowledge is find_reusable_knowledge


def test_source_clause_expiring_during_lookup_blocks_publication(client,monkeypatch):
    repo,cid,base,_,price,query,_=seed(client,text=TEXT+'\nValid until 2099-12-31 UTC.')
    save(client,base,price)
    owner=AccessService(repo.database).ensure_development_principal()
    store=PricingHistory(repo,owner.id)
    guard=store._guard
    def interleave():
        monkeypatch.setattr('saqr.storage.pricing.clock',lambda:datetime(2100,1,1,tzinfo=UTC))
        return guard()
    monkeypatch.setattr(store,'_guard',interleave)
    with acting_as(owner.id),pytest.raises(ValueError,match='Source validity ended'):
        store.reuse(cid,query)


def test_source_date_age_uses_recorded_days_without_inventing_a_midnight_instant(client,monkeypatch):
    _,_,base,_,price,query,_=seed(client)
    save(client,base,price)
    query['max_age_days']=30
    monkeypatch.setattr('saqr.storage.pricing.clock',lambda:datetime(2026,12,1,23,59,tzinfo=UTC))
    assert client.post(base+'/pricing/reuse',json=query).json()['returned']==1
    monkeypatch.setattr('saqr.storage.pricing.clock',lambda:datetime(2026,12,2,0,0,tzinfo=UTC))
    assert client.post(base+'/pricing/reuse',json=query).json()['returned']==0
