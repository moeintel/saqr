import test from 'node:test';
import assert from 'node:assert/strict';
import {recordedJourney,renderCaseJourney} from '../src/components/workflow-view.js';

const emptyCase=()=>({id:'authored-case',requirements:{requirements:[]},suppliers:[],messages:[],quotations:[],questions:[],drafts:[]});

for(const surface of ['rfq','clarification']){
 for(const status of ['proposed','applied']){
  test(`${status} ${surface} is recorded Engage work without completed communication`,()=>{
   const item={...emptyCase(),drafts:[{id:'draft',surface,status}]};
   assert.equal(recordedJourney(item).recorded[3],true);
   assert.equal(recordedJourney(item).completed[3],false);
   const html=renderCaseJourney(item);
   assert.match(html,/Engage: Case records available/);
   assert.doesNotMatch(html,/Engage: Communication recorded/);
  });
 }
}

test('discarded and other-role drafts do not create current Engage work',()=>{
 for(const draft of [{surface:'rfq',status:'discarded'},{surface:'decision',status:'proposed'},{surface:'assessment',status:'applied'}]){
  const item={...emptyCase(),drafts:[draft]};
  assert.equal(recordedJourney(item).recorded[3],false);
  assert.match(renderCaseJourney(item),/Engage: No records yet/);
 }
});

test('a stale saved supplier draft remains a record without proving communication',()=>{
 const item={...emptyCase(),drafts:[{surface:'rfq',status:'proposed',is_stale:true}]};
 assert.equal(recordedJourney(item).recorded[3],true);
 assert.equal(recordedJourney(item).completed[3],false);
});
