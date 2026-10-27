import {syncWorkspaceControls,renderWorkspaceControls} from '../src/components/workspace-controls.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {renderSettingsCenter} from '../src/settings-center.js';

const defaults = {visual_style:'precision',appearance:'light',text_scale:'standard',assistant:'mira',reduced_motion:false,start_destination:'command',last_workspace:'desk'};
function preferences(api, systemMotion = false) {
  const root = {dataset:{}, classList:{toggle(name,value){this[name]=value;}}};
  const nodes = {'reduce-motion':{setAttribute(){}},toast:{},'global-error':{querySelector:()=>({})}};
  const context = vm.createContext({
    document:{documentElement:root,getElementById:id=>nodes[id],querySelector:()=>({}),querySelectorAll:()=>[]},
    window:{matchMedia:()=>({matches:systemMotion})},localStorage:{getItem:()=>null,setItem(){}},
    syncWorkspaceControls,AGENTS:[],api,history:{state:{}},setTimeout(){},clearTimeout(){},
  });
  const source = readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
  vm.runInContext(source+'\nthis.h={state,persistPreferences,applyPersonalSettings,saveShortcutPreference};',context);
  context.h.state.preferences={values:{...defaults},legacy_imported:true};
  return {...context.h,root};
}
const tick = () => new Promise(resolve=>setImmediate(resolve));

test('a slow navigation save cannot overwrite a subsequent display choice',async()=>{
  let release; const values={...defaults}, calls=[];
  const h=preferences({updatePreferences:async patch=>{
    calls.push(patch);if(patch.last_workspace)await new Promise(resolve=>{release=resolve;});
    Object.assign(values,patch);return {values:{...values},legacy_imported:true};
  }});
  const navigation=h.persistPreferences({last_workspace:'cases'});
  await tick();
  const display=h.persistPreferences({visual_style:'editorial',appearance:'dark',text_scale:'larger'});
  await tick(); assert.equal(calls.length,1);
  release();await Promise.all([navigation,display]);
  assert.equal(h.state.preferences.values.last_workspace,'cases');
  assert.equal(h.root.dataset.visualStyle,'editorial');
  assert.equal(h.root.dataset.appearance,'dark');
  assert.equal(h.root.dataset.textScale,'larger');
});

test('a rejected save retains the last applied choices and does not block reset',async()=>{
  const h=preferences({updatePreferences:async()=>{throw new Error('Offline');},resetPreferences:async()=>({values:{...defaults},legacy_imported:true})});
  h.state.preferences.values.appearance='dark';h.applyPersonalSettings();
  await assert.rejects(h.persistPreferences({appearance:'light'}),/Offline/);
  assert.equal(h.root.dataset.appearance,'dark');
  await h.persistPreferences({}, {reset:true});
  assert.equal(h.root.dataset.appearance,'light');
  assert.equal(h.root.dataset.visualStyle,'precision');
});

test('system reduced motion remains effective when the personal switch is off',()=>{
  const h=preferences({},true);h.applyPersonalSettings();
  assert.equal(h.state.reducedMotion,false);
  assert.equal(h.root.classList['reduced-motion'],true);
  assert.equal(h.state.person,'mira');
  h.state.preferences.values.assistant='rami';h.applyPersonalSettings();assert.equal(h.state.person,'rami');
});

test('connection screens distinguish replay and sandbox from provider configuration',()=>{
  const administration={integrations:{model:{configured:true,active:true},search:{provider:'replay',active:true},mailbox:{provider:'sandbox',active:false}},permissions:[]};
  const html=renderSettingsCenter({active:'administration',section:'integrations',roles:['workspace_admin'],administration});
  assert.match(html,/Replay only/);assert.match(html,/Recorded fixtures only/);
  assert.match(html,/Sandbox only/);assert.match(html,/Local correspondence only/);
  assert.match(html,/>Configured</);assert.doesNotMatch(html,/>Available<|>Unavailable<|Runtime adapter available/);
});

