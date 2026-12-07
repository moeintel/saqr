import test from 'node:test';
import assert from 'node:assert/strict';
import * as reply from '../src/cases/reply-offer.js';
import {createEngageInbox} from '../src/engage/inbox.js';

class Node {
  constructor(tag='div'){this.tag=tag;this.children=[];this.hidden=false;this.attributes={};this.value='';}
  set textContent(value){this.text=String(value);this.children=[];}
  get textContent(){return (this.text||'')+this.children.map(node=>node.textContent).join('');}
  append(...nodes){this.children.push(...nodes);}
  replaceChildren(...nodes){this.text='';this.children=[...nodes];}
  setAttribute(key,value){this.attributes[key]=value;}
  getAttribute(key){return this.attributes[key];}
  removeAttribute(key){delete this.attributes[key];}
}
function formFixture(t){
  const previous=globalThis.document;t.after(()=>{globalThis.document=previous;});
  globalThis.document={createElement:tag=>new Node(tag)};
  const host=new Node('section'),state=new Node('p'),content=new Node('div');host.hidden=true;
  host.querySelector=key=>({'[data-reply-assessment-state]':state,'[data-reply-assessment-content]':content}[key]);
  host.append(state,content);
  const rows=new Node(),issues=new Node('ul'),questions=new Node('section'),questionList=new Node('ul');
  questions.querySelector=()=>questionList;
  const opener=new Node('button');opener.setAttribute('aria-controls','price-panel');
  const panel=new Node('section'),interpretation=new Node(),status=new Node(),fresh=new Node('button');
  const inputs=new Map();
  const input=(name,value='')=>{
    const node=new Node('input');node.name=name;node.value=value;
    node.matches=selector=>selector.includes(`[name="${name}"]`);
    node.closest=selector=>selector.includes('#engage-review')?form:null;
    return node;
  };
  const makeRow=()=>{
    const fields=new Map();return {dataset:{offerRow:'line'},
      querySelector(selector){
        if(selector.startsWith('input:not('))return {focus(){}};
        const name=selector.match(/name="([^"]+)"/)?.[1];
        if(!name)return null;if(!fields.has(name))fields.set(name,input(name));return fields.get(name);
      }};
  };
  const elements={'[data-reply-assessment]':host,'[data-reply-offer-issues]':issues,
    '[data-reply-offer-questions]':questions,'[data-reply-offer-rows]':rows,
    '[data-reply-section]':opener,'#price-panel':panel,'[data-reply-interpretation]':interpretation,
    '[data-reply-offer-status]':status,'[data-new-reply-offer-review]':fresh};
  const form={id:'engage-review',dataset:{message:'authored-message'},isConnected:true,
    elements:{reply_review_method:{value:'ai'}},
    querySelector(selector){
      if(selector.includes('data-reply-row-template'))return {content:{firstElementChild:{cloneNode:makeRow}}};
      const name=selector.match(/name="([^"]+)"/)?.[1];
      if(name){if(!inputs.has(name))inputs.set(name,input(name));return inputs.get(name);}
      return elements[selector];
    },
    querySelectorAll:selector=>selector==='[data-offer-row]'?rows.children:[],
    dispatchEvent(event){this.onInput?.({target:this,type:event.type});},setAttribute(){},removeAttribute(){},
    matches(){return false;},closest:selector=>selector.includes('#engage-review')?form:null};
  fresh.form=form;
  return {form,host,state,content,issues,questions,panel,rows,input,status,fresh};
}
const emptyOffer=()=>({lines:[],charges:[],conditions:[],unresolved:[],observations:[]});
const nativeAssessment=()=>({commercial_action:'HOLD',currency:'GBP',known_subtotal:'0.00',subtotal_complete:false,
  before_tax:null,tax:null,conditional_total:null,flags:[],unknowns:['No priced service lines are recorded'],
  questions:['No priced service lines are recorded']});
function descendants(node){return [node,...node.children.flatMap(descendants)];}

test('assessment remains visible for zero-line reviews while the price editor stays collapsed',t=>{
  const {form,host,state,content,panel}=formFixture(t);
  const offer=emptyOffer(),assessment=nativeAssessment(),before=structuredClone({offer,assessment});
  reply.populateReplyOffer(form,offer,assessment);
  assert.equal(host.hidden,false);assert.equal(content.hidden,false);assert.equal(panel.hidden,true);
  assert.match(state.textContent,/HOLD.*buyer decision required/);
  assert.match(content.textContent,/Known line subtotal · incomplete/);
  assert.match(content.textContent,/Conditional calculated total · not approved/);
  assert.match(content.textContent,/No priced service lines are recorded/);
  assert.deepEqual({offer,assessment},before);
});

