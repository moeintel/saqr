import {renderWorkspaceNavigation,renderWorkspaceHeader,workspaceHeading,syncWorkspaceHeader,currentCaseView} from '../src/components/workspace-shell.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {renderWorkspaceControls,syncWorkspaceControls,bindWorkspaceControls} from '../src/components/workspace-controls.js';
import {renderIntroduction} from '../src/introduction.js';
import {renderPortfolioWorkspace} from '../src/portfolio.js';
import {renderSettingsCenter} from '../src/settings-center.js';
import {renderUsageWorkspace} from '../src/components/usage-analyst.js';
import {renderSourcingDesk} from '../src/cases/desk.js';

const principal = {display_name:'Moe <buyer>',roles:['buyer'],development:true};
const tick = () => new Promise(resolve=>setImmediate(resolve));
test('verified identity is escaped and sign out follows existing development restrictions',()=>{
  const html = renderWorkspaceControls({principal,appearance:'dark'});
  assert.match(html,/Moe &lt;buyer&gt;/);assert.doesNotMatch(html,/<buyer>|data-workspace-logout/);
  assert.match(html,/Use light appearance/);assert.match(html,/aria-pressed="true"/);
  assert.match(renderWorkspaceControls({principal:{...principal,development:false}}),/data-workspace-logout/);
  assert.doesNotMatch(renderWorkspaceControls(),/data-workspace-logout|Verified session/);
  assert.match(renderWorkspaceControls({project:true}),/id="project-appearance-trigger"/);
});

test('all page families offer the same controls without moving existing page actions',()=>{
  const options={principal,appearance:'dark'};
  const command=renderSourcingDesk([],{appearanceMarkup:renderWorkspaceControls(options)});
  const pages=[command,renderIntroduction(options),renderUsageWorkspace({...options,roles:[]}),renderSettingsCenter({...options,active:'personal',section:'appearance'}),...['cases','suppliers','quotations','knowledge'].map(page=>renderPortfolioWorkspace(page,{},options))];
  for (const content of pages) {
    assert.doesNotMatch(content,/data-workspace-theme|data-workspace-profile|data-workspace-appearance/);
    const html=renderWorkspaceHeader(options)+content;
    assert.equal((html.match(/data-workspace-theme\b/g)||[]).length,1);
    assert.equal((html.match(/data-workspace-profile\b/g)||[]).length,1);
    assert.equal((html.match(/data-workspace-appearance\b/g)||[]).length,1);
    assert.match(html,/data-workspace-theme[\s\S]*data-workspace-appearance[\s\S]*data-workspace-profile/);
    assert.doesNotMatch(html.slice(html.indexOf('class="workspace-profile-menu"')),/data-workspace-appearance/);
    for(const label of ['Profile &amp; start page','Settings','Appearance','About Saqr']) assert.ok(html.includes(label));
    assert.match(html,/Use light appearance/);
  }
  assert.match(command,/<h2 class="command-section-title" id="command-cases-heading">Your cases <span class="count">0<\/span><\/h2>/);
  assert.doesNotMatch(command,/<header class="command-welcome">/);
  assert.match(pages[3],/Refresh current Settings records/);
  assert.match(pages[4],/Search saved sourcing records/);
  const index=readFileSync(new URL('../src/index.html',import.meta.url),'utf8');
  assert.match(index,/id="workspace-header"/);assert.match(index,/id="more-actions"/);
});

