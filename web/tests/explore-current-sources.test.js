import assert from 'node:assert/strict';
import test from 'node:test';

import {renderResearch, renderResearchEntry} from '../src/agents/research.js';
import {researchIntakeReply, researchRequestGoal, resolveResearchMessage, runSupplierDiscovery} from '../src/agents/research-discovery.js';
import {badgeConnections} from '../src/agents/badges.js';
import {renderAgentHeader, renderSpecialistSearch} from '../src/agents/workspace.js';
import {renderResearchApproval, renderResearchSuggestions, startSavedResearch} from '../src/agents/research-chat.js';

const data = {
  description: 'Find suppliers for branded shirts',
  title: 'Branded shirts',
  status: 'active',
  suppliers: [],
  evidence: [],
  documents: [],
  requirements: {requirements: []},
  research: {status: 'diminishing_returns', state: {}, actions: [], usage: {}},
};

const lead = {
  id: 'shirt-source', name: 'Example Printer', url: 'https://printer.example.com/',
  kind: 'supplier', checked_at: '2026-11-14T22:00:00Z',
  passage: 'We can print your logo on shirts.',
  fit: {printing: 'We can print your logo on shirts.'},
};

const online = {
  status: 'completed', area: 'Abu Dhabi', scope: 'branded shirts', basis: 'case-basis',
  sources: [lead], checks: [{name: 'Example Printer', url: lead.url, status: 'saved', published: 1}],
  refinement: {question: 'How should the design go on the shirts?', choice: 'all',
    options: [{value: 'printing', label: 'Printing', count: 1}]},
};

test('every saved match keeps its source and open-point controls in the side panel', () => {
  const candidates = Array.from({length:7}, (_,i)=>({name:`Supplier ${i}`,source_id:`source-${i}`,
    status:'Public lead — needs evidence review',gaps:[`Check scope ${i}`]}));
  const html = renderResearch({...data,research:{...data.research,state:{candidates,
    sources:candidates.map((row,i)=>({id:row.source_id,title:`Catalogue ${i}`}))}}});
  const panel = html.slice(html.indexOf('<aside'));
  assert.match(panel, /Saved matches[\s\S]*<span>7<\/span>/);
  for(let i=0;i<7;i++) {
    assert.ok(panel.includes(`Supplier ${i}`));
    assert.ok(panel.includes(`data-research-source="source-${i}"`));
    assert.ok(panel.includes(`aria-controls="explore-gaps-${i}"`));
    assert.ok(panel.includes(`id="explore-gaps-${i}" hidden`));
    assert.ok(panel.includes(`Check scope ${i}`));
  }
});

test('an empty online check does not imply that existing saved matches disappeared', () => {
  const html=renderResearch({...data,research:{...data.research,state:{candidates:[{name:'Saved mug supplier'}]}},
    research_online:{status:'completed',area:'UAE',sources:[],checks:[]}});
  assert.match(html,/Saved mug supplier/);
  assert.match(html,/No additional supplier pages saved/);
  assert.doesNotMatch(html,/No leads from the sources checked/);
});

test('the submitted chat can start a local-only checkpoint with the exact current basis', async () => {
  const calls = [];
  const api = {approveResearchChat: async (...args) => calls.push(args)};
  const setup = {area:'Abu Dhabi', index_only:true, blockers:[], basis:'native-basis'};
  assert.equal(await startSavedResearch(api,'case-one',setup),true);
  assert.deepEqual(calls,[['case-one',{expected_basis:'native-basis',terms_confirmed:false}]]);
  for(const unusable of [null,{...setup,index_only:false},{...setup,area:''},{...setup,blockers:['Permission required']}]) {
    assert.equal(await startSavedResearch(api,'case-one',unusable),false);
  }
  assert.equal(calls.length,1);
});

test('a typed area starts only saved research even when paid research has blockers', async () => {
  const calls = [];
  const api = {approveResearchChat: async (...args) => calls.push(args)};
  const setup = {original:'ok find me one that sells cupcake', reply:'Abu Dhabi', area:'Abu Dhabi',
    can_check_saved:true, index_only:false, blockers:['Model permission required'], basis:'cupcake-basis'};
  assert.equal(await startSavedResearch(api, 'cupcake', {...setup, area:''}), false);
  assert.equal(await startSavedResearch(api, 'cupcake', setup), true);
  assert.deepEqual(calls,[['cupcake',{expected_basis:'cupcake-basis',terms_confirmed:false,saved_records_only:true}]]);
});

