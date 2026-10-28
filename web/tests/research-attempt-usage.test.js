import test from 'node:test';
import assert from 'node:assert/strict';
import {renderResearch,renderResearchAttemptUsage} from '../src/agents/research.js';

const action=(changes={})=>({id:'research-action',case_id:'case-one',kind:'model',status:'failed',model_call_id:'model-one',request_key:'request-one',input:{task:'research_intake'},result:{model:{attempt_id:'model-one',input_units:'974',output_units:'32768'}},...changes});
const data=(actions=[action()],status='failed')=>({id:'case-one',description:'An authored research request',category:'General sourcing',jurisdiction:'Unconfirmed',status:'active',requirements:{requirements:[]},suppliers:[],activity:[],
  research:{status,reason:'The reply reached its output limit.',request_key:'request-one',actions,usage:{requests:1,model_units:38406,tool_credits:0,cost_aed:'0.000000',estimated:true},state:{goal:'An authored research request',conversation:[],limits:{max_requests:4,max_model_units:192000,max_tool_credits:8},remaining_seconds:400,initial_minutes:15,sources:[],candidates:[],findings:[]}}});

test('the exact failed attempt shows known input/output independently of an absent assistant turn and retained estimated action units',()=>{
  const record=data(),before=JSON.stringify(record),caption=renderResearchAttemptUsage(record),html=renderResearch(record,{model_configured:true});
  assert.match(caption,/Latest Research attempt/);assert.match(caption,/974 in · 32,768 out/);assert.doesNotMatch(caption,/38,406|reported usage|settled|free/);
  assert.match(html,/<\/article><p class="chat-caption" data-research-attempt="research-action">/);
  assert.equal((html.match(/Latest Research attempt/g)||[]).length,1);assert.equal((html.match(/id="research-prepare-form"/g)||[]).length,1);
  assert.equal(JSON.stringify(record),before);assert.equal(record.research.actions[0].status,'failed');assert.equal(record.research.actions[0].result.model.output_units,'32768');
});

test('latest means the last model action, not a positional message or a later local source read',()=>{
  const old=action({id:'older',result:{model:{attempt_id:'model-one',input_units:'1',output_units:'2'}}}),latest=action({id:'latest'});
  const caption=renderResearchAttemptUsage(data([old,latest,{kind:'read',status:'completed',case_id:'case-one'}]));
  assert.match(caption,/data-research-attempt="latest"/);assert.match(caption,/974 in · 32,768 out/);assert.doesNotMatch(caption,/1 in · 2 out/);
});

for(const change of [
  {case_id:'another-case'},{case_id:undefined},{model_call_id:null},{model_call_id:'model-onex'},
  {result:{model:{attempt_id:'other',input_units:999,output_units:888}}},{result:{}},{id:''},
])test(`an invalid latest identity never falls back to an older model caption (${JSON.stringify(change)})`,()=>{
  const older=action({id:'older'}),latest=action({id:'latest',...change});assert.equal(renderResearchAttemptUsage(data([older,latest])),'');
});

test('an absent current case identity cannot establish same-case attribution',()=>{
  const record=data([action({case_id:undefined})]);delete record.id;assert.equal(renderResearchAttemptUsage(record),'');
});

for(const status of ['queued','running'])test(`a ${status} Research run does not display historical terminal usage as its current attempt`,()=>{
  assert.equal(renderResearchAttemptUsage(data([action({id:'older'})],status)),'');
});

test('running model/source actions and a latest unbound action never reuse previous counts',()=>{
  for(const actions of [[action(),action({id:'running',status:'running',result:{}})],[action(),{kind:'read',status:'running'}],[action(),action({id:'newer',model_call_id:null,result:{}})]])assert.equal(renderResearchAttemptUsage(data(actions)),'');
});

test('unknown and partial observed components stay distinct from zero',()=>{
  for(const [model,expected] of [[{},'Usage not reported'],[{input_units:null,output_units:'7'},'Input not reported · 7 out'],[{input_units:'3',output_units:null},'3 in · Output not reported'],[{input_units:'0',output_units:0},'0 in · 0 out']]){
    const caption=renderResearchAttemptUsage(data([action({result:{model:{attempt_id:'model-one',...model}}})]));assert.ok(caption.includes(expected));
  }
});

test('only strict native not_sent proof permits No provider request',()=>{
  for(const not_sent of [true,false,'true',undefined]){
    const caption=renderResearchAttemptUsage(data([action({result:{model:{attempt_id:'model-one',not_sent}}})]));
    assert.ok(caption.includes(not_sent===true?'No provider request':'Usage not reported'));
    if(not_sent!==true)assert.doesNotMatch(caption,/No provider request/);
  }
});

test('exact decimal-string tokens stay exact and malformed numeric values are unavailable',()=>{
  const large=renderResearchAttemptUsage(data([action({result:{model:{attempt_id:'model-one',input_units:'9007199254740993',output_units:1}}})]));assert.match(large,/9,007,199,254,740,993 in · 1 out/);
  for(const value of [-1,1.5,Number.MAX_SAFE_INTEGER+1,'1e3','01',false,'<script>bad</script>']){
    const caption=renderResearchAttemptUsage(data([action({result:{model:{attempt_id:'model-one',input_units:value,output_units:5}}})]));assert.match(caption,/Input unavailable · 5 out/);assert.doesNotMatch(caption,/<script>/);
  }
});

test('caption identifiers are escaped and raw provider metadata is not displayed',()=>{
  const caption=renderResearchAttemptUsage(data([action({id:'action-"<&',result:{model:{attempt_id:'model-one',input_units:1,output_units:2,provider_request_id:'<script>secret-header</script>'}}})]));
  assert.match(caption,/data-research-attempt="action-&quot;&lt;&amp;"/);assert.doesNotMatch(caption,/<script>|secret-header|<dialog|<details|<summary/);
});

test('missing or withheld action attribution produces no invented caption',()=>{
  assert.equal(renderResearchAttemptUsage({...data(),research:undefined}),'');assert.equal(renderResearchAttemptUsage(data([])),'');
  assert.equal(renderResearchAttemptUsage(data([action({result:{retrieval_withheld:true}})])),'');
});
