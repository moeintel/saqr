import json,threading
import pytest
from saqr.storage.database import read_json
from test_automatic_supplier_discovery import automatic,drive,CatalogueFixture


def test_uncertain_request_keeps_reservation_and_charges_window(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch);config.window_requests=1
    def fail(_):raise TimeoutError('Injected uncertain catalogue request')
    flow.collection_fetch=fail;done=flow.step(job['id'])
    assert done['status']=='partial' and done['usage']['reserved_bytes']==524288 and done['usage']['requests']==1
    row=repository.database.fetch_one('SELECT * FROM index_requests WHERE job_id=?',(job['id'],))
    assert row['status']=='uncertain' and not row['usage_known']
    next_job=flow.start({**job['input'],'request_key':'second-window-job'},actor='test');flow.collection_fetch=fixture
    second=flow.step(next_job['id'])
    assert second['status']=='partial' and second['usage']['requests']==0 and not fixture.calls


def test_two_workers_cannot_dispatch_the_same_work(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch)
    entered=threading.Event();release=threading.Event();errors=[]
    def held(payload):
        entered.set();assert release.wait(5);return fixture(payload)
    flow.collection_fetch=held
    def execute():
        try:flow.step(job['id'])
        except Exception as exc:errors.append(exc)
    thread=threading.Thread(target=execute);thread.start();assert entered.wait(5)
    other=flow.step(job['id']);assert other['status']=='running' and other['usage']['requests']==1
    release.set();thread.join(5)
    assert not errors and len(fixture.calls)==1
    assert repository.database.fetch_one('SELECT count(*) AS n FROM index_requests')['n']==1


def test_shared_budget_is_reserved_before_a_second_job_runs(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch);config.window_requests=1
    # Distinct fixture accounts let the shared window ledger (rather than the
    # new one-active-item-per-account guard) decide this concurrency case.
    second=flow.start({**job['input'],'request_key':'second-concurrent'},actor='other-test')
    entered=threading.Event();release=threading.Event()
    def held(payload):entered.set();assert release.wait(5);return fixture(payload)
    flow.collection_fetch=held
    thread=threading.Thread(target=lambda:flow.step(job['id']));thread.start();assert entered.wait(5)
    rejected=flow.step(second['id']);release.set();thread.join(5)
    assert rejected['status']=='partial' and rejected['usage']['requests']==0 and len(fixture.calls)==1


def test_late_lease_settles_received_bytes_but_discards_publication(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch)
    def expired(payload):
        result=fixture(payload);repository.database.execute("UPDATE index_jobs SET lease_until='2000-01-01' WHERE id=?",(job['id'],));return result
    flow.collection_fetch=expired;done=flow.step(job['id'])
    assert done['status']=='partial' and done['usage']['bytes']>0 and done['usage']['reserved_bytes']==0
    assert not done['state']['releases']
    receipt=repository.database.fetch_one('SELECT status,usage_known FROM index_requests')
    assert receipt['status']=='received' and receipt['usage_known']


def test_changed_range_is_rejected_without_inventing_usage(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch)
    flow.step(job['id'])
    def wrong(payload):
        result=fixture(payload);result['headers']['content-range']='bytes 4-9/10';return result
    flow.collection_fetch=wrong;done=flow.step(job['id'])
    assert done['status']=='partial' and 'Range differs' in done['reason']
    assert done['usage']['requests']==2 and done['usage']['reserved_bytes']==0
    assert not done['state']['catalogues']


def test_cache_preserves_dates_and_avoids_duplicate_archive_fetches(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch);first=drive(flow,job)
    assert first['status']=='completed' and first['usage'].get('cache_hits',0)>0
    archive_calls=sum(c['kind']=='archive' for c in fixture.calls)
    new=flow.start({**job['input'],'request_key':'cached-rerun'},actor='test');done=drive(flow,new)
    assert done['status']=='completed' and sum(c['kind']=='archive' for c in fixture.calls)==archive_calls
    assert done['state']['coverage']['new_companies']==0
    assert done['usage']['cache_hits']>0 and done['usage']['reserved_bytes']==0
    paths=list((repository.database.path.parent/'supplier-index-cache').glob('*.json'))
    assert sum(p.stat().st_size for p in paths)<=config.automatic_discovery.cache_bytes


