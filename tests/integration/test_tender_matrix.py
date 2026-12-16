"""Native authored tender journeys; no private SOW data or live providers."""
from copy import deepcopy
from decimal import Decimal
import pytest
from saqr.storage.supplier_index import SupplierIndex
from saqr.storage.supplier_evidence_links import review_source
from integration.test_supplier_index import profile
from integration.test_supplier_evidence_links import passage, review
from unit.test_tender_scoring import policy
from unit.test_commercial_controls import reviewed_terms
from integration.test_integrity_remediation import record_offer


def prepare(client):
    repo=client.app.state.repository
    cid=repo.create_case(title='Constructed tender',description='Authored six-criterion evaluation journey',category='test',jurisdiction='UAE',language='en',
        mandate={'allowed_actions':['compare_offers'],'purchase_authority':False},
        completion={'minimum_qualified_suppliers':2,'minimum_comparable_quotes':2,'tender_scoring':policy()},
        requirements=[{'key':'licence','label':'Required licence','mandatory':True,'operator':'true','value':True}],
        unresolved=[],data_label='development_fixture')
    profile(SupplierIndex(repo.database), family='issuer', seed_urls=['https://example.com/'])
    suppliers=[]
    for number,price in enumerate(('100','110')):
        name='Constructed bidder '+str(number)
        sid=repo.add_supplier(cid,name=name,website=None,data_label='development_fixture')
        text=name+' holds the required licence. Constructed licence and evaluation evidence. Senior leadership attended the authored presentation.'
        eid=passage(repo,cid,sid,text,name='register-'+str(number),key='licence',family='issuer',
                    source_profile_id='photo-hub',source_profile_version=1)
        proof=review_source(repo,cid,review(repo,cid,sid,eid,claim_key='licence',
            fact=dict(value=True,subject_kind='company',subject_ref=sid)))['id']
        quote=dict(supplier_id=sid,revision=1,currency='AED',unit_price=price,quantity=1,delivery_charge='0',source_evidence_id='temporary')
        source=dict(id='temporary',supplier_id=sid,claim_key='quotation',value={},evidence_status='supplier_stated')
        reviewed_terms([quote],[source])
        qid,_=record_offer(repo,cid,sid,quote['commercial'],source['passage'])
        suppliers.append((sid,qid,proof))
    return repo,cid,'/api/cases/'+cid,suppliers


def payload(client,base,supplier,score='80',key='review-score'):
    sid,qid,proof=supplier
    case=client.get(base).json()
    prior=next(s for s in case['tender_scoring']['suppliers'] if s['supplier_id']==sid)
    return dict(request_key=key,supplier_id=sid,quotation_id=qid,expected_context_fingerprint=case['context_fingerprint'],
        expected_assessment_id=prior['assessment_id'],reviewed=True,
        criteria=[dict(key=c['key'],score=score,rationale='Buyer reviewed the authored criterion evidence.',sources=[dict(evidence_id=proof,excerpt='Constructed licence and evaluation evidence.')]) for c in policy()['criteria']])


def save(client,base,supplier,score='80',key='review-score'):
    body=payload(client,base,supplier,score,key)
    response=client.post(base+'/tender-assessments',json=body)
    assert response.status_code==201,response.text
    return body,response.json()


def test_actual_native_scorecard_to_weighted_recommendation_and_stale_revision(client):
    repo,cid,base,suppliers=prepare(client)
    first=client.post(base+'/compare').json()
    assert first['status']=='incomplete' and first['completion']['qualified_supplier_count']==2
    assert all(row['tender_scoring']['technical_score'] is None for row in first['comparison'])
    save(client,base,suppliers[0],'75','first-bidder')
    save(client,base,suppliers[1],'95','second-bidder')
    result=client.post(base+'/compare');assert result.status_code==200,result.text
    assert result.json()['status']=='decision_ready'
    assert result.json()['recommendation']['supplier_id']==suppliers[1][0]
    assert '70% technical' in result.json()['recommendation']['reason']
    before=client.get(base).json()
    _,second=save(client,base,suppliers[1],'85','revised-second')
    assert second['case']['latest_decision_package']['is_stale']
    assert repo.database.fetch_one('SELECT count(*) AS n FROM tender_assessments')['n']==3
    assert not repo.database.fetch_all('SELECT * FROM model_calls')
    assert not repo.database.fetch_all('SELECT * FROM messages')
    assert before['requirement_versions']==second['case']['requirement_versions']


