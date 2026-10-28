import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';

const app=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
function harness(){
  const captions=[],pending={hidden:true,querySelectorAll:()=>[]},chat={scrollTop:0,scrollHeight:300,attributes:{},querySelectorAll:()=>captions,
    setAttribute(name,value){this.attributes[name]=value;},removeAttribute(name){delete this.attributes[name];}};
  const nodes={'research-pending':pending,'research-conversation-scroll':chat,'tab-content':{querySelectorAll:()=>[],querySelector:()=>null},'refresh-notice':{hidden:true,querySelector:()=>null}};
  const activity={redraws:0},api={getCase:async()=>({id:'case-one'}),getKnowledge:async()=>({candidates:[]})};
  const context=vm.createContext({document:{getElementById:id=>nodes[id]},window:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS:[],api,
    renderMessage:(_role,_values,body)=>`<div>You · sending: ${body}</div>`,formatReply:value=>value,researchPending:()=>'<p>Working</p>',activity});
  vm.runInContext(app+'\ncaptureView=()=>null;restoreView=()=>{};renderCase=()=>activity.redraws++;updateUrl=()=>{};refreshCases=async()=>{};setPendingHeading=()=>{};inlinePortfolioCase=()=>false;this.h={state,refreshAiSetup,showResearchPending,clearResearchPending,sourceIntent:()=>sourceReadIntent+=1};',context);
  context.h.state.current={id:'case-one'};context.h.state.tab='agent-research';
  return {...context.h,captions,pending,chat,nodes,api,activity};
}

for(const interaction of ['typing','source','role'])test(`setup refresh refuses to redraw newer ${interaction} work after the native read`,async()=>{
  const h=harness();let resolve;h.api.getCase=()=>new Promise(ok=>resolve=ok);const pending=h.refreshAiSetup();
  if(interaction==='typing')h.state.editEpoch++;else if(interaction==='source')h.sourceIntent();else h.state.tab='agent-qualification';
  resolve({id:'case-one',title:'Saved state'});assert.equal(await pending,false);assert.equal(h.activity.redraws,0);assert.equal(h.state.current.title,undefined);
});

test('setup refresh still applies current saved state without changing stored drafts or starting work',async()=>{
  const h=harness();assert.equal(await h.refreshAiSetup(),true);assert.equal(h.activity.redraws,1);assert.equal(h.state.current.id,'case-one');
});

test('optimistic Research sending immediately hides the prior usage and restores the same node on failure',()=>{
  const h=harness(),caption={hidden:false,isConnected:true,dataset:{researchAttempt:'saved-model-action'},textContent:'974 in · 32,768 out'};h.captions.push(caption);
  h.showResearchPending('Interpreting your research request','A fresh request');assert.equal(caption.hidden,true);assert.equal(h.pending.hidden,false);
  assert.match(h.pending.innerHTML,/You · sending: A fresh request/);assert.equal(h.chat.attributes['aria-busy'],'true');
  h.clearResearchPending();assert.equal(caption.hidden,false);assert.equal(caption.textContent,'974 in · 32,768 out');assert.equal(h.pending.hidden,true);assert.equal(h.chat.attributes['aria-busy'],undefined);
});

test('pending cleanup never changes a newly rendered attempt caption or a disconnected historical node',()=>{
  const h=harness(),old={hidden:false,isConnected:true},replacement={hidden:true,isConnected:true};h.captions.push(old);h.showResearchPending('Sending');
  old.isConnected=false;h.captions.splice(0,1,replacement);h.clearResearchPending();assert.equal(old.hidden,true);assert.equal(replacement.hidden,true);
});

test('repeated optimistic labels preserve original caption visibility and cleanup releases its identity',()=>{
  const h=harness(),visible={hidden:false,isConnected:true},alreadyHidden={hidden:true,isConnected:true};h.captions.push(visible,alreadyHidden);
  h.showResearchPending('Sending');h.showResearchPending('Still sending');h.clearResearchPending();assert.equal(visible.hidden,false);assert.equal(alreadyHidden.hidden,true);
  visible.hidden=true;h.showResearchPending('Next request');h.clearResearchPending();assert.equal(visible.hidden,true);
});

test('no mounted Research pending region leaves existing captions unchanged',()=>{
  const h=harness(),caption={hidden:false,isConnected:true};h.captions.push(caption);delete h.nodes['research-pending'];h.showResearchPending('Sending');assert.equal(caption.hidden,false);
});
