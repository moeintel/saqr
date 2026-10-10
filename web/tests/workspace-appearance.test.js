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
  for (const legacy of ['elegant','modern',undefined,'injected']) {
    assert.equal(normalizeWorkspaceAppearance({logo:legacy,palette:'slate-mandarin'}).logo,'compact');
    assert.equal(normalizeWorkspaceAppearance({logo:legacy,palette:'slate-mandarin'}).palette,'slate-mandarin');
    assert.equal(normalizeLogoTreatment(legacy),'compact');
  }
  for (const logo of ['compact','watermark','relief']) assert.equal(normalizeWorkspaceAppearance({logo}).logo,logo);
  const html=renderAppearanceDialog({logoOptions:true});
  assert.equal((html.match(/data-project-choice="logo"/g)||[]).length,3);
  assert.equal((html.match(/<strong>Saqr<\/strong>/g)||[]).length,3);
  assert.match(html,/The Saqr lettering stays the same/);
  assert.match(html,/White falcon with an open half-ring/);
  assert.doesNotMatch(html,/Choose the lettering|Clean sans serif|data-value="modern"/);
});
test('palette, density, System and OS reduced motion apply without changing sidebar state',()=>{
  const r=root();
  applyWorkspaceAppearance({style:'command',palette:'slate-mandarin',appearance:'system',motion:'signature',textSize:'large',density:'comfortable',swapped:true},r,{dark:true,reduced:true});
  assert.equal(r.dataset.appearance,'dark');assert.equal(r.dataset.textScale,'large');assert.equal(r.dataset.workspaceDensity,'comfortable');
  assert.equal(r.dataset.sidebarMode,'icons');assert.equal(r.style['--workspace-brand-ink'],'#a64f2f');assert.equal(r.style['--workspace-brand-accent'],'#3c4852');assert.equal(r.classList['reduced-motion'],true);
});

