const width=968,baseBadge={w:174,h:150};
const roles=['Sourcing Brief Agent','Market Research Agent','Qualification Agent','Outreach & Negotiation Agent','Commercial Intelligence Agent'];
const steps=['Define','Explore','Qualify','Engage','Decide'];
const colors=['#215b80','#28766d','#6b5394','#8f3954','#a46732'];
let variant=new URLSearchParams(location.search).get('layout')==='original'?'original':'compact',badgeScale=1.4,templates=window.SaqrBadgePreview,boardSequence=0,rowBounds=[],motionPaused=false;
function alignedBadge(index,prefix){
 const source=document.createElement('div');
 source.innerHTML=templates[index].replaceAll(/saqr-family-(\d+)/g,`saqr-family-${prefix}-$1`);
 const wrap=document.createElement('div');wrap.className='integrated-badge';wrap.style.zoom=String(badgeScale);wrap.style.setProperty('--role-color',colors[index]);
 const state=source.querySelector('.staff-badge').dataset.workState;
 wrap.dataset.role=source.querySelector('.staff-badge').dataset.agentStage;wrap.dataset.state=state;
 const connection=source.querySelector('.badge-tools>button');
 wrap.innerHTML=`<div class="crop badge header-piece" data-badge="${index+1}"></div><div class="number-icon" aria-hidden="true">${window.SaqrOrbitRoleDrawing(index,prefix)}</div><span class="edit-icon" aria-hidden="true">${source.querySelector('.avatar-edit-icon').innerHTML}</span><div class="name-stack"><h2>${steps[index]}</h2><div class="metric-caption"><div class="metric-slot"><div class="mini-metrics">${source.querySelector('.badge-metrics').innerHTML}</div></div><p class="agent-name">${roles[index]}</p></div></div><div class="detail-column" data-state="${state}"><div class="mini-status">${source.querySelector('.work-label').outerHTML}</div><div class="mini-meta"><div class="mini-autonomy">${source.querySelector('.badge-autonomy').innerHTML}</div></div></div><div class="mini-connections">${source.querySelector('.connection-value').outerHTML}</div>`;
 wrap.querySelector('.mini-connections').title=connection.title;
 const connectionNote=wrap.querySelector('.mini-connections small');
 if(connectionNote)connectionNote.textContent=connectionNote.textContent.replace(/^\s*·\s*/, '');
 const autonomy=wrap.querySelector('.mini-autonomy'),caption=autonomy.querySelector('.autonomy-caption');
 autonomy.title=`${caption.textContent}: ${autonomy.querySelector('strong').textContent}`;autonomy.setAttribute('aria-label',autonomy.title);caption.remove();
 return wrap;
}
function geometry(key){const w=baseBadge.w*badgeScale,h=baseBadge.h*badgeScale;let anchors;
if(key==='original'){const side=96+.72*h,bottom=side+h+72;anchors=[[.5,48],[.86,side],[.72,bottom],[.28,bottom],[.14,side]];}
else{const side=58,bottom=side+h+24;anchors=[[.5,12],[.83,side],[.67,bottom],[.33,bottom],[.17,side]];}
const nodes=anchors.map(([x,y],i)=>{const row=rowBounds[i],left=Math.min(x*width-w/2,width-4-Math.max(baseBadge.w,row.left+row.w)*badgeScale);return{i,x:left,y,w,h,cx:left+w/2,cy:y+h/2,footer:{left:left+row.left*badgeScale,top:y+row.top*badgeScale,right:left+(row.left+row.w)*badgeScale,bottom:y+(row.top+row.h)*badgeScale}};});return{nodes,height:Math.ceil(Math.max(...nodes.map(n=>n.y+n.h))+(key==='original'?64:20)),centerY:(nodes[0].y+h+nodes[2].y)/2};}
function port(a,b,padding){
 const dx=b.cx-a.cx,dy=b.cy-a.cy,regions=[{left:a.cx-a.w/2,right:a.cx+a.w/2,top:a.cy-a.h/2,bottom:a.cy+a.h/2}];if(a.footer)regions.push(a.footer);
 const axis=(origin,delta,min,max)=>{if(!delta)return origin>=min&&origin<=max?[-Infinity,Infinity]:[Infinity,-Infinity];const p=(min-origin)/delta,q=(max-origin)/delta;return[Math.min(p,q),Math.max(p,q)];};
 let exit=0;for(const r of regions){const x=axis(a.cx,dx,r.left-padding,r.right+padding),y=axis(a.cy,dy,r.top-padding,r.bottom+padding),enter=Math.max(x[0],y[0],0),leave=Math.min(x[1],y[1]);if(leave>=enter)exit=Math.max(exit,leave);}
 return{x:a.cx+dx*exit,y:a.cy+dy*exit};
}
function connection(a,b,padding){const p=port(a,b,padding),q=port(b,a,padding),horizontal=Math.abs(b.cx-a.cx)>Math.abs(b.cy-a.cy);return{p,q,path:horizontal?`M${p.x} ${p.y} C${(p.x+q.x)/2} ${p.y},${(p.x+q.x)/2} ${q.y},${q.x} ${q.y}`:`M${p.x} ${p.y} C${p.x} ${(p.y+q.y)/2},${q.x} ${(p.y+q.y)/2},${q.x} ${q.y}`};}
function makeBoard(key){
 const {nodes,height,centerY}=geometry(key),compact=key==='compact',hubW=compact?168:194,hubH=compact?44:194,padding=4,rx=compact?width*.33:348,ry=compact?(nodes[2].cy-nodes[0].cy)/2+nodes[0].h*.12:height*.365;
 const board=document.createElement('div');board.className='artboard premium-orbit';board.dataset.variant=key;board.style.height=`${height}px`;board.classList.toggle('motion-paused',motionPaused);
 const maskID=`orbit-clearance-${++boardSequence}`;
 let drawing=`<defs><mask id="${maskID}" maskUnits="userSpaceOnUse" x="0" y="0" width="${width}" height="${height}"><rect width="${width}" height="${height}" fill="white"/>${nodes.map(n=>`<rect x="${n.x-8}" y="${n.y-8}" width="${n.w+16}" height="${n.h+16}" rx="6" fill="black"/>`).join('')}</mask></defs><g class="orbital-field" mask="url(#${maskID})"><ellipse class="orbit-track" cx="484" cy="${centerY}" rx="${rx}" ry="${ry}"/><ellipse class="orbit-shimmer trail" pathLength="1000" cx="484" cy="${centerY}" rx="${rx}" ry="${ry}"/><ellipse class="orbit-shimmer tip" pathLength="1000" cx="484" cy="${centerY}" rx="${rx}" ry="${ry}"/></g>`;
 for(const n of nodes){let path;if(compact&&(n.i===1||n.i===4)){const direction=n.cx>484?1:-1,p={x:484+direction*(hubW/2+padding),y:centerY},q={x:n.cx,y:n.y+n.h+padding};path=`M${p.x} ${p.y} C${p.x} ${q.y},${(p.x+q.x)/2} ${q.y},${q.x} ${q.y}`;}else{const dx=n.cx-484,dy=n.cy-centerY,distance=Math.hypot(dx,dy),p=compact?port({cx:484,cy:centerY,w:hubW,h:hubH},n,padding):{x:484+dx*(hubW/2+padding)/distance,y:centerY+dy*(hubH/2+padding)/distance},q=port(n,{cx:484,cy:centerY},padding);path=`M${p.x} ${p.y} L${q.x} ${q.y}`;}
  drawing+=`<path class="orbit-spoke" data-role="${n.i+1}" style="--route-color:${colors[n.i]}" d="${path}"/>`;
 }
 const links=[[0,1],[1,2],[2,3],[3,4],[4,0]];
 for(const [order,[from,to]]of links.entries()){const {p,q,path}=connection(nodes[from],nodes[to],padding),route=`data-from="${from+1}" data-to="${to+1}" style="--route-color:${colors[from]};--order:${order}"`;
  drawing+=`<path class="connection" ${route} d="${path}"/><path class="link-shimmer" ${route} pathLength="100" d="${path}"/><circle class="port" data-role="${from+1}" style="--route-color:${colors[from]}" cx="${p.x}" cy="${p.y}" r="2.3"/><circle class="port" data-role="${to+1}" style="--route-color:${colors[to]}" cx="${q.x}" cy="${q.y}" r="2.3"/>`;
 }
 board.innerHTML=`<svg class="orbit-network" viewBox="0 0 ${width} ${height}" aria-hidden="true">${drawing}</svg>`;
 const hub=document.createElement('div');hub.className='team-center';hub.style.left=`${(width-hubW)/2}px`;hub.style.top=`${centerY-hubH/2}px`;hub.innerHTML=`<svg class="hub-finish" viewBox="0 0 ${hubW} ${hubH}" aria-hidden="true"><rect class="hub-glint" x="1" y="1" width="${hubW-2}" height="${hubH-2}" rx="${hubH/2-1}" pathLength="1000"/></svg><span class="hub-seal" aria-hidden="true"><img src="assets/saqr-core-icon.png" alt="" width="24" height="24"></span><span class="team-word">Saqr</span><strong>${compact?'Sourcing team':'Sourcing<br>team'}</strong><small>FIVE SPECIALIST WORKSPACES</small>`;board.append(hub);
 function focusRole(role){board.classList.toggle('has-focus',Boolean(role));if(role)board.style.setProperty('--active-color',colors[Number(role)-1]);for(const el of board.querySelectorAll('.orbit-network [data-role],.orbit-network [data-from]'))el.classList.toggle('is-focused',Boolean(role)&&(el.dataset.role===role||el.dataset.from===role||el.dataset.to===role));}
 for(const n of nodes){const node=document.createElement('div');node.className='creative-node';node.dataset.role=String(n.i+1);node.setAttribute('role','img');node.setAttribute('aria-label',`${String(n.i+1).padStart(2,'0')} ${steps[n.i]}, ${roles[n.i]}; saved metric counts above the full agent name, beside the portrait`);Object.assign(node.style,{left:`${n.x}px`,top:`${n.y}px`,width:`${n.w}px`,height:`${n.h}px`});node.append(alignedBadge(n.i,++boardSequence));node.addEventListener('pointerenter',()=>focusRole(node.dataset.role));node.addEventListener('pointerleave',()=>focusRole(null));board.append(node);}
 return board;
}
function fitViews(){const wrap=document.querySelector('.orbit-wrap'),board=document.querySelector('#orbit-board .artboard'),scale=wrap.clientWidth/width;board.style.transform=`scale(${scale})`;wrap.style.height=`${board.offsetHeight*scale}px`;const context=document.querySelector('.creative-screen-wrap');if(context.clientWidth){const frame=context.querySelector('.full-command'),worldScale=Math.min(context.clientWidth/1262.5,1.12);frame.style.transform=`scale(${worldScale})`;context.style.height=`${frame.offsetHeight*worldScale}px`;}}
function render(){const selected=geometry(variant);document.querySelector('#orbit-board').replaceChildren(makeBoard(variant));document.querySelector('#command-board').replaceChildren(makeBoard(variant));const mapTop=250+32+selected.height+(variant==='original'?24:16);for(const area of document.querySelectorAll('.map-area,.overview-area'))area.style.top=`${mapTop}px`;document.querySelector('.full-command').style.height=`${mapTop+556}px`;document.querySelector('#summary-copy').textContent='A quieter orbit track, a warm engraved center and a slow travelling light. Hover a specialist to softly trace its connections; badge placement and details are preserved.';document.querySelector('#board-caption').textContent=`${variant==='compact'?'Compact':'Original'} Orbit / badges ${Math.round(badgeScale*100)}% / ivory and champagne orbit`;for(const button of document.querySelectorAll('button[data-variant]'))button.setAttribute('aria-pressed',String(button.dataset.variant===variant));for(const button of document.querySelectorAll('button[data-scale]'))button.setAttribute('aria-pressed',String(Number(button.dataset.scale)===badgeScale));const motionButton=document.querySelector('.orbit-motion-toggle');motionButton.textContent=motionPaused?'Resume Orbit':'Pause Orbit';motionButton.setAttribute('aria-pressed',String(motionPaused));fitViews();}
async function start(){
 if(!Array.isArray(templates)||templates.length!==5)throw new Error('Badge details could not be loaded');
 await Promise.all([document.fonts.load('6px SaqrIntroSans'),document.fonts.load('10px SaqrIntroSans'),document.fonts.load('15px BadgeLilita')]);
 const probe=document.createElement('div');Object.assign(probe.style,{position:'absolute',left:'-10000px',visibility:'hidden'});document.body.append(probe);
 rowBounds=templates.map((_,i)=>{probe.replaceChildren(alignedBadge(i,++boardSequence));const row=probe.querySelector('.detail-column'),rect=row.getBoundingClientRect();return{left:row.offsetLeft,top:row.offsetTop,w:rect.width/badgeScale,h:rect.height/badgeScale};});probe.remove();
 for(const button of document.querySelectorAll('button[data-variant]'))button.addEventListener('click',()=>{variant=button.dataset.variant;render();});
 for(const button of document.querySelectorAll('button[data-scale]'))button.addEventListener('click',()=>{badgeScale=Number(button.dataset.scale);render();});
 document.querySelector('.orbit-motion-toggle').addEventListener('click',()=>{motionPaused=!motionPaused;for(const board of document.querySelectorAll('.premium-orbit'))board.classList.toggle('motion-paused',motionPaused);const button=document.querySelector('.orbit-motion-toggle');button.textContent=motionPaused?'Resume Orbit':'Pause Orbit';button.setAttribute('aria-pressed',String(motionPaused));});
 document.querySelector('.command-context').addEventListener('toggle',fitViews);render();const observer=new ResizeObserver(fitViews);for(const el of document.querySelectorAll('.orbit-wrap,.creative-screen-wrap'))observer.observe(el);
}
start().catch(error=>{document.querySelector('#summary-copy').textContent=error.message;});
