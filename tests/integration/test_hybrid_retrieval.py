"""Control proofs use an injected deterministic encoder, not quality labels."""
from datetime import UTC, datetime, timedelta
from pathlib import Path
import hashlib
import json
import re
import time
import pytest
from saqr.contracts.retrieval import RetrievalControl
from saqr.controls.access import AccessService
from saqr.controls.settings import SettingsService
from saqr.integrations.search.owned_index import SupplierIndexAdapter
from saqr.model_service.embeddings import EncoderUnavailable, vector_bytes
from saqr.storage.database import json_text, read_json
from saqr.storage.directory import InternalDirectory
from saqr.storage.supplier_index import SupplierIndex
from saqr.storage.vector_index import VectorIndex, source_id, binding
from saqr.workflows.embedding_build import EmbeddingBuilds
from saqr.workflows.hybrid_retrieval import HybridRetrieval, fuse
from saqr.workflows.research_retrieval import select_passages
from test_supplier_index import profile, document
from test_internal_directory import other
OWNER='principal_development_owner'

class FixtureEncoder:
    def __init__(self,manifest):self.manifest=manifest;self.calls=[]
    def windows(self,text,limit=100000):
        offsets=[m.span() for m in re.finditer(r'\S+',text)];result=[]
        for i in range(0,len(offsets),188):
            end=min(i+220,len(offsets));a,b=offsets[i][0],offsets[end-1][1];piece=text[a:b]
            result.append({'start':a,'end':b,'text':piece,'tokens':end-i+2,'hash':hashlib.sha256(f'{a}:{b}:{piece}'.encode()).hexdigest()})
            if len(result)>limit:raise EncoderUnavailable('Fixture query/window limit')
            if end==len(offsets):break
        return result
    def embed(self,windows):
        self.calls.append([w['text'] for w in windows])
        return [[1.,0.]+[0.]*382 if re.search(r'photo|camera|shutter',w['text'],re.I) else [0.,1.]+[0.]*382 for w in windows]

@pytest.fixture
def hybrid(repository):
    db=repository.database;AccessService(db).ensure_development_principal();SettingsService(db,{'category':'Marketing & Media','jurisdiction':'Dubai','primary_language':'en'}).ensure_initial_config(OWNER)
    row=db.fetch_one("SELECT * FROM operating_config_versions WHERE status='active'");config=read_json(row['config_json'])
    r=json.loads((Path(__file__).parents[2]/'config/retrieval.example.json').read_text());r['manifest'].update(id='fixture-encoder',fixture=True,runtime_versions={})
    r.update(mode='hybrid',min_similarity=.5,context_policy='retrieval_windows');config['retrieval']=r
    db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',(json_text(config),row['id']))
    control=RetrievalControl.model_validate(r);encoder=FixtureEncoder(control.manifest)
    index=SupplierIndex(db);profile(index);index.publish('photo-hub',document(text='Example Studio offers event photography.'))
    index.publish('photo-hub',document(url='https://camera.example.com/services',supplier_name='Shutter Studio',supplier_website='https://camera.example.com/',text='Shutter Studio provides camera crew coverage.'))
    return db,control,encoder,row['id']

def build(hybrid,pool='public_index',**changes):
    db,_,encoder,config_id=hybrid;flow=EmbeddingBuilds(db,encoder=encoder)
    job=flow.start({'expected_config_id':config_id,'request_key':'build-'+pool,'pool':pool,'fixture':True,**changes},actor=OWNER)
    for _ in range(100):
        if flow.step(job['id'])['status'] not in {'queued','running'}:break
    return flow.get(job['id'],actor=OWNER),flow

def search(hybrid,query='photography',**changes):
    db,control,encoder,_=hybrid;control=control.model_copy(update=changes);adapter=SupplierIndexAdapter(db,fixture=True)
    lexical=adapter.execute('search',query=query,limit=20,full_text=True)['sources']
    return HybridRetrieval(db,control,fixture=True,encoder=encoder).pool('public_index',query,lexical,adapter.inventory)

