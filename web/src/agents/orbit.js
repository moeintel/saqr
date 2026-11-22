import {ROLE_ROSTER,ownerOf} from './roles.js';
// Compact Signature: one wide Lead beside the seal, three equal specialists below.
// Reserve 8px at either edge and two 24px gaps before limiting card growth.
const width=968,scale=1.4,hubSize=144,portGap=5,maxCardScale=(width-16-48)/(3*156);
const stages=ROLE_ROSTER.map(role=>role.stage);
const canonicalStage=stage=>ROLE_ROSTER.find(role=>role.role===ownerOf(stage))?.stage;
const colors=stages.map(stage=>`var(--role-${stage})`);
// Reading order is presentation only; specialist identities and case workflow stay unchanged.
const readingOrder=stages.map((_,index)=>index);
export function orbitGeometry(cardScale=scale,density=1){
 cardScale=Math.min(cardScale,maxCardScale);
 const w=156*cardScale,h=108*cardScale*density,leadWidth=324*cardScale;
 // Spread the row only when larger reading sizes need its minimum 24px gaps.
 const step=Math.max(260,w+24),centers=[0,1,2].map(i=>8+w/2+i*step);
 const leadY=20*density,rowY=leadY+h+64*density,centerX=centers[0],centerY=leadY+h/2;
 const rects=[{x:centers[2]+w/2-leadWidth,y:leadY,w:leadWidth,h},...centers.map(cx=>({x:cx-w/2,y:rowY,w,h}))];
 const nodes=rects.map((node,i)=>({...node,i,cx:node.x+node.w/2,cy:node.y+node.h/2}));
 // Balance the rail between the Lead bottom and the three equal top ports.
 const railY=(leadY+h+rowY-portGap*density)/2;
 return{nodes,hubSize:hubSize*density,centerX,centerY,railY,height:rowY+h+24*density,cardScale,density};
}
function cardPort(rect,index,padding){
 return index===0?{x:rect.x-padding,y:rect.y+rect.h/2}:{x:rect.x+rect.w/2,y:rect.y-padding};
}
const geometryFor=viewport=>orbitGeometry(Number(viewport.querySelector('.agent-orbit')?.dataset?.orbitCardScale)||scale,viewport.dataset?.agentLayout==='persistent'?.8:1);
function sealStarts(center,radius){
 return stages.map((_,i)=>i===0?{x:center.x+radius,y:center.y}:{x:center.x,y:center.y+radius});
}
const routePoints=(p,q,index,railY)=>index===0?[p,p,q,q]:[p,{x:p.x,y:railY},{x:q.x,y:railY},q];
const routePath=points=>points.map((p,i)=>`${i?'L':'M'}${p.x} ${p.y}`).join(' ');
function renderLayer(geometry){
 const {nodes,height,centerX,centerY,hubSize,railY}=geometry,center={x:centerX,y:centerY};
 const starts=sealStarts(center,hubSize/2),drawing=nodes.map(n=>{
  const p=starts[n.i],q=cardPort(n,n.i,portGap*(n.i?geometry.density:1)),path=routePath(routePoints(p,q,n.i,railY));
  const route=`data-role="${n.i+1}" style="--route-color:${colors[n.i]}"`;
  const border=kind=>`<rect class="badge-border ${kind}" x="${n.x}" y="${n.y}" width="${n.w}" height="${n.h}" rx="${10*scale}"/>`;
  return `<g class="orbit-route" ${route}><path class="connection" d="${path}"/><path class="connection-glow" d="${path}"/><path class="connection-light" d="${path}"/>${['connection','connection-glow','connection-light'].map(border).join('')}<rect class="port" x="${q.x-1.8}" y="${q.y-1.8}" width="3.6" height="3.6" transform="rotate(45 ${q.x} ${q.y})"/></g>`;
 }).join('');
 return `<svg class="orbit-network" viewBox="0 0 ${width} ${height}" preserveAspectRatio="none" aria-hidden="true">${drawing}</svg><div class="orbit-layer" data-orbit-layout="compact"><div class="team-center" style="left:${centerX-hubSize/2}px;top:${centerY-hubSize/2}px;width:${hubSize}px;height:${hubSize}px" aria-hidden="true"><span class="hub-destination-layer"></span><span class="hub-seal"></span><span class="team-word">Saqr</span></div></div>`;
}
export function renderAgentOrbit(badges,{panel='',expanded=false,persistent=false}={}){
 const geometry=orbitGeometry(scale,persistent?.8:1);
 // Feedback outlives both the seal fade and panel replacement during the handoff.
 const feedback=`<div class="hub-transition-feedback" style="left:${geometry.centerX}px;top:${geometry.centerY}px;width:${geometry.hubSize}px;height:${geometry.hubSize}px" aria-hidden="true" hidden><svg class="hub-transition-ring" viewBox="0 0 100 100" fill="none"><circle class="hub-ring-track" cx="50" cy="50" r="47"/><circle class="hub-ring-arc" cx="50" cy="50" r="47"/></svg><span class="hub-transition-label"></span></div>`;
 return `<div class="agent-orbit-viewport" ${persistent?'data-agent-layout="persistent" ':''}data-agent-view="${expanded&&!persistent?'workspace':'roster'}">${feedback}<div class="agent-orbit" style="--orbit-height:${geometry.height}px;--orbit-density:${geometry.density}">${renderLayer(geometry)}<div class="staff-grid">${readingOrder.map(i=>`<div class="orbit-node" style="--node-x:${geometry.nodes[i].x}px;--node-y:${geometry.nodes[i].y}px;--node-width:${geometry.nodes[i].w}px">${badges[i]}</div>`).join('')}</div></div>${panel}</div><span id="agent-transition-announcement" class="sr-only" role="status" aria-live="polite" aria-atomic="true"></span>`;
}
// The same four routes follow the live badge bounds in both canvas layouts.
export function captureAgentNetwork(viewport) {
 const board=viewport.querySelector('.agent-orbit'),bounds=viewport.getBoundingClientRect();
 const fit=bounds.width/viewport.clientWidth||1;
 const origin={x:bounds.left+(viewport.clientLeft||0)*fit,y:bounds.top+(viewport.clientTop||0)*fit};
 const zoom=viewport.clientWidth/width,geometry=geometryFor(viewport),{hubSize,centerX,centerY}=geometry;
 const center={x:centerX*zoom,y:centerY*zoom},radius=hubSize*zoom/2;
 const rail=(board.getBoundingClientRect().bottom-origin.y)/fit-1;
 const view=viewport.dataset.agentView;
 const starts=sealStarts(center,radius).map(point=>view==='workspace'?{x:viewport.clientWidth/2,y:rail}:point);
 return{view,starts};
}
export function syncAgentNetwork(viewport,motion=null) {
 const board=viewport?.querySelector('.agent-orbit'),svg=board?.querySelector('.orbit-network');
 if(!svg)return;
 const bounds=viewport.getBoundingClientRect(),boardBounds=board.getBoundingClientRect();
 const fit=bounds.width/viewport.clientWidth||1;
 const ox=bounds.left+(viewport.clientLeft||0)*fit,oy=bounds.top+(viewport.clientTop||0)*fit;
 svg.style.left=`${(ox-boardBounds.left)/fit}px`;svg.style.top=`${(oy-boardBounds.top)/fit}px`;
 svg.style.width=`${viewport.clientWidth}px`;svg.style.height=`${viewport.clientHeight}px`;
 svg.setAttribute('viewBox',`0 0 ${viewport.clientWidth} ${viewport.clientHeight}`);
 const from=motion?.from||captureAgentNetwork(viewport),to=motion?.to||from,t=motion?.progress??1;
 const mix=(a,b)=>a+(b-a)*t,point=(a,b)=>({x:mix(a.x,b.x),y:mix(a.y,b.y)});
 const geometry=geometryFor(viewport);
 const roster=mix(from.view==='roster'?1:0,to.view==='roster'?1:0),zoom=viewport.clientWidth/width;
 const feedback=viewport.querySelector('.hub-transition-feedback');
 if(feedback){
  feedback.style.left=`${geometry.centerX*zoom}px`;feedback.style.top=`${geometry.centerY*zoom}px`;feedback.style.transform=`translate(-50%,-50%) scale(${zoom})`;
  feedback.style.setProperty('--opening-space-left',`${geometry.centerX}px`);
  feedback.style.setProperty('--opening-space-right',`${width-geometry.centerX}px`);
 }
 for(const route of svg.querySelectorAll('.orbit-route')) {
  const i=Number(route.dataset.role)-1,badge=board.querySelector(`.staff-badge[data-agent-stage="${stages[i]}"]`);
  if(!badge)continue;
  const measured=badge.getBoundingClientRect(),p=point(from.starts[i],to.starts[i]);
  // Native bounds are screen pixels; the SVG and its paths use authored page units.
  const rect={left:(measured.left-ox)/fit,top:(measured.top-oy)/fit,width:measured.width/fit,height:measured.height/fit};
  const compact={x:rect.left+rect.width/2,y:rect.top+rect.height+3};
  const full=cardPort({x:rect.left,y:rect.top,w:rect.width,h:rect.height},i,portGap*zoom*(i?geometry.density:1));
  const q={x:compact.x+(full.x-compact.x)*roster,y:compact.y+(full.y-compact.y)*roster};
  // Flatten the two elbows as the board folds into the existing workspace rail.
  const points=routePoints(p,q,i,geometry.railY*zoom).map((bend,j)=>{
   const straight={x:p.x+(q.x-p.x)*j/3,y:p.y+(q.y-p.y)*j/3};
   return{x:straight.x+(bend.x-straight.x)*roster,y:straight.y+(bend.y-straight.y)*roster};
  });
  const path=routePath(points);
  for(const line of route.querySelectorAll('path'))line.setAttribute('d',path);
  for(const border of route.querySelectorAll('.badge-border'))for(const [key,value]of Object.entries({x:rect.left,y:rect.top,width:rect.width,height:rect.height,rx:10*zoom}))border.setAttribute(key,String(value));
  const port=route.querySelector('.port');port.setAttribute('x',String(q.x-1.8));port.setAttribute('y',String(q.y-1.8));port.setAttribute('transform',`rotate(45 ${q.x} ${q.y})`);
 }
}
export function focusAgentNetwork(viewport,stage) {
 const board=viewport.querySelector('.agent-orbit'),role=stages.indexOf(canonicalStage(stage))+1;
 board.classList.toggle('has-focus',role>0);
 if(role)board.style.setProperty('--active-color',colors[role-1]);
 for(const route of board.querySelectorAll('.orbit-route'))route.classList.toggle('is-focused',role>0&&Number(route.dataset.role)===role);
 const participants=[viewport.dataset?.transferSource,viewport.dataset?.transferDestination].map(canonicalStage);
 for(const badge of board.querySelectorAll('.staff-badge'))badge.classList.toggle('is-transfer-active',Boolean(viewport.dataset?.agentMotion)&&participants.includes(badge.dataset.agentStage));
}
// Align the case frame to the fleet and fit whole rows without internal scrolling.
export function fitCommandCasePreview(viewport){
 const entry=viewport.closest?.('.command-entry'),rail=entry?.querySelector?.('.command-case-rail'),body=entry?.querySelector?.('.command-case-body');
 if(!rail||!body||entry.closest?.('.command-home')?.dataset.searchActive==='true')return;
 const list=rail.querySelector('.command-current-list'),footer=rail.querySelector('footer');
 if(!list||!footer)return;
 const anchors=[...viewport.querySelectorAll('.staff-badge')];
 if(viewport.dataset.agentView==='workspace')anchors.push(viewport.querySelector('.command-agent-panel'));
 const bounds=anchors.filter(Boolean).map(node=>node.getBoundingClientRect());
 if(!bounds.length)return;
 const top=Math.min(...bounds.map(rect=>rect.top)),bottom=Math.max(...bounds.map(rect=>rect.bottom));
 const zoom=body.currentCSSZoom||1;
 const offset=Number.parseFloat(body.style.getPropertyValue('--case-frame-offset'))||0;
 const naturalTop=body.getBoundingClientRect().top-offset*zoom;
 body.style.setProperty('--case-frame-offset',`${(top-naturalTop)/zoom}px`);
 // An open conversation can grow indefinitely; the case rail stays compact.
 body.style.setProperty('--case-frame-height',`${viewport.dataset.agentView==='workspace'?360:(bottom-top)/zoom}px`);
 const rows=[...list.querySelectorAll('.command-list-row')];
 list.style.flex='0 0 auto';
 rows.forEach(row=>{row.hidden=false;});
 const heights=rows.map(row=>row.getBoundingClientRect().height);
 let cursor=list.getBoundingClientRect().top;
 const available=rail.getBoundingClientRect().bottom-footer.getBoundingClientRect().height;
 let full=false;
 rows.forEach((row,index)=>{
  full=full||cursor+heights[index]>available;
  if(full&&row.contains(entry.ownerDocument?.activeElement))footer.querySelector('button')?.focus({preventScroll:true});
  row.hidden=full;
  if(!full)cursor+=heights[index];
 });
 list.style.flex='';
}
// Headings share an edge; the buyer surface shares the Lead's top and fleet bottom.
export function fitCommandBuyerActions(viewport){
 const entry=viewport.closest?.('.command-entry'),body=entry?.querySelector?.('.command-buyer-list');
 if(body?.dataset?.totalActions===undefined)return;
 const rail=entry.querySelector('.command-buyer-actions'),surface=entry.querySelector('.command-buyer-body');
 if(!rail||!surface)return;
 // Scale the authored card as a unit rather than squeezing its controls and rows.
 const railZoom=rail.currentCSSZoom||1,availableWidth=rail.getBoundingClientRect().width/railZoom||rail.clientWidth;
 if(availableWidth&&surface.offsetWidth)surface.style.setProperty('--buyer-scale',String(availableWidth/surface.offsetWidth));
 if(entry.closest?.('.command-home')?.dataset.searchActive==='true')return;
 const badges=[...viewport.querySelectorAll('.staff-badge')],bottoms=badges.map(node=>node.getBoundingClientRect().bottom).filter(Number.isFinite);
 if(!bottoms.length)return;
 const rows=[...body.querySelectorAll('.command-buyer-row')],count=surface.querySelector('[data-buyer-count]');
 const zoom=body.currentCSSZoom||1;
 const lead=badges.find(node=>node.dataset.agentStage==='brief');
 if(lead){
  const offset=Number.parseFloat(surface.style.getPropertyValue('--buyer-body-offset'))||0;
  const naturalTop=surface.getBoundingClientRect().top-offset*zoom;
  surface.style.setProperty('--buyer-body-offset',`${Math.max(0,(lead.getBoundingClientRect().top-naturalTop)/zoom)}px`);
 }
 rail.style.setProperty('--buyer-panel-height',`${Math.max(0,(Math.max(...bottoms)-rail.getBoundingClientRect().top)/railZoom)}px`);
 if(!rows.length||!count)return;
 rows.forEach(row=>{row.hidden=false;});
 const total=Number(body.dataset.totalActions),edge=surface.getBoundingClientRect().bottom-1;
 const footer=surface.querySelector('.command-buyer-footer');
 const allowance=edge-footer.getBoundingClientRect().height;
 count.hidden=total===rows.length&&rows.at(-1).getBoundingClientRect().bottom<=allowance;
 let cursor=rows[0].getBoundingClientRect().top,visible=0,full=false;
 for(const row of rows){
  full=full||cursor+row.getBoundingClientRect().height>allowance;
  if(full&&row.contains(entry.ownerDocument?.activeElement))entry.querySelector('[data-action="all-cases"]')?.focus({preventScroll:true});
  row.hidden=full;
  if(!full){cursor+=row.getBoundingClientRect().height;visible++;}
 }
 count.textContent=`${visible} of ${total} actions`;
}
export function layoutAgentOrbit(viewport){
 const board=viewport?.querySelector('.agent-orbit');
 if(!board||!viewport.clientWidth)return;
 // Equal half-perimeters start together at the top centre and meet at the bottom.
 // Reuse the canvas resize lifecycle so the outline follows growing workspace content.
 const workspace=viewport.closest?.('.command-home')?.querySelector?.('.command-agent-panel')||viewport.querySelector('.command-agent-panel');
 const panel=workspace?.querySelector?.('.command-workspace-body')||workspace;
 if(panel?.clientWidth>14&&panel.clientHeight>14){
  const mid=panel.clientWidth/2,bottom=panel.clientHeight-1;
  for(const path of panel.querySelectorAll('.agent-panel-outline-light')){
   const left=path.dataset.outlineSide==='left',edge=left?1:panel.clientWidth-1,corner=edge+(left?6:-6);
   path.setAttribute('d',`M${mid} 1 H${corner} Q${edge} 1 ${edge} 7 V${bottom-6} Q${edge} ${bottom} ${corner} ${bottom} H${mid}`);
  }
 }
 const entry=viewport.closest?.('.command-entry');
 // Below the desktop fit, both columns and their gap contract together.
 if(entry?.clientWidth)entry.style.setProperty('--team-tools-scale',String(Math.min(1,entry.clientWidth/900)));
 const zoom=viewport.clientWidth/width;
 const reading=typeof document==='undefined'?0:Number.parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--reading-step'))||0;
 // Keep badge text readable at smaller desktop widths and honor saved reading size.
 const geometry=orbitGeometry(scale*Math.max(1,1/zoom)*(1+reading/20),viewport.dataset?.agentLayout==='persistent'?.8:1),cardScale=geometry.cardScale;
 board.style.setProperty('--orbit-scale',String(zoom));board.style.setProperty('--orbit-density',String(geometry.density));board.style.setProperty('--badge-scale',String(cardScale));board.style.setProperty('--orbit-height',`${geometry.height}px`);
 if(board.dataset)board.dataset.orbitCardScale=String(cardScale);
 for(const [i,node] of [...board.querySelectorAll('.orbit-node')].entries()){
  const point=geometry.nodes[i];if(!point)continue;
  node.style?.setProperty('--node-x',`${point.x}px`);node.style?.setProperty('--node-y',`${point.y}px`);
  node.style?.setProperty('--node-width',`${point.w}px`);
 }
 const center=board.querySelector('.team-center');if(center?.style){center.style.left=`${geometry.centerX-geometry.hubSize/2}px`;center.style.top=`${geometry.centerY-geometry.hubSize/2}px`;center.style.width=`${geometry.hubSize}px`;center.style.height=`${geometry.hubSize}px`;}
 syncAgentNetwork(viewport);
 fitCommandCasePreview(viewport);
 fitCommandBuyerActions(viewport);
}
export function mountAgentOrbit(scope){
 const viewport=scope.querySelector('.agent-orbit-viewport');
 if(!viewport)return ()=>{};
 const board=viewport.querySelector('.agent-orbit');
 const layout=()=>{if(!viewport.dataset?.agentMotion)layoutAgentOrbit(viewport);};
 const observer=new ResizeObserver(layout);
 const layoutObserver=typeof document==='undefined'?null:new MutationObserver(layout);
 layoutObserver?.observe(document.documentElement,{attributes:true,attributeFilter:['data-text-scale']});
 // A resize deferred during motion must still settle after the handoff.
 layoutObserver?.observe(viewport,{attributes:true,attributeFilter:['data-agent-motion']});
 observer.observe(viewport);
 // The workspace is a sibling and may be replaced when another role opens.
 // Its containing scope remains stable and reports subsequent height changes.
 if(viewport.dataset?.agentLayout==='persistent')observer.observe(scope);
 const caseRail=viewport.closest?.('.command-entry')?.querySelector?.('.command-case-rail');
 if(caseRail)observer.observe(caseRail);
 const buyerRail=viewport.closest?.('.command-entry')?.querySelector?.('.command-buyer-actions');
 if(buyerRail)observer.observe(buyerRail);
 const focusRole=stage=>{
  const forced=viewport.dataset?.agentMotion?viewport.dataset.transferAgent:null;
  focusAgentNetwork(viewport,forced==='none'?null:forced||stage);
 };
 let hovered=board.querySelector('.staff-badge:hover')?.dataset.agentStage;
 let focused=board.querySelector('.staff-badge:focus-within')?.dataset.agentStage;
 const selected=()=>board.querySelector('.staff-badge:has(.badge-launch[aria-current=true])')?.dataset.agentStage;
 const syncSelection=()=>focusRole(hovered||focused||selected());
 const selectionObserver=new MutationObserver(syncSelection);
 selectionObserver.observe(board,{attributes:true,attributeFilter:['aria-current'],subtree:true});
 const enter=event=>{
  const stage=event.target.closest('.staff-badge')?.dataset.agentStage;
  if(event.type==='focusin')focused=stage;else hovered=stage;
  syncSelection();
 };
 const leave=event=>{
  const stage=event.relatedTarget?.closest?.('.staff-badge')?.dataset.agentStage;
  if(event.type==='focusout')focused=stage;else hovered=stage;
  syncSelection();
 };
 for(const name of ['pointerover','focusin'])board.addEventListener(name,enter);
 for(const name of ['pointerout','focusout'])board.addEventListener(name,leave);
 syncSelection();
 return()=>{
  observer.disconnect();
  layoutObserver?.disconnect();
  selectionObserver.disconnect();
  for(const name of ['pointerover','focusin'])board.removeEventListener(name,enter);
  for(const name of ['pointerout','focusout'])board.removeEventListener(name,leave);
 };
}
