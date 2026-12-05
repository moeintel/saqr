import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import vm from 'node:vm';
import {workspaceLinks,renderWorkspaceNavigation,workspaceHeading} from '../src/components/workspace-shell.js';
import {mountSoftwareReview} from '../src/software-review/view.js';

const root=new URL('../../',import.meta.url);
const read=path=>readFileSync(new URL(path,root),'utf8');
const content=JSON.parse(read('docs/software-review/content.json'));
const data=JSON.parse(read('web/src/software-review/evidence/review-data.json'));

test('the same read-only review destination precedes Capstone in both native sidebars',()=>{
  const index=workspaceLinks.findIndex(([id])=>id==='capstone-nav');
  assert.deepEqual(workspaceLinks[index-1],['software-review-nav','Software review','/?view=software-review']);
  for(const project of [false,true]){
    const navigation=renderWorkspaceNavigation({project});
    assert.ok(navigation.indexOf('id="software-review-nav"')<navigation.indexOf('id="capstone-nav"'));
    assert.match(navigation,/aria-label="Software review"/);
    if(project)assert.match(navigation,/href="\/\?view=software-review"[^>]*id="software-review-nav"|id="software-review-nav"[^>]*href="\/\?view=software-review"/);
  }
  assert.equal(workspaceHeading({page:'software-review'}).title,'Software review');
});

test('the portable report contains every original decision and all 192 locked cells',()=>{
  assert.deepEqual(data,content.payload.data);
  assert.deepEqual(data.rows.map(row=>row.number).sort((a,b)=>a-b),Array.from({length:32},(_,i)=>i+1));
  const cells=data.rows.map(row=>row.source_record.locked_exact_cells);
  assert.ok(cells.every(row=>row.length===6));
  // Python's explicit ensure_ascii=False JSON separator spacing is the recorded source format.
  const encoded='['+cells.map(row=>'['+row.map(value=>JSON.stringify(value)).join(', ')+']').join(', ')+']';
  assert.equal(createHash('sha256').update(encoded).digest('hex'),content.protected_locked_cells_sha256);
  const html=read('web/src/software-review/report.html');
  assert.doesNotMatch(html,/href="\.\.\//,'Preview-relative links must not escape the native reader');
  assert.equal((html.match(/class="doc-page decision-doc"/g)||[]).length,32);
  assert.equal((html.match(/data-original-cell=/g)||[]).length,192);
  for(const row of data.rows){
    assert.ok(row.locked_bullets.length&&row.code_bullets.length&&row.proposal_bullets.length);
    assert.ok(row.difference&&row.impact&&row.plan.action);
  }
  for(const path of ['docs/software-review/content.json','web/src/software-review/report.html','web/src/software-review/evidence/source-audit.json','web/src/software-review/evidence/historical-evidence.json']){
    assert.doesNotMatch(read(path),/file:\/\/|\/Users\/|\/private\/|\/tmp\/|case_[0-9a-f]{12,}/);
  }
});

test('source references bind exact files and lines to the recorded merged implementation',()=>{
  const audit=JSON.parse(read('web/src/software-review/evidence/source-audit.json'));
  assert.equal(data.remote_main,'6f87fc851676c793d1cb0de071479471d0c319cf');
  assert.ok(JSON.stringify(audit).includes(data.remote_main));
  const html=read('web/src/software-review/report.html');
  assert.match(html,/Purpose &amp; evidence/);
  assert.match(html,/independent AI accuracy or buying benefit/);
  assert.match(html,/not a claim of approval or results/);
  assert.match(html,/Six-document pilot/);
  assert.match(html,/Sixty-document main evaluation/);
  assert.match(html,/frozen academic protocols remain exact/);
});

test('the generated HTML, data and isolated stylesheet reproduce exactly from maintained sources',()=>{
  execFileSync('python3',['docs/software-review/build.py','--check'],{cwd:root,stdio:'pipe'});
});

test('a missing report asset fails before touching the host or requesting an API',async()=>{
  const prior=globalThis.fetch,calls=[];
  globalThis.fetch=async(url,options)=>{calls.push({url:String(url),options});return {ok:false};};
  try{
    const host={ownerDocument:{defaultView:{}}};
    await assert.rejects(mountSoftwareReview(host),/could not be loaded/);
    assert.equal(calls.length,2);
    assert.ok(calls.every(({url,options})=>!url.includes('/api/')&&options.cache==='no-store'&&!options.method));
  }finally{globalThis.fetch=prior;}
});

test('an expired mount cannot publish its fetched document after authentication cleanup',async()=>{
  const prior=globalThis.fetch,controller=new AbortController();
  globalThis.fetch=async()=>({ok:true,text:async()=>{controller.abort();return 'not published';}});
  try{
    const host={ownerDocument:{defaultView:{}}};
    await assert.rejects(mountSoftwareReview(host,{signal:controller.signal}),{name:'AbortError'});
    assert.equal(host.shadowRoot,undefined);
  }finally{globalThis.fetch=prior;}
});


test('an unfinished-work refusal leaves the current workspace untouched',async()=>{
  const source=read('web/src/app.js');
  const entry=source.slice(source.indexOf('async function openSoftwareReview('),source.indexOf('async function openUsage('));
  let draftCalls=0;
  const state=new Proxy({reviewTopic:'overview'},{set(){throw Error('Unsaved workspace changed');}});
  const context=vm.createContext({state,canNavigate:()=>false,saveAgentStartDraft:()=>draftCalls++});
  vm.runInContext(entry,context);
  await context.openSoftwareReview(true);
  assert.equal(draftCalls,0);
});
