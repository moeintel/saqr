from datetime import UTC,datetime,timedelta
import gzip
import json
import pytest
from saqr.storage.supplier_index import SupplierIndex
from saqr.workflows.supplier_collection import SupplierCollection
from saqr.integrations.search.common_crawl import records,archive_url
from saqr.workflows.research_policy import source_check,policy_checks


def profile(index,ident='photo-hub',**changes):
    return index.save_profile({'id':ident,'label':'Synthetic photography source','permission':'permitted',
        'permission_basis':'Synthetic offline fixtures only; no live access permission claimed',
        'kind':'trusted_hub','seed_urls':['https://directory.example.com/'],'fixture':True,**changes},actor='test')


def document(**changes):
    return {'url':'https://studio.example.com/services','title':'Example Studio',
        'text':'Example Studio offers event photography serving Dubai. Date and capacity require confirmation.',
        'supplier_name':'Example Studio','supplier_website':'https://studio.example.com/',
        'captured_at':datetime.now(UTC).isoformat(),'checked_at':datetime.now(UTC).isoformat(),**changes}


def test_public_index_search_scope_and_fixture_isolation(repository):
    index=SupplierIndex(repository.database);profile(index)
    index.publish('photo-hub',document())
    assert not index.search('event photography',category='Marketing & Media',area='Dubai')
    hits=index.search('event photography',category='Marketing & Media',area='Dubai',fixture=True)
    assert len(hits)==1 and hits[0]['usage']=='lead_only'
    assert hits[0]['freshness']=='current_for_purpose'
    assert not index.search('photography',category='Marketing & Media',area='Abu Dhabi',fixture=True)
    assert not index.search('photography',category='End-User IT',area='Dubai',fixture=True)


def test_publication_deduplicates_and_rebuild_matches(repository):
    index=SupplierIndex(repository.database);profile(index)
    doc=document();a=index.publish('photo-hub',doc);b=index.publish('photo-hub',doc)
    assert a==b
    before=index.search('photography',category='Marketing & Media',area='Dubai',fixture=True)
    index.rebuild()
    assert index.search('photography',category='Marketing & Media',area='Dubai',fixture=True)==before
    changed=index.publish('photo-hub',document(text=doc['text']+' Evening work requires written permission.'))
    assert changed!=a and not index.document_current(a,before[0]['content_hash'])
    index.publish('photo-hub',doc)
    assert repository.database.fetch_one('SELECT count(*) AS n FROM index_documents WHERE current=1')['n']==1


def test_source_withdrawal_and_authority_are_enforced(repository):
    index=SupplierIndex(repository.database);p=profile(index)
    with pytest.raises(ValueError,match='authority'):
        index.publish('photo-hub',document(family='issuer'))
    index.publish('photo-hub',document())
    index.save_profile({**p,'version':2,'permission':'withdrawn'},actor='test')
    assert not index.search('photography',category='Marketing & Media',area='Dubai',fixture=True)


def test_identity_and_claims_require_exact_source_support(repository):
    index=SupplierIndex(repository.database);profile(index)
    with pytest.raises(ValueError,match='own website'):
        index.publish('photo-hub',document(supplier_website='https://other.example.com/'))
    with pytest.raises(ValueError,match='exact value'):
        index.publish('photo-hub',document(facts=[{'key':'area','value':'London','passage':'Example Studio offers event photography serving Dubai.'}]))
    assert repository.database.fetch_one('SELECT count(*) AS n FROM index_documents')['n']==0


def test_policy_blocks_very_old_pages_and_wrong_authority():
    source={'type':'page','text':'Example Studio is authorized.','retrieved_at':'2000-01-01T00:00:00+00:00'}
    assert source_check(source)['status']=='needs_refresh'
    source['retrieved_at']=datetime.now(UTC).isoformat()
    assert source_check(source,'authorization')['status']=='wrong_source'
    source['source_family']='issuer'
    assert source_check(source,'authorization',entity='Other Company')['status']=='wrong_subject'
    assert source_check(source,'authorization',entity='Example Studio')['status']=='usable'


def warc(text,url='https://unknown.example.com/services'):
    body=text.encode()
    return (f'WARC/1.0\r\nWARC-Type: conversion\r\nWARC-Target-URI: {url}\r\nWARC-Date: 2025-01-01T00:00:00+00:00\r\nContent-Length: {len(body)}\r\n\r\n'.encode()+body+b'\r\n\r\n')


