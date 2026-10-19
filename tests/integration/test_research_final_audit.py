from test_market_research_loop import install_read_assessment
"""Final-pass regressions for completion, retained evidence and fresh identity."""
from datetime import UTC,datetime,timedelta
import pytest
from saqr.storage.database import json_text,read_json
from saqr.storage.supplier_index import SupplierIndex
from saqr.workflows.supplier_collection import SupplierCollection
from saqr.workflows.market_research import research_view
from saqr.workflows.research_methods import record_answer,prepare_records
from saqr.workflows.research_policy import source_check,candidate_checks
from test_supplier_index import profile,document,Reader
from test_owned_research_flow import owned
from test_research_methods import candidate_with_questions,evidence


def test_complete_queue_at_exact_request_limit_is_completed(repository):
    index=SupplierIndex(repository.database);profile(index,seed_urls=['https://supplier.example.com/'])
    flow=SupplierCollection(repository.database,reader=Reader())
    job=flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'exact-limit','fixture':True,'max_requests':2},actor='test')
    flow.step(job['id']);done=flow.step(job['id'])
    assert done['usage']['requests']==2 and done['status']=='completed'


def test_failed_work_cannot_disappear_from_completed_job(repository):
    index=SupplierIndex(repository.database);profile(index,seed_urls=['https://bad.example.com/','https://good.example.com/'])
    reader=Reader();original=reader.execute
    def execute(kind,**kwargs):
        if kind=='read' and 'bad.' in kwargs['url']:raise ValueError('Permanent source rejection')
        return original(kind,**kwargs)
    reader.execute=execute;flow=SupplierCollection(repository.database,reader=reader)
    job=flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'failed-work','fixture':True},actor='test')
    assert flow.step(job['id'])['status']=='partial'
    flow.control(job['id'],'resume',actor='test');flow.step(job['id']);done=flow.step(job['id'])
    assert done['status']=='partial' and '1 failed or discarded' in done['reason']
    assert done['usage']['failures']==1 and done['usage']['reserved_bytes']>0


def test_expired_collection_deadline_does_not_mark_result_inspected(repository):
    index=SupplierIndex(repository.database);profile(index)
    reader=Reader();flow=SupplierCollection(repository.database,reader=reader)
    job=flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'deadline-result','fixture':True},actor='test')
    original=reader.execute
    def expired(kind,**kwargs):
        if kind=='read':repository.database.execute("UPDATE index_jobs SET deadline='2000-01-01' WHERE id=?",(job['id'],))
        return original(kind,**kwargs)
    reader.execute=expired;done=flow.step(job['id'])
    assert done['status']=='partial' and done['reason'] and done['usage']['published']==0
    assert repository.database.fetch_one('SELECT status FROM index_urls WHERE job_id=?',(job['id'],))['status']=='discarded'


def test_removed_index_check_revokes_cached_readiness_and_handoff(repository):
    case,flow,index=owned(repository);done=flow.drive(case)
    index.publish('photo-hub',document(text='Example Studio provides photography in Dubai.',checked_at=None))
    assert index.search('photography',category='Marketing & Media',area='Dubai',fixture=True)[0]['freshness']=='needs_refresh'
    assert research_view(repository,case)['status']=='needs_review'
    candidate=done['state']['candidates'][0]
    with pytest.raises(ValueError,match='final evidence review'):
        flow.save_candidate(case,**{k:candidate[k] for k in ('source_id','name','website','passage')},expected_review_fingerprint=done['state']['review_fingerprint'])
    assert not repository.suppliers(case)


def test_index_check_age_obeys_source_profile(repository):
    index=SupplierIndex(repository.database);profile(index,max_age_days=1)
    ident=index.publish('photo-hub',document(checked_at=(datetime.now(UTC)-timedelta(days=2)).isoformat()))
    hit=index.search('photography',category='Marketing & Media',area='Dubai',fixture=True)[0]
    assert index.document_current(ident,hit['content_hash'])
    assert not index.document_current(ident,hit['content_hash'],require_current_check=True)


def fresh_read(repository,flow,case,source):
    flow.reader.execute=lambda *a,**k:{'sources':[source],'links':[],'credits':0}
    row=repository.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,));state=read_json(row['state_json'])
    state=install_read_assessment(flow,case,source['url'])
    state['pending']={'action':'read','url':source['url']}
    repository.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(state),case))
    return flow.step(case)['state']['sources'][-1]


def test_fresh_page_company_change_cannot_inherit_old_index_identity(repository):
    case,flow,index=owned(repository);flow.step(case);flow.step(case)
    old=research_view(repository,case)['state']['sources'][0]
    current=fresh_read(repository,flow,case,{'url':old['url'],'title':'New Studio','text':'New Studio offers event photography serving Dubai.','type':'page','supplier_name':'New Studio','supplier_website':old['url']})
    assert old['index_supplier_id'] and not current.get('index_supplier_id')
    assert not current.get('index_document_id') and current['source_profile_id']=='photo-hub'
    p=index.profile('photo-hub').model_dump();index.save_profile({**p,'version':2,'permission':'withdrawn'},actor='test')
    refreshed=next(s for s in research_view(repository,case)['state']['sources'] if s['id']==current['id'])
    assert refreshed['expired']


