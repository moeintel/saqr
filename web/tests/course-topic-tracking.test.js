import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

// Exercise the real scroll observer without exporting its private DOM machinery.
const source=readFileSync(new URL('../src/ai-project/course-map-view.js',import.meta.url),'utf8');
const start=source.indexOf('  function markWeek(){'),end=source.indexOf('  function schedule()',start);
assert.ok(start>=0&&end>start);
function track({requested=true,secondTop=200,viewport=800}={}){
  let selected;
  const row=(id,top)=>({dataset:{concept:id},getBoundingClientRect:()=>({top,bottom:top+350})});
  const rows=[row('N01.01',-150),row('N01.02',secondTop)];
  const context=vm.createContext({scheduled:1,host:{getClientRects:()=>[{}]},
    head:{getBoundingClientRect:()=>({bottom:20,height:20})},
    nav:{getBoundingClientRect:()=>({bottom:100})},
    groups:[{hidden:false,getBoundingClientRect:()=>({top:-150}),querySelectorAll:()=>rows}],notes:[],
    root:{querySelector:()=>requested?rows[1]:null},window:{innerHeight:viewport},
    showTopic:id=>{selected=id;}});
  vm.runInContext(source.slice(start,end)+'\nmarkWeek();',context);
  return selected;
}
test('a requested topic visible below sticky controls survives passive scroll tracking',()=>{
  assert.equal(track(), 'N01.02');
});
test('scrolling back until the requested row leaves the viewport restores the preceding topic',()=>{
  assert.equal(track({secondTop:900}), 'N01.01');
});
test('ordinary scrolling without a requested anchor tracks the row at the reading boundary',()=>{
  assert.equal(track({requested:false,secondTop:200}), 'N01.01');
  assert.equal(track({requested:false,secondTop:100}), 'N01.02');
});
test('a requested row above the boundary does not bypass normal row tracking',()=>{
  assert.equal(track({secondTop:100}), 'N01.02');
});