def test_build_semantic_miss_and_exact_source_windows(hybrid):
    job,_=build(hybrid);assert job['status']=='completed',job
    assert job['state']['published_sources']==2 and job['usage']['encoded_windows']==2
    hits,r=search(hybrid);assert r['actual_method']=='hybrid' and len(r['lexical'])==1 and len(r['vector'])==len(hits)==2
    assert all(s['text'][s['retrieval_passage']['start']:s['retrieval_passage']['end']]==s['retrieval_passage']['text'] for s in hits)

def test_missing_partial_corrupt_cache_falls_back_whole_pool(hybrid):
    assert search(hybrid)[1]['fallback_reason'];build(hybrid);db=hybrid[0]
    db.execute('DELETE FROM public_passage_vectors WHERE document_id=(SELECT document_id FROM public_passage_vectors LIMIT 1)')
    hits,r=search(hybrid);assert r['actual_method']=='bm25' and len(hits)==1 and not r['vector']
    build(hybrid,request_key='repair');db.execute('UPDATE public_passage_vectors SET vector=?',(b'\0'*1536,))
    assert search(hybrid)[1]['actual_method']=='bm25'

def test_multibatch_repeated_text_atomic_publication_and_reuse(hybrid):
    db=hybrid[0];SupplierIndex(db).publish('photo-hub',document(text='Example Studio '+('photography and conditions '*350)+'Tail exception.'))
    job,_=build(hybrid,batch_size=1);assert job['status']=='completed',job
    assert job['usage']['encoded_windows']>3 and not db.fetch_all('SELECT * FROM public_passage_vectors WHERE published=0')
    reused,_=build(hybrid,request_key='reuse');assert reused['usage']['encoded_windows']==0 and reused['usage']['reused_windows']>=job['usage']['encoded_windows']

def test_unfinished_source_and_scope_cutoff_cannot_claim_coverage(hybrid):
    db,_,encoder,config_id=hybrid;SupplierIndex(db).publish('photo-hub',document(text='Example Studio '+'photography '*800))
    flow=EmbeddingBuilds(db,encoder=encoder);job=flow.start({'expected_config_id':config_id,'request_key':'partial','pool':'public_index','fixture':True,'batch_size':1},actor=OWNER)
    flow.step(job['id']);assert not db.fetch_all('SELECT * FROM public_passage_vectors WHERE chunk_count>1 AND published=1')
    flow.control(job['id'],'stop',actor=OWNER);assert flow.step(job['id'])['status']=='stopped'
    limited,_=build(hybrid,max_sources=1);assert limited['status']=='partial' and limited['state']['cutoff']
    assert search(hybrid)[1]['actual_method']=='bm25'

def test_deadline_control_retains_original_limits(hybrid):
    db,_,encoder,config_id=hybrid;flow=EmbeddingBuilds(db,encoder=encoder)
    job=flow.start({'expected_config_id':config_id,'request_key':'pause','pool':'public_index','fixture':True},actor=OWNER)
    assert flow.control(job['id'],'pause',actor=OWNER)['deadline']==job['deadline']==flow.control(job['id'],'resume',actor=OWNER)['deadline']
    db.execute('UPDATE embedding_builds SET deadline=? WHERE id=?',((datetime.now(UTC)-timedelta(seconds=1)).isoformat(),job['id']))
    assert flow.step(job['id'])['status']=='expired'
    with pytest.raises(ValueError):flow.control(job['id'],'resume',actor=OWNER)

@pytest.mark.parametrize('change',['deadline','source','access'])
def test_late_encoding_is_charged_but_not_published(hybrid,change):
    db,_,encoder,_=hybrid;original=encoder.embed
    def late(w):
        result=original(w)
        if change=='deadline':db.execute('UPDATE embedding_builds SET deadline=?',((datetime.now(UTC)-timedelta(seconds=1)).isoformat(),))
        elif change=='source':db.execute('UPDATE index_documents SET current=0')
        else:db.execute("DELETE FROM workspace_roles WHERE principal_id=? AND role='operator'",(OWNER,))
        return result
    encoder.embed=late
    if change=='access':
        flow=EmbeddingBuilds(db,encoder=encoder);job=flow.start({'expected_config_id':hybrid[3],'request_key':'access','pool':'public_index','fixture':True},actor=OWNER);flow.step(job['id'])
        saved=db.fetch_one('SELECT * FROM embedding_builds WHERE id=?',(job['id'],));assert saved['status']=='needs_review' and read_json(saved['usage_json'])['encoded_windows']>0
    else:
        job,_=build(hybrid);assert job['status'] in {'expired','needs_review'} and job['usage']['encoded_windows']>0
    assert not db.fetch_all('SELECT * FROM public_passage_vectors')

