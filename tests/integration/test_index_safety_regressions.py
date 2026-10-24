from test_market_research_loop import install_read_assessment
"""Negative cases from the 18 October review; no live requests."""
from datetime import UTC, datetime
import hashlib
import pytest
from saqr.contracts.supplier_index import IndexControl
from saqr.storage.supplier_index import SupplierIndex
from saqr.workflows.supplier_collection import SupplierCollection
from saqr.workflows.research_policy import source_check, policy_snapshot, policy_checks
from saqr.workflows.research_methods import record_answer, ready_supported
from saqr.storage.database import json_text
from test_supplier_index import profile, document, warc, Reader


@pytest.mark.parametrize('kind',['trusted_hub','wider_web_archive'])
def test_fixture_without_recorded_loader_never_selects_network(repository,monkeypatch,kind):
    index=SupplierIndex(repository.database);profile(index,kind=kind)
    monkeypatch.setattr('saqr.integrations.search.reader.ControlledPageReader.execute',lambda *a,**k:pytest.fail('Network reader selected'))
    import saqr.integrations.search.reader as reader
    assert not hasattr(reader,'fetch_archive') and not hasattr(reader,'_archive_request')
    flow=SupplierCollection(repository.database)
    job=flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'fixture-no-loader','fixture':True,
        'archive_manifest':[{'url':'https://data.commoncrawl.org/crawl-data/test/a.warc.gz'}] if kind=='wider_web_archive' else []},actor='test')
    result=flow.step(job['id'])
    assert result['status']=='partial' and 'Offline fixture loader' in result['reason']
    assert result['usage']['requests']==0 and index.snapshot()['fixture_documents']==0


def test_fixture_cache_cannot_authorize_live_origin(repository,monkeypatch):
    index=SupplierIndex(repository.database)
    profile(index,'offline',seed_urls=['https://shared.example.com/'])
    profile(index,'live',fixture=False,kind='supplier_site',seed_urls=['https://shared.example.com/'])
    config=IndexControl(enabled=True,collection=True,live_approved=True,permission_basis='Synthetic live permission; no HTTP',budget_window='test',maintenance_budget_aed='10',request_cost_aed='.001',mib_cost_aed='.001')
    reader=Reader();flow=SupplierCollection(repository.database,reader=reader)
    monkeypatch.setattr(flow.index,'configuration',lambda *a:('test',config))
    from saqr.controls.access import AccessService
    actor=AccessService(repository.database).ensure_development_principal().id
    def start(source,fixture):return flow.start({'source_id':source,'expected_config_id':'test','request_key':source,'fixture':fixture},actor=actor)
    flow.step(start('offline',True)['id']);reader.calls.clear()
    flow.step(start('live',False)['id'])
    assert reader.calls==[('robots','https://shared.example.com/robots.txt')]
    assert repository.database.fetch_one('SELECT count(*) AS n FROM index_origins')['n']==2


def test_distinct_archive_ranges_are_both_fetched_once(repository):
    index=SupplierIndex(repository.database);profile(index,'archive',kind='wider_web_archive',seed_urls=[])
    a=warc('Alpha offers event photography in Dubai.','https://alpha.example.com/')
    b=warc('Beta offers event photography in Dubai.','https://beta.example.com/')
    calls=[]
    def fetch(entry,**kwargs):calls.append(entry['offset']);return a if entry['offset']==0 else b
    url='https://data.commoncrawl.org/crawl-data/test/shared.warc.gz'
    entries=[{'url':url,'offset':0,'length':len(a),'sha256':hashlib.sha256(a).hexdigest()},
        {'url':url,'offset':len(a),'length':len(b),'sha256':hashlib.sha256(b).hexdigest()}]
    flow=SupplierCollection(repository.database,archive_fetch=fetch)
    job=flow.start({'source_id':'archive','expected_config_id':'','request_key':'two-ranges','fixture':True,'archive_manifest':entries+entries[:1]},actor='test')
    assert repository.database.fetch_one('SELECT count(*) AS n FROM index_urls')['n']==2
    flow.step(job['id']);repository.database.execute("UPDATE index_origins SET next_at='2000-01-01'")
    flow.step(job['id'])
    assert flow.step(job['id'])['status']=='completed'
    assert calls==[0,len(a)] and index.snapshot()['fixture_documents']==2


def test_all_candidates_and_answer_findings_need_current_sources():
    good={'id':'good','type':'page','text':'Current supplier statement','retrieved_at':datetime.now(UTC).isoformat()}
    old={**good,'id':'old','type':'search_excerpt','retrieved_at':'2000-01-01T00:00:00+00:00'}
    state={'source_policy':policy_snapshot([]),'sources':[good,old],'plan':['Find suppliers'],
        'coverage':[{'area':'Find suppliers','status':'investigated','source_ids':['good'],'requirement_keys':[]}],
        'candidates':[{'name':sid,'source_id':sid,'claims':[]} for sid in ('good','old')],
        'findings':[{'source_id':sid,'statement':'Offers services'} for sid in ('good','old')]}
    assert not ready_supported(state)
    assert not ready_supported(state,for_answer=True)
    assert any(c.get('candidate')=='old' and c['status']!='usable' for c in policy_checks(state))


