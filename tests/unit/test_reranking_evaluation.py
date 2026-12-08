from copy import deepcopy
from pathlib import Path
import importlib.util,json,sys
import pytest
sys.path.insert(0,str(Path(__file__).parents[2]/'evaluations/research'))
spec=importlib.util.spec_from_file_location('reranking_evaluation',Path(__file__).parents[2]/'evaluations/research/reranking.py')
eval=importlib.util.module_from_spec(spec);spec.loader.exec_module(eval)
from test_reranking import hybrid,Scorer
from test_internal_directory import OWNER
from saqr.controls.access import AccessService
from saqr.storage.directory import InternalDirectory
from saqr.storage.database import read_json


def frozen(repository,hybrid):
    case=repository.create_case(title='Synthetic offline case',description='Native-preserving harness control',category='Marketing & Media',jurisdiction='Dubai',language='en',mandate={'allowed_actions':[],'purchase_authority':False},completion={'minimum_comparable_quotes':1},requirements=[],unresolved=[],data_label='development_fixture')
    AccessService(repository.database).grant_case(OWNER,case,'owner',granted_by='offline-test')
    d=InternalDirectory(repository.database,OWNER);private=d.save({'kind':'Suppliers','data_label':'development_fixture','fields':{'Supplier ID':'P1','Supplier Name':'Fictional Private Studio','Products or Services':'Event photography and camera crew','Primary Category':'Marketing & Media','Areas Served':'Dubai','Access Scope':'Restricted'}})
    mapping={private['id']:{'supplier_id':'private','pool':'internal_directory'}}
    for row in repository.database.fetch_all('SELECT id FROM index_documents'):mapping[row['id']]={'supplier_id':row['id'],'pool':'public_index'}
    queries=[]
    for i,(split,text) in enumerate([('dev','event photography'),('test','camera crew')]):
        queries.append({'id':str(i),'text':text,'family_id':str(i),'near_duplicate_group':str(i),'split':split,'judgments':{'internal_directory':{'private':3},'public_index':{k:2 for k,v in mapping.items() if v['pool']=='public_index'}},'evidence':[{'source_id':private['id'],'passage':'photography','condition':'service'}]})
    labels={'schema_version':'native-reranking-v1','reuse_basis':'Fictional native offline test inputs only','primary_base':'bm25','split':'dev','label_provenance':{'synthetic':True,'independent':False,'blinded':False,'reviewer':'test author'},'sources':mapping,'queries':queries}
    return case,labels


def test_native_snapshot_and_classes_unchanged_and_heldout_protocol_bound(hybrid,repository):
    case,labels=frozen(repository,hybrid);s=Scorer();path=repository.database.path
    report=eval.evaluate(path,labels,s.manifest.model_dump(),case_id=case,actor=OWNER,scorer=s)
    assert report['original_snapshot_unchanged'] and report['native_classes_preserved']=={case:'development_fixture'} and not report['promoted']
    assert report['unavailable'] and not any(r['method'].startswith('E_') for r in report['rows'])
    assert {r['method'] for r in report['rows']} >= {'F_dev_order_only','G_dev_passage_only'}
    assert all('tool_native_ids' in r for r in report['rows'])
    calibration={k:report[k] for k in ('snapshot_hash','label_snapshot_hash','manifest_digest','primary_base','scoring_protocol')}
    labels['split']='test';test=eval.evaluate(path,labels,s.manifest.model_dump(),case_id=case,actor=OWNER,scorer=s,calibration=calibration)
    assert test['split']=='test' and test['network_calls']==test['language_model_calls']==0
    assert not any('_dev_' in r['method'] for r in test['rows'])
    labels['primary_base']='hybrid'
    with pytest.raises(ValueError,match='Freeze'):eval.evaluate(path,labels,s.manifest.model_dump(),case_id=case,actor=OWNER,scorer=s,calibration=calibration)

@pytest.mark.parametrize('field',['family_id','near_duplicate_group','text'])
def test_paraphrase_or_exact_query_leakage_rejected(hybrid,repository,field):
    _,labels=frozen(repository,hybrid);labels['queries'][1][field]=labels['queries'][0][field]
    with pytest.raises(ValueError,match='leakage'):eval.validate(labels)


