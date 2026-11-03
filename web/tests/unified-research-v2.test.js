import test from 'node:test';
import assert from 'node:assert/strict';
import {renderResearchReport} from '../src/agents/research-report.js';
import {readFileSync} from 'node:fs';
const report={status:'Partial',request:{goal:'Event photography',area:'Dubai',target:5,source_mode:'private',brief_version:1,as_of:null,allowance:{limits:{max_requests:16},http_attempts:0},unknowns:[]},suppliers:[{reference:'0042',name:'<script>private</script>',origin:'private',reason:'Saved name clue',service_evidence:'Exact saved words',area:'Unknown',status:'Possible lead — needs review',gaps:['Confirm current service'],ranking:'Not qualification',source_id:'s'}],requirements:[{requirement:'Dubai coverage',status:'unknown',reason:'Not recorded',sources:[],owner:'supplier'}],coverage:{checkpoint:{pools:{internal_directory:{status:'results',records_returned:1,actual_method:'hybrid'},public_index:{status:'disabled',records_returned:0}}},activities:[],limitations:['Office city is not service coverage.']},recommendation:{next_step:'Review the unknowns',reason:'No current service-area evidence',handover_available:false}};
test('report shows the current reviewed allowance without claiming the initial deadline still applies',()=>{
 const current={...report,request:{...report.request,allowance:{...report.request.allowance,limits:{max_requests:24}}}};
 const html=renderResearchReport(current);
 assert.match(html,/24 research actions under the reviewed deadline/);
 assert.match(html,/Earlier usage stays counted/);
 assert.doesNotMatch(html,/16 research actions|within the original deadline/);
});
test('report keeps five sections, original supplier reference, unknown coverage and blocked handover',()=>{
 const html=renderResearchReport(report);
 for(const section of ['1. Request understood','2. Supplier comparison','3. Requirement coverage','4. Evidence and search coverage','5. Recommendation and handover'])assert.ok(html.includes(section));
 assert.match(html,/0042/);assert.match(html,/Unknown/);assert.match(html,/Handover is blocked/);assert.match(html,/No supplier messages or purchases/);
 assert.ok(!html.includes('<script>private</script>'));assert.match(html,/&lt;script&gt;private/);
});
test('public-disabled does not become searched-zero and empty suppliers never claim market absence',()=>{
 const html=renderResearchReport({...report,suppliers:[]});assert.match(html,/disabled/);assert.match(html,/does not mean no suppliers exist/);
});
test('one-start form and native payload expose the confirmed source mode and five-option proposal',()=>{
 const view=readFileSync(new URL('../src/agents/research.js',import.meta.url),'utf8');
 const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
 assert.match(view,/name="source_mode"/);assert.match(view,/state\?\.target_supplier_count\?\?\(data.goal_first\?'':5\)/);
 assert.match(view,/Private records stay local/);assert.match(app,/source_mode:data\.get\('source_mode'\)/);
});

