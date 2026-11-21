import test from 'node:test';
import assert from 'node:assert/strict';
import {renderResearch} from '../src/agents/research.js';
import {renderInspectedSupplierComparison} from '../src/agents/research-supplier-comparison.js';

test('the comparison gives each item a column and prefers its real checked photo',()=>{
  const source=(item,name,photo)=>({kind:'supplier',item,name,url:`https://${name}.example/product`,
    checked_at:'2026-11-21T12:00:00Z',comparison:{area:'Dubai',delivery:'Across UAE',price:'AED 12 (listed offer)',
      ...(photo?{photo:{url:`https://${name}.example/original.webp`,webp:'abcd'}}:{})}});
  const html=renderInspectedSupplierComparison([
    source('cupcakes','bakery',true),source('pens','plain',false),source('pens','printer',true),
    source('shirts','tailor',true)],'UAE');
  assert.equal((html.match(/<img /g)||[]).length,3);
  for(const name of ['bakery','printer','tailor'])assert.match(html,new RegExp(name));
  assert.doesNotMatch(html,/>plain</);
  for(const item of ['cupcakes','pens','shirts'])assert.match(html,new RegExp('research-supplier-item">'+item));
  assert.match(html,/from supplier website/);assert.match(html,/AED 12/);assert.match(html,/Across UAE/);
  assert.match(html,/class="research-supplier-fact" tabindex="0" title="Across UAE" aria-label="Across UAE"/);
});


test('the right Sources panel follows the same native item plan as chat',()=>{
  const html=renderResearch({id:'case-one',description:'Cupcakes, pens and shirts',suppliers:[],evidence:[],documents:[],
    requirements:{requirements:[]},research_web_search:{items:[{item:'cupcakes'},{item:'pens'},{item:'shirts'}]},
    research_online:{status:'completed',area:'UAE',sources:['pens','shirts','cupcakes'].map(item=>({
      id:item,name:item+' supplier',item,kind:'supplier',url:'https://'+item+'.example',comparison:{offering:item}})),checks:[]}});
  const panel=html.slice(html.indexOf('id="research-sources"'));
  assert.ok(panel.indexOf('<h3>cupcakes')<panel.indexOf('<h3>pens'));
  assert.ok(panel.indexOf('<h3>pens')<panel.indexOf('<h3>shirts'));
  for(const item of ['cupcakes','pens','shirts'])assert.match(panel,new RegExp('data-research-online-source="'+item+'"'));
});