test('current saved sources appear as actionable evidence without an online approval', () => {
  const html = renderResearch({...data, research_online: online});
  assert.match(html, /1 public lead for Abu Dhabi/);
  assert.match(html, /Reused 1 current public source/);
  assert.match(html, /We can print your logo on shirts\./);
  assert.match(html, /data-online-lead="shirt-source"/);
  assert.ok(html.indexOf('id="research-refine-form"') < html.indexOf('explore-shortlist'));
  assert.doesNotMatch(html, /id="research-online-form"/);
});

test('successful public evidence keeps the initial checkpoint separate in Sources', () => {
  const research = {...data.research, state:{report_retrieval:{pools:{
    saved_case:{status:'zero'}, internal_directory:{status:'zero'}, public_index:{status:'out_of_scope'},
  }}}};
  const html = renderResearch({...data, research, research_online:online});
  const sources = html.split('id="research-sources"')[1].split('</section>')[0];
  assert.match(sources, /1 checked page[\s\S]*Example Printer[\s\S]*data-research-online-source="shirt-source"/);
  assert.match(sources, /aria-controls="research-initial-check" aria-expanded="false">Initial saved-record check<\/button>/);
  assert.match(sources, /id="research-initial-check" hidden[\s\S]*Public supplier index · outside its reviewed coverage/);
  assert.doesNotMatch(sources, /<h3>Saved sources|does not cover this request/);
  assert.match(renderResearch({...data,research}), /Public supplier index · outside its reviewed coverage/);
});

test('the saved-record result appears before the separate online approval', () => {
  const goal = 'ok find me one that sells cupcake';
  const research = {...data.research, state:{index_only:true, location:'Abu Dhabi', conversation:[
    {role:'buyer',text:goal},
    {role:'saqr',text:'Where should the suppliers deliver?'},
    {role:'buyer',text:'Abu Dhabi'},
  ], report_retrieval:{pools:{
    saved_case:{status:'zero'}, internal_directory:{status:'zero'}, public_index:{status:'out_of_scope'},
  }}}};
  const html = renderResearch({...data, description:goal, research, research_online:{
    ...online, scope:'cupcakes', status:'available', sources:[], offer_sources:[{name:'Example Bakery',url:'https://bakery.example/'}],
    offer_basis:'offer-basis', max_requests:1,
  }});
  const transcript = html.slice(html.indexOf('id="research-conversation-scroll"'));
  const request = transcript.indexOf(goal);
  const question = transcript.indexOf('Where should the suppliers deliver?', request);
  const reply = transcript.indexOf('Abu Dhabi</p>', question);
  const result = transcript.indexOf('Saved cases · checked, no matches', reply);
  assert.ok(request>=0 && question>request && reply>question && result>reply);
  assert.ok(transcript.indexOf('id="research-online-form"')>result);
});

test('a reviewed mall directory appears as a bounded in-chat crawl and labels retailer evidence', () => {
  const seed = 'https://mall.example/stores/watches';
  const url = 'https://mall.example/watch-stores/Example%20Watches';
  const scoped = {...online, scope:'branded watches', area:'Dubai', catalogue:true, directory_catalogue:true};
  const approval = renderResearch({...data, research_online:{...scoped, status:'available', sources:[],
    offer_sources:[{name:'Example Mall', url:seed}], offer_basis:'offer-basis', max_requests:7,
  }});
  assert.match(approval, /Find retailers for branded watches/);
  assert.match(approval, /follow up to four listings/);
  assert.ok(approval.includes(seed));
  const html = renderResearch({...data, research_online:{...scoped, status:'completed', sources:[{
    ...online.sources[0], url, name:'Example Watches', source_name:'Example Mall', kind:'directory',
  }]}});
  assert.match(html, /Mall directory lead · product details unconfirmed/);
  assert.match(html, /Read the directory listing/);
  assert.ok(html.includes(url));
});

test('Explore shows the approved automatic crawl after the saved check without an approval form', () => {
  const research = {...data.research, state:{index_only:true, location:'Dubai', report_retrieval:{pools:{
    saved_case:{status:'zero'}, internal_directory:{status:'zero'}, public_index:{status:'out_of_scope'},
  }}}};
  const html = renderResearch({...data, research, research_online:{
    ...online, area:'Dubai', automatic:true, status:'available', sources:[], max_requests:7, max_bytes:2097152,
    offer_sources:[{name:'Example Mall', url:'https://mall.example/stores/watches'}],
  }});
  assert.ok(html.indexOf('data-approved-crawl-status') > html.indexOf('Saved cases · checked, no matches'));
  assert.match(html, /Checking Example Mall within your approved limit/);
  assert.match(html, /Up to 7 web requests · 2 MiB/);
  assert.doesNotMatch(html, /id="research-online-form"|Review public source list/);
});

