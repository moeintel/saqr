import {ROLE_ROSTER,ownerOf,capabilityOf,roleLabel} from '../src/agents/roles.js';
import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import {AGENTS,renderAgentPanel} from '../src/agents/workspace.js';
import {renderSourcingDesk,sourcingDeskHeading} from '../src/cases/desk.js';
import {workspaceHeading} from '../src/components/workspace-shell.js';
import {markMessageArrivals} from '../src/agents/conversation.js';

const source=readFileSync(new URL('../src/app.js',import.meta.url),'utf8').replace(/^import[\s\S]*?;\n/gm,'').replace(/^boot\(\)\.catch[\s\S]*$/m,'');
function harness(nodes={},extra={}) {
  const ctx=vm.createContext({ROLE_ROSTER,ownerOf,capabilityOf,roleLabel,document:{activeElement:null,getElementById:id=>nodes[id]},window:{},history:{state:{}},localStorage:{getItem:()=>null},AGENTS,workspaceHeading,sourcingDeskHeading,captureAgentNetwork:()=>({view:'roster',starts:[]}),syncAgentNetwork:()=>{},layoutAgentOrbit:()=>{},focusAgentNetwork:()=>{},performance:{now:()=>0},requestAnimationFrame:()=>1,cancelAnimationFrame:()=>{},...extra});
  vm.runInContext(source+'\nthis.h={state,updateWorkspaceHeader,sharedSearchVisible,renderSharedSearch,collapseAgentWorkspace,activateAgentWorkspace,openAgentConversations,focusAgentWorkspace,toggleAgentStart,foldAgentWorkspace,showAgentRoster,syncAgentCanvas,filterAgentConversations,toggleAgentPicker,mountAgentCase,contentClick,showBadgePopout,renderBadgeDetails};',ctx);
  return ctx;
}

