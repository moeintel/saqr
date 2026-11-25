import test from 'node:test';
import assert from 'node:assert/strict';
import {renderComparison} from '../src/comparisons/table.js';
import {renderTab} from '../src/cases/workspace.js';
import {renderAgentWorkspace, renderAgentWorkLayout} from '../src/agents/workspace.js';
import {renderWorkingSheet} from '../src/agents/working-sheet.js';
import {renderQuotationRegister, renderQuotationHistory} from '../src/engage/inbox.js';
import {quotedTotalChange} from '../src/cases/quotation-revision.js';

function fixture(amount, currency = 'AED') {
  const source = {page:1, excerpt:'Fictional source for presentation tests only.'};
  const line = {id:'line-1', category:'Equipment', description:'Fictional item', quantity:'1',
    duration:null, unit:'unit', rate_basis:'quantity', unit_rate:amount, quoted_total:amount,
    calculated_total:amount, formula:'Retained calculation', source};
  const offer = {supplier_name:'Fictional supplier', currency, lines:[line], conditions:[],
    quoted_grand_total:amount, quoted_total_basis:'including_tax'};
  const quote = {id:'quote-1', supplier_id:'supplier-1', revision:1, serial_number:1,
    currency, commercial:offer, quoted_grand_total:amount, quoted_total_basis:'including_tax',
    quantity:1, terms:{}, source_evidence_id:'source-1', source_message_id:'reply-1'};
  return {id:'case-1', title:'Fictional formatting case', description:'Authored renderer check.',
    category:'Equipment', jurisdiction:'UAE', status:'active', active_requirement_version:1,
    current_requirements:[], original_requirements:[], requirements:{requirements:[]},
    requirement_versions:[], suppliers:[{id:'supplier-1', name:'Fictional supplier'}],
    quotations:[quote], evidence:[], documents:[], messages:[], questions:[], drafts:[],
    generation_drafts:[], activity:[], qualifications:[], completion:{minimum_comparable_quotes:1},
    mandate:{allowed_actions:[], allowed_recipients:[]},
    agent_analyses:[{id:'analysis-1', agent:'comparison', status:'recorded', document_id:'document-1',
      body:{offer, assessment:{currency, known_subtotal:amount, before_tax:amount,
        conditional_total:amount, commercial_action:'APPROVE', lines:[line],
        charges:[{description:'Fictional fee', amount, calculated_amount:amount, source}],
        questions:[], benchmarks:[]}}}],
    latest_decision_package:{status:'decision_ready', is_stale:false, requirement_version:1,
      recommendation:{supplier_name:'Fictional supplier', reason:'Retained recommendation.',
        buyer_authority:'Buyer decides', commercial_action:'APPROVE'},
      comparison:[{supplier_id:'supplier-1', supplier_name:'Fictional supplier', quote_revision:1,
        gates:[], unknowns:[], eligible:true, currency, total:amount,
        ranking:{score:'0.5', criteria:[]},
        tco:{total:amount, years:1, method:'Retained method', components:[{label:'Maintenance',
          amount, multiplier:'1', included_in_offer:false, evidence_id:'source-1'}]},
        purchase_budget:{status:'within_budget', limit:amount, difference:'0.00'}}]}};
}

function render(data) {
  const quote = data.quotations[0];
  const commercial = renderAgentWorkspace(data, 'comparison', 'supplier-1');
  const layout = renderAgentWorkLayout(data, 'comparison', '');
  const thread = {case_id:data.id, supplier_id:'supplier-1', supplier_name:'Fictional supplier',
    case_title:data.title, case_reference:'PR-001', quotations:data.quotations};
  return {decision:renderComparison(data), cases:renderTab(data, 'desk'),
    suppliers:renderTab(data, 'suppliers', 'supplier-1'),
    assessment:commercial.split('<article class="agent-analysis')[1],
    map:layout.split('id="agent-result-map"')[1]?.split('id="agent-work-tools"')[0] || '',
    sheet:renderWorkingSheet(data, 'comparison'),
    register:renderQuotationRegister([{...thread, offer:quote}], 'fixture'),
    history:renderQuotationHistory(thread, quote.id, 'fixture')};
}

