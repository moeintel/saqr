import test from 'node:test';
import assert from 'node:assert/strict';
import {normalizeWorkspaceAppearance,workspaceAppearanceDefaults,workspaceAppearanceFromProfile,workspaceProfileChanges,applyWorkspaceAppearance,createWorkspaceAppearance,workspaceAppearanceKey} from '../src/components/workspace-appearance.js';
import {renderAppearanceDialog,normalizeLogoTreatment} from '../src/ai-project/project-appearance.js';

const profile = {visual_style:'editorial',appearance:'light',text_scale:'larger',reduced_motion:false,assistant:'rami',last_workspace:'cases'};
function root() {
  return {dataset:{sidebarMode:'icons'},properties:{},style:{setProperty(k,v){this[k]=v;}},classList:{toggle(k,v){this[k]=v;}}};
}
test('the dialog adapter retains profile reading scales and sends only supported profile fields',()=>{
  assert.deepEqual(normalizeWorkspaceAppearance({palette:'amethyst',textSize:'compact',swapped:'yes'}),workspaceAppearanceDefaults);
  const value=workspaceAppearanceFromProfile(profile,{style:'command',textSize:'standard',appearance:'system',palette:'obsidian-copper'});
  assert.equal(value.style,'editorial');assert.equal(value.textSize,'larger');assert.equal(value.appearance,'system');
  assert.deepEqual(workspaceProfileChanges(value,true),{visual_style:'editorial',appearance:'dark',reduced_motion:false,text_scale:'larger'});
  assert.equal(workspaceProfileChanges(value,false).appearance,'light');
});
test('falcon choices migrate obsolete lettering preferences and keep the fixed Saqr wordmark',()=>{
  for (const legacy of ['compact','elegant','modern',undefined,'injected']) {
    assert.equal(normalizeWorkspaceAppearance({logo:legacy,palette:'slate-mandarin'}).logo,'watermark-reversed');
    assert.equal(normalizeWorkspaceAppearance({logo:legacy,palette:'slate-mandarin'}).palette,'slate-mandarin');
    assert.equal(normalizeLogoTreatment(legacy),'watermark-reversed');
  }
  for (const logo of ['watermark-reversed','watermark','large','reversed']) assert.equal(normalizeWorkspaceAppearance({logo}).logo,logo);
  for (const logo of ['relief','relief-left']) {
    const migrated=normalizeWorkspaceAppearance({logo,palette:'slate-mandarin',swapped:true,density:'comfortable'});
    assert.equal(migrated.logo,'large');
    assert.equal(migrated.palette,'slate-mandarin');
    assert.equal(migrated.swapped,true);
    assert.equal(migrated.density,'comfortable');
  }
  const html=renderAppearanceDialog({logoOptions:true});
  assert.equal((html.match(/data-project-choice="logo"/g)||[]).length,4);
  assert.equal((html.match(/<strong>Saqr<\/strong>/g)||[]).length,4);
  assert.match(html,/Falcon and lettering use the two theme colours/);
  assert.match(html,/Reversed soft falcon/);assert.match(html,/Large falcon/);assert.match(html,/Reversed colors/);
  assert.doesNotMatch(html,/data-project-choice="logo" data-value="compact"|Paper relief|Choose the lettering|Clean sans serif|data-value="modern"/);
});
test('palette, density, System and OS reduced motion apply without changing sidebar state',()=>{
  const r=root();
  applyWorkspaceAppearance({style:'command',palette:'slate-mandarin',appearance:'system',motion:'signature',textSize:'large',density:'comfortable',swapped:true},r,{dark:true,reduced:true});
  assert.equal(r.dataset.appearance,'dark');assert.equal(r.dataset.textScale,'large');assert.equal(r.dataset.workspaceDensity,'comfortable');
  assert.equal(r.dataset.sidebarMode,'icons');assert.equal(r.style['--workspace-brand-ink'],'#a64f2f');assert.equal(r.style['--workspace-brand-accent'],'#3c4852');assert.equal(r.classList['reduced-motion'],true);
});

