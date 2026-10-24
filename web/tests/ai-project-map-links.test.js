import {snapshot as historicalSnapshot} from './helpers/historical-files.js';
import test from 'node:test';
import assert from 'node:assert/strict';

import {createHash} from 'node:crypto';
import vm from 'node:vm';
const readFileSync=historicalSnapshot('readBeforeNativeAgentGuide');
const root=new URL('../../',import.meta.url);
const record=new URL('docs/governance/implementation/ai-project-map-links-2026-10-24/',root);
const scope=JSON.parse(readFileSync(new URL('SCOPE.json',record),'utf8'));
const tileRecord=new URL('docs/governance/implementation/ai-project-map-tiles-2026-10-24/',root);
const tiles=JSON.parse(readFileSync(new URL('SCOPE.json',tileRecord),'utf8'));
const pages=JSON.parse(readFileSync(new URL('docs/governance/implementation/ai-project-a4-pages-2026-10-24/SCOPE.json',root),'utf8'));
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
function render(before,section){
  const context=vm.createContext({window:{},URL,URLSearchParams,location:new URL('http://saqr.local/src/ai-project/index.html')});
  context.window.matchMedia=()=>({matches:true});
  for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js']){
    const base=before&&name==='project-workspace.js'?new URL('before/',record):root;
    vm.runInContext(readFileSync(new URL('web/src/ai-project/'+name,base),'utf8'),context);
  }
  return context.window.MAAI_PROJECT_WORKSPACE.render({section});
}
test('historical approval: the two map tiles were the only reader markup change across all five document routes',()=>{
  for(const section of ['implementation','nlp-proposal','appendix','academic','production-proposal']){
    const current=render(false,section),prior=render(true,section);
    const links=current.match(/<nav class="project-reference-links"[\s\S]*?<\/nav>/g);
    assert.equal(links?.length,1,section);
    const chrome=current.replace(links[0],'').replace(/<details class="project-version-details" data-core-version-note>[\s\S]*?<p class="small-note">([\s\S]*?)<\/p><\/details>/,'<p class="small-note" data-core-version-note>$1</p>');
    assert.equal(chrome,prior,section+' all other markup remains exact');
    assert.match(links[0],/href="http:\/\/127\.0\.0\.1:51283\/five-agents-concepts\.html#team\/explanation" target="_blank" rel="noopener" aria-label="Five-agent view \(opens in a new tab\)"><span>04<\/span><strong>Five agents<\/strong>/);
    assert.match(links[0],/href="http:\/\/127\.0\.0\.1:51283\/docs\/reviews\/2026-10-22-combined-course-plan\/index\.html#nlp-week-1" target="_blank" rel="noopener" aria-label="Course application map \(opens in a new tab\)"><span>05<\/span><strong>Course map<\/strong>/);
  }
  for(const name of ['web/src/ai-project/project-workspace.js','web/src/ai-project/viewer-shell.css']){
    assert.equal(hash(readFileSync(new URL(name,root))),pages.files[name]?.after||tiles.files[name].after,name);
    assert.equal(hash(readFileSync(new URL('before/'+name,record))),scope.files[name].before,name+' preserved');
  }
});
