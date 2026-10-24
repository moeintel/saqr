import test from 'node:test';
import assert from 'node:assert/strict';
import {orbitGeometry,renderAgentOrbit,mountAgentOrbit,captureAgentNetwork,syncAgentNetwork,focusAgentNetwork} from '../src/agents/orbit.js';
import {agentPortfolio,renderSourcingDesk} from '../src/cases/desk.js';
import {renderAgentBadge,badgeMetrics,badgeWork} from '../src/agents/badges.js';

test('final Compact placement fits the board and clears the engraved hub',()=>{
 const {nodes,centerY,hubSize,height}=orbitGeometry(),overlaps=(a,b)=>a.x<b.x+b.w&&b.x<a.x+a.w&&a.y<b.y+b.h&&b.y<a.y+a.h;
 assert.equal(nodes.length,5);assert.deepEqual(nodes.map(n=>n.i),[0,1,2,3,4]);
 assert.ok(nodes.every(n=>n.x>=0&&n.x+n.w<=968&&n.y>=0&&n.y+n.h<=height));
 const hub={x:(968-hubSize)/2,y:centerY-hubSize/2,w:hubSize,h:hubSize};
 for(const [i,node]of nodes.entries()){
  assert.ok(!overlaps(node,hub),`specialist ${i+1} clears the hub`);
  for(const other of nodes.slice(i+1))assert.ok(!overlaps(node,other),'specialist badges remain separate');
 }
 assert.equal(nodes[0].y,12,'the aligned top row uses the board top inset');assert.equal(nodes[1].y,nodes[0].y);assert.equal(nodes[1].y,nodes[3].y,'the first three cards align');
 assert.equal(height-(nodes[2].y+nodes[2].h),nodes[0].y,'top and bottom insets match');
 const gap=nodes[2].y-(nodes[0].y+nodes[0].h);
 assert.ok(Math.abs(gap/146.8-.8)<1e-9,'the vertical row gap is reduced by 20%');
 assert.ok(Math.abs(centerY-((nodes[0].y+nodes[0].h+nodes[2].y)/2+26))<1e-9,'the falcon keeps its approved offset while following the tighter rows');
});
test('final Compact has one live badge set and one connection per specialist',()=>{
 const html=renderAgentOrbit(agentPortfolio([]).map(a=>renderAgentBadge(a)));
 assert.equal((html.match(/class="staff-badge(?: is-working)?"/g)||[]).length,5);
 for(const control of ['badge-launch','badge-metrics','badge-work','badge-autonomy','avatar-edit-icon'])assert.equal((html.match(new RegExp(`class="${control}"`,'g'))||[]).length,5);
 assert.doesNotMatch(html,/<ellipse|orbit-spoke|orbit-track|data-agent-orbit-choice|Original Orbit|Compact Orbit/);
 assert.equal((html.match(/class="connection"/g)||[]).length,5);
 for(const route of html.matchAll(/<g class="orbit-route"[\s\S]*?<\/g>/g)){
  const paths=[...route[0].matchAll(/<path class="connection(?:-glow|-light)?" d="([^"]+)"/g)];
  assert.equal(paths.length,3,'each route has a base, a full-route aura and a fine highlight');
  assert.equal(new Set(paths.map(p=>p[1])).size,1,'the activation layers follow the existing route geometry');
  const start=paths[0][1].match(/^M([\d.-]+) ([\d.-]+)/),{hubSize,centerY}=orbitGeometry();
  assert.ok(Math.abs(Math.hypot(Number(start[1])-968/2,Number(start[2])-centerY)-hubSize/2)<1e-9,'every connector starts on the current circle edge');
  assert.doesNotMatch(route[0],/connection-trail|connection-core|pathLength/,'no travelling capsule remains');
  const borders=[...route[0].matchAll(/<rect class="badge-border (connection(?:-glow|-light)?)" ([^>]+)\/>/g)];
  assert.deepEqual(borders.map(b=>b[1]),['connection','connection-glow','connection-light'],'each border uses the exact connector layers');
  assert.equal(new Set(borders.map(b=>b[2])).size,1,'all border layers share their badge geometry');
  const role=Number(route[0].match(/data-role="(\d+)"/)[1]),node=orbitGeometry().nodes[role-1];
  for(const [key,value] of Object.entries({x:node.x,y:node.y,width:node.w,height:node.h}))assert.ok(borders[0][2].includes(`${key}="${value}"`),'the SVG border follows its badge bounds');

 }
 for(let role=1;role<=5;role++)assert.equal((html.match(new RegExp(`class="orbit-route" data-role="${role}"`,'g'))||[]).length,1);
 assert.equal((html.match(/class="hub-seal"/g)||[]).length,1);
 assert.match(html,/<span class="team-word">Saqr<\/span>/);
 assert.doesNotMatch(html,/<small>Sourcing team<\/small>/,'the stacked caption moves to the navigation signature');
});
test('lower badges stay symmetric and connector endpoints follow their inner edges',()=>{
 const {nodes}=orbitGeometry(),left=nodes[2],right=nodes[4];
 assert.ok(Math.abs(left.cx+right.cx-968)<1e-9,'the lower pair stays centered around the falcon');
 assert.equal(left.y,right.y);
 const html=renderAgentOrbit(agentPortfolio([]).map(a=>renderAgentBadge(a)));
 for(const [node,side] of [[left,'right'],[right,'left']]){
  const route=html.match(new RegExp(`<g class="orbit-route" data-role="${node.i+1}"[\\s\\S]*?<\\/g>`))[0];
  const endpoint=[...route.match(/<path class="connection" d="([^"]+)"/)[1].matchAll(/[ML]([\d.-]+) ([\d.-]+)/g)].at(-1);
  const edge=side==='right'?node.x+node.w:node.x;
  assert.ok(Math.abs(Math.abs(Number(endpoint[1])-edge)-5)<1e-9,'the connector keeps a small gap from its badge');
  assert.ok(Number(endpoint[2])>=node.y&&Number(endpoint[2])<=node.y+node.h,'the endpoint remains beside its badge');
 }
});
test('pointer exit restores the focused specialist color and cleanup removes the handlers',()=>{
 const listeners=new Map(),styles=new Map(),classes=new Set();
 const classList=set=>({toggle(name,on){if(on)set.add(name);else set.delete(name);}});
 const routes=Array.from({length:5},(_,i)=>({dataset:{role:String(i+1)},classes:new Set()}));
 for(const route of routes)route.classList=classList(route.classes);
 const board={classList:classList(classes),style:{setProperty:(name,value)=>styles.set(name,value)},querySelector:()=>null,querySelectorAll:()=>routes,addEventListener:(name,handler)=>listeners.set(name,handler),removeEventListener:(name,handler)=>{assert.equal(listeners.get(name),handler);listeners.delete(name);}};
 const viewport={clientWidth:968,querySelector:()=>board},scope={querySelector:()=>viewport};
 const previous=globalThis.ResizeObserver,previousSelectionObserver=globalThis.MutationObserver;let disconnected=false;
 globalThis.ResizeObserver=class{constructor(callback){this.callback=callback;}observe(){this.callback();}disconnect(){disconnected=true;}};
 globalThis.MutationObserver=class{observe(){}disconnect(){}};
 const badge=stage=>({closest:()=>({dataset:{agentStage:stage}})});
 try{
  const cleanup=mountAgentOrbit(scope);
  listeners.get('focusin')({type:'focusin',target:badge('qualification')});
  assert.equal(styles.get('--active-color'),'var(--role-qualification)');
  listeners.get('pointerover')({type:'pointerover',target:badge('research')});
  assert.equal(styles.get('--active-color'),'var(--role-research)');
  listeners.get('pointerout')({type:'pointerout',relatedTarget:null});
  assert.equal(styles.get('--active-color'),'var(--role-qualification)');
  assert.ok(classes.has('has-focus'));
  assert.deepEqual(routes.filter(r=>r.classes.has('is-focused')).map(r=>r.dataset.role),['3']);
  listeners.get('pointerover')({type:'pointerover',target:{closest:()=>null}});
  assert.equal(styles.get('--active-color'),'var(--role-qualification)');
  listeners.get('focusout')({type:'focusout',relatedTarget:null});
  assert.ok(!classes.has('has-focus'));
  assert.ok(routes.every(r=>!r.classes.has('is-focused')));
  cleanup();assert.ok(disconnected);assert.equal(listeners.size,0);
 }finally{globalThis.ResizeObserver=previous;globalThis.MutationObserver=previousSelectionObserver;}
});
test('live selected specialist drives the falcon after tab changes, pointer exit and collapse',()=>{
 const listeners=new Map(),styles=new Map(),classes=new Set();
 let selected='comparison',selectionChanged,selectionDisconnected=false;
 const board={classList:{toggle(name,on){if(on)classes.add(name);else classes.delete(name);}},style:{setProperty:(name,value)=>styles.set(name,value)},querySelector:selector=>selector.includes('.badge-launch[aria-expanded=true]')&&selected?{dataset:{agentStage:selected}}:null,querySelectorAll:()=>[],addEventListener:(name,handler)=>listeners.set(name,handler),removeEventListener:()=>{}};
 const viewport={clientWidth:968,querySelector:()=>board},scope={querySelector:()=>viewport},previous=globalThis.ResizeObserver,previousSelectionObserver=globalThis.MutationObserver;
 globalThis.ResizeObserver=class{observe(){}disconnect(){}};
 globalThis.MutationObserver=class{constructor(callback){selectionChanged=callback;}observe(node,options){assert.equal(node,board);assert.deepEqual(options.attributeFilter,['aria-expanded']);assert.equal(options.subtree,true);}disconnect(){selectionDisconnected=true;}};
 try{
  const cleanup=mountAgentOrbit(scope);
  assert.equal(styles.get('--active-color'),'var(--role-comparison)');assert.ok(classes.has('has-focus'));
  listeners.get('pointerover')({type:'pointerover',target:{closest:()=>({dataset:{agentStage:'brief'}})}});
  assert.equal(styles.get('--active-color'),'var(--role-brief)');
  listeners.get('pointerout')({type:'pointerout',relatedTarget:null});
  listeners.get('focusout')({type:'focusout',relatedTarget:null});
  assert.equal(styles.get('--active-color'),'var(--role-comparison)');assert.ok(classes.has('has-focus'));
  selected='research';selectionChanged();
  assert.equal(styles.get('--active-color'),'var(--role-research)');assert.ok(classes.has('has-focus'));
  selected=null;selectionChanged();assert.ok(!classes.has('has-focus'));
  cleanup();assert.equal(selectionDisconnected,true);
 }finally{globalThis.ResizeObserver=previous;globalThis.MutationObserver=previousSelectionObserver;}
});
test('approved badge order keeps steps, original role captions and actionable saved figures',()=>{
 const steps=['Define','Explore','Qualify','Engage','Decide'];
 for(const [index,agent] of agentPortfolio([]).entries()){
  const html=renderAgentBadge(agent),work=badgeWork(agent);
  assert.match(html,new RegExp(`>${steps[index]}</h2>`));
  const caption=html.match(/class="badge-caption">([\s\S]*?)<\/p>/)?.[1].replace(/<[^>]+>/g,'');
  assert.equal(caption,agent.name.replace('&','&amp;'));
  assert.ok(html.indexOf('class="badge-metrics"')<html.indexOf('class="badge-caption"'));
  assert.ok(html.indexOf('class="avatar-edit-icon"')<html.indexOf('class="badge-tools"'));
  assert.equal((html.match(/data-desk-agent=/g)||[]).length,1);
  assert.doesNotMatch(html,/↗|autonomy-caption/);
  assert.match(html,new RegExp(`data-work-state="${work.label}"`));
  assert.deepEqual(badgeMetrics(agent.stage,null).map(m=>m.value),[0,0]);
 }
});


