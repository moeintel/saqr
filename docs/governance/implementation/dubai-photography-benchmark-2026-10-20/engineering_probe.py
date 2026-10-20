"""Actual local models on fictional native evidence. No real sourcing-quality claim."""
import json
from pathlib import Path
import sys
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT/'evaluations/research'),str(ROOT/'tests/integration')]
from benchmark import backup,save,review_pack
from reranking import evaluate,METHODS
from saqr.contracts.retrieval import EmbeddingManifest,RerankerManifest
from saqr.model_service.reranking import local_reranker
from saqr.model_service.embeddings import LocalEncoder
from saqr.storage.database import Database,json_text
from saqr.storage.repository import CaseRepository
from saqr.storage.directory import InternalDirectory
from saqr.storage.supplier_index import SupplierIndex
from saqr.controls.access import AccessService
from saqr.controls.settings import SettingsService
from saqr.workflows.embedding_build import EmbeddingBuilds
from test_supplier_index import profile,document
from time import monotonic

folder=Path(sys.argv[1]).resolve();folder.mkdir(parents=True,exist_ok=False)
owner='principal_development_owner'
with patch('socket.socket.connect',side_effect=AssertionError('Offline engineering proof cannot connect')):
    db=Database(folder/'fixture.db');db.migrate();repo=CaseRepository(db)
    AccessService(db).ensure_development_principal()
    SettingsService(db,{'category':'Marketing & Media','jurisdiction':'Dubai','primary_language':'en'}).ensure_initial_config(owner)
    case=repo.create_case(title='Fictional benchmark engineering',description='Not real supplier quality data',
        category='Marketing & Media',jurisdiction='Dubai',language='en',mandate={'allowed_actions':[],'purchase_authority':False},
        completion={'minimum_comparable_quotes':1},requirements=[],unresolved=[],data_label='development_fixture')
    AccessService(db).grant_case(owner,case,'owner',granted_by='offline-engineering')
    index=SupplierIndex(db);profile(index);mapping={};public={};private={};evidence=[]
    for slug,text,grade in [('alpha','Fictional Alpha provides event photography and camera crews in Dubai.',3),
            ('beta','Fictional Beta offers catering only; no photography in Dubai.',0),
            ('gamma','Fictional Gamma supplies Dubai shutter teams for events.',2)]:
        ident=index.publish('photo-hub',document(url=f'https://{slug}.example.com/services',supplier_name='Fictional '+slug,
            supplier_website=f'https://{slug}.example.com/',text=text))
        mapping[ident]={'supplier_id':slug,'pool':'public_index'};public[slug]=grade
    for n,service,grade in [(1,'Event photography and camera crew',3),(2,'Industrial freight; no photography',0)]:
        record=InternalDirectory(db,owner).save({'kind':'Suppliers','data_label':'development_fixture','fields':{
            'Supplier ID':f'P{n}','Supplier Name':f'Fictional Private {n}','Products or Services':service,
            'Primary Category':'Marketing & Media','Areas Served':'Dubai','Access Scope':'Restricted'}})
        mapping[record['id']]={'supplier_id':f'private{n}','pool':'internal_directory'};private[f'private{n}']=grade
        if n==1:evidence.append({'source_id':record['id'],'passage':'Event photography','condition':'service','critical':True})
    em=json.loads((ROOT/'config/retrieval.example.json').read_text())['manifest']
    encoder=LocalEncoder(EmbeddingManifest.model_validate(em))
    row=db.fetch_one("SELECT * FROM operating_config_versions WHERE status='active'")
    cfg=json.loads(row['config_json']);cfg['retrieval']={'mode':'bm25','manifest':em}
    db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',(json_text(cfg),row['id']))
    for pool in ('public_index','internal_directory'):
        flow=EmbeddingBuilds(db,encoder=encoder)
        job=flow.start({'expected_config_id':row['id'],'request_key':'build-'+pool,'pool':pool,'case_id':case,'fixture':True,'seconds':300},actor=owner)
        for _ in range(100):
            result=flow.step(job['id'])
            if result['status'] not in ('queued','running'):break
        assert result['status']=='completed',result
    labels={'schema_version':'native-reranking-v1','reuse_basis':'Fictional authored actual-model engineering proof only',
        'primary_base':'hybrid','split':'dev','label_provenance':{'synthetic':True,'independent':False,'blinded':False,'reviewer':'fixture author'},
        'sources':mapping,'queries':[]}
    for n,(split,text) in enumerate([('dev','event photography in Dubai'),('test','camera crew for Dubai events')]):
        labels['queries'].append({'id':str(n),'family_id':str(n),'near_duplicate_group':str(n),'split':split,'text':text,
            'judgments':{'public_index':public,'internal_directory':private},'evidence':evidence})
    snap=folder/'frozen.db';backup(db.path,snap)
    m=json.loads((ROOT/'config/reranking-tinybert.example.json').read_text())['reranking']['manifest']
    scorer=local_reranker(RerankerManifest.model_validate(m),deadline=monotonic()+5)
    dev=evaluate(snap,labels,m,case_id=case,actor=owner,scorer=scorer,embedding_manifest=em,encoder=encoder,floor=.1)
    assert set(METHODS)<={r['method'] for r in dev['rows']} and not dev['unavailable']
    calibration={k:dev[k] for k in ('snapshot_hash','label_snapshot_hash','manifest_digest','primary_base','scoring_protocol')}
    save(folder/'labels-dev.json',labels);save(folder/'calibration.json',calibration)
    labels['split']='test'
    test=evaluate(snap,labels,m,case_id=case,actor=owner,scorer=scorer,embedding_manifest=em,encoder=encoder,floor=.1,calibration=calibration)
    assert {r['method'] for r in test['rows']}==set(METHODS) and not test['promoted']
    pack,key=review_pack(snap,labels,owner,case,41)
    assert len(pack['items'])==10
    report={'status':'passed','fixture':True,'independent_labels':False,'real_supplier_quality_proven':False,
        'native_methods':sorted({r['method'] for r in test['rows']}),'both_pools':True,'native_classes_preserved':test['native_classes_preserved'],
        'snapshot_unchanged':test['original_snapshot_unchanged'],'benchmark_comparisons':test['benchmark'],
        'blinded_review_items':len(pack['items']),'network_calls':0,'language_model_calls':0,'runtime_activated':False,'promoted':False}
    save(folder/'engineering-report.json',report)
    save(folder/'run-inputs.json',{'snapshot':str(snap),'labels':str(folder/'labels-dev.json'),'case_id':case,'actor':owner})
print(json.dumps({'status':'passed','output':str(folder),'quality_proven':False}))
