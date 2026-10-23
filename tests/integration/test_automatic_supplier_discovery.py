from test_market_research_loop import fixture_assessment
"""Recipe-only automatic discovery. All transport is injected and offline."""
import gzip,hashlib,json
from urllib.parse import urlsplit
import pytest
from saqr.contracts.supplier_index import IndexControl,AutomaticDiscovery,CollectionJob
from saqr.storage.supplier_index import SupplierIndex
from saqr.storage.database import read_json,json_text
from saqr.workflows.supplier_collection import SupplierCollection
from saqr.integrations.search.common_crawl_catalogue import COLLECTIONS,catalogue_url
from test_supplier_index import profile

CRAWL='CC-MAIN-2025-01'
STAMP='2025-01-01T00:00:00+00:00'


def test_received_oversized_item_does_not_abandon_other_admitted_archives(repository,monkeypatch):
    flow,fixture,job,_=automatic(repository,monkeypatch)
    original=flow._auto_parse;rejected=[]
    def bounded(work,state,result):
        if work['work_kind']=='archive' and not rejected:
            rejected.append(work['id'])
            raise ValueError('ValueError: Selected archived page exceeds its allowance')
        return original(work,state,result)
    monkeypatch.setattr(flow,'_auto_parse',bounded)
    done=drive(flow,job)
    assert done['status']=='partial' and done['usage']['failures']==1
    assert done['state']['coverage']['failed_content_items']==1
    assert done['state']['coverage']['current_pages']==2
    assert not flow.database.fetch_one("SELECT 1 FROM index_urls WHERE job_id=? AND status IN ('queued','running')",(job['id'],))
    assert len([r for r in flow.database.fetch_all('SELECT * FROM index_requests WHERE job_id=?',(job['id'],)) if r['usage_known']])==len(fixture.calls)


def page(name,links=''):
    host={'Amber':'amber.ae','Acme':'acme.com','Bright':'event-photography-dubai.com'}[name]
    return ('<html><head><title>'+name+'</title><script type="application/ld+json">'+json.dumps({'@type':'Organization','name':name,'url':'https://'+host+'/'})+'</script></head><body><main><h1>'+name+'</h1><p>'+name+' provides event photography serving Dubai. Corporate conferences and evening events are shown in our portfolio. Availability, team size and prices require written confirmation.</p>'+links+'</main></body></html>').encode()


def warc_response(url,body,*,encoding=''):
    payload=b'HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n'+(b'Content-Encoding: gzip\r\n' if encoding else b'')+b'\r\n'+(gzip.compress(body) if encoding else body)
    return gzip.compress(f'WARC/1.0\r\nWARC-Type: response\r\nWARC-Target-URI: {url}\r\nWARC-Date: {STAMP}\r\nContent-Length: {len(payload)}\r\n\r\n'.encode()+payload+b'\r\n\r\n')