test('Settings connection cards describe setup without claiming a service probe or permission',()=>{
  for(const section of ['overview','integrations']){
    const administration={integrations:{model:{configured:true,active:true},search:{provider:'supplier_index',active:true},mailbox:{provider:'sandbox',active:false}},operations:{external_actions:'disabled'},permissions:[]};
    const html=renderSettingsCenter({active:'administration',section,roles:['workspace_admin'],administration});
    assert.ok((html.match(/class="tag ready">Configured</g)||[]).length>=2,section);
    assert.match(html,/Sandbox only/);assert.doesNotMatch(html,/>Available<|>Unavailable<|Runtime adapter available/);
    administration.integrations.model={configured:false,active:true};administration.integrations.search.active=false;
    const unconfigured=renderSettingsCenter({active:'administration',section,roles:['workspace_admin'],administration});
    assert.ok((unconfigured.match(/class="tag pending">Not configured</g)||[]).length>=2,section);
  }
});

test('boot cache applies saved reading size and reduced motion before the first paint',()=>{
  const root={dataset:{},classList:{toggle(name,value){this[name]=value;}}};
  const cache={'saqr.visualProfile':'{"style":"editorial","appearance":"dark"}','saqr.textScale':'larger','saqr.reducedMotion':'true'};
  vm.runInNewContext(readFileSync(new URL('../src/startup.js',import.meta.url),'utf8'),{localStorage:{getItem:key=>cache[key]},document:{documentElement:root},window:{matchMedia:()=>({matches:false})}});
  assert.equal(root.dataset.textScale,'larger');assert.equal(root.dataset.visualStyle,'editorial');assert.equal(root.classList['reduced-motion'],true);
});

test('document viewer preferences style the controls without recoloring academic pages',()=>{
  const root={dataset:{appearance:'light',crispStyle:'editorial'},classList:{toggle(){}}};
  const cache={'saqr.visualProfile':'{"style":"command","appearance":"dark"}','saqr.textScale':'larger'};
  vm.runInNewContext(readFileSync(new URL('../src/startup.js',import.meta.url),'utf8'),{localStorage:{getItem:key=>cache[key]},document:{documentElement:root,currentScript:{dataset:{preferenceScope:'viewer'}}},window:{matchMedia:()=>({matches:false})}});
  assert.equal(root.dataset.viewerAppearance,'dark');
  assert.equal(root.dataset.viewerTextScale,'larger');
  assert.equal(root.dataset.appearance,'light');
  assert.equal(root.dataset.crispStyle,'editorial');
  assert.equal(root.dataset.textScale,undefined);
});


test('Command appearance opens the shared reference dialog while Settings retains the profile choices',()=>{
  const values={...defaults,visual_style:'editorial',appearance:'dark',text_scale:'larger'};
  const shortcut=renderWorkspaceControls({appearance:values.appearance});
  assert.match(shortcut,/data-workspace-appearance aria-haspopup="dialog" aria-controls="workspace-appearance"/);
  assert.doesNotMatch(shortcut,/popover|data-setting-key/);
  const settings=renderSettingsCenter({active:'personal',section:'appearance',personal:{values}})+renderSettingsCenter({active:'personal',section:'comfort',personal:{values}});
  for(const [key,options] of Object.entries({visual_style:['precision','editorial','command'],appearance:['light','dark'],text_scale:['standard','large','larger']})) for(const value of options) assert.match(settings,new RegExp(`data-setting-key="${key}" data-setting-value="${value}" aria-pressed="${values[key]===value}"`));
});

test('Command preference save holds controls while pending and preserves state after failure',async()=>{
  let release,fail=false;
  const h=preferences({updatePreferences:async patch=>{
    await new Promise(resolve=>{release=resolve});
    if(fail)throw new Error('Offline');
    return {values:{...defaults,...patch},legacy_imported:true};
  }});
  const feedback={textContent:''};
  const controls=[{isConnected:true,disabled:false},{isConnected:true,disabled:false}];
  const panel={querySelector:()=>feedback,querySelectorAll:()=>controls,matches:()=>true};
  const button={...controls[0],getAttribute:()=> 'false',closest:()=>panel,focus(){this.focused=true}};
  controls[0]=button;
  const save=h.saveShortcutPreference('appearance','dark',button);await tick();
  assert.ok(controls.every(b=>b.disabled));assert.match(feedback.textContent,/Saving/);
  release();await save;
  assert.equal(h.root.dataset.appearance,'dark');assert.ok(controls.every(b=>!b.disabled));assert.ok(button.focused);
  fail=true;
  const failed=h.saveShortcutPreference('appearance','light',button);await tick();release();await failed;
  assert.equal(h.root.dataset.appearance,'dark');assert.match(feedback.textContent,/previous choice is retained/);
  assert.ok(controls.every(b=>!b.disabled));assert.equal(h.state.busy,false);
});
