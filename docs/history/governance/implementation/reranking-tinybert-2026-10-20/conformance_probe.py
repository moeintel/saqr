"""Reproducible synthetic, network-denied actual-model probe; no runtime data.
Run from backend: uv run python ../docs/governance/implementation/reranking-tinybert-2026-10-20/conformance_probe.py
Provision both reviewed model roots first. Results are engineering evidence only.
"""
from pathlib import Path
import sys,json,time,statistics,tempfile,resource,argparse
from datetime import UTC,datetime
from unittest.mock import patch
import numpy as np
r=Path(__file__).resolve().parents[4];sys.path[:0]=[str(r/'evaluations/research'),str(r/'tests/integration')]
from saqr.contracts.retrieval import RerankerManifest,RerankingControl
from saqr.model_service.reranking import LocalReranker,RerankerUnavailable
from saqr.workflows.reranking import RerankingSession,window
from saqr.storage.database import Database,json_text
from saqr.storage.repository import CaseRepository
from saqr.controls.access import AccessService
from saqr.controls.settings import SettingsService
from saqr.storage.supplier_index import SupplierIndex
from saqr.storage.directory import InternalDirectory
from saqr.workflows.embedding_build import EmbeddingBuilds
from saqr.model_service.embeddings import LocalEncoder
from saqr.contracts.retrieval import EmbeddingManifest
from reranking import evaluate
from test_supplier_index import profile,document
OWNER='principal_development_owner'
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--manifest',type=Path,default=r/'config/reranking-tinybert.example.json');parser.add_argument('--output-dir',type=Path,default=Path(__file__).parent);args=parser.parse_args();g=args.output_dir;g.mkdir(parents=True,exist_ok=True);m=RerankerManifest.model_validate(json.loads(args.manifest.read_text())['reranking']['manifest'])
class Work:
 def guard(self,**kw):pass
 def checkpoint(self,*a,**k):pass
