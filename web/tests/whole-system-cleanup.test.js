import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync,readdirSync} from 'node:fs';

import {createHash} from 'node:crypto';
import vm from 'node:vm';
const readFileSync=historicalSnapshot('readBeforeProjectMapLinks');
const root=new URL('../../',import.meta.url);
const review=new URL('docs/reviews/2026-10-23-whole-system-audit/',root);
const read=(p,base=root)=>readFileSync(new URL(p,base),'utf8');
const json=(p,base=root)=>JSON.parse(read(p,base));
const hash=v=>createHash('sha256').update(v).digest('hex');
const changes=json('changes.json',review);
const scope=json('scope.json',review);
const before=new URL('docs/archive/2026-10-23-before-whole-system-cleanup/',root);
const app='web/src/ai-project/';

test('preserved cleanup baseline is exact and every replaced source keeps its original bytes',()=>{
  for(const c of changes){
    if(c.after)assert.equal(hash(readFileSync(new URL(c.path,root))),c.after,c.path);
    else assert.equal(existsSync(new URL(c.path,root)),false,c.path);
    if(c.before){
      assert.equal(scope.preservation[c.path].sha256,c.before,c.path);
      assert.equal(hash(readFileSync(new URL(scope.preservation[c.path].archivedPath,root))),c.before,c.path);
    }
  }
});

test('Master, exports, course mappings and saved-choice controllers retain exact bytes',()=>{
  const permitted=new Map(changes.filter(c=>c.after).map(c=>[c.path,c.after]));
  for(const f of json('BASELINE.json',review).files){
    const change=changes.find(c=>c.path===f.path);
    if(change?.operation==='remove')assert.equal(existsSync(new URL(f.path,root)),false,f.path);
    else assert.equal(hash(readFileSync(new URL(f.path,root))),change?.after||f.sha256,f.path);
  }
  for(const [p,d] of Object.entries(json('PROTECTED.json',review)))assert.equal(hash(readFileSync(new URL(p,root))),permitted.get(p)||d,p);
  const trace=json('docs/reviews/2026-10-23-course-plan-self-audit/traceability-98.json');
  const rows=json('docs/reviews/2026-10-22-combined-course-plan/combined-map.json').rows;
  assert.equal(rows.length,98);assert.deepEqual(trace.map(r=>r.id),rows.map(r=>r.id));
  for(const [i,r] of rows.entries())assert.equal(r.fields.choice,trace[i].mappedChoice);
});

test('companion changes only the two disclosed metadata strings, not its assessed content',()=>{
  const p=app+'PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-23.json';
  const old=json(p,before),now=json(p);
  for(const key of ['status','courseBodyStatus'])old.methodsReference[key]=now.methodsReference[key];
  assert.deepEqual(now,old);
  assert.equal(now.sections.length,11);
  assert.match(now.methodsReference.courseBodyStatus,/fourteen approved/);
  assert.match(now.methodsReference.status,/independent sourcing quality.*pending/);
  assert.equal(hash(readFileSync(new URL(now.alignedMaster,root))),now.alignedMasterSha256);
});

function load(historical){
  const context=vm.createContext({window:{},URL,URLSearchParams,location:new URL('http://saqr.local/src/ai-project/index.html')});
  context.window.matchMedia=()=>({matches:true});
  for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js']){
    const base=historical&&['sourcing-production-data.js','project-workspace.js'].includes(name)?before:root;
    vm.runInContext(read(app+name,base),context);
  }
  return context.window;
}
test('all five cleanup document routes preserve complete HTML except disclosed export label/hash',()=>{
  const old=load(true),now=load(false);
  const normalize=s=>s.replaceAll('DOWNLOAD PPT','PREVIOUS PPT').replaceAll(/data-source-hash="[a-f0-9]{64}"/g,'data-source-hash="verified-separately"');
  for(const section of ['implementation','production-proposal','nlp-proposal','appendix','academic']){
    const a=old.MAAI_PROJECT_WORKSPACE.render({section}),b=now.MAAI_PROJECT_WORKSPACE.render({section});
    assert.equal(normalize(b),normalize(a),section);assert.ok(!b.includes('DOWNLOAD PPT'));
  }
  assert.equal(hash(read(app+now.MAAI_PRODUCTION_PROPOSAL.source)),now.MAAI_PRODUCTION_PROPOSAL.sourceHash);
});

test('only the three uncalled backend modules are removed and the used NLP baseline stays',()=>{
  const removed=changes.filter(c=>c.operation==='remove');
  assert.deepEqual(removed.map(c=>c.path).sort(),['backend/src/saqr/agents/market_research.py','backend/src/saqr/evidence/service.py','backend/src/saqr/observability/events.py'].sort());
  const modules=removed.map(c=>c.path.replace('backend/src/','').replace('.py','').replaceAll('/','.'));
  for(const entry of readdirSync(new URL('backend/src/',root),{recursive:true,withFileTypes:true})){
    if(!entry.isFile()||!entry.name.endsWith('.py'))continue;
    const source=readFileSync(entry.parentPath+'/'+entry.name,'utf8');
    for(const name of modules)assert.ok(!source.includes('from '+name+' import')&&!source.includes('import '+name),name);
  }
  assert.ok(existsSync(new URL('backend/src/saqr/language/retrieval/baselines.py',root)));
  assert.match(read('evaluations/nlp/run.py'),/saqr.language.retrieval.baselines/);
});

test('current guides separate API health, partial research and independent evidence',()=>{
  const status=read('docs/implementation-status.md'),runbook=read('docs/runbook.md');
  assert.match(status,/26\/26/);assert.match(status,/Partial/);assert.match(status,/Handover was unavailable/);
  assert.match(status,/model review/);assert.match(status,/independent human agreement/);
  const academic=status.split('\n').find(line=>line.startsWith('| Academic |'));
  assert.ok(academic);assert.match(academic.split('|')[3],/four-arm/i);
  assert.match(academic.split('|')[2],/fixture\/protocol/);
  assert.match(runbook,/does not supervise.*or prove cancellation.*remote request/);
  assert.match(read('justfile'),/API health passed/);assert.doesNotMatch(read('justfile'),/Saqr is ready:/);
  assert.match(read('docs/exports/README.md'),/not been regenerated for v2.6/);
  assert.match(read('docs/assessments/applied_nlp/methods-and-results.md'),/small authored fixture methods/);
});
