import assert from 'node:assert/strict';
import test from 'node:test';
import {renderResearchEvidence, researchEvidenceSource, currentResearchSource} from '../src/agents/research-evidence.js';
import {renderResearchHistory} from '../src/agents/research-conversation.js';

const source={id:'native-page',name:'Checked supplier',url:'https://supplier.example/product',
  checked_at:'2026-11-21T12:00:00Z',facts:{offering:'Branded pens',area:'Ajman',contact:{email:'public@supplier.example'}}};
const content={type:'research_evidence',version:1,case_id:'case-one',purpose:'rationale',
  intro:'Their checked pages match the requested items.',boundary:'Qualification remains open.',
  groups:[{item:'Branded pens',sources:[source]},{item:'Shirts',sources:[]}]};

test('native evidence groups facts, honest gaps and exact source buttons without a URL dump',()=>{
  const html=renderResearchEvidence(content,'turn-one');
  assert.match(html, /<h3>Branded pens<\/h3>/);
  assert.match(html, /checked page lists <q>Branded pens<\/q>/);
  assert.match(html, /<dt>Area<\/dt><dd>Ajman<\/dd>/);
  assert.match(html, /Delivery coverage unconfirmed · Price not listed/);
  assert.match(html, /No current checked page supports this item/);
  assert.match(html, /data-research-evidence-turn="turn-one" data-research-evidence-source="native-page"/);
  assert.doesNotMatch(html, /https:|mailto:|<a |<details|<summary/);
  assert.match(renderResearchEvidence({...content,support_changed:true},'t'), /No replacement supplier was inferred/);
});

test('a source inspection shows the exact referenced snapshot, checked time and subtle page action',()=>{
  const html=researchEvidenceSource(content,'native-page');
  assert.match(html,/21 Nov 2026, 16:00 GST/);
  assert.match(html,/public@supplier.example/);
  assert.match(html,/<a class="button research-source-link" href="https:\/\/supplier.example\/product"/);
  assert.doesNotMatch(researchEvidenceSource(content,'foreign-page'),/supplier.example/);
  const current=currentResearchSource({...source,comparison:source.facts,passage:'Exact published wording.'});
  assert.match(current,/data-online-lead="native-page"/);
  assert.match(current,/Exact published wording/);
  assert.doesNotMatch(currentResearchSource({...source,may_review:false}),/data-online-lead/);
});

test('new evidence uses structured cards while original replies and failures remain recoverable',()=>{
  const text='Source: https://supplier.example/product · checked 2026-11-21\n'+'Original source wording. '.repeat(90);
  const html=renderResearchHistory({id:'thread',case_id:'case-one',turns:[
    {id:'old',case_context_id:'case-one',message:'compare',reply:text,status:'local',shareable:false},
    {id:'failure',message:'earlier why',status:'failed',error:'case operating budget'},
    {id:'new',case_context_id:'case-one',message:'why those?',reply:'Stored plain text',status:'local',shareable:false,content},
  ]});
  assert.match(html,/Read original reply/);
  assert.match(html,/id="research-legacy-old" hidden/);
  assert.match(html,/Original source wording/);
  assert.match(html,/AI reply paused by the operating allowance/);
  assert.match(html,/data-native-evidence="rationale"/);
  assert.doesNotMatch(html,/Stored plain text|<details|<summary/);
  assert.equal(renderResearchEvidence({...content,groups:[{}]},'t'),'');
  const foreign=renderResearchHistory({case_id:'case-two',turns:[{id:'foreign',case_context_id:'case-one',reply:'Original retained text',content}]});
  assert.doesNotMatch(foreign,/data-native-evidence/);
  assert.match(foreign,/Original retained text/);
});

test('service rates and partial evidence stay qualified in the reply and its source',()=>{
  const rate={...source,facts:{service:true,rate_note:'Starting from AED 180 <per hour>.'}};
  const partial={...source,id:'second',facts:{partial:true,excerpts:['<Steel> parts','Custom sizes']}};
  const answer={...content,purpose:'availability',groups:[
    {item:'Repairs',sources:[rate]},{item:'Parts',sources:[partial]},{item:'Tools',sources:[]}]};
  const html=renderResearchEvidence(answer,'follow-up');
  for(const view of [html,researchEvidenceSource(answer,rate.id)]){
    assert.match(view,/AED 180 &lt;per hour&gt;/);
    assert.doesNotMatch(view,/Delivery coverage|Price not listed|<per hour>/);
  }
  for(const view of [html,researchEvidenceSource(answer,partial.id)]){
    assert.match(view,/Partial match/);
    assert.match(view,/&lt;Steel&gt; parts/);
  }
  assert.match(html,/Availability unconfirmed/);
  assert.match(html,/No supporting page/);
  assert.doesNotMatch(html,/0 checked pages/);
});