def test_unchanged_fresh_text_drops_old_snapshot_binding(repository):
    case,flow,index=owned(repository);flow.step(case);flow.step(case)
    old=research_view(repository,case)['state']['sources'][0]
    current=fresh_read(repository,flow,case,{'url':old['url'],'title':old['title'],'text':old['text'],'type':'page'})
    assert current['id']==old['id']  # Exact text still reuses its stable case source ID.
    assert not current.get('index_document_id') and not current.get('index_supplier_id')
    assert current['source_profile_id']=='photo-hub'


def test_fresh_matching_structured_identity_keeps_canonical_company(repository):
    case,flow,index=owned(repository);flow.step(case);flow.step(case)
    old=research_view(repository,case)['state']['sources'][0]
    current=fresh_read(repository,flow,case,{'url':old['url'],'title':old['title'],'text':old['text'],'type':'page','supplier_name':old['supplier_name'],'supplier_website':old['supplier_website']})
    assert current['index_supplier_id']==old['index_supplier_id']
    assert not current.get('index_document_id') and current['source_profile_version']==1


def test_legacy_index_source_gets_permission_binding_on_fresh_read(repository):
    case,flow,index=owned(repository);flow.step(case);flow.step(case)
    row=repository.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,));state=read_json(row['state_json'])
    old=state['sources'][0]
    old.pop('source_profile_id',None);old.pop('source_profile_version',None)
    repository.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(state),case))
    current=fresh_read(repository,flow,case,{'url':old['url'],'title':'Current page','text':old['text']+' Current terms need confirmation.','type':'page'})
    assert current['source_profile_id']=='photo-hub' and current['source_profile_version']==1


def test_undated_reply_cannot_close_current_question(repository):
    case,flow,model,candidate,supplier,question=candidate_with_questions(repository)
    ident=evidence(repository,case,supplier,observed_at=None)
    with pytest.raises(ValueError,match='current supported'):record_answer(repository,case,question,ident)
    assert repository.database.fetch_one('SELECT status FROM unresolved_questions WHERE id=?',(question,))['status']=='open'
    saved=next(s for s in prepare_records(repository,case)[0] if s['id']==ident)
    assert saved['retrieved_at'] is None and source_check(saved)['status']=='needs_refresh'


def test_existing_resolution_loses_current_status_when_observation_date_is_missing(repository):
    case,flow,model,candidate,supplier,question=candidate_with_questions(repository)
    ident=evidence(repository,case,supplier);record_answer(repository,case,question,ident)
    repository.database.execute('UPDATE evidence SET observed_at=? WHERE id=?',('',ident))
    q=research_view(repository,case)['state']['supplier_questions'][0]
    assert q['answer'] and not q['answer_supported'] and q['status']=='needs_review'
    assert repository.database.fetch_one('SELECT status FROM unresolved_questions WHERE id=?',(question,))['status']=='resolved'  # Historical record is retained.


@pytest.mark.parametrize('purpose',['portfolio_business_license','Business licence and portfolio','portfolio manufacturer certification'])
def test_regulated_purpose_cannot_inherit_long_portfolio_freshness(purpose):
    source={'type':'page','text':'Example Studio is licensed and certified.','source_family':'issuer','retrieved_at':(datetime.now(UTC)-timedelta(days=90)).isoformat()}
    assert source_check(source,purpose)['status']=='needs_refresh'
    assert source_check(source,'portfolio')['status']=='usable'


@pytest.mark.parametrize('purpose,family',[('manufacturer_authorization and business_license','manufacturer'),('registration and membership','register'),('Insurance cover','supplier'),('Accreditation','supplier')])
def test_combined_or_regulated_claims_cannot_use_only_one_wrong_source_role(purpose,family):
    source={'type':'page','text':'Example Studio credentials','source_family':family,'retrieved_at':datetime.now(UTC).isoformat()}
    assert source_check(source,purpose)['status']=='wrong_source'


def test_authority_subject_does_not_match_a_different_company_name_prefix():
    source={'type':'page','text':'Exampleton Studio is licensed.','source_family':'register','retrieved_at':datetime.now(UTC).isoformat()}
    assert source_check(source,'business_license',entity='Example')['status']=='wrong_subject'
    assert source_check(source,'business_license',entity='Exampleton Studio')['status']=='usable'


def test_directory_page_is_not_a_supplier_owned_identity_source():
    source={'id':'directory','type':'page','text':'Example Studio offers photography.','source_family':'directory','retrieved_at':datetime.now(UTC).isoformat()}
    checks=candidate_checks({'sources':[source]},{'name':'Example Studio','source_id':'directory','claims':[]})
    assert checks[0]['status']=='lead_only'


def test_old_policy_pending_work_stops_before_any_execution(repository):
    case,flow,index=owned(repository)
    row=repository.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,));state=read_json(row['state_json'])
    state['source_policy']['version']='research-sources-v3-2026-10-18'
    repository.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(state),case))
    flow.search.execute=lambda *a,**k:pytest.fail('Old policy must not execute a tool')
    before=len(flow.model.calls) if hasattr(flow.model,'calls') else 0
    assert flow.step(case)['status']=='changed'
    assert not repository.database.fetch_all('SELECT id FROM research_actions WHERE case_id=?',(case,))
    saved=read_json(repository.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))['state_json'])
    assert saved['source_policy']['version']=='research-sources-v3-2026-10-18'
