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
  const pages={children:Array(19),querySelectorAll:()=>[image]};
  const host={dataset:{},shadowRoot:{querySelector:()=>pages},closest:selector=>selector==='[data-sourcing-panel]'?panel:null,replaceChildren(){},dispatchEvent(){}};
  const context=vm.createContext({prepared:true,loaded:false,pending:false,host,sectionId:'assignment-2',proposal:false,
    CustomEvent:class {},renderContents(){}});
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
