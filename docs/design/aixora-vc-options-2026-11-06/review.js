import {editions,coreMap,editorialChanges} from './content.js';
import {aixoraDocument,renderCapstoneHeader} from '../../../web/src/ai-project/capstone.js';

const papers=document.getElementById('papers'),index=document.getElementById('page-index');
const status=document.getElementById('layout-status'),dialog=document.getElementById('review-dialog');
const dialogBody=document.getElementById('dialog-body'),dialogTitle=document.getElementById('dialog-title');
const editButton=document.getElementById('edit-button');
document.getElementById('preserved-header').innerHTML=renderCapstoneHeader();
let selected=Object.hasOwn(editions,new URL(location.href).searchParams.get('edition'))?new URL(location.href).searchParams.get('edition'):'dual';
let editing=false;
const drafts=new Map();
const escape=value=>String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

function validate(){
  const issues=[];
  for(const sheet of papers.children){
    const body=sheet.querySelector('.page-body'),bound=body.getBoundingClientRect();
    const isPhysical=getComputedStyle(body).position==='absolute';
    for(const e of body.querySelectorAll('*')){
      const r=e.getBoundingClientRect();
      if(r.width&&r.height&&(r.left<bound.left-1||r.right>bound.right+1||(isPhysical&&(r.top<bound.top-1||r.bottom>bound.bottom+1))))issues.push({page:sheet.id,tag:e.tagName,excess:Math.max(0,r.bottom-bound.bottom,r.right-bound.right)});
    }
    sheet.dataset.overflow=String(issues.some(i=>i.page===sheet.id));
  }
  papers.dataset.layoutErrors=JSON.stringify(issues);
  status.dataset.error=String(issues.length>0);
  status.textContent=issues.length?'Layout needs reflow on '+[...new Set(issues.map(i=>i.page.replace('paper-','page ')))].join(', '):`${editions[selected].count} complete A4s · ${editing?'Local text editing is on; changes affect this preview only.':'Proposed condensed wording. Original source preserved.'}`;
  return issues;
}

