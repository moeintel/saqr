import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
import test from 'node:test';
import assert from 'node:assert/strict';

import {createHash} from 'node:crypto';
import vm from 'node:vm';
import {agentGuide} from '../src/agents/guide-content.js';
import {renderAgentGuide,resolveAgentGuide,agentGuideUrl} from '../src/agents/guide-view.js';
import {renderIntroduction} from '../src/about-view.js';
import {renderSettingsCenter} from '../src/settings-center.js';
import {workspaceHeading} from '../src/components/workspace-shell.js';

const readFileSync=historicalSnapshot('readBeforeCourseMap');
const root=new URL('../../',import.meta.url);
const read=name=>readFileSync(new URL(name,root));
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');

test('all twelve views are native read-only content with distinct responsibilities and semantic headings',()=>{
  for(const group of Object.keys(agentGuide))for(const mode of ['explanation','architecture']){
    const html=renderIntroduction({guide:{group,mode}});
    assert.ok(html.includes(agentGuide[group].title.replaceAll('&','&amp;')),group);
    assert.doesNotMatch(html,/<iframe|<script|<form|target="_blank"|data-settings-action|51283|five-agents-concepts/);
    assert.equal((html.match(/aria-current="page"/g)||[]).length,['research','qualification'].includes(group)?3:2);
    assert.match(html,/The buyer decides/);assert.match(html,/What is built and what remains/);
    const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);assert.equal(new Set(ids).size,ids.length);
    for(const ref of [...html.matchAll(/aria-(?:labelledby|describedby)="([^"]+)"/g)].flatMap(m=>m[1].split(' ')))assert.ok(ids.includes(ref),ref);
    const levels=[...html.matchAll(/<h([2-6])\b/g)].map(m=>Number(m[1]));assert.equal(levels[0],2);
    for(let i=1;i<levels.length;i++)assert.ok(levels[i]<=levels[i-1]+1,group+' heading levels');
    assert.equal((html.match(/<figure\b/g)||[]).length,mode==='architecture'?1:0);
    if(mode==='architecture'){assert.match(html,/<ol class="agent-guide-stages">/);assert.match(html,/<figcaption/);assert.match(html,/When work returns/);}
  }
  assert.match(renderAgentGuide({group:'qualification'}),/Pass, fail or unknown/);
  const outreach=renderAgentGuide({group:'outreach'});
  assert.match(outreach,/Sandbox is the default/);
  assert.match(outreach,/Real mail account\/service qualification/);
  assert.match(outreach,/No award, contract acceptance, mandatory-requirement change/);
  assert.match(outreach,/No.*payment action is delegated/);
  assert.match(renderAgentGuide({group:'commercial'}),/same-currency comparisons/);
});

test('internal guide routes reject unrecognized groups and modes without allowing HTML or prototype keys',()=>{
  for(const value of ['__proto__','constructor','<img src=x onerror=bad()>','../../settings']){
    assert.deepEqual(resolveAgentGuide(new URLSearchParams({agent:value,mode:'bad'})),{group:'team',mode:'explanation'});
    assert.doesNotMatch(renderAgentGuide({group:value,mode:'bad'}),/onerror=bad/);
  }
  const route=new URL(agentGuideUrl('research','architecture'),'https://saqr.example');
  assert.equal(route.origin,'https://saqr.example');assert.equal(route.searchParams.get('view'),'about');assert.equal(route.searchParams.get('section'),'agents');
  assert.equal(workspaceHeading({page:'about',agentGuide:{group:'research',mode:'architecture'}}).title,'Four roles');
});