test('exact duplicate warning text combines roles and all distinct source excerpts without rewriting qualifiers',t=>{
  const {form,content,issues,questions}=formFixture(t);
  const question='Confirm the applicable payment trigger?';
  const clause='Payable by return, before delivery or installation.\nUnless a separate written agreement applies.';
  const other='<img src=x onerror="untrusted()">';
  const offer={...emptyOffer(),unresolved:[question],observations:[{question,source:{page:1,excerpt:clause},supporting_sources:[{page:2,excerpt:other}]}]};
  const assessment={...nativeAssessment(),flags:[{severity:'High',code:'advance',text:clause,question,source:{page:1,excerpt:clause}}],unknowns:[question],questions:[question]};
  reply.populateReplyOffer(form,offer,assessment);
  const nodes=descendants(content);
  assert.equal(nodes.filter(node=>node.tag==='p'&&node.textContent===question).length,1);
  assert.equal(nodes.filter(node=>node.tag==='blockquote'&&node.textContent===other).length,1);
  assert.ok(nodes.some(node=>node.tag==='blockquote'&&node.textContent===clause));
  assert.ok(nodes.some(node=>node.tag==='strong'&&node.textContent.includes('Review question')&&node.textContent.includes('Unresolved detail')));
  assert.ok(nodes.every(node=>!Object.hasOwn(node,'innerHTML')));
  assert.equal(issues.hidden,true);assert.equal(questions.hidden,true);
});

test('qualified zero-tax source stays visible above the collapsed zero-line editor without changing native calculations',t=>{
  const {form,host,state,content,panel,input}=formFixture(t);
  const clause='Tax GBP 0 pending exemption approval.';
  const offer={...emptyOffer(),charges:[{kind:'tax',description:'Quoted tax',amount:'0',percent:null,base:'unknown',base_status:'unknown',source:{page:1,excerpt:clause}}]};
  const assessment={...nativeAssessment(),tax:'0.00'},before=structuredClone({offer,assessment});
  reply.populateReplyOffer(form,offer,assessment);
  assert.equal(panel.hidden,true);assert.equal(host.hidden,false);assert.equal(content.hidden,false);
  const nodes=descendants(content);
  assert.equal(nodes.filter(node=>node.tag==='blockquote'&&node.textContent===clause).length,1);
  assert.equal(nodes.filter(node=>node.tag==='strong'&&node.textContent==='Quoted charge').length,1);
  assert.ok(nodes.some(node=>node.tag==='small'&&node.textContent==='Copied reply source · page 1'));
  assert.ok(nodes.some(node=>node.tag==='dd'&&node.textContent==='GBP 0.00'));
  assert.match(state.textContent,/HOLD.*buyer decision required/);
  assert.deepEqual({offer,assessment},before);
  reply.invalidateReplyAssessment(form,input('offer_grand_total'));
  assert.equal(content.hidden,true);assert.match(state.textContent,/out of date/);
});

test('all fee and discount passages keep complete qualifiers and literal markup without deriving charge facts',t=>{
  const {form,content}=formFixture(t);
  const passages=['Handling GBP 12 only if split delivery is requested.\nOtherwise no handling fee applies.',
    'Storage GBP 8 per night, subject to site-access confirmation.',
    'Discount GBP 5 applies only after written acceptance. <img src=x onerror="untrusted()">'];
  const offer={...emptyOffer(),charges:passages.map((excerpt,i)=>({kind:i===2?'discount':'fee',amount:String(i),base:'unknown',source:{page:i+1,excerpt}}))};
  const assessment=nativeAssessment(),before=structuredClone({offer,assessment});
  reply.populateReplyOffer(form,offer,assessment);
  const nodes=descendants(content),quoted=nodes.filter(node=>node.tag==='blockquote').map(node=>node.textContent);
  assert.deepEqual(quoted,passages);
  assert.equal(nodes.filter(node=>node.tag==='strong'&&node.textContent==='Quoted charge').length,3);
  assert.ok(nodes.every(node=>!Object.hasOwn(node,'innerHTML')));
  assert.deepEqual({offer,assessment},before);
});

