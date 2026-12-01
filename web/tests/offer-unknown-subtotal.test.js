import test from 'node:test';
import assert from 'node:assert/strict';
import {renderAgentWorkspace} from '../src/agents/workspace.js';

function render({complete=false,calculated=null}={}) {
 const offer={supplier_name:'Authored source',currency:null,lines:[],conditions:[]};
 const assessment={currency:null,known_subtotal:'0.00',subtotal_complete:complete,before_tax:null,conditional_total:null,commercial_action:'HOLD',lines:[{id:'one',description:'Unresolved cost',rate_basis:calculated===null?'unknown':'fixed',calculated_total:calculated,source:{page:1,excerpt:'Cost $100'}}],charges:[],questions:[],benchmarks:[],benchmark_status:'No verified comparable benchmark available'};
 const data={id:'case',title:'Authored software check',description:'Offer review',category:'test',jurisdiction:'UAE',status:'active',active_requirement_version:1,requirements:{requirements:[]},requirement_versions:[],suppliers:[],documents:[],evidence:[],quotations:[],questions:[],activity:[],generation_drafts:[],agent_analyses:[{id:'review',agent:'comparison',status:'proposed',created_at:'today',model:{provider:'deterministic_table_extraction'},body:{offer,assessment}}]};
 return renderAgentWorkspace(data,'comparison');
}

test('no calculable price is Unknown instead of an invented zero subtotal',()=>{
 const html=render();assert.match(html,/<dt>Known line subtotal<\/dt><dd>Unknown<\/dd>/);
 assert.doesNotMatch(html,/<dt>(?:Known line subtotal|Recalculated subtotal)<\/dt><dd>0\.00/);
});

test('a genuinely calculated zero remains visible even in a partial subtotal',()=>{
 assert.match(render({calculated:'0.00'}),/<dt>Known line subtotal<\/dt><dd>0\.00 currency unknown<\/dd>/);
 assert.match(render({complete:true,calculated:'0.00'}),/<dt>Recalculated subtotal<\/dt><dd>0\.00 currency unknown<\/dd>/);
});
