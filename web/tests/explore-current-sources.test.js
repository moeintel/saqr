import assert from 'node:assert/strict';
import test from 'node:test';

import {renderResearch} from '../src/agents/research.js';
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
  assert.match(sources, /<h3>Public sources<\/h3>[\s\S]*https:\/\/printer\.example\.com/);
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
  }}, {}, {}, [{role:'assistant',text:'Hi! What can I help you with?'}]);
  const prior = html.indexOf('Hi! What can I help you with?');
  const request = html.indexOf(goal, prior);
  const reply = html.indexOf('Abu Dhabi</p>', request);
  const result = html.indexOf('Saved cases · checked, no matches', reply);
  assert.ok(prior>=0 && request>prior && reply>request && result>reply);
  assert.ok(html.indexOf('id="research-online-form"')>result);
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

test('a completed saved check outside the reviewed scope offers standalone browser search', () => {
  const research = {...data.research, state:{index_only:true, location:'Abu Dhabi',
    report_retrieval:{pools:{saved_case:{status:'zero'}, internal_directory:{status:'zero'},
      public_index:{status:'out_of_scope'}}},
  }};
  const input = {...data, description:'Find heavy-duty storage bins', research};
  const html = renderResearch({...input, research_browser_search:true});
  assert.ok(html.indexOf('Search the public web') > html.indexOf('Saved cases · checked, no matches'));
  assert.match(html, /href="https:\/\/duckduckgo\.com\/" target="_blank" rel="noopener noreferrer"/);
  assert.doesNotMatch(html, /id="research-online-form"/);
  assert.doesNotMatch(renderResearch(input), /Open web search/);
  assert.doesNotMatch(renderResearch({...input, research_browser_search:true, research_online:online}), /Open web search/);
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
  assert.match(renderSpecialistSearch(health), /Local index only/);
});


test('Explore asks for the date in chat without starting research or rendering an approval', async () => {
  const setup = {area:'Abu Dhabi', basis:'event-case', index_only:true, blockers:[], awaiting_event_date:true};
  assert.equal(await startSavedResearch({approveResearchChat:() => assert.fail('date is still pending')}, 'event', setup), false);
  assert.equal(renderResearchApproval(setup, {}, false), '');
  assert.match(renderResearchSuggestions(setup, false), /Date isn’t set yet/);
});