test('recorded stale benchmark figures remain inspectable as historical evidence',()=>{
  const data=fixture('100.00');const analysis=data.agent_analyses[0];
  analysis.body.assessment.benchmark_status='Supported comparable observations available';
  analysis.body.assessment.benchmarks=[{line_id:'line-1',evidence_id:'benchmark-source',difference_percent:'10',conditional_opportunity:'9007199254740993.12',outcome:'Not a realized saving'}];
  analysis.is_stale=false;
  const current=renderAgentWorkspace(data,'comparison','supplier-1');
  assert.doesNotMatch(current,/Historical benchmark assessment/);
  analysis.is_stale=true;const original=JSON.stringify(analysis);
  const historical=renderAgentWorkspace(data,'comparison','supplier-1');
  assert.match(historical,/Historical benchmark assessment/);assert.match(historical,/do not authorize a current financial comparison/);
  assert.match(historical,/Historical line line-1: 10% rate difference/);assert.match(historical,/data-evidence="benchmark-source"/);
  assert.equal(JSON.stringify(analysis),original);
});

const amounts = [
  ['ordinary', '145950.00', '145,950.00', '145,950'],
  ['large', '9007199254740993.01', '9,007,199,254,740,993.01', '9,007,199,254,740,993.01'],
  ['negative', '-1234.50', '-1,234.50', '-1,234.5'],
  ['large negative', '-9007199254740993.01', '-9,007,199,254,740,993.01', '-9,007,199,254,740,993.01'],
  ['zero', '0', '0.00', '0'],
  ['decimal zero', '0.00', '0.00', '0'],
  ['negative zero', '-0.00', '-0.00', '-0'],
  ['existing rounding', '1234.56789', '1,234.57', '1,234.57'],
];

for (const [name, input, fixed, compact] of amounts) {
  test(`${name}: all monetary displays retain exact-string precision and their conventions`, () => {
    const data = fixture(input), original = structuredClone(data), html = render(data);
    const currencyAmount = fixed.startsWith('-') ? `-AED\u00a0${fixed.slice(1)}` : `AED\u00a0${fixed}`;
    for (const key of ['decision', 'cases', 'suppliers']) {
      assert.ok(html[key].includes(currencyAmount), `${key}: ${currencyAmount}`);
    }
    for (const label of ['Recalculated subtotal', 'Before additional tax', 'Conditional total']) {
      assert.ok(html.assessment.includes(`<dt>${label}</dt><dd>${fixed} AED</dd>`), label);
    }
    assert.ok(html.assessment.includes(`<br>${fixed} AED<br>`), 'calculated line amount');
    assert.ok(html.assessment.includes(`Fictional fee:</strong> ${fixed} AED → ${fixed} AED`), 'charge amounts');
    assert.ok(html.map.includes(`AED ${compact}`), 'specialist comparison map');
    assert.ok(html.sheet.includes(`AED ${fixed}`), 'working sheet');
    for (const key of ['register', 'history']) assert.ok(html[key].includes(`AED ${compact}`), key);
    assert.deepEqual(data, original, 'rendering must not change records or calculations');
    assert.match(html.decision, /Weighted score 0\.5000/);
    assert.match(html.decision, /data-evidence="source-1"/);
    assert.match(html.decision, /Quotation v1/);
  });
}

for (const currency of [null, 'UNKNOWN', '$$$']) {
  test(`unknown currency ${currency}: existing fallback meanings remain exact`, () => {
    const html = render(fixture('9007199254740993.01', currency));
    for (const key of ['decision', 'cases', 'suppliers']) {
      assert.ok(html[key].includes('9,007,199,254,740,993.01 · currency unknown'), key);
    }
    assert.ok(html.assessment.includes(`9,007,199,254,740,993.01 ${currency || 'currency unknown'}`));
    if (currency) {
      for (const key of ['map', 'sheet', 'register', 'history']) {
        assert.ok(html[key].includes(`${currency} 9,007,199,254,740,993.01`), key);
      }
    } else {
      assert.doesNotMatch(html.map + html.sheet, /9,007/);
      assert.match(html.register + html.history, /Amount unresolved/);
    }
  });
}