test('identical quoted charges and source-linked warnings share one exact source without duplicate prose',t=>{
  const {form,content}=formFixture(t);
  const clause='Fee GBP 10 applies only if a second visit is requested.',source={page:1,excerpt:clause};
  const offer={...emptyOffer(),charges:[{kind:'fee',amount:'10',source},{kind:'fee',amount:'10',source}]};
  const assessment={...nativeAssessment(),flags:[{severity:'Medium',text:clause,source}]};
  reply.populateReplyOffer(form,offer,assessment);
  const nodes=descendants(content);
  assert.equal(nodes.filter(node=>node.tag==='blockquote'&&node.textContent===clause).length,1);
  assert.equal(nodes.filter(node=>node.tag==='p'&&node.textContent===clause).length,0);
  assert.ok(nodes.some(node=>node.tag==='strong'&&node.textContent.includes('Medium priority')&&node.textContent.includes('Quoted charge')));
});

test('absent or empty charge passages create no invented source, amount, question or classification',t=>{
  const {form,content}=formFixture(t);
  const offer={...emptyOffer(),charges:[{kind:'tax',amount:'987654321',source:null},
    {kind:'discount',description:'Unverified invented discount description',amount:'999',source:{page:1,excerpt:''}},
    {kind:'fee',amount:'100'}]};
  const assessment=nativeAssessment(),before=structuredClone({offer,assessment});
  reply.populateReplyOffer(form,offer,assessment);
  const nodes=descendants(content);
  assert.equal(nodes.filter(node=>node.tag==='blockquote').length,0);
  assert.doesNotMatch(content.textContent,/Quoted charge|987654321|Unverified invented discount description/);
  assert.deepEqual({offer,assessment},before);
});

test('server amount strings and advisory APPROVE stay exact without inferred totals or buyer approval',t=>{
  const {form,state,content}=formFixture(t);
  const huge='900719925474099312345.6700';
  reply.populateReplyAssessment(form,{...nativeAssessment(),commercial_action:'APPROVE',known_subtotal:huge,
    before_tax:huge,tax:'0.0000',conditional_total:huge,subtotal_complete:true,unknowns:[],questions:[]});
  assert.equal(state.textContent,'Draft recommendation: APPROVE · buyer decision required');
  assert.match(content.textContent,/No approval, supplier message or purchase is performed/);
  assert.equal(descendants(content).filter(node=>node.tag==='dd'&&node.textContent==='GBP '+huge).length,3);
  assert.ok(descendants(content).some(node=>node.tag==='dd'&&node.textContent==='GBP 0.0000'));
});

test('an absent assessment clears the previous native view and preserves legacy source-linked details',t=>{
  const {form,host,content,issues,questions}=formFixture(t);
  reply.populateReplyOffer(form,emptyOffer(),nativeAssessment());
  const offer={...emptyOffer(),unresolved:['Review the original manually'],observations:[{question:'Confirm scope?',source:{page:1,excerpt:'Scope is provisional.'}}]};
  reply.populateReplyOffer(form,offer);
  assert.equal(host.hidden,true);assert.deepEqual(content.children,[]);
  assert.equal(issues.hidden,false);assert.match(issues.textContent,/Review the original manually/);
  assert.equal(questions.hidden,false);assert.match(questions.querySelector('ul').textContent,/Confirm scope/);
});

test('relevant edits and row changes hide old calculations; notes and method choices do not invalidate facts',t=>{
  const {form,host,state,content,input}=formFixture(t);const assessment=nativeAssessment();
  reply.populateReplyAssessment(form,assessment);
  for(const name of ['note','reply_review_method'])reply.invalidateReplyAssessment(form,input(name));
  assert.equal(content.hidden,false);
  for(const name of ['offer_currency','currency_excerpt','offer_subtotal','offer_grand_total','offer_total_excerpt']){
    reply.invalidateReplyAssessment(form,input(name));assert.equal(content.hidden,true);assert.equal(host.hidden,false);
    assert.match(state.textContent,/out of date/);reply.populateReplyAssessment(form,assessment);
  }
  for(const selector of ['[data-offer-row]','[data-reply-requirement]']){
    const field={matches:()=>false,closest:target=>target.includes(selector)?{}:null};
    reply.invalidateReplyAssessment(form,field);assert.equal(content.hidden,true);reply.populateReplyAssessment(form,assessment);
  }
  const button={form,dataset:{addReplyRow:'line'},hasAttribute:()=>false};
  reply.handleReplyOfferClick({target:{closest:selector=>selector==='[data-reply-section]'?null:button}});
  assert.equal(content.hidden,true);
  reply.populateReplyAssessment(form,null);assert.equal(host.hidden,true);assert.deepEqual(content.children,[]);
});