test('research architecture distinguishes permitted case checks from separately approved bulk collection',()=>{
  const html=renderAgentGuide({group:'research',mode:'architecture'});
  assert.equal((html.match(/class="agent-guide-branch agent-guide-branch-/g)||[]).length,2);
  const ordered=['1. Confirm and screen','2A. Word search · BM25','3. Combine results · RRF','4. Optional evidence ranking','5. Permitted public checks','6. Explain and review'];
  for(let i=1;i<ordered.length;i++)assert.ok(html.indexOf(ordered[i])>html.indexOf(ordered[i-1]));
  assert.match(html,/BM25\/off is the checked-in baseline/);
  assert.match(html,/current case permission and limits/);
  assert.match(html,/Separate bulk collection needs its own approval/);
  assert.match(html,/No new allowance/);
  assert.doesNotMatch(html,/Optional · Live collection disabled/);
  assert.match(html,/repeat affected checks/);assert.match(html,/Private supplier text and derived private names stay local/);
  assert.equal((html.match(/agent-guide-stage-check/g)||[]).length,1);assert.equal((html.match(/agent-guide-stage-optional/g)||[]).length,1);
  assert.match(html,/their placement does not imply simultaneous execution/);
});

test('shared Research and Qualification guides explain the implemented Money boundary in every view',()=>{
  for(const combined of [false,true])for(const mode of ['explanation','architecture']){
    const research=renderAgentGuide({group:'research',mode,combined});
    assert.match(research,/Money requirements remain Unknown in Research and never exclude a supplier/);
    assert.match(research,/does not confirm the supplier’s currency or price/);
    const qualification=renderAgentGuide({group:'qualification',mode,combined});
    assert.match(qualification,/exact amounts, currency and pricing basis/);
    assert.match(qualification,/comparison and tolerance/);
    assert.match(qualification,/complete retained source/);
    assert.match(qualification,/requirement and quotation versions/);
    assert.match(qualification,/a matching excerpt alone is insufficient/);
    assert.match(qualification,/Qualification, commercial comparability and buyer approval remain separate/);
    for(const html of [research,qualification])assert.match(html,/The buyer decides/);
  }
});

test('Settings shares the same architecture content while keeping existing role permissions',()=>{
  const allowed=renderSettingsCenter({section:'architecture',roles:['data_owner'],academic:{}});
  assert.ok(allowed.includes(renderAgentGuide({group:'team',mode:'architecture',headingLevel:3,combined:true})));
  for(const roles of [[],['buyer'],['operator'],['workspace_admin']]){
    const denied=renderSettingsCenter({section:'architecture',roles});assert.match(denied,/Permission required/);assert.doesNotMatch(denied,/agent-guide-title/);
  }
});

test('the project tile changes only its five-agent destination on every document route',()=>{
  const prior='docs/governance/implementation/native-five-agent-guide-2026-10-24/before/web/src/ai-project/project-workspace.js';
  function render(before,section){
    const context=vm.createContext({window:{matchMedia:()=>({matches:true})},URL,URLSearchParams,location:new URL('http://saqr.local/src/ai-project/index.html')});
    for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js'])vm.runInContext(read(before&&name==='project-workspace.js'?prior:'web/src/ai-project/'+name).toString(),context);
    return context.window.MAAI_PROJECT_WORKSPACE.render({section});
  }
  const old='href="http://127.0.0.1:51283/five-agents-concepts.html#team/explanation" target="_blank" rel="noopener" aria-label="Five-agent view (opens in a new tab)"';
  const current='href="/?view=about&amp;section=agents&amp;agent=team&amp;mode=explanation" aria-label="Five agents in Saqr"';
  for(const section of ['implementation','nlp-proposal','appendix','academic','production-proposal'])assert.equal(render(false,section),render(true,section).replace(old,current));
});

test('current adoption and preserved sources match exact approved identities and the locked diagram reference',()=>{
  const prefix='docs/governance/implementation/native-five-agent-guide-2026-10-24/';
  const scope=JSON.parse(read(prefix+'SCOPE.json'));
  for(const [file,hashes] of Object.entries(scope.files)){assert.equal(sha(read(file)),hashes.after,file);assert.equal(sha(read(prefix+'before/'+file)),hashes.before,file+' predecessor');}
  for(const [file,digest] of Object.entries(scope.new_files))assert.equal(sha(read(file)),digest,file);
  const lock=JSON.parse(read('docs/design/architecture-style/STYLE_LOCK.json'));
  for(const asset of Object.values(lock.approved_reference.assets))assert.equal(sha(read(asset.path)),asset.sha256);
  const baseline=JSON.parse(read('docs/reviews/2026-10-24-native-five-agent-guide/BASELINE.json'));
  assert.equal(sha(read('five-agents-concepts.html')),baseline.files['five-agents-concepts.html']);
  const css=read('web/src/agents/guide.css').toString();
  for(const color of ['#f3f0e8','#fbf9f4','#173b57','#742d3e','#d6d8d5','#eef2f5','#f4edef'])assert.ok(css.includes(color));
  assert.match(css,/font-size:30px/);assert.match(css,/grid-template-columns:repeat\(2,minmax\(0,1fr\)\)/);
  assert.match(css,/agent-guide-stages>li\{[^}]*border:0/);
  assert.match(css,/agent-guide h2[^}]*font-family:inherit/);
  const page=read('web/src/index.html').toString();assert.ok(page.indexOf('/src/agents/guide.css')>page.indexOf('/src/portfolio.css'));
});
