import test from 'node:test';
import assert from 'node:assert/strict';
import {fitCommandBuyerActions,fitCommandCasePreview,orbitGeometry,renderAgentOrbit,layoutAgentOrbit,mountAgentOrbit,captureAgentNetwork,syncAgentNetwork,focusAgentNetwork} from '../src/agents/orbit.js';
import {agentPortfolio,renderSourcingDesk} from '../src/cases/desk.js';
import {renderAgentBadge,badgeMetrics,badgeWork} from '../src/agents/badges.js';

test('workspace outline follows the framed body below its section heading and resizes symmetrically',()=>{
 const paths=['left','right'].map(side=>({dataset:{outlineSide:side},setAttribute(key,value){this[key]=value;}}));
 const panel={clientWidth:876,clientHeight:509,querySelectorAll:()=>paths};
 const board={dataset:{},style:{setProperty(){}},querySelector:()=>null,querySelectorAll:()=>[]};
 const workspace={clientWidth:1200,clientHeight:1600,querySelector:selector=>{assert.equal(selector,'.command-workspace-body');return panel;}};
 const frame={clientWidth:876,querySelector:selector=>selector==='.command-agent-panel'?workspace:board};
 for(const [width,height] of [[876,509],[340,620],[1100,940],[876,700]]){
  panel.clientWidth=width;panel.clientHeight=height;frame.clientWidth=width;layoutAgentOrbit(frame);
  const [left,right]=paths.map(p=>p.d.match(/[\d.]+/g).map(Number));
  assert.equal(left[0],width/2);assert.equal(left[1],1);assert.equal(left.at(-1),width/2);assert.equal(left[11],height-1);
  for(const x of [0,2,3,5,8,10,12])assert.equal(left[x]+right[x],width,'both strokes mirror around the panel centre');
  for(const y of [1,4,6,7,9,11])assert.equal(left[y],right[y],'both strokes traverse the same height');
  assert.equal(left[3],1);assert.equal(right[3],width-1,'edges stay inset by one pixel');
 }
});

test('Compact Signature has one broad Lead beside the falcon and three equal aligned specialists',()=>{
 const {nodes,centerX,centerY,hubSize,height}=orbitGeometry(),overlaps=(a,b)=>a.x<b.x+b.w&&b.x<a.x+a.w&&a.y<b.y+b.h&&b.y<a.y+a.h;
 assert.equal(nodes.length,4);assert.deepEqual(nodes.map(n=>n.i),[0,1,2,3]);
 assert.equal(hubSize,144,'the enlarged falcon uses one size for its circle, feedback and connector starts');
 assert.ok(nodes.every(n=>n.x>=0&&n.x+n.w<=968&&n.y>=0&&n.y+n.h<=height));
 const hub={x:centerX-hubSize/2,y:centerY-hubSize/2,w:hubSize,h:hubSize};
 for(const [i,node]of nodes.entries()){
  assert.ok(!overlaps(node,hub),`specialist ${i+1} clears the hub`);
  for(const other of nodes.slice(i+1))assert.ok(!overlaps(node,other),'specialist badges remain separate');
 }
 assert.equal(nodes[0].cy,centerY);assert.ok(nodes[0].x>hub.x+hub.w);
 assert.ok(nodes[0].w>2*nodes[1].w,'the Lead keeps the approved broad form');
 assert.equal(nodes[0].w,360*1.4*.9,'the Lead is ten percent narrower while the shared right edge stays fixed');
 assert.ok(nodes.slice(1).every(node=>node.y===nodes[1].y&&node.w===nodes[1].w&&node.h===nodes[1].h));
 assert.ok(nodes[1].y>nodes[0].y+nodes[0].h);
 assert.equal(nodes[1].cx,centerX);assert.equal(nodes[1].x,8,'the team starts at the left edge with room for its focus rim');
 assert.ok(Math.abs(nodes[3].x+nodes[3].w-nodes[0].x-nodes[0].w)<1e-9,'Lead and last specialist share the right edge');
 assert.ok(Math.abs((nodes[2].x-nodes[1].x)-(nodes[3].x-nodes[2].x))<1e-9);
});
test('native compact overview is twenty percent shorter with unchanged widths and clear card/hub bounds',()=>{
 for(const size of [1.4,1.74,2.3]){
  const before=orbitGeometry(size),after=orbitGeometry(size,.8);
  assert.ok(Math.abs(after.height/before.height-.8)<1e-12);
  assert.equal(after.hubSize,before.hubSize*.8);
  after.nodes.forEach((node,i)=>{const old=before.nodes[i];assert.equal(node.x,old.x);assert.equal(node.w,old.w);assert.ok(Math.abs(node.y-old.y*.8)<1e-10);assert.equal(node.h,old.h*.8);});
  const intersects=(a,b)=>a.x<b.x+b.w&&b.x<a.x+a.w&&a.y<b.y+b.h&&b.y<a.y+a.h;
  const hub={x:after.centerX-after.hubSize/2,y:after.centerY-after.hubSize/2,w:after.hubSize,h:after.hubSize};
  assert.ok(hub.y>=0);
  for(const [i,node] of after.nodes.entries()){assert.ok(!intersects(node,hub));assert.ok(node.y+node.h<=after.height);for(const other of after.nodes.slice(i+1))assert.ok(!intersects(node,other));}
 }
 const native=renderSourcingDesk([],{agent:'research'});assert.match(native,/--orbit-density:0.8/);
 assert.doesNotMatch(renderAgentOrbit(agentPortfolio([]).map(a=>renderAgentBadge(a))),/--orbit-density:0.8/);
});

