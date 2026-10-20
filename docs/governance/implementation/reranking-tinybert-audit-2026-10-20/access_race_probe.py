"""Actual CPU scorer with native case permission revoked immediately after inference; no live operations.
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
from test_owned_research_flow import DubaiPlanner,Reader
from test_supplier_index import profile,document
from conftest import create_case
from saqr.storage.directory import InternalDirectory
from saqr.storage.supplier_index import SupplierIndex
from saqr.integrations.search.owned_index import SupplierIndexAdapter
from saqr.workflows.market_research import ResearchFlow
with tempfile.TemporaryDirectory(prefix='saqr-actual-durable-rerank-') as folder,patch('socket.socket.connect',side_effect=AssertionError('No live network')):
 db=Database(Path(folder)/'fixture.db');db.migrate();repo=CaseRepository(db);AccessService(db).ensure_development_principal();SettingsService(db,{'category':'Marketing & Media','jurisdiction':'Dubai','primary_language':'en'}).ensure_initial_config('principal_development_owner')
 row=db.fetch_one("SELECT * FROM operating_config_versions WHERE status='active'");cfg=read_json(row['config_json']);cfg['retrieval']=json.loads((r/'config/reranking-tinybert.example.json').read_text());cfg['retrieval']['reranking']['mode']='experiment';db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',(json_text(cfg),row['id']))
 owner='principal_development_owner';index=SupplierIndex(db);profile(index);index.publish('photo-hub',document(text='Example Studio provides photography in Dubai.'))
 InternalDirectory(db,owner).save({'kind':'Suppliers','data_label':'development_fixture','fields':{'Supplier ID':'FULL-PRIVATE','Supplier Name':'Fictional Private Studio','Products or Services':'Event photography in Dubai','Primary Category':'Marketing & Media','Areas Served':'Dubai','Access Scope':'Restricted'}})
 case=create_case(repo);AccessService(db).grant_case(owner,case,'owner',granted_by='offline-conformance')
 flow=ResearchFlow(repo,DubaiPlanner(),SupplierIndexAdapter(db,fixture=True),reader=Reader())
 flow.start(case,{'goal':'Find event photography suppliers serving Dubai','location':'Dubai','category_group':'Marketing & Media','depth':'standard','request_key':'tiny-full-mixed','max_requests':12,'minutes':5},principal_id=owner)
 from saqr.contracts.retrieval import RerankerManifest
 from saqr.model_service.reranking import LocalReranker
 actual=LocalReranker(RerankerManifest.model_validate(cfg['retrieval']['reranking']['manifest']))
 class RevokeAfterScore:
  manifest=actual.manifest
  calls=0
  def offsets(self,text):return actual.offsets(text)
  def pair_tokens(self,q,p):return actual.pair_tokens(q,p)
  def score(self,pairs,*,deadline):
   values=actual.score(pairs,deadline=deadline);self.calls+=1
   AccessService(db).revoke_case(owner,case)
   return values
 scorer=RevokeAfterScore();flow.reranker=scorer
 try:view=flow.step(case)
 except PermissionError:view={'status':'permission_denied'}
 action=db.fetch_one("SELECT * FROM research_actions WHERE case_id=? AND kind='search'",(case,));assert action
 result=read_json(action['result_json']);usage=result['local_reranking_usage']
 assert scorer.calls==1 and usage['known_pairs']>0 and usage['uncertain_pairs']==0
 assert result.get('operational_block')=='source_access',result
 assert not repo.suppliers(case) and view['status']!='ready_for_qualification'
 assert not any(p.get('retrieval',{}).get('reranking',{}).get('ranked') for p in result.get('retrieval',{}).get('pools',{}).values())
 output={'status':'passed','fixture_only':True,'actual_tinybert_inference':True,'actual_native_case_grant_revoked_after_inference':True,'next_dispatch_or_publication_stopped':True,'no_ranked_output_or_handoff':True,'known_pairs':usage['known_pairs'],'uncertain_pairs':usage['uncertain_pairs'],'operational_block':result['operational_block'],'network_calls':0,'runtime_database_written':False,'promotion':False,'quality_proven':False}
 (Path(__file__).resolve().parent/'NATIVE_ACCESS_RACE.json').write_text(json.dumps(output,indent=2)+'\n');print(json.dumps(output))
