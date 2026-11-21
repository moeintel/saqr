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
