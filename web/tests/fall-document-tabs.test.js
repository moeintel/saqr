import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {createHash} from 'node:crypto';
import {mountAnlpPresentation} from '../src/ai-project/anlp-presentation-view.js';
import {projectEntryPath} from '../src/ai-project/navigation.js';
import {projectDocumentHash,projectDocumentSelection,normalizeAnlpHash} from '../src/ai-project/project-document-navigation.js';
import {loadTileOrder,tileOrderKey} from '../src/ai-project/tile-order.js';
import {mountProjectDocuments} from '../src/ai-project/project-document-views.js';
import {validateHandoff,handoffSection,handoffLink,handoffSectionNavigation,handoffSectionTarget,mountProfessorHandoff} from '../src/ai-project/handoff-view.js';

const root=new URL('../../',import.meta.url),read=name=>readFileSync(new URL(name,root),'utf8');
const tick=()=>new Promise(resolve=>setImmediate(resolve));
const deferred=()=>{let resolve,reject;const promise=new Promise((a,b)=>{resolve=a;reject=b;});return {promise,resolve,reject};};

function mounts(options={}) {
  const elements=()=>({setAttribute(){},addEventListener(type,fn){this[type]=fn;}});
  const owner={createElement:elements};
  const review={ownerDocument:owner,replaceChildren(...nodes){this.nodes=nodes;}};
  const handoff={ownerDocument:owner,replaceChildren(...nodes){this.nodes=nodes;}};
  const root={querySelector:key=>key.includes('software-review')?review:handoff};
  const reads=[],events=[],readers=[];let params=new URLSearchParams();
  const loader=async(host,settings)=>{
    reads.push({host,settings});
    if(options.load)return options.load(host,settings);
    const reader={select:value=>events.push(['select',value]),setActive:value=>events.push(['active',value]),focus:()=>events.push(['focus']),destroy:()=>events.push(['destroy'])};
    readers.push(reader);return reader;
  };
  const controller=mountProjectDocuments(root,{readParams:()=>params,onNavigate:hash=>events.push(['navigate',hash]),mountReview:loader,mountHandoff:loader});
  return {controller,review,handoff,reads,events,readers,setParams:value=>{params=new URLSearchParams(value);}};
}

