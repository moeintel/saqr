import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {validateRefactorJourney,validateOwnerCatalogue,refactorSectionTarget} from '../src/ai-project/refactor-journey-view.js';
import {projectDocumentHash,projectDocumentSelection} from '../src/ai-project/project-document-navigation.js';
import {loadTileOrder} from '../src/ai-project/tile-order.js';

const catalogue=JSON.parse(readFileSync(new URL('../src/ai-project/assets/refactor-journey/catalogue.json',import.meta.url),'utf8'));

test('the native journey accounts for all source references without publishing private paths',()=>{
  assert.equal(validateRefactorJourney(catalogue),catalogue);
  assert.equal(catalogue.phases.length,19);
  assert.equal(catalogue.editions.length,27);
  assert.equal(catalogue.ledgers.length,35);
  assert.equal(catalogue.source_events.length,41);
  assert.equal(catalogue.evidence.length,Object.values(catalogue.verification.kinds).reduce((a,b)=>a+b,0));
  assert.ok(!JSON.stringify(catalogue).includes('/Users/'));
  assert.equal(catalogue.discrepancies.length,9);
  assert.ok(catalogue.discrepancies.some(row=>!row.earlier_bytes_located));
});

test('missing, duplicate or unknown evidence references cannot publish a complete journey',()=>{
  const duplicate=structuredClone(catalogue);duplicate.evidence.push(duplicate.evidence[0]);
  const missing=structuredClone(catalogue);missing.phases[0].evidence_ids.push('f'.repeat(64));
  const wrong=structuredClone(catalogue);wrong.source_events[0].commit='invented';
  for(const value of [duplicate,missing,wrong])assert.throws(()=>validateRefactorJourney(value),/invalid|incomplete/);
});

test('owner results require the exact catalogue and every reference; another edition is withheld',()=>{
  const shared={evidence:[{id:'1'.repeat(64)}]},good={schema_version:'saqr-owner-journey-index-v1',catalogue_sha256:'a'.repeat(64),entries:[{id:'1'.repeat(64),sha256:'b'.repeat(64),name:'retained.log',path:'/owner/retained.log',kind:'log',phase:'Sprint 04',download_allowed:true}]};
  assert.equal(validateOwnerCatalogue(good,'a'.repeat(64),shared).size,1);
  for(const bad of [{...good,catalogue_sha256:'c'.repeat(64)},{...good,entries:[]},{...good,entries:[...good.entries,...good.entries]}])assert.throws(()=>validateOwnerCatalogue(bad,'a'.repeat(64),shared),/match|incomplete|account/);
});

test('journey deep links retain the exact register and preserve older document routes',()=>{
  const hash=projectDocumentHash('refactor-journey','evidence');
  assert.equal(hash,'#view=projects&project=software-review&topic=journey-evidence');
  assert.equal(projectDocumentSelection('software-review',new URLSearchParams(hash.slice(1))),'journey-evidence');
  assert.equal(projectDocumentSelection('software-review',new URLSearchParams('project=refactor-journey&section=evidence')),'journey-evidence');
  assert.equal(projectDocumentSelection('refactor-journey',new URLSearchParams('project=implementation')),'journey');
  assert.equal(projectDocumentHash('professor-handoff','install'),'#view=projects&project=software-review&topic=handoff');
});

test('saved tile order keeps all earlier choices and adds journey before the assignment group',()=>{
  const defaults=['implementation','agents','course-map','software-review','refactor-journey','professor-handoff','nlp-proposal','assignment-2','assignment-3'];
  const assignments=['nlp-proposal','assignment-2','assignment-3'];
  const storage={getItem:()=>JSON.stringify(['assignment-3','professor-handoff','course-map','implementation','agents','software-review','assignment-2','nlp-proposal'])};
  assert.deepEqual(loadTileOrder(defaults,storage,assignments),['professor-handoff','course-map','implementation','agents','software-review','refactor-journey','assignment-3','assignment-2','nlp-proposal']);
});

test('register keyboard movement is bounded and keeps the evidence register addressable',()=>{
  assert.equal(refactorSectionTarget('journey','ArrowLeft'),null);
  assert.equal(refactorSectionTarget('ledgers','ArrowRight'),'evidence');
  assert.equal(refactorSectionTarget('gaps','Home'),'journey');
  assert.equal(refactorSectionTarget('journey','End'),'gaps');
  assert.equal(refactorSectionTarget('unknown','Home'),null);
});
