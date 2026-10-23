import test from 'node:test';
import assert from 'node:assert/strict';
import {renderResearchOrder} from '../src/agents/research-methods.js';
import {renderSettingsCenter} from '../src/settings-center.js';
import {configurationPayload} from '../src/settings-definition.js';

test('research distinguishes the base method from applied or failed reranking and escapes failures',()=>{
 const receipt={known_suppliers:1,pools:{public_index:{status:'results',records_returned:1,known_suppliers:1,retrieval:{actual_method:'bm25',reranking:{actual_stage:'fallback',reason:'<private failure>'}}}}};
 const view={research:{state:{order:{receipt_current:true,retrieval_action_id:'a'}},actions:[{id:'a',result:{retrieval:receipt}}]}};
 const html=renderResearchOrder(view);assert.match(html,/Search method: bm25/);assert.match(html,/Reranking: fallback/);assert.match(html,/&lt;private failure&gt;/);assert.ok(!html.includes('<private failure>'));
});
test('Connected services shows reviewed reranker status without a download or promotion action',()=>{
 const page=renderSettingsCenter({section:'integrations',roles:['operator'],administration:{permissions:[],configurations:[],integrations:{},retrieval:{mode:'bm25',reranking:{mode:'off',manifest_id:'reviewed-only'},jobs:[]}}});
 assert.match(page,/Reranking/);assert.match(page,/reviewed-only/);assert.match(page,/Not independently proven/);assert.ok(!page.includes('reranking-promote'));
});
test('configuration preserves reranking off unless explicitly edited',()=>{
 const base={retrieval:{mode:'bm25',reranking:{mode:'off'}},retention:{}};const fields={category:'Marketing & Media',jurisdiction:'Dubai',session_minutes:60,case_days:365,access_audit_days:365,research_days:730};
 assert.equal(configurationPayload(fields,base).config.retrieval.reranking.mode,'off');assert.equal(base.retrieval.mode,'bm25');
});
