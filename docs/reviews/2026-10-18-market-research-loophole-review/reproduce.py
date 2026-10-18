from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from datetime import UTC,datetime,timedelta
import hashlib,json,socket,traceback
from saqr.storage.database import Database,json_text,read_json,utc_now
from saqr.storage.repository import CaseRepository
from saqr.storage.supplier_index import SupplierIndex
from saqr.workflows.supplier_collection import SupplierCollection
from saqr.contracts.supplier_index import IndexControl
from saqr.workflows.research_policy import source_check
from saqr.workflows.research_methods import ready_supported,record_answer
from saqr.workflows.market_research import research_view
from test_supplier_index import profile,document,warc,Reader
from test_owned_research_flow import owned
from test_research_methods import review_saved_state,candidate_with_questions,evidence

# No network is needed or allowed by these reproductions.
def denied(*a,**k):raise AssertionError('Network access forbidden in review')
socket.socket.connect=denied
results={}

def run(name,fn):
    with TemporaryDirectory(prefix='saqr-loophole-') as directory:
        db=Database(Path(directory)/'review.db');db.migrate();repo=CaseRepository(db)
        try:results[name]={'reproduced':True,'observed':fn(repo)}
        except Exception:results[name]={'reproduced':False,'error':traceback.format_exc()}


def fixture_network(repo):
    idx=SupplierIndex(repo.database);profile(idx)
    calls=[]
    def network_dispatch(self,kind,*,url,**kwargs):
        calls.append(kind)
        return Reader().execute(kind,url=url)
    flow=SupplierCollection(repo.database) # Production worker construction: no fixture reader.
    job=flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'fixture-network','fixture':True},actor='review')
    with patch('saqr.integrations.search.reader.ControlledPageReader.execute',network_dispatch):done=flow.step(job['id'])
    assert calls==['robots','read'] and not idx.configuration()[1].live_approved
    assert done['usage']['cost_aed']=='0'
    return {'live_approved':False,'collection_enabled':False,'real_reader_dispatches':calls,'recorded_maintenance_cost_aed':done['usage']['cost_aed']}
run('F1_fixture_job_selects_live_reader',fixture_network)


def fixture_robots(repo):
    idx=SupplierIndex(repo.database);profile(idx,'fixture-origin',seed_urls=['https://shared.example.com/'])
    profile(idx,'live-origin',fixture=False,kind='supplier_site',seed_urls=['https://shared.example.com/'])
    cfg=IndexControl(enabled=True,collection=True,live_approved=True,permission_basis='Simulated approved live configuration; no network used',budget_window='review',maintenance_budget_aed='10',request_cost_aed='0.001',mib_cost_aed='0.001')
    calls=[]
    reader=Reader();original=reader.execute
    def capture(kind,**kwargs):calls.append(kind);return original(kind,**kwargs)
    reader.execute=capture
    flow=SupplierCollection(repo.database,reader=reader)
    with patch.object(flow.index,'configuration',return_value=('review-config',cfg)):
        first=flow.start({'source_id':'fixture-origin','expected_config_id':'review-config','request_key':'fixture-robots','fixture':True},actor='review')
        flow.step(first['id'])
        repo.database.execute("UPDATE index_origins SET next_at='2000-01-01'")
        calls.clear()
        second=flow.start({'source_id':'live-origin','expected_config_id':'review-config','request_key':'live-robots','fixture':False},actor='review')
        flow.step(second['id'])
    assert calls==['read']
    return {'first_job':'fixture robots Allow cached','second_job':'non-fixture','second_job_reader_calls':calls,'live_robots_fetch_skipped':True}
run('F2_fixture_robots_cache_reused_live',fixture_robots)


def archive_ranges(repo):
    idx=SupplierIndex(repo.database);profile(idx,'ranges-archive',kind='wider_web_archive',seed_urls=[])
    a=warc('Alpha Studio offers event photography in Dubai.','https://alpha.example.com/')
    b=warc('Beta Studio offers event photography in Dubai.','https://beta.example.com/')
    calls=[]
    def fetch(entry,**kwargs):calls.append(entry['offset']);return a if entry['offset']==0 else b
    flow=SupplierCollection(repo.database,archive_fetch=fetch)
    url='https://data.commoncrawl.org/crawl-data/CC-MAIN-test/shared.warc.gz'
    manifest=[{'url':url,'offset':0,'length':len(a),'sha256':hashlib.sha256(a).hexdigest()},{'url':url,'offset':len(a),'length':len(b),'sha256':hashlib.sha256(b).hexdigest()}]
    job=flow.start({'source_id':'ranges-archive','expected_config_id':'','request_key':'ranges','fixture':True,'archive_manifest':manifest},actor='review')
    flow.step(job['id']);done=flow.step(job['id'])
    assert len(calls)==1 and done['status']=='completed'
    return {'manifest_entries':len(manifest),'queued_archive_urls':repo.database.fetch_one('SELECT count(*) AS n FROM index_urls')['n'],'fetch_offsets':calls,'status':done['status'],'documents':idx.snapshot()['fixture_documents']}