def test_idempotency_conflicting_replay_and_optimistic_review_revision(client):
    repo,cid,base,suppliers=prepare(client)
    body,saved=save(client,base,suppliers[0])
    assert client.post(base+'/tender-assessments',json=body).json()['id']==saved['id']
    changed=deepcopy(body);changed['criteria'][0]['score']='90'
    assert client.post(base+'/tender-assessments',json=changed).status_code==409
    changed['request_key']='different-command'
    assert client.post(base+'/tender-assessments',json=changed).status_code==409
    current=payload(client,base,suppliers[0],key='stale-review-id');current['expected_assessment_id']=None
    assert client.post(base+'/tender-assessments',json=current).status_code==409
    assert repo.database.fetch_one('SELECT count(*) AS n FROM tender_assessments')['n']==1


@pytest.mark.parametrize('mutation',['missing_key','duplicate_key','unknown_key','wrong_supplier_source','invented_excerpt','unknown_source','unsupported_source','expired_source','wrong_quote','wrong_supplier','no_review','no_source','invalid_score'])
def test_incomplete_or_misbound_review_cannot_publish_a_score(client,mutation):
    repo,cid,base,suppliers=prepare(client);body=payload(client,base,suppliers[0])
    if mutation=='missing_key':body['criteria'].pop()
    elif mutation=='duplicate_key':body['criteria'][1]['key']=body['criteria'][0]['key']
    elif mutation=='unknown_key':body['criteria'][0]['key']='not-configured'
    elif mutation=='wrong_supplier_source':body['criteria'][0]['sources'][0]['evidence_id']=suppliers[1][2]
    elif mutation=='invented_excerpt':body['criteria'][0]['sources'][0]['excerpt']='Unsupported invented statement'
    elif mutation=='unknown_source':body['criteria'][0]['sources'][0]['evidence_id']='missing-evidence'
    elif mutation in {'unsupported_source','expired_source'}:
        repo.database.execute('UPDATE evidence SET '+('evidence_status=?' if mutation=='unsupported_source' else 'valid_until=?')+' WHERE id=?',
            ('needs_review' if mutation=='unsupported_source' else '2000-01-01T00:00:00+00:00',suppliers[0][2]))
        body['expected_context_fingerprint']=client.get(base).json()['context_fingerprint']
    elif mutation=='wrong_quote':body['quotation_id']=suppliers[1][1]
    elif mutation=='wrong_supplier':body['supplier_id']='not-this-case'
    elif mutation=='no_review':body['reviewed']=False
    elif mutation=='no_source':body['criteria'][0]['sources']=[]
    else:body['criteria'][0]['score']='100.001'
    response=client.post(base+'/tender-assessments',json=body)
    assert response.status_code in (403,409,422),response.text
    assert not repo.database.fetch_all('SELECT * FROM tender_assessments')


@pytest.mark.parametrize('change',['evidence','requirements','authority','quote','expiry'])
def test_changed_material_basis_keeps_old_score_in_history_and_requires_full_review(client,change):
    repo,cid,base,suppliers=prepare(client);save(client,base,suppliers[0])
    case=repo.require_case(cid)
    if change=='evidence':repo.add_evidence(cid,dict(supplier_id=suppliers[0][0],claim_key='extra',claim_type='capability',value=True,evidence_status='supplier_stated',source_label='New fact',passage='A newly supplied material statement.'))
    elif change=='requirements':repo.revise_requirements(cid,repo.requirement_versions(cid)[-1]['requirements'],None,'Explicit requirement review',case['active_requirement_version'])
    elif change=='authority':repo.revise_authority(cid,case['mandate'],case['completion'],'Explicit authority review',case['active_authority_version'])
    elif change=='quote':
        old=repo.latest_quotations(cid)[0];old=next(q for q in repo.latest_quotations(cid) if q['supplier_id']==suppliers[0][0]);repo.add_quotation(cid,{'supplier_id':old['supplier_id'],'currency':old['currency'],'commercial':old['commercial'],'source_evidence_id':old['source_evidence_id']})
    else:repo.database.execute("UPDATE evidence SET valid_until='2000-01-01T00:00:00+00:00' WHERE id=?",(suppliers[0][2],))
    current=client.get(base).json()['tender_scoring']['suppliers'][0]
    assert current['is_stale'] and current['technical_score'] is None
    assert current['assessment']['criteria'][0]['score']=='80'
    assert repo.database.fetch_one('SELECT count(*) AS n FROM tender_assessments')['n']==1


def test_partial_assessment_preserves_unknown_without_zero_or_eligibility(client):
    repo,cid,base,suppliers=prepare(client);body=payload(client,base,suppliers[0])
    body['criteria'][0].update(score=None,sources=[],rationale='Awaiting presentation evidence')
    response=client.post(base+'/tender-assessments',json=body)
    assert response.status_code==201,response.text
    row=response.json()['case']['tender_scoring']['suppliers'][0]
    assert row['technical_score'] is None and row['status']=='pending'
    assert client.post(base+'/compare').json()['status']=='incomplete'


