import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {resolve,dirname} from 'node:path';
import {editions,coreMap,aixoraDocument} from './content.js';
import {architectureInventory,map} from './architecture.js';
import {portraitInventory,renderPortraitArchitecture} from './portrait.js';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'../../..');
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const words=s=>s.replace(/<[^>]*>/g,' ').replace(/\s+/g,' ').trim();
const allText=renderPortraitArchitecture();
assert.equal(Object.keys(editions).length,5);
assert.equal(architectureInventory.length,51);
assert.equal(new Set(architectureInventory.map(i=>i.id)).size,51);
assert.equal(map.agents.length,3);
assert.equal(map.services.length,5);
assert.equal(map.decisions.length,4);
assert.equal(map.study.length,4);
assert.equal(map.supporting.length,2);
assert.equal(map.future.length,7);
for(const item of architectureInventory){
  assert.equal(allText.split(`data-arch="${item.id}"`).length-1,1,item.id);
}
// Independent PDF-detail expectations: these are not derived from inventory IDs.
const originalMapTerms=['chatbot / RAG','user concurrency','dataset','deadline','memory',
  'topology','busy jobs','Master Orchestrator','Compute Agent','Reliability Agent','Cost Agent',
  'TP / DP / PP / FSDP','batch','precision','replication','2 / 4 / 8 GPUs','VRAM','shared loads',
  'TP=1 × 2 replicas | TP=2 × 1 | TP=4 × 1','DP | FSDP | TP / PP when supported',
  'L1 · Application','L2 · Gateway','Switchyard (opt.)','Dynamo (opt.)','L3 · vLLM',
  'prefill + decode','L2 / L4 · Submission','Slurm / Kubernetes','PyTorch / FSDP',
  'forward + backward','L6 · Shared GPU fleet','8 × NVIDIA A100 80GB','job priorities',
  'Docker / Kubernetes / Slurm','Linux / NVIDIA drivers / CUDA / NCCL',
  'TTFT','throughput','step time','GPU-hours','GPU IDs','outcomes',
  'vLLM / SGLang / TensorRT-LLM','PyTorch FSDP / DeepSpeed / Megatron Core',
  'migration','demand','execution time','actual','rollback','recovery','cloud',
  'AIXORA − agents','AIXORA + agents','default','Native / conventional'];
for(const term of originalMapTerms){
  assert.ok(words(allText).toLowerCase().includes(term.toLowerCase()),`Missing original map concept: ${term}`);
}
assert.equal(portraitInventory.length,51);
assert.deepEqual(portraitInventory.map(i=>i.id),architectureInventory.map(i=>i.id));
assert.ok(allText.indexOf('data-arch="master"')<allText.indexOf('class="portrait-agent-list"'));
const inference=map.inference.map(i=>i.id);
assert.deepEqual(inference,['inference-app','gateway','model-router','worker-router','inference-engine']);
assert.deepEqual(map.training.map(i=>i.id),['training-app','training-submit','training-engine']);
const originalRefs=aixoraDocument.blocks.slice(199,205).map(b=>b.html);
const question=words(aixoraDocument.blocks[25].html);
const summaries=[];
for(const [key,e] of Object.entries(editions)){
  assert.ok(e.pages.length>=6&&e.pages.length<=7);
  assert.ok(e.pages.every(p=>p.format==='a4'));
  assert.equal(e.pages.filter(p=>p.architecture).length,1);
  const html=e.pages.map(p=>p.html).join('\n');
  for(const ref of originalRefs)assert.equal(html.split(ref).length-1,1,`${key}: reference`);
  assert.ok(words(html).includes(question),`${key}: formal question`);
  const ids=new Set([...html.matchAll(/data-core="([^"]+)"/g)].flatMap(m=>m[1].split(' ')));
  for(const c of coreMap)assert.ok(ids.has(c.id),`${key}: core ${c.id}`);
  assert.equal(e.pages.find(p=>p.architecture).html,allText);
  for(const term of ['same underlying optimiz','uncertainty','failed','overhead','no improvement',
    'Human approval','subject to approved access','recommendation mode','prediction','reliability']){
    assert.ok(words(html).toLowerCase().includes(term.toLowerCase()),`${key}: invariant ${term}`);
  }
  summaries.push({edition:key,name:e.name,sheets:e.pages.length,a4Portrait:e.pages.length,a3Landscape:0,architecturePage:3,architectureDetails:51,coreTopics:21,originalReferences:6,formalQuestionExact:true});
}
const protectedFiles={
  'web/src/ai-project/assets/aixora/proposal.md':'375aa76d296ebb9fa5cb618c1ad957129751da55cc0d6fc44ec7bd93f2e21f52',
  'web/src/ai-project/assets/aixora/header.md':'f2eb40d76e4e3a0b900607bd3b89507b19d8d8a3a45cffe43070834f834131da',
  'web/src/ai-project/assets/aixora/technical-note.js':'d7e21122ec28956adc182a1dfbf4ff9f251ff64b318e153ab1534b527613e656',
  'docs/reference/SAQR_MASTER_PROPOSAL_V3_1_2026-11-03.md':'81a89058dd5b6afdd2ad7554f8d3232bb62ab8426dcc6bd8b4136f4320343e26',
  'docs/design/architecture-style/reference.svg':'f8b7d9678cb059f1f66fab830f77ebfbe2b757bf547f242a8f7b4c50fba3be51',
  'docs/design/architecture-style/reference.png':'f75e3c797f6d1e9bd29d3ed0eddf840609aac34561294ef53a400daa9ba1b6c3'
};
for(const [path,expected] of Object.entries(protectedFiles))assert.equal(sha(await readFile(resolve(root,path))),expected,path);
const approval=JSON.parse(await readFile(resolve(root,'docs/governance/reference-v3.1/APPROVAL.json'),'utf8'));
let protectedAuthorityFiles=0;
for(const group of ['protected','approved_preview_sources','business_source_fingerprints']){
  for(const [path,expected] of Object.entries(approval[group])){
    assert.equal(sha(await readFile(resolve(root,path))),expected,path);protectedAuthorityFiles++;
  }
}
console.log(JSON.stringify({status:'pass',reviewOnly:true,pdfsGenerated:0,architectureDetails:51,originalMapConceptChecks:originalMapTerms.length,protectedFiles:Object.keys(protectedFiles).length,protectedAuthorityFiles,editions:summaries},null,2));
