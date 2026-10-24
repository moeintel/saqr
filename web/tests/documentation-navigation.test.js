import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
import vm from 'node:vm';

const root=new URL('../../',import.meta.url);
const read=name=>readFileSync(new URL(name,root),'utf8');

test('current reader routes use the app origin and preserve previous-edition export labels',()=>{
  const context=vm.createContext({window:{matchMedia:()=>({matches:true})},URL,URLSearchParams,location:new URL('http://saqr.local/src/ai-project/index.html')});
  for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js'])
    vm.runInContext(read('web/src/ai-project/'+name),context);
  for(const section of ['implementation','nlp-proposal','appendix','academic','production-proposal']){
    const html=context.window.MAAI_PROJECT_WORKSPACE.render({section});
    assert.match(html,/href="\/course-map\.html#nlp-week-1"/);
    assert.ok(!html.includes('127.0.0.1:51283'),section+' never needs the preview server');
    for(const [,target] of html.matchAll(/data-project-pdf="([^"]+)"/g)){
      assert.ok(target.startsWith('/src/'));
      assert.ok(existsSync(new URL('web/'+target.slice(1),root)),target+' existing export');
    }
    if(['implementation','academic','production-proposal'].includes(section))assert.match(html,/PREVIOUS PDF/);
    if(section==='implementation')assert.match(html,/href="\/docs\//);
    if(section==='production-proposal')assert.match(html,/Historical course companion/);
  }
});