def test_selected_stale_candidate_is_rechecked_even_after_text_review(repository):
    from test_owned_research_flow import owned
    from saqr.workflows.research_methods import final_review_items,review_fingerprint
    case,flow,index=owned(repository);done=flow.drive(case);state=done['state']
    old={**state['sources'][0],'id':'old','type':'search_excerpt','retrieved_at':'2000-01-01T00:00:00+00:00'}
    state['sources'].append(old)
    candidate={**state['candidates'][0],'source_id':'old'};state['candidates'].append(candidate)
    items,_=final_review_items(state)
    state['review']={'complete':True,'fingerprint':review_fingerprint(state),'results':{i['item_id']:{'text_support':'supported'} for i in items}}
    repository.database.execute("UPDATE market_research SET status='diminishing_returns',state_json=? WHERE case_id=?",(json_text(state),case))
    with pytest.raises(ValueError,match='final evidence review|current evidence|complete search'):
        flow.save_candidate(case,**{k:candidate[k] for k in ('source_id','name','website','passage')},expected_review_fingerprint=state['review_fingerprint'])
    assert not repository.suppliers(case)


def test_old_reply_cannot_resolve_supplier_question(repository):
    from test_research_methods import candidate_with_questions,evidence
    case,flow,model,candidate,supplier,question=candidate_with_questions(repository)
    answer=evidence(repository,case,supplier,observed_at='2000-01-01T00:00:00+00:00')
    with pytest.raises(ValueError,match='current supported'):record_answer(repository,case,question,answer)
    assert repository.database.fetch_one('SELECT status FROM unresolved_questions WHERE id=?',(question,))['status']=='open'


def test_ranking_returns_distinct_documents_before_applying_limit(repository):
    index=SupplierIndex(repository.database);profile(index)
    index.publish('photo-hub',document(url='https://many.example.com/',supplier_name='',supplier_website='',text=('photography '*220+'\n')*71))
    for number in range(7):index.publish('photo-hub',document(url=f'https://short{number}.example.com/',supplier_name='',supplier_website='',text='photography '+('other services '*150)))
    hits=index.search('photography',category='Marketing & Media',area='Dubai',fixture=True,limit=8)
    assert len(hits)==8 and len({h['id'] for h in hits})==8


def test_job_metadata_is_rejected_before_storage_limit(repository,monkeypatch):
    index=SupplierIndex(repository.database);profile(index)
    flow=SupplierCollection(repository.database,reader=Reader())
    config=IndexControl(storage_bytes=repository.database.path.stat().st_size+1000)
    monkeypatch.setattr(flow.index,'configuration',lambda *a:('',config))
    with pytest.raises(ValueError,match='storage allowance'):
        flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'no-storage','fixture':True},actor='test')
    assert not repository.database.fetch_all('SELECT * FROM index_jobs')


@pytest.mark.parametrize('change',['profile','configuration'])
def test_invalidated_job_records_durable_reason_without_read(repository,monkeypatch,change):
    index=SupplierIndex(repository.database);p=profile(index);reader=Reader();flow=SupplierCollection(repository.database,reader=reader)
    job=flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'invalidated','fixture':True},actor='test')
    if change=='profile':index.save_profile({**p,'version':2,'permission':'withdrawn'},actor='test')
    else:monkeypatch.setattr(flow.index,'configuration',lambda *a:('changed',IndexControl()))
    result=flow.step(job['id'])
    assert result['status']=='partial' and result['reason'] and not reader.calls
    assert flow.job(job['id'])['reason']==result['reason']


@pytest.mark.parametrize('key',['trade_license','business_license','license_number','trade_licence','Business licence number'])
def test_license_aliases_all_require_authority(key):
    source={'type':'page','text':'Example Studio licence','retrieved_at':datetime.now(UTC).isoformat()}
    assert source_check(source,key)['status']=='wrong_source'
    source['source_family']='register'
    assert source_check(source,key,entity='Example Studio')['status']=='usable'


def test_opaque_requirement_key_uses_its_human_label():
    policy=policy_snapshot([{'key':'must_have_1','label':'Business licence','mandatory':True}])
    state={'source_policy':policy,'sources':[{'id':'s','type':'page','text':'Licence is stated','retrieved_at':datetime.now(UTC).isoformat()}],
        'coverage':[{'area':'Permission','requirement_keys':['must_have_1'],'source_ids':['s']}]}
    assert policy_checks(state)[0]['status']=='unresolved'


def test_same_supplier_host_different_service_pages_is_one_case_identity(repository):
    from conftest import create_case
    case=create_case(repository)
    first=repository.add_supplier(case,name='Example Studio',website='https://example.com/services')
    second=repository.add_supplier(case,name='Example Studio',website='https://example.com/contact')
    assert first==second and len(repository.suppliers(case))==1


