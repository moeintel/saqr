import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
import {decodeValue} from '../src/requests/form.js';
import {renderTab} from '../src/cases/workspace.js';
import {renderResearchMethods} from '../src/agents/research-methods.js';

const root=new URL('../../',import.meta.url);

test('historical concepts and current agent instructions retain durable research controls',()=>{
  const html=readFileSync(new URL('docs/history/prototypes/five-agents-concepts.html',root),'utf8');
  const pages=JSON.parse(html.match(/<script[^>]*type="application\/json"[^>]*>([\s\S]*?)<\/script>/)[1]).pages;
  for(const key of ['research/map','research/explanation','team/map','team/explanation']){
    assert.match(pages[key].html,/Current implementation · automatic discovery/);
    assert.match(pages[key].html,/finite collection jobs/);
    assert.doesNotMatch(pages[key].html,/proposal v1\.7/i);
  }
  assert.match(pages['research/map'].html,/known source observation date/);
  assert.match(pages['research/explanation'].html,/does not inherit an old company ID/);
  const preserved=JSON.parse(readFileSync(new URL('docs/governance/implementation/market-research-final-audit-2026-10-18/CONCEPT_VIEWS_PRESERVED.json',root)));
  const clarification=JSON.parse(readFileSync(new URL('docs/governance/implementation/outreach-design-clarification-2026-10-19/APPROVED_SCOPE.json',root)));
  const adopted=JSON.parse(readFileSync(new URL('docs/governance/implementation/master-v2-adoption-2026-10-19/CONCEPT_SOURCE_REFERENCES.json',root)));
  for(const [key,hash] of Object.entries(preserved)){
    const expected=adopted[key]||(key.startsWith('outreach/')?clarification.conceptViewsAfter[key]:hash);
    assert.equal(createHash('sha256').update(pages[key].html).digest('hex'),expected,key);
  }
  const instructions=readFileSync(new URL('AGENTS.md',root),'utf8');
  assert.match(instructions,/Evidence creation time is not a source date/);
  assert.match(instructions,/every admitted item is inspected/);
});

test('both evidence forms expose a source date without inventing a default',()=>{
  const html=renderTab({status:'active',evidence:[],suppliers:[],documents:[],completion:{tco:{components:[]}}},'evidence');
  assert.equal((html.match(/name="observed_at" type="date"/g)||[]).length,2);
  assert.doesNotMatch(html,/name="observed_at"[^>]*value=/);
});

test('an old recorded resolution is visibly awaiting review',()=>{
  const html=renderResearchMethods({status:'active',evidence:[],research:{status:'needs_review',state:{sources:[],supplier_questions:[{id:'q',supplier_id:'s',question:'Confirm the requested date?',reason:'Current availability',status:'needs_review',requirement_version:1,answer:'An old reply',answer_supported:false}]}}});
  assert.match(html,/needs review · brief v1/);
  assert.match(html,/Unverified recorded answer/);
  assert.match(html,/Undated or stale replies stay unverified/);
});

test('saving either evidence form sends the chosen observation date or an explicit unknown',async()=>{
  const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
  for(const formId of ['evidence-form','lifecycle-cost-form'])for(const chosen of ['2026-10-18','']){
    const values={observed_at:chosen,supplier_id:'s',claim_key:'capacity',claim_type:'supplier_claim',value:'Capacity unknown',evidence_status:'supplier_stated',source_label:'Reply',passage:'Exact source words',scope:'case',component:'cost',currency:'AED',amount:'100',included:'false'};
    const saved=[];
    class FormData {get(key){return values[key]||null;}}
    const context=vm.createContext({decodeValue,FormData,window:{},document:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],api:{addEvidence:async(id,payload)=>saved.push(payload)}});
    vm.runInContext(app+'\nstate.current={id:"case",evidence:[],completion:{tco:{components:[{key:"cost",period:"annual"}]}}};mutation=async(button,form,operation)=>operation();refreshCurrent=async()=>{};toast=()=>{};this.submit=contentSubmit;',context);
    await context.submit({preventDefault(){},target:{id:formId,dataset:{},classList:{contains:()=>false}}});
    assert.equal(saved.length,1);
    assert.equal(saved[0].observed_at,chosen?'2026-10-18T00:00:00+00:00':null);
  }
});
