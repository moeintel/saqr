import {createSavedSearchController} from '../src/components/saved-search.js';
import {workspaceHeading} from '../src/components/workspace-shell.js';
import {syncWorkspaceControls} from '../src/components/workspace-controls.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';
import { renderIntroduction, shouldShowIntroduction } from '../src/introduction.js';
import {resolveAgentGuide,renderAgentGuide} from '../src/agents/guide-view.js';

const params = query => new URLSearchParams(query);
test('normal entry shows introduction, with an explicit last-workspace opt-out', () => {
  assert.equal(shouldShowIntroduction(params('')), true);
  assert.equal(shouldShowIntroduction(params(''), {start_destination:'command'}), true);
  assert.equal(shouldShowIntroduction(params(''), {start_destination:'last_workspace', last_workspace:'desk'}), false);
  assert.equal(shouldShowIntroduction(params(''), {start_destination:'last_workspace', last_workspace:'settings'}), false);
  assert.equal(shouldShowIntroduction(params('view=introduction'), {start_destination:'last_workspace'}), true);
  assert.equal(shouldShowIntroduction(params('view=about'), {start_destination:'last_workspace'}), true);
});

test('direct workspaces, agent tasks and cases keep their requested destinations', () => {
  for (const query of ['view=desk','view=desk&agent=research','view=cases','view=settings&section=appearance','case=saved','case=saved&view=agent-brief','case=saved&view=introduction','case=saved&view=about','view=unknown']) {
    assert.equal(shouldShowIntroduction(params(query)), false, query);
  }
});

function navigation({confirm = false, updatePreferences} = {}) {
  const calls = [];
  const nodes = {
    toast:{}, 'settings-dialog':{open:false}, workspace:{focus(){}},
    'desk-workspace':{querySelector:()=>null},
    'introduction-workspace':{},
    'introduction-theme':{attributes:{},setAttribute(key,value){this.attributes[key]=value;}},
  };
  const context = vm.createContext({
    document:{getElementById:id=>nodes[id],documentElement:{dataset:{appearance:'light'}},querySelectorAll:()=>[nodes['introduction-theme']]},
    syncWorkspaceControls,
    window:{matchMedia:()=>({matches:false}),scrollTo(){},confirm:()=>confirm},
    history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],createSavedSearchController,
    api:{updatePreferences:async changes=>{calls.push(changes);return updatePreferences ? updatePreferences(changes) : {values:changes};}},
    renderIntroduction,resolveAgentGuide,renderAgentGuide,URL,URLSearchParams,location:new URL('http://saqr.local/?view=about'),setTimeout:()=>1,clearTimeout(){},calls,
  });
  const source = readFileSync(new URL('../src/app.js',import.meta.url),'utf8')
    .replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
  vm.runInContext(source+`
    showPage = page => {state.page=page;calls.push(page);};
    renderDesk=()=>{};updateUrl=mode=>calls.push(mode);
    applyPersonalSettings=()=>{document.documentElement.dataset.appearance=state.preferences.values.appearance;syncWorkspaceAppearance();};
    workspaceAppearance={setAppearanceMode:mode=>calls.push(mode)};
    this.navigation={state,openIntroduction,handleIntroductionGo,toggleWorkspaceAppearance,root:document.documentElement};
  `,context);
  const event = (overrides={}) => ({button:0,target:{closest:selector=>selector.includes('[data-introduction-go]')?{hasAttribute:()=>false}:null},preventDefault(){this.defaultPrevented=true;},...overrides});
  return {...context.navigation,calls,nodes,event};
}

test('Go enters Command in the same application, retaining cases and browser history', () => {
  const h=navigation();h.state.page='about';h.state.cases=[{id:'saved-case'}];
  const event=h.event();h.handleIntroductionGo(event);
  assert.equal(event.defaultPrevented,true);
  assert.equal(h.state.page,'desk');assert.equal(h.state.cases[0].id,'saved-case');
  assert.deepEqual(h.calls,['desk','push']);
  for(const modifier of [{metaKey:true},{ctrlKey:true},{shiftKey:true},{altKey:true},{button:1}]) {
    const other=navigation();const modified=other.event(modifier);other.handleIntroductionGo(modified);
    assert.equal(modified.defaultPrevented,undefined);assert.deepEqual(other.calls,[]);
  }
});