class CatalogueFixture:
    def __init__(self):
        self.calls=[];self.pages={'https://amber.ae/':page('Amber'),'https://acme.com/':page('Acme'),'https://event-photography-dubai.com/':page('Bright')}
        self.data={};rows=[]
        for i,(url,body) in enumerate(self.pages.items()):
            filename=f'crawl-data/{CRAWL}/segments/fixture/warc/page-{i}.warc.gz'
            data=warc_response(url,body,encoding='gzip' if i==0 else '')
            self.data['https://data.commoncrawl.org/'+filename]=data
            row={'url':url,'status':'200','mime':'text/html','filename':filename,'offset':'0','length':str(len(data))}
            rows.append(urlsplit(url).hostname.rsplit('.',1)[-1]+','+urlsplit(url).hostname.split('.')[0]+')/ 20250101000000 '+json.dumps(row))
        blocks=[('aa,before)/',rows[:1]),('ae,zeta)/',[]),('com,acme)/',rows[1:]),('net,sentinel)/',[]),('org,sentinel)/',[]),('zz,sentinel)/',[])]
        summary=[];combined=b''
        for key,contents in blocks:
            if not contents:contents=[key+' 20250101000000 '+json.dumps({'status':'404'})]
            data=gzip.compress(('\n'.join(contents)+'\n').encode())
            summary.append(f'{key} 20250101000000\tcdx-00000.gz\t{len(combined)}\t{len(data)}\t1\n');combined+=data
        self.data[catalogue_url(CRAWL)]=''.join(summary).encode()
        self.data[catalogue_url(CRAWL,'cdx-00000.gz')]=combined

    def __call__(self,payload):
        self.calls.append(dict(payload));url=payload['url']
        if payload['kind']=='releases':return {'body':json.dumps([{'id':CRAWL}]).encode(),'headers':{},'status':200}
        if payload['kind']=='robots':return {'body':b'User-agent: *\nAllow: /','headers':{'content-type':'text/plain'},'status':200}
        if payload['kind']=='page':return {'body':self.pages[url],'headers':{'content-type':'text/html'},'status':200}
        body=self.data[url];offset,length=payload['offset'],payload['length']
        return {'body':body[offset:offset+length],'status':206,'headers':{'content-range':f'bytes {offset}-{offset+length-1}/{len(body)}','etag':'"'+hashlib.sha256(body).hexdigest()+'"'}}


def automatic(repository,monkeypatch,*,recipe=None,fetch=None,**limits):
    index=SupplierIndex(repository.database);profile(index,'auto-web',kind='automatic_wider_web',seed_urls=[])
    fixture=fetch or CatalogueFixture();flow=SupplierCollection(repository.database,collection_fetch=fixture)
    config=IndexControl(automatic_discovery=recipe or AutomaticDiscovery(recent_crawls=1,public_site_rule='public_sites_with_exceptions',public_site_basis='Synthetic permitted public sites; no live access authority'))
    monkeypatch.setattr(SupplierIndex,'configuration',lambda *a,**k:('',config))
    job=flow.start({'source_id':'auto-web','mode':'automatic_wider_web','expected_config_id':'','request_key':'auto-fixture','fixture':True,'max_requests':500,'max_bytes':134217728,**limits},actor='test')
    return flow,fixture,job,config


def drive(flow,job,maximum=400):
    for _ in range(maximum):
        job=flow.step(job['id'])
        if job['status'] not in {'queued','running'}:return job
    pytest.fail('Automatic run failed to settle: '+str(job))


def test_recipe_only_selects_archives_and_checks_neutral_suppliers(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch);done=drive(flow,job)
    assert done['status']=='completed',done['reason']
    assert 'archive_manifest' not in {k:v for k,v in done['input'].items() if v}
    assert done['state']['releases']==[CRAWL] and done['state']['selected_captures']
    assert done['state']['coverage']['archived_leads']==3 and done['state']['coverage']['current_pages']==3

    hits=flow.index.search('photography',category='Marketing & Media',area='Dubai',fixture=True)
    assert {h['supplier_name'] for h in hits if not h['archived']}=={'Amber','Acme','Bright'}
    assert all(h['captured_at'].startswith('2025-01-01') for h in hits if h['archived'])
    assert all(h['scope_hint']=='Dubai' and h['discovery']['job_id']==job['id'] for h in hits)
    assert done['usage']['requests']==len(fixture.calls)
    receipts=repository.database.fetch_all('SELECT * FROM index_requests WHERE job_id=?',(job['id'],))
    assert len(receipts)==len(fixture.calls) and all(r['usage_known'] for r in receipts)
    assert done['usage']['bytes']==sum(read_json(r['charged_json'])['bytes'] for r in receipts)
    assert done['usage']['reserved_bytes']==0 and not repository.database.fetch_all('SELECT id FROM cases')