function harness(save) {
  const previous={document:globalThis.document,window:globalThis.window,localStorage:globalThis.localStorage};
  const r=root(), listeners={},documentListeners={},windowListeners={},status={textContent:''},content={scrollTop:100,insertAdjacentHTML(position,html){dialog.innerHTML+=html;}},writes=[],messages=[];
  const buttons=[];
  function button(attributes={},dataset={}) {
    const b={dataset,disabled:false,isConnected:true,attributes:{},hasAttribute:k=>Boolean(attributes[k]),setAttribute(k,v){this.attributes[k]=v;},focus(){this.focused=true;document.activeElement=this;},closest(){return this;},contains(target){return target===this;},getBoundingClientRect(){return {left:1000,right:1100,top:40,bottom:70};}};
    buttons.push(b);return b;
  }
  const swap=button({'data-project-swap':true});
  const cancel=button({'data-project-close':true});
  const saveButton=button({'data-project-save':true});
  const reset=button({'data-project-reset':true});
  const palette=button({}, {projectChoice:'palette',value:'slate-mandarin'});
  const logo=button({}, {projectChoice:'logo',value:'watermark'});
  const orbit=button({}, {projectChoice:'agentOrbit',value:'original'});
  const trigger=button();
  const dialog={open:false,style:{},dataset:{},scrollHeight:680,contains:target=>buttons.includes(target)&&target!==trigger, getBoundingClientRect(){return {width:440,height:Math.min(680,parseFloat(this.style.maxHeight)||680)};},querySelector:s=>s==='[role="status"]'?status:s==='[data-project-swap]'?swap:s==='[data-project-close]'?cancel:content,querySelectorAll:s=>s==='[data-project-choice]'?[palette,logo,orbit]:buttons,setAttribute(){},addEventListener(k,fn){listeners[k]=fn;},show(){this.open=true;},close(){this.open=false;}};
  globalThis.document={documentElement:r,createElement:()=>dialog,body:{append(){}},querySelector:()=>cancel,addEventListener(k,fn){documentListeners[k]=fn;}};
  globalThis.window={innerWidth:1280,innerHeight:900,addEventListener(k,fn){windowListeners[k]=fn;},matchMedia:()=>({matches:false,addEventListener(){}})};
  globalThis.localStorage={getItem:()=>null,setItem:(k,v)=>writes.push([k,JSON.parse(v)])};
  let values={...profile};
  const controller=createWorkspaceAppearance({readProfile:()=>values,saveProfile:async patch=>{await save(patch);values={...values,...patch};},canOpen:()=>true,onSaved:message=>messages.push(message)});
  return {r,dialog,controller,status,writes,messages,buttons,trigger,documentListeners,windowListeners,cancel,saveButton,reset,palette,logo,orbit,click:b=>listeners.click({target:b,preventDefault(){}}),escape:()=>listeners.cancel({preventDefault(){}}),cleanup(){Object.assign(globalThis,previous);}};
}
test('preview, defaults and Escape do not save or alter the profile',async()=>{
  const h=harness(()=>{throw new Error('Unexpected save');});
  try {
    h.controller.open(h.trigger);await h.click(h.palette);
    assert.equal(h.r.dataset.workspacePalette,'slate-mandarin');assert.equal(h.writes.length,0);
    h.escape();assert.equal(h.dialog.open,false);assert.equal(h.r.dataset.workspacePalette,'prussian-oxblood');
    h.controller.open(h.trigger);await h.click(h.reset);assert.equal(h.r.dataset.visualStyle,'precision');
    await h.click(h.cancel);assert.equal(h.r.dataset.visualStyle,'editorial');assert.equal(h.writes.length,0);
  } finally {h.cleanup();}
});
test('Save locks controls until the profile succeeds, then retains local presentation extras',async()=>{
  let release;const patches=[];
  const h=harness(patch=>{patches.push(patch);return new Promise(resolve=>{release=resolve;});});
  try {
    h.controller.open(h.trigger);await h.click(h.palette);const saving=h.click(h.saveButton);
    assert.ok(h.buttons.every(b=>b.disabled));h.escape();h.documentListeners.pointerdown({target:{}});assert.equal(h.dialog.open,true);assert.equal(h.writes.length,0);
    release();await saving;
    assert.equal(h.dialog.open,false);assert.ok(h.buttons.every(b=>!b.disabled));
    assert.equal(h.writes[0][0],workspaceAppearanceKey);assert.equal(h.writes[0][1].palette,'slate-mandarin');
    assert.deepEqual(Object.keys(patches[0]).sort(),['appearance','reduced_motion','text_scale','visual_style']);
  } finally {h.cleanup();}
});
test('a failed Save restores the previous view and never persists local extras',async()=>{
  const h=harness(async()=>{throw new Error('Offline');});
  try {
    h.controller.open(h.trigger);await h.click(h.palette);await h.click(h.saveButton);
    assert.equal(h.dialog.open,true);assert.equal(h.r.dataset.workspacePalette,'prussian-oxblood');assert.equal(h.writes.length,0);
    assert.match(h.status.textContent,/previous choices are retained/);assert.ok(h.buttons.every(b=>!b.disabled));
  } finally {h.cleanup();}
});
test('unavailable browser storage keeps the saved profile and session appearance with an honest message',async()=>{
  const h=harness(async()=>{});
  try {
    globalThis.localStorage.setItem=()=>{throw new Error('Storage unavailable');};
    h.controller.open(h.trigger);await h.click(h.palette);await h.click(h.saveButton);
    assert.equal(h.dialog.open,false);assert.equal(h.r.dataset.workspacePalette,'slate-mandarin');
    assert.match(h.messages[0],/this session.*storage is unavailable/);
    h.controller.refresh();assert.equal(h.r.dataset.workspacePalette,'slate-mandarin');
  } finally {h.cleanup();}
});

