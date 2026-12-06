import test from 'node:test';
import assert from 'node:assert/strict';
import {renderReplyOffer,itemizedReplyOffer} from '../src/cases/reply-offer.js';

const controls=values=>({querySelector:selector=>{
  const name=selector.match(/name="([^"]+)"/)?.[1];
  return Object.hasOwn(values,name)?{value:values[name]}:null;
}});
const formFor=(values,rows,requirements=[])=>({...controls(values),querySelectorAll:selector=>selector==='[data-offer-row]'?rows:requirements});
const line=(values={})=>({...controls({description:'Quoted chairs',rate_basis:'fixed',quoted_total:'20000',excerpt:'Quoted chairs GBP 20000',...values}),dataset:{offerRow:'line'}});

test('every cloned reply source and source-derived text control is multiline with compact rows',()=>{
  const html=renderReplyOffer([{key:'material',label:'Material'}],'authored');
  for(const name of ['currency_excerpt','offer_total_excerpt','excerpt','requirement_passage','description','requirement_value']){
    assert.doesNotMatch(html,new RegExp('<input(?![^>]*type="hidden")[^>]*name="'+name+'"'));
    const matches=[...html.matchAll(new RegExp('<textarea name="'+name+'" rows="2"></textarea>','g'))];
    assert.equal(matches.length,name==='excerpt'?4:name==='description'?2:1,name+' covers live controls and every row template');
  }
  for(const name of ['offer_currency','offer_subtotal','offer_grand_total','quantity','duration','unit','unit_rate','quoted_total','line_id'])assert.match(html,new RegExp('<input[^>]*name="'+name+'"'));
});

test('whole-form serialization retains exact multiline passages, descriptions and requirement values',()=>{
  const source='\nQuoted chairs\nwith arms | GBP 20000\n';
  const charge='Delivery fee\nGBP 0',condition='Delivery deadline\nremains unconfirmed.';
  const rows=[line({description:'Quoted chairs\nwith arms',excerpt:source}),
    {...controls({kind:'fee',description:'Delivery fee',amount:'0',base:'unknown',excerpt:charge}),dataset:{offerRow:'charge'}},
    {...controls({kind:'delivery',excerpt:condition}),dataset:{offerRow:'condition'}}];
  const requirement={...controls({requirement_value:'Steel\nwith coating',requirement_passage:'Material:\nSteel\nwith coating\n'}),dataset:{replyRequirement:'material'}};
  const form=formFor({offer_currency:' GBP ',currency_excerpt:'Currency\nGBP',offer_subtotal:' 20000 ',offer_grand_total:'20000',offer_total_excerpt:'Subtotal GBP 20000\nGrand total GBP 20000\n'},rows,[requirement]);
  const payload=itemizedReplyOffer(form,'supplier',3),offer=payload.quotation.commercial;
  assert.equal(offer.currency,'GBP');assert.equal(offer.quoted_subtotal,'20000');
  assert.equal(offer.currency_source.excerpt,'Currency\nGBP');
  assert.equal(offer.total_source.excerpt,'Subtotal GBP 20000\nGrand total GBP 20000\n');
  assert.equal(offer.lines[0].description,'Quoted chairs\nwith arms');assert.equal(offer.lines[0].source.excerpt,source);
  assert.equal(offer.charges[0].source.excerpt,charge);assert.equal(offer.conditions[0].text,condition);assert.equal(offer.conditions[0].source.excerpt,condition);
  assert.deepEqual(payload.requirement_evidence,[{requirement_key:'material',value:'Steel\nwith coating',passage:'Material:\nSteel\nwith coating\n'}]);
});

test('blank-only text controls still fail rather than creating empty native citations',()=>{
  assert.throws(()=>itemizedReplyOffer(formFor({},[line({excerpt:'\n  \n'})]),'supplier',1),/complete exact passage/);
  assert.throws(()=>itemizedReplyOffer(formFor({},[line({description:'\n  \n'})]),'supplier',1),/description/);
  const row={...controls({requirement_value:'Steel',requirement_passage:'\n \n'}),dataset:{replyRequirement:'material'}};
  assert.throws(()=>itemizedReplyOffer(formFor({},[line()],[row]),'supplier',1),/both the stated value and the exact passage/);
});