def test_idempotency_immutable_manifest_and_status_owner(hybrid):
    job,flow=build(hybrid);assert flow.start(job['input'],actor=OWNER)['id']==job['id']
    with pytest.raises(ValueError):flow.start({**job['input'],'max_sources':1},actor=OWNER)
    with hybrid[0].transaction() as c:
        with pytest.raises(ValueError):VectorIndex(hybrid[0]).register(c,hybrid[1].manifest.model_copy(update={'revision':'0'*40}))
    with pytest.raises(PermissionError):flow.get(job['id'],actor=other(hybrid[0]).principal_id)
    hybrid[0].execute("UPDATE principals SET status='disabled' WHERE id=?",(OWNER,))
    with pytest.raises(PermissionError):flow.get(job['id'],actor=OWNER)

def test_fixture_encoder_cannot_touch_recorded_data(hybrid):
    db,control,encoder,config_id=hybrid
    with pytest.raises(ValueError,match='fixture encoder'):EmbeddingBuilds(db,encoder=encoder).start({'expected_config_id':config_id,'request_key':'recorded','pool':'public_index'},actor=OWNER)
    hits,r=HybridRetrieval(db,control,fixture=False,encoder=encoder).pool('public_index','photo',[],lambda:[])
    assert not hits and 'promotion' in r['fallback_reason']

def test_permissions_before_blob_loading_scoring_and_topk(hybrid):
    db,control,encoder,_=hybrid;directory=InternalDirectory(db,OWNER)
    visible=directory.save({'kind':'Suppliers','data_label':'development_fixture','fields':{'Supplier ID':'VISIBLE','Supplier Name':'Visible camera studio','Products or Services':'Camera crew','Access Scope':'Workspace','Primary Category':'Marketing & Media','Areas Served':'Dubai'}})
    hidden=directory.save({'kind':'Suppliers','data_label':'development_fixture','fields':{'Supplier ID':'HIDDEN','Supplier Name':'Hidden camera studio','Products or Services':'Camera crew','Access Scope':'Restricted','Primary Category':'Marketing & Media','Areas Served':'Dubai'}})
    job,_=build(hybrid,'internal_directory');assert job['status']=='completed',job
    permitted=other(db).research_inventory(fixture=True,category='Marketing & Media',area='Dubai');assert [source_id(s) for s in permitted]==[visible['id']]
    db.execute('UPDATE directory_passage_vectors SET vector=? WHERE record_id=?',(b'\0'*1536,hidden['id']))
    hits,c=VectorIndex(db).rank('internal_directory',permitted,encoder.embed(encoder.windows('photography')),encoder,control,deadline=time.monotonic()+5)
    assert [source_id(s) for s in hits]==[visible['id']] and c['windows']==1

def test_shadow_and_per_pool_fallback(hybrid):
    build(hybrid);hits,r=search(hybrid,mode='hybrid_shadow')
    assert r['actual_method']=='bm25_shadow' and len(hits)==1 and len(r['vector'])==2 and r['context_policy']=='legacy'
    db,control,encoder,_=hybrid;h=HybridRetrieval(db,control,fixture=True,encoder=encoder)
    _,r=h.pool('internal_directory','photo',[],lambda:(_ for _ in ()).throw(EncoderUnavailable('private cache missing')))
    assert r['actual_method']=='bm25' and r['fallback_reason']=='private cache missing'
    assert h.pool('public_index','photo',[],SupplierIndexAdapter(db,fixture=True).inventory)[1]['actual_method']=='hybrid'