function harness(save) {
  const previous={document:globalThis.document,window:globalThis.window,localStorage:globalThis.localStorage};
  const r=root(), listeners={},status={textContent:''},content={scrollTop:100},writes=[],messages=[];
  const buttons=[];
  function button(attributes={},dataset={}) {
    const b={dataset,disabled:false,isConnected:true,hasAttribute:k=>Boolean(attributes[k]),setAttribute(){},focus(){this.focused=true;},closest(){return this;}};
    buttons.push(b);return b;
  }
  const swap=button({'data-project-swap':true});
  const cancel=button({'data-project-close':true});
  const saveButton=button({'data-project-save':true});
  const reset=button({'data-project-reset':true});
  const palette=button({}, {projectChoice:'palette',value:'slate-mandarin'});
  const logo=button({}, {projectChoice:'logo',value:'watermark'});
  const dialog={open:false,querySelector:s=>s==='[role="status"]'?status:s==='[data-project-swap]'?swap:content,querySelectorAll:s=>s==='[data-project-choice]'?[palette,logo]:buttons,setAttribute(){},addEventListener(k,fn){listeners[k]=fn;},showModal(){this.open=true;},close(){this.open=false;}};
  globalThis.document={documentElement:r,createElement:()=>dialog,body:{append(){}},querySelector:()=>cancel};
  globalThis.window={matchMedia:()=>({matches:false,addEventListener(){}})};
  globalThis.localStorage={getItem:()=>null,setItem:(k,v)=>writes.push([k,JSON.parse(v)])};
  let values={...profile};
  const controller=createWorkspaceAppearance({readProfile:()=>values,saveProfile:async patch=>{await save(patch);values={...values,...patch};},canOpen:()=>true,onSaved:message=>messages.push(message)});
  return {r,dialog,controller,status,writes,messages,buttons,cancel,saveButton,reset,palette,logo,click:b=>listeners.click({target:b}),escape:()=>listeners.cancel({preventDefault(){}}),cleanup(){Object.assign(globalThis,previous);}};
}
test('preview, defaults and Escape do not save or alter the profile',async()=>{
  const h=harness(()=>{throw new Error('Unexpected save');});
  try {
    h.controller.open(h.cancel);await h.click(h.palette);
    assert.equal(h.r.dataset.workspacePalette,'slate-mandarin');assert.equal(h.writes.length,0);
    h.escape();assert.equal(h.dialog.open,false);assert.equal(h.r.dataset.workspacePalette,'prussian-oxblood');
    h.controller.open(h.cancel);await h.click(h.reset);assert.equal(h.r.dataset.visualStyle,'precision');
    await h.click(h.cancel);assert.equal(h.r.dataset.visualStyle,'editorial');assert.equal(h.writes.length,0);
  } finally {h.cleanup();}
});
test('Save locks controls until the profile succeeds, then retains local presentation extras',async()=>{
  let release;const patches=[];
  const h=harness(patch=>{patches.push(patch);return new Promise(resolve=>{release=resolve;});});
  try {
    h.controller.open(h.cancel);await h.click(h.palette);const saving=h.click(h.saveButton);
    assert.ok(h.buttons.every(b=>b.disabled));h.escape();assert.equal(h.dialog.open,true);assert.equal(h.writes.length,0);
    release();await saving;
    assert.equal(h.dialog.open,false);assert.ok(h.buttons.every(b=>!b.disabled));
    assert.equal(h.writes[0][0],workspaceAppearanceKey);assert.equal(h.writes[0][1].palette,'slate-mandarin');
    assert.deepEqual(Object.keys(patches[0]).sort(),['appearance','reduced_motion','text_scale','visual_style']);
  } finally {h.cleanup();}
});
test('a failed Save restores the previous view and never persists local extras',async()=>{
  const h=harness(async()=>{throw new Error('Offline');});
  try {
    h.controller.open(h.cancel);await h.click(h.palette);await h.click(h.saveButton);
    assert.equal(h.dialog.open,true);assert.equal(h.r.dataset.workspacePalette,'prussian-oxblood');assert.equal(h.writes.length,0);
    assert.match(h.status.textContent,/previous choices are retained/);assert.ok(h.buttons.every(b=>!b.disabled));
  } finally {h.cleanup();}
});
test('unavailable browser storage keeps the saved profile and session appearance with an honest message',async()=>{
  const h=harness(async()=>{});
  try {
    globalThis.localStorage.setItem=()=>{throw new Error('Storage unavailable');};
    h.controller.open(h.cancel);await h.click(h.palette);await h.click(h.saveButton);
    assert.equal(h.dialog.open,false);assert.equal(h.r.dataset.workspacePalette,'slate-mandarin');
    assert.match(h.messages[0],/this session.*storage is unavailable/);
    h.controller.refresh();assert.equal(h.r.dataset.workspacePalette,'slate-mandarin');
  } finally {h.cleanup();}
});

test('logo preview cancels, saves locally, and survives a canvas change without adding profile fields',async()=>{
  const h=harness(async()=>{});
  try {
    h.controller.open(h.cancel);await h.click(h.logo);
    assert.equal(h.r.dataset.workspaceLogo,'watermark');assert.equal(h.writes.length,0);
    h.escape();assert.equal(h.r.dataset.workspaceLogo,'compact');
    h.controller.open(h.cancel);await h.click(h.logo);await h.click(h.saveButton);
    assert.equal(h.writes[0][1].logo,'watermark');assert.equal(h.r.dataset.workspaceLogo,'watermark');
    h.controller.setAppearanceMode('dark');assert.equal(h.writes.at(-1)[1].logo,'watermark');
    h.controller.reset();assert.equal(h.r.dataset.workspaceLogo,'compact');
    assert.equal(normalizeWorkspaceAppearance({logo:'injected'}).logo,'compact');
  } finally {h.cleanup();}
});
