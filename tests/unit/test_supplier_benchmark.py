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
import benchmark_compare
import reranking as native
from test_reranking import hybrid, Scorer
from test_reranking_evaluation import frozen
from test_hybrid_retrieval import build, OWNER


def model_inputs():
    root=Path(__file__).parents[2]/'config'
    return [json.loads((root/name).read_text()) for name in
            ('reranking-tinybert.example.json','reranking.example.json','retrieval.example.json')]


def test_hybrid_timing_encodes_the_query_once_for_both_collections(hybrid,repository,monkeypatch):
    case,data=frozen(repository,hybrid)
    assert build(hybrid)[0]['status']=='completed'
    assert build(hybrid,'internal_directory',case_id=case)[0]['status']=='completed'
    calls=[];original=hybrid[2].embed
    def encode(windows):
        calls.append(windows);return original(windows)
    monkeypatch.setattr(hybrid[2],'embed',encode)
    result=native.evaluate(repository.database.path,data,Scorer().manifest.model_dump(),case_id=case,actor=OWNER,
        encoder=hybrid[2],embedding_manifest=hybrid[1].manifest.model_dump(),passage_tokenizer=Scorer(),
        floor=.5,only_method='D_hybrid_common')
    assert not result['unavailable'] and len(calls)==1


def test_timing_worker_does_not_round_up_requested_executions(hybrid,repository,tmp_path):
    from types import SimpleNamespace
    case,data=frozen(repository,hybrid)
    for n in range(2):
        q=deepcopy(data['queries'][0]);q.update(id='extra'+str(n),family_id='extra'+str(n),near_duplicate_group='extra'+str(n),text='Dubai event photography '+str(n));data['queries'].append(q)
    labels=benchmark.save(tmp_path/'labels.json',data)
    args=SimpleNamespace(labels=str(labels),snapshot=str(repository.database.path),manifest=str(Path(__file__).parents[2]/'config/reranking-tinybert.example.json'),embedding_manifest=None,method='A_current_bm25',case_id=case,actor=OWNER,floor=None,executions=1)
    result=benchmark_timing.worker(args)
    assert len(result['first_pass'])==3 and len(result['warm_samples'])==1


def test_timed_hybrid_discards_a_late_query_encoder(hybrid,repository,monkeypatch):
    case,data=frozen(repository,hybrid);clock=[0.]
    assert build(hybrid)[0]['status']=='completed'
    assert build(hybrid,'internal_directory',case_id=case)[0]['status']=='completed'
    original=hybrid[2].embed
    def late(windows):
        values=original(windows);clock[0]+=6;return values
    monkeypatch.setattr(native,'monotonic',lambda:clock[0]);monkeypatch.setattr(hybrid[2],'embed',late)
    monkeypatch.setattr(native.VectorIndex,'rank',lambda *a,**k:([],{}))
    result=native.evaluate(repository.database.path,data,Scorer().manifest.model_dump(),case_id=case,actor=OWNER,
        encoder=hybrid[2],embedding_manifest=hybrid[1].manifest.model_dump(),passage_tokenizer=Scorer(),floor=.5,only_method='D_hybrid_common')
    assert result['unavailable'] and not result['isolated_query_timings']
    assert result['failed_query_timings']


def test_invented_evidence_excerpt_is_an_input_error_not_a_search_miss(hybrid,repository):
    case,data=frozen(repository,hybrid);data['queries'][0]['evidence'][0]['passage']='Invented excerpt absent from the original source'
    with pytest.raises(ValueError,match='exact.*source|source.*exact'):
        native.evaluate(repository.database.path,data,Scorer().manifest.model_dump(),case_id=case,actor=OWNER,only_method='A_current_bm25')


def test_native_evaluation_reuses_finite_readonly_snapshot_backup(hybrid,repository,monkeypatch):
    case,data=frozen(repository,hybrid);calls=[];original=benchmark.backup
    def backup(*a,**kw):calls.append(kw);return original(*a,**kw)
    monkeypatch.setattr(benchmark,'backup',backup)
    native.evaluate(repository.database.path,data,Scorer().manifest.model_dump(),case_id=case,actor=OWNER,only_method='A_current_bm25')
    assert len(calls)==1


