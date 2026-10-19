from copy import deepcopy
import pytest
from test_reranking import hybrid,configure,Scorer,manifest,candidates,Work
from test_owned_research_flow import owned
from saqr.storage.database import read_json,json_text
from saqr.workflows.hybrid_retrieval import HybridRetrieval
from saqr.workflows.market_research import research_view
from saqr.contracts.retrieval import RetrievalControl


def test_denied_native_candidate_is_rejected_before_scoring():
    control=RetrievalControl(reranking={'mode':'shadow','manifest':manifest().model_dump()})
    engine=HybridRetrieval(None,control,fixture=True)
    with pytest.raises(PermissionError):engine.pool('public_index','camera',candidates()[:1],lambda:[])


def test_deep_reranking_history_is_withheld_after_native_access_change(hybrid,repository):
    configure(hybrid);case,flow,_=owned(repository);flow.reranker=Scorer();assert flow.drive(case)['status']=='ready_for_qualification'
    db=repository.database;a=db.fetch_one("SELECT * FROM research_actions WHERE case_id=? AND kind='search' LIMIT 1",(case,));r=read_json(a['result_json'])
    private=r['retrieval']['pools']['internal_directory'];private['result_refs']=[]
    private['retrieval']={**r['retrieval']['pools']['public_index']['retrieval'],'lexical':[],'vector':[],'fused':[]}
    private['retrieval']['reranking']['original']=['private-deep-not-selected']
    db.execute('UPDATE research_actions SET result_json=? WHERE id=?',(json_text(r),a['id']))
    db.execute("UPDATE research_corpus_revisions SET revision=revision+1 WHERE pool='access'")
    view=research_view(repository,case);assert 'private-deep-not-selected' not in json_text(view)
    assert any(x['result'].get('retrieval_withheld') for x in view['actions'])
    assert 'private-deep-not-selected' in db.fetch_one('SELECT result_json FROM research_actions WHERE id=?',(a['id'],))['result_json']


def test_uncertain_batch_survives_failure_and_cannot_repeat_same_action(hybrid,repository):
    from saqr.model_service.reranking import RerankerUnavailable
    configure(hybrid);case,flow,_=owned(repository);scorer=Scorer();flow.reranker=scorer
    def fail(pairs,*,deadline):
        import time
        scorer.calls.append(pairs);time.sleep(.002);raise RerankerUnavailable('interrupted local inference')
    scorer.score=fail
    for _ in range(10):
        result=flow.step(case)
        if scorer.calls:break
    a=repository.database.fetch_one("SELECT * FROM research_actions WHERE case_id=? AND kind='search' ORDER BY rowid DESC LIMIT 1",(case,));u=read_json(a['result_json'])['local_reranking_usage']
    assert u['uncertain_pairs']>0 and u['known_pairs']==0 and u['batches'][0]['status']=='uncertain' and u['wall_ms']>=1
    from saqr.workflows.reranking import SearchRerankingWork
    state=result['state'];work=SearchRerankingWork(repository.database,case,a['id'],'old-lease',state)
    with pytest.raises(PermissionError):work.checkpoint('before',count=1,tokens=1)
