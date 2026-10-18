import {AGENT_DISPLAY_ORDER} from './badges.js?v=20261017-command-final';
// Final Compact placement with one live badge set and one connected falcon seal.
const width=968,scale=1.4;
const stages=['brief','research','qualification','outreach','comparison'];
const colors=stages.map(stage=>`var(--role-${stage})`);
// Reading order is presentation only; specialist identities and case workflow stay unchanged.
const readingOrder=AGENT_DISPLAY_ORDER.map(stage=>stages.indexOf(stage));
export function orbitGeometry(){
 const w=156*scale,h=108*scale;
 const anchors=[[.17,12],[.5,12],[.277,280.64],[.83,12],[.723,280.64]];
 const nodes=anchors.map(([x,y],i)=>({i,x:x*width-w/2,y,w,h,cx:x*width,cy:y+h/2}));
 const height=nodes[2].y+h+12;
 return{nodes,hubSize:99.2,centerY:247.92,height};
}
function renderLayer(){
 const {nodes,height,centerY,hubSize}=orbitGeometry(),radius=hubSize/2,cx=width/2,padding=5;
 // Straight branches meet the seal through small 45-degree chamfers.
 const angles=[-150,-90,145,-30,35],drawing=nodes.map(n=>{
  const angle=angles[n.i]*Math.PI/180,p={x:cx+Math.cos(angle)*radius,y:centerY+Math.sin(angle)*radius};
  const upper=n.i===0||n.i===1||n.i===3;
  const q=upper?{x:n.cx,y:n.y+n.h+padding}:{x:n.cx+(n.cx<cx?1:-1)*(n.w/2+padding),y:n.cy-22};
  const direction=q.x<p.x?-1:1,corner=Math.min(14,Math.abs(q.y-p.y)/2,Math.abs(q.x-p.x)/2);
  const path=n.i===1?`M${p.x} ${p.y} L${q.x} ${q.y}`:upper?`M${p.x} ${p.y} L${q.x-direction*corner} ${p.y} L${q.x} ${p.y-corner} L${q.x} ${q.y}`:`M${p.x} ${p.y} L${p.x} ${q.y-corner} L${p.x+direction*corner} ${q.y} L${q.x} ${q.y}`;
  const route=`data-role="${n.i+1}" style="--route-color:${colors[n.i]}"`;
  const border=kind=>`<rect class="badge-border ${kind}" x="${n.x}" y="${n.y}" width="${n.w}" height="${n.h}" rx="${10*scale}"/>`;
  return `<g class="orbit-route" ${route}><path class="connection" d="${path}"/><path class="connection-glow" d="${path}"/><path class="connection-light" d="${path}"/>${['connection','connection-glow','connection-light'].map(border).join('')}<rect class="port" x="${q.x-1.8}" y="${q.y-1.8}" width="3.6" height="3.6" transform="rotate(45 ${q.x} ${q.y})"/></g>`;
 }).join('');
 return `<svg class="orbit-network" viewBox="0 0 ${width} ${height}" preserveAspectRatio="none" aria-hidden="true">${drawing}</svg><div class="orbit-layer" data-orbit-layout="compact"><div class="team-center" style="left:${(width-hubSize)/2}px;top:${centerY-hubSize/2}px;width:${hubSize}px;height:${hubSize}px" aria-hidden="true"><span class="hub-destination-layer"></span><span class="hub-seal"></span><span class="team-word">Saqr</span></div></div>`;
}
export function renderAgentOrbit(badges,{panel='',expanded=false}={}){
 const geometry=orbitGeometry();
 // Feedback outlives both the seal fade and panel replacement during the handoff.
 const feedback=`<div class="hub-transition-feedback" style="top:${geometry.centerY}px;width:${geometry.hubSize}px;height:${geometry.hubSize}px" aria-hidden="true" hidden><svg class="hub-transition-ring" viewBox="0 0 100 100" fill="none"><circle class="hub-ring-track" cx="50" cy="50" r="47"/><circle class="hub-ring-arc" cx="50" cy="50" r="47"/></svg><span class="hub-transition-label"></span></div>`;
 return `<div class="agent-orbit-viewport" data-agent-view="${expanded?'workspace':'roster'}">${feedback}<div class="agent-orbit" style="--orbit-height:${geometry.height}px">${renderLayer()}<div class="staff-grid">${readingOrder.map(i=>`<div class="orbit-node" style="--node-x:${geometry.nodes[i].x}px;--node-y:${geometry.nodes[i].y}px">${badges[i]}</div>`).join('')}</div></div>${panel}</div><span id="agent-transition-announcement" class="sr-only" role="status" aria-live="polite" aria-atomic="true"></span>`;
}
// The same five routes follow the live badge bounds in both canvas layouts.
export function captureAgentNetwork(viewport) {
 const board=viewport.querySelector('.agent-orbit'),bounds=viewport.getBoundingClientRect();
 const origin={x:bounds.left+(viewport.clientLeft||0),y:bounds.top+(viewport.clientTop||0)};
 const zoom=viewport.clientWidth/width,{hubSize,centerY}=orbitGeometry();
 const center={x:viewport.clientWidth/2,y:centerY*zoom},radius=hubSize*zoom/2;
 const rail=board.getBoundingClientRect().bottom-origin.y-1;
 const view=viewport.dataset.agentView;
 const starts=[-150,-90,145,-30,35].map(angle=>view==='workspace'?{x:center.x,y:rail}:{x:center.x+Math.cos(angle*Math.PI/180)*radius,y:center.y+Math.sin(angle*Math.PI/180)*radius});
 return{view,starts};
}
export function syncAgentNetwork(viewport,motion=null) {
 const board=viewport?.querySelector('.agent-orbit'),svg=board?.querySelector('.orbit-network');
 if(!svg)return;
 const bounds=viewport.getBoundingClientRect(),boardBounds=board.getBoundingClientRect();
 const ox=bounds.left+(viewport.clientLeft||0),oy=bounds.top+(viewport.clientTop||0);
 svg.style.left=`${ox-boardBounds.left}px`;svg.style.top=`${oy-boardBounds.top}px`;
 svg.style.width=`${viewport.clientWidth}px`;svg.style.height=`${viewport.clientHeight}px`;
 svg.setAttribute('viewBox',`0 0 ${viewport.clientWidth} ${viewport.clientHeight}`);
 const from=motion?.from||captureAgentNetwork(viewport),to=motion?.to||from,t=motion?.progress??1;
 const mix=(a,b)=>a+(b-a)*t,point=(a,b)=>({x:mix(a.x,b.x),y:mix(a.y,b.y)});
 const roster=mix(from.view==='roster'?1:0,to.view==='roster'?1:0),zoom=viewport.clientWidth/width;
 const feedback=viewport.querySelector('.hub-transition-feedback');
 if(feedback){feedback.style.top=`${orbitGeometry().centerY*zoom}px`;feedback.style.transform=`translate(-50%,-50%) scale(${zoom})`;}
 for(const route of svg.querySelectorAll('.orbit-route')) {
  const i=Number(route.dataset.role)-1,badge=board.querySelector(`.staff-badge[data-agent-stage="${stages[i]}"]`);
  if(!badge)continue;
  const rect=badge.getBoundingClientRect(),p=point(from.starts[i],to.starts[i]);
  const compact={x:rect.left+rect.width/2-ox,y:rect.bottom-oy+3};
  const upper=i===0||i===1||i===3;
  const full=upper?{x:compact.x,y:rect.bottom-oy+5*zoom}:{x:(i===2?rect.right+5*zoom:rect.left-5*zoom)-ox,y:rect.top+rect.height/2-oy-22*zoom};
  const q={x:compact.x+(full.x-compact.x)*roster,y:compact.y+(full.y-compact.y)*roster};
  const direction=q.x<p.x?-1:1,corner=Math.min(14*zoom,Math.abs(q.y-p.y)/2,Math.abs(q.x-p.x)/2);
  const railPoints=[p,{x:q.x-direction*corner,y:p.y},{x:q.x,y:p.y-corner},q];
  const fullPoints=upper?railPoints:[p,{x:p.x,y:q.y-corner},{x:p.x+direction*corner,y:q.y},q];
  const points=railPoints.map((a,n)=>({x:a.x+(fullPoints[n].x-a.x)*roster,y:a.y+(fullPoints[n].y-a.y)*roster}));
  const path=points.map((v,n)=>`${n?'L':'M'}${v.x} ${v.y}`).join(' ');
  for(const line of route.querySelectorAll('path'))line.setAttribute('d',path);
  for(const border of route.querySelectorAll('.badge-border'))for(const [key,value]of Object.entries({x:rect.left-ox,y:rect.top-oy,width:rect.width,height:rect.height,rx:10*zoom}))border.setAttribute(key,String(value));
  const port=route.querySelector('.port');port.setAttribute('x',String(q.x-1.8));port.setAttribute('y',String(q.y-1.8));port.setAttribute('transform',`rotate(45 ${q.x} ${q.y})`);
 }
}
export function focusAgentNetwork(viewport,stage) {
 const board=viewport.querySelector('.agent-orbit'),role=stages.indexOf(stage)+1;
 board.classList.toggle('has-focus',role>0);
 if(role)board.style.setProperty('--active-color',colors[role-1]);
 for(const route of board.querySelectorAll('.orbit-route'))route.classList.toggle('is-focused',role>0&&Number(route.dataset.role)===role);
 const participants=[viewport.dataset?.transferSource,viewport.dataset?.transferDestination];
 for(const badge of board.querySelectorAll('.staff-badge'))badge.classList.toggle('is-transfer-active',Boolean(viewport.dataset?.agentMotion)&&participants.includes(badge.dataset.agentStage));
}
export function mountAgentOrbit(scope){
 const viewport=scope.querySelector('.agent-orbit-viewport');
 if(!viewport)return ()=>{};
 const board=viewport.querySelector('.agent-orbit');
 const observer=new ResizeObserver(()=>{board.style.setProperty('--orbit-scale',String(viewport.clientWidth/width));if(!viewport.dataset?.agentMotion)syncAgentNetwork(viewport);});
 observer.observe(viewport);
 const focusRole=stage=>{
  const forced=viewport.dataset?.agentMotion?viewport.dataset.transferAgent:null;
  focusAgentNetwork(viewport,forced==='none'?null:forced||stage);
 };
 let hovered=board.querySelector('.staff-badge:hover')?.dataset.agentStage;
 let focused=board.querySelector('.staff-badge:focus-within')?.dataset.agentStage;
 const selected=()=>board.querySelector('.staff-badge:has(.badge-launch[aria-expanded=true])')?.dataset.agentStage;
 const syncSelection=()=>focusRole(hovered||focused||selected());
 const selectionObserver=new MutationObserver(syncSelection);
 selectionObserver.observe(board,{attributes:true,attributeFilter:['aria-expanded'],subtree:true});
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
  selectionObserver.disconnect();
  for(const name of ['pointerover','focusin'])board.removeEventListener(name,enter);
  for(const name of ['pointerout','focusout'])board.removeEventListener(name,leave);
 };
}
