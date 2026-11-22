import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {workspaceLinks,renderWorkspaceNavigation,renderWorkspaceHeader,workspaceHeading,syncWorkspaceHeader,currentCaseView,requestHandoff,observeWorkspaceHeader} from '../src/components/workspace-shell.js';
import {settingsGroups,settingsPages} from '../src/settings-definition.js';
import {sourcingDeskHeading,renderSourcingDesk} from '../src/cases/desk.js';
import {renderSettingsCenter} from '../src/settings-center.js';
import {renderPortfolioWorkspace} from '../src/portfolio.js';
import {renderIntroduction} from '../src/introduction.js';
import {renderUsageWorkspace} from '../src/components/usage-analyst.js';
const read=path=>readFileSync(new URL('../src/'+path,import.meta.url),'utf8');
const cases=Array.from({length:8},(_,i)=>({id:`case-${i}`,title:`Recorded ${i}`,status:'active',supplier_count:i}));

test('main and project share the exact navigation labels, order and destinations',()=>{
 const main=renderWorkspaceNavigation(),project=renderWorkspaceNavigation({project:true});
 for(const [id,label,href] of workspaceLinks){
  assert.match(main,new RegExp(`<button[^>]+id="${id}"[^>]+aria-label="${label.replace('&','&')}"`));
  assert.ok(project.includes(`href="${href.replaceAll('&','&amp;')}"`));
  assert.match(project,new RegExp(`<a[^>]+id="${id}"`));
 }
 assert.deepEqual([...main.matchAll(/id="([^"]+-nav)"/g)].map(m=>m[1]),[...project.matchAll(/id="([^"]+-nav)"/g)].map(m=>m[1]));
 assert.ok(main.indexOf('id="settings-nav"')<main.indexOf('id="usage-analyst-nav"'));
 assert.doesNotMatch(main,/id="case-list"|id="case-count"|mobile-case-select|CURRENT CASES/);
 assert.doesNotMatch(project,/id="case-list"|id="case-count"/);
 assert.match(project,/id="load-demo" hidden/);assert.match(project,/Runtime status is not checked/);
});
test('one persistent header owns all global controls, with content actions retained locally',()=>{
 const shell=renderWorkspaceHeader({principal:{display_name:'Buyer'}});
 assert.equal((shell.match(/data-workspace-theme/g)||[]).length,1);
 for(const content of [renderSourcingDesk([]),renderIntroduction(),renderUsageWorkspace({roles:['buyer']}),renderSettingsCenter({section:'appearance'}),...['cases','suppliers','quotations','knowledge'].map(p=>renderPortfolioWorkspace(p))])assert.doesNotMatch(content,/data-workspace-theme|data-workspace-profile|<h1/);
 for(const path of ['index.html','ai-project/index.html']){const html=read(path);assert.equal((html.match(/id="workspace-header"/g)||[]).length,1);assert.equal((html.match(/id="workspace-navigation"/g)||[]).length,1);assert.match(html,/workspace-shell.css/);}
 assert.match(renderSourcingDesk([]),/<h2 class="command-section-title" id="command-cases-heading">Buyer actions<\/h2>/);
});
test('both workspace shells share the Strata display font for titles and section headings',()=>{
 const stylesheets=['index.html','ai-project/index.html'].map(path=>read(path).match(/href="([^"]+workspace-shell\.css[^"]*)"/)?.[1]);
 assert.ok(stylesheets[0]);
 assert.equal(stylesheets[0],stylesheets[1]);
 const css=read('components/workspace-shell.css');
 const asset=css.match(/@font-face\{font-family:Strata Display;src:url\('\/src\/([^']+)'\)/)?.[1];
 assert.ok(asset);
 assert.equal(readFileSync(new URL('../src/'+asset,import.meta.url)).toString('ascii',0,4),'wOFF');
 assert.match(css,/#workspace-header #workspace-title\{[^}]*Strata Display[^}]*text-transform:uppercase/);
 assert.match(css,/#workspace-content :is\([^{}]*\.command-section-title[^{}]*\)\s*\{[^}]*font-family:Strata Display[^}]*font-weight:700/);
});
test('all settings and specialist headings use the same header contract',()=>{
 for(const [id,def] of Object.entries(settingsPages)){
  const group=settingsGroups.find(g=>g.pages.includes(id));const h=workspaceHeading({page:'settings',settingsPage:id,settingsTab:group.id});assert.equal(h.title,'Settings');assert.equal(h.description,'Your workspace, connected services and research controls.');assert.equal(h.eyebrow,'Saqr / Settings');
 }
 for(const name of ['Sourcing Brief Agent','Market Research Agent','Qualification Agent','Outreach & Negotiation Agent','Commercial Intelligence Agent'])assert.equal(workspaceHeading({page:'case',agentName:name,current:{title:'Saved context'}}).title,name);
 assert.deepEqual(workspaceHeading({page:'desk'},sourcingDeskHeading([])),{
  eyebrow:'Saqr / Command',title:'Your sourcing command',description:'Work with a specialist, or let the Lead coordinate your case.'
 });
 assert.deepEqual(workspaceHeading({page:'suppliers'}),{
  eyebrow:'Saqr / Suppliers',title:'Saved supplier directory',description:'Search saved supplier details and see which records need review.'
 });
});
test('header updates only text, retaining controls and escaping titles through textContent',()=>{
 const nodes=Object.fromEntries(['workspace-eyebrow','workspace-title','workspace-description','workspace-header-controls'].map(id=>[id,{textContent:'before'}]));const controls=nodes['workspace-header-controls'];
 syncWorkspaceHeader({getElementById:id=>nodes[id]},{eyebrow:'Case',title:'<img onerror=bad()>',description:'& saved'});
 assert.equal(nodes['workspace-title'].textContent,'<img onerror=bad()>');assert.equal(nodes['workspace-description'].textContent,'& saved');assert.equal(nodes['workspace-header-controls'],controls);assert.equal(controls.textContent,'before');
});
test('current-case renderer shows every loaded case and retains selection',()=>{
 const before=JSON.stringify(cases),closed=currentCaseView(cases),open=currentCaseView(cases,{expanded:true,currentId:'case-6'});
 assert.equal(closed.count,8);assert.equal((closed.markup.match(/data-case=/g)||[]).length,8);assert.equal(closed.moreText,undefined);
 assert.equal((open.markup.match(/data-case=/g)||[]).length,8);assert.match(open.markup,/data-case="case-6"[^>]*aria-current="page"/);assert.equal(open.moreText,undefined);
 assert.equal(JSON.stringify(cases),before);assert.equal(currentCaseView(cases.slice(0,4)).count,4);
});
test('only the saved Command rail uses the current case handoff',()=>{
 assert.match(currentCaseView(cases,{compact:true}).markup,/data-command-handoff/);
 for(const options of [{},{compact:true,scenario:true},{compact:true,project:true}])
  assert.doesNotMatch(currentCaseView(cases,options).markup,/data-command-handoff/);
});
test('missing case data is explicit and saved titles and IDs remain inert in both shells',()=>{
 const unavailable=currentCaseView([],{error:'offline'});assert.equal(unavailable.count,'Unavailable');assert.match(unavailable.markup,/Saved cases unavailable/);assert.equal(currentCaseView([]).count,0);
 for(const project of [false,true]){const view=currentCaseView([{id:'bad"<id>',title:'<script>bad()</script>',status:'active'}],{project,error:'offline'});assert.equal(view.count,1);assert.match(view.markup,/Suppliers not reported/);assert.doesNotMatch(view.markup,/<script>|data-case="bad"/);if(project)assert.match(view.markup,/href="\/\?case=bad%22%3Cid%3E&amp;view=desk"/);}
});
test('new-request handoff opens only the existing dialog on the allowlisted empty Command route',()=>{
 for(const [url,expected] of [['view=desk&request=new',true],['view=desk&request=new&case=recorded',false],['view=settings&request=new',false],['view=desk&request=research',false],['request=new',false]])assert.equal(requestHandoff(new URLSearchParams(url)),expected);
 const source=read('app.js');assert.match(source,/if\(requestHandoff\(params\)&&!state.busy\)\s*openNewSourcing\(\)/);
});
test('measured header height uses workspace coordinates even when the header has its own fit',()=>{
 let height=117,callback;const observed=[],properties={};
 const workspace={currentCSSZoom:1},header={parentElement:workspace,getBoundingClientRect:()=>({height})};
 const app={style:{setProperty:(key,value)=>properties[key]=value}};
 const prior=globalThis.ResizeObserver;globalThis.ResizeObserver=class{constructor(fn){callback=fn;}observe(node){observed.push(node);}};
 try{
  observeWorkspaceHeader({getElementById:id=>id==='app'?app:header});
  assert.deepEqual(observed,[header,workspace]);
  assert.equal(properties['--workspace-header-height'],'117px');
  workspace.currentCSSZoom=.75;header.currentCSSZoom=.5;height=90;callback();
  assert.equal(properties['--workspace-header-height'],'120px');
 }finally{globalThis.ResizeObserver=prior;}
});
test('Settings keeps permissions and section search inside content while the outer sidebar stays mounted',()=>{
 const html=renderSettingsCenter({section:'appearance',roles:[]});assert.match(html,/settings-local-nav/);assert.match(html,/id="settings-search"/);assert.match(html,/Permission required/);assert.doesNotMatch(html,/data-sidebar-toggle|data-brand-home/);
 const css=read('components/workspace-shell.css');assert.match(css,/#workspace-navigation\{position:sticky;inset:auto;top:0;align-self:start/);assert.match(css,/settings-local-nav\{position:sticky;top:calc\(var\(--workspace-header-height\)/);assert.doesNotMatch(read('styles.css'),/data-settings-open="true"[^\n]*\.navigation/);
});
test('AI project loads the authenticated profile without sidebar cases and keeps document appearance independent',()=>{
 const boot=read('ai-project/boot.js');assert.match(boot,/if \(!session.authenticated\) return/);assert.equal((boot.match(/api.listCases\(/g)||[]).length,0);assert.doesNotMatch(boot,/api\.(?:start|research|createCase|sendMessage)/);assert.match(boot,/shellRoot.dataset.shellAppearance/);assert.doesNotMatch(boot,/shellRoot.dataset.appearance\s*=/);
 const css=read('components/workspace-shell.css');assert.match(css,/@media print\{#workspace-header,#workspace-navigation,\.project-contextbar\{display:none!important/);
});

test('project direct entry reads saved appearance without modifying independent document preferences',async()=>{
 const {default:vm}=await import('node:vm');const source=read('ai-project/boot.js'),start=source.indexOf('async function readWorkspaceProfile()'),end=source.indexOf('// Read signed-in identity once.',start);
 const saved={visual_style:'command',appearance:'dark',text_scale:'larger'},cache={'saqr.projectAppearance.v1':'document-sentinel'},notices=[];
 for(const fail of [false,true]){
  const ctx={verifiedProfile:null,api:{preferences:async()=>{if(fail)throw Error('offline');return {values:saved};}},localStorage:{setItem:(k,v)=>cache[k]=v},controlsNotice:s=>notices.push(s),refreshShell(){this.refreshed=true;}};
  vm.runInNewContext(source.slice(start,end)+'this.readProfile=readWorkspaceProfile;',ctx);await ctx.readProfile();
  if(fail){assert.equal(ctx.verifiedProfile,null);assert.match(notices.at(-1),/Cached appearance is retained/);}else{assert.equal(ctx.verifiedProfile,saved);assert.equal(JSON.parse(cache['saqr.visualProfile']).style,'command');assert.equal(cache['saqr.textScale'],'larger');}
  assert.equal(cache['saqr.projectAppearance.v1'],'document-sentinel');
 }
});


test('compact workspace information keeps native status and actions in a labelled popover',()=>{
 for(const project of [false,true]){
  const html=renderWorkspaceNavigation({project});
  assert.match(html,/<button[^>]*popovertarget="workspace-info"[^>]*aria-label="Workspace details"[^>]*><span aria-hidden="true">!<\/span>/);
  assert.match(html,/<section id="workspace-info"[^>]*popover aria-labelledby="workspace-info-heading"/);
  for(const id of ['runtime-status','session-status','load-demo']) assert.equal((html.match(new RegExp(`id="${id}"`,'g'))||[]).length,1);
  assert.match(html,/Commercial authority stays with you/);
  if(project) assert.match(html,/id="load-demo" hidden/);
 }
});

test('all working pages use the same fixed canvas and proportional fit',()=>{
 const css=read('components/workspace-shell.css');
 assert.match(css,/#app\.workspace-frame:not\(\.project-frame\) \{--workspace-canvas-width:1040px;--workspace-section-gap:32px\}/);
 assert.match(css,/inline-size:var\(--workspace-canvas-width,100%\)/);
 assert.match(css,/justify-self:center/);
 assert.doesNotMatch(css,/#app\.workspace-frame:not\(\.project-frame\):has/);
 assert.match(css,/min-inline-size:var\(--workspace-canvas-width,0px\)/);
 assert.match(css,/--workspace-fit:clamp\(0.01,\(100cqi - var\(--sidebar-width\)\) \/ var\(--workspace-canvas-width,1px\),1\)/);
 assert.match(css,/zoom:var\(--workspace-fit\)/);
 assert.doesNotMatch(css,/--workspace-min-width/);
});
