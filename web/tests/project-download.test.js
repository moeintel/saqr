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
  return {assignmentDownload:context.window.MAAI_PROJECT_WORKSPACE.assignmentDownload,button,label,status,requests,downloads,click,settle,switchTo:panel=>context.window.testContext(root,panel)};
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

test('NLP toolbar exposes the real historical PDF edition without changing current proposal downloads',()=>{
  const h=harness(),pdf=h.assignmentDownload('nlp-proposal');
  assert.equal(pdf.visibleLabel,'Historical October PDF');
  assert.equal(pdf.label,'Download historical October Applied NLP PDF');
  assert.match(pdf.title,/October photography/);assert.match(pdf.title,/No approved current R6 PDF exists/);
  assert.match(pdf.href,/harness-executive-control-nlp\.pdf$/);
  const boot=readFileSync(new URL('../src/ai-project/boot.js',import.meta.url),'utf8');
  const start=boot.indexOf('function mountSectionDownload(section)'),end=boot.indexOf('function controlsNotice(',start);
  let actual,oldRemoved=0;
  const controls={querySelector:()=>({remove(){oldRemoved++;}}),prepend(anchor){actual=anchor;}};
  const context=vm.createContext({workspace:{assignmentDownload:h.assignmentDownload},controlsHost:{querySelector:()=>controls},
    document:{createElement:tag=>({tag,attributes:{},children:[],setAttribute(k,v){this.attributes[k]=v;},append(node){this.children.push(node);}})},renderFamilyIcon:()=>'<svg></svg>'});
  vm.runInContext(boot.slice(start,end),context);
  vm.runInContext("mountSectionDownload('nlp-proposal')",context);
  assert.equal(actual.children[0].textContent,'Historical October PDF');
  assert.equal(actual.attributes['aria-label'],pdf.label);assert.equal(actual.title,pdf.title);
  assert.equal(actual.href,pdf.href);assert.equal(actual.download,pdf.filename);
  for(const section of ['implementation','assignment-2']){
    vm.runInContext(`mountSectionDownload('${section}')`,context);
    assert.equal(actual.children[0].textContent,'Download proposal PDF');
    assert.match(actual.href,/fall-2026-v0\.12-cover-r3-pdf\/Saqr_Project_Proposal_Mohammad_Abu_Jafar_v0\.12_Cover_r3\.pdf$/);
    assert.match(actual.title,/Cover r3/);
    assert.doesNotMatch(actual.title,/October/);
  }
  assert.equal(oldRemoved,3);
});

test('both current proposal controls download the matching Cover r3 PDF',()=>{
  const h=harness(),proposal=h.assignmentDownload('implementation'),assignment=h.assignmentDownload('assignment-2');
  assert.equal(proposal.href,'/src/ai-project/assets/fall-2026-v0.12-cover-r3-pdf/Saqr_Project_Proposal_Mohammad_Abu_Jafar_v0.12_Cover_r3.pdf');
  assert.equal(assignment.href,proposal.href);
  assert.equal(proposal.filename,'Saqr_Project_Proposal_Mohammad_Abu_Jafar_v0.12_Cover_r3.pdf');
  assert.equal(assignment.filename,proposal.filename);
  assert.equal(proposal.visibleLabel,'Download proposal PDF');
  assert.match(proposal.title,/Current Project Proposal · v0\.12 \/ Cover r3 · 19 A4 pages/);
  const reader=readFileSync(new URL('../src/ai-project/assets/fall-2026-v0.11-reader/proposal.html',import.meta.url),'utf8');
  assert.match(reader,/href="\/api\/documentation\/docs\/reference\/fall-2026-successor-v0\.10\/saqr-fall-2026-v0\.10-architecture-r1\.pdf">Previous approved PDF · v0.10 \/ Architecture r1/);
  assert.doesNotMatch(h.assignmentDownload('nlp-proposal').href,/architecture-r1/);
});

test('current NLP checklist preserves the R6 source and distinguishes missing approved export',()=>{
  const checklist=readFileSync(new URL('../../docs/assessments/applied_nlp/requirements-checklist.md',import.meta.url),'utf8');
  assert.match(checklist,/Adopted 17 November R6 proposal and native reader/);
  assert.match(checklist,/October photography PDF is historical/);
  assert.match(checklist,/No approved current R6 PDF exists/);
  assert.match(checklist,/four official headings|five official headings/i);
  assert.match(checklist,/Four-way retrieval/);
});
