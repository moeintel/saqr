import {resolveAgentGuide} from '../src/agents/guide.js';
import {workspaceHeading} from '../src/components/workspace-shell.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
import {settingsGroups,settingsPages,resolveSettingsRoute,searchSettings,canReadSettings,configurationPayload,academicRunPayload,architecture} from '../src/settings-definition.js';
import {renderSettingsCenter,renderSettingsDialog} from '../src/settings-center.js';

const personal={values:{visual_style:'precision',appearance:'light',text_scale:'large',reduced_motion:false,assistant:'mira',start_destination:'command',last_workspace:'desk'},legacy_imported:true};
const admin={runtime:{operating_scope:{category:'Event photography services',jurisdiction:'Abu Dhabi, UAE',primary_language:'en'},session_minutes:480},permissions:['membership:manage','config:draft','config:validate','release:activate'],people:[],identity:{session_minutes:480},configurations:[{id:'active',version:2,status:'active',reason:'Approved category',config:{operating_scope:{category:'Event photography services',jurisdiction:'Abu Dhabi, UAE',primary_language:'en'},session_minutes:480,retention:{case_days:365,access_audit_days:365,research_days:730},integrations:{search:{enabled:false,provider:'replay'},mailbox:{enabled:false,provider:'sandbox'}},release:{external_actions:'disabled'}}}],integrations:{model:{configured:false},search:{provider:'replay',active:false},mailbox:{provider:'sandbox',active:false}},operations:{external_actions:'disabled'},release_gates:[],access_audit:[]};
const roles=['workspace_admin','operator','data_owner','release_owner','researcher','reviewer','buyer'];
const academic={tracks:[{title:'Applied NLP · Fall',finding:'Negative development result',limit:'Fixture only',status:'measured_development_fixture',sources:[]}],artifacts:{'nlp-result':{filename:'development_results.json',url:'/api/research-evidence/artifacts/nlp-result',sha256:'a'.repeat(64)}},registry:{datasets:[],dataset_sources:[],eligible_reviewers:[],reviewer_assignments:[],allowed_jobs:[{key:'nlp_development_fixture',track:'applied_nlp'},{key:'production_local_replay',track:'ai_in_production'}],runs:[{id:'negative',version:1,track:'applied_nlp',status:'completed',manifest:{random_seed:0},result:{outcome:'negative',summary:'Concept proxy did not beat lexical.',claim_limit:'Fixture only',artifact_sha256:'b'.repeat(64)}}],capstone_training:'disabled'}};
const render=(section,extra={})=>renderSettingsCenter({section,personal,roles,administration:admin,academic,...extra});

