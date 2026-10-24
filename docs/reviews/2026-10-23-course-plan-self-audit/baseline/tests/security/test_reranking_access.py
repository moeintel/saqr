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


def test_time_only_candidate_expiry_stops_publication_without_revision_change(hybrid,repository,monkeypatch):
    from datetime import date,timedelta
    from saqr.storage.directory import InternalDirectory
    from test_internal_directory import OWNER
    from saqr.controls.access import AccessService
    configure(hybrid);case,flow,_=owned(repository);scorer=Scorer();flow.reranker=scorer
    AccessService(repository.database).grant_case(OWNER,case,'owner',granted_by='offline-test')
    row=repository.database.fetch_one('SELECT state_json FROM market_research WHERE case_id=?',(case,))
    state=read_json(row['state_json']);state['directory_actor_id']=OWNER
    from saqr.workflows.research_order import scope_hash
    state['order']['confirmed_scope_hash']=scope_hash(repository,case,state)
    state['capabilities']['internal_directory']=True
    repository.database.execute('UPDATE market_research SET state_json=? WHERE case_id=?',(json_text(state),case))
    InternalDirectory(repository.database,OWNER).save({'kind':'Knowledge','data_label':'development_fixture','fields':{
        'Knowledge ID':'EXPIRING','Knowledge Type':'Checklist','Title':'Fictional photography review',
        'Reusable Content':'Event photography','Category':'Marketing & Media','Area or Location':'Dubai',
        'Access Scope':'Restricted','Review Due Date':date.today().isoformat()}})
    revisions=[tuple(r) for r in repository.database.fetch_all('SELECT * FROM research_corpus_revisions ORDER BY pool')]
    class Tomorrow(date):
        @classmethod
        def today(cls):return date.today()+timedelta(days=1)
    def expire():monkeypatch.setattr('saqr.storage.directory.date',Tomorrow);scorer.callback=None
    scorer.callback=expire
    for _ in range(10):
        view=flow.step(case)
        if scorer.calls:break
    assert scorer.calls and view['status']!='ready_for_qualification',view
    a=repository.database.fetch_one("SELECT * FROM research_actions WHERE case_id=? AND kind='search' ORDER BY rowid DESC LIMIT 1",(case,))
    result=read_json(a['result_json'])
    assert result.get('operational_block')=='source_access' and result['local_reranking_usage']['known_pairs']>0
    assert revisions==[tuple(r) for r in repository.database.fetch_all('SELECT * FROM research_corpus_revisions ORDER BY pool')]


def test_unselected_expired_candidate_cannot_publish_deep_diagnostics(hybrid,repository,monkeypatch):
    from datetime import date,timedelta
    from test_internal_directory import OWNER
    from saqr.storage.directory import InternalDirectory
    from saqr.workflows.reranking import SearchRerankingWork,RerankingSession
    import time
    row=InternalDirectory(repository.database,OWNER).save({'kind':'Knowledge','data_label':'development_fixture','fields':{
        'Knowledge ID':'DEEP-EXPIRING','Knowledge Type':'Checklist','Title':'Fictional deep review',
        'Reusable Content':'Event photography','Access Scope':'Restricted','Review Due Date':date.today().isoformat()}})
    work=SearchRerankingWork(repository.database,'test','test','test',{'directory_actor_id':OWNER})
    monkeypatch.setattr(work,'_guard',lambda c:None)
    monkeypatch.setattr(work,'checkpoint',lambda *a,**kw:None)
    docs=candidates();docs[-1]['directory_record_id']=row['id'];base=docs[:8];scorer=Scorer()
    class Tomorrow(date):
        @classmethod
        def today(cls):return date.today()+timedelta(days=1)
    scorer.callback=lambda:monkeypatch.setattr('saqr.storage.directory.date',Tomorrow)
    with repository.database.read_snapshot():
        repository.database.fetch_one('SELECT id FROM directory_records WHERE id=?',(row['id'],))
        with pytest.raises(PermissionError,match='eligibility expired'):
            RerankingSession(RetrievalControl(reranking={'mode':'shadow','manifest':manifest().model_dump()}).reranking,
                deadline=time.monotonic()+5,work=work,scorer=scorer).run('camera',docs,base,pool_count=1,fixture=True)
    assert scorer.calls and row['id'] not in [s.get('directory_record_id') for s in base]
