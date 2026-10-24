from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import contextmanager
from copy import deepcopy
import json,socket,sys
root=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(root/'backend/src'),str(root/'tests'),str(root/'tests/integration')]
from saqr.storage.database import Database,json_text,read_json
from saqr.storage.repository import CaseRepository
from saqr.workflows.market_research import research_view
from saqr.workflows.research_methods import ready_supported,record_answer
import saqr.workflows.market_research as flow_module
import saqr.workflows.research_methods as methods
from test_market_research_loop import start
from test_research_methods import candidate_with_questions,evidence,review_saved_state

def blocked(*args,**kwargs):raise AssertionError('Audit probes prohibit live network')
socket.socket.connect=blocked
results=[]
def repo_for(base,name):
 db=Database(Path(base)/name/'audit.db');db.migrate();return CaseRepository(db)
with TemporaryDirectory(prefix='saqr-research-audit-') as tmp:
 repo=repo_for(tmp,'handoff');case,flow,*_=start(repo);done=flow.drive(case);c=done['state']['candidates'][0]
 original=flow_module.save_questions
 def unavailable(*args,**kwargs):raise RuntimeError('Injected question persistence failure')
 flow_module.save_questions=unavailable
 try:
  flow.save_candidate(case,**{k:c[k] for k in ('source_id','name','website','passage')},handoff_to='qualification')
 except RuntimeError as exc:
  results.append({'probe':'atomic_candidate_handoff','result':'reproduced_partial_commit','error':str(exc),'suppliers_remaining':len(repo.suppliers(case)),'evidence_remaining':len(repo.evidence(case)),'handover_recorded':bool(repo.agent_entries(case).get('qualification'))})
 finally:flow_module.save_questions=original

 repo=repo_for(tmp,'answer-race');case,flow,model,c,supplier,q=candidate_with_questions(repo);eid=evidence(repo,case,supplier)
 fixed='2026-10-18T12:00:00+00:00';repo.database.execute('UPDATE market_research SET updated_at=? WHERE case_id=?',(fixed,case))
 old_flow_time,old_methods_time=flow_module.utc_now,methods.utc_now
 flow_module.utc_now=lambda:fixed;methods.utc_now=lambda:fixed
 original_tx=repo.database.transaction;armed=True;interleave={}
 @contextmanager
 def race_transaction():
  global armed
  if armed:
   armed=False
   flow.control(case,{'action':'resume'})
   live=flow.step(case)
   interleave.update(status=live['status'],phase=live['state']['phase'],pending=live['state']['pending'])
  with original_tx() as con:yield con
 repo.database.transaction=race_transaction
 try:
  accepted=record_answer(repo,case,q,eid)
  after=research_view(repo,case)
  results.append({'probe':'same_second_answer_state_race','result':'accepted_after_concurrent_resume_and_step','interleaved_state':interleave,'after_status':after['status'],'after_phase':after['state']['phase'],'after_pending':after['state']['pending'],'answer_returned':bool(accepted),'updated_at':after['updated_at']})
 except Exception as exc:results.append({'probe':'same_second_answer_state_race','result':'rejected','error':repr(exc),'interleaved_state':interleave})
 finally:
  repo.database.transaction=original_tx;flow_module.utc_now=old_flow_time;methods.utc_now=old_methods_time

 repo=repo_for(tmp,'freshness');case,flow,*_=start(repo);state=flow.drive(case)['state'];state=deepcopy(state)
 for s in state['sources']:s['retrieved_at']='2000-01-01T00:00:00+00:00';s.pop('valid_until',None)
 reviewed=review_saved_state(repo,case,flow,state)
 results.append({'probe':'old_page_without_valid_until','result':'research_ready_with_old_date','ready_supported':ready_supported(reviewed),'status':research_view(repo,case)['status'],'source_dates':[s['retrieved_at'] for s in reviewed['sources']],'classification':'design_gap_no_question_specific_age_rule'})

 repo=repo_for(tmp,'source-policy');case,flow,*_=start(repo);state=deepcopy(flow.drive(case)['state']);s=state['sources'][-1]
 text='Example Studio states it is an authorized reseller.';s['text']+=' '+text
 state['candidates'][0]['claims']=[{'claim_key':'authorization','statement':text,'source_id':s['id'],'passage':text,'source_type':'page','evidence_state':'supplier_stated','source_relationship':'supplier','retrieved_at':s['retrieved_at']}]
 reviewed=review_saved_state(repo,case,flow,state)
 results.append({'probe':'issuer_requirement_not_enforced','result':'self_statement_can_be_source_reviewed','status':research_view(repo,case)['status'],'claim_source':s['url'],'claim_label':reviewed['candidates'][0]['claims'][0]['evidence_state'],'classification':'design_gap_source_family_policy_not_existing_qualification_bypass'})

out=Path('/tmp/saqr-research-architecture-probes.json');out.write_text(json.dumps(results,indent=2));print(out.read_text())
