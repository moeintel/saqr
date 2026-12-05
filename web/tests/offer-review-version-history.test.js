import test from 'node:test';
import assert from 'node:assert/strict';
import {renderAgentWorkspace,reviewedOffer} from '../src/agents/workspace.js';

test('an obsolete proposed review retains its original sources and disables recording',()=>{
 const question='Please confirm the original quoted scope?';
 const offer={supplier_name:'Authored original supplier',currency:null,lines:[],conditions:[],observations:[{dimension:'terms',question,source:{page:1,excerpt:'Exact original historical passage'}}]};
 const assessment={currency:null,known_subtotal:'0.00',subtotal_complete:false,before_tax:null,conditional_total:null,commercial_action:'HOLD',lines:[],charges:[],questions:[question],benchmarks:[],benchmark_status:'No verified comparable benchmark available'};
 const analysis={id:'old-review',agent:'comparison',status:'proposed',is_stale:true,created_at:'today',model:{provider:'development_replay',prompt_version:'commercial-review-v4-exact-source-questions'},body:{offer,assessment}};
 const data={id:'case',title:'Authored software check',description:'Offer review',category:'test',jurisdiction:'UAE',status:'active',active_requirement_version:1,requirements:{requirements:[]},requirement_versions:[],suppliers:[],documents:[],evidence:[],quotations:[],questions:[],activity:[],generation_drafts:[],agent_analyses:[analysis]};
 const before=structuredClone(analysis);const html=renderAgentWorkspace(data,'comparison');
 assert.match(html,/Historical proposal/);
 assert.match(html,/data-analysis-source="old-review" data-source-page="1" data-source-excerpt="Exact original historical passage"/);
 assert.match(html,/<button class="button button-primary" type="submit" disabled>Record reviewed quotation<\/button>/);
 const form={querySelectorAll:()=>[],querySelector:()=>null};
 assert.deepEqual(reviewedOffer(form,analysis).observations,offer.observations);
 assert.deepEqual(analysis,before);
});