test('final Compact has one live badge set and one connection per specialist',()=>{
 const html=renderAgentOrbit(agentPortfolio([]).map(a=>renderAgentBadge(a)));
 assert.equal((html.match(/class="staff-badge(?: is-working)?"/g)||[]).length,4);
 for(const control of ['badge-launch','badge-metrics','badge-work','badge-autonomy','avatar-edit-icon'])assert.equal((html.match(new RegExp(`class="${control}"`,'g'))||[]).length,4);
 assert.doesNotMatch(html,/<ellipse|orbit-spoke|orbit-track|data-agent-orbit-choice|Original Orbit|Compact Orbit/);
 assert.equal((html.match(/class="connection"/g)||[]).length,4);
 for(const route of html.matchAll(/<g class="orbit-route"[\s\S]*?<\/g>/g)){
  const paths=[...route[0].matchAll(/<path class="connection(?:-glow|-light)?" d="([^"]+)"/g)];
  assert.equal(paths.length,3,'each route has a base, a full-route aura and a fine highlight');
  assert.equal(new Set(paths.map(p=>p[1])).size,1,'the activation layers follow the existing route geometry');
  const start=paths[0][1].match(/^M([\d.-]+) ([\d.-]+)/),{hubSize,centerX,centerY}=orbitGeometry();
  assert.ok(Math.abs(Math.hypot(Number(start[1])-centerX,Number(start[2])-centerY)-hubSize/2)<1e-9,'every connector starts on the current circle edge');
  assert.doesNotMatch(paths[0][1],/[CQAS]/,'all routes use straight segments');
  assert.doesNotMatch(route[0],/connection-trail|connection-core|pathLength/,'no travelling capsule remains');
  const borders=[...route[0].matchAll(/<rect class="badge-border (connection(?:-glow|-light)?)" ([^>]+)\/>/g)];
  assert.deepEqual(borders.map(b=>b[1]),['connection','connection-glow','connection-light'],'each border uses the exact connector layers');
  assert.equal(new Set(borders.map(b=>b[2])).size,1,'all border layers share their badge geometry');
  const role=Number(route[0].match(/data-role="(\d+)"/)[1]),node=orbitGeometry().nodes[role-1];
  for(const [key,value] of Object.entries({x:node.x,y:node.y,width:node.w,height:node.h}))assert.ok(borders[0][2].includes(`${key}="${value}"`),'the SVG border follows its badge bounds');

 }
 for(let role=1;role<=4;role++)assert.equal((html.match(new RegExp(`class="orbit-route" data-role="${role}"`,'g'))||[]).length,1);
 assert.equal((html.match(/class="hub-seal"/g)||[]).length,1);
 assert.match(html,/<span class="team-word">Saqr<\/span>/);
 assert.doesNotMatch(html,/<small>Sourcing team<\/small>/,'the stacked caption moves to the navigation signature');
});

