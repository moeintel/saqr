import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

function harness(){
  const read=name=>readFileSync(new URL('../src/ai-project/'+name,import.meta.url),'utf8');
  const requests=[],downloads=[],label={textContent:'DOWNLOAD PDF',style:{}},icon={},status={};
  const group={querySelector:()=>status};
  const button={dataset:{projectPdf:'/assignment.pdf',pdfFilename:'assignment.pdf'},disabled:false,
    hasAttribute:()=>false,closest:()=>group,querySelector:q=>q==='[data-pdf-label]'?label:icon};
  const root={dataset:{},setAttribute(){},querySelector:q=>q==='[data-project-pdf]'?button:null};
  const context=vm.createContext({window:{matchMedia:()=>({matches:true})},URL,URLSearchParams,
    location:new URL('http://saqr.local/src/ai-project/index.html'),AbortController,TextDecoder,Blob,
    setTimeout:()=>0,clearTimeout(){},fetch:(url)=>new Promise(resolve=>requests.push({url,resolve})),
    document:{body:{append(){}},createElement:()=>({click(){downloads.push(this.download);},remove(){}})}});
  for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js'])vm.runInContext(read(name),context);
  let source=read('project-workspace.js');
  const start=source.lastIndexOf("      const button = event.target.closest('[data-project-pdf],[data-project-ppt]');");
  const end=source.indexOf('\n    });',start);
  assert.ok(start>0&&end>start);
  source=source.replace('  window.MAAI_PROJECT_WORKSPACE=',
    '  window.testContext=updateDocumentContext;window.testDownload=async event=>{'+source.slice(start,end)+'};\n  window.MAAI_PROJECT_WORKSPACE=');
  vm.runInContext(source,context);
  const click=()=>context.window.testDownload({target:{closest:()=>button}});
  const settle=(index,text='%PDF-1.7')=>requests[index].resolve({ok:true,arrayBuffer:async()=>new TextEncoder().encode(text).buffer});
  return {button,label,status,requests,downloads,click,settle,switchTo:panel=>context.window.testContext(root,panel)};
}

test('late Assignment download retains its filename and cannot overwrite another tab controls',async()=>{
  const h=harness(),pending=h.click();
  assert.equal(h.requests[0].url,'/assignment.pdf');
  h.switchTo('implementation');
  const masterLabel=h.label.textContent;
  h.settle(0);await pending;
  assert.deepEqual(h.downloads,['assignment.pdf']);
  assert.equal(h.label.textContent,masterLabel);
  assert.equal(h.status.textContent,'');
  assert.equal(h.button.disabled,false);
});

test('invalid PDF keeps a visible retry state; retry downloads the same document',async()=>{
  const h=harness();let pending=h.click();h.settle(0,'<html>not PDF');await pending;
  assert.equal(h.button.dataset.downloadState,'error');assert.equal(h.downloads.length,0);
  assert.match(h.label.textContent,/Retry/);assert.equal(h.button.disabled,false);
  pending=h.click();h.settle(1);await pending;
  assert.deepEqual(h.downloads,['assignment.pdf']);assert.equal(h.status.textContent,'PDF download started.');
});
