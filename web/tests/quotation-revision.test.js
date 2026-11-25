import test from 'node:test';
import assert from 'node:assert/strict';
import {quotedTotalChange} from '../src/cases/quotation-revision.js';
import {renderQuotationHistory,renderQuotationRegister} from '../src/engage/inbox.js';

const prior = {revision: 1, currency: 'AED', quoted_grand_total: '17500', quoted_total_basis: 'including_tax'};
const offer = {...prior, revision: 2, quoted_grand_total: '16000', prior_quote: prior};
const structured = quote => ({
  currency: quote.currency,
  commercial: {quoted_grand_total: quote.quoted_grand_total, quoted_total_basis: quote.quoted_total_basis},
});

for (const [before,after,change] of [
  ['1.000000000000000000001','1.000000000000000000002','AED 1.000000000000000000001 → AED 1.000000000000000000002'],
  ['0.000000000000000000001','0.000000000000000000002','AED 0.000000000000000000001 → AED 0.000000000000000000002'],
  ['0','0.'+'0'.repeat(97)+'1','AED 0 → AED 0.'+'0'.repeat(97)+'1'],
  ['-1.000000000000000000001','-1.000000000000000000002','AED -1.000000000000000000001 → AED -1.000000000000000000002'],
  ['1.0E-21','2.0E-21','AED 0.000000000000000000001 → AED 0.000000000000000000002'],
  ['1E-200','2E-200','AED 1E-200 → AED 2E-200'],
  ['1E+1000','2E+1000','AED 1E+1000 → AED 2E+1000'],
]) test(`exact revision meaning survives ${before} to ${after}`,()=>{
  assert.equal(quotedTotalChange({...offer,quoted_grand_total:after},{...prior,quoted_grand_total:before}),change);
});

for (const [before,after] of [['5','5.00'],['+0005.000','5'],['-0.00','0'],['0.00','-0'],['-1.5000','-1.5'],
    ['0.00000000001','1E-11'],['1E-11','1.0E-11'],['1.00E+3','1000'],['-0E+3','0']])
  test(`exact monetary identity treats ${before} and ${after} as equal`,()=>{
    assert.equal(quotedTotalChange({...offer,quoted_grand_total:after},{...prior,quoted_grand_total:before}),null);
  });

test('the register and structured revision summary show the same quoted price change', () => {
  assert.equal(quotedTotalChange(structured(offer), structured(prior)), 'AED 17,500 → AED 16,000');
  const html = renderQuotationRegister([{
    case_id: 'case-08', supplier_id: 'example-network', case_title: 'Network Equipment Procurement',
    case_reference: 'PR-001', supplier_name: 'Example Network Supplier',
    offer: {...offer, id: 'quote-2', serial_number: 6},
  }], 'fixture');
  assert.match(html, /<td><strong>AED 16,000<\/strong><small class="engage-offer-revision">v1 → v2 · AED 17,500 → AED 16,000<\/small>/);
  assert.equal((html.match(/<tr id="engage-offer-/g) || []).length, 1);
});

test('revision summary preserves missing totals, currency and stated tax basis', () => {
  assert.equal(quotedTotalChange(offer, null), null);
  assert.equal(quotedTotalChange({...prior, quoted_grand_total:'17500.00'}, prior), null);
  assert.equal(quotedTotalChange({...offer, quoted_grand_total:null}, prior), 'AED 17,500 → Unstated');
  assert.equal(quotedTotalChange({...prior, currency:'USD', quoted_total_basis:'before_tax'}, prior),
    'AED 17,500 (including tax) → USD 17,500 (before tax)');
  assert.equal(quotedTotalChange({unit_price:'10'}, {unit_price:'12'}), null);
});

test('quotation history carries exact offer and reply links for every saved revision', () => {
  const thread={case_id:'case-08',supplier_id:'example-network',case_reference:'PR-001',
    supplier_name:'Juniper',case_title:'Network Switches',quotations:[
      {...offer,id:'quote-2',source_message_id:'reply-2'},
      {...prior,id:'quote-1',source_message_id:'reply-1'},
    ]};
  const html=renderQuotationHistory(thread,'quote-2','fixture');
  assert.match(html,/Revision 2 · Current/);
  assert.match(html,/Revision 1/);
  assert.match(html,/AED 17,500 → AED 16,000/);
  assert.match(html,/thread=example-network&amp;record=reply-1&amp;data_class=fixture&amp;case_id=case-08/);
  assert.match(html,/supplier=example-network&amp;quotation=quote-1">Offer details/);
});
