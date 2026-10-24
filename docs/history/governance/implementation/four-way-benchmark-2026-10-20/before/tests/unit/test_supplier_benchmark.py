"""Benchmark tools preserve native evidence and do not invent relevance labels."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
import pytest

sys.path.insert(0,str(Path(__file__).parents[2]/'evaluations/research'))
import benchmark
import benchmark_metrics
import benchmark_timing
import reranking as native
from test_reranking import hybrid, Scorer
from test_reranking_evaluation import frozen
from test_hybrid_retrieval import build, OWNER


def template():return json.loads((benchmark.HERE/'benchmark-templates/intake.json').read_text())


def test_empty_template_reports_real_missing_inputs_without_fake_rows():
    data=template(); result=benchmark.check(data)
    assert not result['errors'] and result['counts']==dict.fromkeys(('requests','suppliers','evidence','judgments','reviewers'),0)
    assert 'No saved supplier evidence supplied' in result['gaps']
    assert result['independent_labels_verified'] is result['native_permissions_verified'] is result['promoted'] is False


def intake():
    data=template(); data['reuse_basis']='Human permitted benchmark test input'
    data['requests']=[{'request_id':'q','original_request':'Event photography','request_origin':'actual','family_id':'family','near_duplicate_group':'duplicate','split':'dev','location':'Dubai','must_haves':['photo']}]
    data['suppliers']=[{'supplier_id':'s','supplier_name':'Supplied company','data_class':'recorded'}]
    data['evidence']=[{'evidence_id':'e','supplier_id':'s','native_source_id':'native','pool':'public_index','original_reference':'https://supplier.invalid/photo','reuse_basis':'Permitted test','data_class':'recorded'}]
    data['reviewers']=[{'reviewer_id':'human'}]
    data['judgments']=[{'request_id':'q','supplier_id':'s','pool':'public_index','relevance_0_to_3':None,'reviewer_id':'human','reason':'Unknown','supporting_evidence_refs':['e']}]
    return data


def test_unknown_grade_omitted_and_zero_preserved():
    data=intake(); result=benchmark.labels(data)
    assert result['queries'][0]['judgments']['public_index']=={}
    data['judgments'][0]['relevance_0_to_3']=0
    assert benchmark.labels(data)['queries'][0]['judgments']['public_index']=={'s':0}
    assert not result['label_provenance']['independent']


def test_full_buying_need_preserved_without_silently_rewriting_query():
    data=intake();r=data['requests'][0]
    r.update(search_query='camera crew Dubai',query_confirmed=True,deliverables=['edited gallery'],exclusions=['no video-only'],budget_aed='4500.00')
    q=benchmark.labels(data)['queries'][0]
    assert q['text']=='camera crew Dubai' and q['request_context']['original_request']=='Event photography'
    assert q['request_context']['deliverables']==['edited gallery']
    assert q['request_context']['budget_aed']=='4500.00' and 'known_good_suppliers' not in q['request_context']


def test_review_context_cannot_drift_from_frozen_buyer_conditions(hybrid,repository):
    case,data=frozen(repository,hybrid)
    data['queries'][0]['request_context']={'deliverables':['edited gallery'],'exclusions':['no video-only']}
    pack,key=benchmark.review_pack(repository.database.path,data,OWNER,case,41)
    item=next(i for i in pack['items'] if i['buying_need'])
    assert item['buying_need']['deliverables']==['edited gallery']
    item['buying_need']['exclusions']=[]
    with pytest.raises(ValueError,match='buying-need conditions changed'):
        benchmark.apply_reviews(pack,key,data)


@pytest.mark.parametrize('fault',['bool_grade','split','duplicate_id','wrong_evidence','wrong_pool','numeric_budget','invalid_query'])
def test_invalid_or_leaking_preparation_data_rejected(fault):
    data=intake()
    if fault=='bool_grade':data['judgments'][0]['relevance_0_to_3']=True
    if fault=='split':data['requests'].append({**data['requests'][0],'request_id':'other','split':'test'})
    if fault=='duplicate_id':data['suppliers'].append(deepcopy(data['suppliers'][0]))
    if fault=='wrong_evidence':data['judgments'][0]['supporting_evidence_refs']=['absent']
    if fault=='wrong_pool':data['evidence'].append({**data['evidence'][0],'evidence_id':'other','pool':'internal_directory'})
    if fault=='numeric_budget':data['requests'][0]['budget_aed']=4500.0
    if fault=='invalid_query':data['requests'][0]['search_query']=123
    assert benchmark.check(data)['errors']
    with pytest.raises(ValueError):benchmark.labels(data)


def test_private_paths_and_no_overwrite(tmp_path):
    with pytest.raises(ValueError,match='Git'):benchmark.private_path(Path(__file__).parents[2]/'private.json')
    p=tmp_path/'private.json'; benchmark.save(p,{'unknown':None})
    assert p.stat().st_mode&0o777==0o600
    with pytest.raises(FileExistsError):benchmark.save(p,{})


def test_inventory_is_readonly_and_does_not_certify_recorded_labels(repository):
    before=hashlib.sha256(repository.database.path.read_bytes()).hexdigest()
    report=benchmark.inventory(repository.database.path)
    assert report['source_opened_readonly'] and not report['case_reuse_authorized']
    assert hashlib.sha256(repository.database.path.read_bytes()).hexdigest()==before
    assert report['counts']['directory_records']==0


def test_snapshot_preserves_source_and_checkpointed_backup(hybrid,repository,tmp_path):
    frozen(repository,hybrid); original=repository.database.path
    result=benchmark.backup(original,tmp_path/'copy.db')
    with benchmark.readonly(tmp_path/'copy.db') as c:
        assert c.execute('SELECT count(*) FROM cases').fetchone()[0]==1
        with pytest.raises(Exception):c.execute('DELETE FROM cases')
    assert result['app_migrated_or_modified'] is False
    with pytest.raises(ValueError):benchmark.backup(original,tmp_path/'copy.db')


def test_blinded_review_roundtrip_unknown_and_source_binding(hybrid,repository):
    case,labels=frozen(repository,hybrid)
    # Existing grades must never be exposed to the assessor.
    pack,key=benchmark.review_pack(repository.database.path,labels,OWNER,case,41)
    assert pack['items'] and all(i['relevance_0_to_3'] is None for i in pack['items'])
    assert '"score":' not in json.dumps(pack) and '"bm25_rank":' not in json.dumps(pack)
    draft=deepcopy(labels)
    for q in draft['queries']:q['judgments']={p:{} for p in benchmark.POOLS}
    first=pack['items'][0]; first.update(relevance_0_to_3=0,reviewer_id='human',reviewed_at='2026-10-20',reason='Reviewed poor match')
    result=benchmark.apply_reviews(pack,key,draft); binding=key[first['review_id']]
    assert next(q for q in result['queries'] if q['id']==binding['request_id'])['judgments'][binding['pool']][binding['supplier_id']]==0
    assert sum(len(v) for q in result['queries'] for v in q['judgments'].values())==1
    changed=deepcopy(pack);changed['items'][0]['sources'][0]['text']+=' changed'
    with pytest.raises(ValueError,match='evidence changed'):benchmark.apply_reviews(changed,key,draft)
    first['relevance_0_to_3']=3
    with pytest.raises(ValueError,match='adjudication'):benchmark.apply_reviews(pack,key,result)


def test_review_native_case_revocation_stops_before_sources(hybrid,repository,monkeypatch):
    case,labels=frozen(repository,hybrid)
    repository.database.execute('DELETE FROM case_access WHERE case_id=?',(case,))
    monkeypatch.setattr('saqr.storage.directory.InternalDirectory.research_inventory',lambda *a,**k:pytest.fail('Read before native access'))
    with pytest.raises(PermissionError):benchmark.review_pack(repository.database.path,labels,OWNER,case,41)


def test_equal_window_control_and_real_comparison_diagnostics(hybrid,repository):
    case,labels=frozen(repository,hybrid); scorer=Scorer()
    assert build(hybrid)[0]['status']=='completed'
    assert build(hybrid,'internal_directory',case_id=case)[0]['status']=='completed'
    report=native.evaluate(repository.database.path,labels,scorer.manifest.model_dump(),case_id=case,actor=OWNER,
        scorer=scorer,encoder=hybrid[2],embedding_manifest=hybrid[1].manifest.model_dump(),floor=.5)
    assert not report['unavailable']
    assert {r['method'] for r in report['rows']}>=set(native.METHODS)
    assert 'hybrid_vs_window_lexical' in report['benchmark']['comparisons']
    assert all(r['diagnostics']['internal_directory']['collection_judgments_complete'] for r in report['rows'])
    assert report['original_snapshot_unchanged'] and not report['promoted']


def test_isolated_bm25_never_loads_optional_models(hybrid,repository,monkeypatch):
    case,labels=frozen(repository,hybrid)
    def forbidden(*a,**k):pytest.fail('BM25 loaded a model')
    monkeypatch.setattr(native,'local_reranker',forbidden);monkeypatch.setattr(native,'LocalEncoder',forbidden);monkeypatch.setattr(native,'PassageTokenizer',forbidden)
    report=native.evaluate(repository.database.path,labels,Scorer().manifest.model_dump(),case_id=case,actor=OWNER,only_method='A_current_bm25')
    assert len(report['rows'])==len(report['isolated_query_timings'])==1
    assert report['assessment']['gaps']==['Isolated timing is not a quality comparison']


def test_duplicate_pages_and_unjudged_collection_not_hidden():
    sources=[{'id':'a'},{'id':'b'},{'id':'c'}];mapping={'a':{'supplier_id':'one'},'b':{'supplier_id':'one'},'c':{'supplier_id':'two'}}
    r=benchmark_metrics.delivery_diagnostics(sources, sources[:1], [], {'one':3},mapping,{'one','two'})
    assert r['distinct_suppliers_returned']==2 and r['duplicate_supplier_slots']==1
    assert r['unjudged_eligible_suppliers']==['two'] and not r['collection_judgments_complete']
    assert r['useful_suppliers_lost_at_context_delivery']==['one']


def test_timing_summary_preserves_failed_and_unavailable_runs():
    runs=[{'method':'D','status':'completed','warm_samples':[{'search_delivery_ms':10}], 'fallbacks':[{}], 'unavailable':[{}]},
          {'method':'D','status':'timeout'}]
    result=benchmark_timing.summarize(runs)['D']
    assert result['warm_samples']==0 and result['raw_warm_samples']==1 and result['failed_or_timed_out_processes']==1
    assert result['p95_search_delivery_ms'] is None
    assert result['fallback_collections']==result['unavailable_passes']==1


def test_native_case_scope_cannot_be_invented_by_a_label_file(hybrid,repository):
    case,labels=frozen(repository,hybrid)
    repository.database.execute("UPDATE cases SET jurisdiction='UAE' WHERE id=?",(case,))
    with pytest.raises(ValueError,match='scope needs explicit'):
        native.evaluate(repository.database.path,labels,Scorer().manifest.model_dump(),case_id=case,actor=OWNER,only_method='A_current_bm25')
    with pytest.raises(ValueError,match='scope needs explicit'):
        benchmark.review_pack(repository.database.path,labels,OWNER,case,41)


def test_warm_repeats_preserve_first_pass_and_one_native_copy(hybrid,repository):
    case,labels=frozen(repository,hybrid)
    report=native.evaluate(repository.database.path,labels,Scorer().manifest.model_dump(),case_id=case,actor=OWNER,
        only_method='A_current_bm25',timing_repeats=3)
    assert [r['pass_index'] for r in report['isolated_query_timings']]==[0,1,2]
    assert report['original_snapshot_unchanged']
    with pytest.raises(ValueError,match='isolated timing'):
        native.evaluate(repository.database.path,labels,Scorer().manifest.model_dump(),case_id=case,actor=OWNER,timing_repeats=2)


def test_native_semantic_permission_error_never_becomes_a_fallback(hybrid,repository,monkeypatch):
    case,labels=frozen(repository,hybrid)
    def revoked(*a,**k):raise PermissionError('native access revoked')
    monkeypatch.setattr('saqr.storage.vector_index.VectorIndex.rank',revoked)
    with pytest.raises(PermissionError,match='native access revoked'):
        native.evaluate(repository.database.path,labels,Scorer().manifest.model_dump(),case_id=case,actor=OWNER,
            scorer=Scorer(),encoder=hybrid[2],embedding_manifest=hybrid[1].manifest.model_dump(),only_method='D_hybrid_common')
