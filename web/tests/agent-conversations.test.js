import test from 'node:test';
import assert from 'node:assert/strict';
import {renderSourcingDesk} from '../src/cases/desk.js';
import {renderAgentConversation,renderAgentHeader,renderAgentPanel,AGENTS} from '../src/agents/workspace.js';
import {PERSONAS,personaFor,personaDialog} from '../src/agents/personas.js';
const data={id:'case',description:'Two photographers for five hours',jurisdiction:'Unconfirmed',status:'active',requirements:{requirements:[]},suppliers:[],evidence:[],documents:[]};
test('each agent expands a natural-language workspace inside Command with one roster',()=>{
 for(const agent of AGENTS){const html=renderSourcingDesk([],{agent:agent.stage});assert.match(html,/agent-start-message/);assert.match(html,/Task details · optional/);assert.match(html,/command-map-canvas/);assert.match(html,/command-agent-panel/);assert.match(html,/aria-controls="command-agent-panel" aria-expanded="true"/);assert.doesNotMatch(html,/agent-workspace-nav/);assert.equal((html.match(/<h1/g)||[]).length,1);assert.match(html,/Change persona/);}
 assert.match(renderSourcingDesk([]),/command-map-canvas/);
});
test('saved conversation escapes content, retains failed turns and identifies earlier context',()=>{
 const html=renderAgentConversation({...data,agent_conversations:[{agent:'brief',message:'<script>x</script>',reply:'A suggestion',source_ids:[],status:'succeeded',is_stale:true,model:{label:'Development replay'},created_at:'today'},{agent:'brief',message:'Retry',status:'failed',error:'No model'}]},'brief');
 assert.match(html,/&lt;script&gt;/);assert.match(html,/Earlier context/);assert.match(html,/Reply unavailable/);assert.match(html,/2 \/ 20/);assert.doesNotMatch(html,/<script>/);
 assert.match(renderAgentConversation({...data,status:'stopped'},'brief'),/disabled/);
});
test('personas remain optional and never replace a specialist role name',()=>{
 assert.equal(PERSONAS.length,20);assert.equal(personaFor('brief'),null);
 const values={agent_personas:{brief:'gen-2'}};
 assert.equal(personaFor('brief',values).name,'Aria');
 assert.match(renderAgentHeader(data,'brief',values),/av-gen-02.png/);
 assert.match(renderAgentHeader(data,'brief',values),/Sourcing Brief Agent/);
 assert.match(personaDialog(AGENTS[0],values),/data-persona-choice="gen-2"[^>]+aria-pressed="true"/);
});

test('inline agent panel reuses the saved case host without a second launcher',()=>{
 const html=renderSourcingDesk([],{agent:'research',agentCase:true});
 assert.match(html,/id="command-agent-content"><\/div>/);
 assert.doesNotMatch(html,/agent-direct-form/);
 assert.match(html,/Close agent workspace/);
 assert.match(renderAgentPanel([],'all'),/hidden/);
 const themed=renderAgentPanel([],'brief',{agent_personas:{brief:'gen-2'}});
 assert.match(themed,/av-gen-02.png/);
 assert.match(themed,/id="agent-start-heading" tabindex="-1"/);
});

test('opening a specialist retains unrelated recorded cases in the Command dashboard',()=>{
 const html=renderSourcingDesk([{...data,title:'Photography',category:'media',supplier_count:0}],{agent:'qualification'});
 assert.match(html,/Browse 1 recorded cases/);
 assert.match(html,/Photography/);
 assert.match(html,/command-map-canvas/);
});
