import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';

const root=new URL('../../../',import.meta.url);
const here=new URL('./',import.meta.url);
const proposed=new URL('proposed-files/',here);
const app='web/src/ai-project/';
const read=(p,base=root)=>readFileSync(new URL(p,base),'utf8');
const hash=s=>createHash('sha256').update(s).digest('hex');
function context(candidate){
  const c=vm.createContext({window:{},URL,URLSearchParams,location:new URL('http://saqr.local/src/ai-project/index.html')});
  c.window.matchMedia=()=>({matches:true});
  for(const p of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js']){
    const base=candidate&&['sourcing-production-data.js','project-workspace.js'].includes(p)?proposed:root;
    vm.runInContext(read(app+p,base),c,{filename:p});
  }
  return c;
}
const before=context(false),after=context(true);
const normalize=s=>s.replaceAll('DOWNLOAD PPT','PREVIOUS PPT').replaceAll(/data-source-hash="[a-f0-9]{64}"/g,'data-source-hash="verified-separately"');
const routes=['implementation','production-proposal','nlp-proposal','appendix','academic'];
const results=[];
for(const route of routes){
  const oldHTML=before.window.MAAI_PROJECT_WORKSPACE.render({section:route});
  const html=after.window.MAAI_PROJECT_WORKSPACE.render({section:route});
  assert.equal(normalize(html),normalize(oldHTML),route+' must preserve output except the disclosed old-PPT label and metadata digest');
  assert.ok(html.includes('PREVIOUS PPT'),route);
  assert.ok(!html.includes('DOWNLOAD PPT'),route);
  results.push({route,renderEquivalentExceptDisclosedLabelsAndHash:true,characters:html.length});
}
const p='PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-23.json';
const oldCanonical=JSON.parse(read(app+p));
const canonical=JSON.parse(read(app+p,proposed));
const permitted=['status','courseBodyStatus'];
for(const key of permitted)oldCanonical.methodsReference[key]=canonical.methodsReference[key];
assert.deepEqual(canonical,oldCanonical,'Only the two disclosed metadata fields change');
const data=after.window.MAAI_PRODUCTION_PROPOSAL;
assert.equal(hash(read(app+p,proposed)),data.sourceHash);
assert.equal(JSON.stringify(data.sections),JSON.stringify(canonical.sections));
assert.equal(hash(read(canonical.alignedMaster)),canonical.alignedMasterSha256);
assert.equal(before.window.MAAI_PROJECT_WORKSPACE.render({section:'production-proposal'}).includes('26'),true);
const summary={status:'pass',scope:'Candidate-only VM checks; not a live deployment or full candidate suite',routes:results,elevenSectionBodiesAndReferencesUnchanged:true,onlyTwoCanonicalMetadataFieldsChanged:true,bundleHashValid:true,masterHashValid:true,source:hash(read('verify_reader.mjs',here))};
writeFileSync(new URL('candidate-reader-check.json',here),JSON.stringify(summary,null,2)+'\n');
console.log(JSON.stringify(summary,null,2));
