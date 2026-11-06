import {aixoraDocument} from './assets/aixora/document.js?v=20261106-editorial';
import {aixoraLayout} from './assets/aixora/layout.js?v=20261106-editorial';
export {aixoraDocument,aixoraLayout};
export const aixoraBodySections=aixoraDocument.sections.slice(1);

export function renderCapstoneHeader(){
  const block=(index,className)=>aixoraDocument.blocks[index-1].html.replace(/^<([a-z0-9]+)/,'<$1 class="'+className+'"');
  return block(2,'capstone-header-slogan')+'<p class="capstone-header-description">'+aixoraDocument.headerHtml+'</p><div class="capstone-header-credits">'+block(3,'capstone-header-program')+block(4,'capstone-header-owner')+'<p class="capstone-header-supervisor"><span>Supervisor</span><strong>Prof. Manzoor Khan</strong></p></div>'+block(5,'capstone-header-source-rule');
}

// Static, same-origin publication reader. This performs no infrastructure work.
export function mountCapstoneView(root){
  const introduction=root.querySelector('[data-inference-introduction]');
  if(introduction)introduction.innerHTML=renderCapstoneHeader();
  const host=root.querySelector('[data-capstone-document]');
  if(!host)return {activate(){}};
  const shadow=host.attachShadow({mode:'open'}),owner=host.ownerDocument;
  const pages=owner.createElement('main');pages.className='sheets aixora-pages';pages.setAttribute('aria-label','AIXORA · Capstone Research Proposal');
  const styled=Promise.all(['assets/publication-v3.1-r3/publication.css','capstone-paper.css?v=20261106-editorial'].map(path=>{
    const link=owner.createElement('link');link.rel='stylesheet';link.href=new URL(path,import.meta.url).href;
    const ready=new Promise((resolve,reject)=>{link.onload=resolve;link.onerror=reject;});shadow.append(link);return ready;
  }));
  shadow.append(pages);
  let loaded=false,pending=false;
  function fit(){
    const page=pages.firstElementChild;if(!page||!host.clientWidth)return;
    const scale=Math.min(1,host.clientWidth/parseFloat(getComputedStyle(page).width));
    host.style.setProperty('--assignment-screen-scale',String(scale));
  }
  function renderContents(){
    const nav=root.querySelector('[data-capstone-contents]');if(!nav)return;
    nav.replaceChildren();
    for(const [index,section] of aixoraBodySections.entries()){
      const link=owner.createElement('a');link.href='#'+section.id;link.dataset.capstoneJump=section.id;
      link.setAttribute('aria-label',section.title);
      const number=owner.createElement('span');number.textContent=section.title==='Selected References'?'R':String(index+1).padStart(2,'0');
      const title=owner.createElement('span');title.textContent=section.title.replace(/^\d+\.\s*/, '');link.append(number,title);nav.append(link);
    }
    const count=root.querySelector('[data-capstone-pages]');
    if(count&&loaded)count.textContent=host.dataset.pageCount+' pages · Capstone Research Proposal';
  }
  root.addEventListener('capstone-navigation-updated',renderContents);
  root.addEventListener('click',event=>{
    const link=event.target.closest('[data-capstone-jump]');if(!link)return;
    event.preventDefault();
    const target=shadow.getElementById(link.dataset.capstoneJump);if(!target)return;
    root._capstoneAnchor=target;target.focus({preventScroll:true});
    const offset=Math.max(root.querySelector('.sourcing-header')?.getBoundingClientRect().bottom||0,owner.querySelector('#workspace-header')?.getBoundingClientRect().bottom||0)+20;
    window.scrollTo({top:Math.max(0,target.getBoundingClientRect().top+window.scrollY-offset),behavior:'instant'});
    root._proposalReader?.refresh();
  });
  function paginate(){
    if(aixoraLayout.sourceSha256!==aixoraDocument.sourceSha256)throw new Error('AIXORA layout source mismatch');
    pages.replaceChildren();
    const template=owner.createElement('template');template.innerHTML=aixoraDocument.blocks.map(b=>b.html).join('');
    const nodes=new Map([...template.content.children].map(node=>[Number(node.dataset.sourceBlock.split('-').at(-1)),node]));
    const used=[...aixoraLayout.headerBlocks];
    for(const [index,spec] of aixoraLayout.pages.entries()){
      const page=owner.createElement('article');page.className='sheet aixora-sheet aixora-'+spec.kind;page.id='aixora-page-'+(index+1);page.tabIndex=-1;
      page.setAttribute('aria-label','AIXORA · Page '+(index+1)+' of '+aixoraLayout.pages.length);
      page.innerHTML='<header class="run-head"><strong>AIXORA</strong><span>CAPSTONE RESEARCH PROPOSAL</span></header><div class="page-body"></div><footer class="folio"><span>NOVEMBER 2026</span><span class="number">'+String(index+1).padStart(2,'0')+' / '+aixoraLayout.pages.length+'</span></footer>';
      const body=page.querySelector('.page-body');
      for(let n=spec.range[0];n<=spec.range[1];n++){body.append(nodes.get(n));used.push(n);}
      for(const [n,className] of Object.entries(spec.marks))nodes.get(Number(n)).classList.add(className);
      for(const [from,to,className] of spec.groups){
        const first=nodes.get(from),wrap=owner.createElement('section');wrap.className=className;first.before(wrap);
        for(let n=from;n<=to;n++)wrap.append(nodes.get(n));
      }
      pages.append(page);
    }
    if(used.length!==aixoraDocument.blocks.length||used.some((n,i)=>n!==i+1))throw new Error('AIXORA source coverage mismatch');
    const errors=[];
    for(const page of pages.children){
      const body=page.querySelector('.page-body'),bound=body.getBoundingClientRect();
      for(const e of body.querySelectorAll('*')){const r=e.getBoundingClientRect();if(r.width&&r.height&&(r.left<bound.left-1||r.right>bound.right+1||r.top<bound.top-1||r.bottom>bound.bottom+1))errors.push(page.id);}
    }
    host.dataset.pageCount=String(aixoraLayout.pages.length);host.dataset.sourceBlockCount=String(used.length-aixoraLayout.headerBlocks.length);host.dataset.layoutErrors=JSON.stringify([...new Set(errors)]);
    if(errors.length)throw new Error('AIXORA content exceeds its page bounds: '+[...new Set(errors)].join(', '));
  }

  async function activate(section){
    if(section!=='inference-autopilot'||pending)return;
    const title=root.querySelector('#projects-title');if(title)title.dataset.sourceBlock=aixoraDocument.blocks[0].key;
    renderContents();if(loaded){fit();return;}
    pending=true;
    try{
      await styled;await Promise.all([owner.fonts.load('14px Inter'),owner.fonts.load('600 14px Inter'),owner.fonts.load('600 23px Cinzel'),owner.fonts.load('italic 17px SourceSerif')]);await owner.fonts.ready;
      if(host.closest('[role="tabpanel"]').hidden)return;
      paginate();loaded=true;renderContents();fit();root._proposalReader?.refresh();
    }catch(error){
      host.dataset.layoutErrors=JSON.stringify([String(error.message)]);
      const notice=owner.createElement('p');notice.setAttribute('role','status');notice.textContent='AIXORA could not be laid out. The exact Markdown source remains available in Explore.';if(!pages.children.length)pages.append(notice);else pages.prepend(notice);
    }finally{pending=false;}
  }
  const resize=new ResizeObserver(fit);resize.observe(host);
  return {activate};
}
