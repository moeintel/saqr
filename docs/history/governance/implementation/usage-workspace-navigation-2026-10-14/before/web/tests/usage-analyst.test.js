import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {renderUsageAnalyst,usageSummaryCsv} from '../src/components/usage-analyst.js';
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
 assert.match(html,/Usage <em>Analyst<\/em>/);assert.match(html,/ua-metrics/);assert.doesNotMatch(html,/Administration unavailable/);
 for(const file of ['src/index.html','src/ai-project/index.html']) {
   const source=readFileSync(new URL('../'+file,import.meta.url),'utf8');
   assert.match(source,/title="Settings"[\s\S]*?title="Usage Analyst"/);
 }
});
test('summary export contains totals and coverage only, preserving unknown usage',()=>{
 const csv=usageSummaryCsv(data);assert.match(csv,/"Calls","101"/);assert.match(csv,/Unknown calls/);
 assert.doesNotMatch(csv,/case_saved|model_saved|Recorded case|offline/);
 assert.match(csv,/"Reported output tokens","Not reported"/);
});