def test_oversized_sampled_catalogue_block_is_explained_without_download(repository,monkeypatch):
    from saqr.integrations.search import common_crawl_catalogue as catalogue
    flow,fixture,job,config=automatic(repository,monkeypatch)
    row=flow.database.fetch_one('SELECT * FROM index_jobs WHERE id=?',(job['id'],))
    from saqr.storage.database import read_json
    state=read_json(row['state_json'])
    work={'work_kind':'sample','request_json':json.dumps({'crawl':CRAWL})}
    with flow.database.transaction() as connection:
        flow._auto_apply(connection,job['id'],state,flow.index.profile('auto-web'),CollectionJob.model_validate(job['input']),work,
            {'part':'cdx-00000.gz','offset':0,'length':catalogue.BLOCK_LIMIT+1},{})
    assert state['coverage']['oversized_catalogue_blocks']==1
    assert 'skipped before admission' in state['coverage']['cutoffs'][0]
    assert not flow.database.fetch_one("SELECT 1 FROM index_urls WHERE job_id=? AND work_kind='cdx'",(job['id'],))


def test_restart_keeps_frozen_selection_and_usage(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch)
    for _ in range(5):job=flow.step(job['id'])
    before=job['usage']['requests'];state=job['state']
    restarted=SupplierCollection(repository.database,collection_fetch=fixture);monkeypatch.setattr(restarted.index,'configuration',lambda *a:('',config))
    done=drive(restarted,job)
    assert done['status']=='completed' and done['usage']['requests']>=before
    assert done['state']['releases']==state['releases'] and done['state']['sampling_seed']==state['sampling_seed']
    assert len(fixture.calls)==done['usage']['requests']


def test_fixture_without_loader_never_falls_back_to_network(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch);flow.collection_fetch=None;done=flow.step(job['id'])
    assert done['status']=='partial' and 'offline' in done['reason']
    assert done['usage']['requests']==0 and not fixture.calls


def test_automatic_inputs_reject_manual_archive_records():
    from saqr.contracts.supplier_index import CollectionJob
    with pytest.raises(ValueError,match='internally'):
        CollectionJob(mode='automatic_wider_web',source_id='auto',expected_config_id='',request_key='bad',archive_manifest=[{'url':'https://data.commoncrawl.org/crawl-data/test/file.gz'}])


def test_pause_during_catalogue_fetch_fences_descendants(repository,monkeypatch):
    fixture=CatalogueFixture();flow,_,job,config=automatic(repository,monkeypatch,fetch=fixture)
    def paused(payload):
        result=fixture(payload);flow.control(job['id'],'pause',actor='test');return result
    flow.collection_fetch=paused;done=flow.step(job['id'])
    assert done['status']=='paused' and not done['state']['releases']
    assert done['usage']['requests']==1 and done['usage']['reserved_bytes']==0
    assert repository.database.fetch_one('SELECT count(*) AS n FROM index_urls WHERE job_id=?',(job['id'],))['n']==1


def test_denied_new_sites_remain_archive_leads(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch,recipe=AutomaticDiscovery(recent_crawls=1));done=drive(flow,job)
    assert done['status']=='partial' and done['state']['coverage']['denied_sources']==3
    assert done['state']['coverage']['archived_leads']==3 and done['state']['coverage']['current_pages']==0
    assert not any(c['kind'] in {'page','robots'} for c in fixture.calls)


def test_metadata_request_exhaustion_is_partial_with_saved_cursor(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch,max_requests=2);done=drive(flow,job)
    assert done['status']=='partial' and 'request allowance' in done['reason']
    assert done['usage']['requests']==2 and done['state']['releases']==[CRAWL] and len(fixture.calls)==2


def test_live_scope_hint_never_becomes_service_area_evidence(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch)
    fixture.pages['https://amber.ae/']=fixture.pages['https://amber.ae/'].replace(b'Dubai',b'London')
    done=drive(flow,job);assert done['status']=='completed'
    hit=next(h for h in flow.index.search('photography',category='Marketing & Media',area='Dubai',fixture=True) if h['url']=='https://amber.ae/' and not h['archived'])
    assert hit['scope_hint']=='Dubai' and not hit['service_area_evidence'] and 'Dubai' not in hit['text']


