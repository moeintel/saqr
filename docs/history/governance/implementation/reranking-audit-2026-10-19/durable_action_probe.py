"""Actual CPU scorer inside a finite leased public fixture action; no live operations.
Run with backend environment and provisioned SAQR_RERANKER_ROOT. Tiny control only.
"""
from pathlib import Path
import sys,json,tempfile,time
from unittest.mock import patch
r=Path(__file__).resolve().parents[4];sys.path[:0]=[str(r/'tests'),str(r/'tests/integration')]
from saqr.storage.database import Database,read_json,json_text
from saqr.storage.repository import CaseRepository
from saqr.controls.access import AccessService
from saqr.controls.settings import SettingsService
from test_owned_research_flow import owned
with tempfile.TemporaryDirectory(prefix='saqr-actual-durable-rerank-') as folder,patch('socket.socket.connect',side_effect=AssertionError('No live network')):
 db=Database(Path(folder)/'fixture.db');db.migrate();repo=CaseRepository(db);AccessService(db).ensure_development_principal();SettingsService(db,{'category':'Marketing & Media','jurisdiction':'Dubai','primary_language':'en'}).ensure_initial_config('principal_development_owner')
 row=db.fetch_one("SELECT * FROM operating_config_versions WHERE status='active'");cfg=read_json(row['config_json']);cfg['retrieval']=json.loads((r/'config/reranking.example.json').read_text());cfg['retrieval']['reranking']['mode']='experiment';db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',(json_text(cfg),row['id']))
 case,flow,_=owned(repo);start=time.perf_counter();view=flow.drive(case);wall=(time.perf_counter()-start)*1000
 assert view['status']=='ready_for_qualification',view['reason']
 actions=[]
 for a in db.fetch_all("SELECT * FROM research_actions WHERE case_id=? AND kind='search'",(case,)):
  result=read_json(a['result_json']);receipt=result['retrieval']['pools']['public_index']['retrieval']['reranking'];usage=result['local_reranking_usage']
  assert receipt['actual_stage']=='applied' and usage['known_pairs']>0 and usage['uncertain_pairs']==0 and len(usage['batches'])>0
  actions.append({'duration_ms':result['retrieval']['duration_ms'],'stage_ms':receipt['wall_ms'],'known_pairs':usage['known_pairs'],'uncertain_pairs':usage['uncertain_pairs'],'batch_statuses':[b['status'] for b in usage['batches']]})
 candidate=view['state']['candidates'][0];saved=flow.save_candidate(case,**{k:candidate[k] for k in ('source_id','name','website','passage')},expected_review_fingerprint=view['state']['review_fingerprint'],handoff_to='qualification');assert repo.require_supplier(case,saved['id'])['qualification_status']=='unknown'
 output={'status':'passed','fixture_only':True,'actual_reviewed_cpu_scorer':True,'real_durable_action_reservation_and_batch_checkpoints':True,'complete_review_and_atomic_handoff':True,'qualification_status':'unknown','search_actions':actions,'total_fixture_flow_ms':wall,'network_calls':0,'live_language_model_calls':0,'planner':'injected development replay; no live model','runtime_database_modified':False,'promotion':False,'limitations':'One small public fixture, including actual SQL usage writes and leases; not 80-pair, private/mixed-pool, contention or target-scale proof.'}
 (Path(__file__).resolve().parent/'DURABLE_ACTION_CONFORMANCE.json').write_text(json.dumps(output,indent=2)+'\n');print(json.dumps(output))
