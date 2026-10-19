"""Injected scorers prove controls, not sourcing quality."""
from copy import deepcopy
from datetime import UTC,datetime,timedelta
from pathlib import Path
import json,re,time
import pytest
from saqr.contracts.retrieval import RerankerManifest,RerankingControl,RetrievalControl
from saqr.model_service.reranking import RerankerUnavailable
from saqr.storage.database import read_json,json_text
from saqr.storage.vector_index import source_id,binding,digest
from saqr.workflows.reranking import RerankingSession,prepare,window
from saqr.workflows.hybrid_retrieval import HybridRetrieval,fuse
from saqr.workflows.research_retrieval import select_passages,compact_receipt
from test_hybrid_retrieval import hybrid
from test_owned_research_flow import owned


def manifest():
    data=json.loads((Path(__file__).parents[2]/'config/reranking.example.json').read_text())['reranking']['manifest']
    data.update(fixture=True,runtime_versions={});return RerankerManifest.model_validate(data)

class Scorer:
    def __init__(self):self.manifest=manifest();self.calls=[];self.callback=None
    def offsets(self,text):return [m.span() for m in re.finditer(r'\S+',text)]
    def pair_tokens(self,q,p):return len(self.offsets(q))+len(self.offsets(p))+3
    def score(self,pairs,*,deadline):
        self.calls.append(pairs)
        if self.callback:self.callback()
        return [10. if 'excellent' in p else -4. for q,p in pairs]

class Work:
    def __init__(self):self.known=0;self.uncertain=0
    def guard(self,**kw):pass
    def checkpoint(self,event,*,count=0,**kw):
        if event=='before':self.uncertain+=count
        elif event=='after':self.uncertain-=count;self.known+=count

def candidates(n=20):
    docs=[]
    for i in range(n):
        text=f'Camera crew Dubai {"excellent" if i==11 else "ordinary"}'
        docs.append({'index_document_id':f's{i:02}','id':f's{i:02}','text':text,'retrieval_passage':window(text,0,len(text))})
    return docs

def stage(mode='experiment',scorer=None,work=None):
    return RerankingSession(RerankingControl(mode=mode,manifest=manifest()),deadline=time.monotonic()+5,scorer=scorer or Scorer(),work=work or Work())


def test_candidate_below_eight_reaches_exact_context(repository):
    docs=candidates();out,receipt=stage().run('camera crew Dubai',docs,docs[:8],pool_count=1,fixture=True)
    assert source_id(out[0])=='s11' and len(out)==8 and receipt['actual_stage']=='applied'
    assert receipt['known_pairs']==20 and any(item['score']<0 for item in receipt['ranked'])
    from conftest import create_case
    case=create_case(repository)
    for s in out:s.update(retrieval_action_id='current')
    context=select_passages(repository.database,case,out,'camera crew Dubai',retrieval_action_id='current')
    assert context[0]['id']=='s11' and 'excellent' in context[0]['text']


def test_shadow_preserves_base_bytes_and_anchors():
    docs=candidates();before=deepcopy(docs);original=docs[:8]
    out,r=stage('shadow').run('camera',docs,original,pool_count=1,fixture=True)
    assert out is original and docs==before and r['actual_stage']=='shadow' and r['ranked'][0]['source_id']=='s11'

@pytest.mark.parametrize('fixture',[False,True])
def test_recorded_experiment_and_missing_reservation_never_dispatch(fixture):
    s=Scorer();session=RerankingSession(RerankingControl(mode='experiment',manifest=manifest()),deadline=time.monotonic()+5,scorer=s)
    _,r=session.run('camera',candidates(),candidates()[:8],pool_count=1,fixture=fixture)
    assert not s.calls and r['actual_stage']==('blocked' if not fixture else 'fallback')

