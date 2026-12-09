import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync,existsSync} from 'node:fs';
import {renderComparison,markResultsStale} from '../src/comparisons/table.js';
import {renderCaseJourney} from '../src/components/workflow-view.js';
import {decisionState} from '../src/cases/presentation.js';
import {renderCaseFacts} from '../src/cases/workspace.js';
import {renderK2Field} from '../src/components/k2-action.js';

const root=new URL('../../',import.meta.url);
const read=path=>readFileSync(new URL(path,root),'utf8');

function currentWorkspace(){
  const context=vm.createContext({window:{},URL,URLSearchParams,location:{href:'http://saqr.local/src/ai-project/index.html',pathname:'/src/ai-project/index.html',search:''}});
  for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js'])
    vm.runInContext(read('web/src/ai-project/'+name),context);
  return {workspace:context.window.MAAI_PROJECT_WORKSPACE,catalog:context.window.MAAI_PROJECTS};
}

test('the current A4 reader and matching PDF stay independent of historical Master data',()=>{
  const {workspace,catalog}=currentWorkspace();
  const idea=catalog.ideas.find(i=>i.slug===catalog.projectFocus.id&&i.collection==='current');
  assert.equal(idea.completeProposal.referenceVersion,'3.1');
  assert.match(workspace.currentEditionLabel(),/^Fall 2026 Project Proposal v0\.12 · Cover r3 · 19 A4 pages/);
  const current=workspace.render({section:'implementation'});
  const publication=JSON.parse(read('docs/exports/fall-2026-architecture-r1/EXPORT.json'));
  assert.equal(publication.publication_pdf.pages,26);
  const path=publication.publication_pdf.path;
  const url='/api/documentation/'+path;
  assert.ok(current.includes(`data-project-pdf="${url}"`));
  assert.equal(workspace.assignmentDownload('implementation').href,'/src/ai-project/assets/fall-2026-v0.12-cover-r3-pdf/Saqr_Project_Proposal_Mohammad_Abu_Jafar_v0.12_Cover_r3.pdf');
  assert.equal(workspace.assignmentDownload('assignment-2').href,workspace.assignmentDownload('implementation').href);
  assert.match(current,/Source and previous editions[\s\S]*?Project Proposal v0\.12/);
  assert.doesNotMatch(current,/The current v3\.1 proposal/);
  assert.match(current,/data-proposal-document/);
  assert.match(workspace.currentEditionLabel(),/acceptance unconfirmed/);
  const html=workspace.render({section:'academic'});
  assert.match(html,/Earlier supporting academic overview/);
  assert.doesNotMatch(html,/Current supporting academic overview/);
  assert.match(html,/19 October plan/);
  assert.match(html,/5 October illustrations/);
  assert.match(html,/Supplier Intelligence \(research and qualification\)/);
  assert.doesNotMatch(html,/Five bounded specialist agents|five specialist roles/);
  idea.completeProposal.referenceVersion='test-edition';
  assert.match(workspace.currentEditionLabel(),/^Fall 2026 Project Proposal v0\.12 · Cover r3/);
  assert.doesNotMatch(read('web/src/ai-project/index.html'),/Reference 2.8/);
});

test('all five academic background URLs address the existing native source mount',()=>{
  const css=read('web/src/ai-project/project-workspace.css');
  const urls=[...css.matchAll(/background-image:url\('([^']*academic-plan-[^']*)'\)/g)].map(m=>m[1]);
  assert.equal(urls.length,5);
  for(const url of urls){
    assert.ok(url.startsWith('/src/ai-project/assets/proposal-artwork/'),url);
    assert.ok(existsSync(new URL('web'+url,root)),url);
  }
});

function caseView(){
  return {id:'case',status:'decision_ready',requirements:{requirements:[]},quotations:[],
    suppliers:[{id:'one',qualification_checked_at:'2026-11-01',qualification_status:'qualified'}],
    latest_decision_package:{id:'package',status:'decision_ready',is_stale:false,requirement_version:1,
      recommendation:{supplier_name:'One',reason:'Checked sources',buyer_authority:'Buyer decides',completion:{qualified_supplier_count:2,minimum_qualified_suppliers:2,comparable_offer_count:1,minimum_comparable_quotes:1}},
      comparison:[{supplier_id:'one',supplier_name:'One',eligible:false,total:'100',currency:'AED',unknowns:['Conflicting capacity'],gates:[{key:'capacity',label:'Capacity',status:'unknown',explanation:'Current evidence conflicts',evidence_id:'low',evidence_ids:['low','high']}]}]}};
}