test('showing and invalidating an assessment cannot add calculated facts to the native offer payload',t=>{
  const {form}=formFixture(t);
  const source='Item: 2 units GBP 10 GBP 20';
  const offer={...emptyOffer(),currency:'GBP',currency_source:{page:1,excerpt:source},lines:[{
    id:'item',description:'Item',rate_basis:'quantity',quantity:'2',unit_rate:'10',quoted_total:'20',source:{page:1,excerpt:source},
  }],unresolved:['Scope remains unconfirmed']};
  reply.populateReplyOffer(form,offer,nativeAssessment());
  const before=reply.itemizedReplyOffer(form,'supplier',1);
  reply.invalidateReplyAssessment(form);
  const after=reply.itemizedReplyOffer(form,'supplier',1);
  assert.deepEqual(after,before);assert.equal(after.quotation.commercial.lines[0].quoted_total,'20');
  assert.equal(after.quotation.commercial.assessment,undefined);
  assert.deepEqual(after.quotation.commercial.unresolved,offer.unresolved);
});

for(const method of ['ai','deterministic'])test(`Engage passes the native ${method} assessment through its actual preparation handler`,async t=>{
  const {form,host,content,state,input}=formFixture(t);
  const priorStorage=globalThis.sessionStorage;t.after(()=>{globalThis.sessionStorage=priorStorage;});
  globalThis.sessionStorage={getItem:()=>null,setItem(){}};
  form.elements.reply_review_method.value=method;
  const handlers=new Map(),nodes={'.engage-search':{},'#engage-queue-title':{},'.engage-thread-list':{},
    '#engage-result-count':{},'.engage-reader':{},'.engage-timeline':{scrollHeight:0}};
  const root={querySelector:key=>nodes[key],querySelectorAll:()=>[],addEventListener:(type,handler)=>handlers.set(type,handler)};
  form.onInput=event=>handlers.get('input')(event);
  const row={id:'supplier',case_id:'case',supplier_id:'supplier',supplier_name:'Supplier',case_title:'Authored case',supplier_group:['supplier']};
  let calls=0,fail=false;
  const inbox=createEngageInbox(root,{api:{engageInbox:async()=>({items:[row],total:1,counts:{replies_needing_review:0}}),
    engageThread:async()=>({...row,case_reference:'PR-001',messages:[],quotations:[],drafts:[],can_write:true,requirement_version:1}),
    prepareReplyOffer:async(caseId,messageId,payload)=>{
      calls++;assert.equal(payload.method,method);assert.equal(caseId,'case');assert.equal(messageId,'authored-message');
      if(fail)throw new Error('Current native review unavailable');
      return {current:true,requirement_version:1,model:{provider:method==='ai'?'development_replay':'deterministic_table_extraction'},
        body:{interpretation:null,offer:emptyOffer(),assessment:nativeAssessment()}};
    }},onNavigation(){},onCount(){},dirty(){},busy:()=>false});
  await inbox.open();
  const button={form,dataset:{},hasAttribute:()=>false,matches:selector=>selector.includes('data-prepare-reply-offer')};
  await handlers.get('click')({target:{closest:selector=>selector==='button'?button:null}});
  assert.equal(calls,1);assert.equal(host.hidden,false);assert.equal(content.hidden,false);
  assert.match(state.textContent,/HOLD/);assert.match(content.textContent,/No priced service lines/);
  handlers.get('input')({target:input('note')});assert.equal(content.hidden,false);
  handlers.get('input')({target:input('offer_grand_total')});assert.equal(content.hidden,true);
  fail=true;
  await handlers.get('click')({target:{closest:selector=>selector==='button'?button:null}});
  assert.equal(calls,2);assert.equal(content.hidden,true);
  assert.match(state.textContent,/earlier|Previous/);
  assert.match(form.querySelector('[data-reply-offer-status]').textContent,/Current native review unavailable/);
});