def test_archive_record_limit_reports_partial_instead_of_claiming_all_inspected():
    from saqr.integrations.search.common_crawl import records
    raw=warc('Alpha event photography Dubai.')+warc('Beta event photography Dubai.')
    stream=records(raw,terms=['photography'],max_records=1)
    assert next(stream)['archived']
    with pytest.raises(ValueError,match='record allowance'):next(stream)


def test_expired_research_lease_retains_result_only_as_history(repository):
    from test_market_research_loop import start
    case,flow,search,model,_=start(repository)
    # The first checkpoint now executes local search directly.
    original=search.execute
    def late(*args,**kwargs):
        repository.database.execute("UPDATE market_research SET lease_until='2000-01-01' WHERE case_id=?",(case,))
        return original(*args,**kwargs)
    search.execute=late
    result=flow.step(case)
    assert result['status']=='needs_review' and not result['state']['sources']
    assert result['actions'][-1]['result']['sources']


def test_prior_archive_queue_migrates_without_resetting_usage(tmp_path):
    from pathlib import Path
    import shutil
    from saqr.storage.database import Database,utc_now
    from saqr.contracts.supplier_index import CollectionJob
    migrations=Path(__file__).parents[2]/'backend/migrations'
    prior=tmp_path/'prior';prior.mkdir()
    for source in migrations.glob('*.sql'):
        if source.name<'022_':shutil.copy(source,prior/source.name)
    old=Database(tmp_path/'old.db',migrations_path=prior);old.migrate()
    index=SupplierIndex(old);profile(index,'archive',kind='wider_web_archive',seed_urls=[])
    url='https://data.commoncrawl.org/crawl-data/test/old.warc.gz'
    spec=CollectionJob(source_id='archive',expected_config_id='',request_key='prior-archive',fixture=True,archive_manifest=[{'url':url}])
    usage={'requests':3,'bytes':42,'reserved_bytes':1000,'published':0,'failures':1,'elapsed_seconds':1,'cost_aed':'0','reserved_cost_aed':'0'}
    old.execute('INSERT INTO index_jobs VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',('old-job','prior-archive','archive',1,'','fixture','test','queued',json_text(spec.model_dump()),json_text(usage),None,None,'2099-01-01T00:00:00+00:00','',utc_now(),utc_now()))
    old.execute('INSERT INTO index_urls(id,job_id,url) VALUES (?,?,?)',('old-url','old-job',url))
    old.execute('INSERT INTO index_origins(origin,next_at,robots_json,robots_checked_at) VALUES (?,?,?,?)',('https://example.com',utc_now(),json_text({'text':'User-agent: *\nAllow: /'}),utc_now()))
    upgraded=Database(old.path);upgraded.migrate();upgraded.migrate()
    flow=SupplierCollection(upgraded,archive_fetch=lambda *a,**k:pytest.fail('Legacy archive must not dispatch'))
    result=flow.job('old-job')
    assert result['status']=='partial' and 'predates range identity' in result['reason']
    assert result['usage']==usage and not upgraded.fetch_all('SELECT * FROM index_origins')
    upgraded.execute("UPDATE index_jobs SET status='queued' WHERE id='old-job'")
    assert flow.step('old-job')['usage']==usage
    assert upgraded.fetch_one('PRAGMA integrity_check')['integrity_check']=='ok'


def test_previous_source_policy_cannot_establish_current_readiness():
    from saqr.workflows.research_policy import POLICY_VERSION
    state={'source_policy':{**policy_snapshot([]),'version':'research-sources-v2-2026-10-18'}}
    assert state['source_policy']['version']!=POLICY_VERSION
    assert not ready_supported(state)


def test_fixture_research_never_creates_default_network_reader(repository,monkeypatch):
    from conftest import create_case
    from test_owned_research_flow import DubaiPlanner
    from saqr.integrations.search.owned_index import SupplierIndexAdapter
    from saqr.workflows.market_research import ResearchFlow
    index=SupplierIndex(repository.database);profile(index);index.publish('photo-hub',document())
    config=IndexControl(enabled=True,public_read=True,live_approved=True,permission_basis='Synthetic release; no actual network authorized',budget_window='test')
    monkeypatch.setattr(SupplierIndex,'configuration',lambda *a,**k:('test',config))
    monkeypatch.setattr('saqr.integrations.search.reader.ControlledPageReader',lambda *a,**k:pytest.fail('Fixture selected default network reader'))
    case=create_case(repository);flow=ResearchFlow(repository,DubaiPlanner(),SupplierIndexAdapter(repository.database,fixture=True))
    flow.start(case,{'goal':'Find event photography suppliers serving Dubai','location':'Dubai','category_group':'Marketing & Media','depth':'standard','request_key':'fixture-research','max_requests':12,'minutes':5})
    flow.step(case);result=flow.step(case)
    assert flow.reader is None and result['state']['sources']
    install_read_assessment(flow,case,result['state']['sources'][0]['url'])
    with pytest.raises(ValueError,match='offline fixture reader'):
        flow._tool('read',{'url':result['state']['sources'][0]['url']},case)
