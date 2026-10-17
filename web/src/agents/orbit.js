import {AGENT_DISPLAY_ORDER} from './badges.js?v=20261017-command-final';
// Final Compact placement with one live badge set and one connected falcon seal.
const width=968,scale=1.4;
const stages=['brief','research','qualification','outreach','comparison'];
const colors=stages.map(stage=>`var(--role-${stage})`);
// Reading order is presentation only; specialist identities and case workflow stay unchanged.
const readingOrder=AGENT_DISPLAY_ORDER.map(stage=>stages.indexOf(stage));
export function orbitGeometry(){
 const w=156*scale,h=108*scale;
 const anchors=[[.17,12],[.5,12],[.277,310],[.83,12],[.723,310]];
 const nodes=anchors.map(([x,y],i)=>({i,x:x*width-w/2,y,w,h,cx:x*width,cy:y+h/2}));
 const height=nodes[2].y+h+12;
 return{nodes,hubSize:144,centerY:262.6,height};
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
 return `<div class="orbit-layer" data-orbit-layout="compact"><svg class="orbit-network" viewBox="0 0 ${width} ${height}" aria-hidden="true">${drawing}</svg><div class="team-center" style="left:${(width-hubSize)/2}px;top:${centerY-hubSize/2}px;width:${hubSize}px;height:${hubSize}px" aria-hidden="true"><span class="hub-seal"></span><span class="team-word">Saqr</span><small>Sourcing team</small></div></div>`;
}
export function renderAgentOrbit(badges){
 const geometry=orbitGeometry();
 return `<div class="agent-orbit-viewport"><div class="agent-orbit" style="--orbit-height:${geometry.height}px">${renderLayer()}<div class="staff-grid">${readingOrder.map(i=>`<div class="orbit-node" style="--node-x:${geometry.nodes[i].x}px;--node-y:${geometry.nodes[i].y}px">${badges[i]}</div>`).join('')}</div></div></div>`;
}
export function mountAgentOrbit(scope){
 const viewport=scope.querySelector('.agent-orbit-viewport');
 if(!viewport)return ()=>{};
 const board=viewport.querySelector('.agent-orbit');
 const observer=new ResizeObserver(()=>board.style.setProperty('--orbit-scale',String(viewport.clientWidth/width)));
 observer.observe(viewport);
 const focusRole=stage=>{
  const role=stages.indexOf(stage)+1;board.classList.toggle('has-focus',role>0);
  if(role)board.style.setProperty('--active-color',colors[role-1]);
  for(const el of board.querySelectorAll('.orbit-route'))el.classList.toggle('is-focused',role>0&&(Number(el.dataset.role)===role));
 };
 let hovered=board.querySelector('.staff-badge:hover')?.dataset.agentStage;
 let focused=board.querySelector('.staff-badge:focus-within')?.dataset.agentStage;
 const selected=board.querySelector('.staff-badge:has(.badge-launch[aria-expanded=true])')?.dataset.agentStage;
 const enter=event=>{
  const stage=event.target.closest('.staff-badge')?.dataset.agentStage;
  if(event.type==='focusin')focused=stage;else hovered=stage;
  focusRole(hovered||focused||selected);
 };
 const leave=event=>{
  const stage=event.relatedTarget?.closest?.('.staff-badge')?.dataset.agentStage;
  if(event.type==='focusout')focused=stage;else hovered=stage;
  focusRole(hovered||focused||selected);
 };
 for(const name of ['pointerover','focusin'])board.addEventListener(name,enter);
 for(const name of ['pointerout','focusout'])board.addEventListener(name,leave);
 focusRole(hovered||focused||selected);
 return()=>{
  observer.disconnect();
  for(const name of ['pointerover','focusin'])board.removeEventListener(name,enter);
  for(const name of ['pointerout','focusout'])board.removeEventListener(name,leave);
 };
}
