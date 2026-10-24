import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {agentGuide} from './proposed-files/web/src/agents/guide-content.js';
import {renderAgentGuide,resolveAgentGuide,agentGuideUrl} from './proposed-files/web/src/agents/guide.js';

const folder=path.dirname(fileURLToPath(import.meta.url));
const root=path.resolve(folder,'../../..');
let assertions=0;
const check=(condition,message)=>{assertions++;if(!condition)throw Error(message);};
check(JSON.stringify(resolveAgentGuide(new URLSearchParams('agent=__proto__&mode=unsafe')))==='{"group":"team","mode":"explanation"}','Unknown routes must normalize');
check(new URL(agentGuideUrl('research','architecture'),'https://example.test').origin==='https://example.test','Guide links must remain same-origin');
const views=[];
for(const group of Object.keys(agentGuide))for(const mode of ['explanation','architecture']){
  const html=renderAgentGuide({group,mode});
  check(!/<iframe|<script|target="_blank"|51283/.test(html),'Native content must not embed or open the historical reader');
  check(html.includes('aria-labelledby="agent-guide-title"'),'Each guide must have a named article');
  check(html.includes('aria-current="page"'),'The active navigation must be exposed');
  check(html.includes('The buyer decides'),'Buyer authority must remain visible');
  check(html.includes('What is built and what remains'),'Implementation limits must remain visible');
  check(!html.includes('V1_7')&&!html.includes('proposal v1.'),'Current copy must not cite obsolete proposals');
  if(mode==='architecture'){
    check((html.match(/class="agent-guide-stages"/g)||[]).length===1,'Use one ordered main flow');
    check(html.includes('When work returns'),'Every map must retain its return route');
    check(html.includes('<figcaption'),'Every map must have a readable caption');
  }
  views.push({group,mode,html});
}
const research=renderAgentGuide({group:'research',mode:'architecture'});
check(research.includes('Skip this stage'),'Optional collection needs an explicit skip route');
check(research.includes('Private directory text and derived private names stay local'),'Retain Research privacy');
check(research.includes('Two local search methods')&&research.includes('BM25')&&research.includes('Vector search'),'Retain both real search channels');
check(research.includes('Combine results · RRF')&&research.includes('TinyBERT evidence ranking'),'Retain combination and local ranking as distinct components');
check((research.match(/agent-guide-stage-check/g)||[]).length===1,'Frame the required screening check');
check((research.match(/agent-guide-stage-optional/g)||[]).length===1,'Frame optional collection separately');
check(research.includes('Live collection disabled'),'Current disabled collection must stay explicit');
check(!renderAgentGuide({group:'<img src=x onerror=alert(1)>',mode:'<script>'}).includes('onerror'),'Route values must not inject HTML');
const baseline=JSON.parse(fs.readFileSync(path.join(folder,'BASELINE.json')));
const sha=file=>crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const adoptionPath=path.join(root,'docs/governance/implementation/native-five-agent-guide-2026-10-24/SCOPE.json');
const adoption=fs.existsSync(adoptionPath)?JSON.parse(fs.readFileSync(adoptionPath)):null;
for(const [file,digest] of Object.entries(baseline.files)){
  const approved=adoption?.files[file];
  check(sha(path.join(root,file))===(approved?.after||digest),'Unexpected source change: '+file);
  if(approved)check(sha(path.join(root,'docs/governance/implementation/native-five-agent-guide-2026-10-24/before',file))===digest,'Preserved original changed: '+file);
}
const lock=JSON.parse(fs.readFileSync(path.join(root,'docs/design/architecture-style/STYLE_LOCK.json')));
for(const asset of Object.values(lock.approved_reference.assets))check(sha(path.join(root,asset.path))===asset.sha256,'Architecture reference changed');
const candidates=[];
function visit(directory){for(const item of fs.readdirSync(directory,{withFileTypes:true})){const file=path.join(directory,item.name);if(item.isDirectory())visit(file);else candidates.push(file);}}
visit(path.join(folder,'proposed-files'));
for(const file of candidates.filter(file=>file.endsWith('.js'))){const result=spawnSync(process.execPath,['--check',file],{encoding:'utf8'});check(result.status===0,result.stderr);}
fs.writeFileSync(path.join(folder,'rendered-views.json'),JSON.stringify(views,null,2)+'\n');
const result={assertions,views:views.length,passed:true,preserved_originals_verified:true,reference_hashes_verified:true,candidate_files:candidates.length,real_app_integration:adoption?'Approved and integrated; runtime controls unchanged':'Pending approval'};
fs.writeFileSync(path.join(folder,'content-checks.json'),JSON.stringify(result,null,2)+'\n');
process.stdout.write(JSON.stringify(result)+'\n');
