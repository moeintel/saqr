import test from 'node:test';
import assert from 'node:assert/strict';
import {renderSettingsCenter,renderSettingsDialog} from '../src/settings-center.js';
import {configurationPayload} from '../src/settings-definition.js';
import {renderResearchOrder} from '../src/agents/research-methods.js';
const admin={permissions:['retrieval:operate'],configurations:[],integrations:{},retrieval:{mode:'bm25',manifest_id:'reviewed-local',can_build:true,jobs:[{id:'job',status:'partial',input:{pool:'internal_directory'},state:{published_sources:1},usage:{encoded_windows:2},reason:'<script>unsafe</script>'}]}};
test('existing Connected services exposes finite builds only to eligible operators and escapes failures',()=>{
 const page=renderSettingsCenter({section:'integrations',roles:['operator'],administration:admin});
 assert.match(page,/data-settings-action="retrieval-build"/);assert.match(page,/Quality evidence/);assert.match(page,/Not independently proven/);assert.ok(!page.includes('<script>unsafe'));
 const hidden=structuredClone(admin);hidden.retrieval.can_build=false;
 assert.ok(!renderSettingsCenter({section:'integrations',roles:['operator'],administration:hidden}).includes('data-settings-action="retrieval-build"'));
 const dialog=renderSettingsDialog('retrieval-build',{administration:admin});assert.match(dialog,/name="max_windows"/);assert.match(dialog,/name="seconds"/);assert.ok(!dialog.includes('name="actor"'));assert.match(dialog,/does not collect websites/);
});
test('explicit real-data activation is visible without inventing independent quality proof',()=>{
 const active=structuredClone(admin);Object.assign(active.retrieval,{mode:'hybrid',recorded_data_active:true,notice:'Activated by explicit buyer approval',reranking:{mode:'experiment',recorded_data_active:true,manifest_id:'tinybert'}});
 const page=renderSettingsCenter({section:'integrations',roles:['operator'],administration:active});
 assert.match(page,/BM25 \+ vector search/);assert.match(page,/Active on permitted records/);assert.match(page,/Not independently proven/);
 assert.doesNotMatch(page,/Live operations<\/[^>]+>Disabled/);
});
test('configuration draft retains BM25 unless an explicit retrieval edit is supplied',()=>{
 const base={retrieval:{mode:'bm25'},operating_scope:{},retention:{}};const fields={category:'Marketing & Media',jurisdiction:'Dubai',session_minutes:'60',case_days:'365',access_audit_days:'365',research_days:'730'};
 assert.equal(configurationPayload(fields,base).config.retrieval.mode,'bm25');
 assert.equal(configurationPayload({...fields,retrieval:'{"mode":"hybrid_shadow"}'},base).config.retrieval.mode,'hybrid_shadow');assert.equal(base.retrieval.mode,'bm25');
});
test('research receipt shows actual method and escaped fallback without inventing successful hybrid',()=>{
 const html=renderResearchOrder({research:{status:'no_candidates',state:{order:{stage:'assess_coverage',retrieval_action_id:'a',receipt_current:true}},actions:[{id:'a',result:{retrieval:{known_suppliers:0,pools:{public_index:{status:'zero',records_returned:0,known_suppliers:0,reason:'',retrieval:{actual_method:'bm25',fallback_reason:'<incomplete cache>'}}}}}}]}});
 assert.match(html,/Search method: bm25/);assert.match(html,/&lt;incomplete cache&gt;/);assert.ok(!html.includes('Search method: hybrid'));
});