test('reused public pages retain their check time in the reply and source inspector',()=>{
  const saved={...source,facts:{...source.facts,saved_page:true}};
  const answer={...content,groups:[{item:'pens',sources:[saved]}]};
  for(const html of [renderResearchEvidence(answer,'turn'),researchEvidenceSource(answer,saved.id)]){
    assert.match(html,/Saved public page · checked 21 Nov 2026, 16:00 GST/i);
  }
  assert.doesNotMatch(renderResearchEvidence(content,'turn'),/Saved public page · checked/i);
});

test('private allowance review stays case bound and country pages do not promise local delivery',()=>{
  const note={type:'research_note',case_id:'case-one',purpose:'allowance',version:1};
  const turn={id:'t',case_context_id:'case-one',status:'local',content:note,message:'Explain this',reply:'Nothing was sent.'};
  const page={...source, facts:{...source.facts,broader_area:'UAE',saved_page:true}};
  const spec={...content,purpose:'specification',groups:[{item:'Pens',sources:[page]}]};
  assert.match(renderResearchHistory({case_id:'case-one',turns:[turn]}),/data-goal-action="limits"/);
  assert.doesNotMatch(renderResearchHistory({case_id:'case-two',turns:[turn]}),/data-goal-action="limits"/);
  assert.match(renderResearchEvidence(spec,'t'),/Local delivery and service unconfirmed/);
  assert.match(renderResearchEvidence(spec,'t'),/Branded pens<\/q>/);
  assert.match(researchEvidenceSource(spec,'native-page'),/Local delivery and service unconfirmed/);
});

test('research history separates original and current requests and preserves literal buyer text',()=>{
  const turn={id:'recap',case_context_id:'case-one',status:'local',message:'What changed?',
    reply:'Original request — 4 <brackets>\n\nCurrent request — 12 **brackets** & 9 clips\n\nPlease clarify.\n- Which finish?',
    content:{type:'research_note',purpose:'request',case_id:'case-one',version:1}};
  const html=renderResearchHistory({case_id:'case-one',turns:[turn]});
  assert.match(html,/<strong>Original request<\/strong><br>4 &lt;brackets&gt;/);
  assert.match(html,/<strong>Current request<\/strong><br>12 \*\*brackets\*\* &amp; 9 clips/);
  assert.match(html,/<li>Which finish\?<\/li>/);
  assert.doesNotMatch(html,/<brackets>|Review working limits/);
});

test('a delivery question shows the actual offering and does not infer a delivery commitment',()=>{
  const page={...source,facts:{offering:'Supply & installation',saved_page:true,broader_area:true}};
  const html=renderResearchEvidence({...content,purpose:'delivery',groups:[{item:'Panels',sources:[page]}]},'d');
  assert.match(html,/Supply &amp; installation/);
  assert.match(html,/Delivery coverage unconfirmed/);
  assert.doesNotMatch(html,/Price not listed/);
});

test('the Research header identifies the case items without repeating stale counts',async()=>{
  const {renderResearch}=await import('../src/agents/research.js');
  const data={id:'case',goal_first:{},title:'We need 40 branded',description:'Original request',
    requirements:{requirements:[]},suppliers:[],activity:[],research_web_search:{items:[{item:'shirts'},{item:'lanyards'}]}};
  const html=renderResearch(data,{model_configured:true,search:{configured:false}});
  assert.match(html,/id="research-chat-title">shirts · lanyards · Working brief</);
  const single={...data,research_web_search:null,research_saved_pages:[{...source,item:'steel fittings'}]};
  const out=renderResearch(single,{model_configured:true,search:{configured:false}});
  assert.match(out,/id="research-chat-title">steel fittings · Working brief</);
});


test('a rejected opening keeps its usage visible and offers a manual way forward',()=>{
  const turn={id:'failed',status:'failed',message:'We need 4 desks and 8 lamps.',
    error:'The AI reply could not be read. The request usage is saved.'};
  const html=renderResearchHistory({turns:[turn]});
  assert.match(html,/failed validation.*usage are saved.*No retry started/);
  assert.match(html,/listing the items together/);
  assert.doesNotMatch(renderResearchHistory({turns:[{...turn,case_context_id:'c'}]}),/listing the items together/);
});

test('a complete quoted sentence has no duplicate stop',()=>{
  const page={...source,facts:{offering:'Delivery on request.'}};
  const html=renderResearchEvidence({...content,purpose:'delivery',groups:[{item:'Seats',sources:[page]}]},'d');
  assert.match(html,/Delivery on request\.<\/q><\/p>/);
});