test('directory rows show unknown company websites and keep shared evidence separate',()=>{
 const row={...report.suppliers[0],name:'Amber Studio',source_family:'directory',website:'',status:'Directory lead — needs company confirmation',evidence_sources:[{source_id:'one'},{source_id:'two'}]};
 const html=renderResearchReport({...report,suppliers:[row,{...row,name:'Bright Studio'}]});
 assert.match(html,/Amber Studio/);assert.match(html,/Bright Studio/);
 assert.equal((html.match(/Company website: Unknown/g)||[]).length,2);
 assert.match(html,/Evidence source 1/);assert.match(html,/Evidence source 2/);
 assert.doesNotMatch(html,/Company website ↗/);
});
test('an established company website is distinct from source buttons and safely escaped',()=>{
 const html=renderResearchReport({...report,suppliers:[{...report.suppliers[0],website:'https://studio.example/?a=1&b=2',evidence_sources:[{source_id:'evidence-only'}]}]});
 assert.match(html,/Company website ↗/);assert.match(html,/a=1&amp;b=2/);assert.match(html,/data-research-source="evidence-only"/);
});
test('one evidence correction remains visible without implying readiness or exposing raw markup',()=>{
 for(const [status,label] of Object.entries({pending:'One correction queued',dispatched:'Checking corrected answer',corrected:'Correction checked',blocked:'Review needed'})){
  const html=renderResearchReport({...report,evidence_correction:{status,message:'Saved leads <script>remain</script> partial.'}});
  assert.match(html,/role="status"/);assert.ok(html.includes(label));
  assert.match(html,/&lt;script&gt;remain/);assert.doesNotMatch(html,/<script>remain/);
  assert.match(html,/Handover is blocked/);assert.equal((html.match(/<h3>/g)||[]).length,5);
 }
 const html=renderResearchReport({...report,evidence_correction:{status:'<img src=x>',message:'Review the evidence.'}});
 assert.match(html,/Review needed/);assert.doesNotMatch(html,/<img src=x>/);
});

test('saved-only allowance cannot display the historical crawl cap as live authority',()=>{
 for(const source_mode of ['saved','private','case']){
  const html=renderResearchReport({...report,request:{...report.request,source_mode,allowance:{limits:{max_requests:16},http_attempts:140,automatic_public:true},public_collection:{status:'bounded',attempts_remaining:140,bytes_remaining:67108864}}});
  assert.match(html,/Fresh public collection is disabled/);assert.doesNotMatch(html,/140|64 MiB|64.0 MiB/);
 }
});
test('public allowance uses effective native bounds and preserves unavailable states',()=>{
 const request={...report.request,source_mode:'all',allowance:{limits:{max_requests:16},http_attempts:140,automatic_public:true},public_collection:{status:'bounded',attempts_remaining:3,bytes_remaining:2097152,reason:'Original deadline and current admission apply.'}};
 let html=renderResearchReport({...report,request});assert.match(html,/at most 3 attempts \/ 2.0 MiB/);assert.doesNotMatch(html,/140/);
 html=renderResearchReport({...report,request:{...request,public_collection:{status:'unavailable',reason:'Current access changed <script>review</script>'}}});
 assert.match(html,/Current access changed &lt;script&gt;/);assert.doesNotMatch(html,/at most 3|<script>review/);
});
test('every prepared question is visible as an unsent draft with its exact requirement key',()=>{
 const questions=Array.from({length:7},(_,i)=>({question:`Confirm <delivery ${i}>?`,reason:'Buyer requirement',requirement_key:`req:r${i}`}));
 const html=renderResearchReport({...report,suppliers:[{...report.suppliers[0],questions}]});
 assert.match(html,/Questions to confirm \(7\) · drafts/);assert.match(html,/No messages sent/);assert.match(html,/req:r6/);
 assert.match(html,/&lt;delivery 0&gt;/);assert.doesNotMatch(html,/<delivery 0>/);
});
test('quotation and interpretation stay separate and unreviewed wording cannot look verified',()=>{
 const html=renderResearchReport({...report,findings:[{source_id:'one',quotation:'Only Example directory is quoted.',interpretation:'Example and Other directory both state <unsupported>.',interpretation_status:'unreviewed'}]});
 assert.match(html,/<blockquote>Only Example directory is quoted.<\/blockquote>/);
 assert.match(html,/Unreviewed model interpretation — not verified evidence/);assert.match(html,/data-research-source="one"/);
 assert.match(html,/&lt;unsupported&gt;/);assert.doesNotMatch(html,/Interpretation passed complete text-support review/);
});
test('a question pack bound blocks completion visibly without hiding the reason',()=>{
 const html=renderResearchReport({...report,question_pack:{status:'blocked',reason:'Narrow the request <keep all questions>.'}});
 assert.match(html,/role="alert"/);assert.match(html,/&lt;keep all questions&gt;/);assert.match(html,/Handover is blocked/);
});