test('ANLP Presentation preserves the complete reviewed standalone edition',()=>{
  const bytes=readFileSync(new URL('web/src/ai-project/assets/anlp-presentation/Saqr_ANLP_Presentation.html',root));
  const html=bytes.toString('utf8');
  const hash=createHash('sha256').update(bytes).digest('hex');
  assert.equal(hash,'63bdafaa7954ee4942dc5abbdfc07e2ffc899af99419e9be8732e348401138a1');
  assert.ok(read('web/src/ai-project/anlp-presentation-view.js').includes(hash));
  assert.equal(html.match(/<article class="slide/g).length,12);
  assert.equal(html.match(/<summary>Questions /g).length,12);
  assert.equal(html.match(/<h3>/g).length,64);
  assert.equal(html.match(/<figure aria-label="Final report, page /g).length,7);
  assert.deepEqual([...html.matchAll(/data-demo="(\w+)"/g)].map(m=>m[1]),['mover','fee']);
});

test('ANLP slide 12 separates retrieval from quotation scores and derives F1 from saved counts',()=>{
  const html=read('web/src/ai-project/assets/anlp-presentation/Saqr_ANLP_Presentation.html');
  const slide=html.match(/<article class="slide metrics" hidden>([\s\S]*?)<\/article>/)[1];
  const [body,notes]=slide.split('<template>');
  const result=JSON.parse(read('evaluations/nlp/results/diagnostic-pilot-2026-12-10/result.json'));
  const tiny=result.rankings.filter(row=>row.method==='hybrid_tinybert');
  assert.equal(tiny.length,10);
  assert.ok(body.includes(tiny.filter(row=>row.document_recall_at_3===1).length+' / 10 (100%)'));
  for(const metric of ['binary_ndcg_at_3','mrr'])assert.equal(result.retrieval_summary.hybrid_tinybert[metric],1);
  const {direct,evidence_constrained}=result.quotation_summary;
  const [submitted,followUp]=body.split('15 Dec / After submission');
  assert.ok(followUp);
  const rows=[...submitted.matchAll(/<tr[^>]*><td>([^<]+)<\/td><td>([^<]+)<\/td><td>([^<]+)<\/td><\/tr>/g)];
  const percent=value=>Number((100*value).toFixed(1))+'%';
  const scores=({tp,fp,fn,correct_nulls,null_reference_slots})=>{
    const fraction=(n,d)=>n+' / '+d+' ('+percent(n/d)+')';
    return [fraction(tp+correct_nulls,tp+fn+null_reference_slots),fraction(tp,tp+fp),
      fraction(tp,tp+fn),percent(2*tp/(2*tp+fp+fn))];
  };
  assert.deepEqual(rows.map(row=>row[1]),['Field accuracy','Precision','Recall','F1 score']);
  assert.deepEqual(rows.map(row=>row[2]),scores(direct));
  assert.deepEqual(rows.map(row=>row[3]),scores(evidence_constrained));
  assert.match(submitted,/Ten synthetic searches/);
  assert.match(submitted,/Five synthetic quotations/);
  assert.match(followUp,/Amazon.*Exact product first/);
  assert.match(followUp,/CanadaBuys.*Listed supplier in top 3/);
  const slides=[...html.matchAll(/<article class="slide[^>]*>([\s\S]*?)<template>/g)].map(m=>m[1]);
  const checkRate=(source,count,total)=>{
    const ratio=count+' / '+total;
    assert.ok(source.includes('>'+ratio),ratio);
    return ratio+' ('+percent(count/total)+')';
  };
  const rates=[...followUp.matchAll(/<td>(\d+ \/ \d+ \([\d.]+%\))<\/td>/g)].map(m=>m[1]);
  assert.deepEqual(rates,[
    checkRate(slides[7],327,500),checkRate(slides[7],316,500),
    checkRate(slides[7],16,20),checkRate(slides[7],13,20),
    ...[16,14,10].map(count=>checkRate(slides[9],count,16)),
  ]);
  assert.match(followUp,/Found the relevant wording[\s\S]*Produced a draft[\s\S]*Kept all required terms/);
  assert.match(body,/calculated F1 from Table 2/);
  assert.equal(notes.match(/<h3>/g).length,4);
  assert.ok(html.indexOf('Only one offer has a confirmed total')<html.indexOf(slide));
});

test('ANLP Presentation rejects an altered download before reading its markup',async t=>{
  t.mock.method(globalThis,'fetch',async()=>new Response('<html>Another edition</html>'));
  await assert.rejects(mountAnlpPresentation({}),/does not match the reviewed edition/);
});

test('ANLP opens the submission and retires only the old submission tile from saved orders',()=>{
  const route=projectDocumentHash('anlp-presentation');
  const params=new URLSearchParams(route.slice(1));
  assert.equal(params.get('project'),'anlp-presentation');
  assert.equal(projectDocumentSelection('anlp-presentation',params),'report');
  const assignments=['nlp-proposal','assignment-2','assignment-3'];
  const defaults=['implementation','agents','course-map','software-review','anlp-presentation',...assignments];
  const saved=['agents','software-review','implementation','course-map','anlp-final-report','nlp-proposal','assignment-3','assignment-2'];
  const order=loadTileOrder(defaults,{getItem:()=>JSON.stringify(saved)},assignments);
  assert.deepEqual(order,[...saved.slice(0,4),'anlp-presentation',...saved.slice(5)]);
});

test('the submitted PDF and architecture diagram are the originals inside the reviewed deck',()=>{
  const html=read('web/src/ai-project/assets/anlp-presentation/Saqr_ANLP_Presentation.html');
  const pdf=html.match(/<script type="application\/pdf" id="original"[^>]*>([^<]+)<\/script>/)[1];
  assert.equal(createHash('sha256').update(Buffer.from(pdf,'base64')).digest('hex'),
    'e2af79146e6058e196f2d3fde14f084e2f512fa3e0c30f18e1b892921582a09d');
  assert.ok(html.includes('page 7 of 7 · System architecture diagram'));
  const groups=[...html.matchAll(/<template>([\s\S]*?)<\/template>/g)];
  assert.equal(groups.length,12);
  const pairs=groups.map(([,group])=>[...group.matchAll(/<h3>[^<]+<\/h3>\s*<p>[^<]+<\/p>/g)].length);
  assert.ok(pairs.every(n=>n>0));
  assert.equal(pairs.reduce((a,b)=>a+b,0),64);
  const counts=groups.map(([,group])=>Number(group.match(/<summary>Questions <span>(\d+)<\/span>/)[1]));
  assert.deepEqual(counts,pairs);
  assert.ok(html.includes('I tested two sets of rules. One matched phrases.'));
  const studies=[...html.matchAll(/<article class="slide[^>]*>([\s\S]*?)<template>/g)].map(m=>m[1]);
  assert.equal(studies[1].match(/class="persona"/g).length,4);
  for (const role of ['Sourcing Lead','Supplier Intelligence','Supplier Engagement','Commercial Intelligence']) {
    assert.ok(studies[1].includes(role));
  }
  for (const term of ['Retrieval','Extraction','500 or more','unknown']) assert.ok(studies[2].includes(term));
  const [comparison,workflows]=studies[2].split('<tr class="agent-maps">');
  assert.match(comparison,/Source[\s\S]*NLP method[\s\S]*Buyer check/);
  assert.equal(workflows.match(/class="mini-path"/g).length,2);
  assert.match(workflows,/Match words[\s\S]*Match meaning[\s\S]*Review evidence and shortlist suppliers/);
  assert.match(workflows,/ten-day promise[\s\S]*500-chair delivery condition[\s\S]*missing date for 200 chairs/);
  for (const term of ['BM25','Hybrid search','Reranking','shared words','meaning','together']) assert.ok(studies[3].includes(term));
  assert.ok(studies[5].includes('Direct rules') && studies[5].includes('Stricter rules'));
  assert.deepEqual(studies.slice(3,7).map(s=>s.match(/<div class="phase">([^<]+)/)[1].trim()),[
    ...Array(2).fill('Study 1 / Retrieval'), ...Array(2).fill('Study 2 / Extraction')
  ]);
  assert.ok(studies.slice(7,10).every(s=>s.includes('After submission / ')));
  assert.ok(studies[4].includes('0.5631') && studies[4].includes('0.9250'));
  assert.ok(studies[5].includes('19 / 20') && studies[5].includes('91.7%'));
  assert.ok(studies[9].includes('10 / 16'));
  assert.ok(!html.toLowerCase().includes('both readers'));
  const questions=[...html.matchAll(/<h3>([^<]+)<\/h3>/g)].map(m=>m[1]);
  assert.equal(new Set(questions).size,64);
  assert.deepEqual(questions.slice(0,3),['What is the value of Saqr to a buyer?', 'How accurate is Saqr?', 'Where exactly is the NLP in this project?']);
});

test('ANLP links open the correct section, including older report and guide links',()=>{
  for(const section of ['report','slides','questions','guide']){
    const hash=projectDocumentHash('anlp-presentation',section);
    assert.equal(normalizeAnlpHash(hash),hash);
    assert.equal(projectDocumentSelection('anlp-presentation',new URLSearchParams(hash.slice(1))),section);
  }
  for(const [legacy,current] of [['','report'],['report','report'],['submission','guide']]){
    const hash=normalizeAnlpHash('#view=projects&project=anlp-final-report&section='+legacy+'&keep=1');
    assert.equal(hash,'#view=projects&project=anlp-presentation&section='+current+'&keep=1');
  }
  assert.equal(normalizeAnlpHash('#view=projects&project=nlp-proposal'),'#view=projects&project=nlp-proposal');
  assert.equal(projectDocumentSelection('anlp-presentation',new URLSearchParams('project=anlp-presentation&section=unknown')),'report');
});

test('the ANLP reader is reused across sections and keeps its selection on return',async()=>{
  const host={ownerDocument:{createElement:()=>({setAttribute(){}})},replaceChildren(){}};
  const calls=[],routes=[];
  let params=new URLSearchParams('project=anlp-presentation&section=questions'),loads=0;
  const controller=mountProjectDocuments({querySelector:()=>host},{
    readParams:()=>params,onNavigate:hash=>routes.push(hash),
    mountPresentation:async (el,options)=>{
      loads++;
      assert.equal(el,host);
      assert.equal(options.section,'questions');
      return {select(value){calls.push(value);},focus(){},setActive(){},destroy(){}};
    }
  });
  await controller.activate('anlp-presentation');
  params.set('section','slides');
  await controller.activate('anlp-presentation');
  await controller.activate('agents');
  params=new URLSearchParams('project=agents');
  assert.equal(controller.route('anlp-presentation'),'#view=projects&project=anlp-presentation&section=slides');
  await controller.activate('anlp-presentation');
  assert.equal(loads,1);
  assert.deepEqual(calls,['questions','slides','slides']);
  assert.deepEqual(routes,[]);
  controller.destroy();
});

test('Fall document hashes preserve the exact topic/section and safe return destination',()=>{
  const review=projectDocumentHash('software-review','d20-source & scope');
  assert.equal(new URLSearchParams(review.slice(1)).get('topic'),'d20-source & scope');
  assert.equal(projectDocumentSelection('software-review',new URLSearchParams(review.slice(1))),'d20-source & scope');
  const handoff=projectDocumentHash('professor-handoff','developer-checks');
  assert.equal(new URLSearchParams(handoff.slice(1)).get('topic'),'handoff-developer-checks');
  assert.equal(projectDocumentSelection('professor-handoff',new URLSearchParams(review.slice(1))),'status');
  assert.equal(projectDocumentSelection('professor-handoff',new URLSearchParams('project=professor-handoff&section=install')),'install','earlier install links remain exact');
  assert.throws(()=>projectDocumentHash('external','https://example.com'),/Unknown/);
  assert.equal(new URL(projectEntryPath('https://example.com'),'http://saqr.local').searchParams.get('return'),'/?view=desk');
});

test('older custom tile order retains every relative choice and assignment group when the peers arrive',()=>{
  const defaults=['implementation','agents','course-map','software-review','professor-handoff','nlp-proposal','assignment-2','assignment-3'];
  const assignments=['nlp-proposal','assignment-2','assignment-3'];
  const values=new Map([[tileOrderKey,JSON.stringify(['assignment-3','course-map','agents','assignment-2','implementation','nlp-proposal'])],['other-choice','kept']]);
  assert.deepEqual(loadTileOrder(defaults,{getItem:key=>values.get(key)},assignments),['course-map','agents','implementation','software-review','professor-handoff','assignment-3','assignment-2','nlp-proposal']);
  assert.equal(values.get('other-choice'),'kept');
  assert.equal(values.size,2,'Reading a layout creates no preference write');
});

test('the native document tabs are real labelled panels while old assignments and source routes remain',()=>{
  const context=vm.createContext({window:{matchMedia:()=>({matches:true})},URL,URLSearchParams,location:new URL('http://saqr.local/src/ai-project/index.html')});
  for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js'])vm.runInContext(read('web/src/ai-project/'+name),context);
  const workspace=context.window.MAAI_PROJECT_WORKSPACE;
  for(const section of ['software-review','anlp-presentation','code-map']) {
    assert.equal(workspace.sectionId(section),section);
    const html=workspace.render({standalone:true,section,tileRail:true});
    const rail=html.match(/<aside class="project-tile-rail">([\s\S]+?)<\/aside>/)[1];
    assert.deepEqual([...rail.matchAll(/role="tab"[^>]*data-sourcing-tab="([^"]+)"/g)].map(match=>match[1]),['implementation','agents','course-map','software-review','anlp-presentation','code-map']);
    assert.match(html,new RegExp('id="sourcing-panel-'+section+'"[^>]*aria-labelledby="sourcing-tab-'+section+'"[^>]*(?<! hidden)>'));
    assert.match(rail,new RegExp('id="sourcing-tab-'+section+'"[^>]*aria-selected="true"'));
    for(const id of ['nlp-proposal','assignment-2','assignment-3'])assert.match(rail,new RegExp('data-sourcing-tab="'+id+'"[^>]*data-assignment-tile'));
    assert.equal(workspace.assignmentDownload(section),null);
  }
  for(const id of ['implementation','agents','course-map','nlp-proposal','assignment-2','assignment-3','academic','production-proposal','inference-autopilot'])assert.equal(workspace.sectionId(id),id);
});

test('the main keyboard tab group wraps from Code Map to Project Proposal',()=>{
  const source=read('web/src/ai-project/project-workspace.js');
  const start=source.indexOf("    tabEvents.addEventListener('keydown',event=>{");
  const end=source.indexOf("    tabEvents.addEventListener('click'",start);
  const ids=['implementation','agents','course-map','software-review','anlp-presentation','code-map'],selected=[];let handler;
  const list={getAttribute:()=> 'horizontal',querySelectorAll:()=>ids.map(id=>({dataset:{sourcingTab:id}}))};
  const context=vm.createContext({tabEvents:{addEventListener:(type,fn)=>{handler=fn;}},select:id=>selected.push(id)});
  vm.runInContext(source.slice(start,end),context);
  function key(id,value){let prevented=false;const tab={dataset:{sourcingTab:id},closest:()=>list};handler({key:value,target:{closest:()=>tab},preventDefault:()=>{prevented=true;}});return prevented;}
  assert.ok(key('implementation','ArrowRight'));assert.ok(key('agents','ArrowLeft'));assert.ok(key('software-review','ArrowRight'));assert.ok(key('anlp-presentation','ArrowRight'));assert.ok(key('code-map','ArrowRight'));assert.ok(key('implementation','ArrowLeft'));assert.ok(key('software-review','Home'));assert.ok(key('implementation','End'));
  assert.deepEqual(selected,['agents','implementation','anlp-presentation','code-map','implementation','code-map','implementation','code-map']);
  assert.equal(key('agents','Enter'),false);
});

test('static readers mount lazily, restore exact selections and deactivate on another tab',async()=>{
  const app=mounts();app.setParams('project=software-review&topic=decision-20');
  await app.controller.activate('implementation');assert.equal(app.reads.length,0);
  await app.controller.activate('software-review');assert.equal(app.reads.length,1);assert.equal(app.reads[0].settings.topic,'decision-20');
  app.reads[0].settings.onNavigate('d20-source');
  assert.equal(app.events.at(-1)[1],projectDocumentHash('software-review','d20-source'));
  app.setParams('project=course-map');await app.controller.activate('course-map');
  assert.deepEqual(app.events.at(-1),['active',false]);
  app.reads[0].settings.onNavigate('remaining');assert.notEqual(app.events.at(-1)[0],'navigate');
  await app.controller.activate('software-review');assert.equal(app.reads.length,1);
  assert.equal(app.controller.route('software-review'),projectDocumentHash('software-review','remaining'));
  app.controller.destroy();await app.controller.activate('professor-handoff');assert.equal(app.reads.length,1);
});

test('switching away aborts a pending document and a late successful reader is destroyed without focus',async()=>{
  const pending=deferred(),events=[];
  const app=mounts({load:()=>pending.promise});
  const opening=app.controller.activate('software-review');await tick();
  await app.controller.activate('agents');assert.ok(app.reads[0].settings.signal.aborted);
  pending.resolve({select:()=>events.push('select'),setActive:()=>events.push('active'),focus:()=>events.push('focus'),destroy:()=>events.push('destroy')});
  await opening;assert.deepEqual(events,['destroy']);
});

test('destroy aborts pending document work and cannot publish a later reader',async()=>{
  const pending=deferred(),events=[],app=mounts({load:()=>pending.promise});
  const opening=app.controller.activate('professor-handoff');await tick();app.controller.destroy();
  assert.ok(app.reads[0].settings.signal.aborted);
  pending.resolve({destroy:()=>events.push('destroy')});await opening;assert.deepEqual(events,['destroy']);
});

test('a failed static mount offers an explicit retry without a hidden second request',async()=>{
  let count=0;const app=mounts({load:async()=>{++count;throw new Error('Source unavailable');}});
  await app.controller.activate('professor-handoff');assert.equal(count,1);
  assert.equal(app.review.nodes[0].textContent,'Source unavailable');
  app.review.nodes[1].click();await tick();assert.equal(count,2);
});

test('handoff keyboard navigation is bounded and never changes a supplier or case selection',()=>{
  const ids=['status','install','demonstrate','ai-setup','evidence','developer-checks'];
  assert.deepEqual(handoffSectionNavigation(ids,'ai-setup'),{index:3,previous:'demonstrate',next:'evidence'});
  assert.equal(handoffSectionTarget(ids,'status','ArrowLeft'),null);
  assert.equal(handoffSectionTarget(ids,'developer-checks','ArrowRight'),null);
  assert.equal(handoffSectionTarget(ids,'ai-setup','Home'),'status');
  assert.equal(handoffSectionTarget(ids,'ai-setup','End'),'developer-checks');
  assert.equal(handoffSectionTarget(ids,'ai-setup','ArrowRight'),'evidence');
  assert.equal(handoffSectionTarget(ids,'ai-setup','Enter'),null);
  assert.equal(handoffSectionNavigation(ids,'not-a-section'),null);
});

test('handoff links retain original same-origin documentation authority and reject executable URLs',()=>{
  assert.equal(handoffLink('README.txt','http://saqr.local'),'http://saqr.local/api/documentation/docs/handoff/README.txt');
  assert.equal(handoffLink('../reference/status/index.html','http://saqr.local'),'http://saqr.local/api/documentation/docs/reference/status/index.html');
  assert.equal(handoffLink('https://docs.astral.sh/uv/','http://saqr.local'),'https://docs.astral.sh/uv/');
  for(const value of ['javascript:alert(1)','data:text/html,unsafe','file:///private/source'])assert.throws(()=>handoffLink(value,'http://saqr.local'),/unsupported/);
});

test('unavailable handoff assets fail before publishing and request only static files',async()=>{
  const prior=globalThis.fetch,calls=[];globalThis.fetch=async(url,options)=>{calls.push({url:String(url),options});return {ok:false};};
  try {
    await assert.rejects(mountProfessorHandoff({ownerDocument:{defaultView:{}}}),/could not be loaded/);
    assert.equal(calls.length,2);assert.ok(calls.every(({url,options})=>!url.includes('/api/')&&options.credentials==='omit'&&options.cache==='no-store'&&!options.method));
  } finally {globalThis.fetch=prior;}
});

test('incomplete or duplicate handoff sections cannot be treated as a complete source',()=>{
  const base={schema_version:'handoff-reader-v2',source_path:'docs/handoff/index.html',source_sha256:'a'.repeat(64),guide_sha256:'b'.repeat(64),introduction_html:'',resources_html:'',preface:'',sections:[{id:'install',label:'Install',heading:'1. INSTALL',text:'1. INSTALL\nExact source',blocks:[{type:'prose',text:'Exact source'}]}]};
  assert.equal(validateHandoff(base),base);
  for(const changed of [{...base,sections:[]},{...base,source_path:'private/source'},{...base,sections:[...base.sections,...base.sections]},{...base,sections:[{...base.sections[0],id:null}]},{...base,sections:[{...base.sections[0],text:'Missing source heading'}]}])assert.throws(()=>validateHandoff(changed),/incomplete/);
});


test('handoff stages render one original heading, reflowing prose and literal command text nodes',()=>{
  const owner={createElement:tag=>({tag,children:[],setAttribute(key,value){this[key]=value;},append(...nodes){this.children.push(...nodes);},set innerHTML(value){throw new Error('Source text became active markup');}})};
  const prose='Literal <script>unsafe()</script>\nsource line.\n\n',command='printf \"<value>\"\nsecond-command --literal\n';
  const section=handoffSection(owner,{id:'install',heading:'1. EXACT ORIGINAL HEADING',blocks:[{type:'prose',text:prose},{type:'command',text:command}]});
  assert.equal(section.children[0].tag,'h2');assert.equal(section.children[0].textContent,'1. EXACT ORIGINAL HEADING');
  const body=section.children[1];assert.equal(body.children[0].tag,'p');assert.equal(body.children[0].textContent,prose);
  assert.equal(body.children[1].tag,'pre');assert.equal(body.children[1].children[0].tag,'code');assert.equal(body.children[1].children[0].textContent,command);
  assert.equal(section.children.filter(item=>item.tag==='h2').length,1);
});

test('unsupported source markup is rejected before any handoff reader is published',async()=>{
  const prior=globalThis.fetch;
  const payload={schema_version:'handoff-reader-v2',source_path:'docs/handoff/index.html',source_sha256:'a'.repeat(64),guide_sha256:'b'.repeat(64),introduction_html:'<script>unsafe()</script>',resources_html:'',preface:'',sections:[{id:'install',label:'Install',heading:'1. INSTALL',text:'1. INSTALL\nExact source',blocks:[{type:'prose',text:'Exact source'}]}]};
  const host={ownerDocument:{defaultView:{location:{origin:'http://saqr.local'}},createElement:()=>({content:{querySelectorAll:()=>[{tagName:'SCRIPT',attributes:[]}]}})},attachShadow(){throw new Error('Incomplete source was published');}};
  globalThis.fetch=async()=>({ok:true,json:async()=>payload,text:async()=>''});
  try{await assert.rejects(mountProfessorHandoff(host),/unsupported document markup/);}finally{globalThis.fetch=prior;}
});