test('opening introduction respects busy work and unsaved case guards', () => {
  for(const flag of ['busy','dirty']) {
    const h=navigation();h.state.page='case';h.state.current={id:'saved'};h.state[flag]=true;
    h.openIntroduction();assert.equal(h.state.page,'case');assert.equal(h.state.current.id,'saved');assert.deepEqual(h.calls,[]);
  }
  const h=navigation({confirm:true});h.state.page='case';h.state.current={id:'saved'};h.state.dirty=true;h.state.cases=[{id:'saved'}];
  h.openIntroduction();assert.equal(h.state.page,'about');assert.equal(h.state.current,null);assert.equal(h.state.cases[0].id,'saved');assert.equal(h.state.dirty,false);
  assert.deepEqual(h.calls,['about','push']);assert.match(h.nodes['introduction-workspace'].innerHTML,/Go to Command/);
});

test('introduction offers the approved overview and a native same-origin Go link', () => {
  const html=renderIntroduction();
  assert.equal(workspaceHeading({page:'about'}).eyebrow,'Saqr / About');assert.doesNotMatch(html,/Saqr \/ Introduction/);
  assert.match(html,/You define what you need\./);assert.match(html,/Saqr brings the market into focus\./);
  assert.match(html,/href="\/\?view=desk" data-introduction-go/);
  assert.match(html,/Define the need/);assert.match(html,/Research the market/);assert.match(html,/Check suppliers/);assert.match(html,/Discuss terms/);assert.match(html,/Compare offers/);
  assert.doesNotMatch(html,/<form|<iframe|window\.open|Design preview|127\.0\.0\.1/);
});

test('the guide stays in About with history and existing navigation guards',()=>{
  const h=navigation();h.state.cases=[{id:'saved'}];
  const event=h.event({target:{closest:()=>({href:'http://saqr.local/?view=about&section=agents&agent=research&mode=architecture',hasAttribute:name=>name==='data-agent-guide'})}});
  h.handleIntroductionGo(event);
  assert.equal(h.state.page,'about');assert.equal(h.state.agentGuide.group,'research');assert.equal(h.state.agentGuide.mode,'architecture');
  assert.match(h.nodes['introduction-workspace'].innerHTML,/2A\. Word search · BM25/);assert.deepEqual(h.calls,['about','push']);assert.equal(h.state.cases[0].id,'saved');
  for(const flag of ['dirty','busy']){const blocked=navigation();blocked.state[flag]=true;blocked.openIntroduction(true,{group:'research',mode:'architecture'});assert.equal(blocked.state.agentGuide,null);assert.deepEqual(blocked.calls,[]);}
  h.openIntroduction();assert.equal(h.state.agentGuide,null);assert.match(h.nodes['introduction-workspace'].innerHTML,/Go to Command/);
});

test('the moon saves the existing appearance preference and synchronizes shared controls', async () => {
  const h=navigation();const button=h.nodes['introduction-theme'];
  await h.toggleWorkspaceAppearance(button);
  assert.equal(h.state.preferences.values.appearance,'dark');
  assert.equal(h.root.dataset.appearance,'dark');
  assert.equal(button.attributes['aria-label'],'Use light appearance');
  assert.equal(button.attributes['aria-pressed'],'true');
  assert.equal(button.disabled,false);assert.equal(h.state.busy,false);
  assert.equal(h.calls.length,2);assert.equal(h.calls[0].appearance,'dark');assert.equal(h.calls[1],'dark');
  await h.toggleWorkspaceAppearance(button);
  assert.equal(h.state.preferences.values.appearance,'light');
  assert.equal(button.attributes['aria-pressed'],'false');
});

test('a failed appearance save retains the current theme and releases the moon control', async () => {
  const h=navigation({updatePreferences:()=>{throw new Error('offline');}});
  const button=h.nodes['introduction-theme'];await h.toggleWorkspaceAppearance(button);
  assert.equal(h.root.dataset.appearance,'light');assert.equal(button.attributes['aria-pressed'],'false');
  assert.equal(button.disabled,false);assert.equal(h.state.busy,false);
  assert.match(h.nodes.toast.textContent,/previous choice is retained/);
  assert.equal(h.calls.length,1);
});

test('the moon does not change preferences during busy work or unsaved edits', async () => {
  for(const flag of ['busy','dirty']) {
    const h=navigation();h.state[flag]=true;await h.toggleWorkspaceAppearance(h.nodes['introduction-theme']);
    assert.equal(h.root.dataset.appearance,'light');assert.deepEqual(h.calls,[]);
  }
});