test('unknown-currency fallback keeps its existing three-place rounding', () => {
  const html = render(fixture('1234.56789', null));
  for (const key of ['decision', 'cases', 'suppliers']) {
    assert.ok(html[key].includes('1,234.568 · currency unknown'), key);
  }
});

test('other valid currency codes and legacy numeric values keep their display conventions', () => {
  const html = render(fixture(1234.5, 'EUR'));
  for (const key of ['decision', 'cases', 'suppliers']) assert.ok(html[key].includes('€1,234.50'), key);
  assert.ok(html.assessment.includes('1,234.50 EUR'));
  assert.ok(html.sheet.includes('EUR 1,234.50'));
  assert.ok(html.map.includes('EUR 1,234.5'));
});

for (const missing of [null, undefined]) {
  test(`missing amount ${missing}: unknown stays separate from zero`, () => {
    const html = render(fixture(missing));
    assert.match(html.decision, /<strong>Unknown<\/strong>/);
    assert.match(html.assessment, /<dt>Conditional total<\/dt><dd>Unknown<\/dd>/);
    assert.match(html.register + html.history, /Total unstated/);
    for (const key of Object.keys(html)) assert.doesNotMatch(html[key], /(?:AED[\s\u00a0]+0\.00|NaN)/, key);
  });
}

for (const zero of ['0', '0.00', '-0.00', '+0.000', '0E-330', '.000', '0.']) {
  test(`purchase cap: ${zero} is exact zero`, () => {
    const data = fixture('145950.00');
    data.latest_decision_package.comparison[0].purchase_budget.difference = zero;
    assert.match(renderComparison(data), /At the purchase cap/);
  });
}

for (const difference of ['0.01', '-0.01', '1E-330', '-1E-330', '0.' + '0'.repeat(330) + '1']) {
  test(`purchase cap: nonzero ${difference.length > 40 ? 'tiny decimal' : difference} never becomes exact zero`, () => {
    const data = fixture('145950.00');
    data.latest_decision_package.comparison[0].purchase_budget.difference = difference;
    const html = renderComparison(data);
    assert.doesNotMatch(html, /At the purchase cap/);
    assert.match(html, /under budget/);
  });
}

test('large purchase differences, lifecycle totals and components keep their cents', () => {
  const data = fixture('9007199254740993.01');
  data.latest_decision_package.comparison[0].purchase_budget.difference = '9007199254740993.02';
  const html = renderComparison(data);
  assert.ok(html.includes('AED\u00a09,007,199,254,740,993.02 under budget'));
  assert.ok(html.includes('cap AED\u00a09,007,199,254,740,993.01'));
  assert.ok(html.includes('Lifecycle cost: AED\u00a09,007,199,254,740,993.01'));
  assert.ok(html.includes('Maintenance: AED\u00a09,007,199,254,740,993.01'));
});

test('unverified, over-budget, ineligible and historical presentations retain their gates', () => {
  const data = fixture('9007199254740993.01'), row = data.latest_decision_package.comparison[0];
  row.eligible = false;
  row.purchase_budget = {status:'unverified', limit:'160000', difference:null};
  let html = render(data);
  assert.match(html.decision, /Not comparable/);
  assert.match(html.decision, /Budget check needs a verified all-in AED total/);
  assert.doesNotMatch(html.map, /9,007/);
  assert.match(html.sheet, /Review open terms/);
  row.purchase_budget = {status:'over_budget', limit:'160000', difference:'9007199254740993.01'};
  html = render(data);
  assert.ok(html.map.includes('AED 9,007,199,254,740,993.01'));
  assert.match(html.decision, /over budget/);
  data.latest_decision_package.is_stale = true;
  html = render(data);
  assert.match(html.decision, /Refresh required/);
  assert.doesNotMatch(html.decision, /under budget|over budget|Weighted score/);
  assert.equal(html.map, '');
});