def test_query_shared_and_limits_do_not_truncate(hybrid):
    build(hybrid);db,control,encoder,_=hybrid;encoder.calls.clear();h=HybridRetrieval(db,control,fixture=True,encoder=encoder);inventory=SupplierIndexAdapter(db,fixture=True).inventory
    h.pool('public_index','photography',[],inventory);h.pool('public_index','photography',[],inventory)
    assert len(encoder.calls)==1
    assert 'limit' in search(hybrid,'photo '*1800)[1]['fallback_reason']
    assert 'allowance' in search(hybrid,max_vector_windows=1)[1]['fallback_reason']

def test_cache_revision_does_not_change_native_corpus(hybrid):
    db=hybrid[0];native=db.fetch_all('SELECT * FROM research_corpus_revisions');before=binding(db);build(hybrid)
    assert db.fetch_all('SELECT * FROM research_corpus_revisions')==native and binding(db)!=before and binding(db)['cache_revision']>0

def test_rrf_unique_ids_and_stable_ties():
    one={'index_document_id':'a','text':'one'};two={'index_document_id':'b','text':'two'}
    r=fuse([one,one,two],[two,one]);assert len(r)==2 and r[0]['rrf_score']==r[1]['rrf_score'] and source_id(r[0])=='a'

def test_exact_common_context_keeps_both_pools(repository):
    from conftest import create_case
    ident=create_case(repository);sources=[]
    for i in range(6):
        text='Opening. Camera crew uses silent shutters. Exception: written approval required.';a=text.index('Camera')
        sources.append({'id':str(i),'text':text,'type':'page','retrieval_action_id':'now','retrieval_passage':{'start':a,'end':len(text),'text':text[a:]},**({'directory_record_id':str(i)} if i<5 else {'index_document_id':'public'})})
    selected=select_passages(repository.database,ident,sources,'photography',retrieval_action_id='now')
    assert len(selected)==5 and any(s.get('index_document_id') for s in selected) and all(s['text'].startswith('Camera') for s in selected)
    sources[0]['retrieval_passage']['text']='invented'
    with pytest.raises(ValueError,match='no longer matches'):select_passages(repository.database,ident,sources,'photo',retrieval_action_id='now')

def test_bad_vectors_and_controls_fail_closed():
    for value in ([0.]*384,[float('nan')]+[0]*383,[1.]*3):
        with pytest.raises(EncoderUnavailable):vector_bytes(value)
    for value in ({'mode':'hybrid'},{'offline_only':False},{'reranking':True},{'query_windows':9}):
        with pytest.raises(ValueError):RetrievalControl.model_validate(value)

@pytest.mark.parametrize('change',[{}, {'fastembed':'0.9.0'}, {'fastembed':'','numpy':'2.5.4','onnxruntime':'1.31.0','tokenizers':'0.23.3'}])
def test_recorded_encoder_cannot_omit_reviewed_dependency_versions(change):
    from saqr.contracts.retrieval import EmbeddingManifest
    manifest=json.loads((Path(__file__).parents[2]/'config/retrieval.example.json').read_text())['manifest']
    manifest['runtime_versions']=change
    with pytest.raises(ValueError,match='all four'):EmbeddingManifest.model_validate(manifest)

def test_interrupted_encoder_reservation_is_not_retried(hybrid):
    db,_,encoder,config_id=hybrid;flow=EmbeddingBuilds(db,encoder=encoder)
    job=flow.start({'expected_config_id':config_id,'request_key':'interrupted','pool':'public_index','fixture':True},actor=OWNER)
    usage=job['usage'];usage['uncertain_windows']=16
    db.execute('UPDATE embedding_builds SET usage_json=? WHERE id=?',(json_text(usage),job['id']))
    encoder.calls.clear();assert flow.step(job['id'])['status']=='needs_review' and not encoder.calls
    assert flow.get(job['id'],actor=OWNER)['usage']['uncertain_windows']==16

def test_cache_or_config_publication_invalidates_case_receipt(hybrid,repository):
    from test_owned_research_flow import owned
    from saqr.workflows.research_order import receipt
    from saqr.workflows.market_research import research_view
    ident,flow,_=owned(repository);flow.embedding_encoder=hybrid[2]
    flow.step(ident);state=research_view(repository,ident)['state'];assert receipt(hybrid[0],ident,state)
    build(hybrid);assert receipt(hybrid[0],ident,state) is None