def test_archive_processes_content_and_preserves_original_date():
    raw=gzip.compress(warc('Unfamiliar Studio provides event photography serving Dubai.'))
    result=list(records(raw,terms=['photography']))
    assert len(result)==1 and result[0]['archived']
    assert result[0]['captured_at'].startswith('2025-01-01')
    assert 'checked_at' not in result[0]
    assert not list(records(raw,terms=['microscope']))
    with pytest.raises(ValueError):list(records(raw,terms=['photography'],max_expanded=10))
    with pytest.raises(ValueError):archive_url('https://example.com/archive')


class Reader:
    def __init__(self):self.calls=[];self.fail=False
    def execute(self,kind,*,url):
        self.calls.append((kind,url))
        if kind=='robots':return {'sources':[{'text':'User-agent: *\nAllow: /'}]}
        if self.fail:raise ValueError('Injected read failure')
        return {'sources':[{'url':url,'title':'Source directory','text':'A permitted fixture directory lists photography suppliers in Dubai.'}],
            'links':['https://unfamiliar.example.com/services'] if 'directory' in url else []}


def test_collection_fixture_route_checkpoint_and_restart(repository):
    index=SupplierIndex(repository.database);profile(index)
    reader=Reader();flow=SupplierCollection(repository.database,reader=reader)
    job=flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'fixture-job','fixture':True},actor='test')
    assert flow.start(job['input'],actor='test')['id']==job['id']
    first=flow.step(job['id'])
    assert first['usage']['published']==1 and first['usage']['bytes']>0
    restarted=SupplierCollection(repository.database,reader=reader)
    second=restarted.step(job['id'])
    assert second['usage']['published']==2
    assert restarted.step(job['id'])['status']=='completed'
    assert index.snapshot()['fixture_documents']==2
    assert index.snapshot()['documents']==0


def test_archive_collection_finds_domains_outside_hub_network(repository):
    index=SupplierIndex(repository.database)
    profile(index,'open-archive',kind='wider_web_archive',seed_urls=[])
    raw=warc('Unknown Supplier provides event photography in Dubai.')
    flow=SupplierCollection(repository.database,archive_fetch=lambda entry,**_:raw)
    job=flow.start({'source_id':'open-archive','expected_config_id':'','request_key':'archive-job','fixture':True,
        'archive_manifest':[{'url':'https://data.commoncrawl.org/crawl-data/CC-MAIN-test/record.warc.gz'}]},actor='test')
    result=flow.step(job['id'])
    assert result['usage']['published']==1
    hit=index.search('photography',category='Marketing & Media',area='Dubai',fixture=True)[0]
    assert hit['route']=='wider_web_archive' and hit['freshness']=='historical'


def test_collection_blocks_live_and_changed_config(repository):
    index=SupplierIndex(repository.database);profile(index,fixture=False)
    flow=SupplierCollection(repository.database,reader=Reader())
    with pytest.raises(ValueError,match='disabled'):
        flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'live-job'},actor='test')
    with pytest.raises(ValueError,match='configuration changed'):
        flow.start({'source_id':'photo-hub','expected_config_id':'different','request_key':'live-job'},actor='test')


def test_failed_collection_keeps_reserved_usage(repository):
    index=SupplierIndex(repository.database);profile(index)
    reader=Reader();reader.fail=True;flow=SupplierCollection(repository.database,reader=reader)
    job=flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'failed-job','fixture':True},actor='test')
    result=flow.step(job['id'])
    assert result['status']=='partial' and result['usage']['reserved_bytes']>0
    assert result['usage']['published']==0


def test_pause_inflight_fences_publication(repository):
    index=SupplierIndex(repository.database);profile(index)
    reader=Reader();flow=SupplierCollection(repository.database,reader=reader)
    job=flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'paused-job','fixture':True},actor='test')
    original=reader.execute
    def paused(kind,**kwargs):
        if kind=='read':flow.control(job['id'],'pause',actor='test')
        return original(kind,**kwargs)
    reader.execute=paused
    assert flow.step(job['id'])['status']=='paused'
    assert index.snapshot()['fixture_documents']==0