@pytest.mark.parametrize('fault',['critical_string','unknown_supplier','blank_query','nonfinite_context','evidence_mapping','duplicate_evidence','malformed_query'])
def test_invalid_native_labels_fail_before_model_dispatch(hybrid,repository,fault):
    _,data=frozen(repository,hybrid);q=data['queries'][0]
    if fault=='critical_string':q['evidence'][0]['critical']='false'
    if fault=='unknown_supplier':q['judgments']['public_index']['not-mapped']=3
    if fault=='blank_query':q['text']='  '
    if fault=='nonfinite_context':q['request_context']={'budget':float('nan')}
    if fault=='evidence_mapping':q['evidence'][0]['source_id']='not-mapped'
    if fault=='duplicate_evidence':q['evidence'].append(deepcopy(q['evidence'][0]))
    if fault=='malformed_query':data['queries'][0]=[]
    with pytest.raises(ValueError):native.validate(data)


@pytest.mark.parametrize('raw',['{"duplicate":1,"duplicate":2}','{"x":NaN}','{"x":Infinity}'])
def test_ambiguous_json_inputs_are_rejected(tmp_path,raw):
    path=tmp_path/'invalid.json';path.write_text(raw)
    with pytest.raises(ValueError):benchmark.load(path)


def test_query_encoder_revocation_stops_before_result_publication(hybrid,repository,monkeypatch):
    case,data=frozen(repository,hybrid)
    assert build(hybrid)[0]['status']=='completed'
    assert build(hybrid,'internal_directory',case_id=case)[0]['status']=='completed'
    original=hybrid[2].embed
    # The evaluator's private copy is the authority; mutate the copy at its encoder boundary.
    guard=native.FrozenWork.guard
    def changed(work,**kw):
        if getattr(changed,'revoke',False):work.db.execute('DELETE FROM case_access WHERE case_id=?',(case,))
        return guard(work,**kw)
    def encode(windows):
        result=original(windows);changed.revoke=True;return result
    monkeypatch.setattr(hybrid[2],'embed',encode);monkeypatch.setattr(native.FrozenWork,'guard',changed)
    with pytest.raises(PermissionError):
        native.evaluate(repository.database.path,data,Scorer().manifest.model_dump(),case_id=case,actor=OWNER,
            encoder=hybrid[2],embedding_manifest=hybrid[1].manifest.model_dump(),passage_tokenizer=Scorer(),floor=.5,only_method='D_hybrid_common')


@pytest.mark.parametrize('mutation',["UPDATE cases SET status='stopped' WHERE id=?","UPDATE cases SET jurisdiction='Other' WHERE id=?","UPDATE cases SET active_requirement_version=99 WHERE id=?"])
def test_frozen_guard_rechecks_case_not_only_corpus_revisions(hybrid,repository,mutation):
    case,_=frozen(repository,hybrid);work=native.FrozenWork(repository.database,OWNER,case)
    repository.database.execute(mutation,(case,))
    with pytest.raises(PermissionError,match='case/configuration'):work.guard()


def test_expired_worker_budget_stops_before_optional_models(hybrid,repository,tmp_path,monkeypatch):
    from types import SimpleNamespace
    case,data=frozen(repository,hybrid);p=benchmark.save(tmp_path/'labels.json',data)
    def forbidden(*a,**k):pytest.fail('Loaded scorer after original worker deadline')
    monkeypatch.setattr('saqr.model_service.reranking.local_reranker',forbidden)
    args=SimpleNamespace(labels=str(p),manifest=str(Path(__file__).parents[2]/'config/reranking-tinybert.example.json'),embedding_manifest=None,method='E_hybrid_reranked',deadline=0.,seconds=1)
    with pytest.raises(TimeoutError,match='Original timing worker'):benchmark_timing.worker(args)


def four_way_fixture(repository,hybrid):
    case,data=frozen(repository,hybrid); data['primary_base']='hybrid'
    assert build(hybrid)[0]['status']=='completed'
    assert build(hybrid,'internal_directory',case_id=case)[0]['status']=='completed'
    tiny,mini,_=model_inputs(); em=hybrid[1].manifest.model_dump()
    def evaluator(snapshot,labels,manifest,**kw):
        scorer=Scorer();scorer.manifest=native.RerankerManifest.model_validate(manifest)
        return native.evaluate(snapshot,labels,manifest,scorer=scorer,encoder=hybrid[2],**kw)
    def run(**kw):
        return benchmark_compare.run(repository.database.path,data,tiny,mini,em,case_id=case,actor=OWNER,
            floor=.5,evaluator=evaluator,**kw)
    return data,run


