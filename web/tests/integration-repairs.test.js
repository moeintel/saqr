import test from 'node:test';
import assert from 'node:assert/strict';
import {renderTab} from '../src/cases/workspace.js';
import {agentPortfolio} from '../src/cases/desk.js';
import {nextAction,workState} from '../src/cases/presentation.js';
import {renderSettingsCenter,renderSettingsDialog} from '../src/settings-center.js';
import {recordedJourney} from '../src/components/workflow-view.js';

const data={id:'case',title:'Fixture',description:'Fixture need',status:'active',active_requirement_version:1,
  requirements:{requirements:[{key:'lead_time_days',label:'Delivery',value:10,operator:'lte',mandatory:true}]},
  suppliers:[],questions:[],messages:[],evidence:[],quotations:[],drafts:[],activity:[],documents:[],agent_analyses:[]};
const personal={values:{visual_style:'precision',appearance:'light',text_scale:'standard',assistant:'mira',reduced_motion:false}};

test('qualification shows its own current checks without a commercial decision',()=>{
  const html=renderTab({...data,qualifications:[{supplier_id:'s',supplier_name:'Current supplier',is_stale:false,
    gates:[{key:'lead_time_days',label:'Delivery',status:'pass',expected:10,actual:5}]}]},'agent-qualification');
  assert.match(html,/Current supplier/);
  assert.match(html,/Meets requirement/);
});

test('saved answers remain visible after all questions are resolved',()=>{
  const html=renderTab({...data,questions:[{id:'q',question:'Which date?',answer:'14 May 2027',status:'resolved'}]},'agent-brief');
  assert.match(html,/Your saved answers/);
  assert.match(html,/14 May 2027/);
  assert.match(html,/update the requirements above/);
});

test('Command sees independent research and opens its workspace',()=>{
  const item={...data,run:null,data_label:'user_supplied',agent_activity:{research:{status:'queued',detail:'Research queued'}},
    execution:{state:'queued',case_processing:false}};
  assert.equal(agentPortfolio([item]).find(a=>a.stage==='research').assignments.length,1);
  assert.equal(workState(item).label,'Research queued');
  assert.equal(nextAction(item).view,'agent-research');
});

test('Command prioritizes a current decision over completed research',()=>{
  const item={...data,status:'decision_ready',agent_activity:{research:{status:'diminishing_returns'}},
    latest_decision_package:{is_stale:false,status:'decision_ready',recommendation:{reason:'Lowest supported offer'},
      comparison:[{eligible:true},{eligible:true}]}};
  assert.equal(workState(item).label,'Decision ready · 2 comparable');
  assert.equal(nextAction(item).view,'decision');
  assert.equal(workState({...item,replies_needing_review:1}).label,'Reply needs review');
});

test('case journey and supplier fit reflect independent current qualification',()=>{
  const item={...data,run:null,suppliers:[{id:'s',name:'Checked supplier'}], requirement_versions:[],
    agent_activity:{research:{status:'queued'},qualification:{status:'complete'}},
    qualifications:[{supplier_id:'s',is_stale:false,gates:[{status:'pass'}]}]};
  assert.deepEqual(recordedJourney(item).completed,[true,false,true,false,false]);
  assert.equal(recordedJourney(item).recorded[2],true);
  const html=renderTab(item,'desk');
  assert.match(html,/Current mandatory terms supported/);
  assert.match(html,/Research queued/);
  assert.match(html,/Not comparable/);
  item.qualifications[0].is_stale=true;
  assert.equal(recordedJourney(item).completed[2],false);
});

test('Settings reports running scope rather than silently substituting recorded policy',()=>{
  const administration={runtime:{operating_scope:{category:'Released scope',jurisdiction:'UAE',primary_language:'en'},session_minutes:15},
    configurations:[{status:'active',version:2,config:{operating_scope:{category:'Old recorded scope'},session_minutes:15,retention:{}}}],permissions:[],integrations:{},operations:{}};
  const html=renderSettingsCenter({section:'overview',roles:['operator'],personal,administration});
  assert.match(html,/Released scope/);
  assert.doesNotMatch(html,/Old recorded scope/);
  assert.match(html,/15 minutes · new sign-ins/);
});

test('source title and metadata identify the same current authority',()=>{
  const html=renderSettingsCenter({section:'sources',roles:['researcher'],personal,academic:{artifacts:{}}});
  assert.match(html,/Locked Fall 2026 Final Proposal/);
  assert.match(html,/saqr-fall-2026-final\.pdf/);
  assert.doesNotMatch(html,/Locked Master Proposal v1\.1(?!\d)/);
});

test('configuration review leaves released category and jurisdiction read-only',()=>{
  const html=renderSettingsDialog('configuration',{administration:{runtime:{operating_scope:{category:'Released scope',jurisdiction:'UAE'}},
    configurations:[{status:'active',config:{operating_scope:{category:'Old'},session_minutes:15,retention:{}}}]}});
  assert.match(html,/name="category"[^>]*readonly/);
  assert.match(html,/name="jurisdiction"[^>]*readonly/);
  assert.match(html,/Session duration applies to new sign-ins/);
});
