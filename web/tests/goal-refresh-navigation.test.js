import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import {AGENTS} from '../src/agents/workspace.js';

const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
function harness(fresh){
  const events=[],urls=[],snapshot={readingPosition:37};
  const context=vm.createContext({AGENTS,URLSearchParams,document:{getElementById:()=>null},window:{scrollTo(){}},localStorage:{getItem:()=>null},
    history:{state:{},replaceState(_state,_title,url){urls.push(url);}},events,snapshot,
    api:{getCase:async()=>fresh,getKnowledge:async()=>({candidates:[]})}});
  vm.runInContext(source+`\nshowPage=page=>{state.page=page;events.push(['mount',state.tab,inlineAgentCase()]);};
    renderCase=()=>events.push(['render',state.tab,inlineAgentCase()]);captureView=()=>snapshot;restoreView=view=>events.push(['restore',view]);
    refreshCases=async()=>events.push(['cases']);sharedSearchVisible=()=>false;this.h={state,refreshCurrent};`,context);
  Object.assign(context.h.state,{page:'case',current:{id:'same-case',goal_first:fresh.goal_first},tab:'desk'});
  return {...context.h,context,events,urls,snapshot};
}

test('a saved goal refreshed from the desk compatibility route stays in the same Brief canvas',async()=>{
  const h=harness({id:'same-case',goal_first:{draft_version:10}});
  await h.refreshCurrent();
  assert.equal(h.state.tab,'agent-brief');assert.equal(h.state.current.id,'same-case');
  assert.deepEqual(JSON.parse(JSON.stringify(h.events.slice(0,2))),[['mount','agent-brief',true],['render','agent-brief',true]]);
  assert.equal(h.events.find(event=>event[0]==='restore')[1],h.snapshot);
  assert.equal(new URLSearchParams(h.urls[0]).get('case'),'same-case');assert.equal(new URLSearchParams(h.urls[0]).get('view'),'agent-brief');
});

test('refresh preserves the selected specialist, legacy desk and portfolio context',async()=>{
  for(const {stage} of AGENTS){
    const h=harness({id:'same-case',goal_first:{draft_version:10}});h.state.tab='agent-'+stage;
    await h.refreshCurrent();assert.equal(h.state.tab,'agent-'+stage);assert.equal(h.events.some(event=>event[0]==='mount'),false);
  }
  const legacy=harness({id:'same-case'});await legacy.refreshCurrent();assert.equal(legacy.state.tab,'desk');assert.equal(legacy.events.some(event=>event[0]==='mount'),false);
  const portfolio=harness({id:'same-case',goal_first:{draft_version:10}});
  portfolio.state.portfolioContext={page:'cases'};portfolio.state.portfolioExpanded={id:'row'};
  await portfolio.refreshCurrent();assert.equal(portfolio.state.tab,'desk');assert.equal(portfolio.events.some(event=>event[0]==='mount'),false);
  assert.equal(portfolio.state.portfolioExpanded.caseData.id,'same-case');
});

test('a late refresh cannot normalize or replace another selected case',async()=>{
  const h=harness({id:'same-case',goal_first:{draft_version:10}});let complete;
  h.context.api.getCase=()=>new Promise(resolve=>complete=resolve);
  const pending=h.refreshCurrent();h.state.current={id:'another-case',goal_first:{draft_version:2}};h.state.tab='agent-qualification';
  complete({id:'same-case',goal_first:{draft_version:10}});await pending;
  assert.equal(h.state.current.id,'another-case');assert.equal(h.state.tab,'agent-qualification');assert.deepEqual(h.events,[]);assert.deepEqual(h.urls,[]);
});