function controlsHarness(callbacks={}) {
  const listeners={},calls=[],root={addEventListener(type,fn){(listeners[type]??=[]).push(fn);},querySelectorAll:()=>[theme]};
  let focused=null;
  const item=(attrs={})=>({attrs,dataset:{},isConnected:true,attributes:{},innerHTML:'',
    hasAttribute(key){return key in this.attrs;},setAttribute(key,value){this.attributes[key]=value;},
    matches(selector){return selector==='a[role="menuitem"]'&&'href' in this.attrs;},
    closest(selector){return selector==='.workspace-profile'?(this===appearance||this===theme?null:profile):selector.includes(Object.keys(this.attrs)[0])?this:null;},
    focus(){focused=this;},click(){this.clicked=true;},
  });
  const trigger=item({'data-workspace-profile':''}),theme=item({'data-workspace-theme':''});
  const appearance=item({'data-workspace-appearance':''});
  const destination=item({'data-workspace-destination':'','href':'/?view=about'});destination.dataset.workspaceDestination='about';
  const documentItem=item({'data-workspace-document':''});
  const items=[destination,documentItem];
  const menu={hidden:true,querySelectorAll:()=>items,contains:t=>items.includes(t)};
  const profile={querySelector:selector=>selector==='[role="menu"]'?menu:trigger,contains:t=>t===trigger||items.includes(t)};
  trigger.parentElement=profile;
  const h=bindWorkspaceControls({root,onTheme:()=>calls.push('theme'),onAppearance:anchor=>calls.push(anchor),onNavigate:id=>calls.push(id),onError:error=>calls.push(error.message),...callbacks});
  const fire=(type,target,extra={})=>{
    const event={target,button:0,preventDefault(){this.defaultPrevented=true;},...extra};
    for(const fn of listeners[type]||[])fn(event);return event;
  };
  return {root,h,trigger,theme,menu,items,appearance,destination,documentItem,calls,fire,focused:()=>focused};
}

test('menu keyboard navigation wraps, Escape returns focus and outside clicks close it',()=>{
  const h=controlsHarness();
  h.fire('keydown',h.trigger,{key:'ArrowUp'});assert.equal(h.menu.hidden,false);assert.equal(h.focused(),h.items.at(-1));
  h.fire('keydown',h.items.at(-1),{key:'ArrowDown'});assert.equal(h.focused(),h.items[0]);
  h.fire('keydown',h.items[0],{key:'End'});assert.equal(h.focused(),h.items.at(-1));
  h.fire('keydown',h.items.at(-1),{key:'Home'});assert.equal(h.focused(),h.items[0]);
  h.fire('keydown',h.items[0],{key:'Escape'});assert.equal(h.menu.hidden,true);assert.equal(h.focused(),h.trigger);
  h.fire('click',h.trigger);h.fire('click',{closest:()=>null});assert.equal(h.menu.hidden,true);
  h.fire('click',h.trigger);h.fire('keydown',h.items[0],{key:'Tab'});assert.equal(h.menu.hidden,true);
});

test('modified links stay native; ordinary links use guarded application navigation',async()=>{
  const h=controlsHarness();
  for(const modifier of [{metaKey:true},{ctrlKey:true},{shiftKey:true},{altKey:true},{button:1}]) assert.equal(h.fire('click',h.destination,modifier).defaultPrevented,undefined);
  await tick();assert.deepEqual(h.calls,[]);
  assert.equal(h.fire('click',h.destination).defaultPrevented,true);await tick();assert.deepEqual(h.calls,['about']);
  h.fire('click',h.trigger);h.fire('keydown',h.destination,{key:' '});assert.equal(h.destination.clicked,true);
});

test('appearance anchors to its direct header control and callback failures remain bounded',async()=>{
  const h=controlsHarness({onTheme:()=>{throw new Error('save failed');}});
  h.fire('click',h.trigger);h.fire('click',h.appearance);await tick();assert.equal(h.menu.hidden,true);assert.equal(h.calls[0],h.appearance);
  h.fire('click',h.theme);await tick();assert.equal(h.calls[1],'save failed');
  syncWorkspaceControls(h.root,'dark');assert.equal(h.theme.attributes['aria-pressed'],'true');assert.match(h.theme.innerHTML,/<circle/);
  syncWorkspaceControls(h.root,'light');assert.equal(h.theme.attributes['aria-label'],'Use dark appearance');
});

