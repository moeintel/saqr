import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,existsSync,mkdtempSync,mkdirSync,copyFileSync,readlinkSync,symlinkSync,lstatSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {resolve,dirname} from 'node:path';
import {execFileSync} from 'node:child_process';
import vm from 'node:vm';

const root=new URL('../../',import.meta.url);
const read=name=>readFileSync(new URL(name,root),'utf8');

test('current reader routes use the app origin and retain historical provenance with clear download actions',()=>{
  const context=vm.createContext({window:{matchMedia:()=>({matches:true})},URL,URLSearchParams,location:new URL('http://saqr.local/src/ai-project/index.html')});
  for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js'])
    vm.runInContext(read('web/src/ai-project/'+name),context);
  for(const section of ['implementation','nlp-proposal','appendix','academic','production-proposal']){
    const html=context.window.MAAI_PROJECT_WORKSPACE.render({section});
    assert.match(html,/role="tab" id="sourcing-tab-course-map"/);
    assert.match(html,/role="tab" id="sourcing-tab-agents"/);
    assert.doesNotMatch(html,/class="project-reference-links"/);
    assert.ok(!html.includes('127.0.0.1:51283'),section+' never needs the preview server');
    for(const [,target] of html.matchAll(/data-project-pdf="([^"]+)"/g)){
      const url=new URL(target,'http://saqr.local');
      assert.equal(url.origin,'http://saqr.local');
      const name=target.startsWith('/api/documentation/')?target.slice('/api/documentation/'.length):'web'+target;
      assert.ok(existsSync(new URL(name,root)),target+' existing export');
    }
    assert.match(html,/data-pdf-label>(?:Previous PDF|Final PDF|DOWNLOAD PDF|OCTOBER PDF)</);assert.match(html,/data-pdf-label>EARLIER PPT</);
    assert.match(html,/Download the archived presentation/);
    if(section==='implementation'){assert.match(html,/data-pdf-label>Previous PDF</);assert.match(html,/href="\/api\/documentation\/docs\//);}
    if(section==='production-proposal')assert.match(html,/Historical course companion/);
  }
});

test('the existing build preserves relative publication aliases and their original bytes',()=>{
  const fixture=mkdtempSync(resolve(tmpdir(),'saqr-build-aliases-'));
  try{
    mkdirSync(resolve(fixture,'web/scripts'),{recursive:true});
    copyFileSync(new URL('web/scripts/build.mjs',root),resolve(fixture,'web/scripts/build.mjs'));
    for(const name of ['web/src/ai-project/project-document-navigation.js','web/scripts/refactor-journey.mjs','web/src/ai-project/refactor-journey-view.js','web/src/ai-project/handoff-view.js','docs/refactor-journey/catalogue.json','docs/refactor-journey/presentation.json','web/scripts/handoff.mjs','docs/handoff/index.html','docs/handoff/README.txt','docs/handoff/reader-sections.json','web/scripts/aixora-investment.mjs','web/src/ai-project/assets/aixora/investment-note.js','web/src/ai-project/assets/aixora/investment-note.css','web/src/ai-project/assets/aixora/annotated-note.js','docs/design/aixora-five-editions-2026-11-07/content.js','docs/design/aixora-five-editions-2026-11-07/portrait.js','docs/design/aixora-five-editions-2026-11-07/architecture.js','docs/design/aixora-five-editions-2026-11-07/package.json','docs/design/aixora-five-editions-2026-11-07/design.css','docs/design/aixora-five-editions-2026-11-07/portrait.css','web/scripts/aixora-note.mjs','web/src/ai-project/assets/aixora/technical-note.js','docs/design/aixora-vc-options-2026-11-06/content.js','docs/design/aixora-vc-options-2026-11-06/package.json','web/scripts/aixora.mjs','web/src/ai-project/assets/aixora/proposal.md','web/src/ai-project/assets/aixora/header.md','web/src/ai-project/assets/aixora/document.js','web/scripts/role-contract.mjs','backend/src/saqr/contracts/agent_roles.json','web/src/agents/role-contract.js','web/scripts/course-map.mjs','course-map.html','docs/course-map/2026-10-24/map.json','docs/reviews/2026-10-22-combined-course-plan/review.css','docs/reviews/2026-10-22-combined-course-plan/assets/course-topic-icons-v1.png']){
      mkdirSync(dirname(resolve(fixture,name)),{recursive:true});
      copyFileSync(new URL(name,root),resolve(fixture,name));
    }
    const selectedStatus=JSON.parse(read('docs/software-review/content.json')).payload.current_status_path;
    for(const name of ['docs/software-review/content.json',selectedStatus,selectedStatus.replace(/status\.json$/,'ADOPTION.json')]){
      mkdirSync(dirname(resolve(fixture,name)),{recursive:true});copyFileSync(new URL(name,root),resolve(fixture,name));
    }
    const published=JSON.parse(readFileSync(new URL('backend/src/saqr/api/documentation-files.json',root)));
    const aliases=Object.entries(published).filter(([name,target])=>name.startsWith('web/src/')&&name!==target);
    assert.ok(aliases.length);
    for(const [name,target] of aliases){
      const source=resolve(fixture,name),original=resolve(fixture,target);
      mkdirSync(dirname(source),{recursive:true});mkdirSync(dirname(original),{recursive:true});
      copyFileSync(new URL(target,root),original);
      symlinkSync(readlinkSync(new URL(name,root)),source);
    }
    execFileSync(process.execPath,[resolve(fixture,'web/scripts/build.mjs')]);
    for(const name of ['content.json','topic-icons.png'])assert.deepEqual(readFileSync(resolve(fixture,'web/dist/ai-project/assets/course-map',name)),readFileSync(new URL('web/src/ai-project/assets/course-map/'+name,root)),name+' reproducible publication');
    assert.deepEqual(readFileSync(resolve(fixture,'web/dist/ai-project/assets/handoff/content.json')),readFileSync(new URL('web/src/ai-project/assets/handoff/content.json',root)),'complete handoff projection reproducible');
    assert.deepEqual(readFileSync(resolve(fixture,'web/dist/ai-project/assets/handoff/current-status.json')),readFileSync(new URL('web/src/ai-project/assets/handoff/current-status.json',root)),'current handoff status follows the selected adopted source');
    for(const [name,target] of aliases){
      const built=resolve(fixture,name.replace('web/src/','web/dist/'));
      assert.ok(lstatSync(built).isSymbolicLink(),name);
      assert.equal(readlinkSync(built),readlinkSync(new URL(name,root)),name);
      assert.deepEqual(readFileSync(built),readFileSync(resolve(fixture,target)),name);
    }
  }finally{rmSync(fixture,{recursive:true,force:true});}
});
