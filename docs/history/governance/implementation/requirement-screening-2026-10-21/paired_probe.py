"""Offline paired screening controls; authored cases, never sourcing-quality labels."""
from pathlib import Path
import json,sys,socket,tempfile,hashlib
from copy import deepcopy
from time import monotonic
ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT/'backend/src'),str(ROOT/'tests/integration')]
def blocked(*a,**kw):raise AssertionError('Network forbidden in screening probe')
socket.socket.connect=blocked;socket.getaddrinfo=blocked
from saqr.storage.database import Database,json_text
from saqr.storage.repository import CaseRepository
from saqr.workflows.research_requirements import RequirementScreen
from saqr.workflows.saved_case_retrieval import inventory,lexical
from saqr.workflows.hybrid_retrieval import HybridRetrieval
from saqr.workflows.embedding_build import EmbeddingBuilds
from test_hybrid_retrieval import hybrid,OWNER
from test_requirement_screening import make_case,fact
with tempfile.TemporaryDirectory(prefix='screen-paired-') as tmp:
 db=Database(Path(tmp)/'probe.db');db.migrate()
 fixture=hybrid.__wrapped__(CaseRepository(db));flow,cid,state=make_case(fixture)
 labels={};_,eid=fact(flow,cid,3);labels[eid]='valid'
 _,eid=fact(flow,cid,1);labels[eid]='known_mismatch'
 _,eid=fact(flow,cid,3,key='different_metric');labels[eid]='unknown_metric'
 sid,a=fact(flow,cid,1);_,b=fact(flow,cid,3,supplier_id=sid);labels.update({a:'conflicting',b:'conflicting'})
 sid=flow.repository.add_supplier(cid,name='Multiple Offers',website='https://offers.example/',data_label='development_fixture')
 for ref,value,label in [('small',1,'failed_item'),('large',3,'valid_item')]:
  _,eid=fact(flow,cid,{'value':value,'unit':None,'subject_kind':'item','subject_ref':ref,'case_id':cid,'requirement_version':1},supplier_id=sid,scope='item:'+ref);labels[eid]=label
 unit_supplier=flow.repository.add_supplier(cid,name='Unit Test Studio',website='https://units.example/',data_label='development_fixture')
 _,eid=fact(flow,cid,{'value':1,'unit':'unknown_units','subject_kind':'company','subject_ref':unit_supplier},supplier_id=unit_supplier);labels[eid]='unit_mismatch'
 # Use another company for the differently typed fact: do not turn a conflict
 # introduced by the probe into evidence about either offer.
 # All data here are authored fixture evidence in the disposable database.
 jobs=EmbeddingBuilds(db,encoder=fixture[2]);job=jobs.start({'expected_config_id':fixture[3],'request_key':'paired-build','pool':'saved_case','case_id':cid,'fixture':True,'this_case_only':True},actor=OWNER)
 for _ in range(20):
  if jobs.step(job['id'])['status'] not in {'queued','running'}:break
 assert jobs.get(job['id'],actor=OWNER)['status']=='completed'
 sources=inventory(db,OWNER,cid,category='Marketing & Media',area='Dubai',this_case_only=True)
 screen=RequirementScreen(db,state,cid,deadline=monotonic()+5);eligible=screen.select({'saved_case':sources})['saved_case'];receipt=screen.finish({'saved_case':eligible})
 expected_excluded={'known_mismatch','failed_item'}
 excluded={labels[s['id']] for s in sources if s['id'] not in {k['id'] for k in eligible}}
 assert excluded==expected_excluded,(excluded,expected_excluded)
 arms={}
 for name,selection in [('baseline',sources),('screened',eligible)]:
  lexical_rows=lexical(db,selection,'photography',limit=20)
  rows,channel=HybridRetrieval(db,fixture[1],fixture=True,encoder=fixture[2]).pool('saved_case','photography',lexical_rows,lambda:selection)
  assert channel['actual_method']=='hybrid' and not channel['fallback_reason']
  arms[name]={'selection':sorted(labels[s['id']] for s in selection),'lexical_candidates':len(channel['lexical']),'vector_candidates':len(channel['vector']),
   'delivered':[labels[s['id']] for s in rows],'method':channel['actual_method']}
 assert all(label not in arms['screened']['delivered'] for label in expected_excluded)
 assert set(arms['screened']['delivered'])=={'valid','unknown_metric','conflicting','valid_item','unit_mismatch'}
 result={'data_class':'authored_fixture','quality_proof':False,'same_frozen_query':True,'same_frozen_corpus':True,'ranker_configuration_unchanged':True,
  'fusion':'RRF60','reranking':'off in both paired fixture arms; active TinyBERT separately verified on private native copy',
  'expected_excluded_labels':sorted(expected_excluded),'actual_excluded_labels':sorted(excluded),'arms':arms,
  'notes':['Top-k can admit new survivors and fused positions can change after eligibility filtering; scoring settings are unchanged.',
   'Unknowns, contradictions, other offers and missing unit bindings remain eligible.']}
 out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(tempfile.gettempdir())/'saqr-screening-paired.json';out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
