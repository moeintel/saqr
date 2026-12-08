import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
const selectedStatus=JSON.parse(readFileSync(new URL('../../docs/software-review/content.json',import.meta.url),'utf8')).payload.current_status_path;
import {agentGuide} from '../src/agents/guide-content.js';
import {renderAgentGuide} from '../src/agents/guide-view.js';

test('both native proposal readers open the complete A4 document without status furniture',async()=>{
  const source=readFileSync(new URL('../src/ai-project/assignment-view.js',import.meta.url),'utf8');
  const start=source.indexOf('  async function activate(section)'),end=source.indexOf('  return {activate};',start);
  for(const proposal of [true,false]){
    const pages={dataset:{readerMode:'a4',documentExtent:'19 A4 pages · proposal and seven architecture annexes'},children:Array(19),querySelector:()=>({}),querySelectorAll:()=>[]};
    let mounted;
    const shadow={replaceChildren(...items){mounted=items;queueMicrotask(()=>items[0].onload());},querySelectorAll:()=>[],querySelector:()=>pages,addEventListener(){}};
    const host={dataset:{},shadowRoot:shadow,closest:()=>({hidden:false}),replaceChildren(){},dispatchEvent(){}};
    const context=vm.createContext({prepared:false,loaded:false,pending:false,host,proposal,sectionId:proposal?'implementation':'assignment-2',URL,CustomEvent:class{},renderContents(){},
      location:{origin:'http://saqr.local'},createProposalStatus:()=>({element:{statusOutsideSource:true},refresh(){},cancel(){}}),proposalStatusStyles:'',document:{createElement:()=>({textContent:''})},fetch:async()=>({ok:true,text:async()=>''}),DOMParser:class{parseFromString(){return {querySelector:s=>s==='.sheets'?pages:null,querySelectorAll:()=>[]};}}});
    vm.runInContext(source.slice(start,end).replaceAll('import.meta.url',"'http://saqr.local/assignment-view.js'"),context);
    await vm.runInContext(`activate('${proposal?'implementation':'assignment-2'}')`,context);
    assert.equal(host.dataset.pageCount,'19');assert.equal(host.dataset.documentExtent,'19 A4 pages · proposal and seven architecture annexes');
    assert.equal(mounted.at(-1),pages,'original sheets object stays separate and intact');
    assert.equal(mounted.length,3,'only stylesheet, fit rules and original A4 sheets mount');
    assert.equal(mounted[2],pages,'no reading guide, status dashboard or engineering notes precede the cover');
  }
});

test('shared role explanations distinguish implementation, setup and unverified evidence',()=>{
  for(const group of Object.keys(agentGuide)){
    const html=renderAgentGuide({group,combined:true});
    assert.match(html,/Implemented software:/);assert.match(html,/Still unverified or requires setup:/);
    assert.match(html,/Current implementation status · 8 December 2026/);
    assert.ok(html.includes('href="/api/documentation/'+selectedStatus.replace(/status\.json$/,'index.html')+'">current proposal/status companion</a>'));
    assert.ok(html.includes('href="/api/documentation/docs/reference/fall-2026-software-status-2026-12-06/index.html">6 December v1 software update</a>'));
    assert.match(html,/exact submission gaps/);
    assert.doesNotMatch(html,/v22-exact-money|latest finite run is closed|Cedar’s supported total is AED 6,300/);
  }
  assert.match(agentGuide.team.built,/five independently callable capabilities/);
  assert.match(agentGuide.research.built,/350,000 UTF-8 bytes and 1,000 records/);
  assert.match(agentGuide.commercial.built,/plain-text table.*may remain on HOLD/);
  assert.match(agentGuide.commercial.pending,/does not show that AI beats the deterministic fallback/);
});