def test_time_only_source_expiry_makes_review_stale_without_a_write(client):
    from datetime import datetime,UTC
    repo,cid,base,suppliers=prepare(client)
    repo.database.execute("UPDATE evidence SET valid_until='2030-01-01T00:00:00+00:00' WHERE id=?",(suppliers[0][2],))
    save(client,base,suppliers[0])
    row=repo.get_case_view(cid,as_of=datetime(2031,1,1,tzinfo=UTC))['tender_scoring']['suppliers'][0]
    assert row['is_stale'] and row['technical_score'] is None
    assert row['assessment']['criteria'][0]['score']=='80'


@pytest.mark.parametrize('field,value',[('evidence_status','needs_review'),('valid_until','2000-01-01T00:00:00+00:00')])
def test_quotation_source_must_be_current_before_recording_scores(client,field,value):
    repo,cid,base,suppliers=prepare(client)
    quote=next(q for q in repo.latest_quotations(cid) if q['supplier_id']==suppliers[0][0])
    repo.database.execute('UPDATE evidence SET '+field+'=? WHERE id=?',(value,quote['source_evidence_id']))
    response=client.post(base+'/tender-assessments',json=payload(client,base,suppliers[0]))
    assert response.status_code==409,response.text
    assert not repo.database.fetch_all('SELECT * FROM tender_assessments')


def test_policy_amendment_retains_the_exact_original_assessment_policy(client):
    repo,cid,base,suppliers=prepare(client);save(client,base,suppliers[0])
    case=repo.require_case(cid);completion=deepcopy(case['completion'])
    completion['tender_scoring']['minimum_technical_score']='85'
    repo.revise_authority(cid,case['mandate'],completion,'Buyer-approved higher threshold',case['active_authority_version'])
    row=client.get(base).json()['tender_scoring']['suppliers'][0]
    assert row['is_stale'] and row['minimum_technical_score']=='85'
    assert row['history'][0]['assessment']['policy']['minimum_technical_score']=='75'


def test_technical_rejection_does_not_rewrite_supplier_mandatory_qualification(client):
    repo,cid,base,suppliers=prepare(client)
    save(client,base,suppliers[0],'74','technical-fail');save(client,base,suppliers[1],'90','technical-pass')
    result=client.post(base+'/compare').json()
    assert result['completion']['qualified_supplier_count']==2
    assert result['completion']['comparable_offer_count']==1
    row=next(r for r in result['comparison'] if r['supplier_id']==suppliers[0][0])
    assert row['commercial_action']=='REJECT' and row['tender_scoring']['status']=='fail'
    assert all(s['qualification_status']=='qualified' for s in client.get(base).json()['suppliers'])


def test_drain_stopped_and_changed_context_cannot_publish(client):
    repo,cid,base,suppliers=prepare(client);body=payload(client,base,suppliers[0])
    body['expected_context_fingerprint']='0'*64
    assert client.post(base+'/tender-assessments',json=body).status_code==409
    control=client.get('/api/settings/runtime-control').json()
    client.post('/api/settings/runtime-control/drain',json={'expected_version':control['version'],'reason':'Authored controlled shutdown'})
    assert client.post(base+'/tender-assessments',json=payload(client,base,suppliers[0])).status_code==503
    assert not repo.database.fetch_all('SELECT * FROM tender_assessments')


def test_stopped_case_does_not_accept_a_buyer_scorecard(client):
    repo,cid,base,suppliers=prepare(client);body=payload(client,base,suppliers[0])
    repo.stop_case(cid,'Buyer stops the constructed tender')
    response=client.post(base+'/tender-assessments',json=body)
    assert response.status_code in (409,503),response.text
    assert not repo.database.fetch_all('SELECT * FROM tender_assessments')


def test_additive_migration_preserves_existing_tables_and_is_repeatable(tmp_path):
    import shutil
    from saqr.storage.database import Database
    from saqr.storage.repository import CaseRepository
    from conftest import create_case
    original=Database(tmp_path/'old.db');old_path=tmp_path/'through-037';old_path.mkdir()
    for path in original.migrations_path.glob('*.sql'):
        if path.name<'038':shutil.copyfile(path,old_path/path.name)
    old=Database(original.path,migrations_path=old_path);old.migrate()
    create_case(CaseRepository(old))
    tables=[r['name'] for r in old.fetch_all("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name!='schema_migrations'")]
    before={t:sorted(old.fetch_all('SELECT * FROM "'+t+'"'),key=repr) for t in tables}
    original.migrate();original.migrate()
    assert {t:sorted(original.fetch_all('SELECT * FROM "'+t+'"'),key=repr) for t in tables}==before
    assert not original.fetch_all('SELECT * FROM tender_assessments')