with patch('socket.socket.connect',side_effect=AssertionError('Approved offline conformance cannot connect')):
 start=time.perf_counter();s=LocalReranker(m);load=(time.perf_counter()-start)*1000
 pairs=[('event photography in Dubai','Fictional studio provides event photography in Dubai.'),('event photography in Dubai','Fictional industrial steel wholesaler in London.')]
 scores=s.score(pairs,deadline=time.monotonic()+5)
 # Independent direct session: TinyBERT is not a FastEmbed catalogue model.
 # This checks driver I/O parity against the same pinned ONNX graph, not model quality.
 import onnxruntime as ort
 from tokenizers import Tokenizer
 reference=Tokenizer.from_file(str(s.folder/'tokenizer.json'));reference.no_truncation();reference.enable_padding(pad_id=0,pad_token='[PAD]')
 options=ort.SessionOptions();options.intra_op_num_threads=2;options.inter_op_num_threads=2
 runtime=ort.InferenceSession(str(s.folder/'onnx/model.onnx'),sess_options=options,providers=['CPUExecutionProvider'])
 encodings=reference.encode_batch(pairs)
 tokenized={key:np.array([getattr(e,field) for e in encodings],dtype=np.int64) for key,field in [('input_ids','ids'),('attention_mask','attention_mask'),('token_type_ids','type_ids')]}
 direct=runtime.run(None,tokenized)[0][:,0]
 assert np.allclose(scores,direct,rtol=1e-6,atol=1e-6) and scores[0]>scores[1] and scores[1]<0
 try:s.score([('word '*600,'tail not omitted')],deadline=time.monotonic()+5);raise AssertionError('Long pair was accepted')
 except RerankerUnavailable:pass
 long='lead '*100+'NOT AVAILABLE IDENTIFIER ZX12345'
 full=s.tokenizer.encode('camera crew',long,add_special_tokens=True).ids;actual=s._inference_tokenizer.encode_batch([('camera crew',long)])[0]
 assert [i for i,b in zip(actual.ids,actual.attention_mask) if b]==full
 probes=[]
 for pools in (1,2):
  for count in (5,10,20):
   samples=[];outcomes=[]
   for repeat in range(20):
    st=time.perf_counter();stage=RerankingSession(RerankingControl(mode='experiment',manifest=m),deadline=time.monotonic()+5,scorer=s,work=Work())
    for pool in range(pools):
     docs=[]
     for i in range(count):
      a=f'Fictional Studio {i} provides event photography and camera crew in Dubai.';b=f'Fictional Studio {i} covers corporate meetings with a local shutter team.';text=a+' '+b
      docs.append({'index_document_id':f'fixture-{pool}-{i}','text':text,'retrieval_passage':window(text,0,len(a)),'retrieval_anchors':[window(text,0,len(a),origin='lexical'),window(text,len(a)+1,len(text),origin='vector')]})
     _,receipt=stage.run('event photography in Dubai',docs,docs[:8],pool_count=pools,fixture=True);outcomes.append(receipt['actual_stage'])
    samples.append((time.perf_counter()-st)*1000)
   probes.append({'pools':pools,'candidates_per_pool':count,'pairs_max':pools*count*2,'samples':20,'warm_p95_ms':sorted(samples)[18],'max_ms':max(samples),'applied':outcomes.count('applied'),'fallback':outcomes.count('fallback'),'input':'Short diverse fictional service passages; boundary-length timing is separately measured in native scale probe'})
 with tempfile.TemporaryDirectory(prefix='saqr-rerank-real-fixture-') as folder:
  db=Database(Path(folder)/'fixture.db');db.migrate();repo=CaseRepository(db);AccessService(db).ensure_development_principal();SettingsService(db,{'category':'Marketing & Media','jurisdiction':'Dubai','primary_language':'en'}).ensure_initial_config(OWNER)
  case=repo.create_case(title='Fictional retrieval comparison',description='No real supplier claims',category='Marketing & Media',jurisdiction='Dubai',language='en',mandate={'allowed_actions':[],'purchase_authority':False},completion={'minimum_comparable_quotes':1},requirements=[],unresolved=[],data_label='development_fixture')
  AccessService(db).grant_case(OWNER,case,'owner',granted_by='offline-conformance');index=SupplierIndex(db);profile(index);mapping={};public={}
  for slug,text,grade in [('alpha','Fictional Alpha offers event photography and camera crews in Dubai.',3),('beta','Fictional Beta offers only catering in Dubai; photography is not offered.',0),('gamma','Fictional Gamma supplies Dubai shutter teams for event coverage.',2),('delta','Fictional Delta supplies industrial steel to London.',0)]:
   ident=index.publish('photo-hub',document(url=f'https://{slug}.example.com/services',supplier_name='Fictional '+slug,supplier_website=f'https://{slug}.example.com/',text=text));mapping[ident]={'supplier_id':slug,'pool':'public_index'};public[slug]=grade
  private={};evidence=[]
  for i,service,grade in [(1,'Event photography and camera crew in Dubai',3),(2,'Industrial freight and steel; no event photography',0)]:
   d=InternalDirectory(db,OWNER).save({'kind':'Suppliers','data_label':'development_fixture','fields':{'Supplier ID':f'P{i}','Supplier Name':f'Fictional Private {i}','Products or Services':service,'Primary Category':'Marketing & Media','Areas Served':'Dubai','Access Scope':'Restricted'}})
   mapping[d['id']]={'supplier_id':f'private{i}','pool':'internal_directory'};private[f'private{i}']=grade
   if i==1:evidence.append({'source_id':d['id'],'passage':'Event photography','condition':'service'})
  em=json.loads((r/'config/retrieval.example.json').read_text())['manifest'];enc=LocalEncoder(EmbeddingManifest.model_validate(em))
  row=db.fetch_one("SELECT * FROM operating_config_versions WHERE status='active'");cfg=json.loads(row['config_json']);cfg['retrieval']={'mode':'bm25','manifest':em};db.execute('UPDATE operating_config_versions SET config_json=? WHERE id=?',(json_text(cfg),row['id']))
  for pool in ('public_index','internal_directory'):
   builder=EmbeddingBuilds(db,encoder=enc);job=builder.start({'expected_config_id':row['id'],'request_key':'build-'+pool,'pool':pool,'case_id':case,'fixture':True,'seconds':300},actor=OWNER)
   for _ in range(50):
    result=builder.step(job['id'])
    if result['status'] not in ('queued','running'):break
   assert result['status']=='completed',result
  labels={'schema_version':'native-reranking-v1','reuse_basis':'Author-constructed fictional comparison for actual offline model plumbing only','primary_base':'hybrid','split':'dev','label_provenance':{'synthetic':True,'independent':False,'blinded':False,'reviewer':'fixture author'},'sources':mapping,'queries':[]}
  for i,(split,text) in enumerate([('dev','event photography in Dubai'),('test','camera crew for Dubai events')]):labels['queries'].append({'id':str(i),'family_id':str(i),'near_duplicate_group':str(i),'split':split,'text':text,'judgments':{'public_index':public,'internal_directory':private},'evidence':evidence})
  dev=evaluate(db.path,labels,m.model_dump(),case_id=case,actor=OWNER,scorer=s,embedding_manifest=em,encoder=enc,floor=.1)
  (g/'REAL_MODEL_DEVELOPMENT_FIXTURE_REPORT.json').write_text(json.dumps(dev,indent=2)+'\n')
  calibration={k:dev[k] for k in ('snapshot_hash','label_snapshot_hash','manifest_digest','primary_base','scoring_protocol')};(g/'FIXTURE_CALIBRATION.json').write_text(json.dumps(calibration,indent=2)+'\n')
  labels['split']='test';report=evaluate(db.path,labels,m.model_dump(),case_id=case,actor=OWNER,scorer=s,embedding_manifest=em,encoder=enc,floor=.1,calibration=calibration)
  assert {x['method'] for x in report['rows']}=={'A_current_bm25','B_bm25_common','C_bm25_reranked','D_hybrid_common','E_hybrid_reranked'} and not report['promoted']
  (g/'REAL_MODEL_FIXTURE_REPORT.json').write_text(json.dumps(report,indent=2)+'\n')
(g/'SCORER_CONFORMANCE.json').write_text(json.dumps({'status':'passed','model':m.model,'manifest_digest':m.digest,'cold_load_ms':load,'actual_scores':scores,'raw_onnx_score_parity':True,'parity_reference':'Independent ONNX session and tokenizer, same reviewed graph; not FastEmbed or a quality oracle','actual_full_pair_ids_match':True,'oversized_pair_rejected':True,'runtime':'Python 3.14 ARM64; existing pinned optional CPU runtime; two threads','network_calls':0,'language_model_calls':0,'quality_proven':False,'probes':probes,'peak_process_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss},indent=2)+'\n')
print('Actual-model conformance, 80-pair microprobes and five-arm synthetic native comparison passed; no promotion')