def test_archive_partial_preserves_valid_records_and_known_usage(repository):
    index=SupplierIndex(repository.database)
    profile(index,'open-archive',kind='wider_web_archive',seed_urls=[])
    raw=warc('Unknown Supplier offers event photography serving Dubai.')+b'broken record\r\n'
    flow=SupplierCollection(repository.database,archive_fetch=lambda *a,**k:raw)
    job=flow.start({'source_id':'open-archive','expected_config_id':'','request_key':'partial-archive','fixture':True,
        'archive_manifest':[{'url':'https://data.commoncrawl.org/crawl-data/CC-MAIN-test/sample.wet.gz'}]},actor='test')
    done=flow.step(job['id'])
    assert done['status']=='partial' and done['usage']['published']==1
    assert done['usage']['bytes']==len(raw) and done['usage']['reserved_bytes']==0 and done['usage']['failures']==1
    hit=index.search('photography',category='Marketing & Media',area='Dubai',fixture=True)[0]
    assert hit['archive_content_hash'] and hit['parent_url'].endswith('sample.wet.gz')


def test_expired_collection_lease_fences_late_publication(repository):
    index=SupplierIndex(repository.database);profile(index)
    reader=Reader();flow=SupplierCollection(repository.database,reader=reader)
    job=flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'expired-lease','fixture':True},actor='test')
    original=reader.execute
    def expired(kind,**kwargs):
        if kind=='read':repository.database.execute("UPDATE index_jobs SET lease_until='2000-01-01' WHERE id=?",(job['id'],))
        return original(kind,**kwargs)
    reader.execute=expired
    assert flow.step(job['id'])['status']=='partial'
    assert not index.snapshot()['fixture_documents']


def test_collection_increase_preserves_usage_deadline_and_original_input(repository):
    index=SupplierIndex(repository.database);profile(index)
    flow=SupplierCollection(repository.database,reader=Reader())
    job=flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'increase-job','fixture':True},actor='test')
    first=flow.step(job['id'])
    increased=flow.control(job['id'],'increase',actor='test',reason='Review requires more admitted supplier pages',max_requests=120)
    assert increased['usage']['requests']==first['usage']['requests']
    assert increased['deadline']==job['deadline'] and increased['input']==job['input']
    assert increased['usage']['limits']['max_requests']==120
    assert flow.start(job['input'],actor='test')['id']==job['id']


def test_archive_manifest_rejects_ambiguous_ranges():
    from saqr.contracts.supplier_index import CollectionJob
    from pydantic import ValidationError
    with pytest.raises(ValidationError):CollectionJob(source_id='archive',expected_config_id='',request_key='bad',archive_manifest=[{'url':'https://data.commoncrawl.org/crawl-data/test/file.gz','offset':0}])


def test_additive_migration_and_consistent_backup_restore(tmp_path):
    from pathlib import Path
    from contextlib import closing
    import shutil
    from saqr.storage.database import Database
    from saqr.storage.repository import CaseRepository
    from conftest import create_case
    migrations=Path(__file__).parents[2]/'backend/migrations'
    prior=tmp_path/'prior';prior.mkdir()
    for source in migrations.glob('*.sql'):
        if source.name<'021_':shutil.copy(source,prior/source.name)
    old=Database(tmp_path/'previous.db',migrations_path=prior);old.migrate()
    case=create_case(CaseRepository(old))
    backup=Database(tmp_path/'backup.db',migrations_path=prior)
    with closing(old.connect()) as source,closing(backup.connect()) as target:source.backup(target)
    updated=Database(old.path);updated.migrate();updated.migrate()
    assert CaseRepository(updated).require_case(case)['title']=='Test sourcing case'
    index=SupplierIndex(updated);profile(index);index.publish('photo-hub',document())
    assert index.search('photography',category='Marketing & Media',area='Dubai',fixture=True)
    assert backup.fetch_one('SELECT id FROM cases WHERE id=?',(case,))
    assert not backup.fetch_one("SELECT name FROM sqlite_master WHERE name='index_documents'")
    assert updated.fetch_one('PRAGMA integrity_check')['integrity_check']=='ok'