test('logo preview cancels, saves locally, and survives a canvas change without adding profile fields',async()=>{
  const h=harness(async()=>{});
  try {
    h.controller.open(h.trigger);await h.click(h.logo);
    assert.equal(h.r.dataset.workspaceLogo,'watermark');assert.equal(h.writes.length,0);
    h.escape();assert.equal(h.r.dataset.workspaceLogo,'watermark-reversed');
    h.controller.open(h.trigger);await h.click(h.logo);await h.click(h.saveButton);
    assert.equal(h.writes[0][1].logo,'watermark');assert.equal(h.r.dataset.workspaceLogo,'watermark');
    h.controller.setAppearanceMode('dark');assert.equal(h.writes.at(-1)[1].logo,'watermark');
    h.controller.reset();assert.equal(h.r.dataset.workspaceLogo,'watermark-reversed');
    assert.equal(normalizeWorkspaceAppearance({logo:'injected'}).logo,'watermark-reversed');
  } finally {h.cleanup();}
});

test('the opening list anchors to its trigger, toggles, and rolls back on outside click', async()=>{
  const h=harness(async()=>{});
  try {
    h.controller.open(h.trigger);
    assert.equal(h.dialog.open,true);assert.equal(h.trigger.attributes['aria-expanded'],'true');
    assert.equal(h.dialog.style.left,'660px');assert.equal(h.dialog.style.top,'78px');
    await h.click(h.palette);
    h.documentListeners.pointerdown({target:h.palette});assert.equal(h.dialog.open,true);
    h.documentListeners.pointerdown({target:h.trigger});assert.equal(h.dialog.open,true);
    h.controller.open(h.trigger);assert.equal(h.dialog.open,false);assert.equal(h.writes.length,0);
    assert.equal(h.trigger.attributes['aria-expanded'],'false');
    h.controller.open(h.trigger);await h.click(h.palette);
    h.documentListeners.pointerdown({target:{}});
    assert.equal(h.dialog.open,false);assert.equal(h.r.dataset.workspacePalette,'prussian-oxblood');
  } finally {h.cleanup();}
});
test('the list fits above a low trigger, stays inside the viewport, and Escape returns focus',()=>{
  const h=harness(async()=>{});
  try {
    h.trigger.getBoundingClientRect=()=>({left:1210,right:1260,top:850,bottom:880});
    h.controller.open(h.trigger);
    assert.equal(h.dialog.dataset.direction,'up');assert.equal(h.dialog.style.left,'820px');
    assert.equal(h.dialog.style.top,'162px');assert.equal(h.dialog.style.maxHeight,'876px');
    h.documentListeners.keydown({key:'Escape',preventDefault(){}});
    assert.equal(h.dialog.open,false);assert.equal(h.trigger.focused,true);
    assert.equal(h.writes.length,0);
  } finally {h.cleanup();}
});

