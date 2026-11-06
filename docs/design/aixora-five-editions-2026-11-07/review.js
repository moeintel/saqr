import {editions,coreMap,editorialChanges,proposedChanges,aixoraDocument} from './content.js';
import {esc} from './architecture.js';
import {portraitInventory as architectureInventory} from './portrait.js';
import {renderCapstoneHeader} from '../../../web/src/ai-project/capstone.js';
const papers=document.getElementById('papers');
const pageIndex=document.getElementById('page-index');
const picker=document.getElementById('edition-picker');
const dialog=document.getElementById('review-dialog');
const drafts=new Map();
const params=new URL(location.href).searchParams;
let selected=Object.hasOwn(editions,params.get('edition'))?params.get('edition'):'strategy';
let reading=params.get('view')==='reading'||(!params.has('view')&&innerWidth<760);
let focused=params.get('focus')==='architecture';
let editing=false;
for(const [key,edition] of Object.entries(editions)){
  const a=document.createElement('a');a.href='?edition='+key;a.dataset.edition=key;
  a.innerHTML=`<span class="option-meta">${edition.number} / ${esc(edition.tag)}</span><strong>${esc(edition.name)}</strong><small>${esc(edition.subtitle)}<br>${edition.pages.length} sheets · complete architecture</small>`;
  picker.append(a);
}
document.getElementById('preserved-header').innerHTML=renderCapstoneHeader();
function preserveEdits(){if(papers.children.length)drafts.set(selected,[...papers.querySelectorAll('.page-content')].map(n=>n.innerHTML));}
function urlState(push=false){const url=new URL(location.href);url.searchParams.set('edition',selected);url.searchParams.set('view',reading?'reading':'paper');if(focused)url.searchParams.set('focus','architecture');else url.searchParams.delete('focus');url.hash='';history[push?'pushState':'replaceState'](null,'',url);}
function coreCoverage(){return coreMap.map(item=>({...item,pages:[...papers.querySelectorAll('.sheet')].filter(s=>[...s.querySelectorAll('[data-core]')].some(n=>n.dataset.core.split(' ').includes(item.id))).map(s=>Number(s.dataset.page))}));}
function architectureCoverage(){return architectureInventory.map(item=>{
  const nodes=[...papers.querySelectorAll(`[data-arch="${item.id}"]`)];
  const actual=nodes[0]?([...nodes[0].querySelectorAll('strong,p')].map(n=>n.textContent).join(' ')).replace(/\s+/g,' ').trim():'';
  const expected=(item.title+' '+item.text).replace(/\s+/g,' ').trim();
  return {...item,instances:nodes.length,exact:actual===expected};
});}
function validate(){
  const errors=[];
  for(const sheet of papers.querySelectorAll('.sheet')){
    const body=sheet.querySelector('.page-body'),r=body.getBoundingClientRect();
    for(const node of body.querySelectorAll('*')){
      if(node.closest('svg'))continue;
      const b=node.getBoundingClientRect();
      if(!b.width||!b.height)continue;
      const vertical=!reading&&(b.top<r.top-1||b.bottom>r.bottom+1);
      if(vertical||b.left<r.left-1||b.right>r.right+1)errors.push({page:Number(sheet.dataset.page),tag:node.tagName,cls:node.className,excess:Math.round(Math.max(0,b.bottom-r.bottom,b.right-r.right,r.left-b.left)*100)/100});
    }
    sheet.dataset.overflow=String(errors.some(i=>i.page===Number(sheet.dataset.page)));
  }
  const core=coreCoverage(),arch=architectureCoverage();
  const missingCore=core.filter(i=>!i.pages.length),missingArch=arch.filter(i=>!i.exact||i.instances!==1);
  papers.dataset.layoutErrors=JSON.stringify(errors);papers.dataset.architectureDetails=String(arch.length);
  papers.dataset.missingCore=String(missingCore.length);papers.dataset.missingArchitecture=String(missingArch.length);
  const status=document.getElementById('layout-status');
  status.dataset.error=String(errors.length>0||missingCore.length>0||missingArch.length>0);
  status.textContent=errors.length?`Reflow needed on sheet ${[...new Set(errors.map(i=>i.page))].join(', ')}.`:`${editions[selected].pages.length} complete sheets · ${arch.length-missingArch.length}/${arch.length} architecture details · ${core.length-missingCore.length}/${core.length} core topics${editing?' · Edits affect this tab only.':''}`;
  return {errors,missingCore,missingArch};
}
function fit(){
  const width=papers.clientWidth;
  for(const frame of papers.children){
    const sheet=frame.querySelector('.sheet');
    if(reading){frame.style.removeProperty('--frame-width');frame.style.removeProperty('--frame-height');sheet.style.removeProperty('--paper-scale');continue;}
    const scale=Math.min(1,width/sheet.offsetWidth);
    frame.style.setProperty('--frame-width',sheet.offsetWidth*scale+'px');frame.style.setProperty('--frame-height',sheet.offsetHeight*scale+'px');sheet.style.setProperty('--paper-scale',scale);
  }
  validate();
}
function updateModes(){
  document.body.classList.toggle('reading-view',reading);document.body.classList.toggle('architecture-focus',focused);
  const readButton=document.getElementById('reading-button');readButton.setAttribute('aria-pressed',String(reading));readButton.textContent=reading?'Paper view':'Reading view';
  document.getElementById('architecture-button').textContent=focused?'Whole edition':'Architecture only';
}
async function render(){
  const edition=editions[selected];editing=false;document.body.className=edition.theme;updateModes();
  const edit=document.getElementById('edit-button');edit.setAttribute('aria-pressed','false');edit.textContent='Edit preview text';
  document.getElementById('edition-summary').textContent=edition.number+' / '+edition.name;
  document.getElementById('sheet-summary').textContent=edition.pages.length+' A4 portrait · architecture on one A4';
  document.getElementById('edition-pitch').textContent=edition.pitch;document.getElementById('composition').textContent=edition.composition;
  picker.querySelectorAll('a').forEach(a=>{if(a.dataset.edition===selected)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
  papers.replaceChildren();pageIndex.replaceChildren();
  edition.pages.forEach((spec,n)=>{
    const frame=document.createElement('section');frame.className='paper-frame'+(spec.architecture?' arch-frame':'');frame.id='sheet-'+(n+1);frame.setAttribute('aria-label',`Sheet ${n+1}: ${spec.short}`);
    const sheet=document.createElement('article');sheet.className=`sheet ${spec.cls} ${spec.format==='a3-landscape'?'landscape':''}`;sheet.dataset.page=String(n+1);
    const isMap=Boolean(spec.architecture),isLandscape=spec.format==='a3-landscape';
    const heading=`<h2 class="page-title">${esc(spec.title)}</h2>`;
    sheet.innerHTML=`<header class="run-head"><strong>AIXORA</strong>${isMap?heading:''}<span>${esc(edition.name)} / ${isLandscape?'A3 landscape':'A4 portrait'}</span></header><div class="page-body">${isMap?'':`<p class="page-kicker">${esc(spec.kicker)}</p>${heading}`}<div class="page-content">${drafts.get(selected)?.[n]||spec.html}</div></div><footer class="folio"><span>NOVEMBER 2026 · MBZUAI · MOHAMMAD ABU JAFAR</span><strong>${String(n+1).padStart(2,'0')} / ${edition.pages.length}</strong></footer>`;
    frame.append(sheet);papers.append(frame);
    const link=document.createElement('a');link.href='#'+frame.id;link.innerHTML=`<span>${String(n+1).padStart(2,'0')}</span><span>${esc(spec.short)}</span>`;
    if((focused&&isMap)||(!focused&&n===0))link.setAttribute('aria-current','location');
    link.addEventListener('click',event=>{event.preventDefault();if(focused&&!isMap){focused=false;updateModes();fit();urlState();}frame.scrollIntoView({block:'start',behavior:'instant'});for(const a of pageIndex.children)a.removeAttribute('aria-current');link.setAttribute('aria-current','location');});pageIndex.append(link);
  });
  await Promise.all([document.fonts.load('14px Inter'),document.fonts.load('600 14px Inter'),document.fonts.load('600 31px AixoraCinzel'),document.fonts.load('34px AixoraDisplay'),document.fonts.load('italic 19px AixoraItalic')]);
  await document.fonts.ready;fit();
}
picker.addEventListener('click',async event=>{
  const link=event.target.closest('a[data-edition]');if(!link)return;event.preventDefault();preserveEdits();selected=link.dataset.edition;urlState(true);await render();
});
window.addEventListener('popstate',async()=>{preserveEdits();const p=new URL(location.href).searchParams;selected=Object.hasOwn(editions,p.get('edition'))?p.get('edition'):'strategy';reading=p.get('view')==='reading';focused=p.get('focus')==='architecture';await render();});
document.getElementById('reading-button').addEventListener('click',()=>{reading=!reading;updateModes();urlState();fit();});
document.getElementById('architecture-button').addEventListener('click',()=>{focused=!focused;updateModes();urlState();fit();if(focused){const frame=papers.querySelector('.arch-frame');frame.scrollIntoView({block:'start',behavior:'instant'});for(const a of pageIndex.children){if(a.getAttribute('href')==='#'+frame.id)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');}}});
document.getElementById('edit-button').addEventListener('click',event=>{editing=!editing;document.body.classList.toggle('editing',editing);papers.querySelectorAll('.page-content').forEach(n=>n.contentEditable=String(editing));event.currentTarget.setAttribute('aria-pressed',String(editing));event.currentTarget.textContent=editing?'Finish editing':'Edit preview text';validate();});
papers.addEventListener('input',validate);
papers.addEventListener('click',event=>{const a=event.target.closest('.feedback-return');if(a){event.preventDefault();papers.querySelector('#map-requirements').scrollIntoView({block:'start',behavior:'instant'});}});
const panel=(title,html)=>{document.getElementById('dialog-title').textContent=title;document.getElementById('dialog-body').innerHTML=html;dialog.showModal();};
document.getElementById('close-dialog').addEventListener('click',()=>dialog.close());
document.getElementById('audit-button').addEventListener('click',()=>{
  const arch=architectureCoverage(),core=coreCoverage(),layout=validate();
  panel('Completeness, design changes & source boundaries',`<p class="coverage-summary">${arch.filter(i=>i.exact&&i.instances===1).length}/${arch.length} architecture details · ${core.filter(i=>i.pages.length).length}/${core.length} core topics · ${layout.errors.length?'Reflow required':'No detected paper-body overflow'}</p><p>The portrait display is checked against 51 mapped details. Repeated wording is consolidated; each row also exposes the preceding detailed map copy and its source. This is an editorial audit, not evidence that the platform has been built or experimentally validated.</p><details open><summary>What changes in these five options?</summary>${proposedChanges.map(i=>`<h3>${esc(i.area)}</h3><div class="change-grid"><div><strong>Before</strong><p>${esc(i.before)}</p></div><div><strong>Proposed</strong><p>${esc(i.after)}</p></div></div><p>${esc(i.effect)}</p>`).join('')}</details><details><summary>Architecture detail inventory · ${arch.length} checks</summary><table><thead><tr><th>Detail</th><th>Words present</th><th>Source</th><th>Treatment</th></tr></thead><tbody>${arch.map(i=>`<tr><td><strong>${esc(i.title)}</strong><br>${esc(i.text)}<details><summary>Detailed map wording</summary><p><strong>${esc(i.originalTitle)}</strong> ${esc(i.originalText)}</p></details></td><td>${i.exact&&i.instances===1?'A4 display copy checked':'Check edited preview'}</td><td>${esc(i.source)}</td><td>${esc(i.treatment)}</td></tr>`).join('')}</tbody></table></details><details><summary>Original core crosswalk · 21 topics</summary><table><thead><tr><th>Core</th><th>Source section</th><th>Sheets</th><th>Meaning preserved</th></tr></thead><tbody>${core.map(i=>`<tr><td>${esc(i.label)}</td><td>${esc(i.source)}</td><td>${i.pages.join(', ')||'Missing'}</td><td>${esc(i.meaning)}</td></tr>`).join('')}</tbody></table></details><details><summary>Existing condensed wording changes</summary>${editorialChanges.map(i=>`<h3>${esc(i.title)}</h3><div class="change-grid"><div><strong>Original / current source</strong><p>${esc(i.before)}</p></div><div><strong>Condensed framing</strong><p>${esc(i.after)}</p></div></div><p>${esc(i.effect)}</p>`).join('')}</details><p>Preserved: original AIXORA manuscript / header, current seven-page reader, Saqr Master v3.1, assessed studies, PDFs and the running private app. Only this review folder is changed. New framing and layouts require selection before adoption. No PDFs generated.</p>`);
});
document.getElementById('source-button').addEventListener('click',async()=>{
  panel('Original AIXORA manuscript',`<p>The original manuscript is preserved byte-for-byte. SHA-256 <code>${esc(aixoraDocument.sourceSha256)}</code>.</p><p><a href="../../../web/src/ai-project/assets/aixora/proposal.md" target="_blank" rel="noopener">Open exact source ↗</a></p><pre id="original-text"></pre>`);
  const pre=document.getElementById('original-text');
  try{const r=await fetch('../../../web/src/ai-project/assets/aixora/proposal.md');if(!r.ok)throw new Error('Unavailable');pre.textContent=await r.text();}catch{pre.textContent=aixoraDocument.blocks.map(b=>b.raw).join('\n\n');}
});
new ResizeObserver(fit).observe(papers);
urlState();await render();