test('Compact reads Define, Explore, Engage above Qualify, Decide in keyboard order',()=>{
 const {nodes}=orbitGeometry(),top=[nodes[0],nodes[1],nodes[3]],bottom=[nodes[2],nodes[4]];
 assert.ok(bottom.every(n=>n.y===bottom[0].y&&n.y>Math.max(...top.map(t=>t.y+t.h))));
 assert.ok(top[0].x<top[1].x&&top[1].x<top[2].x);assert.ok(bottom[0].x<bottom[1].x);
 const html=renderAgentOrbit(agentPortfolio([]).map(a=>renderAgentBadge(a)));
 const keyboardOrder=[...html.matchAll(/class="staff-badge(?: is-working)?"[^>]*data-agent-stage="([^"]+)"/g)].map(m=>m[1]);
 assert.deepEqual(keyboardOrder,['brief','research','outreach','qualification','comparison']);
 assert.deepEqual([...html.matchAll(/<b>(\d\d)<\/b>/g)].map(m=>m[1]),['01','02','03','04','05']);
});


test('the orbit hosts the mounted specialist inside its own frame without duplicating badges or falcons',()=>{
 const badges=agentPortfolio([]).map(a=>renderAgentBadge(a));
 const panel='<section id="command-agent-panel"><input value="Draft stays mounted"></section>';
 const html=renderAgentOrbit(badges,{panel,expanded:true});
 assert.match(html,/^<div class="agent-orbit-viewport" data-agent-view="workspace">/);
 assert.ok(html.includes(panel+'</div><span id="agent-transition-announcement"'),'the status is outside the inert canvas');
 assert.equal((html.match(/class="agent-orbit"/g)||[]).length,1);
 assert.equal((html.match(/class="hub-seal"/g)||[]).length,1);
 assert.equal((html.match(/class="staff-badge(?: is-working)?"/g)||[]).length,5);
 assert.match(renderAgentOrbit(badges,{panel}),/data-agent-view="roster"/);
});