test('normal Research keeps missing public limits in the right panel instead of another chat approval',()=>{
  const current={...data,goal_first:{},local_research_available:true,research_online:{...online,
    status:'available',automatic:false,sources:[],max_requests:3,max_bytes:1048576,max_cost_aed:'0',
    offer_sources:[{name:'Example Printer',url:lead.url}]}};
  const html=renderResearch(current);
  const chat=html.slice(0,html.indexOf('<aside class="agent-work-column'));
  assert.doesNotMatch(chat,/id="research-online-form"|Search online for|Review Working limits above/);
  assert.match(html,/Online checks are waiting for current case limits/);
  const state=badgeConnections({research_online:current.research_online,research_case:current},'research');
  assert.equal(state.search.state,'Case limits need review');
});

test('a mixed shortlist requests only the missing public source', () => {
  const html = renderResearch({...data, research_online: {...online,
    status: 'available', offer_basis: 'offer-basis', max_requests: 3, max_bytes: 2621440, max_cost_aed: '0.028',
    offer_sources: [{name: 'Pending Printer', url: 'https://other.example.com/'}],
  }});
  assert.match(html, /data-online-lead="shirt-source"/);
  const form = html.split('id="research-online-form"')[1].split('</form>')[0];
  assert.match(form, /Pending Printer/);
  assert.match(form, /3 web requests · 2\.5 MiB · AED 0\.028/);
  assert.match(form, /name="offer_basis" value="offer-basis"/);
  assert.doesNotMatch(form, /Example Printer/);
});

test('Research offers Working limits from the right panel after saved checks', () => {
  const research = {...data.research, state:{index_only:true, location:'Abu Dhabi',
    report_retrieval:{pools:{saved_case:{status:'zero'}, internal_directory:{status:'zero'},
      public_index:{status:'out_of_scope'}}},
  }};
  const input = {...data, id:'case', goal_first:{}, local_research_available:true,
    description:'Find heavy-duty storage bins', research};
  const html = renderResearch({...input, research_browser_search:true});
  const panelIndex = html.indexOf('<aside');
  assert.ok(panelIndex > 0);
  const chat = html.slice(0, panelIndex);
  const panel = html.slice(panelIndex);
  assert.match(chat, /Saved cases · checked, no matches/);
  assert.doesNotMatch(chat, /data-goal-action="limits"|public-next/);
  assert.match(panel, /data-goal-action="limits"[^>]*>Working limits<\/button>/);
  assert.match(panel, /Review Working limits above to continue with public sources/);
  assert.match(panel, /data-sheet-target="research-add-supplier"/);
  assert.doesNotMatch(html, /duckduckgo|id="research-online-form"/i);
  assert.doesNotMatch(renderResearch(input), /research-public-next/);
  assert.doesNotMatch(renderResearch({...input, research_browser_search:true, research_online:online}), /research-public-next/);
  assert.doesNotMatch(renderResearch({...input, research_browser_search:true, mandate:{public_research:{discover_web:true}}}), /Review Working limits above/);
});

test('an exhausted cost allowance explains why the online check is disabled', () => {
  const html = renderResearch({...data, research_online: {...online, status: 'available',
    offer_basis: 'closed-offer', max_requests: 0, limited_by: 'cost',
    offer_sources: [{name: 'Pending Printer', url: 'https://other.example.com/'}],
  }});
  assert.match(html, /collection cost allowance is used up/);
  assert.match(html, /disabled>Search online/);
});

test('a long shortlist links from the latest part of the chat back to the choices', () => {
  const sources = Array.from({length: 4}, (_, i) => ({...lead, id: 'supplier-' + i}));
  const html = renderResearch({...data, research_online: {...online, sources}});
  assert.ok(html.indexOf('data-shortlist-choices') > html.indexOf('explore-shortlist'));
  assert.match(html, /Refine shortlist/);
});

