import {ownerOf,capabilityOf,roleLabel} from '../src/agents/roles.js';
import {sourcingDeskHeading} from '../src/cases/desk.js';
import {renderWorkspaceNavigation,renderWorkspaceHeader,workspaceHeading,syncWorkspaceHeader,currentCaseView} from '../src/components/workspace-shell.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {renderUsageAnalyst,usageSummaryCsv,renderUsageWorkspace,usageDefaults,findUsageCall} from '../src/components/usage-analyst.js';
import {renderSettingsCenter} from '../src/settings-center.js';
import {canReadSettings,resolveSettingsRoute} from '../src/settings-definition.js';

const call={id:'model_saved1',case_id:'case_saved',case_title:'Recorded case',agent:'research',task:'research_plan',category:'Equipment',status:'failed',input_units:120,output_units:null,usage_state:'partial',error:'timeout',provider:'fixture',model_id:'offline',created_at:'2026-10-14T10:00:00+00:00',flags:[]};
const data={totals:{calls:101,input_units:120,output_units:0,input_reports:1,output_reports:0,reported:0,partial:1,unknown:100,failed:1,retries:0},groups:{agent:[{value:'research',calls:101}],category:[],case_id:[],task:[],model_id:[]},daily:[],calls:[call],selected:call,lineage:[call],pagination:{offset:0,limit:12,total:101},coverage:{notice:'Missing usage is not zero.',activation_at:'2026-10-14T10:00:00Z',legacy_calls:0,excluded_local_or_not_sent:2}};