@pytest.mark.parametrize('kind',['short','nan','failure','late','permission'])
def test_failed_or_late_batches_never_partially_reorder(kind):
    s=Scorer();work=Work();docs=candidates();base=deepcopy(docs[:8]);session=stage(scorer=s,work=work)
    def score(pairs,*,deadline):
        if kind=='permission':raise PermissionError('revoked')
        if kind=='failure':raise RerankerUnavailable('local failure')
        if kind=='late':time.sleep(.003);return [-2.]*len(pairs)
        return [-2.]*(len(pairs)-1) if kind=='short' else [float('nan')]*len(pairs)
    s.score=score
    if kind=='late':session.share=.0001
    if kind=='permission':
        with pytest.raises(PermissionError):session.run('camera',docs,base,pool_count=1,fixture=True)
    else:
        out,r=session.run('camera',docs,base,pool_count=1,fixture=True)
        assert out==base and r['actual_stage']=='fallback' and not r['ranked']
    assert work.known+work.uncertain<=8


def test_query_and_exact_passage_bounds_never_silently_clip():
    s=Scorer();c=RerankingControl(mode='experiment',manifest=manifest())
    with pytest.raises(RerankerUnavailable,match='Full query'):prepare(' '.join(['camera']*129),candidates(),s,c)
    text='ordinary '*350+'excellent camera tail exception';source={'index_document_id':'long','text':text,'retrieval_passage':window(text,0,len(text))}
    pairs,_,windows=prepare('camera tail exception',[source],s,c)
    assert 'tail exception' in pairs[0][1] and windows[0]['anchor_end']==len(text)
    assert text[windows[0]['start']:windows[0]['end']]==pairs[0][1]
    bad=deepcopy(source);bad['retrieval_passage']['text']='invented'
    with pytest.raises(RerankerUnavailable,match='original text'):prepare('camera',[bad],s,c)


def test_fusion_preserves_both_channel_anchors_and_unique_votes():
    text='lexical evidence. semantic evidence.'
    a={'index_document_id':'one','text':text,'retrieval_passage':window(text,0,17),'bm25_rank':-2}
    b={'index_document_id':'one','text':text,'retrieval_passage':window(text,18,len(text)),'cosine_similarity':.8}
    out=fuse([a,a],[b],limit=40,capture_anchors=True)
    assert len(out)==1 and len(out[0]['retrieval_anchors'])==2 and out[0]['rrf_score']==pytest.approx(2/61)
    pairs,owners,_=prepare('evidence',out,Scorer(),RerankingControl(mode='experiment',manifest=manifest()))
    assert len(pairs)==2 and owners==[0,0]


def test_off_preserves_old_binding_and_no_inventory_or_model(hybrid,monkeypatch):
    db,control,_,_=hybrid;old=control.model_dump();old.pop('reranking');assert binding(db)['control_hash']==digest(old)
    engine=HybridRetrieval(db,control.model_copy(update={'mode':'bm25'}),fixture=True)
    monkeypatch.setattr('saqr.model_service.reranking.local_reranker',lambda *a,**kw:pytest.fail('off loaded model'))
    docs=candidates();out,receipt=engine.pool('public_index','camera',docs[:8],lambda:pytest.fail('off opened inventory'))
    assert len(out)==8 and 'reranking' not in receipt
    assert engine.rerank_pools('camera',[('public_index',out,receipt)])[0][1] is out


def configure(hybrid,mode='experiment'):
    db,_,_,ident=hybrid;row=db.fetch_one('SELECT config_json FROM operating_config_versions WHERE id=?',(ident,));c=read_json(row['config_json'])
    c['retrieval']={'mode':'bm25','reranking':{'mode':mode,'manifest':manifest().model_dump()}}
    db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',(json_text(c),ident))


