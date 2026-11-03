/* Approved content, fixed A4 pages; the native reader and PDF use the same page bodies. */
export async function mountPublication(root=document) {
 const owner=root.ownerDocument||document,source=root.querySelector('#document-source'),sheets=root.querySelector('.sheets');
 const kind=(root.host?.dataset.publicationKind||owner.body.dataset.document)==='proposal'?'Project proposal':'Assignment #2';
 let page,content;const errors=[];
 const newPage=()=>{page=owner.createElement('article');page.className='sheet';page.innerHTML=`<div class="running"><span>Saqr</span><span>${kind} · AI in Production</span></div><div class="page-content"></div><footer class="folio"><span>Fall 2026 · Prof. Manzoor</span><span class="number"></span></footer>`;sheets.append(page);content=page.querySelector('.page-content');};
 const fits=()=>!content.lastElementChild||content.lastElementChild.getBoundingClientRect().bottom<=content.getBoundingClientRect().bottom+.4;
 const fail=node=>errors.push(node.id||node.textContent.slice(0,80));
 const append=node=>{content.append(node);if(!fits()&&content.children.length>1){node.remove();newPage();content.append(node);}if(!fits())fail(node);};
 const table=wrapper=>{const original=wrapper.querySelector('table'),rows=[...original.querySelectorAll('tbody>tr')];let fragment,tbody;
  const begin=()=>{fragment=wrapper.cloneNode(true);tbody=fragment.querySelector('tbody');tbody.replaceChildren();content.append(fragment);};begin();
  for(const row of rows){tbody.append(row.cloneNode(true));if(!fits()){tbody.lastElementChild.remove();if(!tbody.children.length)fragment.remove();newPage();begin();tbody.append(row.cloneNode(true));if(!fits())fail(fragment);}}
 };
 const sections=[...source.content.children].filter(node=>node.tagName==='SECTION');
 await Promise.all([owner.fonts.load('14px ProposalSans'),owner.fonts.load('600 14px ProposalSans'),owner.fonts.load('500 25px ProposalTitle'),owner.fonts.load('italic 15px ProposalItalic')]);await owner.fonts.ready;
 const images=[...source.content.querySelectorAll('img')];await Promise.all(images.map(i=>{const preload=new Image();preload.src=i.getAttribute('src');return preload.decode().catch(()=>{throw new Error('Publication figure unavailable');});}));
 sheets.replaceChildren();newPage();
 for(const section of sections){
  if(section.previousElementSibling?.hasAttribute('data-cover'))newPage();
  const nodes=[...section.children].map(e=>e.cloneNode(true));
  if(section.hasAttribute('data-cover')){const cover=owner.createElement('div');cover.className='cover-content';cover.id=section.id;cover.append(...nodes);append(cover);continue;}
  const heading=owner.createElement('div');heading.className='section-heading';heading.id=section.id;
  while(nodes.length&&(nodes[0].classList.contains('eyebrow')||/^H[12]$/.test(nodes[0].tagName)))heading.append(nodes.shift());
  content.append(heading);
  const next=nodes[0]?.cloneNode(true);
  if(next){if(next.querySelector('tbody'))[...next.querySelectorAll('tbody>tr')].slice(1).forEach(r=>r.remove());content.append(next);const together=fits();next.remove();if(!together&&content.children.length>1){heading.remove();newPage();content.append(heading);}}
  for(let i=0;i<nodes.length;i++){
   const node=nodes[i];
   if(node.classList.contains('table-wrap'))table(node);
   else if(/^H[34]$/.test(node.tagName)&&nodes[i+1]){content.append(node);const next=nodes[i+1].cloneNode(true);if(next.querySelector('tbody'))[...next.querySelectorAll('tbody>tr')].slice(1).forEach(r=>r.remove());content.append(next);const together=fits();next.remove();if(!together&&content.children.length>1){node.remove();newPage();content.append(node);}}
   else append(node);
  }
 }
 [...sheets.children].forEach((e,i)=>{e.dataset.page=String(i+1);e.setAttribute('aria-label',`Page ${i+1} of ${sheets.children.length}`);e.querySelector('.number').textContent=`${String(i+1).padStart(2,'0')} / ${sheets.children.length}`;});
 const host=root.host||owner.body;host.dataset.pageCount=String(sheets.children.length);host.dataset.layoutErrors=JSON.stringify(errors);
 root.querySelector('#page-count').textContent=`${sheets.children.length} A4 pages`;
 host.dispatchEvent(new CustomEvent('assignment-ready',{bubbles:true}));
 if(errors.length)throw new Error('Publication layout overflow: '+errors.join(', '));
}
if(typeof document!=='undefined'&&document.querySelector('#document-source'))mountPublication();