test('case header agrees with current qualification and removes expired results',()=>{
  const view=caseView();view.evidence=[];
  assert.match(renderCaseFacts(view),/1 currently qualified/);
  assert.doesNotMatch(renderCaseFacts(view),/Candidates, not yet qualified/);
  view.suppliers.push({id:'two',qualification_status:'unknown'},
    {id:'old',qualification_status:'qualified',qualification_is_stale:true});
  assert.match(renderCaseFacts(view),/1 currently qualified/);
  assert.match(renderCaseFacts(markResultsStale(view)),/0 currently qualified/);
});

test('comparison displays independent counts and every conflict source',()=>{
  const view=caseView();
  view.latest_decision_package.comparison[0].preferences=[{label:'Warranty',status:'unknown',resolution_reason:'Conflicting warranty claims',evidence_ids:['warranty-a','warranty-b']}];
  view.latest_decision_package.comparison[0].tco={unresolved_components:[{label:'Maintenance',reason:'Current costs conflict',evidence_ids:['cost-a','cost-b']}]};
  const html=renderComparison(view);
  assert.match(html,/>2 \/ 2<\/strong> qualified suppliers/);
  assert.match(html,/>1 \/ 1<\/strong> comparable offers/);
  assert.match(html,/data-evidence="low"/);
  assert.match(html,/data-evidence="high"/);
  for(const id of ['warranty-a','warranty-b','cost-a','cost-b'])assert.ok(html.includes(`data-evidence="${id}"`));
  assert.match(html,/Conflicting warranty claims/);
  assert.match(html,/Current costs conflict/);
});

test('material refresh can invalidate results without replacing edited case fields',()=>{
  const before=caseView();before.requirements={requirements:[{key:'draft',value:'Unsaved input'}]};
  before.qualifications=[{supplier_id:'one',is_stale:false,gates:[{status:'pass'}]}];
  const stale=markResultsStale(before);
  assert.equal(stale.requirements,before.requirements);
  assert.equal(before.latest_decision_package.is_stale,false);
  assert.equal(stale.latest_decision_package.is_stale,true);
  assert.equal(stale.suppliers[0].qualification_status,'needs_check');
  assert.equal(stale.qualifications[0].is_stale,true);
  assert.equal(before.qualifications[0].is_stale,false);
  assert.equal(decisionState(stale).label,'Historical comparison');
  assert.doesNotMatch(renderCaseJourney(stale),/Decide: Decision ready|Qualify: Checks complete/);
  const html=renderComparison(stale);
  assert.match(html,/Historical counts — recheck required/);
  assert.match(html,/evidence, terms or validity/);
  assert.doesNotMatch(html,/Decision-ready recommendation/);
  assert.match(html,/Historical recommendation/);
  assert.doesNotMatch(html,/>Current recommendation</);
});


test('historical comparison uses its exact offer revision instead of later terms',()=>{
  const view=caseView();
  view.latest_decision_package.is_stale=true;
  view.latest_decision_package.comparison[0].quote_revision=2;
  view.quotations=[{supplier_id:'one',revision:3,quantity:2,unit_price:'100',currency:'AED'},
    {supplier_id:'one',revision:2,quantity:200,unit_price:'410',currency:'AED'}];
  view.requirements.requirements=[{key:'quantity',value:900}];
  const html=renderComparison(view);
  assert.match(html,/AED 410 \/ unit/);
  assert.match(html,/Quotation v2 · 200 units/);
  assert.doesNotMatch(html,/AED 100 \/ unit|for 2 units|900 units/);
  view.quotations=view.quotations.slice(0,1);
  const unavailable=renderComparison(view);
  assert.doesNotMatch(unavailable,/AED 100 \/ unit|for 2 units|900 units/);
  assert.match(unavailable,/Quotation v2/);
});

test('shared writing control does not claim a different model produced its draft',()=>{
  const view=caseView();
  view.drafts=[{surface:'decision',supplier_id:null,status:'proposed',id:'d',body:'Review the saved offer.',
    source_ids:[],requirement_version:1,context_fingerprint:view.context_fingerprint,parent_id:null,
    model:{provider:'development_replay',model_id:'fixture',label:'Development replay',latency_ms:1}}];
  const html=renderK2Field(view,{surface:'decision',title:'Decision explanation'});
  assert.doesNotMatch(html,/>K2<|with K2|K2 draft/);
  assert.match(html,/AI draft/);
  assert.match(html,/Provider: development_replay · Model: fixture/);
});