def test_four_way_native_roundtrip_freezes_both_models_and_no_promotion(hybrid,repository):
    data,run=four_way_fixture(repository,hybrid)
    result=run(); calibration=benchmark_compare.freeze(result,'none')
    assert set(result['arms'])=={'bm25','hybrid','hybrid_tinybert','hybrid_minilm'}
    assert set(result['arms'].values())<={r['method'] for r in result['rows']}
    assert 'minilm_vs_hybrid' in result['comparisons']['comparisons']
    assert result['minilm_minus_tinybert']['ndcg_at_8']['families']==1
    assert not result['promoted'] and result['runtime_controls']['reranking']=='off'
    assert result['scorer_reports']['tinybert']['candidate_inputs']==result['scorer_reports']['minilm']['candidate_inputs']
    data['split']='test'; heldout=run(calibration=calibration)
    assert heldout['preferred_candidate']=='none' and not heldout['promoted']
    changed=deepcopy(calibration);changed['scorers']['minilm']['manifest_digest']='changed'
    with pytest.raises(ValueError,match='Freeze'):run(calibration=changed)
    with pytest.raises(ValueError,match='Freeze both'):run()
    changed=deepcopy(calibration);changed['identity']['actor']='different'
    with pytest.raises(ValueError,match='Freeze both'):run(calibration=changed)
    changed=deepcopy(calibration);changed['preferred_candidate']='minilm'
    with pytest.raises(ValueError,match='candidate decision'):run(calibration=changed)
    with pytest.raises(ValueError,match='development-only'):benchmark_compare.freeze(heldout,'tinybert')


@pytest.mark.parametrize('change',['candidate','base_delivery','duplicate'])
def test_unmatched_or_duplicate_model_results_rejected(hybrid,repository,change):
    data,run=four_way_fixture(repository,hybrid); result=run(); reports=result['scorer_reports']
    if change=='candidate': reports['minilm']['candidate_inputs'][0]['pairs_hash']='different'
    if change=='base_delivery':
        next(r for r in reports['minilm']['rows'] if r['method']=='D_hybrid_common')['context_native_ids']=[]
    if change=='duplicate':reports['tinybert']['rows'].append(deepcopy(next(r for r in reports['tinybert']['rows'] if r['method']=='E_hybrid_reranked')))
    with pytest.raises(ValueError,match='Unmatched|base delivery|Duplicate'):
        benchmark_compare.report_rows(reports,data)


def test_swapped_models_or_changed_tokenizer_are_not_a_fair_comparison():
    tiny,mini,_=model_inputs()
    with pytest.raises(ValueError,match='declared pinned'):benchmark_compare.scorer_manifests(mini,tiny)
    mini['reranking']['manifest']['files']['tokenizer.json']='0'*64
    with pytest.raises(ValueError,match='exact checked-in reviewed'):benchmark_compare.scorer_manifests(tiny,mini)


def test_unapproved_same_family_weights_rejected_before_execution():
    tiny,mini,_=model_inputs();tiny['reranking']['manifest']['files']['onnx/model.onnx']='0'*64
    with pytest.raises(ValueError,match='exact checked-in reviewed'):
        benchmark_compare.scorer_manifests(tiny,mini)


def test_timing_reserves_before_dispatch_and_retains_interruption(hybrid,repository,tmp_path,monkeypatch):
    case,labels=frozen(repository,hybrid);tiny,_,_=model_inputs()
    lab=benchmark.save(tmp_path/'labels.json',labels);model=benchmark.save(tmp_path/'model.json',tiny);out=tmp_path/'timing.json'
    monkeypatch.setattr(sys,'argv',['timing','--snapshot',str(repository.database.path),'--labels',str(lab),
        '--manifest',str(model),'--case-id',case,'--actor',OWNER,'--method','A_current_bm25',
        '--executions','0','--fresh-processes','0','--output',str(out)])
    def interrupted(*a,**k):
        saved=benchmark.load(out)
        assert saved['results'][-1]['status']=='running' and 'uncertain' in saved['results'][-1]['work_usage']
        raise KeyboardInterrupt
    monkeypatch.setattr(benchmark_timing.subprocess,'run',interrupted)
    with pytest.raises(KeyboardInterrupt):benchmark_timing.main()
    saved=benchmark.load(out)
    assert saved['status']=='partial' and saved['results'][0]['status']=='interrupted'
    assert saved['summary']['A_current_bm25']['p95_search_delivery_ms'] is None