def test_role_contract_change_invalidates_heldout_calibration(hybrid,repository,monkeypatch):
    case,labels=frozen(repository,hybrid);scorer=Scorer()
    report=eval.evaluate(repository.database.path,labels,scorer.manifest.model_dump(),case_id=case,actor=OWNER,scorer=scorer)
    calibration={k:report[k] for k in ('snapshot_hash','label_snapshot_hash','manifest_digest','primary_base','scoring_protocol')}
    assert len(calibration['scoring_protocol']['implementation_digest'])==64
    labels['split']='test'
    original=Path.read_bytes
    target=Path(__file__).parents[2]/'backend/src/saqr/contracts/agent_roles.json'
    def changed(path):
        value=original(path)
        return value+b'\n' if path==target else value
    monkeypatch.setattr(Path,'read_bytes',changed)
    with pytest.raises(ValueError,match='Freeze'):
        eval.evaluate(repository.database.path,labels,scorer.manifest.model_dump(),case_id=case,actor=OWNER,scorer=scorer,calibration=calibration)


def test_frozen_guard_rechecks_time_only_private_expiry_outside_old_snapshot(hybrid,repository,monkeypatch):
    from datetime import date,timedelta
    case,_=frozen(repository,hybrid)
    record=InternalDirectory(repository.database,OWNER).save({'kind':'Knowledge','data_label':'development_fixture','fields':{
        'Knowledge ID':'EXPIRING-FROZEN','Knowledge Type':'Checklist','Title':'Fictional review',
        'Reusable Content':'Event photography','Access Scope':'Restricted','Review Due Date':date.today().isoformat()}})
    work=eval.FrozenWork(repository.database,OWNER,case)
    class Tomorrow(date):
        @classmethod
        def today(cls):return date.today()+timedelta(days=1)
    with repository.database.read_snapshot():
        repository.database.fetch_one('SELECT id FROM directory_records WHERE id=?',(record['id'],))
        monkeypatch.setattr('saqr.storage.directory.date',Tomorrow)
        with pytest.raises(PermissionError,match='eligibility expired'):
            work.guard(candidates=[{'directory_record_id':record['id']}])


def test_frozen_guard_bounds_real_exclusive_database_wait(hybrid,repository):
    from time import monotonic
    from saqr.model_service.reranking import RerankerUnavailable
    case,_=frozen(repository,hybrid);work=eval.FrozenWork(repository.database,OWNER,case)
    lock=repository.database.connect();lock.execute('PRAGMA locking_mode=EXCLUSIVE');lock.execute('BEGIN EXCLUSIVE')
    try:
        start=monotonic()
        with pytest.raises(RerankerUnavailable,match='database busy'):
            work.guard(deadline=start+.015)
        assert monotonic()-start<.2
    finally:lock.rollback();lock.close()


@pytest.mark.parametrize('mode',['shadow','experiment'])
def test_frozen_stage_cannot_publish_expired_deep_private_scores(hybrid,repository,monkeypatch,mode):
    from datetime import date,timedelta
    from time import monotonic
    from test_reranking import candidates
    from saqr.contracts.retrieval import RerankingControl
    from saqr.workflows.reranking import RerankingSession
    case,_=frozen(repository,hybrid)
    record=InternalDirectory(repository.database,OWNER).save({'kind':'Knowledge','data_label':'development_fixture','fields':{
        'Knowledge ID':'DEEP-FROZEN','Knowledge Type':'Checklist','Title':'Fictional deep review',
        'Reusable Content':'Event photography','Access Scope':'Restricted','Review Due Date':date.today().isoformat()}})
    docs=candidates();docs[-1]['directory_record_id']=record['id'];scorer=Scorer()
    class Tomorrow(date):
        @classmethod
        def today(cls):return date.today()+timedelta(days=1)
    scorer.callback=lambda:monkeypatch.setattr('saqr.storage.directory.date',Tomorrow)
    stage=RerankingSession(RerankingControl(mode=mode,manifest=scorer.manifest),deadline=monotonic()+5,
        scorer=scorer,work=eval.FrozenWork(repository.database,OWNER,case))
    assert record['id'] not in [s.get('directory_record_id') for s in docs[:8]]
    with repository.database.read_snapshot():
        with pytest.raises(PermissionError,match='eligibility expired'):
            stage.run('camera',docs,docs[:8],pool_count=1,fixture=True)
    assert scorer.calls



def test_missing_role_contract_blocks_implementation_identity(monkeypatch):
    original=Path.read_bytes
    target=Path(__file__).parents[2]/'backend/src/saqr/contracts/agent_roles.json'
    def missing(path):
        if path==target:raise FileNotFoundError('Missing role contract')
        return original(path)
    monkeypatch.setattr(Path,'read_bytes',missing)
    with pytest.raises(FileNotFoundError,match='Missing role contract'):
        eval.implementation_digest()