test('all 18 pages resolve uniquely; legacy URLs and anchors retain their destination',()=>{
  assert.equal(Object.keys(settingsPages).length,18);
  for(const group of settingsGroups) for(const section of group.pages) assert.deepEqual(resolveSettingsRoute('personal',section),{workspace:group.id,section});
  assert.deepEqual(resolveSettingsRoute(null,null,'system'),{workspace:'administration',section:'operations'});
  assert.deepEqual(resolveSettingsRoute('personal',null,'research'),{workspace:'academic',section:'research'});
  assert.equal(resolveSettingsRoute('academic',null,'settings','#academic-runs').section,'runs');
  assert.equal(resolveSettingsRoute('personal',null,'settings','#admin-scope').section,'scope');
  assert.equal(resolveSettingsRoute('invalid','../../secrets').section,'appearance');
  assert.equal(resolveSettingsRoute('personal','','settings','#constructor').section,'appearance');
  assert.deepEqual(searchSettings('market search').flatMap(g=>g.pages),['integrations']);
  assert.deepEqual(searchSettings('nonexistent capability'),[]);
});
test('Settings reads respect independent responsibilities; admin has no trace/research authority',()=>{
  assert.equal(canReadSettings('people',['workspace_admin']),true);
  assert.equal(canReadSettings('operations',['workspace_admin']),false);
  assert.equal(canReadSettings('architecture',['workspace_admin']),false);
  assert.equal(canReadSettings('operations',['buyer']),true);
  assert.equal(canReadSettings('scope',['buyer']),false);
  const denied=render('scope',{roles:['buyer']});
  assert.match(denied,/Permission required/);
  assert.doesNotMatch(denied,/Event photography services|data-settings-action="configuration"/);
  const readOnly=render('scope',{roles:['data_owner'],administration:{...admin,permissions:[]}});
  assert.match(readOnly,/Event photography services/);
  assert.doesNotMatch(readOnly,/data-settings-action="configuration"/);
});
test('configuration payload changes only approved editable fields and preserves external gates',()=>{
  const base=admin.configurations[0].config;
  const before=structuredClone(base);
  const payload=configurationPayload({reason:'Longer local retention',category:base.operating_scope.category,jurisdiction:base.operating_scope.jurisdiction,session_minutes:'480',case_days:'730',access_audit_days:'365',research_days:'730'},base);
  assert.equal(payload.config.retention.case_days,730);
  assert.deepEqual(payload.config.integrations,base.integrations);
  assert.deepEqual(payload.config.release,base.release);
  assert.deepEqual(base,before);
  assert.equal(payload.config.operating_scope.primary_language,'en');
});
test('run payload uses server allowlist, seed zero and optional exact IDs',()=>{
  const payload=academicRunPayload({job_key:'production_local_replay',random_seed:'0',objective:'Check local replay',limitations:'No provider load'},academic.registry.allowed_jobs);
  assert.deepEqual(payload,{track:'ai_in_production',job_key:'production_local_replay',dataset_snapshot_id:null,reviewer_assignment_ids:[],objective:'Check local replay',limitations:'No provider load',random_seed:0});
  assert.throws(()=>academicRunPayload({job_key:'train_capstone'},academic.registry.allowed_jobs),/allowlisted/);
});
test('task pages show saved preferences, complete evidence and no simulated connection controls',()=>{
  assert.match(render('comfort'),/data-setting-key="text_scale" data-setting-value="large" aria-pressed="true"/);
  assert.match(render('comfort'),/src="\/src\/assets\/mira-idle.png"/);
  assert.match(render('integrations'),/Secret values never enter or return/);
  assert.doesNotMatch(render('integrations'),/<input(?! id="settings-search")|Connect provider|type="password"/);
  assert.match(render('runs'),/Concept proxy did not beat lexical/);
  assert.match(render('runs'),new RegExp('b'.repeat(64)));
  assert.match(render('results'),/Four executable policies/);
  assert.match(render('results'),/independent comparison not run/);
  assert.doesNotMatch(render('results'),/Prepared protocol · not executed/);
  assert.match(render('sources'),/href="\/api\/research-evidence\/artifacts\/nlp-result"/);
  assert.doesNotMatch(render('sources'),/href="[^"]*SAQR_MASTER/);
});
test('each page renders separately without long hidden forms; dialogs perform one reviewed operation',()=>{
  for(const section of Object.keys(settingsPages)){assert.equal(workspaceHeading({page:'settings',settingsPage:section}).title,'Settings');if(section!=='usage')assert.ok(render(section).includes(settingsPages[section].name.replaceAll("&","&amp;")));};
  assert.doesNotMatch(render('people'),/<form/);
  assert.doesNotMatch(render('scope'),/<form/);
  assert.doesNotMatch(render('datasets'),/<form/);
  const dialog=renderSettingsDialog('configuration',{administration:admin});
  assert.match(dialog,/Review draft/);
  assert.doesNotMatch(dialog,/Activate version/);
  const run=renderSettingsDialog('run',{academic});
  assert.match(run,/name="random_seed" value="0"/);
  assert.doesNotMatch(run,/<select name="dataset_snapshot_id"[^>]*required/);
});
test('trace retains recorded zeros, missing measurements and protected recovery role',()=>{
  const record={case:{id:'qa-case',title:'QA fixture',requirement_version:1,authority_version:1},model_calls:[{model_id:'test',latency_ms:0,input_units:null,cost:null}],actions:[],interventions:[],outbox:[],activity:[]};
  const html=render('operations',{roles:['buyer'],administration:null,systemRecord:record});
  assert.match(html,/Latency · ms<\/dt><dd>0/);
  assert.match(html,/Not measured/);
  assert.doesNotMatch(html,/data-settings-action="recovery"/);
  assert.match(html,/QA fixture/);
});
test('academic denial omits approval and execution controls; error text is escaped',()=>{
  assert.doesNotMatch(render('datasets',{roles:['researcher']}),/data-settings-action="dataset-decision"/);
  assert.doesNotMatch(render('runs',{roles:['data_owner']}),/data-settings-action="run-step"|data-settings-action="run"/);
  assert.match(render('scope',{administrationError:'<script>bad</script>'}),/&lt;script&gt;bad/);
});
test('source definition matches the final PDF and retains research contracts',()=>{
  const master=readFileSync(new URL('../../'+architecture.source,import.meta.url));
  assert.equal(createHash('sha256').update(master).digest('hex'),architecture.sha256);
  const text=readFileSync(new URL('../../docs/reference/SAQR_MASTER_PROPOSAL_V3_0_2026-10-31.md',import.meta.url),'utf8');
  assert.ok(text.includes(architecture.question));
  assert.equal(architecture.roles.length,4);assert.equal(architecture.responses.length,7);
  for(const [name,responsibility] of architecture.roles){assert.ok(text.includes(name));assert.ok(responsibility.length>0);}
  const protocol=JSON.parse(readFileSync(new URL('../../evaluations/acc/variants.json',import.meta.url)));
  assert.deepEqual(architecture.variants,protocol.variants.map(v=>v.label));
});

