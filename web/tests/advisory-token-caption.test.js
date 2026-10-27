import test from 'node:test';
import assert from 'node:assert/strict';
import {renderAgentConversation} from '../src/agents/workspace.js';

const data={id:'case-one',description:'A sourcing request',status:'active',suppliers:[],evidence:[],documents:[],ai_assistance:{can_send:true}};
const render=model=>renderAgentConversation({...data,agent_conversations:[{id:'turn',agent:'qualification',message:'What still needs evidence?',status:'failed',error:'The reply cited an unavailable source.',model,created_at:'2026-10-28T00:00:00Z'}]},'qualification');

test('failed advisory captions show the exact decimal-string counts served by the native DTO',()=>{
  const model={input_units:'1965',output_units:'976'},before=JSON.stringify(model),html=render(model);
  assert.match(html,/1,965 in · 976 out/);assert.doesNotMatch(html,/Usage not reported|No provider request/);assert.equal(JSON.stringify(model),before);
});

test('counts beyond the safe-number range retain every decimal digit',()=>{
  const html=render({input_units:'9007199254740993',output_units:'18446744073709551621'});
  assert.match(html,/9,007,199,254,740,993 in · 18,446,744,073,709,551,621 out/);
  assert.doesNotMatch(html,/9,007,199,254,740,992|18,446,744,073,709,550,000/);
});

test('partial reports retain known counts without inventing the missing component',()=>{
  const inputOnly=render({input_units:'1965',output_units:null}),outputOnly=render({input_units:null,output_units:'976'});
  assert.match(inputOnly,/1,965 in · Output not reported/);assert.doesNotMatch(inputOnly,/0 out|Usage not reported/);
  assert.match(outputOnly,/Input not reported · 976 out/);assert.doesNotMatch(outputOnly,/0 in|Usage not reported/);
});

test('reported zero and wholly unknown reports remain distinct, with safe legacy numeric fixtures supported',()=>{
  assert.match(render({input_units:'0',output_units:'0'}),/0 in · 0 out/);
  assert.match(render({input_units:1965,output_units:976}),/1,965 in · 976 out/);
  for(const model of [{},{input_units:null,output_units:null},undefined]){
    const html=render(model);assert.match(html,/Usage not reported/);assert.doesNotMatch(html,/0 in|0 out/);
  }
});

test('malformed or unsafe components are unavailable without crashing or hiding an exact known component',()=>{
  for(const value of [Number.MAX_SAFE_INTEGER+1,-1,1.5,'1e3','01','-1','<script>']){
    const html=render({input_units:value,output_units:'976'});assert.match(html,/Input unavailable · 976 out/);assert.doesNotMatch(html,/<script>|NaN|Infinity|0 in/);
  }
  assert.match(render({input_units:'1965',output_units:'invalid'}),/1,965 in · Output unavailable/);
});

test('only native unsent proof replaces the count caption with No provider request',()=>{
  assert.match(render({not_sent:true}),/No provider request/);
  const html=render({not_sent:'true',input_units:'1965',output_units:'976'});assert.match(html,/1,965 in · 976 out/);assert.doesNotMatch(html,/No provider request/);
});
