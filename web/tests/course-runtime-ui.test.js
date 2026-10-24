import test from 'node:test';
import assert from 'node:assert/strict';
import {renderSourceSummary} from '../src/comparisons/table.js';
import {renderCaseMeasurements} from '../src/components/usage-analyst.js';

test('current summaries retain exact terms and escape source text',()=>{
 const html=renderSourceSummary({status:'complete',notice:'Current recorded facts',offers:[{supplier_name:'A',revision:2,label:'Interpretation',issues:['Validity expired'],source_evidence_id:'e1',fields:{delivery_charge:null,commercial:{conditions:[{kind:'exclusion',text:'No transport included',source:{page:2,excerpt:'Transport excluded.'}}]}},unknown_fields:['delivery_charge']}],open_questions:[],sources:[{id:'e1',source_label:'Original',evidence_status:'supplier_stated',page:2,passage:'<script>unsafe()</script>',observed_at:null,expired:true}]});
 assert.match(html,/No transport included/);assert.match(html,/Transport excluded/);assert.match(html,/Unknown/);
 assert.match(html,/data-evidence="e1"/);assert.doesNotMatch(html,/<script>/);
 assert.match(html,/&lt;script&gt;/);assert.match(html,/Validity expired/);
});

test('no partial summary is displayed as complete',()=>{
 assert.equal(renderSourceSummary(null),'');
 const html=renderSourceSummary({status:'too_large',notice:'Review original offers; complete display limit exceeded.'});
 assert.match(html,/complete display limit exceeded/);assert.doesNotMatch(html,/Current offers, conditions/);
});

test('case costs and absent timing remain explicit',()=>{
 const html=renderCaseMeasurements({scope:'All retained case records',timing:{source:{measured_seconds:null,unfinished:2}},settled_aed:'0.10',held_aed:'0.20',full_cost_aed:null,unmeasured_costs:['host','manual review'],needs_reconciliation:true,notice:'Intervals overlap and are not additive.'});
 assert.match(html,/Not measured/);assert.match(html,/Unknown/);assert.match(html,/AED 0\.20/);assert.match(html,/not additive/);
 assert.equal(renderCaseMeasurements(null),'');
});