test('real totals cover all pages; unknown output and absent retries stay explicit',()=>{
 const html=renderUsageAnalyst({data,selectedId:call.id});
 assert.match(html,/101 selected calls · totals cover all pages/);
 assert.match(html,/Text produced[\s\S]*?Not reported/);
 assert.match(html,/100<\/strong>/);
 assert.match(html,/No explicit retry link was saved/);
 assert.match(html,/The response timed out/);
 assert.doesNotMatch(html,/Sample data|Case 024|2\.40M|second try/i);
 assert.equal((html.match(/class="ua-agent /g)||[]).length,4);
});
test('selected portraits, role symbols and outfit themes reuse existing preferences',()=>{
 const html=renderUsageAnalyst({data,values:{agent_personas:{research:'gen-10',brief:'role'}}});
 assert.match(html,/data-avatar-theme="oxblood"/);
 assert.match(html,/saqr-aisha.webp/);
 assert.match(html,/data-agent-avatar="brief"><span aria-hidden="true">✎/);
 assert.doesNotMatch(html,/saqr-reem.webp|reference.png/);
});
test('unattributed count uses scoped aggregates across pages and stays separate from unknown tokens',()=>{
 const changed=structuredClone(data);
 changed.totals={...changed.totals,calls:28,unknown:4,partial:0};
 changed.groups.agent=[{value:'research',calls:1},{value:null,calls:27}];
 changed.calls=[{...call,agent:null,input_units:null,output_units:null,usage_state:'unknown'}];
 changed.selected=changed.calls[0];changed.lineage=[];
 const html=renderUsageAnalyst({data:changed,selectedId:changed.selected?.id});
 assert.match(html,/Attributed: <strong>1<\/strong>/);
 assert.match(html,/Unattributed: <strong>27<\/strong>/);
 assert.match(html,/aria-label="Explore 27 unattributed calls"/);
 assert.match(html,/<option value="not_recorded" >Unattributed<\/option>/);
 assert.match(html,/4 calls have incomplete usage/);
 assert.match(html,/Missing usage is unknown/);
 assert.match(html,/Input tokens[\s\S]*?Not reported/);
 assert.equal((html.match(/class="ua-agent /g)||[]).length,4);
 assert.doesNotMatch(html,/Some earlier calls|Recovered agent label/);
 changed.totals.calls=27;changed.groups.agent=[{value:null,calls:27}];
 const filtered=renderUsageAnalyst({data:changed,filters:{agent:'not_recorded'}});
 assert.match(filtered,/Attributed: <strong>0<\/strong>/);
 assert.match(filtered,/<option value="not_recorded" selected>Unattributed<\/option>/);
});
test('zero unattributed count remains explicit and recovered labels identify their evidence',()=>{
 const changed=structuredClone(data);
 changed.selected=changed.calls[0]={...call,agent:'brief',agent_attribution:'verified_intake_workflow'};
 const html=renderUsageAnalyst({data:changed,selectedId:changed.selected?.id});
 assert.match(html,/Unattributed: <strong>0<\/strong>/);
 assert.match(html,/Recovered agent label/);
 assert.match(html,/Agent recovered from the verified historical intake workflow/);
 assert.match(html,/Partial data/);
 changed.selected.agent_attribution='saved_record_metadata';
 assert.match(renderUsageAnalyst({data:changed,selectedId:changed.selected?.id}),/Agent recovered from a unique match to saved record metadata/);
});
test('untrusted metadata is escaped and malformed old dates do not break the view',()=>{
 const changed=structuredClone(data);changed.calls[0].case_title='<script>bad</script>';changed.selected=changed.calls[0];changed.calls[0].created_at='old invalid date';
 const html=renderUsageAnalyst({data:changed,selectedId:changed.selected?.id});
 assert.match(html,/&lt;script&gt;bad&lt;\/script&gt;/);
 assert.doesNotMatch(html,/<script>bad/);
 assert.match(html,/Not recorded/);
});
test('errors never claim zero usage, loading never invents records, empty history is honest',()=>{
 assert.match(renderUsageAnalyst({error:'Offline'}),/does not mean zero tokens/);
 assert.equal((renderUsageAnalyst({loading:true}).match(/class="ua-agent /g)||[]).length,4);
 assert.match(renderUsageAnalyst({loading:true}),/Reading…/);assert.doesNotMatch(renderUsageAnalyst({loading:true}),/<strong>0<\/strong>/);
 const empty=structuredClone(data);empty.totals={calls:0,input_units:0,output_units:0};empty.calls=[];empty.lineage=[];empty.selected=null;
 const html=renderUsageAnalyst({data:empty});assert.match(html,/No saved calls in this view/);assert.doesNotMatch(html,/One call detail/);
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
 assert.equal(workspaceHeading({page:'usage'}).title,'Usage Analyst');assert.match(html,/ua-metrics/);assert.doesNotMatch(html,/Administration unavailable|class="settings-v2"/);
 for(const file of ['src/index.html','src/ai-project/index.html']) {
   const source=renderWorkspaceNavigation({project:file.includes('ai-project')});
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
 assert.match(renderWorkspaceNavigation({project:true}),/aria-label="Usage Analyst"[^>]*href="\/\?view=usage"/);
});

function navigation(api={modelUsage:async()=>data}) {
 const nodes={},urls=[],scrolls=[];let controls=[];
 const document={activeElement:null,querySelectorAll(selector){return controls.filter(n=>selector.startsWith('#')?n.id===selector.slice(1):n.matches(selector));}};
 const node=id=>nodes[id]??=({dataset:{},attributes:{},hidden:false,_html:'',setAttribute(k,v){this.attributes[k]=v;},contains(){return false;},focus(){document.activeElement=this;},append(){},querySelectorAll(){return [];},querySelector(){return null;},
  get innerHTML(){return this._html;},set innerHTML(html){this._html=html;if(id!=='secondary-workspace')return;controls=[];
   for(const match of html.matchAll(/<(?:button|select|h[123])\b([^>]*)>/g)){
    const attrs=match[1],dataset={};for(const d of attrs.matchAll(/data-(usage-[\w-]+)="([^"]*)"/g))dataset[d[1].replace(/-([a-z])/g,(_,c)=>c.toUpperCase())]=d[2];
    const control={id:attrs.match(/\bid="([^"]*)"/)?.[1],dataset,disabled:/\bdisabled\b/.test(attrs),focus(){document.activeElement=this;},matches(selector){return selector.split(',').some(part=>{const key=part.match(/\[data-(usage-[\w-]+)\]/)?.[1]?.replace(/-([a-z])/g,(_,c)=>c.toUpperCase());return key&&key in this.dataset;});}};controls.push(control);
   }
  }});
 document.getElementById=id=>id.startsWith('usage-')&&id!=='usage-analyst-nav'?controls.find(n=>n.id===id)||null:node(id);
 const root={dataset:{},classList:{toggle(){}}};
 const context=vm.createContext({ownerOf,capabilityOf,roleLabel,AGENTS:[],currentCaseView,workspaceHeading,syncWorkspaceHeader,sourcingDeskHeading,api,usageDefaults,findUsageCall,renderUsageWorkspace,renderSettingsCenter,resolveSettingsRoute,
   document:Object.assign(document,{documentElement:root}),
   window:{matchMedia:()=>({matches:false}),scrollTo(...position){scrolls.push(position);},confirm:()=>false},localStorage:{getItem:()=>null,setItem(){}},
   history:{state:{},pushState(state,_,url){urls.push({mode:'push',url});},replaceState(state,_,url){urls.push({mode:'replace',url});}},
   URLSearchParams,setTimeout(){},clearTimeout(){},
 });
 const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
 vm.runInContext(source+'\nthis.h={state,openUsage,openSettings,showPage,loadUsage,filterUsage,handleUsageClick};',context);
 context.h.state.session={principal:{roles:['buyer']}};
 context.h.state.preferences={values:{last_workspace:'desk',agent_personas:{research:'gen-10'}}};
 return {...context.h,nodes,root,urls,scrolls,document,control:dataset=>({dataset,matches:selector=>selector.split(',').some(p=>{const key=p.match(/\[data-(usage-[\w-]+)\]/)?.[1]?.replace(/-([a-z])/g,(_,c)=>c.toUpperCase());return key&&key in dataset;})})};
}
test('normal and legacy entry open the main shell with canonical links and case scope',async()=>{
 const h=navigation();await h.openUsage();
 assert.equal(h.state.page,'usage');assert.equal(h.root.dataset.page,'usage');
 assert.equal(h.root.dataset.page,'usage');assert.equal(h.nodes['secondary-workspace'].hidden,false);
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
test('unattributed filter requests the existing null-agent scope and resets pagination',async()=>{
 const reads=[];const h=navigation({modelUsage:async filters=>{reads.push(filters);return data;}});
 await h.openUsage();h.state.usageOffset=24;
 await h.filterUsage('agent','not_recorded');
 assert.equal(reads.at(-1).agent,'not_recorded');assert.equal(reads.at(-1).offset,0);
 assert.equal(h.state.page,'usage');assert.equal(h.state.usageFilters.agent,'not_recorded');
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


test('accounting receipt metadata and pending recovery are visible without changing token unknowns',()=>{
 const changed=structuredClone(data);
 changed.coverage.accounting_pending=1;
 changed.calls[0]={...call,accounting_version:2,usage_receipt_sha256:null,http_status:429,provider_request_id:'<request>',provider_response_id:null};
 changed.selected=changed.calls[0];
 const html=renderUsageAnalyst({data:changed,selectedId:changed.selected?.id});
 assert.match(html,/1 selected calls are awaiting a usage receipt or accounting recovery/);
 assert.match(html,/Usage receipt: Pending recovery or response/);
 assert.match(html,/HTTP status: 429/);
 assert.match(html,/&lt;request&gt;/);
 assert.doesNotMatch(html,/<request>/);
 assert.match(html,/Provider response ID: Not reported/);
 assert.match(html,/Missing usage is unknown/);
 changed.calls[0].usage_receipt_sha256='verified';changed.coverage.accounting_pending=0;
 assert.match(renderUsageAnalyst({data:changed,selectedId:changed.selected?.id}),/Usage receipt: Saved/);
 assert.doesNotMatch(renderUsageAnalyst({data:changed,selectedId:changed.selected?.id}),/selected calls are awaiting/);
});

test('confirmed interruption reads saved state and leaves unobserved tokens unknown',()=>{
 const changed=structuredClone(data);
 changed.selected=changed.calls[0]={...call,status:'interrupted',error:'interrupted',interrupted_at:'2026-10-15T04:00:00Z',accounting_version:2,input_units:null,output_units:null,usage_state:'unknown',usage_receipt_sha256:null,flags:['response_unobserved']};
 changed.lineage=[];changed.coverage.accounting_pending=0;
 const html=renderUsageAnalyst({data:changed,selectedId:changed.selected?.id});
 assert.match(html,/The owning process ended before this work finished/);
 assert.match(html,/Response not observed; interruption confirmed/);
 assert.match(html,/Usage unknown/);
 assert.match(html,/<option value="interrupted" >Interrupted/);
 assert.doesNotMatch(html,/Pending recovery or response|awaiting a usage receipt/);
 assert.match(html,/Missing usage is unknown/);
});

test('legacy ownership gaps are review-required without guessing an interruption',()=>{
 const changed=structuredClone(data);changed.coverage.recovery_unconfirmed=1;
 changed.selected=changed.calls[0]={...call,status:'running',recovery_unconfirmed:true,created_at:'2000-01-01T00:00:00Z',interrupted_at:null};
 const html=renderUsageAnalyst({data:changed,selectedId:changed.selected?.id});
 assert.match(html,/In progress/);
 assert.match(html,/Their outcomes need review; elapsed time cannot confirm interruption/);
 assert.match(html,/no execution owner/);
 assert.doesNotMatch(html,/The owning process ended/);
});

test('accounting block warns while retaining stored totals, unknowns and export disclosure',()=>{
 const changed=structuredClone(data);changed.coverage.accounting_blocked=true;
 const html=renderUsageAnalyst({data:changed,selectedId:changed.selected?.id});
 assert.match(html,/role="alert">Accounting needs review/);
 assert.match(html,/These are stored subtotals and may be incomplete/);
 assert.match(html,/No missing usage has been filled in/);
 assert.match(html,/101 selected calls/);assert.match(html,/Not reported/);
 const csv=usageSummaryCsv(changed);
 assert.match(csv,/Accounting needs review/);assert.match(csv,/Not reported/);
 changed.coverage.accounting_blocked=false;
 assert.doesNotMatch(renderUsageAnalyst({data:changed,selectedId:changed.selected?.id}),/role="alert">Accounting needs review/);
 assert.match(usageSummaryCsv(changed),/upstream usage can still be unknown/);
});

test('saved selected metadata never automatically opens details; only an explicit available ID does',()=>{
 assert.doesNotMatch(renderUsageAnalyst({data}),/One call detail/);
 assert.match(renderUsageAnalyst({data,selectedId:call.id}),/One call detail/);
 assert.doesNotMatch(renderUsageAnalyst({data,selectedId:'missing'}),/One call detail/);
 assert.equal(findUsageCall(data,'missing'),null);assert.equal(findUsageCall(data,false),null);
 const retry={...call,id:'linked'};assert.equal(findUsageCall({...data,lineage:[retry]},'linked'),retry);
});
test('agent scope names the selected role and gives other portraits Explore rather than invented zeros',()=>{
 for(const stage of ['lead','supplier_intelligence','commercial_intelligence','supplier_engagement']){
  const changed={...data,groups:{...data.groups,agent:[{value:stage,calls:3}]}};
  const html=renderUsageAnalyst({data:changed,filters:{agent:stage,days:7,case_id:'case_saved',category:'Equipment'}});
  assert.equal((html.match(/>Explore →<\/b>/g)||[]).length,3);assert.equal((html.match(/aria-pressed="true"/g)||[]).length,1);
  assert.match(html,/All agents<\/button>/);assert.match(html,/ua-scope[\s\S]*Last 7 days · Selected case · Equipment/);
  const empty={...changed,calls:[],selected:null,lineage:[]};assert.match(renderUsageAnalyst({data:empty,filters:{agent:stage}}),/No saved calls for [\s\S]*in this view/);
 }
});
test('loading discloses retained previous scope, disables stale records and export, and keeps all five cards',()=>{
 const html=renderUsageAnalyst({data,filters:{agent:'outreach'},loading:true});
 assert.match(html,/still show the previous view, not the newly selected filters/);assert.match(html,/<fieldset class="ua-results" disabled/);
 assert.match(html,/data-usage-action="export" disabled/);assert.equal((html.match(/class="ua-agent /g)||[]).length,4);
 assert.equal((html.match(/>Reading…<\/b>/g)||[]).length,4);
 const failed=renderUsageAnalyst({error:'Offline'});assert.equal((failed.match(/class="ua-agent /g)||[]).length,4);assert.doesNotMatch(failed,/<strong[^>]*>0<\/strong>/);
});
test('all five agent clicks retain the clicked focus; All agents restores comparison without clearing other filters',async()=>{
 const h=navigation();await h.openUsage();h.state.usageFilters.category='Equipment';h.state.usageFilters.days=7;
 for(const stage of ['lead','supplier_intelligence','commercial_intelligence','supplier_engagement']){
  h.state.usageSelected=call.id;h.state.usageOffset=24;
  await h.handleUsageClick(h.control({usageAgent:stage}));
  assert.equal(h.document.activeElement.dataset.usageAgent,stage);assert.equal(h.state.usageSelected,null);assert.equal(h.state.usageOffset,0);
  assert.equal(h.state.usageFilters.agent,stage);assert.equal(h.state.usageFilters.category,'Equipment');
 }
 await h.handleUsageClick(h.control({usageAction:'all-agents'}));assert.equal(h.state.usageFilters.agent,undefined);assert.equal(h.state.usageFilters.days,7);assert.equal(h.state.usageFilters.category,'Equipment');assert.equal(h.document.activeElement.dataset.usageFilter,'agent');
});
test('Inspect is explicit, close returns focus and stays closed on refresh; missing refresh selection closes honestly',async()=>{
 const reads=[];let response=data;const h=navigation({modelUsage:async filters=>{reads.push(filters);return response;}});await h.openUsage();
 assert.equal(h.state.usageSelected,null);await h.handleUsageClick(h.control({usageCall:call.id}));assert.equal(h.state.usageSelected,call.id);assert.equal(h.document.activeElement.id,'usage-call-title');
 await h.handleUsageClick(h.control({usageAction:'refresh'}));assert.equal(reads.at(-1).call_id,call.id);assert.equal(h.state.usageSelected,call.id);
 await h.handleUsageClick(h.control({usageAction:'close-call'}));assert.equal(h.document.activeElement.dataset.usageCall,call.id);await h.handleUsageClick(h.control({usageAction:'refresh'}));assert.equal(reads.at(-1).call_id,undefined);assert.equal(h.state.usageSelected,null);
 await h.handleUsageClick(h.control({usageCall:call.id}));response={...data,calls:[],lineage:[],selected:null};await h.handleUsageClick(h.control({usageAction:'refresh'}));assert.equal(h.state.usageSelected,null);assert.match(h.state.usageNotice,/no longer available in this authorized view/);
});
test('closing during an inspection read rejects its late reply; stale Inspect and Export cannot act',async()=>{
 let release;const h=navigation();await h.openUsage();h.state.usageData={...data,lineage:[]};
 const next={...data,totals:{...data.totals,calls:2}};
 // API object is shared by the app; use a deferred read after initial opening.
 const api={modelUsage:async()=>data};const x=navigation(api);await x.openUsage();x.state.usageData={...data,lineage:[]};api.modelUsage=()=>new Promise(r=>release=r);
 const pending=x.handleUsageClick(x.control({usageCall:call.id}));assert.equal(x.state.usageLoading,true);
 await x.handleUsageClick(x.control({usageAction:'export'}));await x.handleUsageClick(x.control({usageCall:'other'}));assert.equal(x.state.usageSelected,call.id);
 await x.handleUsageClick(x.control({usageAction:'close-call'}));release(next);await pending;assert.equal(x.state.usageSelected,null);assert.equal(x.state.usageData.totals.calls,101);assert.equal(x.state.usageLoading,false);
});
test('pagination clears the old inspector and read errors retain honest unavailable controls',async()=>{
 const api={modelUsage:async()=>data};const h=navigation(api);await h.openUsage();h.state.usageSelected=call.id;
 await h.handleUsageClick(h.control({usageAction:'next'}));assert.equal(h.state.usageOffset,12);assert.equal(h.state.usageSelected,null);
 api.modelUsage=async()=>{throw Error('Offline');};await h.handleUsageClick(h.control({usageAction:'refresh'}));assert.equal(h.state.usageData,null);assert.equal(h.state.usageLoading,false);assert.match(h.nodes['secondary-workspace'].innerHTML,/Usage records are unavailable/);assert.equal(h.document.activeElement.dataset.usageAction,'refresh');
});

test('verified Brief completion explains the retained interruption history without a failed badge',()=>{
 const changed=structuredClone(data),saved={...call,status:'succeeded',error:null,input_units:120,output_units:45,usage_state:'reported',interrupted_at:'2026-10-27T12:00:00Z',application_recovery:'saved_preparation_and_verified_receipt'};
 changed.calls=[saved];changed.selected=saved;changed.lineage=[saved];changed.totals={...changed.totals,calls:1,failed:0,reported:1,unknown:0,partial:0};
 const html=renderUsageAnalyst({data:changed,selectedId:saved.id});
 assert.match(html,/Completion was verified from the saved preparation and its original usage receipt/);
 assert.match(html,/earlier interruption entry remains in history/);
 assert.doesNotMatch(html,/owning process ended before this work finished|<span class="failed">/);
 assert.match(html,/<span class="completed">Completed<\/span>/);
});


test('unsupported case cost totals remain unavailable while timing stays measured',async()=>{
  const {renderCaseMeasurements}=await import('../src/components/usage-analyst.js');
  const html=renderCaseMeasurements({scope:'All retained fictional records',accounting_status:'unsupported',
    timing:{model:{measured_seconds:1.25,unfinished:0}},settled_aed:null,held_aed:null,full_cost_aed:null,
    unmeasured_costs:['host'],needs_reconciliation:true,unlinked_model_costs:0,unlinked_source_costs:0,notice:'Original receipts remain retained.'});
  assert.match(html,/Accounting unavailable — review required/);
  assert.match(html,/1.25/);
  assert.doesNotMatch(html,/AED (?:null|undefined|NaN|Infinity)/);
});

test('unsupported native accounting labels retained subtotals explicitly',async()=>{
 const {renderCaseMeasurements}=await import('../src/components/usage-analyst.js');
 const html=renderCaseMeasurements({scope:'All retained case records',timing:{model:{measured_seconds:3,unfinished:0}},accounting_status:'unsupported',settled_aed:'0.1',held_aed:'0.5',full_cost_aed:null,needs_reconciliation:true,unmeasured_costs:['host'],notice:'One reservation per attempt.'});
 assert.match(html,/Accounting unavailable — review required/);assert.match(html,/retained subtotals/);
 assert.match(html,/AED 0\.5/);assert.doesNotMatch(html,/AED null|NaN|Infinity/);
});