test('keyboard focus can leave the list without being pulled back or saving the preview',async()=>{
  const h=harness(async()=>{});
  try {
    h.controller.open(h.trigger);await h.click(h.palette);
    const outside={};document.activeElement=outside;
    h.documentListeners.focusin({target:outside});
    assert.equal(h.dialog.open,false);assert.equal(document.activeElement,outside);
    assert.equal(h.r.dataset.workspacePalette,'prussian-oxblood');assert.equal(h.writes.length,0);
  } finally {h.cleanup();}
});

test('scrolling the trigger out of view closes and rolls back the preview',async()=>{
  const h=harness(async()=>{});
  try {
    h.controller.open(h.trigger);await h.click(h.logo);
    h.trigger.getBoundingClientRect=()=>({left:1000,right:1100,top:-80,bottom:-40});
    h.documentListeners.scroll();
    assert.equal(h.dialog.open,false);assert.equal(h.r.dataset.workspaceLogo,'watermark-reversed');
    assert.equal(h.writes.length,0);
  } finally {h.cleanup();}
});

test('a mid-page Settings trigger retains the complete panel beside its button',()=>{
  const h=harness(async()=>{});
  try {
    h.trigger.getBoundingClientRect=()=>({left:300,right:470,top:420,bottom:450});
    h.controller.open(h.trigger);
    assert.equal(h.dialog.style.maxHeight,'876px');
    assert.equal(h.dialog.style.left,'478px');
    assert.equal(h.dialog.style.top,'208px');
    h.trigger.getBoundingClientRect=()=>({left:1000,right:1170,top:420,bottom:450});
    h.windowListeners.resize();
    assert.equal(h.dialog.style.left,'552px');
    assert.equal(h.dialog.style.top,'208px');
    assert.equal(h.dialog.open,true);
    assert.equal(h.writes.length,0);
  } finally {h.cleanup();}
});


test('the shared Profile menu remains a menu when anchoring the Appearance dialog',()=>{
  const h=harness(async()=>{});
  try {
    h.trigger.attributes['aria-haspopup']='menu';h.trigger.attributes['aria-expanded']='false';
    h.trigger.getAttribute=key=>h.trigger.attributes[key]??null;
    h.controller.open(h.trigger);assert.equal(h.dialog.open,true);
    assert.equal(h.trigger.attributes['aria-haspopup'],'menu');assert.equal(h.trigger.attributes['aria-controls'],undefined);
    h.escape();assert.equal(h.dialog.open,false);assert.equal(h.trigger.attributes['aria-haspopup'],'menu');assert.equal(h.trigger.attributes['aria-expanded'],'false');assert.equal(h.trigger.focused,true);
  } finally {h.cleanup();}
});


test('both approved Orbit choices are personal presentation extras, not profile fields',()=>{
 const h=harness(async()=>{});
 const html=h.dialog.innerHTML;h.cleanup();
 assert.equal((html.match(/data-project-choice="agentOrbit"/g)||[]).length,2);
 assert.match(html,/Compact Orbit/);assert.match(html,/Original Orbit/);
 assert.doesNotMatch(renderAppearanceDialog(),/data-project-choice="agentOrbit"/);
 assert.equal(normalizeWorkspaceAppearance({agentOrbit:'injected'}).agentOrbit,'compact');
 assert.equal(workspaceAppearanceFromProfile(profile,{agentOrbit:'original'}).agentOrbit,'original');
 assert.equal('agentOrbit' in workspaceProfileChanges({agentOrbit:'original'}),false);
});
test('Orbit preview rolls back, saves locally, survives canvas changes, and resets to Compact',async()=>{
 const h=harness(async()=>{});
 try {
  h.controller.open(h.trigger);await h.click(h.orbit);
  assert.equal(h.r.dataset.agentOrbit,'original');assert.equal(h.writes.length,0);
  h.escape();assert.equal(h.r.dataset.agentOrbit,'compact');
  h.controller.open(h.trigger);await h.click(h.orbit);await h.click(h.saveButton);
  assert.equal(h.writes[0][1].agentOrbit,'original');assert.equal(h.r.dataset.agentOrbit,'original');
  h.controller.setAppearanceMode('dark');assert.equal(h.r.dataset.agentOrbit,'original');
  h.controller.reset();assert.equal(h.r.dataset.agentOrbit,'compact');
 } finally {h.cleanup();}
});
test('a failed Orbit save restores the saved placement without persisting the draft',async()=>{
 const h=harness(async()=>{throw new Error('Offline');});
 try {h.controller.open(h.trigger);await h.click(h.orbit);await h.click(h.saveButton);assert.equal(h.r.dataset.agentOrbit,'compact');assert.equal(h.writes.length,0);assert.equal(h.dialog.open,true);}
 finally {h.cleanup();}
});