def test_generated_selection_is_paged_and_has_no_raw_json_duplicates(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch);flow.step(job['id'])
    page=flow.items(job['id'],limit=1)
    assert len(page['items'])==1 and page['total']==2
    assert 'selection' in page['items'][0] and 'request_json' not in page['items'][0]


def test_queue_worker_entry_never_opens_case_model_or_mailbox(tmp_path,monkeypatch,capsys):
    import saqr.worker as worker
    monkeypatch.setenv('SAQR_DATABASE_PATH',str(tmp_path/'offline.db'))
    monkeypatch.setattr(worker,'_open_flow',lambda:pytest.fail('Collection worker cannot open cases/model/mailbox'))
    monkeypatch.setattr(worker.sys if hasattr(worker,'sys') else __import__('sys'),'argv',['saqr-worker','--mode','collection','--queued','--once'])
    worker.run();assert 'idle' in capsys.readouterr().out


def test_unavailable_announced_catalogue_uses_frozen_supported_alternative(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch)
    def fallback(payload):
        if payload['kind']=='releases':
            fixture.calls.append(payload);return {'body':json.dumps([{'id':'CC-MAIN-2025-02'},{'id':CRAWL}]).encode(),'status':200,'headers':{}}
        if 'CC-MAIN-2025-02' in payload['url']:
            fixture.calls.append(payload);return {'body':b'','status':404,'headers':{}}
        return fixture(payload)
    flow.collection_fetch=fallback;done=drive(flow,job)
    assert done['status']=='completed',done['reason']
    assert done['state']['release_candidates']==['CC-MAIN-2025-02',CRAWL]
    assert done['state']['releases']==[CRAWL] and done['state']['coverage']['unavailable_releases']==1


def test_upgrade_021_022_023_twice_and_coordinated_restore_preserve_history(tmp_path):
    from pathlib import Path
    from contextlib import closing
    import shutil
    from saqr.storage.database import Database
    from saqr.storage.repository import CaseRepository
    from conftest import create_case
    from test_supplier_index import document
    migrations=Path(__file__).parents[2]/'backend/migrations';prior=tmp_path/'prior';prior.mkdir()
    for source in migrations.glob('*.sql'):
        if source.name<'022_':shutil.copy(source,prior/source.name)
    db=Database(tmp_path/'old.db',prior);db.migrate();case=create_case(CaseRepository(db))
    shutil.copy(migrations/'022_supplier_index_guards.sql',prior/'022_supplier_index_guards.sql');db.migrate()
    index=SupplierIndex(db);profile(index);document_id=index.publish('photo-hub',document())
    now='2026-10-18T00:00:00+00:00'
    db.execute('INSERT INTO index_jobs VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',('legacy-job','legacy-key','photo-hub',1,'','fixture','test','paused','{"fixture":true}',json_text({'requests':2,'bytes':123,'reserved_bytes':99}),None,None,now,'Old saved job',now,now))
    backup=Database(tmp_path/'restored.db')
    with closing(db.connect()) as source,closing(backup.connect()) as target:source.backup(target)
    for target in [Database(db.path),backup]:
        target.migrate();target.migrate()
        assert CaseRepository(target).require_case(case)['title']=='Test sourcing case'
        assert target.fetch_one('SELECT id FROM index_documents WHERE id=?',(document_id,))
        saved=target.fetch_one("SELECT * FROM index_jobs WHERE id='legacy-job'")
        assert read_json(saved['usage_json'])=={'requests':2,'bytes':123,'reserved_bytes':99}
        assert read_json(saved['state_json'])=={} and saved['status']=='paused'
        assert target.fetch_one('PRAGMA integrity_check')['integrity_check']=='ok'
        assert not target.fetch_all('PRAGMA foreign_key_check')
        assert len(target.fetch_all("SELECT version FROM schema_migrations WHERE version LIKE '023_%'"))==1


