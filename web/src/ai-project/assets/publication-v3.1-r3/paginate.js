/* Editorial page plans preserve every source block once. The active app is untouched. */
export async function mountPublication(root=document){
 const owner=root.ownerDocument||document,host=root.host||owner.body;
 const source=root.querySelector('#document-source'),plan=JSON.parse(root.querySelector('#page-plan').textContent),kind=host.dataset.publicationKind||host.dataset.document;
 const sections=new Map([...source.content.children].map(s=>[s.id,s]));
 await Promise.all([owner.fonts.load('14px Inter'),owner.fonts.load('600 14px Inter'),owner.fonts.load('600 23px Cinzel'),owner.fonts.load('italic 17px SourceSerif')]);
 await owner.fonts.ready;
 const pages=[];
 function part(spec){
  if(spec.columns){const grid=owner.createElement('div');grid.className='dual '+(spec.class||'');for(const items of spec.columns){const column=owner.createElement('div');column.className='column';for(const item of items)column.append(part(item));grid.append(column);}return grid;}
  const section=sections.get(spec.section),chunk=owner.createElement('section');chunk.className='chunk '+(spec.class||'');chunk.dataset.section=spec.section;
  const indices=spec.blocks||[...section.children].map((_,i)=>i);
  for(const index of indices)chunk.append(owner.importNode(section.children[index],true));
  if(indices.includes(1)&&!spec.section.includes('cover'))chunk.id=spec.section;
  return chunk;
 }
 for(const [i,spec] of plan.entries()){
  const article=owner.createElement('article');article.className='sheet '+(spec.class||'');article.id='page-'+(i+1);article.setAttribute('aria-label',`Page ${i+1} of ${plan.length} · ${spec.title}`);article.dataset.title=spec.title;
  article.innerHTML=`<header class="run-head"><strong>SAQR</strong><span>${kind==='proposal'?'PROJECT PROPOSAL':'AIP ASSIGNMENT #2'} <span class="edition">/ AI IN PRODUCTION</span></span></header><div class="page-body"></div><footer class="folio"><span>FALL 2026 / PROF. MANZOOR</span><span class="number">${String(i+1).padStart(2,'0')} <span class="edition">/ ${plan.length}</span></span></footer>`;
  for(const item of spec.parts)article.querySelector('.page-body').append(part(item));
  pages.push(article);
 }
 // Apply editorial arrangements to clones, never to the retained source template.
 function group(parent,nodes,className){if(!nodes.length)return;const wrap=owner.createElement('div');wrap.className=className;nodes[0].before(wrap);nodes.forEach(node=>wrap.append(node));}
 for(const article of pages){
  const find=key=>article.querySelector(`[data-source-block="${key}"]`);
  if(article.classList.contains('opening')&&kind==='proposal'){
   const body=article.querySelector('.page-body');const chunks=[...body.children];const grid=owner.createElement('div');grid.className='dual';const left=owner.createElement('div'),right=owner.createElement('div');left.className=right.className='column';left.append(chunks[0],chunks[1]);chunks[2].classList.add('ledger');right.append(chunks[2]);grid.append(left,right);body.append(grid);
  }
  if(article.classList.contains('evidence')){
   const p=find('p02:2');group(p.parentElement,[p,find('p02:3')],'intro-columns');find('p02:4').classList.add('fact-band');find('p02:5').classList.add('market-comparison');
  }
  if(article.classList.contains('controller')){const p=find('p05:2');group(p.parentElement,[p,find('p05:3')],'intro-columns');}
  if(article.classList.contains('architecture-brief')){
   const p=find('a01:4');group(p.parentElement,[p,find('a01:5')],'brief-intro');
   const a=find('a01:6'),b=find('a01:7');group(a.parentElement,[a,b],'brief-ledgers');a.classList.add('ledger');b.classList.add('ledger');
  }
  if(article.classList.contains('security')){
   const a=find(kind==='proposal'?'p12:3':'a15:4'),b=find(kind==='proposal'?'p12:4':'a15:5');if(a&&b)group(a.parentElement,[a,b],'privacy-columns');
  }
  if(article.classList.contains('experiments')){
   const table=find('a16:3').querySelector('table');const cols=owner.createElement('div');cols.className='experiment-columns';
   const headings=[...table.querySelectorAll('thead th')],rows=[...table.querySelectorAll('tbody tr')];
   headings.forEach((h,index)=>{const c=owner.createElement('section');c.className='experiment-column';const title=owner.createElement('h3');title.innerHTML=h.innerHTML;c.append(title);rows.forEach(row=>{const p=owner.createElement('div');p.className='experiment-step';p.innerHTML=row.children[index].innerHTML;c.append(p);});cols.append(c);});table.replaceWith(cols);
  }
 }
 // Emphasize existing values without changing the underlying wording.
 function emphasize(node,pattern,className){
  const walk=owner.createTreeWalker(node,NodeFilter.SHOW_TEXT);const texts=[];while(walk.nextNode())texts.push(walk.currentNode);
  for(const text of texts){const matches=[...text.textContent.matchAll(pattern)];if(!matches.length)continue;const fragment=owner.createDocumentFragment();let from=0;for(const m of matches){fragment.append(text.textContent.slice(from,m.index));const span=owner.createElement('span');span.className=className;span.textContent=m[0];fragment.append(span);from=m.index+m[0].length;}fragment.append(text.textContent.slice(from));text.replaceWith(fragment);}
 }
 for(const p of pages){
  for(const e of p.querySelectorAll('[data-source-block="p03:3"] td:nth-child(2),[data-source-block="p02:4"]'))emphasize(e,/\b\d+(?:\.\d+)?%/g,'metric-value');
  for(const e of p.querySelectorAll('[data-source-block="p13:2"] td:nth-child(2)'))emphasize(e,/USD \d+(?:,\d+)*(?:\.\d+)?/g,'price-value');
 }
 await Promise.all(pages.flatMap(p=>[...p.querySelectorAll('img')]).map(image=>image.decode()));
 const sheets=root.querySelector('.sheets');sheets.replaceChildren(...pages);
 await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
 const overflow=[];
 for(const [i,p] of pages.entries()){
  if(p.classList.contains('cover'))continue;
  const body=p.querySelector('.page-body'),bounds=body.getBoundingClientRect();let maxBottom=bounds.top,maxRight=bounds.left;
  for(const e of body.querySelectorAll('*')){const r=e.getBoundingClientRect();if(!r.width||!r.height)continue;maxBottom=Math.max(maxBottom,r.bottom);maxRight=Math.max(maxRight,r.right);}
  const bottom=maxBottom-bounds.bottom,right=maxRight-bounds.right;
  p.dataset.overflow=String(bottom>.7||right>.7);if(bottom>.7||right>.7)overflow.push({page:i+1,bottom:Math.round(bottom),right:Math.round(right)});
 }
 host.dataset.pageCount=String(pages.length);host.dataset.layoutErrors=JSON.stringify(overflow);
 root.querySelector('#page-count').textContent=`${pages.length} A4 pages`;
 const status=root.querySelector('[data-layout-status]');status.textContent=overflow.length?`Needs layout adjustment: ${overflow.map(e=>'page '+e.page).join(', ')}`:'All pages fit · full text retained';
 const nav=root.querySelector('[data-page-index]');if(nav){nav.replaceChildren();plan.forEach((p,i)=>{const a=owner.createElement('a');a.href='#page-'+(i+1);const n=owner.createElement('span');n.textContent=String(i+1).padStart(2,'0');const t=owner.createElement('span');t.textContent=p.title;a.append(n,t);nav.append(a);});}
 host.dispatchEvent(new CustomEvent('assignment-ready',{bubbles:true}));
 if(overflow.length)throw new Error('Publication layout overflow');
 return {pages:pages.length,overflow};
}

if(typeof document!=='undefined'&&document.querySelector('script[type="module"][src$="paginate.js"]'))mountPublication();