def test_durable_search_work_complete_review_and_atomic_handoff(hybrid,repository):
    configure(hybrid);case,flow,_=owned(repository);flow.reranker=Scorer();done=flow.drive(case)
    assert done['status']=='ready_for_qualification',done
    actions=repository.database.fetch_all("SELECT * FROM research_actions WHERE case_id=? AND kind='search'",(case,));assert actions
    for a in actions:
        result=read_json(a['result_json']);u=result['local_reranking_usage']
        assert u['known_pairs']>0 and u['uncertain_pairs']==0 and u['infrastructure_cost_aed'] is None
        assert read_json(a['input_json'])['reranking_reservation']['max_pairs']==80
        assert result['retrieval']['pools']['public_index']['retrieval']['reranking']['actual_stage']=='applied'
    candidate=done['state']['candidates'][0];payload={k:candidate[k] for k in ('source_id','name','website','passage')}
    with pytest.raises(ValueError):flow.save_candidate(case,**payload)
    saved=flow.save_candidate(case,**payload,expected_review_fingerprint=done['state']['review_fingerprint'],handoff_to='qualification')
    assert repository.require_supplier(case,saved['id'])['qualification_status']=='unknown'

@pytest.mark.parametrize('change',['access','lease','stop','config'])
def test_fresh_guard_detects_changes_despite_candidate_snapshot(hybrid,repository,change):
    configure(hybrid);case,flow,_=owned(repository);scorer=Scorer();flow.reranker=scorer;db=repository.database
    def mutate():
        if change=='access':db.execute("UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='access'")
        elif change=='lease':db.execute('UPDATE market_research SET lease_until=? WHERE case_id=?',((datetime.now(UTC)-timedelta(seconds=1)).isoformat(),case))
        elif change=='stop':db.execute("UPDATE cases SET status='stopped' WHERE id=?",(case,))
        else:db.execute("UPDATE operating_config_versions SET status='draft' WHERE status='active'")
        scorer.callback=None
    scorer.callback=mutate
    for _ in range(10):
        view=flow.step(case)
        if scorer.calls:break
    assert scorer.calls and view['status']!='ready_for_qualification',view
    a=db.fetch_one("SELECT * FROM research_actions WHERE case_id=? AND kind='search' ORDER BY rowid DESC LIMIT 1",(case,));result=read_json(a['result_json'])
    assert result['local_reranking_usage']['known_pairs']>0
    assert result.get('operational_block')=='source_access' or view['status']=='stopped'


def test_compact_receipt_excludes_deeper_private_scores():
    ch={'actual_method':'bm25','reranking':{'actual_stage':'shadow','ranked':[{'source_id':'private-deep','score':5}],'original':['private-deep'],'known_pairs':1}}
    r={'context_binding':{},'context_selection':['selected'],'pools':{'internal_directory':{'status':'results','records_returned':1,'cutoff':False,'retrieval':ch}},'limitation':'bounded'}
    text=json_text(compact_receipt(r));assert 'private-deep' not in text and 'ranked' not in text and 'shadow' in text

@pytest.mark.parametrize('bad',[{'mode':'experiment'},{'mode':'hybrid_shadow','reranking':{'mode':'experiment','manifest':manifest().model_dump()}},{'mode':'bm25','reranking':{'mode':'shadow','manifest':manifest().model_dump(),'max_pairs_per_action':800}}])
def test_invalid_or_unbounded_configuration_is_rejected(bad):
    with pytest.raises(ValueError):RetrievalControl.model_validate(bad)


def test_publication_guard_time_is_inside_deadline(monkeypatch):
    from saqr.workflows import reranking as module
    clock=[0.];work=Work();docs=candidates(1);session=stage(work=work)
    session.deadline=1.;session.share=1.
    def guard(**kw):
        if work.known:clock[0]+=.6
    work.guard=guard
    monkeypatch.setattr(module,'monotonic',lambda:clock[0])
    out,r=session.run('camera',docs,docs,pool_count=1,fixture=True)
    assert out is docs and r['actual_stage']=='fallback' and not r['ranked'] and r['known_pairs']==1


