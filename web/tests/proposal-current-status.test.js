import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createProposalStatus,proposalStatusContent} from '../src/ai-project/proposal-current-status.js';
const status=JSON.parse(readFileSync(new URL('../src/ai-project/assets/handoff/current-status.json',import.meta.url)));
function owner(){return {defaultView:{AbortController},createElement(tag){return {tag,children:[],setAttribute(k,v){this[k]=v;},append(...n){this.children.push(...n);},replaceChildren(...n){this.children=n;}};}};}
function words(n){return [n.textContent||'',...(n.children||[]).map(words)].join(' ');}
test('proposal status derives its exact position from the shared complete checklist',()=>{
 const value=structuredClone(status);value.presentation=null;value.remaining.push({id:'NEW',item:'New gate',current:'Pending',next_action:'Review',required_evidence:'Independent receipt'});
 const nodes=proposalStatusContent(owner(),value,'http://saqr.local');
 assert.match(nodes.map(words).join(' '),new RegExp(value.done.length+' Done / '+value.remaining.length+' Remaining'));
 assert.equal(nodes[1].children.at(-1).children.length,2);
});
test('refresh withholds previous counts on failure and ignores an older late response',async()=>{
 const prior=globalThis.fetch;let resolveFirst,calls=0;
 try{
  globalThis.fetch=async()=>{calls++;if(calls===1)return new Promise(resolve=>{resolveFirst=resolve;});if(calls===3)throw new Error('unavailable');return {ok:true,json:async()=>status};};
  const view=createProposalStatus(owner(),'http://saqr.local'),first=view.refresh();await view.refresh();
  assert.match(words(view.element),/14 Done \/ 8 Remaining/);
  await view.refresh();assert.match(words(view.element),/Previous counts are withheld/);assert.doesNotMatch(words(view.element),/14 Done/);
  resolveFirst({ok:true,json:async()=>status});await first;assert.doesNotMatch(words(view.element),/14 Done/);
  await view.refresh();view.cancel();assert.doesNotMatch(words(view.element),/14 Done/);
 }finally{globalThis.fetch=prior;}
});
