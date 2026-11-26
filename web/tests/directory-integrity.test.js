import test from 'node:test';
import assert from 'node:assert/strict';
import {directoryPayload,directoryDefaults,renderDirectory} from '../src/directory.js';

const old={id:'legacy',version:3,data_label:'user_supplied',references:{},legacy_money_fields:['Unit Price'],
  fields:{'Offer Record ID':'OLD','Supplier ID':'SUP','Item or Service':'Equipment',
    'Scope and Deliverables':'Unit supply','Currency':'USD','Unit':'unit','Unit Price':9007199254740994,
    'Notes':'Original note'},source_quotation_id:null};

function form(record=old,{replacement='',reviewed=false,quotation='',changedLegacy}={}){
  const inputs=Object.entries(record.fields).map(([name,value])=>({dataset:{directoryField:name},
    value:name==='Notes'?'Only notes changed':name==='Unit Price'&&changedLegacy!==undefined?changedLegacy:String(value)}));
  const replacements=[{dataset:{directoryReplacement:'Unit Price'},value:replacement}];
  const values={directory_principals:{value:''},directory_case:{value:'case'},directory_evidence:{value:''},
    directory_quotation:{value:quotation},directory_money_reviewed:{checked:reviewed}};
  return {querySelectorAll:selector=>selector==='[data-directory-field]'?inputs:replacements,
    elements:{namedItem:name=>values[name]}};
}

test('notes-only legacy payload omits price and preserves version/source metadata',()=>{
  const payload=directoryPayload(form(),old,'Offers','recorded');
  assert.equal(Object.hasOwn(payload.fields,'Unit Price'),false);
  assert.equal(payload.fields.Notes,'Only notes changed');
  assert.equal(payload.expected_version,3);
  assert.equal(payload.source_quotation_id,null);
  assert.equal(old.fields['Unit Price'],9007199254740994);
});

test('historical scientific strings are omitted without normalization',()=>{
  for(const value of ['1E-7','-0E-7','1E-98']){
    const record={...old,fields:{...old.fields,'Unit Price':value}};
    assert.equal(Object.hasOwn(directoryPayload(form(record),record,'Offers','recorded').fields,'Unit Price'),false);
    assert.equal(record.fields['Unit Price'],value);
  }
});

test('attempted legacy value changes are reported rather than ignored',()=>{
  assert.throws(()=>directoryPayload(form(old,{changedLegacy:'5'}),old,'Offers','recorded'),/saved legacy amount was changed/);
});

test('replacement uses exact string and requires deliberate review/source choice',()=>{
  assert.throws(()=>directoryPayload(form(old,{replacement:'9007199254740993.01'}),old,'Offers','recorded'),/Review the exact replacements/);
  assert.throws(()=>directoryPayload(form(old,{replacement:'9007199254740993.01',reviewed:true}),old,'Offers','recorded'),/quotation ID/);
  const p=directoryPayload(form(old,{replacement:'9007199254740993.01',reviewed:true,quotation:'quote'}),old,'Offers','recorded');
  assert.equal(p.fields['Unit Price'],'9007199254740993.01');
  assert.equal(p.source_quotation_id,'quote');
  assert.equal(Object.hasOwn(p,'directory_money_reviewed'),false);
});

test('new exact monetary strings retain tiny, negative and signed-zero forms in payload',()=>{
  for(const value of ['0.0000001','-0.0000000','-5.25','0.'+'0'.repeat(97)+'1']){
    const record={...old,legacy_money_fields:[],fields:{...old.fields,'Unit Price':value}};
    assert.equal(directoryPayload(form(record),record,'Offers','recorded').fields['Unit Price'],value);
  }
});

function render(record=old,editing=true){
  const fields=Object.keys(record.fields).map((name,index)=>({name,core:index<4,meaning:'Fictional field',width:20}));
  const d={...directoryDefaults(),loaded:true,kind:'Offers',items:[record],template:{sheets:[{name:'Offers',grain:'One scoped offer',fields}]},
    editing:editing?record:null,selected:editing?null:{...record,unresolved:[],owner_id:'owner',access_scope:'Restricted'}};
  return renderDirectory(d,{principal:{id:'owner',roles:['buyer']}});
}

test('legacy editor retains existing form and shows explicit unverified/replacement controls',()=>{
  const html=render();
  assert.match(html,/data-directory-form/);
  assert.match(html,/Legacy prices remain unverified/);
  assert.match(html,/data-directory-field="Unit Price"[^>]*readonly/);
  assert.match(html,/data-directory-replacement="Unit Price"/);
  assert.match(html,/name="directory_money_reviewed"/);
  assert.match(html,/Original quotation ID/);
  assert.match(html,/Save record/);
});

test('bound legacy source remains immutable and documentary unknowns are visible',()=>{
  const bound={...old,source_quotation_id:'quote',unstated_money_fields:['Tax Amount']};
  assert.doesNotMatch(render(bound),/data-directory-replacement=/);
  assert.match(render(bound),/original source binding is immutable/i);
  const details=render(bound,false);
  assert.match(details,/Legacy monetary fields remain unverified/);
  assert.match(details,/Not stated in the linked quotation: Tax Amount/);
  assert.match(details,/These documentary values remain unverified/);
});