def test_candidate_limit_is_reported_even_when_more_matches_are_unknown():
    _,r=stage().run('camera',candidates(),candidates()[:8],pool_count=1,fixture=True)
    assert r['candidate_cutoff'] and r['candidate_count']==20


@pytest.mark.parametrize('anchor',[{'start':'0','end':10,'text':'bad'},{'start':0,'text':'bad'},'not-a-window'])
def test_invalid_anchor_restores_original_pool(anchor):
    docs=candidates(1);base=deepcopy(docs);docs[0]['retrieval_passage']=anchor
    out,r=stage().run('camera',docs,base,pool_count=1,fixture=True)
    assert out is base and r['actual_stage']=='fallback' and r['known_pairs']==0


def test_unsupported_native_locator_has_explicit_pool_fallback():
    docs=candidates(1);docs[0].pop('retrieval_passage');docs[0]['locator']='line 4'
    engine=HybridRetrieval(None,RetrievalControl(reranking={'mode':'shadow','manifest':manifest().model_dump()}),fixture=True)
    out,ch=engine.pool('public_index','camera',docs,lambda:docs)
    scorer=Scorer();_,selected,ch=engine.rerank_pools('camera',[('public_index',out,ch)],scorer=scorer,work=Work())[0]
    assert selected is out and ch['reranking']['actual_stage']=='fallback' and not scorer.calls


def test_hybrid_reuses_already_checked_candidate_inventory(hybrid):
    db,control,encoder,_=hybrid;control=control.model_copy(update={'reranking':RerankingControl(mode='shadow',manifest=manifest())})
    engine=HybridRetrieval(db,control,fixture=True,encoder=encoder);calls=[]
    engine.pool('public_index','camera',[],lambda:calls.append(1) or [])
    assert calls==[1]


def test_database_contention_falls_back_within_stage_allowance(repository):
    from saqr.workflows.reranking import SearchRerankingWork
    db=repository.database;scorer=Scorer();docs=candidates(1)
    work=SearchRerankingWork(db,'not-dispatched','not-dispatched','not-dispatched',{})
    with db.transaction():
        start=time.monotonic()
        out,r=stage(scorer=scorer,work=work).run('camera',docs,docs,pool_count=1,fixture=True)
        elapsed=time.monotonic()-start
    assert elapsed<.5 and out is docs and r['actual_stage']=='fallback'
    assert 'database busy' in r['reason'] and not scorer.calls


def test_busy_completion_retains_reserved_uncertain_work(hybrid,repository,monkeypatch):
    from saqr.workflows.reranking import SearchRerankingWork
    configure(hybrid);case,flow,_=owned(repository);scorer=Scorer();flow.reranker=scorer
    held=[];checkpoint=SearchRerankingWork.checkpoint
    def hold_writer():
        connection=repository.database.connect();connection.execute('BEGIN IMMEDIATE');held.append(connection)
        scorer.callback=None
    def blocked_settlement(self,event,**kw):
        try:return checkpoint(self,event,**kw)
        finally:
            # Release only after the real bounded completion write has returned.
            if event=='after':
                for connection in held:connection.rollback()
    monkeypatch.setattr(SearchRerankingWork,'checkpoint',blocked_settlement)
    scorer.callback=hold_writer
    try:
        for _ in range(10):
            flow.step(case)
            if scorer.calls:break
        a=repository.database.fetch_one("SELECT * FROM research_actions WHERE case_id=? AND kind='search' ORDER BY rowid DESC LIMIT 1",(case,))
        result=read_json(a['result_json']);usage=result['local_reranking_usage']
        assert usage['dispatched_pairs']>0 and usage['known_pairs']==0 and usage['uncertain_pairs']>0
        receipt=result['retrieval']['pools']['public_index']['retrieval']['reranking']
        assert receipt['actual_stage']=='fallback' and not receipt['ranked'] and receipt['uncertain_pairs']>0
    finally:
        for connection in held:connection.close()