def test_model_receives_compact_receipt_and_winning_windows(hybrid,repository):
    from test_owned_research_flow import owned
    from saqr.workflows.market_research import research_view
    ident,flow,_=owned(repository);build(hybrid);flow.embedding_encoder=hybrid[2]
    result=flow.step(ident);assert result['state']['use_retrieval_windows']
    request=flow._model_request(ident,result['state']);context=json.loads(request.prompt.split('\n',1)[1]);r=context['retrieval_receipt']['receipt']
    assert len(request.prompt.encode())<=25000 and all('lexical' not in p and 'vector' not in p and 'fused' not in p for p in r['pools'].values())
    assert context['sources'] and all(s['locator'].startswith('characters ') for s in context['sources'])

def test_experimental_scope_never_silently_expands(hybrid):
    db,control,encoder,_=hybrid
    hits,r=HybridRetrieval(db,control,fixture=True,encoder=encoder,scope_supported=False).pool('public_index','photo',[],lambda:pytest.fail('Out-of-scope vector inventory ran'))
    assert not hits and r['actual_method']=='bm25' and 'scope' in r['fallback_reason']
    with pytest.raises(ValueError,match='scope'):build(hybrid,area='London')

def test_old_job_selection_is_withheld_when_native_access_revision_changes(hybrid):
    job,flow=build(hybrid);assert job['state']['selection']
    p=SupplierIndex(hybrid[0]).profile('photo-hub').model_dump();SupplierIndex(hybrid[0]).save_profile({**p,'version':2,'permission':'withdrawn'},actor=OWNER)
    detail=flow.get(job['id'],actor=OWNER);assert 'selection' not in detail['state'] and detail['state']['selection_withheld']
    assert detail['usage']['encoded_windows']==2

def test_deeper_private_receipt_is_withheld_after_unselected_record_change(hybrid,repository):
    from test_owned_research_flow import owned
    from saqr.workflows.market_research import research_view
    db,_,encoder,_=hybrid;directory=InternalDirectory(db,OWNER)
    records=[]
    for i in range(10):records.append(directory.save({'kind':'Suppliers','data_label':'development_fixture','fields':{'Supplier ID':'R'+str(i),'Supplier Name':'Fixture photo studio '+str(i),'Products or Services':'Photography','Primary Category':'Marketing & Media','Areas Served':'Dubai','Access Scope':'Workspace'}}))
    ident,flow,_=owned(repository);AccessService(db).grant_case(OWNER,ident,'owner',granted_by='test')
    state=read_json(db.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(ident,))['state_json']);state['directory_actor_id']=OWNER
    from saqr.workflows.research_order import scope_hash
    state['order']['confirmed_scope_hash']=scope_hash(repository,ident,state)
    db.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(state),ident));build(hybrid,'internal_directory');build(hybrid);flow.embedding_encoder=encoder
    result=flow.step(ident);assert result['actions'][0]['result'].get('retrieval'),result
    # Alter a record outside the selected six. No retained source directly points to it.
    selected={s.get('directory_record_id') for s in result['state']['sources']}
    unselected=next(r for r in records if r['id'] not in selected);directory.archive(unselected['id'],1)
    view=research_view(repository,ident);assert not view['state'].get('directory_invalidated')
    assert view['actions'][0]['result']['retrieval_withheld']
    raw=read_json(db.fetch_one('SELECT result_json FROM research_actions WHERE case_id=?',(ident,))['result_json']);assert raw['retrieval']

def test_default_bm25_never_constructs_encoder(hybrid,monkeypatch):
    import saqr.workflows.hybrid_retrieval as module
    db,control,_,_=hybrid;control=control.model_copy(update={'mode':'bm25'})
    monkeypatch.setattr(module,'LocalEncoder',lambda *a,**k:pytest.fail('BM25 constructed an encoder'))
    result,r=module.HybridRetrieval(db,control,fixture=True).pool('public_index','photo',[],lambda:pytest.fail('BM25 opened vector inventory'))
    assert not result and r['actual_method']=='bm25'

