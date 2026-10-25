import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
import test from 'node:test';
import assert from 'node:assert/strict';

import {createHash} from 'node:crypto';
import vm from 'node:vm';
import {workspaceHeading} from '../src/components/workspace-shell.js';

const readFileSync=historicalSnapshot('readBeforeProjectMapLinks');
const root=new URL('../../',import.meta.url);
const app=new URL('web/src/ai-project/',root);
const record=new URL('docs/governance/implementation/ai-project-consolidation-2026-10-20/',root);
const read=(path,base=root)=>readFileSync(new URL(path,base),'utf8');
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
const alignment=new URL('docs/governance/implementation/production-v2.6-alignment-2026-10-23/',root);
function load(before=false,atConsolidation=false){
  const context=vm.createContext({window:{},URL,URLSearchParams,location:{href:'http://saqr.local/src/ai-project/index.html',pathname:'/src/ai-project/index.html',search:''}});
  for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js'])vm.runInContext(atConsolidation&&name==='sourcing-production-data.js'?read('before/web/src/ai-project/'+name,alignment):read(name,app),context);
  context.window.matchMedia=()=>({matches:true});
  vm.runInContext(before?read('before/web/src/ai-project/project-workspace.js',record):atConsolidation?read('before/web/src/ai-project/project-workspace.js',alignment):read('project-workspace.js',app),context);
  const catalog=context.window.MAAI_PROJECTS;
  return {context,workspace:context.window.MAAI_PROJECT_WORKSPACE,idea:catalog.ideas.find(i=>i.slug===catalog.projectFocus.id&&i.collection==='current')};
}
const primaryTabs=html=>[...html.matchAll(/<button type="button" role="tab" id="sourcing-tab-([^" ]+)"[^>]*>[\s\S]*?<strong>([^<]+)<\/strong><\/button>/g)].map(m=>({id:m[1],label:m[2],html:m[0]}));

test('the three primary tabs identify one main Production submission and its NLP study',()=>{
  const {workspace}=load();
  const html=workspace.render({section:'implementation'});
  assert.deepEqual(primaryTabs(html).map(t=>[t.id,t.label]),[
    ['implementation','Master Proposal · AI in Production'],['nlp-proposal','Applied NLP'],['appendix','Supporting']
  ]);
  assert.match(html,/AI in Production · Master v2.6 · Not submitted/);
  assert.match(workspace.render({section:'nlp-proposal'}),/Applied NLP · NLP study within Saqr · Not submitted/);
  assert.equal(workspaceHeading({page:'project'}).description,'Project Proposal / AI in Production · Applied NLP · Supporting · Five agents · Course map');
});

test('Supporting retains all three document routes and accessible primary selection on old links',()=>{
  const {workspace}=load();
  for(const route of ['appendix','academic','production-proposal']){
    assert.equal(workspace.sectionId(route),route);
    const html=workspace.render({section:route});
    const selected=primaryTabs(html).filter(t=>t.html.includes('aria-selected="true"'));
    assert.deepEqual(selected.map(t=>t.id),['appendix'],route);
    assert.ok(selected[0].html.includes(`aria-controls="sourcing-panel-${route}"`),route);
    const visible=html.match(new RegExp(`<section[^>]*id="sourcing-panel-${route}"[^>]*>`))[0];
    assert.ok(!visible.includes(' hidden'),route);
    for(const document of ['appendix','academic','production-proposal'])assert.ok(html.includes(`href="#view=projects&project=${document}" data-supporting-document="${document}"`));
    assert.doesNotMatch(html,/aria-labelledby="sourcing-tab-(academic|production-proposal)"/);
  }
  const historical=workspace.render({section:'production-proposal'});
  assert.match(historical,/Course companion aligned to Master v2.6/);
  assert.match(historical,/Read the preserved earlier course draft/);
  assert.match(historical,/data-supporting-document="implementation">Open Master Proposal/);
});

test('the Master, NLP, Academic plan and appendix bodies are identical to the approved previous reader',()=>{
  const before=load(true,true),current=load(false,true);
  assert.equal(JSON.stringify(current.workspace.academicPlan(current.idea)),JSON.stringify(before.workspace.academicPlan(before.idea)));
  assert.equal(current.context.window.MAAI_SOURCING_APPENDIX.render(),before.context.window.MAAI_SOURCING_APPENDIX.render());
  const oldHtml=before.workspace.render({section:'implementation'}),newHtml=current.workspace.render({section:'implementation'});
  for(const selector of ['data-complete-proposal','data-nlp-proposal-document','data-production-proposal-document']){
    const article=html=>html.match(new RegExp(`<article\\b[^>]*${selector}[^>]*>[\\s\\S]*?<\\/article>`))?.[0];
    assert.ok(article(oldHtml),selector);
    assert.equal(article(newHtml),article(oldHtml),selector);
  }
  const approved=JSON.parse(read('docs/governance/implementation/master-v2.2-clarifications-2026-10-20/APPROVED_CHANGED_FILES.json'));
  Object.assign(approved,JSON.parse(read('docs/governance/implementation/master-v2.3-evidence-feasibility-2026-10-20/APPROVED_CHANGED_FILES.json')));
  Object.assign(approved,JSON.parse(read('docs/governance/implementation/master-v2.4-editorial-adoption-2026-10-20/APPROVED_CHANGED_FILES.json')));
  Object.assign(approved,JSON.parse(read('docs/governance/implementation/master-v2.5-simple-example-2026-10-20/APPROVED_CHANGED_FILES.json')));
  Object.assign(approved,JSON.parse(read('docs/governance/implementation/master-v2.6-course-adoption-2026-10-23/APPROVED_CHANGED_FILES.json')));
  Object.assign(approved,JSON.parse(read('docs/governance/implementation/production-v2.6-alignment-2026-10-23/APPROVED_CHANGED_FILES.json')));
  for(const [path,digest] of Object.entries(JSON.parse(read('PROTECTED_FILES.json',record))))assert.equal(hash(readFileSync(new URL(path,root))),approved[path]||digest,path);
});

test('the historical course archive retains exact source bytes and its dated v2.1 replacement identity',()=>{
  const folder=new URL('docs/assessments/ai_in_production/archive/2026-10-19-course-draft/',root);
  const archive=JSON.parse(read('ARCHIVE.json',folder));
  for(const [copy,source] of Object.entries(archive.sourcePaths)){
    const changed=JSON.parse(read('APPROVED_SUCCESSORS.json',alignment)).successors;
    const expected=copy==='course-reader.json'?read('before/'+source,new URL('docs/governance/implementation/master-v2.2-clarifications-2026-10-20/',root)):changed[source]?read('before/'+source,alignment):read(source);
    assert.equal(read(copy,folder),expected);
    assert.equal(hash(readFileSync(new URL(copy,folder))),archive.hashes[copy]);
  }
  assert.equal(archive.replacedBy.path,'docs/reference/SAQR_MASTER_PROPOSAL_V2_1_2026-10-19.md');
  assert.equal(hash(readFileSync(new URL(archive.replacedBy.path,root))),archive.replacedBy.sha256);
  assert.equal(JSON.parse(read('web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_1_2026-10-19.json')).rerankingStatus,'planned');
});
