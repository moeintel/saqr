import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {journeySection,journeyTopic,handoffSection,handoffTopic,normalizeJourneyHash,projectDocumentSelection} from '../src/ai-project/project-document-navigation.js';
import {loadTileOrder,tileOrderKey} from '../src/ai-project/tile-order.js';
const read=name=>readFileSync(new URL(name,import.meta.url),'utf8');
const tick=()=>new Promise(resolve=>setImmediate(resolve));
const deferred=()=>{let resolve;const promise=new Promise(a=>{resolve=a;});return {promise,resolve};};

test('old journey and register links map exactly to Software Review; unknown sections stay unknown',()=>{
 for(const section of ['journey','ledgers','evidence','gaps']){
  const topic=journeyTopic(section),old='#view=projects&project=refactor-journey&section='+section;
  assert.equal(journeySection(topic),section);
  assert.equal(normalizeJourneyHash(old),'#view=projects&project=software-review&topic='+topic);
  assert.equal(projectDocumentSelection('software-review',new URLSearchParams(old.slice(1))),topic);
 }
 assert.equal(normalizeJourneyHash('#view=projects&project=refactor-journey'),'#view=projects&project=software-review&topic=journey');
 assert.equal(journeySection('journey-unknown'),null);
 assert.equal(normalizeJourneyHash('#view=projects&project=refactor-journey&section=unknown'),'#view=projects&project=software-review&topic=journey-unknown');
 for(const hash of ['#view=projects&project=software-review&topic=d20-source','#view=projects&project=professor-handoff&section=install'])assert.equal(normalizeJourneyHash(hash),hash);
});

test('retiring the journey tab preserves the saved order of every remaining tab and assignment',()=>{
 const defaults=['implementation','agents','course-map','software-review','professor-handoff','nlp-proposal','anlp-final-report','assignment-2','assignment-3'];
 const saved=['implementation','agents','software-review','refactor-journey','professor-handoff','course-map','assignment-3','assignment-2','anlp-final-report','nlp-proposal'];
 const storage={getItem:key=>key===tileOrderKey?JSON.stringify(saved):null,setItem(){throw Error('Unexpected preference write');}};
 assert.deepEqual(loadTileOrder(defaults,storage,defaults.slice(5)),saved.filter(id=>id!=='refactor-journey'));
});

test('journey is immediately before Overview with no duplicate top-level panel',()=>{
 const html=read('../src/software-review/report.html');
 assert.match(html,/data-topic="purpose">Purpose &amp; evidence<\/a><a class="topic" href="#journey" data-topic="journey">Refactor Journey<\/a><a class="topic" href="#overview"/);
 assert.equal((html.match(/data-page="journey"/g)||[]).length,1);
 assert.doesNotMatch(read('../src/ai-project/project-workspace.js'),/id="sourcing-(?:tab|panel)-refactor-journey"/);
});

function child(events){return {select:value=>events.push(['select',value]),setActive:value=>events.push(['active',value]),focus:()=>events.push(['focus']),destroy:()=>events.push(['destroy'])};}
function harness({load,topic='overview'}={}){
 const events=[],calls=[],target={replaceChildren(...nodes){this.nodes=nodes;},shadowRoot:{querySelector:()=>({id:'actual-journey-article'})}};
 const root={querySelector:selector=>selector==='[data-review-journey]'?target:null,replaceChildren(){}};
 const owner={defaultView:{AbortController,addEventListener(){},removeEventListener(){},requestAnimationFrame(){}},createElement:tag=>({tag,setAttribute(){},addEventListener(type,fn){this[type]=fn;}}),getElementById(){},addEventListener(){},removeEventListener(){}};
 let hooks;
 const initializeReview=(_root,_host,options)=>{hooks=options;options.onSelect(options.initialTopic);return {select:value=>options.onSelect(value),closeSearch(){},focus(){}};};
 const source=read('../src/software-review/view.js').replace(/^import .*;\n/gm,'').replace('export async function','async function').replaceAll('import.meta.url',JSON.stringify(new URL('../src/software-review/view.js',import.meta.url).href));
 const context=vm.createContext({URL,initializeReview,journeySection,journeyTopic,handoffSection,handoffTopic,mountProfessorHandoff:()=>{throw Error('Unexpected handoff mount');},mountRefactorJourney:async(_host,options)=>{calls.push(options);return load?load(options,events):child(events);},fetch:async()=>({ok:true,text:async()=>''}),ResizeObserver:class{observe(){}disconnect(){}},MutationObserver:class{observe(){}disconnect(){}},Promise});
 vm.runInContext(source+'\nthis.mount=mountSoftwareReview;',context);
 return {events,calls,target,get hooks(){return hooks;},open:()=>context.mount({ownerDocument:owner,attachShadow:()=>root},{topic,onNavigate:value=>events.push(['navigate',value])})};
}

test('timeline loads lazily once, follows pending selection and survives topic reentry',async()=>{
 const pending=deferred(),app=harness({load:()=>pending.promise}),reader=await app.open();reader.setActive(true);await tick();assert.equal(app.calls.length,0);
 reader.select('journey');await tick();reader.select('journey-ledgers');assert.equal(app.calls.length,1);
 pending.resolve(child(app.events));await tick();assert.ok(app.events.some(row=>row[0]==='select'&&row[1]==='ledgers'));
 const signal=app.calls[0].signal;reader.select('overview');assert.equal(signal.aborted,false);
 reader.select('journey-evidence');assert.equal(app.calls.length,1);assert.deepEqual(app.events.at(-2),['select','evidence']);
 assert.equal(app.hooks.articleNode('journey').id,'actual-journey-article');assert.equal(app.hooks.articleNode('overview'),null);
 app.calls[0].onNavigate('gaps');assert.deepEqual(app.events.at(-1),['navigate','journey-gaps']);
 reader.setActive(false);assert.deepEqual(app.events.at(-1),['active',false]);reader.destroy();assert.equal(signal.aborted,true);assert.deepEqual(app.events.at(-1),['destroy']);
});

test('leaving or destroying a pending timeline destroys a late reader without publishing',async()=>{
 for(const action of ['leave','destroy']){
  const pending=deferred(),app=harness({load:()=>pending.promise,topic:'journey'}),reader=await app.open();await tick();
  action==='leave'?reader.select('overview'):reader.destroy();assert.equal(app.calls[0].signal.aborted,true);
  pending.resolve(child(app.events));await tick();assert.deepEqual(app.events,[['destroy']]);
 }
});

test('a failed timeline offers explicit retry without an automatic repeat',async()=>{
 let count=0;const app=harness({topic:'journey',load:async(_options,events)=>{count++;if(count===1)throw Error('Saved timeline unavailable');return child(events);}}),reader=await app.open();
 await tick();assert.equal(count,1);assert.equal(app.target.nodes[0].textContent,'Saved timeline unavailable');
 app.target.nodes[1].click();await tick();assert.equal(count,2);reader.destroy();
});