async function render(){
  const edition=editions[selected];
  papers.replaceChildren();index.replaceChildren();
  document.body.classList.remove('memo','notebook','dual-lens','draft-editing');document.body.classList.add(edition.className);
  editing=false;editButton.setAttribute('aria-pressed','false');editButton.textContent='Edit preview text';
  document.getElementById('edition-summary').textContent=`${edition.name} / ${edition.count} A4 pages`;
  document.querySelectorAll('[data-edition]').forEach(a=>{if(a.dataset.edition===selected)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
  for(const [n,spec] of edition.pages.entries()){
    const paper=document.createElement('article');paper.className='sheet';paper.id='paper-'+(n+1);paper.tabIndex=-1;
    paper.setAttribute('aria-label',`${edition.name} · Page ${n+1} of ${edition.count}`);
    const template=document.createElement('template');template.innerHTML=spec.html;
    const kicker=template.content.firstElementChild?.matches('.eyebrow')?template.content.firstElementChild:null;const eyebrow=kicker?.outerHTML||'';kicker?.remove();
    paper.innerHTML=`<header class="run-head"><strong>AIXORA</strong><span>${escape(edition.name.toUpperCase())}</span></header><div class="page-body">${eyebrow}<${n===0?'h1':'h2'}>${escape(spec.title)}</${n===0?'h1':'h2'}>${template.innerHTML}</div><footer class="folio"><span>NOVEMBER 2026</span><span class="num">${String(n+1).padStart(2,'0')} / ${edition.count}</span></footer>`;
    papers.append(paper);
    if(drafts.get(selected)?.[n])paper.querySelector('.page-body').innerHTML=drafts.get(selected)[n];
    const link=document.createElement('a');link.href='#'+paper.id;link.innerHTML=`<span>${String(n+1).padStart(2,'0')}</span><span>${escape(spec.short)}</span>`;
    link.addEventListener('click',event=>{event.preventDefault();paper.scrollIntoView({block:'start',behavior:'instant'});for(const a of index.children)a.removeAttribute('aria-current');link.setAttribute('aria-current','location');});index.append(link);
  }
  await Promise.all([document.fonts.load('13.5px Inter'),document.fonts.load('600 13.5px Inter'),document.fonts.load('600 25px Cinzel')]);
  await document.fonts.ready;validate();
}

document.querySelectorAll('[data-edition]').forEach(link=>link.addEventListener('click',event=>{
  event.preventDefault();drafts.set(selected,[...papers.querySelectorAll('.page-body')].map(p=>p.innerHTML));selected=link.dataset.edition;
  const url=new URL(location.href);url.searchParams.set('edition',selected);url.hash='';history.replaceState(null,'',url);
  render();
}));

function openPanel(title,html){dialogTitle.textContent=title;dialogBody.innerHTML=html;dialog.showModal();}
document.getElementById('coverage-button').addEventListener('click',()=>{
  const covered=coreMap.map(item=>({...item,pages:[...papers.children].filter(p=>[...p.querySelectorAll('[data-core]')].some(n=>n.dataset.core.split(' ').includes(item.id))).map(p=>Number(p.id.replace('paper-','')))}));
  openPanel('Core coverage · '+editions[selected].name,`<p>This is an editorial crosswalk to the original source, not independent validation of the platform. All original text remains available in “Original source”.</p><table><thead><tr><th>Preserved core</th><th>Original section</th><th>Pages</th><th>What remains</th></tr></thead><tbody>${covered.map(item=>`<tr data-coverage="${item.id}"><td>${escape(item.label)}</td><td>${escape(item.source)}</td><td>${item.pages.length?item.pages.join(', '):'<strong>Missing</strong>'}</td><td>${escape(item.meaning)}</td></tr>`).join('')}</tbody></table><p class="unconfirmed">New commercial positioning is expressly hypothetical. Buyer, pricing, ROI, traction and defensibility are not established facts.</p>`);
});
document.getElementById('changes-button').addEventListener('click',()=>{
  openPanel('Proposed editorial changes',`<p>The 12-page source edition is unchanged. These three options condense and reorder presentation copy; no wording is silently adopted into the original. Formal research question, comparison arms, authority and scope boundaries remain represented.</p>${editorialChanges.map(item=>`<details open><summary>${escape(item.title)}</summary><div class="before-after"><div><h3>Original / current source</h3><p>${escape(item.before)}</p></div><div><h3>Proposed framing</h3><p>${escape(item.after)}</p></div></div><p>${escape(item.effect)}</p></details>`).join('')}<p>All six original references are retained. Current capability descriptions were checked against NVIDIA and PyTorch primary documentation; the original ACM citation title/DOI was corroborated through the publisher search result. No benchmark, customer result or financial figure was invented.</p>`);
});
document.getElementById('source-button').addEventListener('click',async()=>{
  openPanel('Original AIXORA source',`<p><a href="../../../web/src/ai-project/assets/aixora/proposal.md" target="_blank" rel="noopener">Open the exact original Markdown ↗</a> · SHA-256 <code>${aixoraDocument.sourceSha256}</code></p><pre id="original-text"></pre>`);
  const pre=document.getElementById('original-text');
  try{const response=await fetch(new URL('../../../web/src/ai-project/assets/aixora/proposal.md',import.meta.url));if(!response.ok)throw new Error('Source unavailable');pre.textContent=await response.text();}
  catch{pre.textContent=aixoraDocument.blocks.map(b=>b.raw).join('\n\n');}
});
document.getElementById('close-dialog').addEventListener('click',()=>dialog.close());
editButton.addEventListener('click',()=>{
  editing=!editing;document.body.classList.toggle('draft-editing',editing);
  for(const body of papers.querySelectorAll('.page-body'))body.contentEditable=String(editing);
  editButton.setAttribute('aria-pressed',String(editing));editButton.textContent=editing?'Finish editing':'Edit preview text';validate();
});
papers.addEventListener('input',validate);
new ResizeObserver(validate).observe(papers);
render();