test('each agent opens beneath the retained overview with a section heading and no duplicate toolbar',()=>{
  for(const {stage} of AGENTS){
    const html=renderSourcingDesk([],{agent:stage});
    assert.match(html,/class="agent-orbit-viewport" data-agent-layout="persistent" data-agent-view="roster"/);
    assert.ok(html.indexOf('class="agent-orbit-viewport"')<html.indexOf('id="command-agent-panel"'));
    assert.match(html,/id="agent-transition-announcement"[\s\S]*?<\/span><\/section>\s*<\/div>\s*<section id="command-agent-panel"/);
    assert.ok(html.indexOf('id="command-agent-panel"')<html.indexOf('class="command-dashboard"'));
    assert.equal((html.match(/class="badge-launch"[^>]*aria-expanded="true"[^>]*aria-label="Close /g)||[]).length,1);
    for(const [caseOpen,entry,expected] of [[false,'lobby','lobby'],[false,'new','new'],[true,'lobby','case']]){
      const panel=renderAgentPanel([],stage,{},caseOpen,entry);
      assert.match(panel,new RegExp(`data-entry="${expected}"`));
      assert.match(panel,/<header class="command-workspace-heading"><h2 class="command-section-title">Specialist workspace<\/h2><\/header><div class="command-workspace-body">/);
      assert.doesNotMatch(panel,/<dialog|aria-modal|role="dialog"/);
      assert.doesNotMatch(panel,/command-agent-panel-head|Return to Command|Close workspace|← Your work/);
      assert.match(panel,new RegExp(`data-agent-existing="${stage}"`));
      if(!caseOpen){assert.equal((panel.match(/id="agent-direct-form"/g)||[]).length,1);assert.match(panel,/aria-controls="agent-start-message"/);assert.doesNotMatch(panel,/Close new conversation/);}
    }
  }
});

test('inline lobby and saved conversations retain the Command header and shared search',()=>{
  let heading;
  const ctx=harness({}, {syncWorkspaceHeader:(_doc,value)=>heading=value});
  for(const {stage} of AGENTS){
    for(const page of ['desk','case']){
      Object.assign(ctx.h.state,{page,deskMode:'recorded',deskAgent:stage,tab:`agent-${stage}`,current:{id:'case',title:'Saved case'}});
      ctx.h.updateWorkspaceHeader();
      assert.equal(heading.title,sourcingDeskHeading([]).title);
      assert.equal(ctx.h.sharedSearchVisible(),true);
    }
  }
  Object.assign(ctx.h.state,{page:'case',tab:'requirements'});
  ctx.h.updateWorkspaceHeader();
  assert.equal(heading.title,'Saved case');
  assert.equal(ctx.h.sharedSearchVisible(),false);
});

test('search updates the mounted Command host while a saved agent conversation is open',()=>{
  const results={innerHTML:'',setAttribute(){}},workspace={},home={dataset:{}};
  const root={querySelector:s=>s==='[data-search-results]'?results:workspace,closest:s=>{assert.equal(s,'.command-home');return home;}};
  const ctx=harness({'desk-workspace':{querySelector:()=>root}}, {renderSearchResults:()=>'<p>Matching case</p>'});
  vm.runInContext("savedSearch={active:()=>true,state:{status:'ready'}};updateUrl=()=>{};",ctx);
  Object.assign(ctx.h.state,{page:'case',tab:'agent-brief',deskMode:'recorded'});
  ctx.h.renderSharedSearch();
  assert.equal(results.innerHTML,'<p>Matching case</p>');
  assert.equal(home.dataset.searchActive,'true');
  assert.equal(workspace.hidden,false);
});

test('collapse respects navigation guards, preserves an unsent start draft and focuses the full board heading',async()=>{
  let focused,rendered=0;
  const field={name:'description',value:'Unsent purchasing request',form:{id:'agent-direct-form'}};
  const scope={querySelectorAll:()=>[field],querySelector:()=>null};
  const form={dataset:{agent:'research'}};
  const desk={querySelector:s=>s==='#agent-direct-form'?form:s==='#command-agent-panel'?scope:s==='.command-specialists'?{scrollIntoView(){}}:null};
  const ctx=harness({'desk-workspace':desk,'agent-roster-heading':{focus:()=>focused='heading'}},{rendered:()=>rendered++});
  vm.runInContext("let allowed=false;canNavigate=()=>allowed;showPage=page=>state.page=page;renderDeskAgent=()=>rendered();updateUrl=()=>{};this.allow=()=>allowed=true;",ctx);
  Object.assign(ctx.h.state,{page:'desk',deskAgent:'research',agentEntry:'new'});
  await ctx.h.collapseAgentWorkspace();
  assert.equal(ctx.h.state.deskAgent,'research');assert.equal(rendered,0);
  ctx.allow();await ctx.h.collapseAgentWorkspace();
  assert.equal(ctx.h.state.deskAgent,'all');assert.equal(ctx.h.state.page,'desk');assert.equal(rendered,1);
  assert.equal(ctx.h.state.agentStartDrafts.research.fields[0].value,field.value);
  assert.equal(focused,'heading');
});

test('the current specialist badge and navigation preserve the open form, scroll position and saved-case view',()=>{
  let calls=0;
  const ctx=harness({}, {called:()=>calls++});
  vm.runInContext("canNavigate=()=>{called();return true;};renderDeskAgent=()=>called();openCase=()=>{called();return Promise.resolve();};focusAgentWorkspace=()=>called();",ctx);
  for(const page of ['desk','case']){
    Object.assign(ctx.h.state,{page,deskAgent:'brief',tab:'agent-brief',agentEntry:'new',current:{id:'case'},dirty:true});
    const epoch=ctx.h.state.openEpoch;
    ctx.h.activateAgentWorkspace('brief','switcher');
    ctx.h.activateAgentWorkspace('brief','badge');
    assert.equal(calls,0);assert.equal(ctx.h.state.agentEntry,'new');assert.equal(ctx.h.state.current.id,'case');assert.equal(ctx.h.state.dirty,true);assert.equal(ctx.h.state.openEpoch,epoch);
  }
});

test('the simplified start form restores its unsent request for each specialist',()=>{
  for(const {stage} of AGENTS){
    const field={name:'description',value:`Unsent ${stage} request`,form:{id:'agent-direct-form'}};
    const original=field.value,scope={querySelectorAll:()=>[field],querySelector:()=>null};
    const transcript={querySelectorAll:()=>[]};
    const form={dataset:{agent:stage},hasAttribute:name=>name==='data-specialist-entry'&&stage!=='research',
      closest:()=>({querySelector:()=>transcript})};
    const desk={querySelector:selector=>selector==='#command-agent-panel'?scope:
      selector==='#agent-direct-form'?form:selector==='#agent-direct-form [name="description"]'?field:null};
    const ctx=harness({'desk-workspace':desk,'agent-direct-form':form},{CSS:{escape:value=>value},markMessageArrivals});
    ctx.h.state.deskAgent=stage;
    vm.runInContext('saveAgentStartDraft();',ctx);
    field.value='';
    vm.runInContext('restoreAgentStartDraft();',ctx);
    assert.equal(field.value,original);
    assert.equal(ctx.h.state.agentStartDrafts[stage].fields.length,1);
  }
});

test('selected attachment survives a specialist panel replacement without reading or copying the file',()=>{
  const file={name:'scope.txt'},original={files:[file],closest:()=>({querySelector:()=>null})};
  const field={name:'description',value:'Preserve this request',form:{id:'agent-direct-form'}};
  const scope={querySelectorAll:()=>[field],querySelector:()=>original};
  const form={dataset:{agent:'research'},hasAttribute:()=>false};
  let restored=null;const fresh={replaceWith:node=>{restored=node;}};
  const desk={querySelector:selector=>selector==='#command-agent-panel'?scope:
    selector==='#agent-direct-form'?form:selector==='#agent-direct-form input[type=file]'?fresh:
    selector==='#agent-direct-form [name="description"]'?field:null};
  const ctx=harness({'desk-workspace':desk,'agent-direct-form':form},{CSS:{escape:value=>value}});ctx.h.state.deskAgent='research';
  vm.runInContext('saveAgentStartDraft();restoreAgentStartDraft();',ctx);
  assert.equal(restored,original);assert.equal(restored.files[0],file);
});

test('existing-case selection replaces Brief entry through its guarded stable view route',async()=>{
 const calls=[],ctx=harness({}, {calls});
 vm.runInContext("openAgentConversations=async(stage,options)=>calls.push([stage,options]);",ctx);
 Object.assign(ctx.h.state,{page:'desk',deskAgent:'brief',agentEntry:'new'});
 await ctx.h.toggleAgentPicker('research');assert.equal(calls.length,0);
 await ctx.h.toggleAgentPicker('brief');assert.deepEqual(JSON.parse(JSON.stringify(calls)),[['brief',{entry:'cases'}]]);
});

test('opening a case moves its existing node below the shared hero without creating another host',()=>{
  const node={existing:true},mounted=[];
  const ctx=harness({'agent-open-case-slot':{append:child=>mounted.push(child)},'case-workspace':node,'command-agent-content':{append:()=>{throw Error('Must mount below the hero');}}});
  Object.assign(ctx.h.state,{page:'case',tab:'agent-brief'});
  ctx.h.mountAgentCase();assert.deepEqual(mounted,[node]);
});

test('saved-output clicks inspect only an output belonging to the current case and specialist',async()=>{
  const opened=[];
  const ctx=harness({}, {opened,renderSavedJob:(_record,id)=>`Saved ${id}`});
  vm.runInContext('openSource=html=>opened.push(html);',ctx);
  Object.assign(ctx.h.state,{page:'case',tab:'agent-brief',current:{id:'case',agent_jobs:[{id:'owned',agent:'brief'},{id:'other-role',agent:'comparison'}]}});
  for(const id of ['owned','other-role','missing'])await ctx.h.contentClick({target:{closest:()=>({dataset:{agentJob:id}})}});
  assert.deepEqual(opened,['Saved owned']);assert.equal(ctx.h.state.current.id,'case');
});

test('full-roster badges open a journal while condensed badges switch within the saved case',async()=>{
  const actions=[];
  const ctx=harness({}, {actions});
  vm.runInContext("collapseAgentWorkspace=()=>actions.push('collapse');openAgentConversations=(stage,options)=>actions.push({stage,reveal:options.reveal});openCase=(id,tab)=>{actions.push({id,tab});return Promise.resolve();};",ctx);
  ctx.h.state.deskAgent='all';
  ctx.h.activateAgentWorkspace('brief','badge');
  Object.assign(ctx.h.state,{page:'case',deskAgent:'brief',tab:'agent-brief',current:{id:'saved-case'}});
  ctx.h.activateAgentWorkspace('brief','badge');
  await ctx.h.activateAgentWorkspace('research','badge');
  assert.equal(actions.length,2);assert.equal(actions[0].stage,'brief');assert.equal(actions[0].reveal,true);
  assert.equal(actions[1].id,'saved-case');assert.equal(actions[1].tab,'agent-research');
});

test('the saved-conversation switcher keeps the current role and opens another role in the same case',async()=>{
  const calls=[];
  const ctx=harness({}, {calls});
  vm.runInContext("openCase=(...args)=>{calls.push(args);return Promise.resolve();};",ctx);
  Object.assign(ctx.h.state,{page:'case',tab:'agent-brief',deskAgent:'brief',current:{id:'saved-case'},dirty:true});
  const button={dataset:{view:'agent-brief'},closest:selector=>selector==='.agent-workspace-nav'?{}:null};
  const event={target:{closest:()=>button}};
  await ctx.h.contentClick(event);
  assert.equal(calls.length,0);assert.equal(ctx.h.state.dirty,true);assert.equal(ctx.h.state.current.id,'saved-case');
  button.dataset.view='agent-research';await ctx.h.contentClick(event);
  assert.equal(calls.length,1);assert.equal(calls[0][0],'saved-case');assert.equal(calls[0][1],'agent-research');
});

test('workspace reveal scrolls once when needed, respects reduced motion and keeps visible tab changes still',()=>{
  const moves=[],focuses=[];let top=250;
  const panel={getBoundingClientRect:()=>({top,bottom:top+680}),scrollIntoView:options=>moves.push(options)};
  const ctx=harness({'command-agent-panel':panel,'workspace-header':{getBoundingClientRect:()=>({bottom:117})},'agent-start-heading':{focus:options=>focuses.push(options)}},{window:{innerHeight:1100}});
  ctx.h.focusAgentWorkspace();assert.equal(moves.length,0);
  top=850;ctx.h.focusAgentWorkspace();assert.equal(moves.length,1);assert.equal(moves[0].behavior,'smooth');
  top=250;ctx.h.state.reducedMotion=true;ctx.h.focusAgentWorkspace({reveal:true});
  assert.equal(moves.length,2);assert.equal(moves[1].behavior,'auto');assert.ok(focuses.every(o=>o.preventScroll));
  Object.assign(ctx.h.state,{page:'case',tab:'agent-brief'});top=500;ctx.h.focusAgentWorkspace();
  assert.equal(moves.length,3,'a saved conversation reveals its composer when the canvas is below the viewport');
});

test('opening a workspace reveals buyer actions, all agent controls and the workspace together',()=>{
 const moves=[],canvas={getBoundingClientRect:()=>({top:800,bottom:1500}),scrollIntoView:options=>moves.push(options)};
 const panel={closest:selector=>{assert.equal(selector,'.command-entry');return canvas;},scrollIntoView:()=>{throw Error('Do not scroll past buyer actions or agent controls');}};
 const ctx=harness({'command-agent-panel':panel,'workspace-header':{getBoundingClientRect:()=>({bottom:117})}},{window:{innerHeight:1100}});
 ctx.h.focusAgentWorkspace({reveal:true});
 assert.equal(moves.length,1);assert.equal(moves[0].block,'start');
});

test('condensed badge switching saves the current start draft and respects the navigation guard',async()=>{
 const calls=[],ctx=harness({}, {calls});
 vm.runInContext("let allowed=false;canNavigate=()=>allowed;saveAgentStartDraft=()=>{state.agentStartDrafts[state.deskAgent]={fields:[{value:'Unsent brief'}]};};renderDeskAgent=()=>calls.push('render');updateUrl=()=>calls.push('url');focusAgentWorkspace=()=>calls.push('focus');this.allow=()=>allowed=true;",ctx);
 Object.assign(ctx.h.state,{page:'desk',deskAgent:'brief',agentEntry:'new'});
 await ctx.h.activateAgentWorkspace('research','badge');
 assert.equal(ctx.h.state.deskAgent,'brief');assert.equal(ctx.h.state.agentEntry,'new');assert.equal(calls.length,0);
 ctx.allow();await ctx.h.activateAgentWorkspace('research','badge');
 assert.equal(ctx.h.state.deskAgent,'research');assert.equal(ctx.h.state.agentEntry,'lobby');assert.equal(ctx.h.state.agentStartDrafts.brief.fields[0].value,'Unsent brief');
 assert.deepEqual(calls,['render','url','focus']);
});

test('live badges travel through the original board before the incoming workspace opens',async()=>{
 const steps=[],draft={value:'Keep this draft'};
 const animate=name=>(frames,options)=>{steps.push({name,view:frame.dataset.agentView,phase:frame.dataset.agentTransfer,frames,options});return{finished:Promise.resolve().then(()=>steps.push({finished:name})),cancel:()=>steps.push({cancel:name})};};
 const path=(name,glow=false)=>({classList:{contains:()=>glow},getTotalLength:()=>240,animate:animate(name)});
 const oldPaths=[path('old-light'),path('old-glow',true)],newPaths=[path('new-light'),path('new-glow',true)];
 const label={textContent:''},announcement={textContent:''},ring={animate:animate('ring')};
 const feedback={hidden:true,style:{setProperty(){},removeProperty(){}},querySelector:s=>s==='.hub-transition-label'?label:ring,animate:animate('feedback')};
 const layer={style:{left:'',top:''},animate:animate('layer')},board={querySelector:selector=>selector==='.orbit-layer'?layer:selector==='.hub-transition-ring'?ring:selector.includes('data-role=\"1\"')?{querySelectorAll:()=>[oldPaths[0]],querySelector:()=>({animate:animate('old-port')})}:selector.includes('data-role=\"2\"')?{querySelectorAll:()=>[newPaths[0]],querySelector:()=>({animate:animate('new-port')})}:null,getBoundingClientRect:()=>({left:100,top:100})};
 const nodes=Array.from({length:4},(_,i)=>({parentElement:{},animate:animate(`badge-${i}`),getBoundingClientRect:()=>frame.dataset.agentView==='roster'?{left:100+i*200,top:200,width:220,height:150}:{left:200+i*150,top:100,width:140,height:104}}));
 const frame={dataset:{agentView:'workspace'},style:{overflow:'visible'},inert:false,querySelector:s=>s==='.agent-orbit'?board:feedback,querySelectorAll:()=>nodes,getBoundingClientRect:()=>({height:frame.dataset.agentView==='workspace'?900:460,left:0,top:100}),animate:animate('frame')};
 const outlines=['border-left','border-right'].map(name=>({animate:animate(name)}));
 const panel={animate:animate('panel'),draft,querySelectorAll:()=>outlines},desk={querySelector:()=>frame,querySelectorAll:()=>[]};
 const ctx=harness({'desk-workspace':desk,'command-agent-panel':panel,'agent-transition-announcement':announcement},{layoutAgentOrbit:()=>steps.push({layout:frame.dataset.agentView}),getComputedStyle:()=>({zoom:'1',paddingTop:'0',paddingBottom:'0',borderTopWidth:'1',borderBottomWidth:'1'})});
 Object.assign(ctx.h.state,{deskAgent:'brief',deskMode:'recorded'});
 const transition=await ctx.h.foldAgentWorkspace({target:'research'});
 assert.equal(frame.dataset.agentView,'roster');assert.equal(frame.dataset.agentMotion,'returning');assert.equal(frame.inert,true);assert.equal(panel.draft,draft);
 assert.equal(frame.ariaBusy,'true');assert.equal(feedback.hidden,false);assert.equal(label.textContent,'Let’s find you a supplier.');assert.equal(announcement.textContent,label.textContent);
 const outward=steps.filter(item=>item.name?.startsWith('badge-'));
 assert.ok(steps.findIndex(item=>item.layout==='roster')<steps.indexOf(outward[0]),'destination layout is sized before card travel is measured');
 assert.equal(outward.length,4);assert.equal(Math.max(...outward.map(item=>item.options.duration+item.options.delay)),900);
 assert.deepEqual(outward.map(item=>item.options.delay),[180,0,60,120]);
 assert.ok(outward.every(item=>item.frames.length===6&&item.frames[2].transform.includes('px,-8px)')&&item.frames[3].transform==='translate(0,-8px) scale(1,1)'),'returning tiles clear the rail before gliding into their roster slots');
 assert.equal(steps.find(item=>item.name==='panel').options.duration,360);
 const leaving=steps.find(item=>item.name==='old-light'),entering=steps.find(item=>item.name==='new-light');
 assert.equal(leaving.frames[0].strokeDashoffset,0);assert.equal(leaving.frames.at(-1).strokeDashoffset,240);
 assert.equal(entering.frames[0].strokeDashoffset,240);assert.equal(entering.frames.at(-1).strokeDashoffset,0);
 assert.ok(leaving.frames.every((frame,i,frames)=>i===0||frame.strokeDashoffset>frames[i-1].strokeDashoffset));
 assert.ok(entering.frames.every((frame,i,frames)=>i===0||frame.strokeDashoffset<frames[i-1].strokeDashoffset));
 assert.equal(entering.frames[1].opacity,1);assert.ok(entering.frames.some(frame=>frame.strokeWidth>2.4));
 assert.equal(leaving.options.easing,'linear');assert.equal(entering.options.easing,'linear');
 assert.equal(leaving.options.duration,880);assert.equal(entering.options.duration,880);
 assert.equal(leaving.phase,'inward');assert.equal(entering.phase,'outward');
 const center=steps.find(item=>item.name==='ring');assert.equal(center.phase,'center');assert.equal(center.options.duration,192);
 assert.ok(steps.findIndex(item=>item.finished==='frame')<steps.indexOf(leaving),'the full board settles before inward travel');
 assert.ok(steps.findIndex(item=>item.finished==='old-light')<steps.indexOf(center));
 assert.ok(steps.findIndex(item=>item.finished==='ring')<steps.indexOf(entering));
 assert.equal(steps.some(item=>item.name?.includes('glow')),false,'connector color travels without a glow overlay');
 const arrival=steps.find(item=>item.name==='new-port');
 assert.equal(arrival.options.delay,656);assert.equal(arrival.options.delay+arrival.options.duration,entering.options.duration);
 assert.ok(arrival.frames[1].strokeWidth>arrival.frames[0].strokeWidth);assert.equal(arrival.frames.at(-1).fill,'var(--route-color)');
 assert.equal(frame.dataset.transferDestination,'research');assert.equal(frame.dataset.transferSource,'brief');
 assert.equal(frame.dataset.transferAgent,'research');
 frame.dataset.agentView='workspace';await transition.open();
 const inward=steps.filter(item=>item.name?.startsWith('badge-')).slice(4);
 assert.equal(inward.length,4);assert.deepEqual(inward.map(item=>item.options.delay),[0,90,180,270]);
 assert.equal(Math.max(...inward.map(item=>item.options.duration+item.options.delay)),1000);
 assert.equal(new Set(inward.map(item=>item.options.duration+item.options.delay)).size,4,'each tile docks at a distinct time');
 assert.ok(inward.every(item=>item.frames.length===6&&item.frames[1].transform.endsWith('scale(1,1)')&&item.frames[3].transform==='translate(0,-4px) scale(1,1)'),'tiles resize before gliding and settle within four pixels of the slot');
 assert.ok([...outward,...inward].every(item=>item.frames[1].filter.startsWith('drop-shadow(')&&item.frames.at(-1).filter==='none'&&item.frames.at(-1).transform==='none'),'temporary lift clears completely when tiles settle');
 assert.equal(steps.filter(item=>item.name==='panel').at(-1).options.delay,500);
 const borders=steps.filter(item=>item.name?.startsWith('border-'));
 assert.equal(borders.length,2,'both perimeter halves use the tile animation lifecycle');
 for(const border of borders){
  assert.equal(border.options.delay,500,'drawing starts with the workspace reveal');
  assert.deepEqual(Array.from(border.frames).slice(1).map(f=>f.strokeDashoffset),[.75,.5,.25,0]);
  assert.deepEqual(Array.from(border.frames).slice(1).map(f=>border.options.delay+f.offset*border.options.duration),inward.map(tile=>tile.options.delay+tile.options.duration),'each quarter completes when its tile docks');
  assert.equal(border.frames.at(-1).filter,'none');
 }
 assert.deepEqual(borders[0].frames,borders[1].frames,'both sides draw in the same rhythm');
 const finishing=steps.find(item=>item.name==='feedback');assert.equal(finishing.options.delay+finishing.options.duration,1000,'feedback lasts until the reveal ends');
 assert.equal(frame.ariaBusy,'false');assert.equal(feedback.hidden,true);assert.equal(label.textContent,'');assert.equal(announcement.textContent,'');
 assert.equal(frame.dataset.agentView,'workspace');assert.equal(frame.inert,false);assert.equal(frame.style.overflow,'visible');assert.equal(frame.dataset.agentMotion,undefined);assert.equal(frame.dataset.agentTransfer,undefined);assert.equal(frame.dataset.transferDestination,undefined);assert.equal(frame.dataset.transferSource,undefined);assert.equal(panel.draft,draft);
 steps.length=0;frame.dataset.agentView='roster';ctx.h.state.deskAgent='all';
 const firstOpen=await ctx.h.foldAgentWorkspace({target:'research'});
 assert.equal(steps.filter(item=>item.name==='panel').length,0,'first open starts from the existing board');
 assert.equal(steps.find(item=>item.name==='new-light').options.duration,880);
 frame.dataset.agentView='workspace';ctx.h.state.deskAgent='research';await firstOpen.open();
 steps.length=0;const fullView=await ctx.h.foldAgentWorkspace();
 assert.equal(label.textContent,'Returning to all agents…');assert.equal(feedback.hidden,false);
 ctx.h.state.agentRosterVisible=true;fullView.cancel();
 assert.equal(frame.dataset.agentView,'roster');assert.equal(frame.inert,false);assert.equal(frame.dataset.agentMotion,undefined);assert.equal(frame.dataset.agentTransfer,undefined);assert.equal(frame.dataset.transferDestination,undefined);assert.equal(frame.dataset.transferSource,undefined);assert.equal(panel.draft,draft);
 steps.length=0;ctx.h.state.reducedMotion=true;assert.equal(await ctx.h.foldAgentWorkspace(),undefined);assert.equal(steps.length,0);assert.equal(frame.inert,false);
});

test('an interrupted fold restores the live canvas and still opens the requested specialist',async()=>{
 let cancelled=0,rendered=0;
 const label={textContent:''},announcement={textContent:''};
 const feedback={hidden:true,style:{setProperty(){},removeProperty(){}},querySelector:()=>label};
 const panel={animate:()=>({finished:Promise.reject(new Error('Animation interrupted')),cancel:()=>cancelled++})};
 const frame={dataset:{agentView:'workspace'},style:{overflow:''},inert:false,querySelector:s=>s==='.agent-orbit'?{querySelector:()=>null}:feedback,querySelectorAll:()=>[],getBoundingClientRect:()=>({height:700}),animate(){}};
 const ctx=harness({'desk-workspace':{querySelector:()=>frame,querySelectorAll:()=>[]},'command-agent-panel':panel,'agent-transition-announcement':announcement},{rendered:()=>rendered++});
 vm.runInContext("canNavigate=()=>true;saveAgentStartDraft=()=>{};renderDeskAgent=()=>rendered();updateUrl=()=>{};focusAgentWorkspace=()=>{};",ctx);
 Object.assign(ctx.h.state,{page:'desk',deskAgent:'brief'});
 await ctx.h.activateAgentWorkspace('research','badge');
 assert.equal(frame.inert,false);assert.equal(frame.style.overflow,'');assert.equal(cancelled,1);assert.equal(ctx.h.state.deskAgent,'research');assert.equal(rendered,1);
 assert.equal(frame.ariaBusy,'false');assert.equal(feedback.hidden,true);assert.equal(label.textContent,'');assert.equal(announcement.textContent,'');
});

test('approved role loading lines and all five capability themes stay present through panel replacement and clear on completion or cancellation',async()=>{
 const lines={lead:'Let’s turn your need into a plan.',supplier_intelligence:'Let’s find you a supplier.',commercial_intelligence:'Let’s find you the best value.',supplier_engagement:'Let’s work toward a better deal.'};
 for(const destination of AGENTS){
  const properties=new Map(),label={textContent:''},announcement={textContent:''},observed=[];
  const animate=(frames,options)=>{
   observed.push({phase:frame.dataset.agentMotion,label:label.textContent,hidden:feedback.hidden,busy:frame.ariaBusy,options});
   return{finished:Promise.resolve(),cancel(){}};
  };
  const ring={animate},feedback={hidden:true,style:{setProperty:(k,v)=>properties.set(k,v),removeProperty:k=>properties.delete(k)},querySelector:s=>s==='.hub-transition-label'?label:ring,animate};
  const board={querySelector:()=>null},frame={dataset:{agentView:'workspace'},style:{overflow:'visible'},inert:false,querySelector:s=>s==='.agent-orbit'?board:feedback,querySelectorAll:()=>[],getBoundingClientRect:()=>({height:600,top:100}),animate};
  const nodes={'desk-workspace':{querySelector:()=>frame,querySelectorAll:()=>[]},'command-agent-panel':{animate},'agent-transition-announcement':announcement};
  const ctx=harness(nodes,{getComputedStyle:()=>({})});
  Object.assign(ctx.h.state,{deskAgent:destination.stage==='brief'?'research':'brief',deskMode:'recorded'});
  const transition=await ctx.h.foldAgentWorkspace({target:destination.stage});
  const expected=lines[ownerOf(destination.stage)];
  assert.equal(label.textContent,expected);assert.equal(announcement.textContent,expected);
  assert.equal(properties.get('--opening-color'),`var(--role-${destination.stage==='qualification'?'research':destination.stage})`);
  // Rendering the destination replaces only its panel, keeping the feedback mounted.
  nodes['command-agent-panel']={animate};frame.dataset.agentView='workspace';await transition.open();
  assert.ok(observed.some(item=>item.phase==='closing'));assert.ok(observed.some(item=>item.phase==='opening'));
  assert.ok(observed.every(item=>item.label===expected&&!item.hidden&&item.busy==='true'));
  assert.equal(feedback.hidden,true);assert.equal(frame.ariaBusy,'false');assert.equal(frame.inert,false);
  assert.equal(label.textContent,'');assert.equal(announcement.textContent,'');assert.equal(properties.size,0);
  const cancelled=await ctx.h.foldAgentWorkspace({target:destination.stage});cancelled.cancel();
  assert.equal(feedback.hidden,true);assert.equal(label.textContent,'');assert.equal(frame.ariaBusy,'false');
  ctx.h.state.reducedMotion=true;observed.length=0;
  assert.equal(await ctx.h.foldAgentWorkspace({target:destination.stage}),undefined);
  assert.equal(feedback.hidden,true);assert.equal(observed.length,0);
 }
});

test('superseded navigation cancels the held board without replacing the current workspace',async()=>{
 const calls=[],ctx=harness({}, {calls});
 vm.runInContext("canNavigate=()=>true;saveAgentStartDraft=()=>{};foldAgentWorkspace=async()=>{state.openEpoch++;return{cancel:()=>calls.push('cancel'),open:()=>calls.push('open')};};renderDeskAgent=()=>calls.push('render');",ctx);
 Object.assign(ctx.h.state,{page:'desk',deskAgent:'brief'});
 await ctx.h.activateAgentWorkspace('research','badge');
 assert.equal(ctx.h.state.deskAgent,'brief');assert.deepEqual(calls,['cancel']);
});

test('collapse returns to visible saved-search results when the roster is hidden by an active search',async()=>{
  let focused=false,revealed=false;
  const desk={querySelector:selector=>selector==='.command-home'?{dataset:{searchActive:'true'}}:null};
  const ctx=harness({'desk-workspace':desk,'command-search-input':{focus:()=>focused=true},'command-saved-search':{scrollIntoView:()=>revealed=true}});
  vm.runInContext("canNavigate=()=>true;showPage=page=>state.page=page;renderDeskAgent=()=>{};updateUrl=()=>{};",ctx);
  ctx.h.state.deskAgent='qualification';await ctx.h.collapseAgentWorkspace();
  assert.equal(ctx.h.state.deskAgent,'all');assert.equal(focused,true);assert.equal(revealed,true);
});


test('Start focuses the same mounted composer and retains its draft without scrolling or unfolding',()=>{
 const events=[],slot={innerHTML:'retained composer'},input={value:'Keep my purchasing need',focus:options=>events.push(['focus',options])};
 const panel={dataset:{entry:'lobby'},querySelector:()=>null};
 const ctx=harness({'agent-new-conversation-slot':slot,'command-agent-panel':panel,'agent-start-message':input},{events,renderAgentNewConversation:()=>{throw Error('Composer must not remount');}});
 vm.runInContext("canNavigate=()=>true;saveAgentStartDraft=()=>events.push('save');restoreAgentStartDraft=()=>events.push('restore');updateUrl=()=>events.push('url');",ctx);
 Object.assign(ctx.h.state,{page:'desk',deskAgent:'research',agentEntry:'lobby'});
 ctx.h.toggleAgentStart('brief');assert.equal(events.length,0);
 for(let i=0;i<2;i++){ctx.h.toggleAgentStart('research');assert.equal(slot.innerHTML,'retained composer');assert.equal(input.value,'Keep my purchasing need');assert.equal(ctx.h.state.agentEntry,'new');}
 assert.deepEqual(events.slice(0,3),['save','restore','url']);assert.equal(events[3][1].preventScroll,true);
 vm.runInContext('canNavigate=()=>{throw Error("Focusing an existing draft must not ask to discard it");};',ctx);events.length=0;ctx.h.toggleAgentStart('research');assert.equal(events.at(-1)[0],'focus');assert.equal(input.value,'Keep my purchasing need');
});

test('going up to the roster preserves the workspace, selected case and unsent composer',async()=>{
 let focused,scroll;
 const frame={dataset:{agentView:'workspace'}};
 const desk={querySelector:s=>s==='.agent-orbit-viewport'?frame:s==='.command-specialists'?{scrollIntoView:options=>scroll=options}:{focus:options=>focused=options},querySelectorAll:()=>[]};
 const ctx=harness({'desk-workspace':desk,'agent-roster-heading':{focus:options=>focused=options}},{window:{matchMedia:()=>({matches:true})}});
 const record={id:'saved-case'},draft={fields:[{value:'Keep my draft'}]};
 Object.assign(ctx.h.state,{deskAgent:'research',agentEntry:'new',current:record});ctx.h.state.agentStartDrafts.research=draft;
 await ctx.h.showAgentRoster();
 assert.equal(frame.dataset.agentView,'roster');assert.equal(ctx.h.state.agentRosterVisible,true);
 assert.equal(ctx.h.state.deskAgent,'research');assert.equal(ctx.h.state.agentEntry,'new');assert.equal(ctx.h.state.current,record);assert.equal(ctx.h.state.agentStartDrafts.research,draft);
 assert.equal(focused.preventScroll,true);assert.equal(scroll.block,'start');assert.equal(scroll.behavior,'auto');
});


test('the focus action never scrolls the stable composer or moves the masthead',()=>{
 let correction;
 const slot={innerHTML:'',getBoundingClientRect:()=>({top:230})},panel={dataset:{},querySelector:()=>null};
 const ctx=harness({'agent-new-conversation-slot':slot,'command-agent-panel':panel},{window:{scrollBy:(x,y)=>correction=[x,y]},renderAgentNewConversation:()=>'<form></form>'});
 vm.runInContext('canNavigate=()=>true;saveAgentStartDraft=()=>{};restoreAgentStartDraft=()=>{};updateUrl=()=>{};',ctx);
 ctx.h.state.deskAgent='research';ctx.h.toggleAgentStart('research');
 assert.equal(correction,undefined);assert.equal(slot.innerHTML,'<form></form>');
});

test('search filters every loaded case and clearing it restores all cases',()=>{
 const rows=Array.from({length:8},(_,i)=>({dataset:{conversationTitle:`Case ${i}`,agentRecordIndex:String(i)},hidden:i>=5}));
 const more={dataset:{recordCount:'8'},expanded:'false',hidden:false,getAttribute(){return this.expanded;},setAttribute(name,value){this.expanded=value;}};
 const group={querySelector:()=>more,querySelectorAll:()=>rows,hidden:false},empty={hidden:true};
 const host={querySelectorAll:()=>[group],querySelector:()=>empty};
 const input={value:'',closest:()=>host};
 const ctx=harness({'agent-conversation-search':input});ctx.h.state.deskAgent='research';
 ctx.h.filterAgentConversations(input);assert.equal(rows.filter(row=>!row.hidden).length,8);
 input.value='Case 7';ctx.h.filterAgentConversations(input);assert.equal(rows[7].hidden,false);assert.equal(empty.hidden,true);
 input.value='missing';ctx.h.filterAgentConversations(input);assert.equal(empty.hidden,false);assert.equal(group.hidden,true);
 input.value='';ctx.h.filterAgentConversations(input);assert.equal(rows.filter(row=>!row.hidden).length,8);assert.equal(group.hidden,false);
});


test('resuming a specialist from the roster preserves the mounted draft, selected case and edit state',async()=>{
 const frame={dataset:{agentView:'roster'}},attributes={},button={dataset:{deskAgent:'research'},setAttribute:(key,value)=>attributes[key]=value};
 const content={input:{value:'Unsaved message remains mounted'}},record={id:'saved-case'};
 const desk={querySelector:()=>frame,querySelectorAll:()=>[button]};
 const ctx=harness({'desk-workspace':desk,'command-agent-content':content});
 vm.runInContext("renderDeskAgent=()=>{throw Error('Must preserve mounted workspace');};openCase=()=>{throw Error('Must not reload case');};canNavigate=()=>{throw Error('No navigation is needed');};focusAgentWorkspace=()=>{};",ctx);
 Object.assign(ctx.h.state,{page:'case',tab:'agent-research',deskAgent:'research',agentRosterVisible:true,agentEntry:'new',current:record,dirty:true});
 const epoch=ctx.h.state.openEpoch;
 await ctx.h.activateAgentWorkspace('research','badge');
 assert.equal(frame.dataset.agentView,'workspace');assert.equal(ctx.h.state.agentRosterVisible,false);
 assert.equal(ctx.h.state.current,record);assert.equal(ctx.h.state.agentEntry,'new');assert.equal(ctx.h.state.dirty,true);assert.equal(ctx.h.state.openEpoch,epoch);
 assert.equal(content.input.value,'Unsaved message remains mounted');assert.equal(attributes['aria-expanded'],undefined);assert.equal(attributes['aria-current'],'true');assert.match(attributes['aria-label'],/^Current Supplier Intelligence/);
});

test('the canvas keeps the selected role while revealing the roster and never opens an empty scenario workspace',()=>{
 for(const {stage} of AGENTS){
  const html=renderSourcingDesk([],{agent:stage,agentRoster:true});
  assert.match(html,/class="agent-orbit-viewport"[^>]*data-agent-view="roster"/);
  assert.ok(html.includes(`data-agent-stage="${stage}" data-entry="lobby"`));
  assert.equal((html.match(/id="command-agent-panel"/g)||[]).length,1);
  assert.equal((html.match(/class="badge-launch"[^>]*aria-expanded="true"/g)||[]).length,0);
 }
 assert.match(renderSourcingDesk([],{agent:'research',mode:'scenario'}),/class="agent-orbit-viewport"[^>]*data-agent-view="roster"/);
});


test('returning from a saved case to the journal keeps the navigation guard and reveals the same canvas',async()=>{
 const record={id:'saved-case'},calls=[];
 const ctx=harness({}, {calls,renderAgentPanel});
 vm.runInContext("let allowed=false;canNavigate=()=>allowed;saveAgentStartDraft=()=>calls.push('save');showPage=page=>{state.page=page;};renderDeskAgent=()=>calls.push(renderAgentPanel([],state.deskAgent));updateUrl=()=>calls.push('url');focusAgentWorkspace=()=>calls.push('focus');this.allow=()=>allowed=true;",ctx);
 Object.assign(ctx.h.state,{page:'case',tab:'agent-brief',deskAgent:'brief',current:record,dirty:true,agentRosterVisible:true,agentEntry:'new'});
 await ctx.h.openAgentConversations('brief');
 assert.equal(ctx.h.state.current,record);assert.equal(ctx.h.state.dirty,true);assert.equal(ctx.h.state.agentRosterVisible,true);assert.equal(calls.length,0);
 ctx.allow();await ctx.h.openAgentConversations('brief');
 assert.equal(ctx.h.state.current,null);assert.equal(ctx.h.state.dirty,false);assert.equal(ctx.h.state.page,'desk');assert.equal(ctx.h.state.agentRosterVisible,false);assert.equal(ctx.h.state.agentEntry,'lobby');
 assert.equal(calls[0],'save');assert.match(calls[1],/data-entry="lobby"/);assert.match(calls[1],/Your work with this agent/);assert.deepEqual(calls.slice(2),['url','focus']);
});

test('figures inspect in place without navigating, discarding edits or loading authority',()=>{
 const calls=[],panel={open:false,show(){this.open=true;calls.push('show');}};
 const button={dataset:{badgePopout:'metrics',infoAgent:'outreach'},setAttribute:(key,value)=>calls.push([key,value])};
 const ctx=harness({'agent-badge-popout':panel,'badge-popout-heading':{focus:()=>calls.push('focus')}},{calls,agentPortfolio:()=>[{stage:'outreach',current:null}]});
 vm.runInContext("canNavigate=()=>{throw Error('Read-only figures must not navigate');};renderBadgePopout=()=>true;placeBadgePanel=()=>{};loadBadgeAuthority=()=>{throw Error('Figures must not load an authority editor');};",ctx);
 const record={id:'keep-this-case'};
 Object.assign(ctx.h.state,{deskAgent:'brief',agentEntry:'new',dirty:true,current:record});
 ctx.h.showBadgePopout(button);
 assert.equal(panel.open,true);assert.equal(ctx.h.state.deskAgent,'brief');assert.equal(ctx.h.state.agentEntry,'new');
 assert.equal(ctx.h.state.current,record);assert.equal(ctx.h.state.dirty,true);
 assert.deepEqual(calls,[['aria-expanded','true'],'show','focus']);
});

test('stale legacy figures state cannot hide the mounted workspace',()=>{
 const panel={contains:()=>false,hidden:false,innerHTML:'Legacy figures'};
 const ctx=harness({'command-agent-details':panel,'desk-workspace':{querySelectorAll:()=>[]}},{agentPortfolio:()=>[],renderAgentBadgeDetails:()=>''});
 vm.runInContext('renderBadgeContext=()=>{};',ctx);
 Object.assign(ctx.h.state,{deskAgent:'research',agentBadgeDetail:{kind:'metrics',stage:'research'}});
 ctx.h.renderBadgeDetails();
 assert.equal(ctx.h.state.agentBadgeDetail,null);assert.equal(panel.hidden,true);assert.equal(panel.innerHTML,'');
});


test('the Supplier Intelligence card resumes an open Qualification draft without navigation',async()=>{
 const calls=[],ctx=harness({}, {calls});
 vm.runInContext("canNavigate=()=>{throw Error('Resuming the same owner must preserve the mounted draft');};foldAgentWorkspace=async()=>({open:async()=>calls.push('open'),cancel:()=>{}});syncAgentCanvas=()=>{};focusAgentWorkspace=()=>{};",ctx);
 Object.assign(ctx.h.state,{page:'case',deskMode:'recorded',deskAgent:'qualification',tab:'agent-qualification',agentRosterVisible:true,current:{id:'same-case'},dirty:true});
 await ctx.h.activateAgentWorkspace('research','badge');
 assert.equal(ctx.h.state.current.id,'same-case');assert.equal(ctx.h.state.tab,'agent-qualification');assert.equal(ctx.h.state.dirty,true);assert.equal(ctx.h.state.agentRosterVisible,false);assert.deepEqual(calls,['open']);
});

test('explicit Research and Qualification tabs switch capabilities while retaining each unsent draft and navigation guard',async()=>{
 const calls=[],ctx=harness({}, {calls});
 vm.runInContext("let allowed=false;canNavigate=()=>allowed;inlineAgentCase=()=>false;saveAgentStartDraft=()=>{state.agentStartDrafts[state.deskAgent]={fields:[{value:'Unsent '+state.deskAgent}]};};renderDeskAgent=()=>calls.push(state.deskAgent);updateUrl=()=>{};focusAgentWorkspace=()=>{};this.allow=()=>allowed=true;",ctx);
 Object.assign(ctx.h.state,{page:'desk',deskMode:'recorded',deskAgent:'research',agentEntry:'new',agentRosterVisible:false});
 await ctx.h.activateAgentWorkspace('qualification','switcher');
 assert.equal(ctx.h.state.deskAgent,'research');assert.deepEqual(calls,[]);
 ctx.allow();await ctx.h.activateAgentWorkspace('qualification','switcher');
 assert.equal(ctx.h.state.deskAgent,'qualification');assert.equal(ctx.h.state.agentStartDrafts.research.fields[0].value,'Unsent research');
 await ctx.h.activateAgentWorkspace('research','switcher');
 assert.equal(ctx.h.state.deskAgent,'research');assert.equal(ctx.h.state.agentStartDrafts.qualification.fields[0].value,'Unsent qualification');
 assert.deepEqual(calls,['qualification','research']);
});

test('explicit capability switching inside an existing case keeps its identity',async()=>{
 const calls=[],ctx=harness({}, {calls});
 vm.runInContext("inlineAgentCase=()=>true;openCase=(...args)=>{calls.push(args);return Promise.resolve();};",ctx);
 Object.assign(ctx.h.state,{page:'case',deskAgent:'research',tab:'agent-research',current:{id:'retained-case'},agentRosterVisible:false});
 await ctx.h.activateAgentWorkspace('qualification','switcher');
 assert.equal(calls.length,1);assert.equal(calls[0][0],'retained-case');assert.equal(calls[0][1],'agent-qualification');
 assert.equal(ctx.h.state.current.id,'retained-case');
});


test('persistent overview never folds, preserves the mounted case and only scrolls on explicit reveal',async()=>{
 let scrolled=0,focused=0;
 const frame={dataset:{agentLayout:'persistent',agentView:'roster'},getBoundingClientRect:()=>({top:141})};
 const panel={hidden:false,getBoundingClientRect:()=>({top:900,bottom:1700}),closest:()=>null,scrollIntoView:()=>scrolled++,animate:()=>{throw Error('The retained overview must not fold');}};
 const desk={querySelector:()=>frame,querySelectorAll:()=>[]};
 const ctx=harness({'desk-workspace':desk,'command-agent-panel':panel,'agent-start-heading':{focus:()=>focused++},'workspace-header':{getBoundingClientRect:()=>({bottom:100})}}, {window:{innerHeight:800}});
 vm.runInContext('syncSourcingEntry=()=>{};',ctx);
 Object.assign(ctx.h.state,{page:'desk',deskMode:'recorded',deskAgent:'research',agentRosterVisible:false});
 ctx.h.syncAgentCanvas();assert.equal(frame.dataset.agentView,'roster');assert.equal(panel.hidden,false);
 assert.equal(await ctx.h.foldAgentWorkspace({target:'comparison'}),undefined);
 ctx.h.state.agentRosterVisible=true;ctx.h.syncAgentCanvas();assert.equal(panel.hidden,true);
 ctx.h.state.agentRosterVisible=false;ctx.h.syncAgentCanvas();assert.equal(panel.hidden,false);
 ctx.h.focusAgentWorkspace();assert.equal(scrolled,0);assert.equal(focused,1);
 ctx.h.focusAgentWorkspace({reveal:true});assert.equal(scrolled,1);
 ctx.h.state.current={id:'same-case'};panel.draft='Keep this draft';
 await ctx.h.activateAgentWorkspace('research','badge');
 assert.equal(ctx.h.state.agentRosterVisible,true);assert.equal(panel.hidden,true);
 await ctx.h.activateAgentWorkspace('research','badge');
 assert.equal(ctx.h.state.agentRosterVisible,false);assert.equal(panel.hidden,false);
 assert.equal(ctx.h.state.current.id,'same-case');assert.equal(panel.draft,'Keep this draft');
});

test('persistent handoff retains the full board and case while original visual cues run 30% faster',async()=>{
 for(const destination of AGENTS){
  const steps=[],properties=new Map(),draft={value:'Keep this text'},label={textContent:''},announcement={textContent:''};
  const animate=name=>(frames,options)=>{steps.push({name,frames,options,view:frame.dataset.agentView});return{finished:Promise.resolve(),cancel(){}};};
  const feedback={hidden:true,style:{setProperty:(k,v)=>properties.set(k,v),removeProperty:k=>properties.delete(k)},querySelector:s=>s==='.hub-transition-label'?label:{animate:animate('ring')},animate:animate('feedback')};
  const route={querySelectorAll:()=>[{getTotalLength:()=>240,animate:animate('route')}],querySelector:()=>({animate:animate('port')})};
  const board={querySelector:s=>s.startsWith('.orbit-route')?route:null};
  const frame={dataset:{agentLayout:'persistent',agentView:'roster'},style:{overflow:'visible'},inert:false,querySelector:s=>s==='.agent-orbit'?board:feedback,querySelectorAll:()=>[],getBoundingClientRect:()=>({top:900,height:460}),animate:()=>{throw Error('Board must not move');},scrollIntoView:()=>{throw Error('Switch must not scroll');}};
  const panel={hidden:false,draft,animate:animate('outgoing'),querySelectorAll:()=>[]};
  const nodes={'desk-workspace':{querySelector:()=>frame,querySelectorAll:()=>[]},'command-agent-panel':panel,'agent-transition-announcement':announcement};
  const ctx=harness(nodes,{getComputedStyle:()=>({})});
  Object.assign(ctx.h.state,{deskAgent:destination.stage==='brief'?'research':'brief',deskMode:'recorded',current:{id:'saved-case'}});
  const transition=await ctx.h.foldAgentWorkspace({target:destination.stage});
  assert.equal(frame.dataset.agentView,'roster');assert.equal(frame.inert,true);assert.equal(frame.style.overflow,'visible');
  assert.equal(steps.find(s=>s.name==='outgoing').options.duration,360*.7);
  assert.equal(steps.filter(s=>s.name==='route').length,2);
  assert.ok(steps.filter(s=>s.name==='route').every(s=>s.options.duration===880*.7));
  assert.equal(steps.find(s=>s.name==='ring').options.duration,192*.7);
  const arrival=steps.filter(s=>s.name==='port').at(-1);assert.equal(arrival.options.delay,656*.7);assert.equal(arrival.options.duration,224*.7);
  nodes['command-agent-panel']={draft,animate:animate('incoming'),querySelectorAll:()=>[{animate:animate('outline')}]};
  await transition.open();transition.cancel();
  assert.equal(steps.find(s=>s.name==='incoming').options.duration,700);assert.equal(steps.find(s=>s.name==='outline').options.duration,700);
  assert.equal(steps.find(s=>s.name==='feedback').options.delay+steps.find(s=>s.name==='feedback').options.duration,700);
  assert.ok(steps.every(s=>s.view==='roster'));assert.equal(ctx.h.state.current.id,'saved-case');assert.equal(nodes['command-agent-panel'].draft,draft);
  assert.equal(frame.inert,false);assert.equal(frame.ariaBusy,'false');assert.equal(feedback.hidden,true);assert.equal(announcement.textContent,'');assert.equal(properties.size,0);
  const cancelled=await ctx.h.foldAgentWorkspace({target:destination.stage});cancelled.cancel();
  assert.equal(frame.inert,false);assert.equal(frame.dataset.agentMotion,undefined);assert.equal(feedback.hidden,true);
  steps.length=0;ctx.h.state.reducedMotion=true;assert.equal(await ctx.h.foldAgentWorkspace({target:destination.stage}),undefined);assert.equal(steps.length,0);
 }
});

test('a persistent visual interruption releases every navigation and feedback state',async()=>{
 let cancelled=0;
 const feedback={hidden:true,style:{setProperty(){},removeProperty(){}},querySelector:()=>({textContent:''})};
 const frame={dataset:{agentLayout:'persistent',agentView:'roster'},style:{overflow:'visible'},querySelector:s=>s==='.agent-orbit'?{querySelector:()=>null}:feedback,querySelectorAll:()=>[],getBoundingClientRect:()=>({top:100}),animate(){}};
 const panel={hidden:false,animate:()=>({finished:Promise.reject(Error('Interrupted')),cancel:()=>cancelled++})};
 const ctx=harness({'desk-workspace':{querySelector:()=>frame,querySelectorAll:()=>[]},'command-agent-panel':panel});
 Object.assign(ctx.h.state,{deskMode:'recorded',deskAgent:'research'});
 assert.equal(await ctx.h.foldAgentWorkspace({target:'brief'}),undefined);
 assert.equal(frame.dataset.agentView,'roster');assert.equal(frame.dataset.agentMotion,undefined);assert.equal(frame.inert,false);assert.equal(frame.ariaBusy,'false');assert.equal(feedback.hidden,true);assert.equal(cancelled,1);
});

test('choosing another role after closing the persistent workspace keeps the current case',async()=>{
 const frame={dataset:{agentLayout:'persistent',agentView:'roster'}};
 const calls=[];
 const ctx=harness({'desk-workspace':{querySelector:()=>frame}},{recordOpen:(id,tab)=>calls.push([id,tab])});
 vm.runInContext('openCase=(id,tab)=>{recordOpen(id,tab);return Promise.resolve();};openAgentConversations=()=>{throw Error("A retained case must not open a new intake");};',ctx);
 Object.assign(ctx.h.state,{page:'case',tab:'agent-research',current:{id:'existing-case'},deskMode:'recorded',deskAgent:'research',agentRosterVisible:true});
 await ctx.h.activateAgentWorkspace('comparison','badge');
 assert.deepEqual(calls,[['existing-case','agent-comparison']]);
});