test('corner Orbit selection saves only the shared local choice and preserves other appearance values',()=>{
 const h=harness(()=>{throw new Error('Corner controls must not save a server profile');});
 try {
  h.controller.setAppearanceMode('system');const before=h.writes.length;
  assert.equal(h.controller.setAgentOrbit('original'),true);
  assert.equal(h.r.dataset.agentOrbit,'original');assert.equal(h.r.dataset.visualStyle,'editorial');assert.equal(h.r.dataset.textScale,'larger');
  assert.equal(h.writes.length,before+1);assert.equal(h.writes.at(-1)[1].agentOrbit,'original');assert.equal(h.writes.at(-1)[1].appearance,'system');
  assert.equal(h.controller.setAgentOrbit('injected'),false);assert.equal(h.writes.length,before+1);
  h.controller.refresh();assert.equal(h.r.dataset.agentOrbit,'original');
 } finally {h.cleanup();}
});
test('corner selection discards an unsaved Appearance draft and is retained when Appearance cancels',async()=>{
 const h=harness(()=>{throw new Error('Unexpected server save');});
 try {
  h.controller.open(h.trigger);await h.click(h.palette);h.controller.setAgentOrbit('original');
  assert.equal(h.dialog.open,false);assert.equal(h.r.dataset.workspacePalette,'prussian-oxblood');assert.equal(h.writes.at(-1)[1].palette,'prussian-oxblood');
  h.controller.open(h.trigger);assert.equal(h.orbit.attributes['aria-pressed'],'true');await h.click(h.palette);h.escape();
  assert.equal(h.r.dataset.agentOrbit,'original');assert.equal(h.r.dataset.workspacePalette,'prussian-oxblood');
 } finally {h.cleanup();}
});
test('pending Appearance save prevents a corner selection from racing the saved preference',async()=>{
 let release;const h=harness(()=>new Promise(resolve=>{release=resolve;}));
 try {
  h.controller.open(h.trigger);const saving=h.click(h.saveButton);
  assert.equal(h.controller.setAgentOrbit('original'),false);assert.equal(h.writes.length,0);
  release();await saving;assert.equal(h.r.dataset.agentOrbit,'compact');
 } finally {h.cleanup();}
});
test('corner controls retain a session choice and report unavailable browser storage',()=>{
 const h=harness(()=>{throw new Error('Unexpected server save');});
 try {
  globalThis.localStorage.setItem=()=>{throw new Error('Storage unavailable');};
  assert.equal(h.controller.setAgentOrbit('original'),true);assert.equal(h.r.dataset.agentOrbit,'original');
  assert.match(h.messages.at(-1),/this session.*storage is unavailable/);h.controller.refresh();assert.equal(h.r.dataset.agentOrbit,'original');
 } finally {h.cleanup();}
});
test('Appearance applies the same active state to the corner buttons',()=>{
 const r=root(),buttons=['compact','original'].map(agentOrbitChoice=>({dataset:{agentOrbitChoice},setAttribute(k,v){this[k]=v;}}));
 r.querySelectorAll=()=>buttons;
 applyWorkspaceAppearance({agentOrbit:'original'},r);assert.deepEqual(buttons.map(b=>b['aria-pressed']),['false','true']);
 applyWorkspaceAppearance({agentOrbit:'compact'},r);assert.deepEqual(buttons.map(b=>b['aria-pressed']),['true','false']);
});