run('F3_archive_ranges_silently_collapsed',archive_ranges)


def stale_candidate(repo):
    case,flow,index=owned(repo);done=flow.drive(case);state=done['state']
    profile(index,'archive-review',kind='wider_web_archive',seed_urls=[])
    index.publish('archive-review',document(url='https://old.example.com/',title='Old Studio',text='Old Studio provides event photography serving Dubai.',supplier_name='Old Studio',supplier_website='https://old.example.com/',captured_at='2000-01-01T00:00:00+00:00',checked_at=None,archived=True))
    old=next(s for s in flow.search.execute('search',query='Old Studio',case_id=case)['sources'] if s['url']=='https://old.example.com/')
    old['id']='stale-source';old['content_hash']=hashlib.sha256(old['text'].encode()).hexdigest()
    state['sources'].append(old)
    from saqr.contracts.research import ResearchDecision
    # Use the production decision validator/applicator, then full review.
    flow._apply_decision(case,state,ResearchDecision.model_validate({'action':'finish','outcome':'ready_for_qualification','rationale':'Keep two potential suppliers for review.','plan':state['plan'],'candidates':[{'name':'Old Studio','website':old['url'],'source_id':old['id'],'passage':old['text'],'summary':'Event photography is stated in the historical source; current service is unconfirmed.','fit':'potential'}]}))
    state=review_saved_state(repo,case,flow,state)
    chosen=next(c for c in state['candidates'] if c['name']=='Old Studio')
    saved=flow.save_candidate(case,**{k:chosen[k] for k in ('source_id','name','website','passage')},handoff_to='qualification',expected_review_fingerprint=state['review_fingerprint'])
    assert source_check(old)['status']=='lead_only' and saved['id']
    return {'individual_source_policy':source_check(old),'whole_research_status':research_view(repo,case)['status'],'stale_candidate_handoff_succeeded':True}
run('F4_stale_candidate_handoff_after_other_candidate_passes',stale_candidate)


def stale_answer(repo):
    case,flow,model,candidate,supplier,question=candidate_with_questions(repo)
    answer=evidence(repo,case,supplier,observed_at='2000-01-01T00:00:00+00:00')
    record_answer(repo,case,question,answer)
    view=research_view(repo,case);q=next(q for q in view['state']['supplier_questions'] if q['id']==question)
    source=next(s for s in view['state']['sources'] if s['id']==answer)
    assert q['answer_supported'] is True and source_check(source)['status']=='needs_refresh'
    return {'question_status':q['status'],'answer_supported':q['answer_supported'],'answer_source_policy':source_check(source)}
run('F5_stale_answer_marked_supported',stale_answer)


def topk(repo):
    idx=SupplierIndex(repo.database);profile(idx)
    idx.publish('photo-hub',document(url='https://many.example.com/',supplier_name='',supplier_website='',text=('photography '*220)+'\n'+('photography '*220+'\n')*70))
    for i in range(7):idx.publish('photo-hub',document(url=f'https://short{i}.example.com/',supplier_name='',supplier_website='',text='photography '+('other services '*150)))
    hits=idx.search('photography',category='Marketing & Media',area='Dubai',fixture=True,limit=8)
    assert len(hits)<8
    return {'matching_documents':8,'requested_distinct_results':8,'returned_distinct_results':len(hits),'urls':[h['url'] for h in hits]}
run('F6_passages_starve_distinct_supplier_results',topk)


def storage(repo):
    idx=SupplierIndex(repo.database);profile(idx)
    limit=repo.database.path.stat().st_size+1000
    cfg=IndexControl(storage_bytes=limit)
    flow=SupplierCollection(repo.database,reader=Reader())
    with patch.object(flow.index,'configuration',return_value=('',cfg)):
        for i in range(30):flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'storage-'+str(i),'fixture':True},actor='review')
    size=repo.database.path.stat().st_size
    assert size>limit
    return {'storage_allowance_bytes':limit,'database_after_queueing_bytes':size,'jobs_started':30,'network_reads':0}
run('F7_job_queue_bypasses_storage_cap',storage)


def withdrawal(repo):
    idx=SupplierIndex(repo.database);p=profile(idx)
    flow=SupplierCollection(repo.database,reader=Reader())
    job=flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'withdrawal','fixture':True},actor='review')
    idx.save_profile({**p,'version':2,'permission':'withdrawn'},actor='review')
    try:flow.step(job['id'])
    except ValueError as exc:error=str(exc)
    else:raise AssertionError('Expected unhandled withdrawal')
    assert flow.job(job['id'])['status']=='queued'
    return {'unhandled_error':error,'job_status_retained':flow.job(job['id'])['status'],'job_reason':flow.job(job['id'])['reason']}
run('F8_withdrawn_source_crashes_worker_without_status',withdrawal)

Path('/tmp/saqr-loophole-review/results.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results,indent=2))
