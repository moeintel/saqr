import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {bindWorkspaceAiSwitch} from '../src/components/workspace-ai-switch.js';
import {renderWorkspaceNavigation} from '../src/components/workspace-shell.js';

function fixture(api,options={}) {
  const nodes=Object.fromEntries(['control','toggle','state','feedback'].map(name=>['workspace-ai-'+name,{
    hidden:false,textContent:'',disabled:false,attrs:new Map(),listeners:new Map(),
    setAttribute(k,v){this.attrs.set(k,v);},removeAttribute(k){this.attrs.delete(k);},
    addEventListener(k,v){this.listeners.set(k,v);},removeEventListener(k){this.listeners.delete(k);},
    async click(){await this.listeners.get('click')?.();},
  }]));
  const focus=new Map();
  const root={getElementById:id=>nodes[id],defaultView:{addEventListener:(k,v)=>focus.set(k,v),removeEventListener:k=>focus.delete(k)}};
  const changed=[];const control=bindWorkspaceAiSwitch({root,api,canControl:true,onChanged:v=>changed.push(v),...options});
  return {control,nodes,changed,focus,button:nodes['workspace-ai-toggle'],label:nodes['workspace-ai-state'],feedback:nodes['workspace-ai-feedback']};
}
const read=path=>readFileSync(new URL('../src/'+path,import.meta.url),'utf8');

test('shared main and document sidebars put one AI control immediately above Settings',()=>{
  for(const project of [false,true]) {
    const html=renderWorkspaceNavigation({project});
    assert.equal((html.match(/id="workspace-ai-toggle"/g)||[]).length,1);
    assert(html.indexOf('id="workspace-ai-control"')<html.indexOf('id="settings-nav"'));
    assert.match(html,/<button id="workspace-ai-toggle"[^>]*aria-describedby="workspace-ai-help workspace-ai-feedback"/);
    assert.match(html,/Turning on sends no message/);assert.match(html,/finished test allowances stay closed/);
  }
  assert.match(read('components/workspace-shell.css'),/workspace-ai-control:is\(:hover,:focus-within\)/);
  assert.match(read('components/workspace-shell.css'),/prefers-reduced-motion:reduce/);
});

test('On and Off persist through exact native versions, with no model or approval call',async()=>{
  let runtime={state:'draining',version:4};const calls=[];
  const f=fixture({runtimeControl:async()=>runtime,controlRuntime:async(action,payload)=>{
    calls.push({action,payload});assert.equal(f.button.disabled,true);assert.equal(payload.expected_version,runtime.version);
    runtime={state:action==='resume'?'accepting':'draining',version:runtime.version+1};return runtime;
  }});
  await f.control.refresh();assert.equal(f.label.textContent,'Off');assert.equal(f.button.attrs.get('aria-checked'),'false');
  await f.button.click();assert.equal(f.label.textContent,'On');assert.equal(f.button.attrs.get('aria-checked'),'true');
  await f.button.click();assert.equal(f.label.textContent,'Off');
  assert.deepEqual(calls.map(c=>[c.action,c.payload.expected_version]),[['resume',4],['drain',5]]);
  assert.deepEqual(f.changed.map(v=>v.state),['accepting','draining']);assert(calls.every(c=>c.payload.reason.length>=10));
  await f.control.refresh();assert.equal(f.label.textContent,'Off');assert.equal(calls.length,2);
});

test('stale-state rejection refreshes truth without automatically repeating the change',async()=>{
  let reads=0,writes=0;
  const f=fixture({runtimeControl:async()=>++reads===1?{state:'draining',version:1}:{state:'accepting',version:2},
    controlRuntime:async()=>{writes++;throw Error('Runtime state changed');}});
  await f.control.refresh();await f.button.click();
  assert.equal(writes,1);assert.equal(reads,2);assert.equal(f.label.textContent,'On');
  assert.equal(f.feedback.textContent,'Runtime state changed');assert.equal(f.feedback.hidden,false);assert.equal(f.changed.length,0);
});

