import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
import test from 'node:test';
import assert from 'node:assert/strict';

import {createHash} from 'node:crypto';
import vm from 'node:vm';

const readFileSync=historicalSnapshot('readBeforeProjectMapLinks');
const root=new URL('../../',import.meta.url);
const app=new URL('web/src/ai-project/',root);
const gov=new URL('docs/governance/implementation/master-v2-adoption-2026-10-19/',root);
const successor=new URL('docs/governance/implementation/master-v2.1-manzoor-adoption-2026-10-19/',root);
const read=(path,base=root)=>readFileSync(new URL(path,base),'utf8');
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
const same=(actual,expected,label)=>assert.equal(JSON.stringify(actual),JSON.stringify(expected),label);
function load({before=false,historical=false}={}){
  const context=vm.createContext({window:{},URL,URLSearchParams,location:{href:'http://saqr.local/src/ai-project/index.html',pathname:'/src/ai-project/index.html',search:''}});
  const source=file=>historical&&['project-data.js','project-workspace.js','project-presentation.js','sourcing-production-data.js'].includes(file)?read('before/web/src/ai-project/'+file,successor):before&&['project-data.js','project-workspace.js','project-presentation.js','sourcing-production-data.js'].includes(file)?read('before/web/src/ai-project/'+file,gov):read(file,app);
  for(const file of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js'])vm.runInContext(source(file),context);
  context.window.matchMedia=()=>({matches:true});
  vm.runInContext(source('project-workspace.js'),context);
  const catalog=context.window.MAAI_PROJECTS;
  return {context,idea:catalog.ideas.find(x=>x.slug===catalog.projectFocus.id&&x.collection==='current'),workspace:context.window.MAAI_PROJECT_WORKSPACE,production:context.window.MAAI_PRODUCTION_PROPOSAL};
}

test('the historical v2.0 reader and canonical Master preserve their approved thirteen sections',()=>{
  const lock=JSON.parse(read('docs/governance/reference-v2.0/SOURCE_LOCK.json'));
  const approved=JSON.parse(read('docs/reviews/2026-10-19-master-proposal-v2/master-proposal.json'));
  const source=read(lock.canonicalPath);
  assert.equal(hash(source),lock.canonicalSha256);
  const reader=JSON.parse(read(lock.readerProjection.path));
  assert.equal(hash(read(lock.readerProjection.path)),lock.readerProjection.sha256);
  same(reader.sections,approved.sections,'approved body');
  assert.equal(reader.referencesHtml,approved.referencesHtml);
  const {idea,workspace}=load({historical:true});
  same(idea.completeProposal.sections,approved.sections,'catalogue projection');
  assert.equal(idea.completeProposal.sourceHash,lock.canonicalSha256);
  assert.equal(idea.completeProposal.sourceMarkdown,source);
  const html=workspace.render({section:'implementation'});
  assert.match(html,/data-master-version="2.0"/);
  for(const section of approved.sections){
    assert.ok(html.includes(`id="proposal-section-${section.number}"`));
    const namespaced=section.html.replace(/\bid="([^"]+)"/g,'id="master-v2-$1"').replace(/href="#([^"]+)"/g,'href="#master-v2-$1"').replace(/href="\/docs\//g,`href="${new URL('docs/',idea.completeProposal.referenceBaseURL).href}`);
    assert.ok(html.includes(namespaced),'full section '+section.number);
  }
  assert.match(html,/Reranking remains planned in the approved proposal/);
  assert.match(html,/BM25 stays default\. Live operations remain disabled\./);
  assert.match(html,/Archived Master v1.10/);
  assert.match(html,/PREVIOUS PDF/);
  assert.match(html,/PREVIOUS PPT/);
  const embedded=load({historical:true});
  assert.match(embedded.context.window.MAAI_PROJECT_PRESENTATION.completeProposal(embedded.idea),/^<details class="project-complete-proposal"><summary>Read the active Master Proposal/);
});

test('v1.10 is archived without changing any original source or source-lock bytes',()=>{
  const archive=JSON.parse(read('docs/reference/archive/v1.10/ARCHIVE.json'));
  assert.equal(archive.status,'archived');
  for(const path of [archive.archiveCopy,archive.retainedVersionedPath,'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V1_10_2026-10-18.md'])assert.equal(hash(readFileSync(new URL(path,root))),archive.sha256,path);
  const protectedFiles=JSON.parse(read('PRESERVATION_BASELINE.json',gov));
  for(const path of ['docs/governance/reference-v1.10/SOURCE_LOCK.json','brand/BRAND_LOCK.json'])assert.equal(hash(readFileSync(new URL(path,root))),protectedFiles[path],path);
});

