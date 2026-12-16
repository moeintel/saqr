import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {renderProjectAgentNavigation,mountProjectReferenceViews} from '../src/ai-project/project-reference-views.js';
import {renderAgentGuide} from '../src/agents/guide-view.js';
import {renderWorkspaceNavigation} from '../src/components/workspace-shell.js';
import {courseMapAssetUrl,courseMapRoute,validateCourseMapRows,courseTopicNavigation} from '../src/ai-project/course-map-view.js';

const root=new URL('../../',import.meta.url);
const read=name=>readFileSync(new URL(name,root),'utf8');
const map=JSON.parse(read('docs/course-map/2026-10-24/map.json'));
const escape=value=>String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#39;');

test('both ANLP documents are under Assignments and older routes remain',()=>{
 const context=vm.createContext({window:{matchMedia:()=>({matches:true})},URL,URLSearchParams,location:new URL('http://saqr.local/src/ai-project/index.html')});
 for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js'])vm.runInContext(read('web/src/ai-project/'+name),context);
 const workspace=context.window.MAAI_PROJECT_WORKSPACE;
 for(const section of ['implementation','nlp-proposal','anlp-final-report','appendix','agents','course-map','anlp-presentation','assignment-2','assignment-3']){
  assert.equal(workspace.sectionId(section),section);
  const native=workspace.render({standalone:true,section,tileRail:true});
  const rail=native.match(/<aside class="project-tile-rail">([\s\S]+?)<\/aside>/)[1];
  assert.match(rail,/role="tablist"[^>]*aria-orientation="horizontal"/);
  const railTiles=[...rail.matchAll(/data-sourcing-tab="([^"]+)"[^>]*><span>(\d+)<\/span>/g)];
  assert.deepEqual(railTiles.map(([,id,number])=>[id,number]),[
   ['implementation','01'],['agents','02'],['course-map','03'],['software-review','04'],['anlp-presentation','05'],
  ]);
  const dropdown=rail.match(/<details class="project-assignments"[^>]*>([\s\S]+?)<\/details>/)[1];
  const assignmentChoices=[...dropdown.matchAll(/data-sourcing-tab="([^"]+)"[^>]*data-assignment-tile/g)];
  assert.deepEqual(assignmentChoices.map(([,id])=>id),['nlp-proposal','anlp-final-report','assignment-2','assignment-3']);
  assert.match(rail, /<strong>ANLP Proposal<\/strong>/);
  assert.match(rail, /<strong>ANLP Submission<\/strong>/);
  assert.equal(dropdown.includes('aria-current="page"'), ['nlp-proposal','anlp-final-report','assignment-2','assignment-3'].includes(section));
  if(section==='appendix'){
   assert.match(native,/id="sourcing-panel-appendix" aria-label="Supporting Appendix"/);
   assert.doesNotMatch(rail,/aria-selected="true"/);
   assert.match(rail,/id="sourcing-tab-implementation"[^>]*tabindex="0"/);
  }else if(['nlp-proposal','anlp-final-report','assignment-2','assignment-3'].includes(section)){
   const label=section==='nlp-proposal'?'ANLP Proposal':section==='anlp-final-report'?'ANLP Submission':section==='assignment-2'?'AIP Assignment #2':'AIP Assignment #3';
   assert.match(dropdown,new RegExp('data-assignment-label>'+label+'<'));
   assert.match(dropdown,new RegExp('id="sourcing-tab-'+section+'"[^>]*aria-current="page"'));
   assert.match(native,new RegExp('role="region" id="sourcing-panel-'+section+'"[^>]*(?<! hidden)>'));
   assert.doesNotMatch(rail,/aria-selected="true"/);
  }else{
   assert.match(dropdown,/data-assignment-label>Assignments</);
   assert.match(rail,new RegExp('id="sourcing-tab-'+section+'"[^>]*aria-selected="true"'));
   if(section==='anlp-final-report')assert.match(native,new RegExp('role="tabpanel" id="sourcing-panel-'+section+'"[^>]*(?<! hidden)>'));
  }
  assert.doesNotMatch(native,/<header class="sourcing-header"|data-project-(?:pdf|ppt)=|data-shared-navigation|data-implementation-navigation/);
  assert.match(native,/id="sourcing-panel-agents"[^>]*><div data-project-agent-guide>/);
  assert.doesNotMatch(native,/id="sourcing-panel-agents"[^>]*><div data-project-agent-navigation>/);
  assert.match(native,/<div data-project-course-map data-course-paper>/);
  assert.match(native,/id="sourcing-panel-course-map"[^>]*><div data-course-introduction/);

  const html=workspace.render({section});
  assert.equal((html.match(/role="tab"/g)||[]).length,10);
  assert.equal((html.match(/aria-selected="true"/g)||[]).length,1);
  assert.match(html,new RegExp('id="sourcing-tab-'+section+'"[^>]*aria-selected="true"'));
  assert.match(html,new RegExp('id="sourcing-panel-'+section+'"[^>]*(?<! hidden)>'));
  assert.doesNotMatch(html,/project-reference-links|<iframe|<(?:details|summary)\b/);
  assert.doesNotMatch(html,/data-product-identity/);
  assert.match(html,/data-sourcing-tab="implementation"[^>]*><span>01<\/span> <strong>Project Proposal<\/strong>/);
  assert.match(html,new RegExp('data-proposal-subtitle'+(['agents','course-map','assignment-2','assignment-3','anlp-final-report','anlp-presentation'].includes(section)?' hidden':'')+'>AI that researches markets'));
  assert.match(html,new RegExp('data-project-agent-navigation'+(section==='agents'?'':' hidden')+'></div>'));
  assert.match(html,/data-sourcing-tab="agents"[^>]*><span>04<\/span> <strong>SAQR's Agents<\/strong>/);
  assert.match(html,new RegExp('data-course-introduction'+(section==='course-map'?'':' hidden')+'>'));
  assert.match(html,/<h2 class="project-course-title">How I apply your course to my project<\/h2>/);
  for(const course of ['nlp','production']){
   assert.ok(html.includes('href="#view=projects&amp;project=course-map&amp;course='+course+'"'));
   assert.ok(html.includes('data-course-choice="'+course+'"'));
  }
  assert.doesNotMatch(html,/my idea is simple/);
  assert.match(html,/<div class="sourcing-header-abstract" aria-hidden="true"><img src="[^"\n]*sourcing-header-ai-convergence-2026-09-29\.png"/);
  assert.match(html,/<div class="sourcing-header-byline">/);
  const header=html.match(/<header class="sourcing-header">([\s\S]+?)<\/header>/)[1];
  assert.doesNotMatch(header,/Capstone|Formal research title|Autonomous Sourcing Intelligence/i);
  assert.ok(header.indexOf('data-proposal-status')<header.indexOf('class="sourcing-header-byline"'));
  assert.match(header,/within the buyer’s mandate/);
  assert.match(header,/data-header-instructor>Professor Artem Shelmanov<\/p>/);
  assert.match(header,/data-header-instructor>Professor Manzoor Khan<\/p>/);
  assert.match(header,/data-proposal-semester>[\s\S]*?Fall 2026<\/p>/);
  const downloads=[...header.matchAll(/<button\b([^>]*data-project-(?:pdf|ppt)[^>]*)>([\s\S]*?)<\/button>/g)];
  assert.equal(downloads.length,['assignment-3','anlp-final-report','anlp-presentation'].includes(section)?0:2);
  for(const [,attributes,body] of downloads){
   assert.match(body,/<svg[^>]*class="project-download-artwork"[^>]*aria-hidden="true"/);
   assert.match(body,attributes.includes('data-project-ppt') ? /<span data-pdf-label>EARLIER PPT<\/span>/ : section==='nlp-proposal' ? /<span data-pdf-label>OCTOBER PDF<\/span>/ : ['appendix','assignment-2'].includes(section) ? /<span data-pdf-label>DOWNLOAD PDF<\/span>/ : /<span data-pdf-label>Previous PDF<\/span>/);
   assert.match(attributes,/data-pdf-filename="[^"<>]+\.(?:pdf|pptx)"/);
  }
  if(section==='assignment-3') assert.match(html,/href="\/api\/documentation\/docs\/assessments\/ai_in_production\/assignment-3\/index\.html"/);
  else if(!['anlp-presentation','anlp-final-report'].includes(section)) assert.match(header,/role="status" aria-live="polite" data-pdf-status/);
  assert.match(html,/Prof. Manzoor/);assert.match(html,/Prof. Artem/);assert.match(html,/id="project-record-title"/);
 }
});

test('download marks use muted brand colours with restrained depth',()=>{
 const styles=read('web/src/ai-project/project-body.css');
 assert.match(styles,/\[data-project-pdf\] \.project-download-artwork\{color:#b74349\}/i);
 assert.match(styles,/\[data-project-ppt\] \.project-download-artwork\{color:#b3684b\}/i);
 assert.match(styles,/\.project-download-artwork\{[^}]*width:16px[^}]*height:16px[^}]*drop-shadow\(0 1px 1px/i);
 assert.match(styles,/\.sourcing-button:hover \.project-download-artwork\{[^}]*translateY\(-1px\)[^}]*drop-shadow\(0 2px 2px/i);
});

test('the original course document retains all current rows, fields, notes and resize resources',()=>{
 const html=read('course-map.html');
 assert.equal((html.match(/class="topic-row"/g)||[]).length,map.rows.length);
 for(const row of map.rows){assert.ok(html.includes('data-concept="'+row.id+'"'),row.id);assert.ok(html.includes('id="notes-'+row.anchor+'"'),row.id+' notes');}
 assert.match(html,/column-resize\.js/);assert.match(html,/review\.css/);assert.match(html,/<table[^>]*aria-label="Week, course concept/);
});

test('the sign-in-free course reader contains the exact source table, styles, artwork and ordered topic identities',()=>{
 const directory='web/src/ai-project/assets/course-map/';
 const bundle=JSON.parse(read(directory+'content.json'));
 assert.equal(bundle.html,read('course-map.html'));
 assert.equal(bundle.css,read('docs/reviews/2026-10-22-combined-course-plan/review.css'));
 assert.deepEqual(bundle.topicIds,map.rows.map(row=>row.id));
 assert.deepEqual(readFileSync(new URL(directory+'topic-icons.png',root)),readFileSync(new URL('docs/reviews/2026-10-22-combined-course-plan/assets/course-topic-icons-v1.png',root)));
 const loader=read('web/src/ai-project/project-reference-views.js');
 assert.doesNotMatch(loader,/\/api\/documentation|Sign in with current workspace access/);
 assert.match(loader,/assets\/course-map\/content\.json/);
 assert.match(courseMapAssetUrl('docs/reviews/2026-10-22-combined-course-plan/assets/course-topic-icons-v1.png','http://saqr.local'),/\/assets\/course-map\/topic-icons\.png$/);
});

test('course assets resolve against the original document and cannot introduce an external source',()=>{
 assert.equal(courseMapAssetUrl('docs/reviews/map.css?v=1','http://saqr.local'),'http://saqr.local/docs/reviews/map.css?v=1');
 assert.equal(courseMapAssetUrl('/web/src/assets/icon.png','http://saqr.local'),'http://saqr.local/web/src/assets/icon.png');
 for(const bad of ['https://external.example/style.css','javascript:alert(1)','data:text/html,bad','//outside.example/x'])assert.throws(()=>courseMapAssetUrl(bad,'http://saqr.local'));
});

test('week and evidence anchors remain native project routes, including quoted and escaped IDs',()=>{
 for(const anchor of ['nlp-week-7','evidence-point-n01-01','point-"<&']){
  const hash=courseMapRoute(anchor);const params=new URLSearchParams(hash.slice(1));
  assert.equal(params.get('view'),'projects');assert.equal(params.get('project'),'course-map');assert.equal(params.get('anchor'),anchor);assert.ok(!hash.includes('<'));
 }
});

test('the original table must match the complete ordered current topic identities',()=>{
 const ids=map.rows.map(row=>row.id);assert.doesNotThrow(()=>validateCourseMapRows(ids,[...ids]));
 for(const actual of [ids.slice(1),[...ids,'unknown'],[...ids].reverse(),[ids[0],...ids.slice(0,-1)]])assert.throws(()=>validateCourseMapRows(ids,actual));
 for(const invalid of [null,[],['A','A']])assert.throws(()=>validateCourseMapRows(invalid,invalid));
});

test('topic number navigation follows original order without wrapping or guessing unknown numbers',()=>{
 const ids=map.rows.map(row=>row.id);
 assert.deepEqual(courseTopicNavigation(ids,ids[0]),{index:0,previous:null,next:ids[1]});
 assert.deepEqual(courseTopicNavigation(ids,ids.at(-1)),{index:ids.length-1,previous:ids.at(-2),next:null});
 const boundary=map.rows.findIndex(row=>row.course!==map.rows[0].course);
 assert.equal(courseTopicNavigation(ids,ids[boundary-1]).next,ids[boundary]);
 assert.equal(courseTopicNavigation(ids,ids[boundary]).previous,ids[boundary-1]);
 assert.equal(courseTopicNavigation(ids,'unknown'),null);assert.equal(courseTopicNavigation([],ids[0]),null);
});

test('the project sidebar keeps its existing status accessible through the shared information popover',()=>{
 const project=renderWorkspaceNavigation({project:true});
 assert.doesNotMatch(project,/<details|<summary/);assert.match(project,/Runtime status is not checked/);
 assert.match(project,/Local workspace · sandbox mailbox/);assert.match(project,/id="load-demo" hidden/);
 assert.doesNotMatch(renderWorkspaceNavigation(),/<details|<summary/);
 assert.match(renderWorkspaceNavigation(),/id="workspace-info" class="workspace-details" popover/);
});


test('reader folios retain accessible page numbers and totals when a guide changes page count',()=>{
 const context=vm.createContext({window:{},URL,URLSearchParams});
 const source=read('web/src/ai-project/project-workspace.js').replace('  function restoreEditorialDocument(documentNode) {','  window.testFolio=editorialA4Folio;\n  function restoreEditorialDocument(documentNode) {');
 vm.runInContext(source,context);
 const page={},total={},attributes={};
 const footer={setAttribute:(name,value)=>attributes[name]=value,querySelector:selector=>selector==='[data-project-a4-page]'?page:total};
 const sheet={querySelector:()=>footer};
 context.window.testFolio(sheet,1,12);
 assert.equal(page.textContent,'01');assert.equal(total.textContent,'12');assert.equal(attributes['aria-label'],'Reading page 01 of 12');
 context.window.testFolio(sheet,3,3);
 assert.equal(page.textContent,'03');assert.equal(total.textContent,'03');assert.equal(attributes['aria-label'],'Reading page 03 of 03');
});

test('a directly opened companion keeps its own contents rail during reader initialization',()=>{
 const context=vm.createContext({
  window:{initialPanels:[],matchMedia:()=>({addEventListener(){},removeEventListener(){}}),addEventListener(){},removeEventListener(){}},
  document:{querySelector:()=>null,fonts:{ready:{then(){}}}},
  MutationObserver:class{observe(){} disconnect(){}},ResizeObserver:class{observe(){} disconnect(){}},
  URL,URLSearchParams
 });
 const source=read('web/src/ai-project/project-workspace.js')
  .replace('  let disposeReadingNavigation=', '  window.testReadingNavigation=createReadingNavigation;\n  let disposeReadingNavigation=')
  .replace(/updateNavigation\(root,project\(\),active\);\s*syncEditorialPagination\(root,active\);/,'window.initialPanels.push(active);');
 vm.runInContext(source,context);
 for(const panel of ['nlp-proposal','appendix','implementation','agents','course-map']){
  context.window.testReadingNavigation({dataset:{activePanel:panel},isConnected:false,querySelector:()=>null});
 }
 assert.deepEqual(Array.from(context.window.initialPanels),['nlp-proposal','appendix','implementation','agents','course-map']);
});


test('course routes retain topic anchors and restrict selection to the two original courses',()=>{
 for(const course of ['nlp','production']){
  const params=new URLSearchParams(courseMapRoute('notes-point-n01-01',course).slice(1));
  assert.equal(params.get('course'),course);assert.equal(params.get('anchor'),'notes-point-n01-01');
  const ids=map.rows.filter(row=>row.course===course).map(row=>row.id);
  assert.equal(ids.length,course==='nlp'?47:51);
  assert.equal(courseTopicNavigation(ids,ids[0]).previous,null);
  assert.equal(courseTopicNavigation(ids,ids.at(-1)).next,null);
  const other=map.rows.find(row=>row.course!==course).id;
  assert.equal(courseTopicNavigation(ids,other),null);
 }
 assert.equal(new URLSearchParams(courseMapRoute('','unknown').slice(1)).has('course'),false);
});


test('the preserved v2.8 cover retains its original identity and artwork',()=>{
 const context=vm.createContext({window:{},URL,URLSearchParams,location:new URL('http://saqr.local/src/ai-project/index.html')});
 for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js'])vm.runInContext(read('web/src/ai-project/'+name),context);
 const source=read('web/src/ai-project/project-workspace.js').replace('  const a4Documents=','  window.testCover=projectProposalCover;\n  const a4Documents=');
 vm.runInContext(source,context);
 const catalog=context.window.MAAI_PROJECTS,idea=catalog.ideas.find(i=>i.slug===catalog.projectFocus.id&&i.collection==='current');
 idea.completeProposal={...idea.completeProposal,referenceVersion:'2.8',sourceMarkdown:read('docs/reference/SAQR_MASTER_PROPOSAL_V2_8_2026-10-25.md')};
 const before=JSON.stringify(idea.completeProposal),html=context.window.testCover(idea);
 assert.match(html,/data-presentation-only="true"/);assert.match(html,/id="proposal-section-0" tabindex="-1">Project Proposal<\/h2>/);
 for(const text of ['SAQR',idea.projectHeaderMetadata.Subtitle,idea.projectHeaderMetadata.Author,'Prof. Manzoor','Master v2.8 · 25 October 2026'])assert.ok(html.includes(escape(text)),text);
 assert.match(html,/Submission and faculty acceptance unconfirmed/);
 assert.match(html,/project-proposal-cover-v2\.8\.svg/);
 assert.match(html,/figures in the photograph are not measured results/);
 const artwork=read('web/src/ai-project/assets/proposal-artwork/project-proposal-cover-v2.8.svg');
 const title=[...artwork.matchAll(/<text[^>]*id="project-title-\d+"[^>]*>([^<]+)<\/text>/g)].map(match=>match[1]).join(' ');
 const mission=[...artwork.matchAll(/<text[^>]*id="cover-description-line-\d+"[^>]*>([^<]+)<\/text>/g)].map(match=>match[1]).join(' ');
 assert.equal(title,'SAQR');assert.equal(mission,idea.projectHeaderMetadata.Subtitle);
 for(const text of ['PROJECT PROPOSAL',idea.projectHeaderMetadata.Author,'Prof. Artem','Prof. Manzoor'])assert.ok(artwork.includes(text),text);
 assert.doesNotMatch(artwork,/Capstone/i);assert.doesNotMatch(html,/Capstone/i);
 assert.match(artwork,/id="photographic-illustration"/);assert.match(artwork,/clip-path="url\(#photo-diagonal-clip\)"/);
 assert.doesNotMatch(artwork,/<script|<foreignObject|(?:href|src)="https?:/);
 assert.equal(JSON.stringify(idea.completeProposal),before);
});


test('reading roles follow explicit source labels without interpreting unlabeled prose',()=>{
 const context=vm.createContext({window:{},URL,URLSearchParams});
 const source=read('web/src/ai-project/project-workspace.js').replace('  function paginateEditorialDocument(root,panel) {','  window.testParagraphRole=paragraphRole;\n  function paginateEditorialDocument(root,panel) {');
 vm.runInContext(source,context);
 const role=context.window.testParagraphRole;
 for(const label of ['AI in Production question:','ACC question:','Later specialization question:'])assert.equal(role(label),'question');
 assert.equal(role('Hypothetical example:'),'example');assert.equal(role('Problem statement:'),'statement');
 assert.equal(role('Author and proposed project lead:'),'attribution');assert.equal(role('Index-first research:'),'labelled');
 for(const prose of ['The buyer can ask a question.','A hypothetical example can help','This is a question',''])assert.equal(role(prose),'');
 const master=read('docs/reference/SAQR_MASTER_PROPOSAL_V2_7_2026-10-24.md');
 assert.match(master,/\*\*AI in Production question:\*\*/);assert.match(master,/\*\*Hypothetical example:\*\*/);
});


test('publication pagination rejects overflow in either dimension, allowing only rounding tolerance',()=>{
 const context=vm.createContext({window:{},URL,URLSearchParams});
 const source=read('web/src/ai-project/project-workspace.js').replace('  function restoreEditorialDocument(documentNode) {','  window.testPageFits=editorialPageFits;\n  function restoreEditorialDocument(documentNode) {');
 vm.runInContext(source,context);
 const fits=context.window.testPageFits;
 assert.equal(fits({clientWidth:800,scrollWidth:800,clientHeight:1100,scrollHeight:1100}),true);
 assert.equal(fits({clientWidth:800,scrollWidth:801,clientHeight:1100,scrollHeight:1101}),true);
 assert.equal(fits({clientWidth:800,scrollWidth:832,clientHeight:1100,scrollHeight:1100}),false);
 assert.equal(fits({clientWidth:800,scrollWidth:800,clientHeight:1100,scrollHeight:1102}),false);
 assert.equal(fits({clientWidth:800,scrollWidth:1200,clientHeight:1100,scrollHeight:1300}),false);
});


test('picture badges open one combined view for all six agents, including old mode links',()=>{
 for(const group of ['team','brief','research','qualification','outreach','commercial'])for(const mode of ['explanation','architecture']){
  const html=renderProjectAgentNavigation({group,mode});
  const anchors=[...html.matchAll(/<a href="([^"]+)"[^>]*>/g)].map(match=>({url:new URLSearchParams(match[1].replaceAll('&amp;','&').slice(1)),current:match[0].includes('aria-current="page"')}));
  assert.equal(anchors.length,5);
  assert.equal(anchors.filter(item=>item.current).length,1);
  for(const item of anchors){
   assert.equal(item.url.get('project'),'agents');
   assert.equal(item.url.has('mode'),false);
   assert.equal(item.current,item.url.get('agent')===(group==='qualification'?'research':group));
  }
  for(const name of ['reem','emma','moe','ethan'])assert.ok(html.includes('saqr-'+name+'.webp'));
  assert.doesNotMatch(html,/<details|<summary|<button|Guide view/);
 }
});

test('guide badges respect saved portraits and role-symbol choices without writing preferences',()=>{
 const preferences={agent_personas:{brief:'gen-9',research:'role',comparison:'gen-7'}};
 const before=JSON.stringify(preferences);
 const html=renderProjectAgentNavigation({group:'commercial',mode:'architecture'},preferences);
 assert.match(html,/saqr-dima.webp/);assert.match(html,/saqr-maryam.webp/);
 assert.doesNotMatch(html,/saqr-reem.webp|saqr-emma.webp|saqr-ethan.webp/);
 assert.equal(JSON.stringify(preferences),before);
 const fallback=renderProjectAgentNavigation({group:'unknown',mode:'unknown'});
 assert.match(fallback,/agent=team" data-agent-guide data-agent-role="team" aria-current="page"/);
});

test('Project capability links stay in Project, retain the return route and focus the selected tool',()=>{
 const globals=['location','history','window','requestAnimationFrame'];
 const prior=new Map(globals.map(key=>[key,Object.getOwnPropertyDescriptor(globalThis,key)]));
 let links=[],focused=null,refreshes=0;
 const events=new Map();
 const capabilitySelector='[data-project-agent-guide] .capability-tabs [data-agent-guide]';
 const navigation={innerHTML:''};
 const host={
  set innerHTML(html){
   const tabs=html.match(/<nav class="capability-tabs"[\s\S]*?<\/nav>/)?.[0]||'';
   links=[...tabs.matchAll(/<a\b([^>]+)>([^<]+)<\/a>/g)].map(([,source,text])=>{
    const attributes=Object.fromEntries([...source.matchAll(/([\w-]+)="([^"]*)"/g)].map(([,key,value])=>[key,value.replaceAll('&amp;','&')]));
    return {text,getAttribute:key=>attributes[key]??null,setAttribute:(key,value)=>{attributes[key]=value;},focus(){focused=text;},
     closest(selector){return selector==='.capability-tabs'?{}:selector.split(',').some(part=>part.trim()===capabilitySelector)?this:null;}};
   });
  },
  querySelector(selector){
   if(selector==='.agent-guide')return {classList:{add(){}}};
   if(selector==='.agent-guide-reading')return {prepend(){},querySelectorAll(){return [];}};
   return {remove(){}};
  },
  querySelectorAll:selector=>selector==='.capability-tabs [data-agent-guide]'?links:[],
 };
 const root={dataset:{activePanel:'agents'},_proposalReader:{refresh(){refreshes++;}},
  querySelector(selector){
   if(selector==='[data-project-agent-guide]')return host;
   if(selector==='[data-project-agent-navigation]')return navigation;
   if(selector==='.capability-tabs [aria-current="page"]')return links.find(link=>link.getAttribute('aria-current')==='page');
   return null;
  },
  addEventListener(name,listener){events.set(name,listener);},
 };
 try{
  globalThis.location=new URL('http://saqr.local/src/ai-project/index.html?return=%2F%3Fview%3Ddesk#view=projects&project=agents&agent=research');
  globalThis.history={pushState(_state,_title,url){globalThis.location=new URL(url,globalThis.location);}};
  globalThis.window={scrollTo(){}};
  globalThis.requestAnimationFrame=callback=>callback();
  mountProjectReferenceViews(root).activate('agents');
  const expectedReturn=location.search;
  for(const group of ['qualification','research','qualification']){
   assert.equal(links.length,2);
   for(const link of links){const url=new URL(link.getAttribute('href'),location);assert.equal(url.pathname,location.pathname);assert.equal(new URLSearchParams(url.hash.slice(1)).get('project'),'agents');}
   const link=links.find(item=>item.text.toLowerCase()===group);let prevented=false;
   events.get('click')({target:link,button:0,preventDefault(){prevented=true;}});
   assert.equal(prevented,true);
   assert.equal(location.pathname,'/src/ai-project/index.html');assert.equal(location.search,expectedReturn);
   assert.equal(new URLSearchParams(location.hash.slice(1)).get('agent'),group);
   assert.equal(focused,group==='research'?'Research':'Qualification');
  }
  const before=location.href;let prevented=false;
  events.get('click')({target:links[0],button:0,ctrlKey:true,preventDefault(){prevented=true;}});
  assert.equal(prevented,false);assert.equal(location.href,before);assert.equal(refreshes,4);
  const about=renderAgentGuide({group:'research'});
  assert.match(about,/href="\/\?view=about&amp;section=agents&amp;agent=qualification&amp;mode=explanation"/);
 }finally{
  for(const key of globals){const descriptor=prior.get(key);if(descriptor)Object.defineProperty(globalThis,key,descriptor);else delete globalThis[key];}
 }
});
