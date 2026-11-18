import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
import test from 'node:test';
import assert from 'node:assert/strict';

import {createHash} from 'node:crypto';
import {readFileSync as readCurrent} from 'node:fs';

import vm from 'node:vm';
const readFileSync=historicalSnapshot('readBeforeCourseRuntime');
const readBeforeCourseAudit=historicalSnapshot('readBeforeCourseAudit');
const root=new URL('../../',import.meta.url);
const gov=new URL('docs/governance/implementation/applied-nlp-feedback-adoption-2026-10-24/',root);
const scope=JSON.parse(readFileSync(new URL('SCOPE.json',gov),'utf8'));
const read=(name,base=root)=>readFileSync(new URL(name,base));
const json=(name,base=root)=>JSON.parse(read(name,base));
const hash=x=>createHash('sha256').update(x).digest('hex');
const project='web/src/ai-project/PROJECTS/IDEAS/harness-executive-control/project.json';
function catalogue(base){const context=vm.createContext({window:{}});vm.runInContext(read('web/src/ai-project/project-data.js',base).toString(),context);return JSON.parse(JSON.stringify(context.window.MAAI_PROJECTS));}

test('NLP adoption has exact preserved predecessors and bounded current successors',()=>{
  assert.equal(scope.request,'fix all');
  for(const [name,entry] of Object.entries(scope.files)){
    assert.equal(hash(readBeforeCourseAudit(new URL(name,root))),entry.after,name+' exact adopted snapshot');
    assert.equal(hash(read('before/'+name,gov)),entry.before,name+' predecessor');
  }
  for(const [name,digest] of Object.entries(scope.protected))assert.equal(hash(read(name)),digest,name+' protected');
});

test('only the NLP submission changes in both project representations',()=>{
  const current=json(project),before=json('before/'+project,gov);
  const proposal=current.proposal.editorial.nlpSubmission;
  assert.deepEqual(proposal.sections,json('docs/reviews/2026-10-24-applied-nlp-feedback/proposal-draft.json').sections);
  current.proposal.editorial.nlpSubmission=before.proposal.editorial.nlpSubmission;
  assert.deepEqual(current,before);
  const now=catalogue(root),old=catalogue(new URL('before/',gov));
  const find=data=>data.ideas.find(p=>p.slug==='harness-executive-control'&&p.collection==='current');
  assert.deepEqual(find(now).proposal.editorial.nlpSubmission,proposal);
  find(now).proposal.editorial.nlpSubmission=find(old).proposal.editorial.nlpSubmission;
  assert.deepEqual(now,old);
  assert.equal(proposal.sections.length,5);
  assert.equal(proposal.sections.reduce((n,s)=>n+s.paragraphs.length,0),12);
  const text=proposal.sections.flatMap(s=>s.paragraphs).join(' ');
  assert.match(text,/IFM\/K2-Horizon-375B-A23B/);
  assert.doesNotMatch(text,/K2-Horizon-7B/);
});

test('approved NLP text, preview, protocol and both PDF copies agree',()=>{
  const proposal=json(project).proposal.editorial.nlpSubmission;
  const markdown=read('docs/assessments/applied_nlp/proposal-draft.md').toString();
  const page=read('docs/reviews/2026-10-24-applied-nlp-feedback/index.html').toString();
  for(const section of proposal.sections)for(const p of section.paragraphs){assert.ok(markdown.includes(p));assert.ok(page.includes(p));}
  const pdf=json('PDF_VERIFICATION.json',gov);
  assert.equal(pdf.pages,2);assert.equal(pdf.body_paragraphs_verified,12);assert.equal(pdf.headings_verified,5);
  for(const name of ['docs/exports/autonomous_sourcing_applied_nlp_proposal_mohammad_abujafar.pdf','web/src/ai-project/proposal-pdfs/harness-executive-control-nlp.pdf'])assert.equal(hash(read(name)),pdf.sha256);
  assert.deepEqual(json('evaluations/nlp/protocol.json'),json('docs/reviews/2026-10-24-applied-nlp-feedback/study-protocol-draft.json'));
});

test('the current MAAI7601 reader, proposal and protocol agree on the R6 scope',()=>{
  const current=name=>readCurrent(new URL(name,root),'utf8');
  const proposal=JSON.parse(current(project)).proposal.editorial.nlpSubmission;
  const markdown=current('docs/assessments/applied_nlp/proposal-draft.md');
  const protocol=JSON.parse(current('evaluations/nlp/protocol.json'));
  const context=vm.createContext({window:{}});
  vm.runInContext(current('web/src/ai-project/project-data.js'),context);
  const idea=context.window.MAAI_PROJECTS.ideas.find(p=>p.slug==='harness-executive-control'&&p.collection==='current');
  assert.deepEqual(JSON.parse(JSON.stringify(idea.proposal.editorial.nlpSubmission)),proposal);
  for(const section of proposal.sections)for(const p of section.paragraphs)assert.ok(markdown.includes(p));
  assert.match(markdown,/R6 Scholar.*Abu Dhabi/);
  assert.doesNotMatch(markdown,/Dubai event.photography/i);
  assert.equal(protocol.geography.benchmark_scope.service,'R6 Scholar robot arms');
  assert.deepEqual(protocol.retrieval,json('evaluations/nlp/protocol.json').retrieval);
});
