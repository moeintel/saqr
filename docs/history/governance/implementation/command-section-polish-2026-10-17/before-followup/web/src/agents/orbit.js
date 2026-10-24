// Approved refined Orbit: one live badge set, two decorative placements.
const width=968,scale=1.4;
const stages=['brief','research','qualification','outreach','comparison'];
const colors=stages.map(stage=>`var(--role-${stage})`);
export function orbitGeometry(key){
 const w=162*scale,h=150*scale;
 const side=key==='original'?96+.72*h:58,bottom=key==='original'?side+h+72:side+h+24;
 const anchors=key==='original'?[[.5,48],[.86,side],[.72,bottom],[.28,bottom],[.14,side]]:[[.5,12],[.83,side],[.67,bottom],[.33,bottom],[.17,side]];
 const nodes=anchors.map(([x,y],i)=>({i,x:x*width-w/2,y,w,h,cx:x*width,cy:y+h/2}));
 return{nodes,height:Math.ceil(Math.max(...nodes.map(n=>n.y+n.h))+(key==='original'?64:20)),centerY:(nodes[0].y+h+nodes[2].y)/2};
}
function port(a,b,padding){
 const dx=b.cx-a.cx,dy=b.cy-a.cy,regions=[{left:a.cx-a.w/2,right:a.cx+a.w/2,top:a.cy-a.h/2,bottom:a.cy+a.h/2}];if(a.footer)regions.push(a.footer);
 const axis=(origin,delta,min,max)=>{if(!delta)return origin>=min&&origin<=max?[-Infinity,Infinity]:[Infinity,-Infinity];const p=(min-origin)/delta,q=(max-origin)/delta;return[Math.min(p,q),Math.max(p,q)];};
 let exit=0;for(const r of regions){const x=axis(a.cx,dx,r.left-padding,r.right+padding),y=axis(a.cy,dy,r.top-padding,r.bottom+padding),enter=Math.max(x[0],y[0],0),leave=Math.min(x[1],y[1]);if(leave>=enter)exit=Math.max(exit,leave);}
 return{x:a.cx+dx*exit,y:a.cy+dy*exit};
}
function connection(a,b,padding){const p=port(a,b,padding),q=port(b,a,padding),horizontal=Math.abs(b.cx-a.cx)>Math.abs(b.cy-a.cy);return{p,q,path:horizontal?`M${p.x} ${p.y} C${(p.x+q.x)/2} ${p.y},${(p.x+q.x)/2} ${q.y},${q.x} ${q.y}`:`M${p.x} ${p.y} C${p.x} ${(p.y+q.y)/2},${q.x} ${(p.y+q.y)/2},${q.x} ${q.y}`};}
function renderLayer(key){
 const {nodes,height,centerY}=orbitGeometry(key),compact=key==='compact',hubW=compact?168:194,hubH=compact?44:194,padding=4,rx=compact?width*.33:348,ry=compact?(nodes[2].cy-nodes[0].cy)/2+nodes[0].h*.12:height*.365;
 const maskID=`agent-orbit-${key}`;
 let drawing=`<defs><mask id="${maskID}" maskUnits="userSpaceOnUse" x="0" y="0" width="${width}" height="${height}"><rect width="${width}" height="${height}" fill="white"/>${nodes.map(n=>`<rect x="${n.x-8}" y="${n.y-8}" width="${n.w+16}" height="${n.h+16}" rx="6" fill="black"/>`).join('')}</mask></defs><g class="orbital-field" mask="url(#${maskID})"><ellipse class="orbit-track" cx="484" cy="${centerY}" rx="${rx}" ry="${ry}"/><ellipse class="orbit-shimmer trail" pathLength="1000" cx="484" cy="${centerY}" rx="${rx}" ry="${ry}"/><ellipse class="orbit-shimmer tip" pathLength="1000" cx="484" cy="${centerY}" rx="${rx}" ry="${ry}"/></g>`;
 for(const n of nodes){let path;if(compact&&(n.i===1||n.i===4)){const direction=n.cx>484?1:-1,p={x:484+direction*(hubW/2+padding),y:centerY},q={x:n.cx,y:n.y+n.h+padding};path=`M${p.x} ${p.y} C${p.x} ${q.y},${(p.x+q.x)/2} ${q.y},${q.x} ${q.y}`;}else{const dx=n.cx-484,dy=n.cy-centerY,distance=Math.hypot(dx,dy),p=compact?port({cx:484,cy:centerY,w:hubW,h:hubH},n,padding):{x:484+dx*(hubW/2+padding)/distance,y:centerY+dy*(hubH/2+padding)/distance},q=port(n,{cx:484,cy:centerY},padding);path=`M${p.x} ${p.y} L${q.x} ${q.y}`;}
  drawing+=`<path class="orbit-spoke" data-role="${n.i+1}" style="--route-color:${colors[n.i]}" d="${path}"/>`;
 }
 const links=[[0,1],[1,2],[2,3],[3,4],[4,0]];
 for(const [order,[from,to]]of links.entries()){const {p,q,path}=connection(nodes[from],nodes[to],padding),route=`data-from="${from+1}" data-to="${to+1}" style="--route-color:${colors[from]};--order:${order}"`;
  drawing+=`<path class="connection" ${route} d="${path}"/><path class="link-shimmer" ${route} pathLength="100" d="${path}"/><circle class="port" data-role="${from+1}" style="--route-color:${colors[from]}" cx="${p.x}" cy="${p.y}" r="2.3"/><circle class="port" data-role="${to+1}" style="--route-color:${colors[to]}" cx="${q.x}" cy="${q.y}" r="2.3"/>`;
 }

 return `<div class="orbit-layer" data-orbit-layout="${key}"><svg class="orbit-network" viewBox="0 0 ${width} ${height}" aria-hidden="true">${drawing}</svg><div class="team-center" style="left:${(width-hubW)/2}px;top:${centerY-hubH/2}px;width:${hubW}px;height:${hubH}px"><svg class="hub-finish" viewBox="0 0 ${hubW} ${hubH}" aria-hidden="true"><rect class="hub-glint" x="1" y="1" width="${hubW-2}" height="${hubH-2}" rx="${hubH/2-1}" pathLength="1000"/></svg><span class="hub-seal" aria-hidden="true"><img src="/src/assets/saqr-core-icon.png" alt="" width="24" height="24"></span><span class="team-word">Saqr</span><strong>${compact?'Sourcing team':'Sourcing<br>team'}</strong><small>FIVE SPECIALIST WORKSPACES</small></div></div>`;
}
export function renderAgentOrbit(badges){
 const compact=orbitGeometry('compact'),original=orbitGeometry('original');
 return `<div class="agent-orbit-viewport"><div class="orbit-layout-controls" role="group" aria-label="Agent Orbit layout"><button type="button" data-agent-orbit-choice="compact" aria-pressed="true">Compact Orbit</button><button type="button" data-agent-orbit-choice="original" aria-pressed="false">Original Orbit</button></div><div class="agent-orbit" style="--compact-height:${compact.height}px;--original-height:${original.height}px">${renderLayer('compact')}${renderLayer('original')}<div class="staff-grid">${badges.map((badge,i)=>`<div class="orbit-node" style="--compact-x:${compact.nodes[i].x}px;--compact-y:${compact.nodes[i].y}px;--original-x:${original.nodes[i].x}px;--original-y:${original.nodes[i].y}px">${badge}</div>`).join('')}</div></div></div>`;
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
  for(const el of board.querySelectorAll('.orbit-network [data-role],.orbit-network [data-from]'))el.classList.toggle('is-focused',role>0&&(Number(el.dataset.role)===role||Number(el.dataset.from)===role||Number(el.dataset.to)===role));
 };
 const enter=event=>focusRole(event.target.closest('.staff-badge')?.dataset.agentStage);
 const leave=event=>focusRole(event.relatedTarget?.closest?.('.staff-badge')?.dataset.agentStage);
 for(const name of ['pointerover','focusin'])board.addEventListener(name,enter);
 for(const name of ['pointerout','focusout'])board.addEventListener(name,leave);
 return()=>observer.disconnect();
}
