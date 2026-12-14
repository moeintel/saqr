import test from 'node:test';
import assert from 'node:assert/strict';
import {discoveryScope,prepareSavedDiscovery} from '../src/agents/research-discovery.js';

const original='I have upcoming events and we need urgent branded cupcakes, pens, and shirts.';
const pilot={case_online_sources:[{permission:'permitted',fixture:false,area:'Abu Dhabi',purchase:'cupcakes'}]};

test('supplier pilot coverage cannot invent buyer area or discard other requested products',()=>{
  assert.deepEqual(discoveryScope(pilot,original,''),{area:'UAE',purchase:''});
  assert.deepEqual(discoveryScope(pilot,original,'Dubai'),{area:'Dubai',purchase:''});
});
test('saved discovery records only a broad area when delivery is unspecified',async()=>{
  const sent=[],api={replyToResearchChat:async(id,body)=>{sent.push({id,...body});return {area:'UAE'};}};
  await prepareSavedDiscovery(api,'case',{basis:'native',original,goal:original});
  assert.deepEqual(sent,[{id:'case',message:'Saqr discovery scope: check suppliers in UAE. The delivery city is still undecided.'}]);
});
test('an existing buyer area never causes pilot normalization or another reply',async()=>{
  const chat={basis:'native',original,goal:original,area:'Dubai'};
  const result=await prepareSavedDiscovery({replyToResearchChat:()=>assert.fail('Unexpected scope rewrite')},'case',chat);
  assert.equal(result,chat);
});

test('open service or spelling questions prevent both the broad scope reply and premature start',async()=>{
  const {startSavedResearch}=await import('../src/agents/research-discovery.js');
  const {renderResearchApproval,renderResearchSuggestions}=await import('../src/agents/research-chat.js');
  const api={replyToResearchChat:()=>assert.fail('synthetic answer'), approveResearchChat:()=>assert.fail('early start')};
  for(const pending_details of [{area:true},{hours:true},{spelling:['interpreters']}]) {
    const chat={basis:'bound',original,area:pending_details.area?'':'Dubai',pending_details,index_only:true,blockers:[],can_check_saved:true};
    assert.equal(await prepareSavedDiscovery(api,'case',chat),chat);
    assert.equal(await startSavedResearch(api,'case',chat),false);
    assert.equal(renderResearchApproval(chat,{},false),'');
    const actions=renderResearchSuggestions(chat,false);
    assert.match(actions,/name="suggestion"/);
    if(pending_details.spelling){
      assert.match(actions,/value="Use interpreters"/);
      assert.match(actions,/Keep my spelling/);
    }
    assert.equal(renderResearchSuggestions(chat,true),'');
  }
});