test('enlarged reading sizes preserve card separation and keep the full Signature in the frame',()=>{
 for(const requested of [1.4,1.6,1.8,2,2.6]){
  const {nodes,hubSize,centerX,centerY,height,railY}=orbitGeometry(requested);
  assert.ok(Math.abs((railY-nodes[0].y-nodes[0].h)-(nodes[1].y-5-railY))<1e-9,'the shared rail balances the clearance between card rows at every reading scale');
  assert.ok(nodes.every(node=>node.x>=0&&node.x+node.w<=968&&node.y+node.h<=height));
  assert.ok(centerX-hubSize/2>=0&&nodes[0].x>centerX+hubSize/2);
  assert.ok(nodes[1].y>centerY+hubSize/2);
  for(const [a,b] of [[nodes[1],nodes[2]],[nodes[2],nodes[3]]])assert.ok(b.x-a.x-a.w>=24-1e-9);
 }
});
test('Signature connectors land on the Lead left edge and specialist top edges without crossing cards',()=>{
 const {nodes}=orbitGeometry();
 const html=renderAgentOrbit(agentPortfolio([]).map(a=>renderAgentBadge(a)));
 for(const node of nodes){
  const route=html.match(new RegExp(`<g class="orbit-route" data-role="${node.i+1}"[\\s\\S]*?<\\/g>`))[0];
  const points=[...route.match(/<path class="connection" d="([^"]+)"/)[1].matchAll(/[ML]([\d.-]+) ([\d.-]+)/g)].map(p=>({x:Number(p[1]),y:Number(p[2])}));
  const endpoint=points.at(-1);
  if(node.i>0){
   const railY=orbitGeometry().railY;
   assert.equal(points[1].y,railY);assert.equal(points[2].y,railY);
   assert.ok(Math.abs(endpoint.y-railY-29.5)<1e-9,'all three branches have equal drops');
  }
  assert.ok(Math.abs(endpoint.x-(node.i===0?node.x-5:node.cx))<1e-9);
  assert.ok(Math.abs(endpoint.y-(node.i===0?node.cy:node.y-5))<1e-9);
  for(let i=1;i<points.length;i++){
   const a=points[i-1],b=points[i];assert.ok(a.x===b.x||a.y===b.y,'orthogonal connection');
   for(let t=0;t<=1;t+=.05){const x=a.x+(b.x-a.x)*t,y=a.y+(b.y-a.y)*t;assert.ok(!nodes.some(n=>x>n.x&&x<n.x+n.w&&y>n.y&&y<n.y+n.h),'route avoids every card');}
  }
 }
});
test('pointer exit restores the focused specialist color and cleanup removes the handlers',()=>{
 const listeners=new Map(),styles=new Map(),classes=new Set();
 const classList=set=>({toggle(name,on){if(on)set.add(name);else set.delete(name);}});
 const routes=Array.from({length:4},(_,i)=>({dataset:{role:String(i+1)},classes:new Set()}));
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
  assert.equal(styles.get('--active-color'),'var(--role-research)');
  listeners.get('pointerover')({type:'pointerover',target:badge('research')});
  assert.equal(styles.get('--active-color'),'var(--role-research)');
  listeners.get('pointerout')({type:'pointerout',relatedTarget:null});
  assert.equal(styles.get('--active-color'),'var(--role-research)');
  assert.ok(classes.has('has-focus'));
  assert.deepEqual(routes.filter(r=>r.classes.has('is-focused')).map(r=>r.dataset.role),['2']);
  listeners.get('pointerover')({type:'pointerover',target:{closest:()=>null}});
  assert.equal(styles.get('--active-color'),'var(--role-research)');
  listeners.get('focusout')({type:'focusout',relatedTarget:null});
  assert.ok(!classes.has('has-focus'));
  assert.ok(routes.every(r=>!r.classes.has('is-focused')));
  cleanup();assert.ok(disconnected);assert.equal(listeners.size,0);
 }finally{globalThis.ResizeObserver=previous;globalThis.MutationObserver=previousSelectionObserver;}
});
test('live selected specialist drives the falcon after tab changes, pointer exit and collapse',()=>{
 const listeners=new Map(),styles=new Map(),classes=new Set();
 let selected='comparison',selectionChanged,selectionDisconnected=false;
 const board={classList:{toggle(name,on){if(on)classes.add(name);else classes.delete(name);}},style:{setProperty:(name,value)=>styles.set(name,value)},querySelector:selector=>selector.includes('.badge-launch[aria-current=true]')&&selected?{dataset:{agentStage:selected}}:null,querySelectorAll:()=>[],addEventListener:(name,handler)=>listeners.set(name,handler),removeEventListener:()=>{}};
 const viewport={clientWidth:968,querySelector:()=>board},scope={querySelector:()=>viewport},previous=globalThis.ResizeObserver,previousSelectionObserver=globalThis.MutationObserver;
 globalThis.ResizeObserver=class{observe(){}disconnect(){}};
 globalThis.MutationObserver=class{constructor(callback){selectionChanged=callback;}observe(node,options){assert.equal(node,board);assert.deepEqual(options.attributeFilter,['aria-current']);assert.equal(options.subtree,true);}disconnect(){selectionDisconnected=true;}};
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
test('four-role badge order keeps steps, original role captions and actionable saved figures',()=>{
 const steps=['Lead','Explore','Engage','Compare'];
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


test('keyboard order follows Lead, intelligence tools and Engagement around the falcon',()=>{
 const {nodes,centerY}=orbitGeometry();
 assert.equal(nodes[0].cy,centerY);assert.ok(nodes.slice(1).every(node=>node.cy>centerY));
 assert.ok(nodes[1].cx<nodes[2].cx&&nodes[2].cx<nodes[3].cx);
 const html=renderAgentOrbit(agentPortfolio([]).map(a=>renderAgentBadge(a)));
 const keyboardOrder=[...html.matchAll(/class="staff-badge(?: is-working)?"[^>]*data-agent-stage="([^"]+)"/g)].map(m=>m[1]);
 assert.deepEqual(keyboardOrder,['brief','research','outreach','comparison']);
 assert.deepEqual([...html.matchAll(/<b>(\d\d)<\/b>/g)].map(m=>m[1]),['01','02','03','04']);
});


test('the orbit hosts the mounted specialist inside its own frame without duplicating badges or falcons',()=>{
 const badges=agentPortfolio([]).map(a=>renderAgentBadge(a));
 const panel='<section id="command-agent-panel"><input value="Draft stays mounted"></section>';
 const html=renderAgentOrbit(badges,{panel,expanded:true});
 assert.match(html,/^<div class="agent-orbit-viewport" data-agent-view="workspace">/);
 assert.ok(html.includes(panel+'</div><span id="agent-transition-announcement"'),'the status is outside the inert canvas');
 assert.equal((html.match(/class="agent-orbit"/g)||[]).length,1);
 assert.equal((html.match(/class="hub-seal"/g)||[]).length,1);
 assert.equal((html.match(/class="staff-badge(?: is-working)?"/g)||[]).length,4);
 assert.match(renderAgentOrbit(badges,{panel}),/data-agent-view="roster"/);
});


test('connector geometry follows live badge bounds between the falcon and the compact rail',()=>{
 const geometry=orbitGeometry(),stages=['brief','research','outreach','comparison'];
 const attributes=()=>({values:{},setAttribute(key,value){this.values[key]=value;}});
 const routes=geometry.nodes.map((node,i)=>{const lines=Array.from({length:3},attributes),borders=Array.from({length:3},attributes),port=attributes();return{dataset:{role:String(i+1)},lines,borders,port,querySelectorAll:s=>s==='path'?lines:borders,querySelector:()=>port};});
 const svg={...attributes(),style:{},querySelectorAll:()=>routes};let dx=0,dy=0,fit=1;
 const board={getBoundingClientRect:()=>({left:10+fit,top:20+fit,bottom:20+433*fit}),querySelector:selector=>{
  if(selector==='.orbit-network')return svg;
  const stage=selector.match(/data-agent-stage="([^"]+)"/)?.[1],n=geometry.nodes[stages.indexOf(stage)];
  return n?{getBoundingClientRect:()=>({left:10+(1+n.x+dx)*fit,top:20+(1+n.y+dy)*fit,right:10+(1+n.x+n.w+dx)*fit,bottom:20+(1+n.y+n.h+dy)*fit,width:n.w*fit,height:n.h*fit})}:null;
 }};
 const feedback={style:{setProperty(name,value){this[name]=value;}}};
 const frame={dataset:{agentView:'roster'},clientWidth:968,clientHeight:geometry.height,clientLeft:1,clientTop:1,getBoundingClientRect:()=>({left:10,top:20,width:frame.clientWidth*fit}),querySelector:s=>s==='.agent-orbit'?board:s==='.hub-transition-feedback'?feedback:null};
 const full=captureAgentNetwork(frame);syncAgentNetwork(frame);
 assert.equal(feedback.style.top,`${geometry.centerY}px`);assert.equal(feedback.style.transform,'translate(-50%,-50%) scale(1)');
 assert.equal(feedback.style.left,`${geometry.centerX}px`,'feedback follows the left-hand falcon');
 assert.equal(feedback.style['--opening-space-left'],`${geometry.centerX}px`);
 assert.equal(feedback.style['--opening-space-right'],`${968-geometry.centerX}px`,'single-line labels have the canvas space on both sides of the falcon');
 assert.equal(svg.values.viewBox,`0 0 968 ${geometry.height}`);assert.equal(svg.style.left,'0px');
 const initial=routes[0].lines[0].values.d;
 assert.equal(new Set(routes[0].lines.map(line=>line.values.d)).size,1,'light, aura and base share one live route');
 frame.dataset.agentView='workspace';const compact=captureAgentNetwork(frame);dx=37;dy=-18;
 syncAgentNetwork(frame,{from:full,to:compact,progress:.5});
 assert.notEqual(routes[0].lines[0].values.d,initial);
 assert.equal(Number(routes[0].borders[0].values.x),geometry.nodes[0].x+37);
 const movingLead=geometry.nodes[0];
 assert.equal(Number(routes[0].port.values.x)+1.8,(movingLead.cx+movingLead.x-5)/2+37,'the port follows the moving Lead between its full left edge and compact bottom edge');
 syncAgentNetwork(frame);assert.match(routes[0].lines[0].values.d,new RegExp(`^M484 ${compact.starts[0].y} `));
 frame.clientWidth=726;syncAgentNetwork(frame);
 assert.equal(feedback.style.top,`${geometry.centerY*.75}px`);assert.equal(feedback.style.transform,'translate(-50%,-50%) scale(0.75)','feedback stays aligned at narrower desktop widths');
 assert.equal(feedback.style.left,`${geometry.centerX*.75}px`);
 assert.equal(feedback.style['--opening-space-left'],`${geometry.centerX}px`,'label bounds use the same scaled coordinate space as the falcon');
 frame.clientWidth=968;frame.dataset.agentView='roster';dx=0;dy=0;syncAgentNetwork(frame);
 const numbers=path=>path.match(/-?\d+(?:\.\d+)?/g).map(Number);
 const paths=routes.map(route=>numbers(route.lines[0].values.d));
 for(const factor of [.6,.91,1.2,1]){
  fit=factor;syncAgentNetwork(frame);
  routes.forEach((route,i)=>{
   numbers(route.lines[0].values.d).forEach((value,j)=>assert.ok(Math.abs(value-paths[i][j])<1e-8,'page zoom leaves authored connector coordinates invariant'));
   for(const key of ['x','y','width','height'])assert.ok(Math.abs(Number(route.borders[0].values[key])-({x:geometry.nodes[i].x,y:geometry.nodes[i].y,width:geometry.nodes[i].w,height:geometry.nodes[i].h})[key])<1e-8);
  });
  frame.dataset.agentView='workspace';assert.ok(Math.abs(captureAgentNetwork(frame).starts[0].y-431)<1e-8);frame.dataset.agentView='roster';
 }

});

test('the transition has one falcon ring and keeps the four current routes',()=>{
 const html=renderAgentOrbit(agentPortfolio([]).map(a=>renderAgentBadge(a)));
 assert.equal((html.match(/class="hub-transition-ring"/g)||[]).length,1);
 assert.ok(html.indexOf('class="hub-transition-feedback"')<html.indexOf('class="agent-orbit"'),'feedback outlives the seal fade');
 assert.match(html,/class="hub-transition-feedback"[^>]*aria-hidden="true" hidden/);
 assert.match(html,/<span id="agent-transition-announcement" class="sr-only" role="status" aria-live="polite" aria-atomic="true"><\/span>$/);
 assert.equal((html.match(/class="hub-destination-layer"/g)||[]).length,1);
 assert.ok(html.indexOf('class="hub-destination-layer"')<html.indexOf('class="hub-seal"'),'the destination layer sits inside the circle, underneath the falcon');
 assert.equal((html.match(/class="orbit-route"/g)||[]).length,4);
 assert.ok(html.indexOf('class="orbit-network"')<html.indexOf('class="orbit-layer"'),'the live network is independent of the falcon fade');
});


test('both handoff badges retain hover lighting while only one connector is focused',()=>{
 const toggleSet=()=>{const values=new Set();return{values,toggle(key,on){on?values.add(key):values.delete(key);}};};
 const stages=['brief','research','outreach','comparison'];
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


test('a width change deferred during a handoff is applied when motion ends',()=>{
 const names=['document','getComputedStyle','ResizeObserver','MutationObserver'];
 const saved=Object.fromEntries(names.map(name=>[name,globalThis[name]]));
 const styles=new Map(),observers=[];let resize;
 const board={dataset:{},style:{setProperty:(key,value)=>styles.set(key,value)},classList:{toggle(){}},querySelector:()=>null,querySelectorAll:()=>[],addEventListener(){},removeEventListener(){}};
 const viewport={clientWidth:1100,dataset:{},querySelector:()=>board};
 globalThis.document={documentElement:{}};
 globalThis.getComputedStyle=()=>({getPropertyValue:()=> '0'});
 globalThis.ResizeObserver=class{constructor(callback){resize=callback;}observe(){resize();}disconnect(){}};
 globalThis.MutationObserver=class{constructor(callback){this.callback=callback;this.targets=[];observers.push(this);}observe(target){this.targets.push(target);}disconnect(){this.disconnected=true;}};
 try{
  const cleanup=mountAgentOrbit({querySelector:()=>viewport});
  assert.equal(Number(styles.get('--orbit-scale')),1100/968);
  viewport.dataset.agentMotion='returning';viewport.clientWidth=621;resize();
  assert.equal(Number(styles.get('--orbit-scale')),1100/968,'the running motion keeps its captured geometry');
  delete viewport.dataset.agentMotion;
  const observer=observers.find(item=>item.targets.includes(viewport));assert.ok(observer);
  observer.callback();
  assert.equal(Number(styles.get('--orbit-scale')),621/968,'the returned roster fits the narrower team column');
  cleanup();assert.ok(observers.every(item=>item.disconnected));
 }finally{for(const name of names){if(saved[name]===undefined)delete globalThis[name];else globalThis[name]=saved[name];}}
});

test('roster and expanded workspace keep the same tool column through resize and reading-size changes',()=>{
 const saved={document:globalThis.document,getComputedStyle:globalThis.getComputedStyle};
 const styles=new Map(),nodes=Array.from({length:4},()=>({style:{values:{},setProperty(key,value){this.values[key]=value;}}}));
 const board={dataset:{},style:{setProperty(){}},querySelector:()=>null,querySelectorAll:()=>nodes};
 const entry={clientWidth:1100,style:{setProperty:(key,value)=>styles.set(key,value)},getBoundingClientRect:()=>({top:100})};
 let top=132,reading=0;
 const viewport={clientWidth:836,dataset:{agentView:'roster'},querySelector:()=>board,closest:()=>entry,getBoundingClientRect:()=>({top})};
 globalThis.document={documentElement:{}};
 globalThis.getComputedStyle=()=>({getPropertyValue:()=>String(reading)});
 try{
  for(const view of ['roster','workspace'])for(const [width,step,offset,entryWidth,toolsScale] of [[836,0,32,1100,1],[637,4,45,901,1],[424,4,45,600,2/3],[248,0,32,351,.39],[836,0,32,1100,1]]){
   viewport.dataset.agentView=view;
   viewport.clientWidth=width;entry.clientWidth=entryWidth;reading=step;top=100+offset;layoutAgentOrbit(viewport);
   assert.equal(Number(styles.get('--team-tools-scale')),toolsScale,'the tools and gap contract together without growing above their desktop size');

  }
  const expandedStyles=[...styles];viewport.dataset.agentView='roster';layoutAgentOrbit(viewport);
  assert.deepEqual([...styles],expandedStyles,'returning to the roster does not move or resize the right column');
 }finally{for(const [name,value]of Object.entries(saved)){if(value===undefined)delete globalThis[name];else globalThis[name]=value;}}
});


test('case frame aligns both fleet edges, fits whole rows and restores them after resize',()=>{
 let fleetTop=80,fleetBottom=400,listTop=100,focused=false;
 const properties={},body={currentCSSZoom:1,style:{getPropertyValue:key=>properties[key],setProperty:(key,value)=>{properties[key]=value;}},getBoundingClientRect:()=>({top:50+(Number.parseFloat(properties['--case-frame-offset'])||0)*body.currentCSSZoom})};
 const rows=Array.from({length:6},()=>({hidden:false,getBoundingClientRect:()=>({height:70}),contains(node){return node===this;}}));
 const list={style:{},querySelectorAll:()=>rows,getBoundingClientRect:()=>({top:listTop})};
 const footer={getBoundingClientRect:()=>({height:32}),querySelector:()=>({focus(){focused=true;}})};
 const rail={querySelector:s=>s==='footer'?footer:list,getBoundingClientRect:()=>({bottom:frame.dataset.agentView==='workspace'?fleetTop+Number.parseFloat(properties['--case-frame-height'])-15:fleetBottom-15})};
 const entry={querySelector:s=>s==='.command-case-body'?body:rail,ownerDocument:{activeElement:null}};
 const frame={dataset:{agentView:'roster'},closest:()=>entry,querySelectorAll:()=>[{getBoundingClientRect:()=>({top:fleetTop,bottom:fleetBottom})}],querySelector:()=>({getBoundingClientRect:()=>({top:140,bottom:700})})};
 fitCommandCasePreview(frame);assert.deepEqual(rows.map(r=>r.hidden),[false,false,false,true,true,true]);
 assert.equal(properties['--case-frame-offset'],'30px');assert.equal(properties['--case-frame-height'],'320px');
 fitCommandCasePreview(frame);assert.equal(properties['--case-frame-offset'],'30px','repeat layout does not drift');
 fleetTop=90;fleetBottom=300;entry.ownerDocument.activeElement=rows[2];fitCommandCasePreview(frame);
 assert.deepEqual(rows.map(r=>r.hidden),[false,false,true,true,true,true]);assert.equal(focused,true);
 assert.equal(properties['--case-frame-offset'],'40px');assert.equal(properties['--case-frame-height'],'210px');
 listTop=200;fitCommandCasePreview(frame);assert.deepEqual(rows.map(r=>r.hidden),[true,true,true,true,true,true]);
 frame.dataset.agentView='workspace';fitCommandCasePreview(frame);assert.deepEqual(rows.map(r=>r.hidden),[false,false,true,true,true,true]);
 assert.equal(properties['--case-frame-height'],'360px','expanded workspace does not stretch the case rail');
 frame.dataset.agentView='roster';listTop=100;fleetBottom=400;fitCommandCasePreview(frame);assert.deepEqual(rows.map(r=>r.hidden),[false,false,false,true,true,true]);
 assert.equal(list.style.flex,'','natural-size measurement is cleared');
 body.currentCSSZoom=.5;
 fitCommandCasePreview(frame);
 assert.equal(properties['--case-frame-offset'],'80px');
 assert.equal(properties['--case-frame-height'],'620px');
 assert.equal(body.getBoundingClientRect().top,fleetTop);
});

test('buyer surface aligns to Lead and fleet edges without drift and fits complete rows through resizing',()=>{
 let top=50,bottom=400,total='9',searchActive='false',focused=0,rowHeight=61,height,offset=0,compositionScale=1;
 const rows=Array.from({length:6},(_,i)=>({hidden:false,contains(node){return node===this;},getBoundingClientRect:()=>({top:100+offset*body.currentCSSZoom+i*rowHeight,bottom:100+offset*body.currentCSSZoom+(i+1)*rowHeight,height:rowHeight})}));
 const count={hidden:false,textContent:'',getBoundingClientRect:()=>({height:24})};
 const rail={clientWidth:260,style:{setProperty:(key,value)=>{assert.equal(key,'--buyer-panel-height');height=value;}},getBoundingClientRect:()=>({top:20})};
 const surface={offsetWidth:260,style:{getPropertyValue:()=>String(offset),setProperty:(key,value)=>{if(key==='--buyer-scale')compositionScale=Number(value);else{assert.equal(key,'--buyer-body-offset');offset=parseFloat(value);}}},getBoundingClientRect:()=>({top:50+offset*body.currentCSSZoom,bottom}),querySelector:s=>s==='[data-buyer-count]'?count:{getBoundingClientRect:()=>({height:35})}};
 const body={dataset:{get totalActions(){return total;}},currentCSSZoom:1,querySelectorAll:()=>rows,querySelector:()=>count};
 const entry={ownerDocument:{activeElement:null},closest:()=>({dataset:{searchActive}}),querySelector:s=>s==='.command-buyer-list'?body:s==='.command-buyer-actions'?rail:s==='.command-buyer-body'?surface:{focus:o=>{assert.equal(o.preventScroll,true);focused++;}}};
 const frame={dataset:{agentView:'roster',agentLayout:'persistent'},closest:()=>entry,querySelectorAll:()=>[{dataset:{agentStage:'brief'},getBoundingClientRect:()=>({top,bottom})}]};
 fitCommandBuyerActions(frame);
 assert.equal(height,'380px');assert.deepEqual(rows.map(r=>r.hidden),[false,false,false,false,true,true]);assert.equal(count.textContent,'4 of 9 actions');
 entry.ownerDocument.activeElement=rows[2];bottom=280;fitCommandBuyerActions(frame);
 assert.equal(height,'260px');assert.deepEqual(rows.map(r=>r.hidden),[false,false,true,true,true,true]);assert.equal(focused,1);
 bottom=600;rowHeight=40;total='6';fitCommandBuyerActions(frame);
 assert.equal(height,'580px');assert.ok(rows.every(r=>!r.hidden));assert.equal(count.hidden,true);
 bottom=370;fitCommandBuyerActions(frame);assert.equal(rows.filter(r=>!r.hidden).length,5);assert.equal(count.hidden,false,'reserve the register footer before hiding the remainder count');
 for(const zoom of [1,.75,1.2,1]){
  body.currentCSSZoom=zoom;rail.clientWidth=260*zoom;top=80;fitCommandBuyerActions(frame);fitCommandBuyerActions(frame);
  assert.equal(surface.getBoundingClientRect().top,top,'repeat fitting and reading scales keep the surface on the Lead top');
  assert.equal(parseFloat(height)+20,bottom,'surface zoom never changes the outer fleet-height measurement');
  assert.equal(compositionScale,zoom,'the whole authored card follows its available column width');
  assert.ok(rows.filter(r=>!r.hidden).every(r=>r.getBoundingClientRect().bottom<bottom-35));
 }
 rail.getBoundingClientRect=()=>({top:20,width:260.25});fitCommandBuyerActions(frame);
 assert.equal(compositionScale,260.25/260,'fractional columns fit without rounding the card past their edge');
 rail.currentCSSZoom=.8;body.currentCSSZoom=.8;rail.getBoundingClientRect=()=>({top:20,width:208});fitCommandBuyerActions(frame);
 assert.equal(compositionScale,1,'an inherited workspace zoom is excluded from the local card fit');
 assert.equal(parseFloat(height)*.8+20,bottom);assert.equal(surface.getBoundingClientRect().top,top);
 rail.currentCSSZoom=1;
 searchActive='true';rows[0].hidden=true;rail.getBoundingClientRect=()=>({top:20,width:182});fitCommandBuyerActions(frame);
 assert.equal(rows[0].hidden,true);assert.equal(compositionScale,.7,'saved-search mode retains proportional fitting without clipping its result rows');
});