test('Settings uses the shared native guide while retaining its research access boundary',()=>{
  const html=render('architecture');
  assert.match(html,/class="agent-guide agent-guide-architecture-view agent-guide-combined"/);
  assert.match(html,/<h3 id="agent-guide-title">One case, four specialist roles<\/h3>/);
  assert.match(html,/agent=research&amp;mode=architecture/);
  assert.match(html,/What is built and what remains/);
  assert.match(html,/real mail needs separate current approval/);
  assert.match(html,/sending and new price analysis stay blocked/);
  assert.doesNotMatch(html,/Tavily|Brave/);
  assert.match(html,/Independent usefulness on unfamiliar offers\/replies/);
  assert.match(html,/genuine human review/);
  assert.doesNotMatch(html,/<iframe|<dialog/);
  const denied=render('architecture',{roles:['buyer']});assert.match(denied,/Permission required/);assert.doesNotMatch(denied,/agent-guide-title/);
});

test('current guide links preserve unsaved Settings and case state when leaving is declined',()=>{
  const links=[...render('architecture').matchAll(/href="([^"]+)" data-agent-guide/g)].map(match=>match[1].replaceAll('&amp;','&'));
  assert.ok(links.length>=6);
  let confirmations=0;
  const context=vm.createContext({document:{getElementById:()=>({open:false})},window:{confirm:()=>{confirmations++;return false;}},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],URL,URLSearchParams,resolveAgentGuide,location:new URL('http://saqr.local/?view=settings&section=architecture'),api:new Proxy({}, {get(){throw Error('Unexpected API access');}})});
  const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
  vm.runInContext(source+'\nthis.guide={state,handleIntroductionGo};',context);
  const {state,handleIntroductionGo}=context.guide;
  state.page='settings';state.settingsPage='architecture';state.dirty=true;state.settingsDirty=true;state.current={id:'saved-case'};
  for(const href of links){
    const event={button:0,target:{closest:()=>({href,hasAttribute:name=>name==='data-agent-guide'})},preventDefault(){this.defaultPrevented=true;}};
    handleIntroductionGo(event);
    assert.equal(event.defaultPrevented,true);
    assert.equal(state.page,'settings');assert.equal(state.settingsPage,'architecture');
    assert.equal(state.dirty,true);assert.equal(state.settingsDirty,true);assert.equal(state.current.id,'saved-case');
  }
  assert.equal(confirmations,links.length);
});

test('standalone research explains the locked design with reviewed location and conversation-led entry',async()=>{
  const {renderResearch}=await import('../src/agents/research.js');
  const html=renderResearch({description:'Find media production companies',jurisdiction:'Unconfirmed',category:'Unclassified purchasing need',suppliers:[],activity:[]});
  assert.match(html,/Shared technical architecture/);
  assert.match(html,/Local checks do not establish live quality/);
  assert.match(html,/HTTPX\/Trafilatura/);
  assert.match(html,/name="location" minlength="2" maxlength="160" value=""/);
  assert.match(html,/Supplier discovery is disabled/);
  assert.equal((html.match(/How Saqr does it/g)||[]).length,5);
  assert.doesNotMatch(html,/id="market-research-architecture"/);
});