test('certification starting points only name leads with official scope evidence', () => {
  const certificate = {...lead, id:'certificate-lead', name:'Certificate Example', kind:'register',
    scope:'Quality Management Systems', reference:'CB-QMS-ABC', status:'Active', location:'Abu Dhabi',
    source_name:'Exact register', fit:{certification:'Listed scope'}, certificate_scope:{edition:'2015'}};
  const unverified = {...certificate, id:'other-lead', name:'Other Example', certificate_scope:null};
  const internal = {...lead, id:'internal-lead', name:'Internal Checks', fit:{'internal-audit':'We conduct internal audits.'}};
  const result = {...online, scope:'ISO 9001', sources:[unverified, internal, certificate],
    refinement:{question:'Which audit?', choice:'all', options:[
      {value:'all', label:'Show all', count:3},
      {value:'certification', label:'External certification audit', count:2},
      {value:'internal-audit', label:'Internal audit or readiness', count:1},
    ]}};
  const html = renderResearch({...data, research_online:result});
  assert.match(html, /For certification, start with Certificate Example\.<\/strong> Choose your industry/);
  assert.match(html, /For internal audit, start with <strong>Internal Checks<\/strong>/);
  assert.doesNotMatch(html, /For certification, start with[^.]*Other Example/);
  const cards = html.split('explore-shortlist')[1];
  assert.ok(cards.indexOf('Certificate Example') < cards.indexOf('Other Example'));
});

test('a supplier covering both buyer options gets a sourced starting point', () => {
  const both = {...lead, fit:{printing:'Print your logo.', embroidery:'Embroider your logo.'}};
  const result = {...online, sources:[both], refinement:{...online.refinement, options:[
    {value:'all',label:'Show all',count:1},
    {value:'printing',label:'Printing',count:1},
    {value:'embroidery',label:'Embroidery',count:1},
  ]}};
  assert.match(renderResearch({...data,research_online:result}), /Its source describes printing and embroidery/);
});

test('Qualification names the research area separately from unconfirmed requirements', () => {
  const record = {...data, research_online:online, jurisdiction:'Area not confirmed',
    goal_first:{draft_version:1, context_fields:{}}};
  assert.match(renderAgentHeader(record, 'qualification'), /Research area Abu Dhabi · Working v1 · Requirements not confirmed/);
  assert.match(renderAgentHeader(record, 'comparison'), /Area not confirmed · Working v1/);
});

test('the certificate coverage panel names sources awaiting evidence separately from checked certificates', () => {
  const result = {...online, scope:'ISO 9001', sources:[], industry:{
    options:[{code:'34',label:'Engineering services'}], selected:'34', unknown:1, absent:1,
    pending_sources:[{name:'Unchecked supplier',url:'https://supplier.example.com/public-record'}],
    checked_without_sector:[{name:'Checked supplier',url:'https://issuer.example.com/certificate.pdf'}],
  }};
  const html = renderResearch({...data,research_online:result});
  assert.match(html, /See certificate coverage/);
  assert.match(html, /Certificate coverage · Engineering services/);
  assert.match(html, /Awaiting current certificate evidence[\s\S]*?href="https:\/\/supplier\.example\.com\/public-record"[^>]*>Unchecked supplier/);
  assert.match(html, /Sector absent from checked certificate[\s\S]*?href="https:\/\/issuer\.example\.com\/certificate\.pdf"[^>]*>Checked supplier/);
  assert.doesNotMatch(html, /data-online-lead=/);
});

test('the case research status takes precedence over the general supplier index setup', () => {
  const search = {configured: true, mode: 'local_index', scope: {purchase: 'Branded cupcakes', area: 'Abu Dhabi'}};
  const health = {search};
  const header = renderAgentHeader({...data, research_online: online}, 'research', {}, health);
  assert.match(header, /Public sources checked/);
  const labels = [
    [{status: 'completed'}, 'Public sources checked'],
    [{status: 'available', max_requests: 3}, 'Public check available'],
    [{status: 'available', max_requests: 0}, 'Collection allowance used'],
    [{status: 'running'}, 'Checking public sources'],
    [{status: 'partial'}, 'Public check incomplete'],
  ];
  for (const [state, expected] of labels) {
    const current = {...online, ...state};
    const connection = badgeConnections({...health, research_online: current}, 'research').search;
    assert.equal(connection.state, expected);
    assert.equal(connection.scope, 'branded shirts · Abu Dhabi');
    const row = renderSpecialistSearch(health, current);
    assert.ok(row.includes(expected));
    assert.doesNotMatch(row, /Branded cupcakes|Local index only/);
  }
  assert.match(renderSpecialistSearch(health), /Saved knowledge first/);
});


