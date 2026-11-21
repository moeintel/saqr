import {workingLimitsPanel} from './helpers/working-limits-panel.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import {chatText,renderBriefAiStep,completeBriefAiStep,requirementChanges,renderRequirementChanges,renderBriefDetails,updateRequirementReview,initialRequirementSelection} from '../src/cases/brief-chat.js';
import {bindGoalFirst,renderGoalWorkspace,editedRequirement} from '../src/cases/goal-first.js';

const digest='a'.repeat(64),binding='b'.repeat(64);
const review=task=>({provider:'model.example',model:'fixture',provider_binding:binding,source_digest:digest,task,can_approve:true});
const status=task=>({can_send:true,blockers:[],permission_review:review(task)});
function example() {return {id:'case-one',status:'active',requirements:{requirements:[]},documents:[],suppliers:[],quotations:[],evidence:[],activity:[],agent_conversations:[],
  mandate:{allowed_actions:[],operating_budget:'0'},completion:{},brief_assistance:status('intake'),ai_assistance:status('agent_conversation'),
  goal_first:{original_goal:'Twelve office chairs',draft_version:3,input_version:1,confirmed_requirement_version:null,authority_state:'unconfigured',control_state:'active',input_state:'ready',
    facts:[],questions:[],preparations:[],statements:[{id:'statement-one',body:'Keep the date undecided.',created_at:'2026-10-27T12:00:01Z'}]}};}
const consent=(task='intake')=>({task,sourceDigest:digest,providerBinding:binding,statementId:'statement-one',reason:'Reviewed authored fixture data for this single finite AI action.',terms:true,requestKey:'one-explicit-intent'});
function apiFor(data,change=()=>{}) {
  const calls=[];
  return {calls,async approveProviderData(id,body){calls.push(['approval',id,body]);},async getCase(id){calls.push(['read',id]);const fresh=structuredClone(data);change(fresh);return fresh;},
    async prepareGoal(id,body){calls.push(['prepare',id,body]);return {status:'succeeded'};},async converse(id,agent,body){calls.push(['reply',id,agent,body]);return {reply:'Recorded reply'};}};
}
test('one explicit inline action approves exactly one task and snapshot before one accounted preparation',async()=>{
  const data=example(),api=apiFor(data);await completeBriefAiStep(api,data,consent());
  assert.deepEqual(api.calls.map(x=>x[0]),['approval','read','prepare']);
  assert.deepEqual(api.calls[0][2],{tasks:['intake'],hours:1,reason:consent().reason,terms_confirmed:true,expected_source_digest:digest,expected_provider_binding:binding});
  assert.deepEqual(api.calls[2][2],{request_key:'one-explicit-intent:prepare',expected_draft_version:3,expected_input_version:1});
});
test('reply uses the exact saved statement and a stable native reply key',async()=>{
  const data=example(),api=apiFor(data);await completeBriefAiStep(api,data,consent('agent_conversation'));
  assert.deepEqual(api.calls.map(x=>x[0]),['approval','read','reply']);
  assert.deepEqual(api.calls.at(-1),['reply','case-one','brief',{request_key:'context-reply:statement-one',message:'Keep the date undecided.'}]);
});

test('an unanswered saved message uses a quiet Send action, with approvals and errors still visible',()=>{
  const data=example();let html=renderBriefAiStep(data,'agent_conversation',data.goal_first.statements[0]);
  assert.match(html,/brief-message-resume/);assert.match(html,/>Send<\/button>/);
  assert.doesNotMatch(html,/Reply to this message|button-primary/);
  data.ai_assistance={can_send:false,blockers:[{code:'session_closed',title:'AI session ended',detail:'The approved session ended.'}]};
  html=renderBriefAiStep(data,'agent_conversation',data.goal_first.statements[0]);
  assert.match(html,/AI session ended/);assert.match(html,/Check again/);
  assert.doesNotMatch(html,/<h3>Your message is saved|data-goal-reply=/);
});
for(const [name,change] of Object.entries({
  'source changed':d=>d.brief_assistance.permission_review.source_digest='c'.repeat(64),
  'service changed':d=>d.brief_assistance.permission_review.provider_binding='c'.repeat(64),
  'task changed':d=>d.brief_assistance.permission_review.task='rfq',
  'case changed':d=>d.id='another-case',
  'case paused':d=>d.goal_first.control_state='paused',
  'inputs unsettled':d=>d.goal_first.input_state='awaiting_inputs',
  'native capacity blocked':d=>{d.brief_assistance.can_send=false;d.brief_assistance.blockers=[{detail:'Uncertain execution is still reserved.'}];},
}))test(`inline continuation sends nothing when ${name}`,async()=>{
  const data=example(),api=apiFor(data,change);await assert.rejects(completeBriefAiStep(api,data,consent()));
  assert.deepEqual(api.calls.map(x=>x[0]),['approval','read']);
});
test('consent, complete native identities and selected-case custody are required before approval',async()=>{
  for(const changes of [{terms:false},{task:'purchase'},{sourceDigest:null},{providerBinding:null},{requestKey:''}]) {
    const data=example(),api=apiFor(data);await assert.rejects(completeBriefAiStep(api,data,{...consent(),...changes}));assert.deepEqual(api.calls,[]);
  }
  const data=example(),api=apiFor(data);await assert.rejects(completeBriefAiStep(api,data,consent(),()=>false));assert.deepEqual(api.calls,[]);
});
test('lost case custody after approval and changed saved messages cannot dispatch',async()=>{
  const data=example(),api=apiFor(data);let checks=0;
  await assert.rejects(completeBriefAiStep(api,data,consent(),()=>++checks===1));assert.deepEqual(api.calls.map(x=>x[0]),['approval','read']);
  const changed=apiFor(data,d=>d.goal_first.statements[0].body='Different message');
  await assert.rejects(completeBriefAiStep(changed,data,consent('agent_conversation')));assert.deepEqual(changed.calls.map(x=>x[0]),['approval','read']);
});
test('approval failures and uncertain transport failures never retry',async()=>{
  const data=example(),denied=apiFor(data);denied.approveProviderData=async()=>{throw new Error('Authority revoked');};
  await assert.rejects(completeBriefAiStep(denied,data,consent()),/revoked/);assert.deepEqual(denied.calls,[]);
  const api=apiFor(data);let sends=0;api.prepareGoal=async()=>{sends++;throw new Error('Outcome uncertain');};
  await assert.rejects(completeBriefAiStep(api,data,consent()),/uncertain/);assert.equal(sends,1);
});
test('permission is an inline review and other blockers cannot be reduced to consent',()=>{
  const data=example();data.brief_assistance={...status('intake'),can_send:false,blockers:[{code:'provider_permission'}]};
  let html=renderBriefAiStep(data,'intake');assert.match(html,/Allow and prepare brief/);assert.match(html,/name="terms" required/);assert.match(html,/1 hour/);assert.doesNotMatch(html,/<dialog|data-ai-setup/);
  data.brief_assistance.blockers.push({code:'runtime',title:'Dispatch held',detail:'An uncertain request needs recovery.'});
  html=renderBriefAiStep(data,'intake');assert.match(html,/uncertain request needs recovery/);assert.doesNotMatch(html,/id="goal-ai-form"/);
  data.brief_assistance.blockers=[{code:'provider_permission'}];data.brief_assistance.permission_review.can_approve=false;
  assert.doesNotMatch(renderBriefAiStep(data,'intake'),/id="goal-ai-form"/);
});

test('a saved question after fallback preparation exposes its existing task-specific reply approval',()=>{
  const data=example();data.goal_first.preparations=[{id:'preparation-failed',status:'fallback',error:'Configured model request failed: ModelTransportTimeout'}];
  data.ai_assistance={...status('agent_conversation'),can_send:false,blockers:[{code:'provider_permission'}]};
  const before=JSON.stringify(data),html=renderGoalWorkspace(data);
  assert.match(html,/Allow and reply/);assert.match(html,/data-task="agent_conversation"/);assert.match(html,/data-statement="statement-one"/);
  assert.doesNotMatch(html,/Allow and prepare brief/);assert.equal((html.match(/Keep the date undecided\./g)||[]).length,1);assert.equal(JSON.stringify(data),before);
});