test('connector geometry follows live badge bounds between the falcon and the compact rail',()=>{
 const geometry=orbitGeometry(),stages=['brief','research','qualification','outreach','comparison'];
 const attributes=()=>({values:{},setAttribute(key,value){this.values[key]=value;}});
 const routes=geometry.nodes.map((node,i)=>{const lines=Array.from({length:3},attributes),borders=Array.from({length:3},attributes),port=attributes();return{dataset:{role:String(i+1)},lines,borders,port,querySelectorAll:s=>s==='path'?lines:borders,querySelector:()=>port};});
 const svg={...attributes(),style:{},querySelectorAll:()=>routes};let dx=0,dy=0;
 const board={getBoundingClientRect:()=>({left:11,top:21,bottom:453}),querySelector:selector=>{
  if(selector==='.orbit-network')return svg;
  const stage=selector.match(/data-agent-stage="([^"]+)"/)?.[1],n=geometry.nodes[stages.indexOf(stage)];
  return n?{getBoundingClientRect:()=>({left:11+n.x+dx,top:21+n.y+dy,right:11+n.x+n.w+dx,bottom:21+n.y+n.h+dy,width:n.w,height:n.h})}:null;
 }};
 const feedback={style:{}};
 const frame={dataset:{agentView:'roster'},clientWidth:968,clientHeight:geometry.height,clientLeft:1,clientTop:1,getBoundingClientRect:()=>({left:10,top:20}),querySelector:s=>s==='.agent-orbit'?board:s==='.hub-transition-feedback'?feedback:null};
 const full=captureAgentNetwork(frame);syncAgentNetwork(frame);
 assert.equal(feedback.style.top,`${geometry.centerY}px`);assert.equal(feedback.style.transform,'translate(-50%,-50%) scale(1)');
 assert.equal(svg.values.viewBox,`0 0 968 ${geometry.height}`);assert.equal(svg.style.left,'0px');
 const initial=routes[0].lines[0].values.d;
 assert.equal(new Set(routes[0].lines.map(line=>line.values.d)).size,1,'light, aura and base share one live route');
 frame.dataset.agentView='workspace';const compact=captureAgentNetwork(frame);dx=37;dy=-18;
 syncAgentNetwork(frame,{from:full,to:compact,progress:.5});
 assert.notEqual(routes[0].lines[0].values.d,initial);
 assert.equal(Number(routes[0].borders[0].values.x),geometry.nodes[0].x+37);
 assert.equal(Number(routes[0].port.values.x)+1.8,geometry.nodes[0].cx+37,'the port follows the moving badge');
 syncAgentNetwork(frame);assert.match(routes[0].lines[0].values.d,new RegExp(`^M484 ${compact.starts[0].y} `));
 frame.clientWidth=726;syncAgentNetwork(frame);
 assert.equal(feedback.style.top,`${geometry.centerY*.75}px`);assert.equal(feedback.style.transform,'translate(-50%,-50%) scale(0.75)','feedback stays aligned at narrower desktop widths');
});