test('Branding is available as a personal page and preserves the selected concept with a portable HTML copy',()=>{
  assert.equal(canReadSettings('branding',[]),true);
  assert.deepEqual(resolveSettingsRoute('academic','branding'),{workspace:'personal',section:'branding'});
  const html=render('branding',{roles:[]});
  assert.match(html,/Selected Saqr Cinzel large-falcon signature/);
  assert.match(html,/href="\/src\/branding\/selected-concept.html" download="saqr-selected-concept.html"/);
  assert.doesNotMatch(html,/<iframe/);
  const portable=readFileSync(new URL('../src/branding/selected-concept.html',import.meta.url),'utf8');
  const embeddedArt=[...portable.matchAll(/data:image\/png;base64,([A-Za-z0-9+/=]+)/g)].map(match=>Buffer.from(match[1],'base64'));
  assert.equal(embeddedArt.length,2);
  for(const bytes of embeddedArt) assert.deepEqual(bytes,readFileSync(new URL('../src/assets/saqr-core-icon.png',import.meta.url)));
  const embeddedFont=portable.match(/data:font\/ttf;base64,([A-Za-z0-9+/=]+)/)[1];
  assert.deepEqual(Buffer.from(embeddedFont,'base64'),readFileSync(new URL('../src/assets/fonts/Cinzel-Variable.ttf',import.meta.url)));
  assert.match(html,/href="\/src\/branding\/original-paper-relief-concept.html"/);
  const original=readFileSync(new URL('../src/branding/original-paper-relief-concept.html',import.meta.url),'utf8');
  assert.deepEqual(Buffer.from(original.match(/data:image\/png;base64,([A-Za-z0-9+/=]+)/)[1],'base64'),readFileSync(new URL('../src/assets/saqr-paper-relief.png',import.meta.url)));
  assert.equal((portable.match(/data:font\/ttf;base64,/g)||[]).length,2);
  assert.doesNotMatch(portable,/src="\/|url\('\//);
  assert.doesNotMatch(render('appearance'),/Signature & colour|data-settings-action="workspace-appearance"/);
});

test('owned supplier controls show usage and review increases without resetting allowance',()=>{
  const supplier_index={config_id:'cfg',configuration:{enabled:true},coverage:{purchase:'event photography',area:'Dubai',limitation:'Live quality requires review'},documents:2,fixture_documents:3,profiles:[],jobs:[{id:'job',source_id:'hub',status:'partial',usage:{requests:4,bytes:200,reserved_bytes:500,limits:{max_requests:120}},input:{max_requests:100,max_bytes:20971520}}]};
  const administration={...admin,permissions:[...admin.permissions,'collection:operate'],supplier_index,integrations:{...admin.integrations,search:{provider:'supplier_index'}}};
  const html=render('integrations',{administration});
  assert.match(html,/Local index · no search credential/);
  assert.match(html,/4 requests · 200 bytes · 500 reserved/);
  assert.match(html,/data-step="increase"/);
  const dialog=renderSettingsDialog('collection-increase',{administration,academic,id:'job'});
  assert.match(dialog,/original deadline/);
  assert.match(dialog,/value="120"/);
  assert.doesNotMatch(render('integrations',{administration:{...administration,permissions:[]}}),/data-step="increase"/);
});


test('invalid source configuration JSON stays in the form with a visible error and no write',()=>{
  let writes=0,notice=null;
  const values={supplier_index:'{invalid',reason:'Keep invalid source draft'};
  class TestFormData {constructor(){return Object.entries(values);}}
  const form={dataset:{settingsForm:'configuration'},querySelector(){return notice;},prepend(value){notice=value;}};
  const context=vm.createContext({document:{createElement(){return {dataset:{},setAttribute(){},focus(){this.focused=true;}};}},window:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],configurationPayload,SyntaxError,FormData:TestFormData,crypto:{randomUUID:()=> 'test'},api:new Proxy({}, {get(){writes++;throw Error('Unexpected API access');}})});
  const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
  vm.runInContext(source+'\nstate.administration={configurations:[{status:"active",config:{}}]};this.submit=handleSettingsFormSubmit;',context);
  context.submit({preventDefault(){},target:form});
  assert.match(notice.textContent,/Invalid JSON/);assert.equal(notice.focused,true);
  assert.equal(values.supplier_index,'{invalid');assert.equal(writes,0);
});

test('goal-first entry uses the existing versioned configuration without implicit activation',()=>{
  const base={goal_first_entry:true,operating_scope:{},retention:{}};
  assert.equal(configurationPayload({},base).config.goal_first_entry,true);
  assert.equal(configurationPayload({goal_first_entry:'false'},base).config.goal_first_entry,false);
  assert.equal(configurationPayload({goal_first_entry:'true'},{...base,goal_first_entry:false}).config.goal_first_entry,true);
});

test('the new configuration field stays hidden against a pre-upgrade backend',()=>{
  assert.doesNotMatch(renderSettingsDialog('configuration',{administration:admin}),/name="goal_first_entry"/);
  assert.match(renderSettingsDialog('configuration',{administration:admin,goalFirstSupported:true}),/name="goal_first_entry"/);
});

test('Research help distinguishes current IFM streaming/high intake from retained legacy profiles',()=>{
  const html=renderSettingsDialog('configuration',{administration:admin});
  assert.match(html,/Current IFM Research uses streamed delivery/);
  assert.match(html,/current intake remains 60 seconds, high effort and 32768 output tokens/);
  assert.match(html,/draft\/review use low effort/);
  assert.match(html,/Retained legacy intake versions keep their declared effort profiles/);
  assert.match(html,/128,000 bytes/);assert.match(html,/64,000-byte/);
  assert.doesNotMatch(html,/IFM research uses buffered chat|intake remains 60 seconds, low effort/);
});
