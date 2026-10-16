import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {renderUsageAnalyst,usageSummaryCsv,renderUsageWorkspace,usageDefaults} from '../src/components/usage-analyst.js';
import {renderSettingsCenter} from '../src/settings-center.js';
import {canReadSettings,resolveSettingsRoute} from '../src/settings-definition.js';

const call={id:'model_saved1',case_id:'case_saved',case_title:'Recorded case',agent:'research',task:'research_plan',category:'Equipment',status:'failed',input_units:120,output_units:null,usage_state:'partial',error:'timeout',provider:'fixture',model_id:'offline',created_at:'2026-10-14T10:00:00+00:00',flags:[]};
const data={totals:{calls:101,input_units:120,output_units:0,input_reports:1,output_reports:0,reported:0,partial:1,unknown:100,failed:1,retries:0},groups:{agent:[{value:'research',calls:101}],category:[],case_id:[],task:[],model_id:[]},daily:[],calls:[call],selected:call,lineage:[call],pagination:{offset:0,limit:12,total:101},coverage:{notice:'Missing usage is not zero.',activation_at:'2026-10-14T10:00:00Z',legacy_calls:0,excluded_local_or_not_sent:2}};

test('real totals cover all pages; unknown output and absent retries stay explicit',()=>{
 const html=renderUsageAnalyst({data});
 assert.match(html,/101 selected calls · totals cover all pages/);
 assert.match(html,/Text produced[\s\S]*?Not reported/);
 assert.match(html,/100<\/strong>/);
 assert.match(html,/No explicit retry link was saved/);
 assert.match(html,/The response timed out/);
 assert.doesNotMatch(html,/Sample data|Case 024|2\.40M|second try/i);
 assert.equal((html.match(/class="ua-agent /g)||[]).length,5);
});
test('selected portraits, role symbols and outfit themes reuse existing preferences',()=>{
 const html=renderUsageAnalyst({data,values:{agent_personas:{research:'gen-10',brief:'role'}}});
 assert.match(html,/data-avatar-theme="oxblood"/);
 assert.match(html,/saqr-aisha.webp/);
 assert.match(html,/data-agent-avatar="brief"><span aria-hidden="true">✎/);
 assert.doesNotMatch(html,/saqr-reem.webp|reference.png/);
});
test('untrusted metadata is escaped and malformed old dates do not break the view',()=>{
 const changed=structuredClone(data);changed.calls[0].case_title='<script>bad</script>';changed.selected=changed.calls[0];changed.calls[0].created_at='old invalid date';
 const html=renderUsageAnalyst({data:changed});
 assert.match(html,/&lt;script&gt;bad&lt;\/script&gt;/);
 assert.doesNotMatch(html,/<script>bad/);
 assert.match(html,/Not recorded/);
});
test('errors never claim zero usage, loading never invents records, empty history is honest',()=>{
 assert.match(renderUsageAnalyst({error:'Offline'}),/does not mean zero tokens/);
 assert.doesNotMatch(renderUsageAnalyst({loading:true}),/ua-agent-grid/);
 const empty=structuredClone(data);empty.totals={calls:0,input_units:0,output_units:0};empty.calls=[];empty.lineage=[];empty.selected=null;
 const html=renderUsageAnalyst({data:empty});assert.match(html,/No live model calls in this view/);assert.doesNotMatch(html,/One call detail/);
});
test('retry lineage and detail close work without inventing success',()=>{
 const retry={...call,id:'model_retry',retry_of:call.id,status:'succeeded',output_units:20,usage_state:'reported'};
 const changed={...data,lineage:[call,retry]};
 assert.match(renderUsageAnalyst({data:changed,selectedId:retry.id}),/data-usage-call="model_retry" aria-current="true"/);
 assert.match(renderUsageAnalyst({data:changed,selectedId:retry.id}),/Every linked attempt stays counted/);
 assert.doesNotMatch(renderUsageAnalyst({data:changed,selectedId:false}),/One call detail/);
});
test('usage uses existing trace roles, works without administration snapshot and remains reachable in every shell',()=>{
 assert.deepEqual(resolveSettingsRoute('personal','usage'),{workspace:'administration',section:'usage'});
 assert.equal(canReadSettings('usage',['buyer']),true);assert.equal(canReadSettings('usage',['workspace_admin']),false);
 const html=renderSettingsCenter({section:'usage',roles:['buyer'],usageData:data,administrationError:'Not permitted',personal:{values:{}}});
 assert.match(html,/id="usage-page-title"[^>]*>Usage Analyst/);assert.match(html,/ua-metrics/);assert.doesNotMatch(html,/Administration unavailable|class="settings-v2"/);
 for(const file of ['src/index.html','src/ai-project/index.html']) {
   const source=readFileSync(new URL('../'+file,import.meta.url),'utf8');
   assert.match(source,/title="Settings"[\s\S]*?title="Usage Analyst"/);
 }
});
test('peer workspace retains the role gate and selected appearance without a Settings shell',()=>{
 const html=renderUsageWorkspace({roles:['buyer'],data,values:{agent_personas:{research:'gen-10'}}});
 assert.match(html,/portfolio-workspace usage-workspace/);assert.match(html,/saqr-aisha.webp/);
 assert.doesNotMatch(html,/Settings navigation|Settings \/|Administration/);
 const denied=renderUsageWorkspace({roles:['workspace_admin'],data});
 assert.match(denied,/Permission required/);assert.doesNotMatch(denied,/Recorded case|ua-metrics/);
 const settings=renderSettingsCenter({section:'appearance',roles:['buyer']});
 assert.match(settings,/href="\?view=usage" data-settings-page="usage"/);
 assert.match(readFileSync(new URL('../src/ai-project/index.html',import.meta.url),'utf8'),/href="\/\?view=usage" aria-label="Usage Analyst"/);
});

function navigation(api={modelUsage:async()=>data}) {
 const nodes={},urls=[],scrolls=[];
 const node=id=>nodes[id]??=( {dataset:{},attributes:{},hidden:false,innerHTML:'',setAttribute(k,v){this.attributes[k]=v;},contains(){return false;},focus(){},append(){},querySelectorAll(){return [];},querySelector(){return null;}} );
 const root={dataset:{},classList:{toggle(){}}};
 const context=vm.createContext({AGENTS:[],api,usageDefaults,renderUsageWorkspace,renderSettingsCenter,resolveSettingsRoute,
   document:{documentElement:root,getElementById:node,querySelectorAll:()=>[],activeElement:null},
   window:{matchMedia:()=>({matches:false}),scrollTo(...position){scrolls.push(position);},confirm:()=>false},localStorage:{getItem:()=>null,setItem(){}},
   history:{state:{},pushState(state,_,url){urls.push({mode:'push',url});},replaceState(state,_,url){urls.push({mode:'replace',url});}},
   URLSearchParams,setTimeout(){},clearTimeout(){},
 });
 const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
 vm.runInContext(source+'\nthis.h={state,openUsage,openSettings,showPage,loadUsage,filterUsage};',context);
 context.h.state.session={principal:{roles:['buyer']}};
 context.h.state.preferences={values:{last_workspace:'desk',agent_personas:{research:'gen-10'}}};
 return {...context.h,nodes,root,urls,scrolls};
}
test('normal and legacy entry open the main shell with canonical links and case scope',async()=>{
 const h=navigation();await h.openUsage();
 assert.equal(h.state.page,'usage');assert.equal(h.root.dataset.page,'usage');
 assert.equal(h.nodes.app.dataset.settingsOpen,'false');assert.equal(h.nodes['secondary-workspace'].hidden,false);
 assert.equal(h.nodes['usage-analyst-nav'].attributes['aria-current'],'page');
 assert.equal(h.nodes['settings-nav'].attributes['aria-current'],'false');
 assert.match(h.nodes['secondary-workspace'].innerHTML,/saqr-aisha.webp/);
 assert.deepEqual(h.urls,[{mode:'push',url:'?view=usage'}]);
 await h.openSettings('administration',false,'case_saved','usage');
 assert.deepEqual(h.urls.at(-1),{mode:'replace',url:'?view=usage&case_id=case_saved'});
 assert.equal(h.state.usageFilters.case_id,'case_saved');
});
test('busy and unsaved work guards prevent usage navigation and reads',async()=>{
 let calls=0;const h=navigation({modelUsage:async()=>{calls++;return data;}});
 h.state.page='case';h.state.busy=true;await h.openUsage();assert.equal(h.state.page,'case');
 h.state.busy=false;h.state.dirty=true;await h.openSettings('administration',true,null,'usage');
 assert.equal(h.state.page,'case');assert.equal(calls,0);assert.equal(h.urls.length,0);
});
test('a late usage reply cannot replace another workspace or a newer usage request',async()=>{
 const pending=[];const h=navigation({modelUsage:()=>new Promise(resolve=>pending.push(resolve))});
 const first=h.openUsage();h.showPage('cases');pending[0](data);await first;
 assert.equal(h.state.page,'cases');assert.equal(h.state.usageData,null);
 const older=h.openUsage(false);const newer=h.openUsage(false,'case_saved');
 const fresh={...data,totals:{...data.totals,calls:2}};pending[2](fresh);await newer;pending[1](data);await older;
 assert.equal(h.state.usageData.totals.calls,2);assert.equal(h.state.usageLoading,false);
 assert.equal(h.scrolls.length,1,'Only the newest workspace entry may reset the reading position');
});
test('summary export contains totals and coverage only, preserving unknown usage',()=>{
 const csv=usageSummaryCsv(data);assert.match(csv,/"Calls","101"/);assert.match(csv,/Unknown calls/);
 assert.doesNotMatch(csv,/case_saved|model_saved|Recorded case|offline/);
 assert.match(csv,/"Reported output tokens","Not reported"/);
});
