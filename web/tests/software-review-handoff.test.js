import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {handoffSection,handoffTopic,journeySection,journeyTopic,normalizeHandoffHash,projectDocumentHash,projectDocumentSelection} from '../src/ai-project/project-document-navigation.js';
import {loadTileOrder} from '../src/ai-project/tile-order.js';
const read=path=>readFileSync(new URL(path,import.meta.url),'utf8'),tick=()=>new Promise(resolve=>setImmediate(resolve));
const deferred=()=>{let resolve;const promise=new Promise(a=>{resolve=a;});return {promise,resolve};};

test('all former handoff destinations map to the matching review, guide or checklist topic',()=>{
 const destinations={status:'overview',actions:'remaining',guide:'handoff',install:'handoff',demonstrate:'handoff-demonstrate','ai-setup':'handoff-ai-setup',evidence:'handoff-evidence','developer-checks':'handoff-developer-checks',checklist:'handoff-checklist'};
 for(const [section,topic]of Object.entries(destinations)){
  const old='#view=projects&project=professor-handoff&section='+section,canonical='#view=projects&project=software-review&topic='+topic;
  assert.equal(handoffTopic(section),topic);assert.equal(normalizeHandoffHash(old),canonical);assert.equal(projectDocumentHash('professor-handoff',section),canonical);
  assert.equal(projectDocumentSelection('software-review',new URLSearchParams(old.slice(1))),topic);
 }
 assert.equal(normalizeHandoffHash('#view=projects&project=professor-handoff'),'#view=projects&project=software-review&topic=handoff');
 assert.equal(handoffSection('handoff'),'install');assert.equal(handoffSection('handoff-checklist'),'checklist');
 assert.equal(normalizeHandoffHash('#view=projects&project=professor-handoff&section=unknown'),'#view=projects&project=software-review&topic=handoff-unknown');assert.equal(handoffSection('handoff-unknown'),null);
 for(const hash of ['#view=projects&project=software-review&topic=journey-evidence','#view=projects&project=anlp-final-report&section=report'])assert.equal(normalizeHandoffHash(hash),hash);
});

test('retiring both old document tabs preserves all remaining saved relative choices',()=>{
 const defaults=['implementation','agents','course-map','software-review','nlp-proposal','anlp-final-report','assignment-2','assignment-3'],assignments=defaults.slice(4);
 const saved=['implementation','agents','software-review','refactor-journey','professor-handoff','course-map','assignment-3','assignment-2','anlp-final-report','nlp-proposal'];
 assert.deepEqual(loadTileOrder(defaults,{getItem:()=>JSON.stringify(saved),setItem(){throw Error('Unexpected settings write');}},assignments),saved.filter(id=>!['refactor-journey','professor-handoff'].includes(id)));
});

function harness({load,topic='overview'}={}){
 const events=[],calls=[],targets=Object.fromEntries(['journey','handoff'].map(id=>[id,{replaceChildren(...nodes){this.nodes=nodes;},shadowRoot:{querySelector:()=>({id:id+'-article'})}}]));
 const root={querySelector:selector=>targets[/data-review-(journey|handoff)/.exec(selector)?.[1]],replaceChildren(){}};
 const owner={defaultView:{AbortController,addEventListener(){},removeEventListener(){},requestAnimationFrame(){}},createElement:tag=>({tag,setAttribute(){},addEventListener(type,fn){this[type]=fn;}}),getElementById(){},addEventListener(){},removeEventListener(){}};
 let hooks;
 const initializeReview=(_root,_host,options)=>{hooks=options;options.onSelect(options.initialTopic);return {select:value=>options.onSelect(value),closeSearch(){},focus(){}};};
 const child=id=>({select:value=>events.push([id,'select',value]),setActive:value=>events.push([id,'active',value]),focus:()=>events.push([id,'focus']),destroy:()=>events.push([id,'destroy'])});
 const mount=id=>async(_host,options)=>{calls.push({id,...options});return load?load(id,options,child):child(id);};
 const source=read('../src/software-review/view.js').replace(/^import .*;\n/gm,'').replace('export async function','async function').replaceAll('import.meta.url',JSON.stringify(new URL('../src/software-review/view.js',import.meta.url).href));
 const context=vm.createContext({URL,Promise,initializeReview,journeySection,journeyTopic,handoffSection,handoffTopic,mountRefactorJourney:mount('journey'),mountProfessorHandoff:mount('handoff'),fetch:async()=>({ok:true,text:async()=>''}),ResizeObserver:class{observe(){}disconnect(){}},MutationObserver:class{observe(){}disconnect(){}}});
 vm.runInContext(source+'\nthis.mount=mountSoftwareReview;',context);
 return{events,calls,targets,get hooks(){return hooks;},open:()=>context.mount({ownerDocument:owner,attachShadow:()=>root},{topic,onNavigate:value=>events.push(['navigate',value])})};
}

test('handoff and journey load independently once, retain selection and deactivate on leaving',async()=>{
 const app=harness(),reader=await app.open();reader.setActive(true);await tick();assert.equal(app.calls.length,0);
 reader.select('handoff');await tick();assert.equal(app.calls[0].id,'handoff');assert.equal(app.calls[0].embedded,true);assert.equal(app.calls[0].section,'install');
 reader.select('handoff-checklist');assert.deepEqual(app.events.at(-2),['handoff','select','checklist']);
 assert.equal(app.hooks.articleNode('handoff').id,'handoff-article');
 reader.select('journey');await tick();assert.equal(app.calls[1].id,'journey');assert.ok(app.events.some(e=>e[0]==='handoff'&&e[1]==='active'&&e[2]===false));
 reader.select('handoff-demonstrate');assert.equal(app.calls.length,2);assert.deepEqual(app.events.at(-1),['handoff','active',true]);
 app.calls[0].onNavigate('checklist');assert.deepEqual(app.events.at(-1),['navigate','handoff-checklist']);
 reader.setActive(false);const count=app.events.length;app.calls[0].onNavigate('install');assert.equal(app.events.length,count);
 reader.destroy();assert.equal(app.calls.every(c=>c.signal.aborted),true);assert.equal(app.events.filter(e=>e[1]==='destroy').length,2);
});

test('a late handoff cannot replace a newer journey and pending guide selection stays exact',async()=>{
 const pending=deferred(),app=harness({topic:'handoff',load:(id,_options,child)=>id==='handoff'?pending.promise:child(id)}),reader=await app.open();reader.setActive(true);await tick();reader.select('handoff-developer-checks');reader.select('journey');await tick();assert.equal(app.calls[0].signal.aborted,true);
 pending.resolve({destroy:()=>app.events.push(['late-handoff','destroy'])});await tick();assert.deepEqual(app.events.at(-1),['late-handoff','destroy']);assert.equal(app.calls[1].id,'journey');reader.destroy();
});

test('handoff failure has an explicit retry and parent teardown aborts a pending guide',async()=>{
 let count=0;const app=harness({topic:'handoff',load:async(id,_options,child)=>{count++;if(count===1)throw Error('Saved guide unavailable');return child(id);}}),reader=await app.open();await tick();assert.equal(count,1);assert.equal(app.targets.handoff.nodes[0].textContent,'Saved guide unavailable');app.targets.handoff.nodes[1].click();await tick();assert.equal(count,2);reader.destroy();
 const pending=deferred(),other=harness({topic:'handoff',load:()=>pending.promise}),opening=await other.open();await tick();opening.destroy();assert.equal(other.calls[0].signal.aborted,true);pending.resolve({destroy:()=>other.events.push(['late','destroy'])});await tick();assert.deepEqual(other.events,[['late','destroy']]);
});