def test_hybrid_preserves_complete_review_and_atomic_handoff(hybrid,repository):
    from test_owned_research_flow import owned
    from saqr.workflows.market_research import research_view
    hybrid[0].execute("UPDATE index_documents SET current=0 WHERE url LIKE 'https://camera.example.com/%'")
    ident,flow,_=owned(repository);build(hybrid);flow.embedding_encoder=hybrid[2]
    done=flow.drive(ident);assert done['status']=='ready_for_qualification',done
    candidate=done['state']['candidates'][0];fields={k:candidate[k] for k in ('source_id','name','website','passage')}
    with pytest.raises(ValueError,match='reviewed snapshot'):flow.save_candidate(ident,**fields)
    saved=flow.save_candidate(ident,**fields,expected_review_fingerprint=done['state']['review_fingerprint'],handoff_to='qualification')
    assert repository.require_supplier(ident,saved['id'])['qualification_status']=='unknown'
    hybrid[0].execute('UPDATE public_passage_vectors SET published=0')
    assert research_view(repository,ident)['status']=='needs_review'
    with pytest.raises(ValueError):flow.save_candidate(ident,**fields,expected_review_fingerprint=done['state']['review_fingerprint'],handoff_to='qualification')

def test_fusion_retains_both_channel_provenance():
    lexical={'index_document_id':'a','text':'same text','bm25_rank':-3.5}
    semantic={'index_document_id':'a','text':'same text','bm25_rank':None,'cosine_similarity':.8,'retrieval_passage':{'start':0,'end':9,'text':'same text'}}
    hit=fuse([lexical],[semantic])[0];assert hit['bm25_rank']==-3.5 and hit['cosine_similarity']==.8 and hit['retrieval_passage']==semantic['retrieval_passage']

def test_reused_windows_count_toward_finite_processed_allowance(hybrid):
    build(hybrid);job,_=build(hybrid,request_key='bounded-reuse',max_windows=1)
    assert job['status']=='partial' and job['usage']['reused_windows']==1 and job['usage']['encoded_windows']==0

@pytest.mark.parametrize('pool',['public_index','internal_directory'])
def test_permission_errors_cannot_be_downgraded_to_bm25_fallback(hybrid,pool):
    db,control,encoder,_=hybrid
    search=HybridRetrieval(db,control,fixture=True,encoder=encoder)
    def denied():raise PermissionError('Current source access denied')
    with pytest.raises(PermissionError):search.pool(pool,'photography',[{'index_document_id':'previous','text':'private'}],denied)
    with pytest.raises(PermissionError):search.pool(pool,'photography',[{'index_document_id':'previous','text':'private'}],lambda:[])

@pytest.mark.parametrize('damage',['normalized_vector','offset','missing_middle','missing_tail','token_count','old_unsealed'])
def test_publication_seal_detects_complete_set_damage(hybrid,damage):
    db=hybrid[0]
    SupplierIndex(db).publish('photo-hub',document(text='Example Studio '+'photography '*600))
    build(hybrid)
    row=db.fetch_one('SELECT * FROM public_passage_vectors WHERE chunk_count>1 ORDER BY char_start DESC LIMIT 1')
    args=(row['document_id'],row['window_key'])
    if damage=='normalized_vector':db.execute('UPDATE public_passage_vectors SET vector=? WHERE document_id=? AND window_key=?',(vector_bytes([0.,1.]+[0.]*382),*args))
    elif damage=='offset':db.execute('UPDATE public_passage_vectors SET char_end=char_end-1 WHERE document_id=? AND window_key=?',args)
    elif damage=='missing_middle':db.execute('DELETE FROM public_passage_vectors WHERE document_id=? AND char_start>0 AND char_start<(SELECT max(char_start) FROM public_passage_vectors WHERE document_id=?)',(row['document_id'],row['document_id']))
    elif damage=='missing_tail':db.execute('DELETE FROM public_passage_vectors WHERE document_id=? AND window_key=?',args)
    elif damage=='token_count':db.execute('UPDATE public_passage_vectors SET token_count=token_count-1 WHERE document_id=? AND window_key=?',args)
    else:db.execute('UPDATE public_passage_vectors SET publication_digest=NULL')
    assert search(hybrid)[1]['actual_method']=='bm25'
    repaired,_=build(hybrid,request_key='repair-sealed');assert repaired['status']=='completed'
    assert search(hybrid)[1]['actual_method']=='hybrid'

