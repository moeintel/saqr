"""Actual CPU scoring inside 21 leased mixed-pool fixture searches.

Both local models, native permissions and durable pair checkpoints are real.
Supplier text is fictional/repeated. No network, live model call or runtime DB.
Run with the backend environment and both provisioned local model roots.
"""
from pathlib import Path
from unittest.mock import patch
import json,sys,tempfile,time,math,platform,argparse
root=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(root/'tests'),str(root/'tests/integration')]
from saqr.storage.database import Database,json_text,read_json
from saqr.storage.repository import CaseRepository
from saqr.controls.access import AccessService
from saqr.controls.settings import SettingsService
from saqr.storage.directory import InternalDirectory
from saqr.storage.supplier_index import SupplierIndex
from saqr.model_service.embeddings import LocalEncoder
from saqr.contracts.retrieval import EmbeddingManifest
from saqr.workflows.embedding_build import EmbeddingBuilds
from saqr.workflows.market_research import ResearchFlow
from saqr.integrations.search.owned_index import SupplierIndexAdapter
from test_owned_research_flow import DubaiPlanner
from test_supplier_index import profile,document
OWNER='principal_development_owner'
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--manifest',type=Path,default=root/'config/reranking.example.json');parser.add_argument('--output',type=Path,default=Path(__file__).parent/'DURABLE_MIXED_PERFORMANCE.json');args=parser.parse_args()

def case(repo):
    ident=repo.create_case(title='Fictional mixed-pool timing',description='Synthetic latency control only',category='Marketing & Media',jurisdiction='Dubai',language='en',mandate={'allowed_actions':[],'purchase_authority':False},completion={'minimum_comparable_quotes':1},requirements=[],unresolved=[],data_label='development_fixture')
    AccessService(repo.database).grant_case(OWNER,ident,'owner',granted_by='offline-probe')
    return ident

def p95(values):return sorted(values)[math.ceil(.95*len(values))-1]

with tempfile.TemporaryDirectory(prefix='saqr-durable-mixed-') as folder,patch('socket.socket.connect',side_effect=AssertionError('Offline probe cannot connect')):
    db=Database(Path(folder)/'fixture.db');db.migrate();repo=CaseRepository(db)
    AccessService(db).ensure_development_principal()
    SettingsService(db,{'category':'Marketing & Media','jurisdiction':'Dubai','primary_language':'en'}).ensure_initial_config(OWNER)
    row=db.fetch_one("SELECT * FROM operating_config_versions WHERE status='active'");cfg=read_json(row['config_json'])
    retrieval=json.loads((root/'config/retrieval.example.json').read_text());retrieval.update(mode='hybrid',min_similarity=.1,context_policy='retrieval_windows')
    retrieval['reranking']=json.loads(args.manifest.read_text())['reranking'];retrieval['reranking']['mode']='experiment'
    cfg['retrieval']=retrieval;db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',(json_text(cfg),row['id']))
    index=SupplierIndex(db);profile(index)
    text='Event photography and camera crew in Dubai. '+('Corporate event coverage, lighting, equipment, delivery and local shutter teams. '*60)
    for i in range(20):
        index.publish('photo-hub',document(url=f'https://fictional-{i}.example.com/services',supplier_name=f'Fictional Public {i}',supplier_website=f'https://fictional-{i}.example.com/',text=f'Fictional Public {i}. '+text))
        InternalDirectory(db,OWNER).save({'kind':'Suppliers','data_label':'development_fixture','fields':{'Supplier ID':f'P{i}','Supplier Name':f'Fictional Private {i}','Products or Services':text,'Primary Category':'Marketing & Media','Areas Served':'Dubai','Access Scope':'Restricted'}})
    initial=case(repo);encoder=LocalEncoder(EmbeddingManifest.model_validate(retrieval['manifest']))
    for pool in ('internal_directory','public_index'):
        builder=EmbeddingBuilds(db,encoder=encoder)
        job=builder.start({'expected_config_id':row['id'],'request_key':'mixed-'+pool,'pool':pool,'case_id':initial,'fixture':True,'seconds':300},actor=OWNER)
        for _ in range(200):
            view=builder.step(job['id'])
            if view['status'] not in {'queued','running'}:break
        assert view['status']=='completed',view
    samples=[]
    for repeat in range(21):
        ident=case(repo);flow=ResearchFlow(repo,DubaiPlanner(),SupplierIndexAdapter(db,fixture=True),embedding_encoder=encoder)
        flow.start(ident,{'goal':'Find event photography and camera crew in Dubai','location':'Dubai','category_group':'Marketing & Media','depth':'standard','request_key':f'mixed-{repeat}','max_requests':12,'minutes':5},principal_id=OWNER)
        start=time.perf_counter();view=flow.step(ident);elapsed=(time.perf_counter()-start)*1000
        action=db.fetch_one("SELECT * FROM research_actions WHERE case_id=? AND kind='search'",(ident,));assert action,view
        result=read_json(action['result_json']);r=result['retrieval'];u=result['local_reranking_usage']
        stages={p:r['pools'][p]['retrieval']['reranking'] for p in ('internal_directory','public_index')}
        assert sum(s['known_pairs'] for s in stages.values())==u['known_pairs'],(stages,u)
        assert sum(s['uncertain_pairs'] for s in stages.values())==u['uncertain_pairs'] and u['dispatched_pairs']<=80,(stages,u)
        samples.append({'leased_step_ms':round(elapsed,3),'search_checkpoint_ms':r['duration_ms'],'stage_ms':round(sum(s['wall_ms'] for s in stages.values()),3),'known_pairs':u['known_pairs'],'scoring_call_wall_ms':u['wall_ms'],'dispatched_pairs':u['dispatched_pairs'],'reserved_pairs':u['reserved_pairs'],'uncertain_pairs':u['uncertain_pairs'],'batches':len(u['batches']),'stages':{p:{k:s[k] for k in ('actual_stage','reason','pairs','known_pairs','uncertain_pairs','wall_ms')} for p,s in stages.items()}})
    output={'status':'completed','manifest_digest':stages['public_index']['manifest_digest'],'model':retrieval['reranking']['manifest']['model'],'hardware':platform.platform(),'fixture_only':True,'actual_models_and_document_vectors':True,'durable_reservations_and_batch_writes':True,'pools':2,'candidates_per_pool':20,'passages_per_candidate_max':2,'pairs_per_action_max':80,'warm_samples':20,'cold':samples[0],'warm_leased_step_p95_ms':p95([s['leased_step_ms'] for s in samples[1:]]),'warm_checkpoint_p95_ms':p95([s['search_checkpoint_ms'] for s in samples[1:]]),'warm_stage_p95_ms':p95([s['stage_ms'] for s in samples[1:]]),'fallback_pool_count':sum(s['actual_stage']=='fallback' for x in samples for s in x['stages'].values()),'samples':samples,'network_calls':0,'live_language_model_calls':0,'runtime_database_modified':False,'quality_proven':False,'promoted':False,'infrastructure_cost_aed':None,'limitations':['Fictional repeated text and twenty private/public suppliers only; not independent quality, real permission topology, target deployment or cold filesystem proof.','The leased step includes reservation, native retrieval, actual inference, durable checkpoints and settlement; it does not include a live language-model response or the rest of the sourcing case.']}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:v for k,v in output.items() if k!='samples'}))
