import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import {conversationFailure} from '../src/agents/conversation.js';
import {renderAdvisorySource,renderAgentConversation} from '../src/agents/workspace.js';

const permissionError='No current permission names this case data, task and receiving model service';
const data={id:'case-one',description:'Original request',status:'active',suppliers:[],evidence:[{id:'evidence-one'}],documents:[{id:'document-one'}],
  ai_assistance:{can_send:true},goal_first:{original_goal:'We need <chairs> & delivery.',statements:[{id:'statement-one',body:'Please include <assembly> & installation.'}]}};
const turn={id:'turn-one',agent:'qualification',message:'Which evidence is missing?',reply:'Here is the retained context.',source_ids:[],status:'succeeded',created_at:'2026-10-28T00:00:00Z',model:{input_units:1200,output_units:300}};

test('a permission failure after provider completion preserves reported usage without claiming it was unsent',()=>{
  const failed={...turn,status:'failed',error:permissionError};
  const before=JSON.stringify(failed),html=renderAgentConversation({...data,agent_conversations:[failed]},'qualification');
  assert.match(html,/permission did not permit publication/);assert.match(html,/1,200 in · 300 out/);assert.match(html,/no retry was started/);
  assert.doesNotMatch(html,/no request was sent|No provider request|The request was not sent/);assert.equal(JSON.stringify(failed),before);
});

test('only exact native not_sent true permits an unsent claim',()=>{
  assert.match(conversationFailure({error:permissionError,model:{not_sent:true}}),/no request was sent/);
  for(const model of [{},{not_sent:false},{not_sent:'true'}]){
    const html=renderAgentConversation({...data,agent_conversations:[{...turn,status:'failed',error:permissionError,model}]},'qualification');
    assert.match(html,/permission did not permit publication/);assert.match(html,/Usage not reported/);assert.doesNotMatch(html,/no request was sent|No provider request/);
  }
});

test('price and generic failure wording also require native unsent proof',()=>{
  const price='SAQR_MODEL_INPUT_AED_PER_MILLION is missing';
  assert.match(conversationFailure({error:price,model:{not_sent:true}}),/no request was sent/);
  assert.doesNotMatch(conversationFailure({error:price,model:{}}),/no request was sent/);
  assert.match(conversationFailure({error:'Unknown',model:{not_sent:true}}),/The request was not sent/);
  assert.doesNotMatch(conversationFailure({error:'Unknown',model:{not_sent:'true'}}),/The request was not sent/);
});

test('exact original-goal and statement citations retain their own source kind rather than becoming document requests',()=>{
  const html=renderAgentConversation({...data,agent_conversations:[{...turn,source_ids:['case-one','statement-one','evidence-one','document-one']}]},'qualification');
  assert.match(html,/data-advisory-source="case-one"/);assert.match(html,/data-advisory-source="statement-one"/);
  assert.match(html,/data-evidence="evidence-one"/);assert.match(html,/data-document="document-one"/);
  assert.doesNotMatch(html,/data-document="(?:case-one|statement-one)"/);
});

test('retained buyer source passages are escaped and explicitly distinguish buyer context from supplier facts',()=>{
  const goal=renderAdvisorySource(data,'case-one'),statement=renderAdvisorySource(data,'statement-one');
  assert.match(goal,/Your original request/);assert.match(goal,/We need &lt;chairs&gt; &amp; delivery\./);
  assert.match(statement,/Your saved message/);assert.match(statement,/include &lt;assembly&gt; &amp; installation/);
  for(const html of [goal,statement]){assert.doesNotMatch(html,/<chairs>|<assembly>|<script|<dialog|<details/);assert.match(html,/does not establish supplier capability, commercial terms or permission to act/);}
});

test('unknown, removed, cross-case and non-goal source IDs are unavailable without guessed references',()=>{
  for(const [view,id] of [[data,'unknown'],[{...data,goal_first:{...data.goal_first,statements:[]}},'statement-one'],[{...data,id:'different-case',goal_first:{original_goal:'Other case',statements:[]}},'case-one'],[{...data,goal_first:null},'case-one'],[null,'case-one']])assert.equal(renderAdvisorySource(view,id),null);
  const html=renderAgentConversation({...data,agent_conversations:[{...turn,source_ids:['unknown'],is_stale:true}]},'qualification');
  assert.match(html,/Source 1 · unavailable in the current view/);assert.match(html,/Earlier context/);assert.doesNotMatch(html,/data-document="unknown"|data-advisory-source="unknown"/);
});

test('advisory source clicks use the existing inline inspector and perform no API request',async()=>{
  const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8');
  const handler=app.match(/^  if\s*\(button\.dataset\.advisorySource\)\s*\{[\s\S]*?^  \}/m)?.[0];
  assert.ok(handler,'Expected the saved advisory source click handler');
  const opened=[],notices=[],state={current:data},context={state,renderAdvisorySource,openSource:(html,button)=>opened.push({html,button}),toast:text=>notices.push(text),api:new Proxy({},{get(){throw Error('Source review cannot dispatch an API action');}})};
  vm.runInNewContext('async function click(button){'+handler+'}this.click=click;',context);
  for(const id of ['case-one','statement-one'])await context.click({dataset:{advisorySource:id}});
  assert.equal(opened.length,2);assert.match(opened[0].html,/Your original request/);assert.match(opened[1].html,/Your saved message/);
  state.current={...data,goal_first:{...data.goal_first,statements:[]}};await context.click({dataset:{advisorySource:'statement-one'}});
  state.current=null;await context.click({dataset:{advisorySource:'case-one'}});
  assert.equal(opened.length,2);assert.equal(notices.length,2);assert.ok(notices.every(text=>/unavailable in the current case view/.test(text)));
});