test('the transition has one falcon ring and keeps the original five routes',()=>{
 const html=renderAgentOrbit(agentPortfolio([]).map(a=>renderAgentBadge(a)));
 assert.equal((html.match(/class="hub-transition-ring"/g)||[]).length,1);
 assert.ok(html.indexOf('class="hub-transition-feedback"')<html.indexOf('class="agent-orbit"'),'feedback outlives the seal fade');
 assert.match(html,/class="hub-transition-feedback"[^>]*aria-hidden="true" hidden/);
 assert.match(html,/<span id="agent-transition-announcement" class="sr-only" role="status" aria-live="polite" aria-atomic="true"><\/span>$/);
 assert.equal((html.match(/class="hub-destination-layer"/g)||[]).length,1);
 assert.ok(html.indexOf('class="hub-destination-layer"')<html.indexOf('class="hub-seal"'),'the destination layer sits inside the circle, underneath the falcon');
 assert.equal((html.match(/class="orbit-route"/g)||[]).length,5);
 assert.ok(html.indexOf('class="orbit-network"')<html.indexOf('class="orbit-layer"'),'the live network is independent of the falcon fade');
});


test('both handoff badges retain hover lighting while only one connector is focused',()=>{
 const toggleSet=()=>{const values=new Set();return{values,toggle(key,on){on?values.add(key):values.delete(key);}};};
 const stages=['brief','research','qualification','outreach','comparison'];
 const badges=stages.map(stage=>({dataset:{agentStage:stage},classList:toggleSet()}));
 const routes=stages.map((_,i)=>({dataset:{role:String(i+1)},classList:toggleSet()}));
 const board={classList:toggleSet(),style:{setProperty(){}},querySelectorAll:selector=>selector==='.staff-badge'?badges:routes};
 const frame={dataset:{agentMotion:'returning'},querySelector:()=>board};
 const lit=()=>badges.filter(b=>b.classList.values.has('is-transfer-active')).map(b=>b.dataset.agentStage);
 for(const source of stages)for(const destination of stages){
  frame.dataset.transferSource=source;frame.dataset.transferDestination=destination;
  for(const focused of [source,null,destination]){
   focusAgentNetwork(frame,focused);
   assert.deepEqual(lit(),stages.filter(stage=>stage===source||stage===destination));
   assert.equal(routes.filter(route=>route.classList.values.has('is-focused')).length,focused?1:0);
  }
 }
 // First opening and return to the board have only one participant.
 frame.dataset.transferSource='none';frame.dataset.transferDestination='research';focusAgentNetwork(frame,null);assert.deepEqual(lit(),['research']);
 frame.dataset.transferSource='brief';frame.dataset.transferDestination='none';focusAgentNetwork(frame,null);assert.deepEqual(lit(),['brief']);
 delete frame.dataset.agentMotion;focusAgentNetwork(frame,'research');assert.deepEqual(lit(),[]);
});
