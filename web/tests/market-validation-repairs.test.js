import test from 'node:test';
import assert from 'node:assert/strict';
import {renderResearch} from '../src/agents/research.js';
const state={goal:'Confirmed old need',location:'Dubai',mode:'suppliers',category_group:'Marketing & Media',specific_purchase:'Event photography',source_mode:'saved',limits:{max_requests:16},remaining_seconds:100,initial_minutes:5,coverage:[],gaps:[],sources:[],candidates:[],conversation:[],intake_proposal:{goal:'Proposed corporate conference coverage',location:'Abu Dhabi',mode:'suppliers',category_group:'Events & Hospitality',specific_purchase:'Conference coverage',source_mode:'private'}};
const data={id:'fixture-case',title:'Fixture',description:'Original need',jurisdiction:'Dubai',status:'research',suppliers:[],evidence:[],requirements:{requirements:[]},research:{status:'prepared',request_key:'fixture',usage:{requests:1},actions:[],state}};
const health={model_configured:true,research_categories:['Marketing & Media','Events & Hospitality']};
test('review form shows proposed scope without overwriting the confirmed execution state',()=>{
 const before=JSON.stringify(data),html=renderResearch(data,health);
 assert.match(html,/Proposed corporate conference coverage/);
 assert.match(html,/name="location"[^>]*value="Abu Dhabi"/);
 assert.match(html,/<option selected>Events &amp; Hospitality<\/option>/);
 assert.match(html,/value="private" selected/);
 assert.match(html,/value="Conference coverage"/);
 assert.equal(JSON.stringify(data),before);
});
test('a changed draft permits another clarification while earlier findings remain handoff-blocked',()=>{
 const html=renderResearch({...data,research:{...data.research,state:{...state,draft_changed:true,candidates:[{name:'Earlier lead',source_id:'old',summary:'Old result',source_type:'page'}]}}},health);
 assert.match(html,/id="research-prepare-form"/);
 assert.doesNotMatch(html,/data-action="research-handoff"/);
 assert.match(html,/Select Earlier lead" disabled/);
 const stopped=renderResearch({...data,status:'stopped'},health);
 assert.doesNotMatch(stopped,/id="research-prepare-form"/);
});
