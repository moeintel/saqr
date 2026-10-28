import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';

const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8')
  .replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
const healthy=(extra={})=>({status:'ok',model_configured:true,model:'Configured fixture model',goal_first_entry:true,...extra});
const deferred=()=>{let resolve,reject;const promise=new Promise((yes,no)=>{resolve=yes;reject=no;});return {promise,resolve,reject};};

function harness({health=async()=>healthy(),getCase=async id=>({id})}={}){
  const caption={textContent:'Model configured: Earlier fixture'},nodes={
    'runtime-status':caption,'desk-workspace':{querySelectorAll:()=>[]},'agent-badge-popout':{open:false},
  };
  const calls={health:0,cases:0,lists:0,renders:0};
  const context=vm.createContext({
    document:{hidden:false,activeElement:null,documentElement:{dataset:{}},getElementById:id=>nodes[id]},
    window:{scrollTo(){}},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],
    goalProjectionSignature:JSON.stringify,goalResearchSignature:JSON.stringify,
    api:{health:async()=>{calls.health++;return health();},getCase:async id=>{calls.cases++;return getCase(id);}},calls,
  });
  vm.runInContext(source+'\nthis.h={state,poll,refreshRuntimeHealth,refreshBadgeConnections};',context);
  vm.runInContext('sharedSearchVisible=()=>false;renderBadgeContext=()=>{};renderCase=()=>{calls.renders++;};refreshCases=async()=>{calls.lists++;return true;};',context);
  Object.assign(context.h.state,{session:{authenticated:true},page:'case',current:{id:'saved-case'},health:healthy(),hydrated:true,openEpoch:1});
  return {...context.h,calls,caption,nodes,context};
}

test('an outage recovers through dedicated runtime status even when the saved case is unchanged',async()=>{
  let unavailable=true;
  const h=harness({getCase:async id=>{if(unavailable)throw Error('Controlled outage');return {id};}});
  await h.poll();
  assert.equal(h.state.healthRecoveryPending,true);assert.equal(h.state.pollFailures,1);
  assert.match(h.caption.textContent,/Server unavailable/);assert.equal(h.calls.health,0);
  unavailable=false;h.state.nextPollAt=0;
  await h.poll();
  assert.equal(h.calls.health,1);assert.equal(h.calls.cases,2);assert.equal(h.calls.renders,0);
  assert.equal(h.caption.textContent,'Model configured: Configured fixture model');
  assert.equal(h.state.healthRecoveryPending,false);assert.equal(h.state.healthError,null);
  assert.ok(h.state.healthAt);assert.equal(h.state.pollFailures,0);assert.equal(h.state.nextPollAt,0);
});

test('unrelated successful case reads never substitute for a failed dedicated health recheck',async()=>{
  const h=harness({health:async()=>{throw Error('Status unavailable');}});
  h.state.healthRecoveryPending=true;h.caption.textContent='Server unavailable · saved data is retained';
  await h.poll();
  assert.equal(h.calls.health,1);assert.equal(h.calls.cases,0);
  assert.equal(h.state.healthRecoveryPending,true);assert.match(h.caption.textContent,/Server unavailable/);
  assert.equal(h.state.pollFailures,1);assert.ok(h.state.nextPollAt>Date.now());
});

test('ordinary unchanged case polls do not add periodic health requests',async()=>{
  const h=harness();await h.poll();await h.poll();
  assert.equal(h.calls.health,0);assert.equal(h.calls.cases,2);assert.equal(h.calls.renders,0);
});

test('manual connection refresh restores the sidebar from current native configuration only',async()=>{
  const h=harness({health:async()=>healthy({model_configured:false,model:'not_configured'})});
  h.state.healthRecoveryPending=true;h.caption.textContent='Server unavailable · saved data is retained';
  await h.refreshBadgeConnections();
  assert.equal(h.calls.health,1);assert.equal(h.state.healthRecoveryPending,false);
  assert.equal(h.caption.textContent,'Model not configured');
  assert.doesNotMatch(h.caption.textContent,/provider ready|connected|inference/i);
});

test('a failed explicit status check stays visible and schedules a dedicated later recheck',async()=>{
  const h=harness({health:async()=>{throw Error('Unavailable');}});
  await h.refreshBadgeConnections();
  assert.equal(h.state.healthRecoveryPending,true);assert.equal(h.state.healthAt,null);
  assert.match(h.state.healthError,/could not be checked/);assert.match(h.caption.textContent,/Setup status unavailable/);
});

for(const late of ['success','failure'])test(`a superseded health ${late} cannot overwrite a newer native status`,async()=>{
  const first=deferred(),second=deferred();let count=0;
  const h=harness({health:()=>++count===1?first.promise:second.promise});
  const older=h.refreshBadgeConnections(),newer=h.refreshBadgeConnections();
  second.resolve(healthy({model:'New configuration'}));await newer;
  if(late==='success')first.resolve(healthy({model:'Old configuration'}));else first.reject(Error('Old outage'));
  await older;
  assert.equal(h.caption.textContent,'Model configured: New configuration');
  assert.equal(h.state.health.model,'New configuration');assert.equal(h.state.healthRecoveryPending,false);
  assert.equal(h.state.healthError,null);
});

test('authentication teardown during health recovery prevents late publication and further case reads',async()=>{
  const pending=deferred(),h=harness({health:()=>pending.promise});
  h.state.healthRecoveryPending=true;const polling=h.poll();
  h.state.session={authenticated:false};delete h.nodes['runtime-status'];
  pending.resolve(healthy({model:'Must not publish'}));await polling;
  assert.equal(h.calls.cases,0);assert.equal(h.state.health.model,'Configured fixture model');
  assert.equal(h.state.pollFailures,0);assert.equal(h.calls.renders,0);
});

for(const malformed of [{}, {status:'ok'}, {status:'ok',model_configured:true}, {status:'failed',model_configured:false}])
test('malformed runtime status cannot clear the saved outage warning: '+JSON.stringify(malformed),async()=>{
  const h=harness({health:async()=>malformed});h.state.healthRecoveryPending=true;
  h.caption.textContent='Server unavailable · saved data is retained';
  await h.poll();
  assert.equal(h.state.healthRecoveryPending,true);assert.match(h.caption.textContent,/Server unavailable/);
  assert.equal(h.state.health.model,'Configured fixture model');assert.equal(h.calls.cases,0);
});

for(const hold of ['busy','hidden','backoff'])test(`health recovery preserves the existing ${hold} polling hold`,async()=>{
  const h=harness();h.state.healthRecoveryPending=true;
  if(hold==='busy')h.state.busy=true;
  if(hold==='hidden')vm.runInContext('document.hidden=true;',h.context);
  if(hold==='backoff')h.state.nextPollAt=Date.now()+60000;
  await h.poll();assert.equal(h.calls.health,0);assert.equal(h.calls.cases,0);assert.equal(h.state.healthRecoveryPending,true);
});
