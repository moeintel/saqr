import test from 'node:test';
import assert from 'node:assert/strict';
import {renderSourcingDesk} from '../src/cases/desk.js';
import {renderAgentConversation,renderAgentHeader,AGENTS} from '../src/agents/workspace.js';
import {PERSONAS,personaFor,personaDialog} from '../src/agents/personas.js';
const data={id:'case',description:'Two photographers for five hours',jurisdiction:'Unconfirmed',status:'active',requirements:{requirements:[]},suppliers:[],evidence:[],documents:[]};
test('each agent opens a focused natural-language workspace without the Command map',()=>{
 for(const agent of AGENTS){const html=renderSourcingDesk([],{agent:agent.stage});assert.match(html,/agent-start-message/);assert.match(html,/Task details · optional/);assert.doesNotMatch(html,/command-map-canvas/);assert.match(html,/Change persona/);}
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
