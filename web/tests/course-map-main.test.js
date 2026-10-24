import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync} from 'node:fs';


import {createHash} from 'node:crypto';
import vm from 'node:vm';
const readFileSync=historicalSnapshot('readBeforeMasterMapAlignment');
const readBeforeSourceTruthReconciliation=historicalSnapshot('readBeforeSourceTruthReconciliation');
const root=new URL('../../',import.meta.url);
const record='docs/governance/implementation/course-map-publication-2026-10-24/';
const read=name=>readFileSync(new URL(name,root));
const text=name=>read(name).toString();
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');

test('the historical root-map publication preserves all 98 topic rows, copy, choices and percentages',()=>{
  const rows=html=>[...html.matchAll(/<tr class="topic-row"[\s\S]*?<\/tr>/g)].map(match=>match[0].replace(/\b(?:href|src)="[^"]*"/g,''));
  const current=text('course-map.html');
  const prior=text('docs/reviews/2026-10-22-combined-course-plan/index.html');
  assert.equal(rows(current).length,98);
  assert.deepEqual(rows(current),rows(prior));
  assert.equal((current.match(/data-course="nlp" data-relation/g)||[]).length,47);
  assert.equal((current.match(/data-course="production" data-relation/g)||[]).length,51);
  assert.doesNotMatch(current,/ai-production-course-plan\.html/);
  assert.match(current,/23 October topic snapshot/);
  assert.match(current,/2026-10-24-course-runtime-completion\/index\.html/);
  assert.match(current,/2026-10-23-course-plan-self-audit\/plan\.html/);
  for(const match of current.matchAll(/<(?:script|image|link)\b[^>]*\b(?:src|href)="([^"]+)"/g)){
    const url=new URL(match[1],'http://saqr.local/');
    if(url.origin==='http://saqr.local')assert.ok(existsSync(new URL(decodeURIComponent(url.pathname).slice(1),root)),url.pathname);
  }
});

test('historical map publication changed all five routes while preserving proposal content',()=>{
  assert.match(text('README.md'),/\[Course map\]\(course-map\.html\)/);
  assert.match(text('docs/REPOSITORY_AUTHORITY.md'),/\[Course map\]\(\.\.\/course-map\.html\)/);
  function render(before,section){
    const context=vm.createContext({window:{matchMedia:()=>({matches:true})},URL,URLSearchParams,location:new URL('http://saqr.local/src/ai-project/index.html')});
    for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js']){
      const path='web/src/ai-project/'+name;
      vm.runInContext(readBeforeSourceTruthReconciliation(new URL(before&&name==='project-workspace.js'?record+'before/'+path:path,root)).toString(),context);
    }
    return context.window.MAAI_PROJECT_WORKSPACE.render({section});
  }
  const old='http://127.0.0.1:51283/docs/reviews/2026-10-22-combined-course-plan/index.html#nlp-week-1';
  const current='http://127.0.0.1:51283/course-map.html#nlp-week-1';
  for(const section of ['implementation','nlp-proposal','appendix','academic','production-proposal']){
    const html=render(false,section),before=render(true,section);
    assert.ok(html.includes(current),section+' root map destination');
    assert.ok(!html.includes(old),section+' obsolete destination removed');
    const withoutMaps=value=>value.replace(/<nav class="project-reference-links"[\s\S]*?<\/nav>/,'');
    assert.equal(withoutMaps(html),withoutMaps(before),section+' proposal content stays exact');
  }
});

test('the obsolete root entry is removed and every predecessor and protected source remains exact',()=>{
  assert.equal(existsSync(new URL('ai-production-course-plan.html',root)),false);
  const scope=JSON.parse(read(record+'SCOPE.json'));
  for(const [name,entry] of Object.entries(scope.files)){
    assert.equal(hash(read(record+'before/'+name)),entry.before,name+' exact predecessor');
  }
  assert.equal(hash(read('course-map.html')),scope.new_files['course-map.html']);
  for(const [name,digest] of Object.entries(JSON.parse(read(record+'BASELINE.json')).protected))assert.equal(hash(read(name)),digest,name+' protected');
});