test('the profile menu closes before the independent document dialog opens',async()=>{
  let opened=false;const h=controlsHarness({onDocumentAppearance:()=>{assert.equal(h.menu.hidden,true);opened=true;}});
  h.fire('click',h.trigger);h.fire('click',h.documentItem);await tick();assert.equal(opened,true);
});

function projectThemeHarness(updatePreferences,storageFails=false) {
  const cache={'saqr.workspaceAppearance.v1':JSON.stringify({palette:'slate-mandarin',logo:'large',appearance:'system',swapped:true}), 'saqr.visualProfile':JSON.stringify({style:'editorial',appearance:'light'}), 'saqr.projectAppearance.v1':'document-sentinel'};
  const button={disabled:false},root={dataset:{shellAppearance:'light',appearance:'dark',crispStyle:'command'}},notices=[],patches=[];
  const ctx={shellThemeSaving:false,controlsHost:{querySelectorAll:()=>[button]},shellRoot:root,controlsNotice:message=>notices.push(message),syncWorkspaceControls:()=>{},refreshShell:()=>{},localStorage:{getItem:key=>cache[key],setItem(key,value){if(storageFails)throw Error('unavailable');cache[key]=value;}},api:{updatePreferences:async patch=>{patches.push(patch);return updatePreferences(patch);}}};
  const source=readFileSync(new URL('../src/ai-project/boot.js',import.meta.url),'utf8');
  const fn=source.slice(source.indexOf('async function toggleShellAppearance()'),source.indexOf('\nrefreshShell();',source.indexOf('async function toggleShellAppearance()')));
  vm.runInNewContext(fn+'\nthis.toggle=toggleShellAppearance;',ctx);
  return {...ctx,cache,button,root,notices,patches};
}
test('AI project moon persists only workspace appearance and preserves document style and palette',async()=>{
  let release;const h=projectThemeHarness(async()=>{await new Promise(r=>release=r);return {values:{visual_style:'editorial',appearance:'dark'}};});
  const pending=h.toggle();assert.equal(h.button.disabled,true);await h.toggle();assert.equal(h.patches.length,1);
  release();await pending;assert.equal(h.button.disabled,false);assert.deepEqual({...h.patches[0]},{appearance:'dark'});
  const extra=JSON.parse(h.cache['saqr.workspaceAppearance.v1']);assert.equal(extra.palette,'slate-mandarin');assert.equal(extra.logo,'large');assert.equal(extra.swapped,true);assert.equal(extra.appearance,'dark');
  assert.equal(h.root.dataset.shellAppearance,'dark');assert.equal(h.root.dataset.appearance,'dark');assert.equal(h.root.dataset.crispStyle,'command');assert.equal(h.cache['saqr.projectAppearance.v1'],'document-sentinel');
});
test('AI project save failure retains the prior theme; storage failure still reports a saved server preference',async()=>{
  const failed=projectThemeHarness(async()=>{throw Error('offline');});const before={...failed.cache};await failed.toggle();assert.equal(failed.root.dataset.shellAppearance,'light');assert.deepEqual(failed.cache,before);assert.equal(failed.button.disabled,false);assert.match(failed.notices.at(-1),/previous choice is retained/);
  const unavailable=projectThemeHarness(async()=>({values:{visual_style:'editorial',appearance:'dark'}}),true);await unavailable.toggle();assert.equal(unavailable.root.dataset.shellAppearance,'dark');assert.equal(unavailable.root.dataset.crispStyle,'command');assert.match(unavailable.notices.at(-1),/Browser storage is unavailable/);
});

test('the root appearance preference is never treated as a clicked Appearance button',async()=>{
 const h=controlsHarness();
 // The html element carries data-workspace-appearance="light" for theming.
 const rootPreference={closest:selector=>/(?:^|,)\[data-workspace-appearance\]/.test(selector)?rootPreference:null,hasAttribute:key=>key==='data-workspace-appearance'};
 h.fire('click',rootPreference);await tick();assert.deepEqual(h.calls,[]);
 h.fire('click',h.appearance);await tick();assert.equal(h.calls[0],h.appearance);
});