def test_queries_verify_publication_without_retokenizing_sources(hybrid):
    build(hybrid);encoder=hybrid[2];original=encoder.windows
    def query_only(text,**kw):
        assert text=='photography','Query re-tokenized a source'
        return original(text,**kw)
    encoder.windows=query_only
    assert search(hybrid)[1]['actual_method']=='hybrid'

def test_dispatch_rechecks_access_after_tokenization(hybrid):
    db,_,encoder,_=hybrid;original=encoder.windows
    def revoke(*a,**kw):
        result=original(*a,**kw);db.execute("DELETE FROM workspace_roles WHERE principal_id=? AND role='operator'",(OWNER,));return result
    encoder.windows=revoke
    flow=EmbeddingBuilds(db,encoder=encoder);job=flow.start({'expected_config_id':hybrid[3],'request_key':'dispatch-race','pool':'public_index','fixture':True},actor=OWNER)
    assert flow.step(job['id'])['status']=='needs_review' and not encoder.calls
    assert not db.fetch_all('SELECT * FROM embedding_batches')

def test_bm25_receipts_ignore_vector_cache_maintenance(hybrid):
    db,control,_,config_id=hybrid
    row=db.fetch_one('SELECT config_json FROM operating_config_versions WHERE id=?',(config_id,));cfg=read_json(row['config_json']);cfg['retrieval']['mode']='bm25'
    db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',(json_text(cfg),config_id))
    before=binding(db);build(hybrid)
    assert binding(db)==before

def test_cached_query_cannot_be_reused_for_different_text(hybrid):
    build(hybrid);db,control,encoder,_=hybrid;h=HybridRetrieval(db,control,fixture=True,encoder=encoder)
    h._query('photography')
    with pytest.raises(EncoderUnavailable,match='Query changed'):h._query('food and drink')

def test_cache_rechecks_native_access_and_sql_damage_after_warm_hit(hybrid):
    build(hybrid)
    assert not search(hybrid)[1]['coverage']['cache_hit']
    assert search(hybrid)[1]['coverage']['cache_hit']
    # A non-source job/display write must not evict the validated immutable arrays.
    hybrid[0].execute("UPDATE embedding_builds SET reason='Display change only'")
    assert search(hybrid)[1]['coverage']['cache_hit']
    hybrid[0].execute('UPDATE public_passage_vectors SET vector=?',(vector_bytes([0.,1.]+[0.]*382),))
    assert search(hybrid)[1]['actual_method']=='bm25'

def test_prepublication_corruption_cannot_report_build_complete(hybrid):
    db,_,encoder,config_id=hybrid;db.execute('UPDATE index_documents SET current=0')
    SupplierIndex(db).publish('photo-hub',document(text='Example Studio '+'photography '*600))
    flow=EmbeddingBuilds(db,encoder=encoder);job=flow.start({'expected_config_id':config_id,'request_key':'staged-damage','pool':'public_index','fixture':True,'batch_size':1},actor=OWNER)
    assert flow.step(job['id'])['status']=='queued'
    db.execute('UPDATE public_passage_vectors SET vector=?',(vector_bytes([0.,1.]+[0.]*382),))
    for _ in range(20):
        status=flow.step(job['id'])['status']
        if status not in {'queued','running'}:break
    assert status=='partial' and not db.fetch_all('SELECT * FROM public_passage_vectors WHERE published=1')

def test_local_onnx_failure_preserves_uncertain_reservation(hybrid):
    from saqr.model_service.embeddings import LocalEncoder
    db,control,_,_=hybrid
    encoder=FixtureEncoder(control.manifest)
    class EngineFailure(Exception):pass
    class BrokenModel:
        def embed(self,*a,**kw):raise EngineFailure('Synthetic local inference failure')
    local=LocalEncoder.__new__(LocalEncoder);local.manifest=control.manifest;local._model=BrokenModel()
    encoder.embed=local.embed;changed=(db,control,encoder,hybrid[3]);job,_=build(changed)
    assert job['status']=='partial' and job['usage']['uncertain_windows']>0
    assert job['batches'][0]['status']=='reserved' and not db.fetch_all('SELECT * FROM public_passage_vectors WHERE published=1')