test('Engage and revision changes preserve adjacent cents, original links and tax-basis labels', () => {
  const data = fixture('9007199254740993.02'), latest = data.quotations[0];
  const prior = {...latest, id:'quote-prior', revision:1, quoted_grand_total:'9007199254740993.01',
    commercial:{...latest.commercial, quoted_grand_total:'9007199254740993.01'}};
  latest.revision = 2; latest.prior_quote = prior;
  data.quotations.push(prior);
  const change = 'AED 9,007,199,254,740,993.01 → AED 9,007,199,254,740,993.02';
  assert.equal(quotedTotalChange(latest, prior), change);
  const supplier = renderTab(data, 'suppliers', 'supplier-1');
  assert.ok(supplier.includes(change), 'Cases quotation change');
  assert.ok(supplier.includes('AED\u00a09,007,199,254,740,993.01'), 'earlier quotation total');
  assert.match(supplier, /data-quotation-id="quote-prior"/);
  const thread = {case_id:data.id, supplier_id:'supplier-1', supplier_name:'Fictional supplier',
    case_title:data.title, quotations:data.quotations};
  for (const html of [renderQuotationRegister([{...thread, offer:latest}], 'fixture'),
    renderQuotationHistory(thread, latest.id, 'fixture')]) {
    assert.ok(html.includes(change));
    assert.match(html, /Original reply/);
    assert.match(html, /quote-1/);
  }
  assert.equal(quotedTotalChange(latest, {...prior, currency:'USD', commercial:{...prior.commercial, quoted_total_basis:'before_tax'}}),
    'USD 9,007,199,254,740,993.01 (before tax) → AED 9,007,199,254,740,993.02 (including tax)');
  assert.equal(quotedTotalChange({...latest, commercial:{...latest.commercial, quoted_grand_total:null}, quoted_grand_total:null}, prior),
    'AED 9,007,199,254,740,993.01 → Unstated');
});

for(const [before,after,expected] of [
  ['0.000000000000000000001','0.000000000000000000002'],
  ['0','0.'+'0'.repeat(97)+'1'],
  ['1.0E-21','2.0E-21','AED 0.000000000000000000001 → AED 0.000000000000000000002'],
  ['1E-200','2E-200','AED 1E-200 → AED 2E-200'],
]) test(`Cases and both Engage consumers retain the exact revision to ${after}`,()=>{
  const data=fixture(after),latest=data.quotations[0];
  const prior={...latest,id:'quote-prior',revision:1,quoted_grand_total:before,
    commercial:{...latest.commercial,quoted_grand_total:before}};
  latest.revision=2;latest.prior_quote=prior;data.quotations.push(prior);
  const change=expected??`AED ${before} → AED ${after}`;
  const thread={case_id:data.id,supplier_id:'supplier-1',supplier_name:'Fictional supplier',
    case_title:data.title,quotations:data.quotations};
  for(const html of [renderTab(data,'suppliers','supplier-1'),
      renderQuotationRegister([{...thread,offer:latest}],'fixture'),renderQuotationHistory(thread,latest.id,'fixture')]){
    assert.ok(html.includes(change),'exact difference is readable in the actual consumer');
    assert.match(html,/quote-1/,'current offer link retained in each consumer');
  }
  assert.match(renderTab(data,'suppliers','supplier-1'),/data-quotation-id="quote-prior"/);
  assert.match(renderQuotationHistory(thread,latest.id,'fixture'),/quotation=quote-prior/);
});


test('Research uses backend exact-zero identity for tiny positive, zero and unsupported rates',async()=>{
  const {renderResearch}=await import('../src/agents/research.js');
  const data={id:'fictional',description:'Fictional sourcing',category:'test',jurisdiction:'UAE',status:'active',
    research:{status:'prepared',usage:{requests:0,cost_aed:'0',estimated:false},state:{goal:'Fictional source search',location:'UAE',depth:'standard',price_rates:['0','1E-400','0'],limits:{max_requests:4},conversation:[]}},
    suppliers:[],documents:[],evidence:[],current_requirements:[],requirements:{requirements:[]},agent_analyses:[],activity:[]};
  for(const [zero,status,want] of [[false,'supported','Configured AED rates support a cost estimate'],[true,'supported','Configured model/API rates are zero'],[null,'unsupported','Rates unavailable — review required']]){
    data.research.price_rates_zero=zero;data.research.rate_accounting_status=status;
    const html=renderResearch(data);
    assert.ok(html.includes(want));
    if(zero!==true)assert.doesNotMatch(html,/Configured model\/API rates are zero/);
  }
});

