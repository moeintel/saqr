"""Final cleanup regressions. Network remains blocked by the repository fixture."""
import json
import pytest
from saqr.contracts.supplier_index import IndexControl,AutomaticDiscovery,CollectionJob
from saqr.storage.database import json_text,utc_now,read_json
from saqr.storage.supplier_index import SupplierIndex
from saqr.workflows.supplier_collection import SupplierCollection,later
from test_supplier_index import profile
from test_automatic_supplier_discovery import automatic,drive,CatalogueFixture


def test_explicit_job_domain_and_page_caps_override_recipe(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch,max_domains=1,max_pages_per_domain=1)
    assert job['state']['recipe']['companies']==1 and job['state']['recipe']['pages_per_company']==1
    done=drive(flow,job)
    assert done['status']=='completed' and done['state']['coverage']['current_pages']==1
    rows=repository.database.fetch_all("SELECT request_json FROM index_urls WHERE job_id=? AND work_kind='page'",(job['id'],))
    assert len(rows)==1
    state=done['state'];target=next(p['url'] for p in fixture.calls if p['kind']=='page')
    with repository.database.transaction() as connection:
        flow._auto_enqueue(connection,job['id'],state,'page',target+'another',{},20)
    assert repository.database.fetch_one("SELECT count(*) AS n FROM index_urls WHERE job_id=? AND work_kind='page'",(job['id'],))['n']==1
    assert 'Per-company page allowance reached' in state['coverage']['cutoffs']


def test_queue_skips_waiting_jobs_and_finishes_expired_or_empty_jobs(repository,monkeypatch):
    flow,fixture,first,config=automatic(repository,monkeypatch)
    second=flow.start({**first['input'],'request_key':'next-ready-job'},actor='test')
    repository.database.execute('UPDATE index_urls SET due_at=? WHERE job_id=?',(later(600),first['id']))
    assert flow.next_job(fixture=True)==second['id']
    repository.database.execute('UPDATE index_jobs SET deadline=? WHERE id=?',('2000-01-01',first['id']))
    assert flow.next_job(fixture=True)==first['id']
    assert flow.step(first['id'])['status']=='partial'
    repository.database.execute("UPDATE index_urls SET status='inspected' WHERE job_id=?",(second['id'],))
    assert flow.next_job(fixture=True)==second['id']


def test_saved_live_manual_archive_is_fenced_without_dispatch(repository,monkeypatch):
    index=SupplierIndex(repository.database);profile(index,'retired-web',kind='wider_web_archive',fixture=False,seed_urls=[])
    config=IndexControl(enabled=True,collection=True,live_approved=True,permission_basis='Synthetic permission only',budget_window='test',maintenance_budget_aed='10',request_cost_aed='.001',mib_cost_aed='.001')
    monkeypatch.setattr(SupplierIndex,'configuration',lambda *a,**k:('',config))
    entry={'url':'https://data.commoncrawl.org/crawl-data/test/file.warc.gz','offset':0,'length':100}
    spec=CollectionJob(source_id='retired-web',expected_config_id='',request_key='old-live-work',archive_manifest=[entry]);now=utc_now()
    with repository.database.transaction() as c:
        c.execute('INSERT INTO index_jobs VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',('old-live','old-live-work','retired-web',1,'','test','test','queued',json_text(spec.model_dump()),json_text({'requests':0,'bytes':0,'reserved_bytes':0,'elapsed_seconds':0}),None,None,later(120),'Historical work',now,now,'{}'))
        SupplierCollection._enqueue(c,'old-live',entry['url'],'',0,entry)
    calls=[];flow=SupplierCollection(repository.database,archive_fetch=lambda *a,**k:calls.append(True))
    done=flow.step('old-live');assert done['status']=='partial' and 'retired' in done['reason']
    assert not calls and done['usage']['requests']==0 and done['input']['archive_manifest']==[entry]
    with pytest.raises(ValueError,match='retired'):flow.control('old-live','resume',actor='test')
    with pytest.raises(ValueError,match='offline'):flow.start(spec.model_dump(),actor='test')


def test_known_rate_limit_is_receipted_and_only_explicitly_retried(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch);flow.step(job['id']);limited=[]
    def throttle(payload):
        if payload['kind']=='summary' and not limited:
            limited.append(True);return {'status':429,'headers':{'retry-after':'7'},'body':b''}
        return fixture(payload)
    flow.collection_fetch=throttle;done=flow.step(job['id'])
    assert done['status']=='partial' and '429' in done['reason'] and done['usage']['reserved_bytes']==0
    row=repository.database.fetch_one('SELECT * FROM index_requests ORDER BY rowid DESC LIMIT 1')
    assert row['usage_known'] and read_json(row['charged_json'])['status']==429
    count=done['usage']['requests'];assert flow.step(job['id'])['usage']['requests']==count
    flow.control(job['id'],'resume',actor='test')
    repository.database.execute("UPDATE index_origins SET next_at='2000-01-01'")
    assert drive(flow,job)['status']=='completed'


def test_impossible_range_size_is_rejected_with_known_usage(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch);flow.step(job['id'])
    def bad_size(payload):
        result=fixture(payload);result['headers']['content-range']='bytes 0-0/0';return result
    flow.collection_fetch=bad_size;done=flow.step(job['id'])
    assert done['status']=='partial' and 'declared source size' in done['reason']
    assert done['usage']['reserved_bytes']==0 and done['usage']['requests']==2


def test_corrupt_cache_recovers_and_lowered_quota_evicts_only_derived_data(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch);assert drive(flow,job)['status']=='completed'
    folder=repository.database.path.parent/'supplier-index-cache'
    for path in folder.glob('*.json'):path.write_text('{corrupt cache')
    retry=flow.start({**job['input'],'request_key':'recover-cache'},actor='test')
    assert drive(flow,retry)['status']=='completed'
    documents=repository.database.fetch_one('SELECT count(*) AS n FROM index_documents')['n']
    config.automatic_discovery.cache_bytes=0
    fresh=flow.start({**job['input'],'request_key':'cache-disabled'},actor='test')
    assert drive(flow,fresh)['status']=='completed'
    assert not list(folder.glob('*.json'))
    assert repository.database.fetch_one('SELECT count(*) AS n FROM index_documents')['n']==documents


def test_named_idn_permissions_match_ascii_discovery_urls(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch,recipe=AutomaticDiscovery(recent_crawls=1))
    source=profile(flow.index,'unicode-hub',seed_urls=['https://bücher.com/'])
    state=job['state']
    with repository.database.transaction() as connection:
        assert flow._auto_admit_site(flow.index.profile('auto-web'),state,'https://xn--bcher-kva.com/',{'hub_profile':'unicode-hub','hub_version':1},connection).id=='unicode-hub'
    assert flow.index.public_admission('https://xn--bcher-kva.com/',source_id='unicode-hub',fixture=True)