def test_automatic_index_reaches_existing_reviewed_qualification_handoff(repository,monkeypatch):
    from conftest import create_case
    from test_owned_research_flow import DubaiPlanner
    from saqr.integrations.search.owned_index import SupplierIndexAdapter
    from saqr.integrations.search.reader import parse_collection_page
    from saqr.workflows.market_research import ResearchFlow
    from saqr.model_service.service import ModelResponse
    collection,fixture,job,config=automatic(repository,monkeypatch);assert drive(collection,job)['status']=='completed'
    class Planner(DubaiPlanner):
        def complete(self,request):
            if request.task=='research_review':return super().complete(request)
            state=json.loads(request.prompt.split('\n',1)[1]);sources=state['sources']
            base={'plan':['Supplier capabilities'],'rationale':'Inspect dated supplier evidence.'}
            current=next((s for s in sources if s['type']=='page' and s.get('supplier_name')),None)
            if not sources:body={**base,'action':'search','query':'photography Dubai'}
            elif not current:body={**base,'action':'read','url':sources[0]['url']}
            else:
                source=current
                body={**base,'action':'finish','outcome':'ready_for_qualification',
                    'coverage':[{'area':'Supplier capabilities','status':'investigated','requirement_keys':['lead_time_days'],'source_ids':[source['id']]}],
                    'candidates':[{'name':source['supplier_name'],'website':source['url'],'source_id':source['id'],'passage':source['text'],'summary':'Photography stated; timing and capacity remain unknown.','fit':'potential'}],
                    'findings':[{'statement':source['text'],'source_id':source['id'],'passage':source['text']}],
                    'open_points':[{'question':'Confirm date and capacity.','owner':'supplier','next_action':'Ask after the buyer supplies a date.'}],'gaps':['Confirm date and capacity.']}
            return ModelResponse(fixture_assessment(body,context if 'context' in locals() else state),'development_replay','fixture','1',1,100,50)
    class Reader:
        def execute(self,kind,*,url,**kwargs):
            parsed=parse_collection_page(fixture.pages[url],url=url,headers={'content-type':'text/html'})
            return {'sources':[{**d,'type':'page'} for d in parsed['documents']],'links':parsed['links'],'credits':0}
    case=create_case(repository);flow=ResearchFlow(repository,Planner(),SupplierIndexAdapter(repository.database,fixture=True),reader=Reader())
    flow.start(case,{'goal':'Find event photography suppliers serving Dubai','location':'Dubai','category_group':'Marketing & Media','depth':'standard','request_key':'automatic-handoff','max_requests':40,'minutes':5})
    done=flow.drive(case);assert done['status']=='ready_for_qualification',json.dumps(done,default=str)
    candidate=done['state']['candidates'][0];source=next(s for s in done['state']['sources'] if s['id']==candidate['source_id'])
    assert source['discovery']['job_id']==job['id'] and source['discovery']['admission_version']
    saved=flow.save_candidate(case,**{k:candidate[k] for k in ['source_id','name','website','passage']},expected_review_fingerprint=done['state']['review_fingerprint'],handoff_to='qualification')
    assert repository.require_supplier(case,saved['id'])['qualification_status']=='unknown'
    assert not repository.database.fetch_all('SELECT id FROM messages')
    from saqr.workflows.market_research import research_view
    config.automatic_discovery.deny_hosts=[urlsplit(candidate['website']).hostname]
    assert research_view(repository,case)['status']=='needs_review'
    with pytest.raises(ValueError,match='review'):
        flow.save_candidate(case,**{k:candidate[k] for k in ['source_id','name','website','passage']},expected_review_fingerprint=done['state']['review_fingerprint'],handoff_to='qualification')
    from test_market_research_loop import install_read_assessment
    install_read_assessment(flow,case,candidate['website'])
    with pytest.raises(ValueError,match='denied'):
        flow._tool('read',{'url':candidate['website']},case)
