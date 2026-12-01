import test from 'node:test';
import assert from 'node:assert/strict';
import {itemizedReplyOffer,renderReplyOffer,populateReplyOffer} from '../src/cases/reply-offer.js';

const input=(values)=>({querySelector:selector=>{const name=selector.match(/name="([^"]+)"/)?.[1];return Object.hasOwn(values,name)?{value:String(values[name]??'')}:null;}});

test('AI-seeded reply retains components, optional prices, uncertain tax bases and unresolved facts on buyer save',()=>{
 const rows=[
  {...input({line_id:'package',description:'Original package',category:'Set',rate_basis:'unknown',quoted_total:'300',excerpt:'Package GBP 300',allowance:true}),dataset:{offerRow:'line'}},
  {...input({line_id:'bike',parent_id:'package',description:'Bike',category:'Set',rate_basis:'component',excerpt:'Bike included'}),dataset:{offerRow:'line'}},
  {...input({kind:'tax',description:'VAT',percent:'5',base:'subtotal',base_status:'assumed',excerpt:'VAT 5%'}),dataset:{offerRow:'charge'}},
 ];
 const prior={unresolved:['Basis not established'],observations:[{dimension:'terms',question:'Confirm the complete price?',source:{page:1,excerpt:'Package GBP 300'}}]};
 const form={...input({offer_currency:'GBP',currency_excerpt:'GBP'}),replyOfferDraft:prior,
  querySelectorAll:selector=>selector==='[data-offer-row]'?rows:[]};
 const result=itemizedReplyOffer(form,'supplier',7).quotation.commercial;
 assert.equal(result.lines[0].allowance,true);
 assert.equal(result.lines[1].parent_id,'package');assert.equal(result.lines[1].quoted_total,null);
 assert.equal(result.charges[0].base_status,'assumed');assert.deepEqual(result.unresolved,prior.unresolved);
 assert.deepEqual(result.observations,prior.observations);
});

test('reply preparation controls only appear on the wired Engage view and explain the buyer decision',()=>{
 assert.doesNotMatch(renderReplyOffer([],'message'),/data-prepare-reply-offer/);
 const html=renderReplyOffer([],'message',{prepare:true});
 assert.match(html,/data-prepare-reply-offer/);assert.match(html,/Deterministic fallback · no AI call/);
 assert.match(html,/AI-assisted · buyer review required/);assert.match(html,/data-reply-offer-issues/);
});

test('reply status distinguishes a verified AI draft, a deterministic fallback and no price facts',async()=>{
 const {replyReviewStatus}=await import('../src/cases/reply-offer.js');
 const review={body:{offer:{lines:[{}]}},model:{provider:'deterministic_table_extraction'}};
 assert.match(replyReviewStatus(review,'ai'),/AI review did not supply a verified draft/);
 assert.match(replyReviewStatus(review,'deterministic'),/No AI call was made/);
 review.model.provider='openai_compatible';assert.match(replyReviewStatus(review,'ai'),/AI-assisted draft ready/);
 review.body.offer.lines=[];assert.match(replyReviewStatus(review,'ai'),/No priced lines were verified/);
});

test('a non-priced clarification is a reviewable interpretation, not an empty or approved offer',async()=>{
 const {replyReviewStatus}=await import('../src/cases/reply-offer.js');
 const text=replyReviewStatus({body:{offer:null,interpretation:{kind:'clarification'}},model:{provider:'openai_compatible'}},'ai');
 assert.match(text,/proposed reply type/);assert.match(text,/No offer or requirement was changed/);
 assert.match(text,/Record any material changes before marking the reply reviewed/);
});

test('an unavailable interpretation stays unclassified and explicit no-AI review is distinguished',async()=>{
 const {replyReviewStatus}=await import('../src/cases/reply-offer.js');
 const review={body:{offer:null,interpretation:null},model:{provider:'deterministic_table_extraction'}};
 assert.match(replyReviewStatus(review,'ai'),/AI could not supply a verified interpretation/);
 assert.match(replyReviewStatus(review,'deterministic'),/No AI call was made/);
 assert.match(replyReviewStatus(review,'deterministic'),/reply type is unclassified/);
});
