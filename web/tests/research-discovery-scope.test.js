import test from 'node:test';
import assert from 'node:assert/strict';
import {runSupplierDiscovery,startSavedResearch} from '../src/agents/research-discovery.js';

test('ordinary goods wait for a buyer area without a synthetic reply, search or pilot default',async()=>{
  for (const goal of ['I need branded cupcakes','We need shirts and lanyards','I want oak shelves']) {
    const row={id:'case',research_chat:{basis:'native',original:goal,area:'',public_scope:{area:'Dubai'}}};
    const calls=[];
    const api={createSourcing:async req=>{calls.push(req.goal);return row},getCase:async()=>row,
      replyToResearchChat:()=>assert.fail('Synthetic buyer reply'),approveResearchChat:()=>assert.fail('Premature start')};
    assert.equal(await runSupplierDiscovery(api,goal,'request',()=>{}),row);
    assert.deepEqual(calls,[goal]);
  }
});

test('explicit local and broad choices start one saved check under the current basis',async()=>{
  for (const area of ['Dubai','UAE','Al Ain']) {
    const calls=[];
    const api={approveResearchChat:async(id,args)=>calls.push({id,...args})};
    assert.equal(await startSavedResearch(api,'case',{area,basis:'current',can_check_saved:true}),true);
    assert.deepEqual(calls,[{id:'case',expected_basis:'current',terms_confirmed:false,saved_records_only:true}]);
  }
});

test('open service or spelling questions prevent both the broad scope reply and premature start',async()=>{
  const original='We need interpreters';
  const {renderResearchApproval,renderResearchSuggestions}=await import('../src/agents/research-chat.js');
  const api={replyToResearchChat:()=>assert.fail('synthetic answer'), approveResearchChat:()=>assert.fail('early start')};
  for(const pending_details of [{area:true},{hours:true},{spelling:['interpreters']}]) {
    const chat={basis:'bound',original,area:pending_details.area?'':'Dubai',pending_details,index_only:true,blockers:[],can_check_saved:true};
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