def test_stage_exhaustion_does_not_spend_another_stages_allocation(repository,monkeypatch):
    from saqr.contracts.supplier_index import AutomaticDiscovery
    recipe=AutomaticDiscovery(recent_crawls=1,catalogue_bytes=1024,public_site_rule='public_sites_with_exceptions',public_site_basis='Synthetic offline source policy')
    flow,fixture,job,config=automatic(repository,monkeypatch,recipe=recipe);done=drive(flow,job)
    assert done['status']=='partial'
    assert done['usage'].get('stages',{}).get('catalogue',{}).get('bytes',0)<=1024
    assert done['usage']['requests']==0 and not fixture.calls
    assert done['state']['coverage']['cutoffs']
    assert not any(c['kind']=='archive' for c in fixture.calls)


def test_read_only_selection_exposes_settled_and_uncertain_receipts(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch);flow.step(job['id'])
    item=flow.items(job['id'])['items'][0]
    assert item['receipt_count']==1 and item['receipts'][0]['usage_known']
    assert item['receipts'][0]['charged']['bytes']>0
    assert not item['receipt_history_limited']
    from saqr.integrations.search.owned_index import SupplierIndexAdapter
    result=SupplierIndexAdapter(repository.database,fixture=True).execute('search',query='photography')
    assert result['coverage']['recent_collection']['job_id']==job['id']
    assert result['coverage']['recent_collection']['usage']['requests']==1


@pytest.mark.parametrize('kind,action',[('archive','pause'),('page','stop'),('archive','configuration'),('page','withdraw')])
def test_inflight_content_result_keeps_usage_without_late_publication(repository,monkeypatch,kind,action):
    flow,fixture,job,config=automatic(repository,monkeypatch);before=[]
    def changed(payload):
        result=fixture(payload)
        if payload['kind']==kind and not before:
            before.append(repository.database.fetch_one('SELECT count(*) AS n FROM index_documents')['n'])
            if action in {'pause','stop'}:flow.control(job['id'],action,actor='test')
            elif action=='configuration':monkeypatch.setattr(flow.index,'configuration',lambda *a:('changed',config))
            else:
                source=flow.index.profile('auto-web').model_dump();flow.index.save_profile({**source,'version':2,'permission':'withdrawn'},actor='test')
        return result
    flow.collection_fetch=changed;done=drive(flow,job)
    assert before and done['status'] in {'paused','stopped','partial'}
    assert repository.database.fetch_one('SELECT count(*) AS n FROM index_documents')['n']==before[0]
    assert done['usage']['reserved_bytes']==0 and done['usage']['bytes']>0
    receipt=repository.database.fetch_one('SELECT usage_known,status FROM index_requests ORDER BY rowid DESC LIMIT 1')
    assert receipt['usage_known'] and receipt['status']=='received'


def test_invalid_capture_block_cannot_poison_reusable_cache(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch);corrupted=[]
    def invalid(payload):
        result=fixture(payload)
        if payload['kind']=='cdx' and not corrupted:
            corrupted.append(True);result['body']=b'x'*len(result['body'])
        return result
    flow.collection_fetch=invalid;first=drive(flow,job)
    assert corrupted and first['status']=='partial'
    assert first['usage']['reserved_bytes']==0
    flow.collection_fetch=fixture
    second=flow.start({**job['input'],'request_key':'retry-valid-block'},actor='test');done=drive(flow,second)
    assert done['status']=='completed',done['reason']
    assert done['state']['coverage']['archived_leads']==3


def test_changed_public_rule_revokes_current_index_reuse(repository,monkeypatch):
    flow,fixture,job,config=automatic(repository,monkeypatch);assert drive(flow,job)['status']=='completed'
    hits=flow.index.search('photography',category='Marketing & Media',area='Dubai',fixture=True)
    current=next(h for h in hits if not h['archived'] and h['supplier_name']=='Acme')
    assert flow.index.document_current(current['id'],current['content_hash'],require_current_check=True)
    config.automatic_discovery.deny_hosts=['acme.com']
    assert not flow.index.document_current(current['id'],current['content_hash'],require_current_check=True)
    after=flow.index.search('photography',category='Marketing & Media',area='Dubai',fixture=True)
    assert all(h['freshness']!='current_for_purpose' for h in after if h['url']=='https://acme.com/')
    with pytest.raises(ValueError,match='denied'):flow.index.public_admission('https://acme.com/',fixture=True)