def test_window_allowance_is_shared_across_new_jobs(repository,monkeypatch):
    from saqr.contracts.supplier_index import IndexControl
    index=SupplierIndex(repository.database);profile(index)
    reader=Reader();reader.fail=True;flow=SupplierCollection(repository.database,reader=reader)
    monkeypatch.setattr(flow.index,'configuration',lambda *a:('',IndexControl(window_bytes=1000000)))
    def start(key):return flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':key,'fixture':True},actor='test')
    first=flow.step(start('window-first')['id'])
    assert first['usage']['reserved_bytes']>0
    repository.database.execute("UPDATE index_origins SET next_at='2000-01-01'")
    reader.calls.clear()
    second=flow.step(start('window-second')['id'])
    assert second['status']=='partial' and not reader.calls
    assert second['usage']['requests']==0


def test_hub_drift_quarantines_records_and_links(repository):
    index=SupplierIndex(repository.database);profile(index,required_markers=['Reviewed directory heading'])
    flow=SupplierCollection(repository.database,reader=Reader())
    job=flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'drift-job','fixture':True},actor='test')
    done=flow.step(job['id'])
    assert done['status']=='partial' and 'quarantined' in done['reason']
    assert not index.snapshot()['fixture_documents']
    assert repository.database.fetch_one('SELECT count(*) AS n FROM index_urls')['n']==1


def test_hub_duplicates_and_unsafe_links_never_expand_frontier(repository):
    index=SupplierIndex(repository.database);profile(index)
    reader=Reader();original=reader.execute
    def misleading(kind,**kwargs):
        result=original(kind,**kwargs)
        if kind=='read':result['links']=['http://127.0.0.1/private','https://unfamiliar.example.com/services','https://unfamiliar.example.com/services']
        return result
    reader.execute=misleading;flow=SupplierCollection(repository.database,reader=reader)
    job=flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'links-job','fixture':True},actor='test')
    flow.step(job['id'])
    assert repository.database.fetch_one('SELECT count(*) AS n FROM index_urls')['n']==2


def test_cached_robots_delay_and_retry_after_apply_to_shared_origin(repository):
    import httpx
    index=SupplierIndex(repository.database);profile(index)
    reader=Reader();original=reader.execute
    def delayed(kind,**kwargs):
        if kind=='robots':return {'sources':[{'text':'User-agent: *\nAllow: /\nCrawl-delay: 30'}]}
        return original(kind,**kwargs)
    reader.execute=delayed;flow=SupplierCollection(repository.database,reader=reader)
    job=flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'delay-job','fixture':True},actor='test')
    flow.step(job['id'])
    origin=repository.database.fetch_one("SELECT * FROM index_origins WHERE origin='fixture:https://directory.example.com'")
    assert datetime.fromisoformat(origin['next_at'])>datetime.now(UTC)+timedelta(seconds=25)
    repository.database.execute("UPDATE index_origins SET next_at='2000-01-01'")
    reader.execute=lambda *a,**k:(_ for _ in ()).throw(httpx.HTTPStatusError('429 Too Many Requests',request=httpx.Request('GET','https://directory.example.com/'),response=httpx.Response(429,headers={'Retry-After':'120'})))
    next_job=flow.start({'source_id':'photo-hub','expected_config_id':'','request_key':'retry-after-job','fixture':True},actor='test')
    done=flow.step(next_job['id'])
    assert done['status']=='partial'
    origin=repository.database.fetch_one("SELECT * FROM index_origins WHERE origin='fixture:https://directory.example.com'")
    assert datetime.fromisoformat(origin['next_at'])>datetime.now(UTC)+timedelta(seconds=110)
    resumed=flow.control(next_job['id'],'resume',actor='test')
    assert flow.step(resumed['id'])['usage']==resumed['usage']


def test_clock_rollback_cannot_make_a_future_check_current(repository,monkeypatch):
    import saqr.storage.supplier_index as native
    index=SupplierIndex(repository.database);profile(index);doc=document();ident=index.publish('photo-hub',doc)
    checked=datetime.fromisoformat(doc['checked_at'])
    class Earlier(datetime):
        @classmethod
        def now(cls,tz=None):return (checked-timedelta(minutes=1)).astimezone(tz)
    monkeypatch.setattr(native,'datetime',Earlier)
    keyword=index.search('photography',category='Marketing & Media',area='Dubai',fixture=True)
    inventory=index.inventory(category='Marketing & Media',area='Dubai',fixture=True)
    assert keyword[0]['freshness']==inventory[0]['freshness']=='needs_refresh'
    assert not index.document_current(ident,keyword[0]['content_hash'],require_current_check=True)
