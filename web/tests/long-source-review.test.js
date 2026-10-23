import test from 'node:test';
import assert from 'node:assert/strict';
import {reviewProgress,renderResearchReport} from '../src/agents/research-report.js';
import {researchActionLabel} from '../src/agents/research.js';
import {readFileSync} from 'node:fs';
test('section progress is bounded, plain and distinct from final support',()=>{
 assert.match(reviewProgress({total_sections:2,completed_sections:1,total_items:34,completed_items:12}),/Source sections: 1 of 2 saved\. Final statements: 12 of 34 reviewed\./);
 assert.match(reviewProgress({total_sections:2,completed_sections:999}),/2 of 2/);
 assert.doesNotMatch(reviewProgress({total_sections:'<script>',completed_items:NaN}),/script|NaN/);
 assert.equal(reviewProgress(null),'');
 assert.match(reviewProgress({total_sections:2}),/does not establish support or qualification/);
 assert.match(reviewProgress({total_sections:2}),/tabindex="0" title=/);
});
test('action labels reflect exact native scan and joint stages',()=>{
 assert.equal(researchActionLabel({input:{task:'research_review',review_stage:'scan'}}),'Checking saved source sections');
 assert.equal(researchActionLabel({input:{task:'research_review',review_stage:'adjudicate'}}),'Checking combined evidence');
 assert.equal(researchActionLabel({input:{task:'research_review',review_stage:'direct'}}),'Checking final evidence');
});
test('report keeps a native capacity error visible and escapes its content',()=>{
 const report={status:'Partial',review:{status:'incomplete',reason:'Review paused: <remaining allowance>',total_sections:2,completed_sections:1,total_items:34,completed_items:0},request:{goal:'Photography',area:'Dubai',target:5,source_mode:'saved',brief_version:1,as_of:null,allowance:{limits:{max_requests:32},automatic_public:false},unknowns:[]},suppliers:[],requirements:[],coverage:{checkpoint:{pools:{}},activities:[],limitations:[]},recommendation:{next_step:'Review the saved result',reason:'Incomplete review',handover_available:false}};
 const html=renderResearchReport(report);
 assert.match(html,/Provisional report — review needed/);assert.match(html,/&lt;remaining allowance&gt;/);
 assert.match(html,/Source sections: 1 of 2 saved/);assert.match(html,/Handover is blocked/);
 assert.doesNotMatch(html,/<remaining allowance>|Text-support review complete/);
 assert.equal((html.match(/<h3>/g)||[]).length,5);
});
test('existing contextual Settings help explains bounded complete-source review',()=>{
 const source=readFileSync(new URL('../src/settings-center.js',import.meta.url),'utf8');
 assert.match(source,/Long sources use bounded sections and a combined check/);
 assert.match(source,/unfinished review keeps findings provisional/);
});
