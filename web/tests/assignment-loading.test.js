import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

const source=readFileSync(new URL('../src/ai-project/assignment-view.js',import.meta.url),'utf8');
const start=source.indexOf('  async function activate(section)'),end=source.indexOf('  return {activate};',start);
assert.ok(start>=0&&end>start);
function loadingAssignment(){
  let finish,decodes=0;
  const panel={hidden:false},first=new Promise(resolve=>{finish=resolve;});
  const image={decode:()=>++decodes===1?first:Promise.resolve()};
  const pages={dataset:{},children:Array(19),querySelectorAll:()=>[image]};
  const host={dataset:{},shadowRoot:{querySelector:()=>pages},closest:selector=>selector==='[data-sourcing-panel]'?panel:null,replaceChildren(){},dispatchEvent(){}};
  const context=vm.createContext({prepared:true,loaded:false,pending:false,host,sectionId:'assignment-2',proposal:false,
    CustomEvent:class {},statusView:{refresh(){},cancel(){}},renderContents(){}});
  vm.runInContext(source.slice(start,end).replaceAll('import.meta.url',"'http://saqr.local/assignment-view.js'"),context);
  return {panel,host,activate:()=>vm.runInContext("activate('assignment-2')",context),finish:()=>finish(),decodes:()=>decodes};
}
test('finishing image decoding while Assignment is hidden leaves page registration until it reopens',async()=>{
  const h=loadingAssignment(),pending=h.activate();h.panel.hidden=true;h.finish();await pending;
  assert.equal(h.host.dataset.pageCount,undefined);
  h.panel.hidden=false;await h.activate();assert.equal(h.host.dataset.pageCount,'19');assert.equal(h.decodes(),2);
});
test('an Assignment visible when its images finish decoding reuses the completed pages',async()=>{
  const h=loadingAssignment(),pending=h.activate();h.panel.hidden=true;h.panel.hidden=false;h.finish();await pending;
  await h.activate();assert.equal(h.host.dataset.pageCount,'19');assert.equal(h.decodes(),1);
});
test('native tab selection commits visibility before lazy panel activation',()=>{
  const workspace=readFileSync(new URL('../src/ai-project/project-workspace.js',import.meta.url),'utf8');
  const body=workspace.match(/const select = section => \{([\s\S]*?)\n    \};/)[1],calls=[];
  vm.runInNewContext('(section=>{'+body+"})('assignment-2')",{
    root:{},navigate:()=>calls.push('visible'),onNavigate:()=>calls.push('mount'),
  });
  assert.deepEqual(calls,['visible','mount']);
});

test('both native readers load the clean A4 edition and preserve historical links',async()=>{
  const exportUrl='/api/documentation/docs/exports/fall-2026-successor-v0.10/EXPORT.json';
  const currentExport='/api/documentation/docs/exports/fall-2026-architecture-r1/EXPORT.json';
  const archive='/api/documentation/docs/reference/fall-2026-successor-v0.10/saqr-fall-2026-v0.10.pdf';
  for(const proposal of [false,true]){
    const makeLink=(href,furniture,block=false)=>({href,textContent:'original text',getAttribute:()=>href,
      closest:selector=>selector==='[data-source-id]'?block:furniture});
    const links=[makeLink(exportUrl,true),makeLink(exportUrl,true),makeLink(exportUrl,true,true),makeLink('#source-b001',false),makeLink('/api/documentation/original.pdf',false),makeLink(currentExport,true),makeLink(archive,false)];
    const panel={hidden:false},pages={dataset:{readerMode:'flow',documentExtent:'10 sections · 7 architecture annexes'},children:Array(2),querySelector:s=>s==='#proposal-cover'?{}:null,querySelectorAll:()=>[]};
    const shadow={replaceChildren(css){queueMicrotask(()=>css.onload());},append(){},querySelectorAll:()=>links,querySelector:()=>pages,addEventListener(){}};
    const host={dataset:{},shadowRoot:shadow,closest:()=>panel,replaceChildren(){},dispatchEvent(){}};
    const sourceDocument={querySelector:s=>s==='.sheets'?pages:{},querySelectorAll:()=>[]};
    const requests=[];
    const context=vm.createContext({prepared:false,loaded:false,pending:false,host,sectionId:proposal?'implementation':'assignment-2',proposal,
      URL,queueMicrotask,CustomEvent:class {},renderContents(){},jump(){},fetch:async url=>{requests.push(String(url));return {ok:true,text:async()=>''};},DOMParser:class {parseFromString(){return sourceDocument;}},location:{origin:'http://saqr.local'},createProposalStatus:()=>({element:{},refresh(){},cancel(){}}),proposalStatusStyles:'',document:{createElement:()=>({setAttribute(){}})}});
    vm.runInContext(source.slice(start,end).replaceAll('import.meta.url',"'http://saqr.local/assignment-view.js'"),context);
    await vm.runInContext(`activate('${proposal?'implementation':'assignment-2'}')`,context);
    assert.equal(host.dataset.pageCount,'');assert.equal(host.dataset.documentExtent,'10 sections · 7 architecture annexes');
    assert.equal(requests[0],'http://saqr.local/assets/fall-2026-v0.12-cover-r2-reader/proposal.html');
    for(const link of links.slice(0,2)){assert.equal(link.href,'http://saqr.local'+exportUrl);assert.equal(link.textContent,'original text');}
    assert.equal(links[2].href,'http://saqr.local'+exportUrl);assert.equal(links[2].textContent,'original text');
    assert.equal(links[3].href,'#source-b001');assert.equal(links[4].href,'http://saqr.local/api/documentation/original.pdf');
    assert.equal(links[5].href,'http://saqr.local'+currentExport);
    assert.equal(links[6].href,'http://saqr.local'+archive);
  }
});