test('unknown status stays unknown and a retry click only reads state',async()=>{
  let reads=0;
  const f=fixture({runtimeControl:async()=>{if(++reads===1)throw Error('Server unavailable');return {state:'draining',version:1};},
    controlRuntime:async()=>assert.fail('Never change an unknown state')});
  await f.control.refresh();assert.equal(f.label.textContent,'Unavailable');assert.equal(f.button.attrs.has('aria-checked'),false);
  assert.equal(f.button.attrs.get('role'),'button');await f.button.click();assert.equal(reads,2);
  assert.equal(f.label.textContent,'Off');assert.equal(f.feedback.hidden,true);
});

test('duplicate clicks cannot mutate twice and sign-out ignores late results',async()=>{
  let finish,writes=0;
  const f=fixture({runtimeControl:async()=>({state:'draining',version:1}),controlRuntime:()=>{
    writes++;return new Promise(resolve=>finish=resolve);
  }});
  await f.control.refresh();const first=f.button.click();await f.button.click();assert.equal(writes,1);
  f.control.destroy();finish({state:'accepting',version:2});await first;
  assert.equal(f.changed.length,0);assert.equal(f.nodes['workspace-ai-control'].hidden,true);assert.equal(f.focus.size,0);
});

test('accounts without runtime authority have no control or privileged status reads',async()=>{
  const f=fixture({runtimeControl:async()=>assert.fail('No privileged read'),controlRuntime:async()=>assert.fail('No mutation')},{canControl:false});
  await f.control.refresh();await f.button.click();assert.equal(f.nodes['workspace-ai-control'].hidden,true);
});

test('malformed status cannot masquerade as On or Off, and polling is bounded',async()=>{
  let reads=0;const f=fixture({runtimeControl:async()=>{reads++;return {state:'accepting',version:'1'};}});
  await f.control.refresh();assert.equal(f.label.textContent,'Unavailable');assert.match(f.feedback.textContent,/could not be verified/);
  await f.control.refresh({force:false});assert.equal(reads,1);
});

test('case refresh failure does not undo a successful native toggle',async()=>{
  const f=fixture({runtimeControl:async()=>({state:'draining',version:1}),controlRuntime:async()=>({state:'accepting',version:2})},
    {onChanged:async()=>{throw Error('Case refresh unavailable');}});
  await f.control.refresh();await f.button.click();assert.equal(f.label.textContent,'On');assert.match(f.feedback.textContent,/Refresh the case/);
});

test('closed test session is visible and cannot masquerade as working interactive AI',async()=>{
  const blocker={code:'session_closed',title:'AI session ended',detail:'The approved session ended; your message is saved.'};
  const f=fixture({runtimeControl:async()=>({state:'accepting',version:8,execution_blocker:blocker}),
    controlRuntime:async()=>assert.fail('Never reopen or mutate a closed test session')});
  await f.control.refresh();assert.equal(f.label.textContent,'Blocked');
  assert.equal(f.button.attrs.get('role'),'button');assert.equal(f.button.attrs.has('aria-checked'),false);
  assert.equal(f.button.attrs.get('aria-label'),'AI session ended');assert.equal(f.feedback.textContent,blocker.detail);
  await f.button.click();assert.equal(f.changed.length,0);assert.equal(f.feedback.hidden,false);
});

test('waiting work can still be switched off, while waiting cannot resume dispatch',async()=>{
  const blocker={code:'session_busy',title:'AI session busy',detail:'Earlier work or usage must settle.'};
  let runtime={state:'accepting',version:1,execution_blocker:blocker},writes=0;
  const f=fixture({runtimeControl:async()=>runtime,controlRuntime:async(action,payload)=>{
    writes++;assert.equal(action,'drain');assert.equal(payload.expected_version,1);
    runtime={...runtime,state:'draining',version:2};return runtime;
  }});
  await f.control.refresh();assert.equal(f.label.textContent,'Waiting');
  assert.equal(f.button.attrs.get('aria-checked'),'true');await f.button.click();
  assert.equal(writes,1);assert.equal(f.label.textContent,'Off');await f.button.click();
  assert.equal(writes,1);assert.equal(f.feedback.textContent,blocker.detail);
});
