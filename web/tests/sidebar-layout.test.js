import {renderWorkspaceNavigation,renderWorkspaceHeader,workspaceHeading,syncWorkspaceHeader,currentCaseView} from '../src/components/workspace-shell.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {renderSettingsCenter} from '../src/settings-center.js';

function sidebar({storageFails=false}={}) {
  const root={dataset:{sidebarMode:'expanded'}};
  const toggles=Array.from({length:2},()=>({attrs:{},setAttribute(key,value){this.attrs[key]=value;}}));
  const nodes={toast:{hidden:true},'settings-search':{focus(options){this.focused=options;}}};
  const stored={};
  const context=vm.createContext({document:{documentElement:root,querySelectorAll:()=>toggles,getElementById:id=>nodes[id]},
    localStorage:{getItem:()=>null,setItem(key,value){if(storageFails)throw Error('Storage unavailable');stored[key]=value;}},
    window:{},AGENTS:[],history:{state:{}},setTimeout(){},clearTimeout(){}});
  const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
  vm.runInContext(app+'\nthis.controls={applySidebarMode,handleSidebarControl,state};',context);
  return {...context.controls,root,toggles,nodes,stored};
}
function click(h,search=false) {
  h.handleSidebarControl({target:{closest:()=>({hasAttribute:()=>search})},defaultPrevented:false});
}
test('sidebar changes only layout, retains drafts and synchronizes both accessible toggles',()=>{
  const h=sidebar();const current={id:'case-draft'};h.state.current=current;h.state.dirty=true;h.state.editEpoch=3;
  click(h);
  assert.equal(h.root.dataset.sidebarMode,'icons');assert.equal(h.stored['saqr.sidebarMode'],'icons');
  for(const toggle of h.toggles){assert.equal(toggle.attrs['aria-expanded'],'false');assert.equal(toggle.attrs['aria-label'],'Expand sidebar');assert.equal(toggle.attrs.title,'Expand sidebar');}
  assert.equal(h.state.current,current);assert.equal(h.state.dirty,true);assert.equal(h.state.editEpoch,3);
  click(h);assert.equal(h.root.dataset.sidebarMode,'expanded');assert.equal(h.state.current,current);assert.equal(h.state.dirty,true);assert.equal(h.state.editEpoch,3);
  h.applySidebarMode('invalid');assert.equal(h.root.dataset.sidebarMode,'expanded');
});
test('unavailable storage keeps the requested session layout and explains the save failure',()=>{
  const h=sidebar({storageFails:true});click(h);
  assert.equal(h.root.dataset.sidebarMode,'icons');assert.equal(h.nodes.toast.hidden,false);
  assert.match(h.nodes.toast.textContent,/session only/);
});
test('Settings search shortcut expands and focuses the existing input without changing workspace',()=>{
  const h=sidebar();h.state.page='settings';click(h);click(h,true);
  assert.equal(h.root.dataset.sidebarMode,'expanded');assert.equal(h.state.page,'settings');
  assert.equal(h.nodes['settings-search'].focused.preventScroll,true);
});
test('sidebar preference applies before paint but never enters document viewer scope',()=>{
  const startup=readFileSync(new URL('../src/startup.js',import.meta.url),'utf8');
  for(const viewerOnly of [false,true]) {
    const root={dataset:{},classList:{toggle(){}}};
    vm.runInNewContext(startup,{document:{documentElement:root,currentScript:{dataset:{preferenceScope:viewerOnly?'viewer':''}}},localStorage:{getItem:key=>key==='saqr.sidebarMode'?'icons':null},window:{matchMedia:()=>({matches:false})}});
    assert.equal(root.dataset.sidebarMode,viewerOnly?undefined:'icons');
  }
});
test('icon navigation retains full labels, titles, permission indicators and real destinations',()=>{
  const index=renderWorkspaceNavigation();
  for(const name of ['Command','Cases','Suppliers','Quotations','Evidence & knowledge','Settings','About','Fall 2026 Project','Capstone']) {
    assert.ok(index.includes(`aria-label="${name}" title="${name}"`));
  }
  const html=renderSettingsCenter({active:'personal',section:'appearance',roles:[]});
  assert.match(index,/data-sidebar-toggle aria-expanded="true" aria-label="Collapse sidebar"/);assert.match(html,/settings-local-nav/);
  assert.match(html,/id="settings-search"[^>]*aria-label="Search Settings capabilities"/);
  assert.match(html,/data-settings-page="people" title="People &amp; access · Permission required" aria-label="People &amp; access · Permission required"/);
  assert.match(html,/class="nav-lock" aria-label="Permission required"/);
});
