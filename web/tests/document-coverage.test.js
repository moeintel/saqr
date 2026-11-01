import test from 'node:test';
import assert from 'node:assert/strict';
import {renderDocumentCoverage,coverageDecisions} from '../src/cases/document-coverage.js';
import {sourceLocationLabel} from '../src/cases/goal-first.js';

const data={required:true,complete:false,basis:'b'.repeat(64),confirmed_facts:[{id:'fact-1',label:'Quantity'}],segments:[
 {id:'a'.repeat(64),filename:'<source>',page:'1',text:'Quantity <2>',linked_fact_ids:['fact-1']},
 {id:'c'.repeat(64),filename:'source',page:'1',text:'Context',linked_fact_ids:[]}]};

test('review displays every extracted passage safely and makes the buyer choose',()=>{
 const html=renderDocumentCoverage(data);
 assert.match(html,/&lt;source&gt;/);assert.match(html,/Quantity &lt;2&gt;/);assert.match(html,/Confirmed requirements citing this passage: Quantity/);
 assert.equal((html.match(/Choose a disposition/g)||[]).length,2);
 assert.match(html,/images or missing from extraction/);
});

test('review requires a note and choice for each passage and preserves exact links',()=>{
 const nodes=data.segments.map((segment,i)=>({dataset:{coverageSegment:segment.id},querySelector(selector){return {value:selector.includes('disposition')?(i?'context':'requirement'):'Buyer reviewed'};}}));
 const form={querySelectorAll:()=>nodes};
 assert.deepEqual(coverageDecisions(form,data).map(d=>d.fact_ids),[['fact-1'],[]]);
 nodes[1].querySelector=()=>({value:''});
 assert.throws(()=>coverageDecisions(form,data),/every passage/);
});

test('document text units are not presented as physical pages',()=>{
 const word={...data,segments:[{...data.segments[0],filename:'scope.docx',location_label:'Document text'}]};
 const html=renderDocumentCoverage(word);
 assert.match(html,/scope\.docx · Document text · passage 1/);
 assert.doesNotMatch(html,/page 1/i);
 const pdf={...data,segments:[{...data.segments[0],filename:'scope.pdf',location_label:'Page 3'}]};
 assert.match(renderDocumentCoverage(pdf),/scope\.pdf · Page 3 · passage 1/);
 assert.equal(sourceLocationLabel({kind:'document',id:'w',page:'1'},[{id:'w',filename:'scope.docx'}]),' · document text');
 assert.equal(sourceLocationLabel({kind:'document',id:'p',page:'3'},[{id:'p',filename:'offer.pdf'}]),' · page 3');
 assert.equal(sourceLocationLabel({kind:'document',id:'unknown',page:'1'},[]),' · document text');
});