test('Explore asks for the date in chat without starting research or rendering an approval', async () => {
  const setup = {area:'Abu Dhabi', basis:'event-case', index_only:true, blockers:[], awaiting_event_date:true};
  assert.equal(await startSavedResearch({approveResearchChat:() => assert.fail('date is still pending')}, 'event', setup), false);
  assert.equal(renderResearchApproval(setup, {}, false), '');
  assert.match(renderResearchSuggestions(setup, false), /Date isn’t set yet/);
});

test('Tavily links follow the saved check and carry no evidence handoff', () => {
  const research = {...data.research, state:{index_only:true, location:'UAE', report_retrieval:{pools:{
    saved_case:{status:'zero'}, internal_directory:{status:'zero'}, public_index:{status:'out_of_scope'},
  }}}};
  const html = renderResearch({...data, research, research_browser_search:true, research_web_search:{
    status:'completed', requests:1, links:[{title:'Printer <example>', url:'https://printer.example.com/shirts'}],
  }});
  const saved = html.indexOf('Saved cases · checked, no matches');
  assert.ok(saved >= 0 && html.indexOf('Web links (1) · supplier fit unverified') > saved);
  assert.match(html, /aria-controls="research-more-web-results" aria-expanded="false">Web links/);
  assert.match(html, /id="research-more-web-results" hidden/);
  assert.match(html, /https:\/\/printer\.example\.com\/shirts[^>]*>Printer &lt;example&gt;<\/a>/);
  assert.doesNotMatch(html, /research-supplier-table|Supplier page awaiting review|<example>/);
  assert.doesNotMatch(html, /data-online-lead=|Open web search|made no live web requests/);
});