def test_missing_both_query_rows_cannot_disappear_from_comparison():
    result=benchmark_metrics.paired([], 'base','candidate','ndcg_at_8',[{'id':'missing','family_id':'family'}])
    assert result['families']==0 and len(result['unavailable_query_pools'])==2


def test_one_model_fallback_does_not_discredit_the_other_model_or_hybrid(hybrid,repository):
    data,run=four_way_fixture(repository,hybrid);result=run()
    receipts=[{'base':'hybrid','method':'M_hybrid_reranked','receipt':{'actual_stage':'fallback'}}]
    specs=[('tiny','D_hybrid_common','E_hybrid_reranked','ndcg_at_8',.03),
           ('mini','D_hybrid_common','M_hybrid_reranked','ndcg_at_8',.03)]
    out=benchmark_metrics.comparisons(data,result['rows'],receipts,{},specs=specs)
    assert not any('fallback' in gap for gap in out['comparisons']['tiny']['gaps'])
    assert any('fallback' in gap for gap in out['comparisons']['mini']['gaps'])
    assert out['fallback_collections']==1


def test_timing_arms_and_summary_keep_the_two_scorers_separate():
    from types import SimpleNamespace
    root=Path(__file__).parents[2]/'config'
    args=SimpleNamespace(manifest=str(root/'reranking-tinybert.example.json'),minilm_manifest=str(root/'reranking.example.json'),embedding_manifest='encoder',method=None,floor=.5)
    arms=benchmark_timing.timing_arms(args)
    assert len(arms)==4 and arms[2][2]!=arms[3][2] and arms[2][1]==arms[3][1]
    results=[{'method':'E_hybrid_reranked','arm':name,'status':state,'warm_samples':[{'search_delivery_ms':ms}]} for name,state,ms in
             [('hybrid_tinybert','completed',20),('hybrid_minilm','degraded',1000)]]
    summary=benchmark_timing.summarize(results)
    assert summary['hybrid_tinybert']['p95_search_delivery_ms']==20
    assert summary['hybrid_minilm']['p95_search_delivery_ms'] is None
    args.method='E_hybrid_reranked'
    with pytest.raises(ValueError,match='single-scorer'):benchmark_timing.timing_arms(args)


def test_report_checkpoint_is_atomic_private_and_rejects_nonfinite(tmp_path):
    target=benchmark.save(tmp_path/'report.json',{'status':'running'})
    with pytest.raises(ValueError):benchmark.replace_saved(target,{'value':float('nan')})
    assert benchmark.load(target)=={'status':'running'}
    benchmark.replace_saved(target,{'status':'completed'})
    assert benchmark.load(target)=={'status':'completed'} and target.stat().st_mode&0o777==0o600
    link=tmp_path/'link.json';link.symlink_to(target)
    with pytest.raises(ValueError,match='symlink'):benchmark.replace_saved(link,{})
    assert not list(tmp_path.glob('.saqr-report-*'))


def template():return json.loads((benchmark.HERE/'benchmark-templates/intake.json').read_text())


def test_empty_template_reports_real_missing_inputs_without_fake_rows():
    data=template(); result=benchmark.check(data)
    assert not result['errors'] and result['counts']==dict.fromkeys(('requests','suppliers','evidence','judgments','reviewers'),0)
    assert 'No saved supplier evidence supplied' in result['gaps']
    assert result['independent_labels_verified'] is result['native_permissions_verified'] is result['promoted'] is False