test('course bodies, academic learning rows and independent questions are unchanged',()=>{
  const old=load({before:true}),current=load({historical:true});
  same(current.workspace.academicPlan(current.idea),old.workspace.academicPlan(old.idea),'complete academic plan and provenance');
  for(const track of ['nlp','production','capstone'])same(current.idea.courses[track],old.idea.courses[track],track+' course');
  same(current.idea.proposal,old.idea.proposal,'assessment source objects');
  for(const key of ['question','research','sources','appliedFraming'])same(current.idea[key],old.idea[key],key);
  same(current.production.sections,old.production.sections,'all eleven Production sections');
  assert.equal(current.production.referencesHtml,old.production.referencesHtml.replaceAll('SAQR_MASTER_PROPOSAL_V1_10_2026-10-18.md','SAQR_MASTER_PROPOSAL_V2_0_2026-10-19.md').replaceAll('>Master Proposal v1.10</a>','>Master Proposal v2.0</a>'));
  // Shared header prose remains identical; the current reference/version notice is separate.
  assert.equal(JSON.stringify(current.idea.projectHeaderMetadata),JSON.stringify(Object.fromEntries([...old.idea.completeProposal.sourceMarkdown.matchAll(/^\*\*(Subtitle|Author|Date|Status):\*\*\s*(.+)$/gm)].map(([,key,value])=>[key,value.trim()]))));
  const originalCourse=read('before/docs/assessments/ai_in_production/proposal-draft.md',gov);
  assert.equal(read('before/docs/assessments/ai_in_production/proposal-draft.md',successor),originalCourse.replaceAll('SAQR_MASTER_PROPOSAL_V1_10_2026-10-18.md','SAQR_MASTER_PROPOSAL_V2_0_2026-10-19.md').replaceAll('[Master Proposal v1.10]','[Master Proposal v2.0]'));
});

test('header and rail styles, existing assets, appendix and exports retain their exact bytes',()=>{
  const baseline=JSON.parse(read('PRESERVATION_BASELINE.json',gov));
  const paths=Object.keys(baseline).filter(path=>path.startsWith('web/src/ai-project/'));
  assert.ok(paths.some(path=>path.endsWith('.pdf')));
  assert.ok(paths.some(path=>path.endsWith('.pptx')));
  assert.ok(paths.some(path=>path.includes('/assets/')));
  for(const path of paths)assert.equal(hash(readFileSync(new URL(path,root))),baseline[path],path);
});

test('preserved v2.0 Settings and reference metadata identify their dated authority',()=>{
  const lock=JSON.parse(read('docs/governance/reference-v2.0/SOURCE_LOCK.json'));
  const definition=read('before/web/src/settings-definition.js',successor);
  const original=read('before/web/src/settings-definition.js',gov);
  assert.equal(definition,original.replace('docs/reference/SAQR_MASTER_PROPOSAL_V1_10_2026-10-18.md',lock.canonicalPath).replace('16eacc789f7547433620938ef48d20e6fd747cbe28d9cbe8e0909812161128ab',lock.canonicalSha256));
  const {production}=load({historical:true});
  assert.equal(production.methodsReference.source,lock.canonicalPath);
  assert.equal(production.methodsReference.sha256,lock.canonicalSha256);
  assert.equal(production.methodsReference.previousReference.status,'archived; original method provenance retained');
  assert.match(read('before/AGENTS.md',successor),/reference-v2.0\/SOURCE_LOCK.json/);
  assert.match(read('before/docs/REPOSITORY_AUTHORITY.md',successor),/Current Master Proposal: `reference\/SAQR_MASTER_PROPOSAL_V2_0_2026-10-19.md`/);
  assert.match(read('before/README.md',successor),/Current authority: `docs\/reference\/SAQR_MASTER_PROPOSAL_V2_0_2026-10-19.md`/);
});

test('the preserved outreach concept changes only its Master source link and version label',()=>{
  const pages=html=>JSON.parse(html.match(/<script type="application\/json" id="concept-pages">([\s\S]*?)<\/script>/)[1]).pages;
  const original=pages(read('before/five-agents-concepts.html',gov))['outreach/explanation'].html;
  const current=pages(read('five-agents-concepts.html'))['outreach/explanation'].html;
  const expected=original.replace(/(<a\b[^>]*href="docs\/reference\/SAQR_MASTER_PROPOSAL_V1_10_2026-10-18.md"[^>]*>)(.*?)(<\/a>)/gs,(_,start,label,end)=>start.replace('SAQR_MASTER_PROPOSAL_V1_10_2026-10-18.md','SAQR_MASTER_PROPOSAL_V2_0_2026-10-19.md')+label.replace(/v1\.(?:9|10)\b/g,'v2.0')+end);
  assert.equal(current,expected);
});
