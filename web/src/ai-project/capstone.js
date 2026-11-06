import {aixoraDocument} from './assets/aixora/document.js?v=20261106-aixora';
export {aixoraDocument};

export function renderCapstoneHeader(){
  return '<p class="capstone-header-edition">'+aixoraDocument.edition+'</p><p class="capstone-header-description">'+aixoraDocument.headerHtml+'</p>';
}

// Static, same-origin publication reader. This performs no infrastructure work.
export function mountCapstoneView(root){
  const introduction=root.querySelector('[data-inference-introduction]');
  if(introduction)introduction.innerHTML=renderCapstoneHeader();
  const host=root.querySelector('[data-capstone-document]');
  if(!host)return {activate(){}};
  const shadow=host.attachShadow({mode:'open'}),owner=host.ownerDocument;
  const pages=owner.createElement('main');pages.className='sheets aixora-pages';pages.setAttribute('aria-label','AIXORA · Capstone Research Proposal');
  const styled=Promise.all(['assets/publication-v3.1-r3/publication.css','capstone-paper.css?v=20261106-aixora'].map(path=>{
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
    for(const [index,section] of aixoraDocument.sections.entries()){
      const link=owner.createElement('a');link.href='#'+section.id;link.dataset.capstoneJump=section.id;
      link.setAttribute('aria-label',section.title);
      const number=owner.createElement('span');number.textContent=index===0?'—':section.title==='Selected References'?'R':String(index).padStart(2,'0');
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
    pages.replaceChildren();const sheets=[];
    function nextPage(){
      const page=owner.createElement('article');page.className='sheet aixora-sheet';page.id='aixora-page-'+(sheets.length+1);
      page.innerHTML='<header class="run-head"><strong>AIXORA</strong><span>CAPSTONE RESEARCH PROPOSAL</span></header><div class="page-body"></div><footer class="folio"><span>NOVEMBER 2026</span><span class="number"></span></footer>';
      sheets.push(page);pages.append(page);return page.querySelector('.page-body');
    }
    const template=owner.createElement('template');
    template.innerHTML=aixoraDocument.blocks.map(block=>block.html).join('');
    const blocks=[...template.content.children];let body=nextPage();
    const fits=()=>{
      const bound=body.getBoundingClientRect();
      return [...body.children].every(e=>{const r=e.getBoundingClientRect();return r.bottom<=bound.bottom+.5&&r.right<=bound.right+.5;});
    };
    for(let i=0;i<blocks.length;){
      const unit=[blocks[i++]];
      // Keep a subsection together and keep introductory labels with their content.
      if(unit[0].tagName==='H3'){
        while(i<blocks.length&&!/^H[1-3]$/.test(blocks[i].tagName))unit.push(blocks[i++]);
      }else{
        const needsNext=e=>/^H[1-3]$/.test(e.tagName)||(e.tagName==='P'&&(e.textContent.trim()==='↓'||e.textContent.trim().endsWith(':')||(e.children.length===1&&e.firstElementChild.tagName==='STRONG'&&e.textContent===e.firstElementChild.textContent)));
        while(needsNext(unit.at(-1))&&i<blocks.length)unit.push(blocks[i++]);
        if(unit[0].tagName==='H2'&&blocks[i]?.tagName==='TABLE')unit.push(blocks[i++]);
      }
      const hadContent=body.children.length>0;body.append(...unit);
      if(!fits()&&hadContent){unit.forEach(e=>e.remove());body=nextPage();body.append(...unit);}
      if(!fits())throw new Error('AIXORA source block exceeds the A4 content area');
    }
    sheets.forEach((sheet,i)=>{
      sheet.setAttribute('aria-label','AIXORA · Page '+(i+1)+' of '+sheets.length);
      sheet.querySelector('.number').textContent=String(i+1).padStart(2,'0')+' / '+sheets.length;
    });
    host.dataset.pageCount=String(sheets.length);host.dataset.sourceBlockCount=String(blocks.length);host.dataset.layoutErrors='[]';
  }
  async function activate(section){
    if(section!=='inference-autopilot'||pending)return;
    renderContents();if(loaded){fit();return;}
    pending=true;
    try{
      await styled;await Promise.all([owner.fonts.load('14px Inter'),owner.fonts.load('600 14px Inter'),owner.fonts.load('600 23px Cinzel')]);await owner.fonts.ready;
      if(host.closest('[role="tabpanel"]').hidden)return;
      paginate();loaded=true;renderContents();fit();root._proposalReader?.refresh();
    }catch(error){
      host.dataset.layoutErrors=JSON.stringify([String(error.message)]);
      const notice=owner.createElement('p');notice.setAttribute('role','status');notice.textContent='AIXORA could not be laid out. The exact Markdown source remains available in Explore.';pages.replaceChildren(notice);
    }finally{pending=false;}
  }
  const resize=new ResizeObserver(fit);resize.observe(host);
  return {activate};
}