// Current accounting tests import live modules. Only dated source custody uses
// the one explicitly approved R5 predecessor.
test('R5 historical custody is exact and scoped; unrelated live inputs are unchanged',async()=>{
 const {readFileSync}=await import('node:fs');
 const {createHash}=await import('node:crypto');
 const {gunzipSync}=await import('node:zlib');
 const {beforeNovemberRecovery}=await import('./helpers/historical-files.js');
 const root=new URL('../../',import.meta.url),hash=bytes=>createHash('sha256').update(bytes).digest('hex');
 const fixture=readFileSync(new URL('web/tests/fixtures/r5-case-measurements-predecessor.py.gz',root));
 assert.equal(hash(fixture),'f42d3e6d7261954a2d69a746c33fed1b2c12ec7f71ee377692551195e80b1682');
 const original=gunzipSync(fixture),livePath=new URL('backend/src/saqr/storage/case_measurements.py',root);
 assert.equal(hash(original),'c737b00684f02c62d0fc1c85ced987e2851394b54d9acc02e4e229958ab68053');
 assert.deepEqual(beforeNovemberRecovery(livePath),original);
 assert.notEqual(hash(readFileSync(livePath)),hash(original));
 assert.match(readFileSync(livePath,'utf8'),/exact_sum/);
 const helper=readFileSync(new URL('web/tests/helpers/historical-files.js',root),'utf8');
 const scopedBranch=helper.slice(helper.indexOf('export function beforeNovemberRecovery'),helper.indexOf('const readBeforeFourRole'));
 assert.equal((scopedBranch.match(/case_measurements\.py/g)||[]).length,1);
 for(const name of ['backend/src/saqr/controls/budget.py','backend/src/saqr/contracts/money.py','web/src/agents/research.js']){
  const path=new URL(name,root);assert.deepEqual(beforeNovemberRecovery(path),readFileSync(path),name+' stays live');
 }
});

test('R5 deployment custody retains exact historical bytes and leaves the current guide live',async()=>{
 const {readFileSync}=await import('node:fs');
 const {createHash}=await import('node:crypto');
 const {gunzipSync}=await import('node:zlib');
 const {beforeNovemberRecovery}=await import('./helpers/historical-files.js');
 const root=new URL('../../',import.meta.url),hash=bytes=>createHash('sha256').update(bytes).digest('hex');
 const packed=readFileSync(new URL('web/tests/fixtures/r5-deploy-readme-predecessor.md.gz',root));
 assert.equal(hash(packed),'9441fbe1319531c38021d14b9d1ab4ba33d59caf96b932bacf0b5f688c373dc2');
 const original=gunzipSync(packed),path=new URL('deploy/README.md',root),live=readFileSync(path);
 assert.equal(hash(original),'63554fde6b894fe2924de3021b07fbc5e016591d74cbbe317cb83c55f0343f89');
 assert.deepEqual(beforeNovemberRecovery(path),original);
 assert.notEqual(hash(live),hash(original));assert.match(live.toString(),/operating-aed-exact-v1/);
 const helper=readFileSync(new URL('web/tests/helpers/historical-files.js',root),'utf8');
 const branch=helper.slice(helper.indexOf('export function beforeNovemberRecovery'),helper.indexOf(' const entry=novemberBefore[key];'));
 assert.deepEqual([...branch.matchAll(/key==='([^']+)'/g)].map(match=>match[1]),['backend/src/saqr/storage/case_measurements.py','deploy/README.md']);
 for(const name of ['backend/src/saqr/controls/budget.py','backend/src/saqr/contracts/money.py','web/src/agents/research.js']){
  const current=new URL(name,root);assert.deepEqual(beforeNovemberRecovery(current),readFileSync(current));
 }
});
