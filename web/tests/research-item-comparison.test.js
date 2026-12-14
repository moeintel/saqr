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

test('service cards show the actual passage and leave availability unconfirmed',()=>{
  const html=renderInspectedSupplierComparison([{kind:'supplier',item:'interpreters',name:'Lingua',
    url:'https://lingua.example/team',passage:'We provide <interpreters> for events.',
    comparison:{delivery:'Ships everywhere',area:'Dubai'}}], 'Dubai', [], ['interpreters']);
  assert.match(html,/Availability<\/dt><dd>Unconfirmed/);
  assert.match(html,/Service details/);
  assert.match(html,/We provide &lt;interpreters&gt; for events/);
  assert.doesNotMatch(html,/Ships everywhere|Product details|>Delivery</);
});

test('a published service rate keeps its conditions and is not a total',()=>{
  const html=renderInspectedSupplierComparison([{kind:'supplier',service:true,item:'Tuition',name:'Teacher',
    url:'https://tutor.example/classes',comparison:{rate_note:'From AED 80 per <group> lesson.'}}], 'Dubai');
  assert.match(html,/Availability<\/dt><dd>Unconfirmed/);
  assert.match(html,/From AED 80 per &lt;group&gt; lesson/);
  assert.match(html,/Confirm your total/);
  assert.doesNotMatch(html,/Not listed|>Delivery</);
});

test('partial pages appear separately in chat and Sources without promoting them to supplier leads',()=>{
  const html=renderResearch({id:'case-one',description:'Steel frames',suppliers:[],evidence:[],documents:[],
    requirements:{requirements:[]},research_web_search:{items:[{item:'frames'}]},
    research_online:{status:'completed',area:'UAE',sources:[],checks:[],partial_sources:[
      {kind:'partial',id:'p',url:'https://shop.example/frames',name:'Shop',item:'frames',
        checked_at:'2026-11-21T12:00:00Z',excerpts:['<Steel> handles','Wooden frames']}] }});
  assert.equal((html.match(/Partial matches \(1\)/g)||[]).length,2);
  assert.match(html,/&lt;Steel&gt; handles/);
  assert.match(html,/Wooden frames/);
  assert.doesNotMatch(html,/data-online-lead="p"|0 checked pages|<Steel>/);
});

test('saved pages stay visible in chat and Sources when discovery finds no new pages',()=>{
  const common={saved_page:true,may_review:false,checked_at:'2026-11-21T12:00:00Z'};
  const html=renderResearch({id:'case-one',description:'Parts and tutoring',suppliers:[],evidence:[],documents:[],
    requirements:{requirements:[]},research_saved_pages:[
      {...common,id:'partial',kind:'partial',item:'frames',name:'Parts',url:'https://parts.example/frames',
        excerpts:['Steel <brackets>','Wooden frames']},
      {...common,id:'full',kind:'supplier',item:'tutors',name:'Tutors',url:'https://tutor.example/lesson',
        comparison:{rate_note:'From AED 70 per <group> lesson.'}}]});
  assert.equal((html.match(/Saved public pages \(2\)/g)||[]).length,2);
  assert.match(html,/Steel &lt;brackets&gt;/);
  assert.match(html,/From AED 70 per &lt;group&gt; lesson/);
  assert.doesNotMatch(html,/data-online-lead=|No supporting sources were saved|<brackets>|<group>/);
});
