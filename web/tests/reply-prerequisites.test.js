import test from 'node:test';
import assert from 'node:assert/strict';
import {populateReplyInterpretation,replyReviewStatus} from '../src/cases/reply-offer.js';

function view(t){
 const previous=globalThis.document;t.after(()=>{globalThis.document=previous;});
 globalThis.document={createElement:tag=>({tag,textContent:'',children:[],append(...nodes){this.children.push(...nodes);},setAttribute(name,value){this[name]=value;}})};
 const host={children:[],replaceChildren(){this.children=[];},append(node){this.children.push(node);}};
 return {host,form:{querySelector:()=>host}};
}

test('mixed clauses and neutral prerequisites keep exact text without assigning adjacent conditions to buyer',t=>{
 const {host,form}=view(t);
 const mixed='Please confirm the finish; a site survey is needed before scheduling.';
 const prerequisites=mixed+'\nNo samples are required unless the specification changes.\nOur engineer will obtain the permit.';
 const other='<script>untrusted source text</script>';
 const interpretation={kind:'clarification',basis:{excerpt:mixed},changed_terms:[],
  buyer_requests:[{text:mixed,source:{page:1,excerpt:mixed}}],
  prerequisites:[{text:prerequisites,source:{page:1,excerpt:prerequisites}}],
  uncategorized:[{text:other,source:{page:1,excerpt:other}}],questions:[]};
 const preserved=structuredClone(interpretation);populateReplyInterpretation(form,interpretation);
 for(const [heading,text] of [
  ['Requests addressed to you · quoted context',mixed],
  ['Stated prerequisites · quoted context',prerequisites],
  ['Other source text · not categorized',other],
 ]){
  const index=host.children.findIndex(node=>node.textContent===heading);
  assert.ok(index>=0);const help=host.children[index].children[0];
  assert.match(help.className,/saved-search-help agent-context-help/);
  assert.equal(help.children[0].type,'button');assert.equal(help.children[0]['aria-describedby'],help.children[1].id);
  assert.equal(help.children[1].role,'tooltip');
  assert.equal(host.children[index+1].tag,'blockquote');assert.equal(host.children[index+1].textContent,text);
 }
 assert.match(host.children.find(node=>node.textContent.startsWith('Stated prerequisites')).children[0].children[1].textContent,/does not assign a provider/);
 assert.match(host.children.find(node=>node.textContent.startsWith('Other source text')).children[0].children[1].textContent,/literal coverage, not a complete assessment/);
 assert.equal(host.children.some(node=>Object.hasOwn(node,'innerHTML')),false);
 assert.deepEqual(interpretation,preserved);
});

test('historical outputs render without fabricating prerequisite or completeness fields',t=>{
 const {host,form}=view(t);
 const historical=Object.freeze({kind:'decline',basis:{excerpt:'We cannot supply this item.'},changed_terms:[],questions:[]});
 populateReplyInterpretation(form,historical);
 assert.equal(host.children.some(node=>/Stated prerequisites|Other source text/.test(node.textContent)),false);
 assert.equal(historical.prerequisites,undefined);assert.equal(historical.uncategorized,undefined);
 populateReplyInterpretation(form,null);assert.equal(host.hidden,true);assert.deepEqual(host.children,[]);
});

test('review status makes prerequisite and uncategorized context visible without treating them as case facts',()=>{
 const text=replyReviewStatus({body:{offer:null,interpretation:{kind:'clarification'}}},'ai');
 assert.match(text,/stated prerequisites, other source text/);
 assert.match(text,/No offer or requirement was changed/);
});