test('real discovery links render sourced supplier portraits and facts in the Research transcript', () => {
  const html = renderResearch({...data, research: {...data.research, state: {location: 'UAE'}},
    research_web_search: {status: 'completed', requests: 1, links: [
      {url: 'https://themerchlist.com/product-category/tshirts-polos/', title: 'Custom shirts'},
      {url: 'https://tshirtsagency.com/', title: 'T-Shirt Printing Dubai'},
      {url: 'https://www.dubaitshirtshub.com/t-shirt-factory-dubai', title: 'T Shirt Factory Dubai'},
      {url: 'https://themerchlist.com/unrelated-product', title: 'Another product'},
    ]},
  });
  assert.match(html, /class="research-supplier-comparison"/);
  assert.match(html, /Search area <strong>UAE-wide<\/strong>/);
  assert.equal((html.match(/research-suppliers\/[^"]+\.webp/g) || []).length, 3);
  assert.match(html, /themerchlist\.com\/wp-content\/uploads\/2023\/04\/t-shirt-short-sleeve-with-400x400\.png[^>]+>from supplier website<\/a>/);
  assert.match(html, /Supplier area[\s\S]*themerchlist\.com\/contact\//);
  assert.doesNotMatch(html, /Minimum order|1 shirt advertised/);
  assert.match(html, /Delivery coverage[\s\S]*Dubai, Sharjah and Ajman listed/);
  assert.match(html, /More web results \(1\)[\s\S]*Another product/);
  assert.doesNotMatch(html, /data-online-lead=/);
});

test('any checked supplier can show live comparison facts and retain its qualification action', () => {
  const html = renderResearch({...data, research_online: {
    ...online, sources: [{...lead, comparison: {
      offering: 'Ceramic mug', minimum: 'Minimum order: 12 pieces',
      price: 'AED 12.50–18 / piece',
      delivery: 'We deliver across the UAE.',
      photo: {url: 'https://printer.example.com/product-photo.png', webp: 'YWJjZA=='},
    }}],
  }});
  assert.match(html, /class="research-supplier-comparison"/);
  assert.match(html, /src="data:image\/webp;base64,YWJjZA=="/);
  assert.match(html, /Listed price[\s\S]*AED 12\.50–18 \/ piece/);
  assert.doesNotMatch(html, /Minimum order: 12 pieces/);
  const table = html.split('class="research-supplier-card-grid"')[1].split('</article>')[0];
  assert.equal((table.match(/<a /g) || []).length, 2);
  assert.match(table, /printer\.example\.com\/product-photo\.png[^>]+aria-label="Original photo from Example Printer">from supplier website<\/a>/);
  assert.doesNotMatch(table.split('<dl')[1], /<a /);
  assert.match(html, /data-online-lead="shirt-source"/);
  assert.match(html, /Unconfirmed/);
});


test('the exact mug product pages supply display prices without filling in unlisted prices', () => {
  const html = renderResearch({...data, research_online: {
    ...online, sources: [
      {...lead, name: 'TakeIt', url: 'https://takeit.ae/en/products/ceramic-mug', comparison: {}},
      {...lead, name: 'Printistan', url: 'https://printistan.ae/printing-services/mugs-printing-in-uae/', comparison: {}},
      {...lead, name: 'Ribbon & Seal', url: 'https://ribbonandseal.com/product/matte-two-tone-ceramic-mug-350ml', comparison: {}},
    ],
  }});
  assert.match(html, /Listed price[\s\S]*From AED 7 \/ piece[\s\S]*Not listed[\s\S]*Under AED 25 \/ piece/);
});

test('greetings and incomplete greetings stay in chat without starting discovery', async () => {
  assert.equal(researchIntakeReply('Hi!'), 'Hi! What would you like to source?');
  const calls = [];
  const api = {createSourcing: (...args) => calls.push(args)};
  const wellbeing = ['how r u', 'How are you doing?', 'Hi, how r u today?', 'how’s it going'];
  for (const message of wellbeing) assert.match(researchIntakeReply(message), /I’m doing well/);
  for (const message of ['hi', 'hi hohh', 'hey, can you find', 'hello there!', ...wellbeing]) {
    assert.equal(researchRequestGoal(message), '');
    await assert.rejects(runSupplierDiscovery(api, message, 'request', () => calls.push('limits')));
  }
  assert.deepEqual(calls, []);
});

test('real sourcing requests still work without quantity or location', () => {
  for (const message of ['i need branded t shirts', 'hi, i need branded t shirts', 'looking for high-visibility jackets', 'find suppliers for mugs', 'where can I find branded mugs?', 'can you source mugs', 'search suppliers for packaging', 'where can I buy mugs?', 'I need to order 500 USB drives']) {
    assert.equal(researchIntakeReply(message), null);
    assert.ok(researchRequestGoal(message), message);
  }
});

test('new and completed Research conversations share an inline reply region', () => {
  const entry = renderResearchEntry();
  const completed = renderResearch({...data, local_research_available: true}, {goal_first_entry: true});
  for (const html of [entry, completed]) {
    assert.match(html, /data-research-intake-replies role="status"/);
    assert.match(html, /data-research-entry-pending/);
    assert.match(html, /data-research-entry>/);
  }
});


test('a contact follow-up reads the current case without becoming a sourcing goal', () => {
  const current = {research_online:{sources:[
    {kind:'supplier',name:'Mug Studio',comparison:{contact:{email:'sales@example.com'}}},
    {kind:'supplier',name:'Print Studio'},
  ]}};
  const message = 'whats their cintact';
  const reply = researchIntakeReply(message,current);
  assert.match(reply,/Mug Studio.*sales@example.com/);
  assert.match(reply,/Print Studio.*No email or phone in the saved source/);
  assert.equal(researchRequestGoal(message),'');
  assert.ok(researchRequestGoal('find an email marketing agency'));
});


test('Research keeps unrelated questions and casual replies out of supplier discovery', async () => {
  const conversation = [
    'thanks so much', 'nice, thanks', 'hey there', 'what’s up', 'good evening',
    'I had a long day', 'tell me a joke', 'what is the capital of France?',
    'find the capital of France', 'I need help with my budget', 'can you compare those options?',
    'what do you do?', 'do you have any ideas?', 'find me a recipe for cake',
    'I want to watch a movie', 'I need some sleep', 'I want you to explain hybrid retrieval',
  ];
  for (const message of conversation) {
    assert.equal(researchRequestGoal(message), '', message);
    const turn = await resolveResearchMessage(message);
    assert.ok(turn.reply && !turn.goal, message);
  }
});

test('AI conversation and suggested topics cannot start a supplier search automatically', async () => {
  let sent = [];
  const ask = async text => {
    sent.push(text);
    return {intent: text === 'mugs' ? 'sourcing' : 'conversation', reply: 'Example AI reply'};
  };
  assert.deepEqual(await resolveResearchMessage('tell me a joke', {ask}),
    {reply:'Example AI reply', suggestion:''});
  assert.deepEqual(await resolveResearchMessage('mugs', {ask}),
    {reply:'Example AI reply', suggestion:'mugs'});
  assert.equal((await resolveResearchMessage('mugs')).suggestion, 'mugs');
  assert.equal((await resolveResearchMessage('i need branded t shirts', {ask})).goal,
    'i need branded t shirts');
  assert.deepEqual(sent, ['tell me a joke', 'mugs']);
});