def test_r6_intake_requires_abu_dhabi_and_preserves_quote_trigger():
    data = json.loads((benchmark.HERE / 'benchmark-templates/r6-scholar/intake.json').read_text())
    assert benchmark.check(data)['template_structurally_valid']
    data['requests'] = [{
        'request_id': 'r6-1', 'family_id': 'r6-family', 'near_duplicate_group': 'r6-family',
        'split': 'dev', 'original_request': 'Source two R6 Scholar arms',
        'location': 'Abu Dhabi', 'order_quantity': 2,
        'delivery_and_commissioning_window': '42 days from purchase order receipt',
    }]
    result = benchmark.labels(data)
    assert result['benchmark_scope'] == benchmark.R6_SCOPE
    assert result['queries'][0]['request_context']['delivery_and_commissioning_window'] == '42 days from purchase order receipt'
    data['requests'][0]['location'] = 'Dubai'
    with pytest.raises(ValueError, match='Abu Dhabi scope'):
        benchmark.labels(data)


def test_r6_labels_cannot_run_against_the_legacy_native_snapshot(hybrid, repository):
    case, labels = frozen(repository, hybrid)
    labels['benchmark_scope'] = benchmark.R6_SCOPE
    for query in labels['queries']:
        query['request_context'] = {'location': 'Abu Dhabi'}
    with pytest.raises(ValueError, match='Frozen index scope'):
        native.evaluate(repository.database.path, labels, Scorer().manifest.model_dump(),
                        case_id=case, actor=OWNER, only_method='A_current_bm25')
    with pytest.raises(ValueError, match='Frozen index scope'):
        benchmark.review_pack(repository.database.path, labels, OWNER, case, 41)


def test_r6_snapshot_delivers_native_sources_to_review_and_bm25(hybrid, repository):
    from saqr.controls.access import AccessService
    from saqr.storage.database import json_text, read_json
    from saqr.storage.supplier_index import SupplierIndex
    from test_supplier_index import document, profile

    db, _, _, config_id = hybrid
    scope = benchmark.R6_SCOPE
    index_scope = {key: scope[key] for key in ('category', 'area', 'language')}
    index_scope['purchase'] = scope['service']
    config = read_json(db.fetch_one('SELECT config_json FROM operating_config_versions WHERE id=?', (config_id,))['config_json'])
    config['integrations']['supplier_index'] = index_scope
    db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?', (json_text(config), config_id))
    case = repository.create_case(title='R6 Scholar fixture', description='Offline native-scope check',
        category=scope['category'], jurisdiction=scope['area'], language=scope['language'],
        mandate={'allowed_actions': [], 'purchase_authority': False}, completion={}, requirements=[],
        unresolved=[], data_label='development_fixture')
    AccessService(db).grant_case(OWNER, case, 'owner', granted_by='offline-test')
    index = SupplierIndex(db)
    profile(index, 'r6-hub', **index_scope)
    index.publish('r6-hub', document(url='https://robotics.example.com/catalog', title='Fixture Robotics',
        supplier_name='Fixture Robotics', supplier_website='https://robotics.example.com/',
        text='Fixture Robotics supplies R6 Scholar robot arms with commissioning in Abu Dhabi.'))
    native_id = db.fetch_one("SELECT id FROM index_documents WHERE source_id='r6-hub'")['id']
    labels = {
        'schema_version': 'native-reranking-v1', 'reuse_basis': 'Fictional offline test only',
        'primary_base': 'bm25', 'split': 'dev', 'benchmark_scope': scope,
        'sources': {native_id: {'supplier_id': 'r6-test', 'pool': 'public_index'}},
        'queries': [{'id': 'r6', 'family_id': 'r6', 'near_duplicate_group': 'r6', 'split': 'dev',
                     'text': 'R6 Scholar robot arms', 'request_context': {'location': 'Abu Dhabi'},
                     'judgments': {'internal_directory': {}, 'public_index': {'r6-test': 3}}}],
    }
    pack, _ = benchmark.review_pack(db.path, labels, OWNER, case, 41)
    assert [item['sources'][0]['native_source_id'] for item in pack['items']] == [native_id]
    report = native.evaluate(db.path, labels, Scorer().manifest.model_dump(), case_id=case, actor=OWNER,
                             only_method='A_current_bm25')
    assert any(native_id in row['tool_native_ids'] for row in report['rows'])
    assert report['original_snapshot_unchanged'] and not report['promoted']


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
    assert report['candidate_ceilings']==[] and report['rows'][0]['context_evidence_recall'] is None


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
