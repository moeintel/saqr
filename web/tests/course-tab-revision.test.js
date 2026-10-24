import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
import test from 'node:test';
import assert from 'node:assert/strict';

import {createHash} from 'node:crypto';
import vm from 'node:vm';

const readFileSync=historicalSnapshot('readBeforeNlpFeedback');
const root=new URL('../../',import.meta.url);
const app=new URL('web/src/ai-project/',root);
const gov=new URL('docs/governance/implementation/academic-production-tab-sync-2026-10-19/',root);
const read=(path,base=root)=>readFileSync(new URL(path,base),'utf8');
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
function loadWorkspace(workspace=read('project-workspace.js',app),catalogSource=read('project-data.js',app),productionSource=read('sourcing-production-data.js',app)){
  const context=vm.createContext({window:{},URL,URLSearchParams,location:{href:'http://saqr.local/src/ai-project/index.html',search:''}});
  vm.runInContext(catalogSource,context);
  vm.runInContext(productionSource,context);
  context.window.matchMedia=()=>({matches:true});
  context.window.MAAI_PROJECT_PRESENTATION={completeProposal:()=>'',proposalContents:()=>''};
  context.window.MAAI_SOURCING_APPENDIX={render:()=>'',contents:()=>''};
  vm.runInContext(workspace,context);
  const catalog=context.window.MAAI_PROJECTS;
  return {context,catalog,idea:catalog.ideas.find(i=>i.slug===catalog.projectFocus.id&&i.collection==='current'),workspace:context.window.MAAI_PROJECT_WORKSPACE,production:context.window.MAAI_PRODUCTION_PROPOSAL};
}
const plain=s=>s.replace(/<[^>]*>/g,' ').replace(/\s+/g,' ').trim();

test('all eleven Production sections preserve the approved review wording and source provenance',()=>{
  const {production,idea}=loadWorkspace();
  const source=read(production.source,app);
  assert.equal(hash(source),production.sourceHash);
  const canonical=JSON.parse(source);
  assert.equal(JSON.stringify(production.sections),JSON.stringify(canonical.sections));
  assert.equal(idea.courses.production.question,canonical.courseQuestion);
  const review=read(canonical.sourceReview);
  const article=review.match(/<article\b[\s\S]*?<\/article>/)[0];
  assert.equal(hash(article),canonical.sourceReviewArticleSha256);
  const sections=[...article.matchAll(/<section class="proposal-section" id="section-(\d+)"[\s\S]*?<\/section>/g)];
  assert.equal(sections.length,11);assert.equal(production.sections.length,11);
  for(const [index,match] of sections.entries()){
    const body=match[0].replace(/^<section[^>]*>\s*(?:<div class="section-title">[\s\S]*?<\/div>|<p class="eyebrow">[\s\S]*?<\/p><h2>[\s\S]*?<\/h2>)/,'').replace(/<\/section>$/,'');
    assert.equal(plain(production.sections[index].html),plain(body),`Section ${index+1}`);
  }
});

test('the actual Production renderer exposes every revised section without compact replacement',()=>{
  const {workspace,production}=loadWorkspace();
  const html=workspace.render({section:'production-proposal'});
  assert.match(html,/data-production-revised-draft/);
  for(const section of production.sections){
    assert.ok(html.includes(`id="production-proposal-section-${section.number}"`));
    assert.ok(html.includes(section.html));
  }
  assert.ok(html.includes(production.courseQuestion));
  assert.ok(html.includes(production.referencesHtml));
  assert.match(html,/PREVIOUS PDF/);
});

test('Academic plan adopts the course question while preserving its NLP and capstone content',()=>{
  const {workspace,idea,production}=loadWorkspace();
  const old=loadWorkspace(read('before/web/src/ai-project/project-workspace.js',gov),read('before/web/src/ai-project/project-data.js',gov));
  const prior=old.workspace.academicPlan(old.idea);
  const current=workspace.academicPlan(idea);
  const section=(plan,n)=>{
    const start=plan.blocks.findIndex(b=>b.kind==='heading'&&b.level===2&&b.text.startsWith(n+'.'));
    const end=plan.blocks.findIndex((b,i)=>i>start&&b.kind==='heading'&&b.level===2);
    return JSON.stringify(plan.blocks.slice(start,end<0?undefined:end));
  };
  assert.equal(section(current,2),section(prior,2));
  assert.equal(section(current,4),section(prior,4));
  assert.equal(JSON.stringify(current.journey.nlp),JSON.stringify(prior.journey.nlp));
  assert.equal(JSON.stringify(current.journey.capstone),JSON.stringify(prior.journey.capstone));
  assert.ok(section(current,3).includes(production.courseQuestion));
  assert.match(section(current,3),/240 main runs/);
  assert.match(section(current,3),/real-model calls/);
});

