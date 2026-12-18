import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import vm from 'node:vm';
import {readStep,reviewSummary,reviewPanel} from '../src/agents/condition-review.js';

const names=['First <issuer>', 'Other'];
const condition={text:'Pay after delivery',kind:'other',source:{page:1,excerpt:'Pay after delivery'}};
const review={stage:'new',version:0,history:[],reviewers:[],documents:names.map((filename,i)=>({filename,id:'document_'+i,sha256:'a'.repeat(64)}))};

test('only eligible controllers set up a blind review and blank form has no network access',async()=>{
  assert.doesNotMatch(reviewSummary(null,names,false),/data-condition-review/);
  assert.match(reviewSummary(null,names,true),/Set up review/);
  const html=reviewPanel(review,names,'case_test');
  assert.match(html,/case_test\/documents\/.*\/original/);
  assert.match(html,/condition-worksheet.html/);
  assert.doesNotMatch(html,/after delivery|<issuer>|Match predictions/);
  const page=await readFile(new URL('../src/agents/condition-worksheet.html',import.meta.url),'utf8');
  assert.match(page,/default-src 'none'/);
  assert.doesNotMatch(page,/\b(fetch|XMLHttpRequest|WebSocket|localStorage)\b|https?:/);
  const script=page.split('<script>')[1].split('</script>')[0];
  const elements={},id=k=>elements[k]??={children:[],childElementCount:0};
  let blob;
  vm.runInNewContext(script,{document:{getElementById:id,querySelector:id,createElement:()=>({click(){}})},
    crypto,URL:{createObjectURL:b=>{blob=b;}},Blob,setTimeout:()=>{}});
  id('pdf').files=[new File(['abc'],'source.pdf')];
  await id('pdf').onchange();
  id('name').value='Test only';
  id('empty').checked=true;
  id('form').onsubmit({preventDefault(){}});
  const sheet=JSON.parse(await blob.text());
  assert.equal(sheet.sha256,'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad');
  assert.equal(sheet.empty_reviewed,true);
  const form=new FormData();
  await assert.rejects(readStep(form,review,'labels'),/four JSON/);
  for(let i=0;i<4;i++)form.append('sheets',blob,i+'.json');
  assert.equal((await readStep(form,review,'labels')).sheets.length,4);
});

test('reference stays separate from predictions and partial saves reject incomplete rows',async()=>{
  const unit={unit:'u',affected_term:'order',condition,reviewers:['One'],side:0};
  const data={...review,stage:'labels',proposals:[unit],predictions:[{prediction:'0:0',side:0,condition}]};
  const html=reviewPanel(data,names);
  assert.match(html,/Lock reference/);
  assert.doesNotMatch(html,/Prediction 1/);
  const match={...data,stage:'reference',reference:[unit],resolution:{adjudicator:'Test',reason:'Verified'}};
  assert.match(reviewPanel(match,names),/No conditions predicted/);
  const values=new FormData();
  values.set('person','Reviewer');
  values.set('match0:0','none');
  await assert.rejects(readStep(values,data,'progress'),/Complete/);
  for(const [k,v] of Object.entries({citation:'no',critical:'yes',reason:'Wrong scope'}))values.set(k+'0:0',v);
  const step=await readStep(values,data,'progress');
  assert.deepEqual(step.judgments,[{prediction:'0:0',match:null,false_critical_claim:true,citation_correct:false,reason:'Wrong scope'}]);
  assert.match(reviewPanel({...match,stage:'matching',matching:step},names),/value="none" selected/);
});

test('counts are distinct from coverage and missing values stay unavailable',()=>{
  const left={tp:1,fp:0,fn:0,precision:1,recall:1,f1:1};
  const right={tp:0,fp:0,fn:1,precision:null,recall:0,f1:0};
  const combined={tp:1,fp:0,fn:1,precision:1,recall:.5,f1:2/3};
  const html=reviewSummary({stage:'scored',version:3,scores:{suppliers:[left,right],combined,
    errors:[{kind:'Missed',condition,side:1}],citation_errors:0,critical_false:0,empty_reference_claims:0}},names,true);
  assert.match(html,/66.7%/);
  assert.match(html,/N\/A/);
  assert.match(html,/Source · page 1/);
  assert.doesNotMatch(html,/unscored|<issuer>/);
});
