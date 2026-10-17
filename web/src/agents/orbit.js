// One live badge set, two desktop placements, one connected falcon seal.
const width=968,scale=1.4;
const stages=['brief','research','qualification','outreach','comparison'];
const colors=stages.map(stage=>`var(--role-${stage})`);
// Reading order is presentation only; specialist identities and case workflow stay unchanged.
const readingOrder=[0,1,3,2,4];
export function orbitGeometry(key){
 const original=key==='original',w=156*scale,h=108*scale,top=64,bottom=original?396:326;
 const anchors=[[.17,top],[.5,top],[original ? .25 : .27,bottom],[.83,top],[original ? .75 : .73,bottom]];
 const nodes=anchors.map(([x,y],i)=>({i,x:x*width-w/2,y,w,h,cx:x*width,cy:y+h/2}));
 const hubSize=original?194:144,centerY=original?330:300;
 return{nodes,hubSize,centerY,height:Math.ceil(bottom+h+(original?38:24))};
}
function renderLayer(key){
 const {nodes,height,centerY,hubSize}=orbitGeometry(key),radius=hubSize/2,cx=width/2,padding=5;
 // Five fluid curves meet one seal. There is no perimeter ring or second link loop.
 const angles=[-150,-90,145,-30,35],drawing=nodes.map(n=>{
  const angle=angles[n.i]*Math.PI/180,p={x:cx+Math.cos(angle)*radius,y:centerY+Math.sin(angle)*radius};
  const upper=n.i===0||n.i===1||n.i===3;
  const q=upper?{x:n.cx,y:n.y+n.h+padding}:{x:n.cx+(n.cx<cx?1:-1)*(n.w/2+padding),y:n.cy-22};
  const reach=upper?Math.abs(p.x-q.x)*.48:Math.abs(p.x-q.x)*.5;
  const path=n.i===1?`M${p.x} ${p.y} L${q.x} ${q.y}`:upper?`M${p.x} ${p.y} C${p.x+(q.x<p.x?-reach:reach)} ${p.y-12},${q.x} ${q.y+30},${q.x} ${q.y}`:`M${p.x} ${p.y} C${p.x+(q.x<p.x?-reach:reach)} ${p.y+20},${q.x+(q.x<p.x?reach:-reach)} ${q.y},${q.x} ${q.y}`;
  const route=`data-role="${n.i+1}" style="--route-color:${colors[n.i]};--order:${readingOrder.indexOf(n.i)}"`;
  return `<g class="orbit-route" ${route}><path class="connection" d="${path}"/><path class="connection-light" pathLength="100" d="${path}"/><circle class="port" cx="${q.x}" cy="${q.y}" r="2.2"/></g>`;
 }).join('');
 return `<div class="orbit-layer" data-orbit-layout="${key}"><svg class="orbit-network" viewBox="0 0 ${width} ${height}" aria-hidden="true">${drawing}</svg><div class="team-center" style="left:${(width-hubSize)/2}px;top:${centerY-hubSize/2}px;width:${hubSize}px;height:${hubSize}px" aria-hidden="true"><span class="hub-seal"></span><span class="team-word">Saqr</span><small>Sourcing team</small></div></div>`;
}
export function renderAgentOrbit(badges){
 const compact=orbitGeometry('compact'),original=orbitGeometry('original');
 return `<div class="agent-orbit-viewport"><div class="orbit-layout-controls" role="group" aria-label="Agent Orbit layout"><button type="button" data-agent-orbit-choice="compact" aria-pressed="true">Compact Orbit</button><button type="button" data-agent-orbit-choice="original" aria-pressed="false">Original Orbit</button></div><div class="agent-orbit" style="--compact-height:${compact.height}px;--original-height:${original.height}px">${renderLayer('compact')}${renderLayer('original')}<div class="staff-grid">${readingOrder.map(i=>`<div class="orbit-node" style="--compact-x:${compact.nodes[i].x}px;--compact-y:${compact.nodes[i].y}px;--original-x:${original.nodes[i].x}px;--original-y:${original.nodes[i].y}px">${badges[i]}</div>`).join('')}</div></div></div>`;
}
export function mountAgentOrbit(scope){
 for(const button of scope.querySelectorAll('[data-agent-orbit-choice]'))button.setAttribute('aria-pressed',String(button.dataset.agentOrbitChoice===(document.documentElement.dataset.agentOrbit||'compact')));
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
 const enter=event=>focusRole(event.target.closest('.staff-badge')?.dataset.agentStage);
 const leave=event=>focusRole(event.relatedTarget?.closest?.('.staff-badge')?.dataset.agentStage);
 for(const name of ['pointerover','focusin'])board.addEventListener(name,enter);
 for(const name of ['pointerout','focusout'])board.addEventListener(name,leave);
 return()=>observer.disconnect();
}