test('archived master, NLP, appendix, research boundaries and export bytes remain unchanged',()=>{
  const {idea}=loadWorkspace();
  const original=JSON.parse(read('PROTECTED_OBJECTS.json',gov));
  const canonical=JSON.parse(read('PROJECTS/IDEAS/harness-executive-control/project.json',app));
  const prior=loadWorkspace(undefined,read('before/web/src/ai-project/project-data.js',gov)).idea;
  for(const key of ['question','research','sources','appliedFraming']){
    assert.equal(JSON.stringify(canonical[key]),JSON.stringify(original[key]),key+' canonical');
    assert.equal(JSON.stringify(idea[key]),JSON.stringify(prior[key]),key+' bundle');
  }
  assert.equal(JSON.stringify(canonical.courses.nlp),JSON.stringify(original.nlpCourse));
  assert.equal(JSON.stringify(canonical.courses.capstone),JSON.stringify(original.capstoneCourse));
  assert.equal(JSON.stringify(idea.courses.nlp),JSON.stringify(prior.courses.nlp));
  assert.equal(JSON.stringify(idea.courses.capstone),JSON.stringify(prior.courses.capstone));
  assert.equal(JSON.stringify(idea.proposal.editorial.nlpSubmission),JSON.stringify(original.nlpSubmission));
  const adopted=JSON.parse(read('docs/governance/implementation/master-v2-adoption-2026-10-19/APPROVED_CHANGED_FILES.json'));
  Object.assign(adopted,JSON.parse(read('docs/governance/implementation/master-v2.1-manzoor-adoption-2026-10-19/APPROVED_CHANGED_FILES.json')));
  Object.assign(adopted,JSON.parse(read('docs/governance/implementation/ai-project-consolidation-2026-10-20/APPROVED_CHANGED_FILES.json')));
  Object.assign(adopted,JSON.parse(read('docs/governance/implementation/master-v2.2-clarifications-2026-10-20/APPROVED_CHANGED_FILES.json')));
  Object.assign(adopted,JSON.parse(read('docs/governance/implementation/master-v2.3-evidence-feasibility-2026-10-20/APPROVED_CHANGED_FILES.json')));
  Object.assign(adopted,JSON.parse(read('docs/governance/implementation/master-v2.4-editorial-adoption-2026-10-20/APPROVED_CHANGED_FILES.json')));
  Object.assign(adopted,JSON.parse(read('docs/governance/implementation/master-v2.5-simple-example-2026-10-20/APPROVED_CHANGED_FILES.json')));
  Object.assign(adopted,JSON.parse(read('docs/governance/implementation/master-v2.6-course-adoption-2026-10-23/APPROVED_CHANGED_FILES.json')));
  Object.assign(adopted,JSON.parse(read('docs/governance/implementation/production-v2.6-alignment-2026-10-23/APPROVED_CHANGED_FILES.json')));
  for(const [path,digest] of Object.entries(JSON.parse(read('PROTECTED_FILES.json',gov))))assert.equal(hash(readFileSync(new URL(path,root))),adopted[path]||digest,path);
});

test('the previous eleven-section course draft remains tied to its exact original review',()=>{
  const canonical=JSON.parse(read('PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json',app));
  const article=read('docs/reviews/2026-10-19-ai-in-production-revision/index.html').match(/<article\b[\s\S]*?<\/article>/)[0];
  assert.equal(hash(article),canonical.sourceReviewArticleSha256);
  const sections=[...article.matchAll(/<section class="proposal-section" id="section-(\d+)"[\s\S]*?<\/section>/g)];
  assert.equal(sections.length,11);
  for(const [index,match] of sections.entries()){
    const body=match[0].replace(/^<section[^>]*>\s*<div class="section-title">[\s\S]*?<\/div>/,'').replace(/<\/section>$/,'');
    assert.equal(plain(canonical.sections[index].html),plain(body),'Historical section '+(index+1));
  }
});
