import test from 'node:test';
import assert from 'node:assert/strict';
import {renderAgentWorkspace} from '../src/agents/workspace.js';

function render(observations) {
 const offer={supplier_name:'Authored source',currency:null,lines:[],conditions:[],observations};
 const assessment={currency:null,known_subtotal:'0.00',subtotal_complete:false,before_tax:null,conditional_total:null,commercial_action:'HOLD',lines:[],charges:[],questions:observations.map(item=>item.question),benchmarks:[],benchmark_status:'No verified comparable benchmark available'};
 const data={id:'case',title:'Authored software check',description:'Offer review',category:'test',jurisdiction:'UAE',status:'active',active_requirement_version:1,requirements:{requirements:[]},requirement_versions:[],suppliers:[],documents:[],evidence:[],quotations:[],questions:[],activity:[],generation_drafts:[],agent_analyses:[{id:'review',agent:'comparison',status:'proposed',created_at:'today',model:{provider:'development_replay'},body:{offer,assessment}}]};
 return renderAgentWorkspace(data,'comparison');
}

test('commercial question shows its primary and every supporting native excerpt',()=>{
 const html=render([{dimension:'quantity',question:'Please confirm the Year 1 Council quantity?',source:{page:1,excerpt:'Product | 2 | GBP 20'},supporting_sources:[{page:2,excerpt:'Year 1 true-up'},{page:3,excerpt:'Authored Council & client'}]}]);
 assert.equal((html.match(/data-analysis-source="review"/g)||[]).length,3);
 assert.match(html,/data-source-page="1" data-source-excerpt="Product \| 2 \| GBP 20"/);
 assert.match(html,/data-source-page="2" data-source-excerpt="Year 1 true-up"/);
 assert.match(html,/data-source-page="3" data-source-excerpt="Authored Council &amp; client"/);
 assert.match(html,/HOLD/);
});

test('historical single-source question still renders its original reference',()=>{
 const html=render([{dimension:'terms',question:'Please confirm?',source:{page:4,excerpt:'Original historical clause'}}]);
 assert.equal((html.match(/data-analysis-source="review"/g)||[]).length,1);
 assert.match(html,/data-source-page="4" data-source-excerpt="Original historical clause"/);
});