test('every terminal preparation permits saved-message advice while incomplete or inactive contexts do not',()=>{
  const data=example();
  for(const status of ['succeeded','fallback','stale','failed']){
    data.goal_first.preparations=[{status,created_at:'2026-10-27T12:00:00Z'}];
    assert.match(renderGoalWorkspace(data),/data-goal-reply="statement-one"/);
  }
  const changes=[d=>{d.goal_first.preparations=[];},d=>{d.goal_first.preparations[0].status='pending';},d=>{d.goal_first.preparations[0].status='running';},
    d=>{d.goal_first.pending_preparation={owner_exited:false};},d=>{d.goal_first.input_state='awaiting_inputs';},d=>{d.goal_first.control_state='paused';},
    d=>{d.status='stopped';},d=>{d.goal_first.permissions={can_operate:false};}];
  for(const change of changes){const blocked=example();blocked.goal_first.preparations=[{status:'fallback'}];change(blocked);
    assert.doesNotMatch(renderGoalWorkspace(blocked),/data-goal-reply=|Allow and reply|data-task="agent_conversation"/);}
  const initial=example();initial.goal_first.statements=[];assert.match(renderGoalWorkspace(initial),/Prepare my brief/);
});

test('failed preparation advice approval reuses the saved statement without another intake or statement',async()=>{
  const data=example();data.goal_first.preparations=[{status:'fallback'}];const api=apiFor(data);
  await completeBriefAiStep(api,data,consent('agent_conversation'));
  assert.deepEqual(api.calls.map(call=>call[0]),['approval','read','reply']);assert.deepEqual(api.calls.at(-1),['reply','case-one','brief',{request_key:'context-reply:statement-one',message:'Keep the date undecided.'}]);
  assert.deepEqual(api.calls[0][2].tasks,['agent_conversation']);
  const changed=apiFor(data,fresh=>{fresh.goal_first.preparations=[{status:'pending'}];});
  await assert.rejects(completeBriefAiStep(changed,data,consent('agent_conversation')),/current preparation/);assert.deepEqual(changed.calls.map(call=>call[0]),['approval','read']);
});
test('Brief keeps one chat, an adjacent case panel and a same-canvas details destination',()=>{
  const data=example();data.goal_first.facts=[{id:'f',key:'ergonomic',label:'Ergonomic',value:true,role:'supplier_requirement',state:'proposed',sources:[],requirement:{mandatory:true}}];
  data.goal_first.preparations=[{status:'succeeded',created_at:'2026-10-27T12:00:00Z'}];
  const html=renderGoalWorkspace(data);
  assert.equal((html.match(/<aside[^>]*aria-label="Case work"/g)||[]).length,1);
  assert.doesNotMatch(html,/Reply setup|Save context|goal-research-next/);
  assert.match(html,/data-goal-action="details" aria-controls="goal-case-editor"/);
  assert.doesNotMatch(html,/<details|<summary/);
  assert.match(html,/id="goal-confirm-form"/);assert.match(html,/Confirm these requirements/);
  assert.equal((html.match(/id="goal-chat-form"/g)||[]).length,1);
});
test('grouped Brief summary preserves exact values, mixed requirement states and open buyer decisions',()=>{
  const data=example(),longValue='Exact buyer wording '+('with a long unbroken value '.repeat(12))+'<script>unsafe</script>';
  data.goal_first.confirmed_requirement_version=2;
  data.goal_first.facts=[
    {id:'confirmed',label:'Warranty <confirmed>',value:false,role:'supplier_requirement',state:'confirmed',requirement:{mandatory:true}},
    {id:'proposed',label:'Seat width',value:0,role:'supplier_requirement',state:'proposed',requirement:{unit:'cm',mandatory:true}},
    {id:'context',label:'Buyer’s exact context',value:longValue,role:'buyer_fact',state:'proposed'},
    {id:'unknown',label:'Delivery <date>',value:null,role:'buyer_fact',state:'unknown'},
    {id:'instruction',label:'Research instruction',value:'Separate research-only instruction',role:'research_instruction',state:'proposed'},
  ];
  const before=JSON.stringify(data),html=renderGoalWorkspace(data);
  const groups=new Map([...html.matchAll(/<section class="brief-summary-group" aria-label="([^"]+)">([\s\S]*?)<\/section>/g)].map(match=>[match[1],match[2]]));
  const choices=new Map([...html.matchAll(/<label class="goal-check"><input[^>]*value="([^"]+)"[^>]*>([\s\S]*?)<\/label>/g)].map(match=>[match[1],match[2]]));
  assert.match(choices.get('confirmed'),/Warranty &lt;confirmed&gt;/);assert.match(choices.get('confirmed'),/>No /);assert.match(choices.get('confirmed'),/Confirmed/);
  assert.doesNotMatch(choices.get('confirmed'),/Seat width|Buyer’s exact context/);
  assert.match(choices.get('proposed'),/Seat width/);assert.match(choices.get('proposed'),/>0 cm /);assert.match(choices.get('proposed'),/Proposed/);
  assert.ok(groups.get('Buyer context').includes(longValue.replaceAll('<','&lt;').replaceAll('>','&gt;')));
  assert.doesNotMatch([...groups.values()].join(''),/<script>|Separate research-only instruction|Delivery &lt;date&gt;/);
  assert.match(html,/Still undecided<\/strong> Delivery &lt;date&gt;/);assert.match(html,/Requirements confirmed · v2/);
  assert.equal(JSON.stringify(data),before);
});
test('confirmed summary and pending selection expose exact bounds and preferences without deriving rules from labels',()=>{
  const data=example();
  data.goal_first.facts=[
    {id:'capacity',key:'capacity',label:'Load capacity',value:80,role:'supplier_requirement',state:'proposed',requirement:{operator:'gte',unit:'kg',mandatory:true}},
    {id:'limit',key:'limit',label:'Noise',value:0,role:'supplier_requirement',state:'proposed',requirement:{operator:'lte',unit:'dB',mandatory:true}},
    {id:'included',key:'included',label:'Certification',value:'ISO <script>unsafe</script> & CE',role:'supplier_requirement',state:'proposed',requirement:{operator:'contains',mandatory:false}},
    {id:'optional',key:'optional',label:'Assembly service',value:false,role:'supplier_requirement',state:'proposed',requirement:{operator:'equals',mandatory:false}},
    {id:'neutral',key:'neutral',label:'At least two accessories',value:2,role:'supplier_requirement',state:'proposed',requirement:{operator:'equals',unit:'pieces',mandatory:true}},
  ];
  const before=JSON.stringify(data),html=renderGoalWorkspace(data),confirmed=structuredClone(data);
  confirmed.goal_first.facts.forEach(f=>f.state='confirmed');confirmed.goal_first.confirmed_requirement_version=2;
  confirmed.requirements.requirements=confirmed.goal_first.facts.map(f=>({key:f.key,...f.requirement}));
  const saved=renderGoalWorkspace(confirmed);assert.doesNotMatch(saved,/id="goal-confirm-form"/);
  const summary=saved.match(/<section class="brief-summary-group" aria-label="Confirmed requirements">([\s\S]*?)<\/section>/)?.[1];assert.ok(summary);
  const rows=new Map([...summary.matchAll(/<div><dt>([\s\S]*?)<\/dt><dd>([\s\S]*?)<\/dd><\/div>/g)].map(match=>[match[1],match[2]]));
  const form=html.match(/<form id="goal-confirm-form"[\s\S]*?<\/form>/)?.[0];assert.ok(form);
  const choices=new Map([...form.matchAll(/<label class="goal-check"><input[^>]*value="([^"]+)"[^>]*>([\s\S]*?)<\/label>/g)].map(match=>[match[1],match[2]]));
  for(const [id,label,value,preference] of [
    ['capacity','Load capacity','At least 80 kg',false],['limit','Noise','At most 0 dB',false],
    ['included','Certification','Includes ISO &lt;script&gt;unsafe&lt;/script&gt; &amp; CE',true],
    ['optional','Assembly service','No',true],['neutral','At least two accessories','2 pieces',false],
  ])for(const output of [rows.get(label),choices.get(id)]){
    assert.ok(output.includes(value),`${id} retains its rule, value and unit`);
    assert.equal(output.includes('Preference'),preference,`${id} retains its mandatory flag`);
    assert.doesNotMatch(output,/<script>/);
    if(id==='neutral')assert.doesNotMatch(output,/At least 2 pieces/);
  }
  assert.equal(JSON.stringify(data),before);
});
test('one compact review in the Brief reply preserves exact diff, original choice order and disabled-state guards',()=>{
  for(const mode of ['active','paused','stopped','read-only','control-denied']){
    const data=example();data.active_requirement_version=7;data.goal_first.confirmed_requirement_version=2;
    if(mode==='paused')data.goal_first.control_state='paused';
    if(mode==='stopped')data.status='stopped';
    if(mode==='read-only')data.goal_first.permissions={can_operate:false,can_control:false};
    if(mode==='control-denied')data.goal_first.permissions={can_control:false};
    data.requirements.requirements=[
      {key:'capacity',label:'Load capacity',value:80,operator:'gte',unit:'kg',mandatory:true},
      {key:'width',label:'Seat width',value:45,operator:'lte',unit:'cm',mandatory:true,tolerance:0,source_note:'Earlier exact note'},
      {key:'removed',label:'Earlier material condition',value:true,mandatory:true},
    ];
    data.goal_first.facts=[
      {id:'new',key:'certification',label:'Certification',value:'Exact certificate',role:'supplier_requirement',state:'proposed',requirement:{key:'certification',label:'Certification',value:'Exact certificate',operator:'contains',mandatory:false}},
      {id:'kept',key:'capacity',label:'Load capacity',value:80,role:'supplier_requirement',state:'confirmed',requirement:{...data.requirements.requirements[0]}},
      {id:'changed',key:'width',label:'Seat width',value:50,role:'supplier_requirement',state:'proposed',requirement:{key:'width',label:'Seat width',value:50,operator:'gte',unit:'cm',mandatory:false,tolerance:1,source_note:'Current <exact> note'}},
      {id:'buyer',label:'Buyer context',value:'The exact office context stays visible.',role:'buyer_fact',state:'proposed'},
      {id:'unknown',label:'Delivery date',value:null,role:'buyer_fact',state:'unknown'},
    ];
    const before=JSON.stringify(data),html=renderGoalWorkspace(data),start=html.indexOf('<div class="brief-summary">');
    assert.equal((html.match(/id="goal-confirm-form"/g)||[]).length,1);
    assert.equal((html.match(/class="brief-requirement-choices"/g)||[]).length,1);
    assert.equal(html.split('Certification').length-1,2,'one selectable description plus its exact added-rule diff');
    assert.ok(html.indexOf('id="goal-confirm-form"',start)<html.indexOf('</article>',start));
    const form=html.match(/<form id="goal-confirm-form"[\s\S]*?<\/form>/)?.[0];assert.ok(form);
    const choices=[...form.matchAll(/<input type="checkbox" name="fact" value="([^"]+)" checked ([^>]*)>/g)];
    assert.deepEqual(choices.map(match=>match[1]),['new','kept','changed']);
    assert.ok(choices.every(match=>match[2].includes('disabled')===(mode!=='active')));
    assert.match(form,/data-draft-version="3" data-native-version="7" data-confirmed-version="2"/);
    assert.match(form,/data-confirmation-diff aria-live="polite"/);
    for(const kind of ['added','changed','removed'])assert.ok(form.includes(`data-requirement-change="${kind}"`));
    for(const text of ['Matching rule','Tolerance','Source note','Earlier exact note','Current &lt;exact&gt; note','Earlier material condition'])assert.ok(form.includes(text),text);
    assert.match(form,/name="note" required minlength="3" maxlength="500"/);
    assert.equal(/type="submit" disabled/.test(form),mode!=='active');
    assert.match(html,/The exact office context stays visible\./);assert.match(html,/Still undecided<\/strong> Delivery date/);
    assert.doesNotMatch(html,/<details|<summary|<dialog/);assert.equal(JSON.stringify(data),before);
  }
});
test('actual assistant lists render readably while arbitrary HTML remains escaped',()=>{
  assert.equal(chatText('- One\n- Two'),'<ul><li>One</li><li>Two</li></ul>');
  assert.match(chatText('<script>x</script>\n\nSecond paragraph'),/&lt;script&gt;/);
  assert.doesNotMatch(chatText('- <img src=x onerror=alert(1)>'),/<img/);
});
test('a rejected preparation stays visible and only offers a deliberate new proposal',()=>{
  const data=example();data.goal_first.preparations=[{status:'stale',error:'Native validation withheld the proposal.'}];
  const html=renderGoalWorkspace(data);assert.match(html,/That proposal wasn’t applied/);assert.match(html,/Native validation withheld/);
  assert.match(html,/Review another attempt/);assert.doesNotMatch(html,/Here’s your working brief|Requirements confirmed/);
});
test('busy state keeps the conversation accessible and retains the inline editor form hold',()=>{
  const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
  const fn=app.slice(app.indexOf('function setGoalBusy('),app.indexOf('const readPreference',app.indexOf('function setGoalBusy(')));
  const form={},editorForm={},editor={querySelector:()=>true,contains:f=>f===editorForm};
  const tab={inert:true,setAttribute(name,value){this[name]=value;},querySelector:()=>editor,querySelectorAll:()=>[form,editorForm]};
  let active=false;const work={begin:()=>{active=true;},finish:()=>{active=false;},sync:()=>{}};
  const context={state:{current:{goal_first:{}}},$:()=>tab,currentBriefWork:()=>work,briefWork:work};vm.runInNewContext(fn+'this.busy=setGoalBusy',context);
  context.busy(true);assert.equal(tab.inert,false);assert.equal(form.inert,true);assert.equal(active,true);
  context.busy(false);assert.equal(form.inert,true);assert.equal(editorForm.inert,false);assert.equal(active,false);
});
test('the editable detail role and matching controls are visible without an expander',()=>{
  const source=readFileSync(new URL('../src/cases/goal-first.js',import.meta.url),'utf8');
  const editor=source.slice(source.indexOf('function editFact('),source.indexOf('function clean('));
  assert.ok(editor.indexOf('name="role"')<editor.indexOf('Detail options'));
  assert.match(editor,/goal-fact-supplier/);assert.doesNotMatch(editor,/<details|<summary/);
});
test('manual source statements do not create an unrequested AI reply while real conversations remain visible',()=>{
  const data=example();data.goal_first.facts=[{id:'fact',key:'chairs',label:'Chairs',value:'chairs',state:'proposed',role:'buyer_fact',sources:[{kind:'statement',id:'statement-one',passage:'Keep the date undecided.'}]}];
  data.goal_first.preparations=[{status:'succeeded',created_at:'2026-10-27T12:00:00Z'}];
  let html=renderGoalWorkspace(data);assert.doesNotMatch(html,/Reply to this message|Keep the date undecided\./);
  data.agent_conversations=[{id:'turn',agent:'brief',message:'Keep the date undecided.',reply:'Actual saved reply.'}];
  html=renderGoalWorkspace(data);assert.match(html,/Keep the date undecided\./);assert.match(html,/Actual saved reply/);
});
test('a saved failed response keeps exact diagnostics visible without an expander',()=>{
  const data=example();data.agent_conversations=[{id:'failed',agent:'brief',message:'Keep the date undecided.',status:'failed',error:'Configured model returned invalid JSON in its final answer'}];
  const html=renderGoalWorkspace(data);assert.match(html,/The AI reply could not be read safely/);assert.match(html,/What happened/);assert.match(html,/Configured model returned invalid JSON/);assert.match(html,/no retry starts automatically/);assert.doesNotMatch(html,/<details|<summary/);
});
test('a completed API request that records failure marks the work trail as needing attention',async()=>{
  const data=example(),api=apiFor(data),events=[];api.converse=async()=>({status:'failed',error:'invalid JSON'});
  await completeBriefAiStep(api,data,consent('agent_conversation'),()=>true,(...args)=>events.push(args));
  assert.deepEqual(events.at(-1),['Saved result needs attention',data.id,true]);
});
test('a failed first-message creation stops the work clock before any case exists',()=>{
  const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
  const fn=app.slice(app.indexOf('function setGoalBusy('),app.indexOf('const readPreference',app.indexOf('function setGoalBusy(')));
  let stopped=false;const tab={setAttribute(){}};
  const context={state:{current:null},$:()=>tab,briefWork:{finish:()=>{stopped=true;}}};
  vm.runInNewContext(fn+'this.busy=setGoalBusy',context);context.busy(false);assert.equal(stopped,true);
});
test('temporary work feedback restores native attention rather than painting a failed reply as saved',()=>{
  const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
  const fn=app.slice(app.indexOf('let briefWork=null;'),app.indexOf('const stepBriefWork=',app.indexOf('let briefWork=null;')));
  let render;const label={innerHTML:'Reply needs attention',dataset:{workState:'attention'}};
  const root={dataset:{},querySelector:()=>null,closest:()=>null};
  const tab={querySelector:selector=>selector==='.brief-chat-working'?root:label};
  const context={state:{current:{id:'a'}},$:()=>tab,createBriefWork:options=>(render=options.render,{}),renderBriefWork:()=>'<p>Work</p>',escape:s=>s};
  vm.runInNewContext(fn+'currentBriefWork();',context);
  render({caseId:'a',active:true,failed:false,steps:['Preparing your reply'],elapsed:1});assert.equal(label.dataset.workState,'working');
  render({caseId:'a',active:false,failed:true,steps:['Preparing your reply'],elapsed:2});assert.equal(label.dataset.workState,'attention');assert.equal(label.innerHTML,'Reply needs attention');
});
test('a second operation can begin with no stages after the prior work trail was closed',()=>{
  const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
  const fn=app.slice(app.indexOf('let briefWork=null;'),app.indexOf('const stepBriefWork=',app.indexOf('let briefWork=null;')));
  let render,html='<details></details>';
  const root={dataset:{},querySelector:()=>html?{open:false}:null,closest:()=>null,set innerHTML(value){html=value;}};
  const label={innerHTML:'Saved to this case',dataset:{workState:'saved'}},tab={querySelector:selector=>selector==='.brief-chat-working'?root:label};
  const context={state:{current:{id:'a'}},$:()=>tab,createBriefWork:options=>(render=options.render,{}),renderBriefWork:()=>'',escape:s=>s};
  vm.runInNewContext(fn+'currentBriefWork();',context);
  assert.doesNotThrow(()=>render({caseId:'a',active:true,failed:false,steps:[],elapsed:0}));assert.equal(root.hidden,true);assert.equal(label.innerHTML,'Saved to this case');
});
test('a failed preparation leads with its outcome and requires deliberate review before another attempt',()=>{
  const data=example();data.goal_first.preparations=[{status:'fallback',error:'Configured model output exceeded its response budget'}];
  data.brief_assistance={...status('intake'),can_send:false,blockers:[{code:'provider_permission'}]};
  const html=renderGoalWorkspace(data);assert.match(html,/The last preparation did not produce a usable brief/);assert.match(html,/Configured model output exceeded its response budget/);assert.match(html,/data-goal-action="review-prepare"/);assert.match(html,/Your request and attempt history are saved/);assert.doesNotMatch(html,/Allow and prepare brief|id="goal-ai-form"|<details|<dialog/);
  assert.ok(html.indexOf('The last preparation')<html.indexOf('Review another attempt'));
});

for(const error of ['Configured model request failed: ModelTransportTimeout','Configured model request timed out: deadline_exceeded (waiting_body)']) test('a timed-out preparation explains the wait while retaining its exact error and unknown usage: '+error,()=>{
  const data=example();
  data.goal_first.preparations=[{id:'preparation-timeout',status:'fallback',error,model:{attempt_id:'model-timeout',input_units:null,output_units:null}}];
  const html=renderGoalWorkspace(data);
  assert.match(html,/The AI did not finish before the request timed out/);assert.ok(html.includes(error));assert.match(html,/Usage not reported/);
  assert.match(html,/No AI proposal was applied and no retry starts automatically/);assert.match(html,/data-goal-action="review-prepare"/);
});

test('mixed headings, paragraphs and list types form separate safe semantic blocks',()=>{
  assert.equal(chatText('Confirmed requirements:\n- Vegetarian options\n- On-site service\nBuyer context:\n1. 30 people\n2. Abu Dhabi\n\nDone.'),'<p>Confirmed requirements:</p><ul><li>Vegetarian options</li><li>On-site service</li></ul><p>Buyer context:</p><ol><li>30 people</li><li>Abu Dhabi</li></ol><p>Done.</p>');
  assert.equal(chatText('Heading\r\n- One\r\n\r\n**Next**\n• <script>alert(1)</script>'),'<p>Heading</p><ul><li>One</li></ul><p><strong>Next</strong></p><ul><li>&lt;script&gt;alert(1)&lt;/script&gt;</li></ul>');
  assert.equal(chatText('A\nB\n\n- One\n1. Two'),'<p>A<br>B</p><ul><li>One</li></ul><ol><li>Two</li></ol>');
});

test('exact requirement keys identify additions, changed rules and removals rather than similar labels',()=>{
  const current=[{key:'capacity',label:'Capacity',value:20,mandatory:true,operator:'gte',unit:'people'}, {key:'removed',label:'Same label',value:true,mandatory:true}];
  const candidates=[{id:'f1',key:'capacity',requirement:{...current[0],value:30,mandatory:false,tolerance:1}}, {id:'f2',key:'added',requirement:{key:'added',label:'Same label',value:true,mandatory:true}}];
  const changes=requirementChanges(current,candidates);
  assert.deepEqual(changes.changed[0].fields,['value','mandatory','tolerance']);assert.equal(changes.added[0].key,'added');assert.equal(changes.removed[0].key,'removed');
  const html=renderRequirementChanges(current,candidates);assert.match(html,/Before<\/span> 20/);assert.match(html,/After<\/span> 30/);assert.match(html,/data-requirement-change="removed"/);
  const unselected=requirementChanges(current,candidates,['f2']);assert.deepEqual(unselected.removed.map(r=>r.key),['capacity','removed']);assert.equal(unselected.changed.length,0);
});

test('review includes metadata changes, escapes content and ignores JSON property order',()=>{
  const rule={key:'a',label:'<img src=x>',value:{a:1,b:2},mandatory:true,operator:'equals'};
  const candidate={id:'fact',key:'a',requirement:{...rule,value:{b:2,a:1}}};
  assert.equal(requirementChanges([rule],[candidate]).unchanged,1);
  candidate.requirement.source_note='<script>unsafe</script>';
  candidate.requirement.valid_until='2027-01-01';
  const html=renderRequirementChanges([rule],[candidate]);assert.match(html,/Source note/);assert.match(html,/Valid until/);assert.doesNotMatch(html,/<script|<img/);
});

test('checkbox review tracks the selected set and refuses a changed displayed version',()=>{
  const data=example();data.active_requirement_version=1;
  data.goal_first.facts=[{id:'f',key:'service',role:'supplier_requirement',state:'proposed',requirement:{key:'service',label:'Service',value:true,mandatory:true}}];
  const output={},button={},error={},empty={};let selected=[];
  const form={dataset:{draftVersion:'3',nativeVersion:'1',confirmedVersion:''},querySelectorAll:()=>selected,
    querySelector:s=>s==='[data-confirmation-diff]'?output:s==='button[type="submit"]'?button:s==='[data-confirmation-empty]'?empty:error};
  updateRequirementReview(form,data);assert.equal(button.disabled,true);assert.equal(empty.hidden,false);
  selected=[{value:'f'}];updateRequirementReview(form,data);assert.equal(button.disabled,false);assert.equal(empty.hidden,true);assert.match(output.innerHTML,/Service/);
  data.goal_first.draft_version=4;updateRequirementReview(form,data);assert.equal(button.disabled,true);assert.equal(error.hidden,false);assert.match(error.textContent,/brief changed/);
});

test('case controls consume the native resolved budget without guessing by label',()=>{
  const data=example();data.goal_first.context_fields={purchase_budget:{status:'known',value:1500,fact_ids:['budget-fact']}};
  assert.match(renderBriefDetails(data,{label:'Saved',detail:''}),/Purchase budget<\/dt><dd>1500/);
  data.goal_first.context_fields.purchase_budget={status:'conflict',value:null,fact_ids:['one','two']};
  assert.match(renderBriefDetails(data,{label:'Saved',detail:''}),/Purchase budget<\/dt><dd>Needs review/);
});

function fixedView(t,{dirty=false,api:providedApi,refresh=async()=>{},onWork=()=>{}}={}) {
  const previous=globalThis.document;t.after(()=>{globalThis.document=previous;});
  const composerError={hidden:true},files=[{name:'unsent.txt'}],draft={value:'An unsent follow-up',files},composer={hidden:false,draft,querySelector:s=>s==='.form-error'?composerError:null},chatForm={};
  const editorForm={},nav={attributes:{},setAttribute(k,v){this.attributes[k]=v;},removeAttribute(k){delete this.attributes[k];}};
  const back={setAttribute(){}};let restored=0,cleaned=0;const holds=[],mounts=[],notices=[],navigations=[],listeners={};
  const thread={hidden:false,scrollTop:37,scrollHeight:600,clientHeight:120,after(node){mounts.push(node);}};
  const main={dataset:{},querySelector:s=>s==='#goal-thread-scroll'?thread:s==='#goal-chat-form'?composer:null,
    querySelectorAll:()=>[chatForm,editorForm],closest:()=>({querySelector:()=>nav})};
  const limits=workingLimitsPanel(()=>[chatForm,editorForm]);
  const editor={hidden:true,innerHTML:'',setAttribute(){},addEventListener(type,listener){listeners[type]=listener;},focus(){},
    querySelector(s){return s==='form'?this.innerHTML.includes('<form')?editorForm:null:s==='#working-limits-heading'?{focus(){}}:s==='header [data-goal-editor-close]'?back:s==='input:not([type=hidden])'?{focus(){}}:null;},
    contains:form=>form===editorForm,closest:()=>main};
  globalThis.document={activeElement:{isConnected:true,focus(){restored++;}},createElement:()=>editor,
    querySelector:s=>s==='#tab-content [data-chat-side-panel]'?limits.pane:s==='[data-goal-workspace] .goal-main'?main:s==='[data-goal-workspace] #goal-chat-form'?composer:s==='[data-goal-action="details"]'?nav:null};
  const data=example(),controller=bindGoalFirst({api:providedApi||new Proxy({},{get(){throw new Error('View navigation cannot dispatch a native action');}}),getCase:()=>data,
    openCase:async(...args)=>navigations.push(args),refresh,onWork,isDirty:()=>dirty,isBusy:()=>false,notice:message=>notices.push(message),run:async(_button,_form,operation)=>operation(),onEditing:value=>holds.push(value),onClean:()=>cleaned++});
  return {data,controller,thread,composer,composerError,draft,files,editor,limits,editorForm,chatForm,main,nav,back,holds,mounts,notices,navigations,listeners,setDirty:value=>dirty=value,restored:()=>restored,cleaned:()=>cleaned};
}

// Minimal native closest semantics for these tag/attribute delegation selectors.
function clickNode(tagName,parentNode=null,dataset={}) {
  return {tagName:tagName.toUpperCase(),parentNode,dataset,closest(selector){
    for(let node=this;node;node=node.parentNode)for(const part of selector.split(',')){
      const tag=part.match(/^[a-z]+/i)?.[0],attributes=[...part.matchAll(/\[data-([\w-]+)\]/g)].map(([,name])=>name.replace(/-([a-z])/g,(_,letter)=>letter.toUpperCase()));
      if((!tag||node.tagName===tag.toUpperCase())&&attributes.every(name=>Object.hasOwn(node.dataset||{},name)))return node;
    }
    return null;
  }};
}

test('a saved fallback message replies once through its exact existing key and pending work refuses the same button',async t=>{
  const calls=[],view=fixedView(t,{api:{converse:async(...args)=>{calls.push(args);return {status:'succeeded'};}}});
  view.data.goal_first.preparations=[{status:'fallback'}];
  const event={target:{closest:s=>s==='[data-goal-conflict]'?null:{dataset:{goalReply:'statement-one'}}}};
  await view.controller.click(event);assert.deepEqual(calls,[['case-one','brief',{message:'Keep the date undecided.',request_key:'context-reply:statement-one'}]]);
  view.data.goal_first.preparations=[{status:'pending'}];await view.controller.click(event);assert.equal(calls.length,1);assert.match(view.notices[0],/saved message is retained/);
});

test('new follow-up send after fallback saves once and either uses advice readiness or leaves the exact statement for approval',async t=>{
  const previous=globalThis.FormData;t.after(()=>{globalThis.FormData=previous;});
  globalThis.FormData=class {constructor(form){this.values=form.values;}[Symbol.iterator](){return Object.entries(this.values)[Symbol.iterator]();}get(name){return this.values[name]??null;}};
  for(const mode of ['approved','needs-approval','pending-preparation','no-preparation']){
    const calls=[],message='Reply in exactly two bullet points.',statementId='statement-saved-'+mode;
    const api={goalStatement:async(id,body)=>{calls.push(['statement',id,body]);view.data.goal_first.statements.push({id:statementId,body:body.message,created_at:'2026-10-27T12:00:02Z'});return {statement_id:statementId};},
      getCase:async id=>{calls.push(['read',id]);return structuredClone(view.data);},converse:async(...args)=>{calls.push(['reply',...args]);return {status:'succeeded'};}};
    const view=fixedView(t,{api});view.data.goal_first.preparations=mode==='no-preparation'?[]:[{status:mode==='pending-preparation'?'pending':'fallback'}];
    if(mode==='needs-approval')view.data.ai_assistance={...status('agent_conversation'),can_send:false,blockers:[{code:'provider_permission'}]};
    const form={id:'goal-chat-form',dataset:{},values:{message}};await view.controller.submit({target:form,submitter:{},preventDefault(){}});
    assert.equal(calls.filter(call=>call[0]==='statement').length,1);assert.equal(view.data.goal_first.statements.filter(statement=>statement.id===statementId).length,1);
    assert.deepEqual(calls.map(call=>call[0]),['approved','no-preparation'].includes(mode)?['statement','read','reply']:['statement','read']);
    if(['approved','no-preparation'].includes(mode))assert.deepEqual(calls.at(-1),['reply','case-one','brief',{request_key:'context-reply:'+statementId,message}]);
    if(mode==='needs-approval'){const html=renderGoalWorkspace(view.data);assert.match(html,new RegExp(`data-statement="${statementId}"`));assert.match(html,/Allow and reply/);}
    if(mode==='pending-preparation')assert.doesNotMatch(renderGoalWorkspace(view.data),/data-goal-reply=|Allow and reply/);
  }
});

for(const kind of ['checkbox','approval-note','label'])test(`AI preparation ${kind} clicks retain consent values and never navigate through the presentation container`,async t=>{
  const view=fixedView(t),review={dataset:{goalAction:'review-prepare'}};
  view.data.brief_assistance={...status('intake'),can_send:false,blockers:[{code:'provider_permission'}]};
  await view.controller.click({target:{closest:selector=>selector==='[data-goal-conflict]'?null:review}});
  const container=clickNode('section',null,view.main.dataset),form=clickNode('form',container),label=clickNode('label',form);
  const checkbox=clickNode('input',label),note=clickNode('textarea',label);checkbox.checked=true;note.value='Reviewed this exact current case for one finite preparation.';
  const target=kind==='checkbox'?checkbox:kind==='approval-note'?note:label,event={target,stopPropagation(){}};
  assert.equal(container.dataset.goalView,'details');await view.listeners.click(event);
  assert.equal(await view.controller.click(event),false);assert.deepEqual(view.navigations,[]);
  assert.equal(checkbox.checked,true);assert.equal(note.value,'Reviewed this exact current case for one finite preparation.');
  assert.equal(view.editor.hidden,false);assert.match(view.editor.innerHTML,/id="goal-ai-editor-form"/);
});

test('a nested label inside an actual goal navigation button still opens the exact specialist and saved case',async t=>{
  const view=fixedView(t),container=clickNode('section',null,{goalView:'details'}),button=clickNode('button',container,{goalView:'agent-research'}),label=clickNode('span',button);
  await view.listeners.click({target:label,stopPropagation(){}});
  assert.deepEqual(view.navigations,[[view.data.id,'agent-research']]);
});

test('case details replace the chat view and restore the same unsent input, files and reading position',async t=>{
  const view=fixedView(t),button={dataset:{goalAction:'details'}};
  await view.controller.click({target:{closest:s=>s==='[data-goal-conflict]'?null:button}});
  assert.equal(view.thread.hidden,true);assert.equal(view.composer.hidden,true);assert.equal(view.editor.hidden,false);
  assert.equal(view.main.dataset.goalView,'details');assert.equal(view.nav.attributes['aria-current'],'page');
  assert.equal(view.mounts[0],view.editor);assert.equal(view.back.textContent,'← Back to chat');
  view.thread.scrollTop=0;view.controller.closeEditor();
  assert.equal(view.thread.hidden,false);assert.equal(view.composer.hidden,false);assert.equal(view.editor.hidden,true);
  assert.equal(view.main.dataset.goalView,'chat');assert.equal(view.nav.attributes['aria-current'],undefined);
  assert.equal(view.thread.scrollTop,37);assert.equal(view.composer.draft,view.draft);assert.equal(view.draft.files,view.files);
  assert.equal(view.draft.value,'An unsent follow-up');assert.equal(view.restored(),1);
});

test('editing working limits holds chat writes while keeping the conversation and composer visible',t=>{
  const view=fixedView(t);assert.equal(view.controller.reviewLimits(),true);
  assert.equal(view.chatForm.inert,true);assert.equal(view.editorForm.inert,undefined);assert.deepEqual(view.holds,[true]);
  assert.equal(view.limits.viewport.editor,view.editor);assert.equal(view.composer.hidden,false);assert.equal(view.thread.hidden,false);
  assert.equal(view.thread.scrollTop,37);assert.match(view.editor.innerHTML,/Save reviewed limits/);
  view.controller.closeEditor();assert.equal(view.chatForm.inert,false);assert.equal(view.cleaned(),1);assert.equal(view.composer.hidden,false);
  assert.equal(view.limits.viewport.scrollTop,17);assert.equal(view.limits.nav.inert,false);
});

test('Research tabs close unchanged working limits and release the same chat draft',async t=>{
  const view=fixedView(t);view.editorForm.elements=[{name:'reason',type:'text',value:''}];
  assert.equal(view.controller.reviewLimits(),true);assert.equal(view.limits.nav.inert,false);
  const section={dataset:{agentSection:'research-sources'},closest:()=>view.limits.nav};
  const handled=await view.controller.click({target:{closest:s=>s==='button[data-agent-section]'?section:null}});
  assert.equal(handled,false);assert.equal(view.editor.hidden,true);assert.equal(view.chatForm.inert,false);
  assert.equal(view.draft.value,'An unsent follow-up');assert.equal(view.cleaned(),1);
});

for(const type of ['text','checkbox'])test(`Research tabs preserve an unsaved ${type} limit change`,async t=>{
  const view=fixedView(t),field={name:type==='text'?'reason':'research_public',type,value:'',checked:false};
  view.editorForm.elements=[field];view.controller.reviewLimits();
  if(type==='text')field.value='An unsaved change';else field.checked=true;
  const section={dataset:{agentSection:'research-run-usage'},closest:()=>view.limits.nav};
  const handled=await view.controller.click({target:{closest:s=>s==='button[data-agent-section]'?section:null}});
  assert.equal(handled,true);assert.equal(view.editor.hidden,false);assert.equal(view.chatForm.inert,true);
  assert.equal(view.cleaned(),0);assert.match(view.notices[0],/Save or close your changed working limits/);
  assert.equal(type==='text'?field.value:field.checked,type==='text'?'An unsaved change':true);
});

test('required approval and confirmation notes, errors, history and team use visible sections',()=>{
  const data=example();data.brief_assistance={...status('intake'),can_send:false,blockers:[{code:'provider_permission'}]};
  const approval=renderBriefAiStep(data,'intake'),details=renderBriefDetails(data,{label:'Saved',detail:''});
  assert.match(approval,/name="reason"[\s\S]*required/);assert.match(approval,/reviewed this service’s terms/);
  assert.match(details,/Your sourcing team/);assert.match(details,/Case history/);
  for(const html of [approval,details,renderGoalWorkspace(data)])assert.doesNotMatch(html,/<details|<summary/);
  const source=readFileSync(new URL('../src/cases/goal-first.js',import.meta.url),'utf8');assert.doesNotMatch(source,/<details|<summary/);
});

test('reviewing another preparation cannot hide an unsent chat edit or start native work',async t=>{
  const view=fixedView(t,{dirty:true}),button={dataset:{goalAction:'review-prepare'}};
  const event={target:{closest:s=>s==='[data-goal-conflict]'?null:button}};
  await view.controller.click(event);assert.equal(view.editor.hidden,true);assert.equal(view.composer.hidden,false);
  assert.equal(view.notices.length,1);assert.match(view.notices[0],/Save your current wording/);assert.equal(view.draft.value,'An unsent follow-up');
  view.setDirty(false);await view.controller.click(event);
  assert.equal(view.editor.hidden,false);assert.match(view.editor.innerHTML,/Review AI preparation/);assert.match(view.editor.innerHTML,/data-goal-editor-close/);
  view.controller.closeEditor();assert.equal(view.composer.hidden,false);assert.equal(view.draft.value,'An unsent follow-up');
});

test('a blocked preparation opens the same review destination with an explicit route back to chat',async t=>{
  const view=fixedView(t),button={dataset:{goalAction:'prepare'}};
  view.data.brief_assistance={...status('intake'),can_send:false,blockers:[{code:'provider_permission'}]};
  await view.controller.click({target:{closest:s=>s==='[data-goal-conflict]'?null:button}});
  assert.equal(view.editor.hidden,false);assert.match(view.editor.innerHTML,/id="goal-ai-editor-form"/);
  assert.match(view.editor.innerHTML,/data-goal-editor-close/);assert.equal(view.back.textContent,'← Back to chat');
  view.controller.closeEditor();assert.equal(view.composer.hidden,false);assert.equal(view.draft.value,'An unsent follow-up');
});

test('an already approved retry restores the same chat before its one pending preparation',async t=>{
  let finish,refreshes=0;const calls=[],steps=[],api={prepareGoal:async(id,body)=>{calls.push([id,body]);return new Promise(resolve=>{finish=resolve;});}};
  const view=fixedView(t,{api,refresh:async()=>{refreshes++;},onWork:label=>steps.push({label,chatVisible:!view.thread.hidden})});
  const click=action=>view.controller.click({target:{closest:s=>s==='[data-goal-conflict]'?null:{dataset:{goalAction:action}}}});
  await click('review-prepare');assert.equal(view.thread.hidden,true);assert.match(view.editor.innerHTML,/Prepare my brief/);
  const pending=click('prepare');
  assert.equal(calls.length,1);assert.equal(view.editor.hidden,true);assert.equal(view.thread.hidden,false);assert.equal(view.composer.hidden,false);
  assert.equal(view.main.dataset.goalView,'chat');assert.equal(view.composer.draft,view.draft);assert.equal(view.draft.files,view.files);assert.equal(view.draft.value,'An unsent follow-up');
  assert.deepEqual(steps,[{label:'Preparing your working brief',chatVisible:true}]);assert.equal(refreshes,0);
  finish({status:'fallback'});await pending;assert.equal(calls.length,1);assert.equal(refreshes,1);assert.equal(view.editor.hidden,true);assert.equal(view.thread.hidden,false);
  assert.ok(steps.some(step=>step.label==='Saved result needs attention'&&step.chatVisible));
});

test('a direct Prepare button cannot close an unsaved inline fact form or dispatch work',async t=>{
  let sends=0;const view=fixedView(t,{api:{prepareGoal:async()=>{sends++;return {status:'succeeded'};}}});
  const click=action=>view.controller.click({target:{closest:s=>s==='[data-goal-conflict]'?null:{dataset:{goalAction:action}}}});
  await click('add-fact');view.editorForm.unsentValue='Keep this exact unsaved supplier condition';
  const html=view.editor.innerHTML,form=view.editorForm;view.setDirty(true);
  await click('prepare');
  assert.equal(sends,0);assert.equal(view.editor.hidden,false);assert.equal(view.editor.innerHTML,html);assert.equal(view.editorForm,form);
  assert.equal(form.unsentValue,'Keep this exact unsaved supplier condition');assert.equal(view.main.dataset.goalView,'edit');assert.equal(view.composer.hidden,true);
  assert.equal(view.thread.hidden,false);assert.equal(view.composer.draft,view.draft);assert.equal(view.draft.files,view.files);assert.equal(view.draft.value,'An unsent follow-up');
  assert.equal(view.cleaned(),0);assert.match(view.notices[0],/Save or close the current edit/);
});

for(const mode of ['approved','stale','transport-error'])test(`reviewed retry preserves its chat handoff and errors: ${mode}`,async t=>{
  const stale=mode==='stale';
  const previous=globalThis.FormData;t.after(()=>{globalThis.FormData=previous;});
  globalThis.FormData=class {constructor(form){this.values=form.values;}[Symbol.iterator](){return Object.entries(this.values)[Symbol.iterator]();}get(name){return this.values[name]??null;}};
  let approve,finish,rejectPreparation,started;const preparing=new Promise(resolve=>{started=resolve;}),calls=[],steps=[];
  const api={approveProviderData:async(id,body)=>{calls.push(['approval',id,body]);await new Promise(resolve=>{approve=resolve;});},
    getCase:async id=>{calls.push(['read',id]);const fresh=structuredClone(view.data);fresh.brief_assistance=status('intake');if(stale)fresh.brief_assistance.permission_review.source_digest='c'.repeat(64);return fresh;},
    prepareGoal:async(id,body)=>{calls.push(['prepare',id,body]);started();return new Promise((resolve,reject)=>{finish=resolve;rejectPreparation=reject;});}};
  const view=fixedView(t,{api,onWork:label=>steps.push({label,chatVisible:!view.thread.hidden})});
  view.data.brief_assistance={...status('intake'),can_send:false,blockers:[{code:'provider_permission'}]};
  await view.controller.click({target:{closest:s=>s==='[data-goal-conflict]'?null:{dataset:{goalAction:'review-prepare'}}}});
  const form=Object.assign(view.editorForm,{id:'goal-ai-editor-form',dataset:{task:'intake',sourceDigest:digest,providerBinding:binding},values:{reason:consent().reason,terms:'on'}});
  const pending=view.controller.submit({target:form,submitter:{},preventDefault(){}});
  assert.equal(view.editor.hidden,false);assert.equal(view.thread.hidden,true);assert.deepEqual(calls.map(call=>call[0]),['approval']);
  approve();
  if(stale){await assert.rejects(pending,/current snapshot/);assert.equal(view.editor.hidden,false);assert.equal(view.thread.hidden,true);assert.equal(form.values.reason,consent().reason);assert.equal(form.values.terms,'on');assert.deepEqual(calls.map(call=>call[0]),['approval','read']);}
  else{await preparing;assert.equal(view.editor.hidden,true);assert.equal(view.thread.hidden,false);assert.equal(view.composer.hidden,false);assert.equal(view.composer.draft,view.draft);assert.equal(view.draft.files,view.files);
    assert.deepEqual(calls.map(call=>call[0]),['approval','read','prepare']);assert.equal(calls.at(-1)[2].expected_draft_version,3);assert.equal(calls.at(-1)[2].expected_input_version,1);
    assert.ok(steps.some(step=>step.label==='Preparing your working brief'&&step.chatVisible));
    if(mode==='transport-error'){rejectPreparation(new Error('Outcome uncertain; original usage remains recorded.'));await assert.rejects(pending,/Outcome uncertain/);assert.equal(view.composerError.hidden,false);assert.match(view.composerError.textContent,/original usage remains recorded/);}
    else{finish({status:'fallback'});await pending;}
    assert.equal(calls.filter(call=>call[0]==='prepare').length,1);}
});


test('Add to brief stays in the retained chat and uses the composer position without a popup',async t=>{
 const view=fixedView(t),button={dataset:{goalAction:'add-fact'}};
 await view.controller.click({target:{closest:s=>s==='[data-goal-conflict]'?null:button}});
 assert.equal(view.thread.hidden,false);assert.equal(view.composer.hidden,true);assert.equal(view.editor.hidden,false);
 assert.equal(view.main.dataset.goalView,'edit');assert.match(view.editor.className,/goal-chat-editor/);
 assert.match(view.editor.innerHTML,/Save to brief/);assert.doesNotMatch(view.editor.innerHTML,/<dialog|<details|<summary/);
 assert.equal(view.composer.draft,view.draft);assert.equal(view.composer.draft.files,view.files);
 view.controller.closeEditor();assert.equal(view.thread.hidden,false);assert.equal(view.composer.hidden,false);
 assert.equal(view.composer.draft.value,'An unsent follow-up');
});


test('detail options follow the selected meaning without hiding applicable rule controls',()=>{
 const source=readFileSync(new URL('../src/cases/goal-first.js',import.meta.url),'utf8');
 const code=source.slice(source.indexOf('function updateFactFields(){'),source.indexOf("  editor.addEventListener('change'"));
 const form={elements:{role:{value:'supplier_requirement'},unknown:{checked:false}}},mandatory={},rule={},known={},question={};
 const editor={querySelector:s=>({'#goal-fact-form':form,'[data-goal-known]':known,'[data-goal-unknown]':question}[s]),querySelectorAll:()=>[mandatory,rule]};
 const update=()=>vm.runInNewContext('('+code+')()',{editor});
 update();assert.equal(mandatory.hidden,false);assert.equal(rule.hidden,false);assert.equal(known.hidden,false);assert.equal(question.hidden,true);
 form.elements.role.value='buyer_fact';update();assert.equal(mandatory.hidden,true);assert.equal(rule.hidden,true);assert.equal(known.hidden,false);
 form.elements.unknown.checked=true;update();assert.equal(known.hidden,true);assert.equal(question.hidden,false);
});


test('manual requirement revisions retain exact matching metadata and explicitly reviewed attribution',()=>{
 const original={key:'height',label:'Height',value:45,mandatory:true,operator:'gte',value_type:'number',unit:'cm',weight:2.5,tolerance:0.5,valid_until:'2027-01-01T00:00:00+00:00',source_evidence_id:'evidence-1',source_note:'Reviewed exact passage'};
 const fields={key:'height',label:'Seat height',value:46,mandatory:false,operator:'gte',value_type:'number'};
 const revised=editedRequirement(original,fields,'recorded');
 assert.deepEqual(revised,{...original,...fields});assert.equal(original.value,45);
 assert.throws(()=>editedRequirement(original,fields),/Choose the source/);
 const buyer=editedRequirement(original,fields,'buyer');
 assert.equal(buyer.source_evidence_id,null);assert.equal(buyer.source_note,null);assert.equal(buyer.unit,'cm');assert.equal(buyer.tolerance,0.5);assert.equal(buyer.weight,2.5);assert.equal(buyer.valid_until,original.valid_until);
 assert.throws(()=>editedRequirement(original,{...fields,value:'46',value_type:'text'},'recorded'),/numeric tolerance/);
 assert.throws(()=>editedRequirement(original,{...fields,operator:'contains'},'recorded'),/numeric tolerance/);
 assert.deepEqual(editedRequirement(null,fields),fields);
});


test('large requirement review leaves new and changed rules unselected while preserving exact confirmed rules',()=>{
  const data=example();data.active_requirement_version=7;data.goal_first.confirmed_requirement_version=2;
  const candidates=Array.from({length:41},(_,i)=>({id:'fact-'+i,key:'rule_'+i,label:'Requirement '+i,
    value:'Exact complete clause '+i+' <source>',role:'supplier_requirement',state:'proposed',
    requirement:{key:'rule_'+i,label:'Requirement '+i,value:'Exact complete clause '+i+' <source>',operator:'contains',mandatory:i!==40,source_note:'Exact source note '+i}}));
  candidates[0].state='confirmed';candidates[1].state='confirmed';
  data.requirements.requirements=[{...candidates[0].requirement},{...candidates[1].requirement,source_note:'Earlier source note'}];
  data.goal_first.facts=candidates;
  const before=JSON.stringify(data);
  assert.equal(initialRequirementSelection(data.requirements.requirements,candidates.slice(0,40)).length,40,'small review choices stay unchanged');
  assert.deepEqual(initialRequirementSelection(data.requirements.requirements,candidates),['fact-0']);
  const html=renderGoalWorkspace(data),form=html.match(/<form id="goal-confirm-form"[\s\S]*?<\/form>/)[0];
  assert.match(html,/brief-confirmation-large/);assert.match(form,/1 of 41 requirements selected/);
  const choices=[...form.matchAll(/<input type="checkbox" name="fact" value="([^"]+)"([^>]*)>/g)];
  assert.equal(choices.length,41);assert.deepEqual(choices.filter(m=>m[2].includes('checked')).map(m=>m[1]),['fact-0']);
  for(let i=0;i<41;i++)assert.ok(form.includes('Exact complete clause '+i+' &lt;source&gt;'));
  assert.match(form,/Preference/);assert.doesNotMatch(form,/<source>|data-requirement-change="added"/);
  assert.match(form,/data-requirement-change="removed"/);assert.match(form,/Earlier source note/);
  assert.equal(JSON.stringify(data),before);
});

test('large review starts with no proposed choices selected and tracks deliberate selection without enabling blocked cases',()=>{
  const data=example();data.active_requirement_version=1;
  data.goal_first.facts=Array.from({length:41},(_,i)=>({id:'fact-'+i,key:'rule_'+i,label:'Requirement '+i,value:true,
    role:'supplier_requirement',state:'proposed',requirement:{key:'rule_'+i,label:'Requirement '+i,value:true,operator:'true',mandatory:true}}));
  const html=renderGoalWorkspace(data),formHtml=html.match(/<form id="goal-confirm-form"[\s\S]*?<\/form>/)[0];
  assert.match(formHtml,/0 of 41 requirements selected/);assert.doesNotMatch(formHtml,/name="fact"[^>]*checked/);
  assert.match(formHtml,/type="submit" disabled>Confirm/);assert.doesNotMatch(formHtml,/data-requirement-change="added"/);
  let selected=[];const output={},button={},error={},empty={},count={};
  const nodes={'[data-confirmation-diff]':output,'button[type="submit"]':button,'.form-error':error,'[data-confirmation-empty]':empty,'[data-confirmation-selection]':count,'[data-stale-review]':{}};
  const form={dataset:{draftVersion:'3',nativeVersion:'1',confirmedVersion:''},querySelectorAll:()=>selected,querySelector:s=>nodes[s]||null};
  updateRequirementReview(form,data);assert.equal(button.disabled,true);assert.equal(count.textContent,'0 of 41 requirements selected');
  selected=[{value:'fact-40'}];updateRequirementReview(form,data);
  assert.equal(button.disabled,false);assert.equal(count.textContent,'1 of 41 requirements selected');assert.match(output.innerHTML,/Requirement 40/);assert.doesNotMatch(output.innerHTML,/Requirement 39/);
  for(const block of ['paused','stopped','denied']){
    const blocked=structuredClone(data);
    if(block==='paused')blocked.goal_first.control_state='paused';
    if(block==='stopped')blocked.status='stopped';
    if(block==='denied')blocked.goal_first.permissions={can_control:false};
    updateRequirementReview(form,blocked);assert.equal(button.disabled,true,block);
  }
  data.goal_first.draft_version=4;updateRequirementReview(form,data);assert.equal(button.disabled,true);assert.match(error.textContent,/brief changed/);
});

test('only a deliberate continuation carries the prior preparation identity',async()=>{
  const data=example(),api=apiFor(data);
  await completeBriefAiStep(api,data,{...consent(),continueFrom:'preparation-reviewed'});
  assert.equal(api.calls[2][2].continue_from,'preparation-reviewed');
  assert.equal(api.calls.filter(x=>x[0]==='prepare').length,1);
});

test('saved packets can be reviewed for continuation only inside the original deadline',()=>{
  const data=example();data.goal_first.preparations=[{id:'preparation-reviewed',status:'fallback',
    result:{accepted_packets:2,packet_count:5,deadline:new Date(Date.now()+60000).toISOString()}}];
  assert.match(renderGoalWorkspace(data),/Continue saved packets/);
  data.goal_first.preparations[0].result.deadline='2020-01-01T00:00:00Z';
  assert.doesNotMatch(renderGoalWorkspace(data),/Continue saved packets/);
  assert.match(renderGoalWorkspace(data),/Review another attempt/);
});

test('a sent bubble and cleared composer render before the delayed reply completes',async t=>{
  const previous=globalThis.FormData;t.after(()=>globalThis.FormData=previous);
  globalThis.FormData=class {constructor(form){this.values=form.values;}[Symbol.iterator](){return Object.entries(this.values)[Symbol.iterator]();}get(name){return this.values[name]??null;}};
  const message='Please check the schedule.',events=[];let finish,shown='';
  const api={goalStatement:async(id,body)=>{events.push('saved');view.data.goal_first.statements.push({id:'outgoing',body:body.message,created_at:'2026-11-01T00:00:00Z'});return {statement_id:'outgoing'};},
    getCase:async()=>view.data,converse:()=>{events.push('dispatch');return new Promise(resolve=>finish=resolve);}};
  const view=fixedView(t,{api,refresh:async()=>{events.push('render');shown=renderGoalWorkspace(view.data);}});
  const form={id:'goal-chat-form',dataset:{},values:{message},reset(){events.push('clear');this.values.message='';}};
  const pending=view.controller.submit({target:form,submitter:{},preventDefault(){}});
  await new Promise(resolve=>setImmediate(resolve));
  assert.deepEqual(events,['saved','clear','render','dispatch']);
  assert.match(shown,/Please check the schedule\./);assert.equal(form.values.message,'');assert.equal(view.cleaned(),1);
  finish({status:'succeeded'});await pending;assert.equal(events.filter(x=>x==='dispatch').length,1);
});

test('saving failure keeps the unsent composer and does not start a reply',async t=>{
  const previous=globalThis.FormData;t.after(()=>globalThis.FormData=previous);
  globalThis.FormData=class {constructor(form){this.values=form.values;}[Symbol.iterator](){return Object.entries(this.values)[Symbol.iterator]();}get(name){return this.values[name]??null;}};
  const view=fixedView(t,{api:{goalStatement:async()=>{throw Error('Save failed');},converse:async()=>assert.fail('Never dispatch an unsaved message')}});
  const form={id:'goal-chat-form',dataset:{},values:{message:'Keep my wording'},reset:()=>assert.fail('Keep text on save failure')};
  await assert.rejects(view.controller.submit({target:form,submitter:{},preventDefault(){}}),/Save failed/);
  assert.equal(form.values.message,'Keep my wording');assert.equal(view.cleaned(),0);
});

test('reply transport failure targets the current composer after the outgoing bubble remount',async()=>{
  const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
  const fn=source.slice(source.indexOf('async function mutation('),source.indexOf('async function createCase(',source.indexOf('async function mutation(')));
  const old={id:'goal-chat-form',isConnected:false,querySelectorAll:()=>[]},live={id:'goal-chat-form'},tab={querySelectorAll:()=>[]};let reported,failed=false;
  const state={busy:false,current:{goal_first:{}},page:'case'};
  const ctx={state,$:id=>id==='tab-content'?tab:id==='goal-chat-form'?live:null,setGoalBusy:()=>{},
    briefWork:{fail:()=>failed=true},showError:(error,target)=>{reported={error,target};},clearResearchPending(){},clearAgentPending(){}};
  vm.runInNewContext(fn+'this.mutate=mutation',ctx);
  await ctx.mutate(null,old,async()=>{throw Error('Connection lost');});
  assert.equal(reported.target,live);assert.equal(reported.error.message,'Connection lost');assert.equal(failed,true);
});


test('a new case describes its public-only default authority without implying broader delegation',()=>{
  const data=example();data.goal_first.authority_state='research_only';
  const html=renderBriefDetails(data,{label:'Saved',detail:''});
  assert.match(html,/<dt>Authority<\/dt><dd>Research only<\/dd>/);
  assert.doesNotMatch(html,/>research_only</);
  assert.match(html,/Review case delegation/);
});
