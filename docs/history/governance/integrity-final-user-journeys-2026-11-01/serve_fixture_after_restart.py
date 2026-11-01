"""Offline UI journey harness, exact deployed code, authored records only."""
from pathlib import Path
import os,json,sys
os.umask(0o077)
ROOT=Path('/Users/moe/.codex/private-saqr/releases/integrity-0d661e67')
OUT=Path(__file__).parent
sys.path.insert(0,str(ROOT/'tests'));sys.path.insert(0,str(ROOT/'tests/integration'))
from saqr.api.app import create_app
from saqr.controls.identity import AuthSettings
from saqr.prototype_workspace import seed
from saqr.prototype import PrototypeAllowance
from saqr.prototype_simulation import install_simulation
from saqr.model_service.service import ReplayModelService,ModelResponse,accounted_model
from saqr.integrations.search.replay import DisabledSearchAdapter
from test_market_research_loop import fixture_assessment
class Authored(ReplayModelService):
 def complete(self,request):
  with (OUT/'replay-tasks.jsonl').open('a') as f:f.write(json.dumps({'task':request.task,'case':request.case_id})+'\n')
  if request.task=='intake':
   goal=app.state.repository.require_case(request.case_id)['description']
   body={'facts':[dict(key='product',label='Requested product',role='supplier_requirement',value='photography',origin='buyer_statement',sources=[dict(kind='goal',id=request.case_id,passage=goal)],requirement=dict(key='product',label='Product',value='photography',mandatory=True,operator='contains',value_type='text'))], 'questions':[]}
  elif request.task=='agent_conversation':body={'reply':'Review the saved authored inputs and unresolved terms. Commercial commitments remain with the buyer.','source_ids':[]}
  elif request.task=='rfq':body={'text':'Please confirm the requested quantity and delivery terms.','source_ids':[]}
  elif request.task=='lead_decision':
   ctx=json.loads(request.prompt.rsplit('\n',1)[1]);opts=ctx['options'];qualified={q['supplier_ref'] for q in ctx['native_outcomes']['qualifications'] if q['current'] and q['status']=='qualified'}
   option=next((o for o in opts if o['description'].startswith('Check current supplier')),next((o for o in opts if o.get('supplier_ref') in qualified),None))
   from saqr.workflows.lead_decision import HOLD_REASON
   body={'kind':'execute' if option else 'hold','basis':request.response_schema['properties']['basis']['const'],'option_id':option['option_id'] if option else None,'claims':[],'buyer_question':None,'reason':HOLD_REASON}
  elif request.task=='lead_review':
   ctx=json.loads(request.prompt.rsplit('\n',1)[1]);body={k:{'text_support':'supported','reason':'Authored workflow fixture.'} for k in ctx['items']}
  elif request.task=='research_plan':
   ctx=json.loads(request.prompt.split('\n',1)[1]);source=next(s for s in ctx['sources'] if s['type']=='saved_record')
   body=fixture_assessment({'action':'finish','outcome':'diminishing_returns','rationale':'Date and availability are unresolved in the constructed source.','plan':['Saved supplier capability'],'coverage':[{'area':'Saved supplier capability','status':'needs_supplier','source_ids':[source['id']],'requirement_keys':[]}],'findings':[{'statement':'The constructed passage states photography services in Abu Dhabi.','source_id':source['id'],'passage':source['text']}],'gaps':['Confirm date and availability before supplier qualification.']},ctx)
  else:raise ValueError('Unconfigured fixture task: '+request.task)
  return ModelResponse(body,'development_replay','fixture','1',1,100,50)
app=create_app(database_path=OUT/'fixture/case.db',document_path=OUT/'fixture/documents',mailbox_path=OUT/'fixture/mailbox',web_path=Path('/Users/moe/.codex/worktrees/saqr-e2e-contract-audit/web/dist'),model_service=Authored({}),search_adapter=DisabledSearchAdapter(),auth_settings=AuthSettings(environment='development',mode='development',local_origin='http://127.0.0.1:4369'))
app.state.prototype=PrototypeAllowance(app.state.repository);install_simulation(app)
if '--reuse' not in sys.argv:
 manifest=seed(app);(OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
# Never use PrototypeModelService: this harness permits offline replay only and arms no provider allowance.
app.state.flow.model=accounted_model(Authored({}),app.state.repository)
app.state.flow.search=DisabledSearchAdapter()
if __name__=='__main__':
 import uvicorn
 (OUT/'pid').write_text(str(os.getpid()))
 uvicorn.run(app,host='127.0.0.1',port=4369,log_level='warning',access_log=False)
