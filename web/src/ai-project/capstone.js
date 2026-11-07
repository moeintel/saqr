import {renderAixoraCover} from './assets/aixora/cover-preview.js?v=20261107-cover-colors';
import {strataLockup} from './assets/aixora/strata-brand.js';
import {aixoraDocument} from './assets/aixora/document.js?v=20261106-editorial';
import {aixoraLayout} from './assets/aixora/layout.js?v=20261106-editorial';
import {aixoraInvestment as aixoraNote} from './assets/aixora/investment-note.js?v=20261107-investment';
import {classicArchitectureHtml,classicArchitectureTitle} from './assets/aixora/classic-architecture.js';
import {revisedOpeningHtml} from './assets/aixora/revised-opening.js';
export {aixoraDocument,aixoraLayout};
export {aixoraNote};
const proposalGuide=[
  {title:'Problem',description:'Motivation, hypotheses and research question'},
  {title:'Proposed solution',description:'Use cases, inputs and outputs'},
  {title:'Architecture',description:'How the platform recommends, executes and learns'},
  {title:'Evaluation',description:'Study design, baselines and measures'},
  {title:'Delivery plan',description:'Build phases, deliverables and scope'},
  {title:'Related work and next steps',description:'Existing tools, future directions and references'}
];
export const aixoraBodySections=aixoraNote.pages.map((_,index)=>({
  id:'aixora-note-'+(index+1),
  number:String(index+1).padStart(2,'0'),
  ...proposalGuide[index]
}));
const architectureDetails=new Map(aixoraNote.architecture.map(detail=>[detail.id,detail]));

export function renderCapstoneNotePage(spec,index){
  const section=aixoraBodySections[index];
  const pageNumber=section.number+' / '+aixoraNote.pages.length;
  const sectionLabel=section.number+' / '+section.title;
  const footer='<footer class="folio"><span>NOVEMBER 2026 · MBZUAI · MOHAMMAD ABU JAFAR</span><strong>'+pageNumber+'</strong></footer>';
  const runningHead=label=>'<header class="run-head"><strong>AIXORA</strong>'+label+'</header>';
  const ordinaryHead=runningHead('<span data-capstone-section-label>'+sectionLabel+'</span>');
  if(index===0)return ordinaryHead+revisedOpeningHtml+footer;
  const title=spec.title.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const headingAttributes=' id="'+section.id+'" data-capstone-heading tabindex="-1"';
  if(spec.architecture){
    const label='<h2 class="page-title"'+headingAttributes+' data-capstone-section-label>'+sectionLabel+'</h2>';
    return runningHead(label)+'<h3 class="classic-page-title">'+classicArchitectureTitle+'</h3><div class="page-body">'+classicArchitectureHtml+'</div><footer class="folio"><span>CORE · RECOMMENDATION MODE · HIGH-IMPACT CHANGES NEED HUMAN APPROVAL</span><strong>'+pageNumber+'</strong></footer>';
  }
  return ordinaryHead+'<div class="page-body"><h2 class="page-title"'+headingAttributes+'>'+title+'</h2><div class="page-content">'+spec.html+'</div></div>'+footer;
}

export function renderCapstoneHeader(){
  const block=(index,className)=>aixoraDocument.blocks[index-1].html.replace(/^<([a-z0-9]+)/,'<$1 class="'+className+'"');
  const program='<p class="capstone-header-program" data-display-variant="short"><strong>MAAI Class of 2027 | MBZUAI</strong></p>';
  const owner='<p class="capstone-header-owner" data-display-variant="short"><span>Proposed by</span><strong>Mohammad Abu Jafar</strong><time datetime="2026-11">November 2026</time></p>';
  return block(2,'capstone-header-slogan')+'<p class="capstone-header-description">'+aixoraDocument.headerHtml+'</p><div class="capstone-header-credits">'+program+owner+'<p class="capstone-header-supervisor"><span>Supervisor</span><strong>Prof. Manzoor Khan</strong></p></div>'+block(5,'capstone-header-source-rule');
}

// Static, same-origin publication reader. This performs no infrastructure work.
export function mountCapstoneView(root){
  const introduction=root.querySelector('[data-inference-introduction]');
  if(introduction)introduction.innerHTML=renderCapstoneHeader();
  const host=root.querySelector('[data-capstone-document]');
  if(!host)return {activate(){}};
  const shadow=host.attachShadow({mode:'open'}),owner=host.ownerDocument;
  const pages=owner.createElement('main');pages.className='sheets aixora-pages aixora-investment investment';pages.setAttribute('aria-label','AIXORA · Investment Memorandum');
  const styled=Promise.all(['assets/aixora/investment-note.css?v=20261107-investment','assets/aixora/submission-polish.css?v=20261107-annotations','assets/aixora/classic-architecture.css','assets/aixora/revised-opening.css?v=20261107-proposal-editorial','assets/aixora/proposal-editorial.css?v=20261107-prose','assets/aixora/cover-preview.css?v=20261107-compact-cover'].map(path=>{
    const link=owner.createElement('link');link.rel='stylesheet';link.href=new URL(path,import.meta.url).href;
    const ready=new Promise((resolve,reject)=>{link.onload=resolve;link.onerror=reject;});shadow.append(link);return ready;
  }));
  const detail=owner.createElement('dialog');
  detail.id='classic-architecture-detail';
  detail.setAttribute('aria-labelledby','classic-detail-title');
  detail.innerHTML='<header><h2 id="classic-detail-title"></h2><form method="dialog"><button autofocus>Close</button></form></header><div id="dialog-body"><p class="classic-detail-copy"></p><p class="classic-detail-source"></p></div>';
  shadow.append(pages,detail);
  let loaded=false,pending=false;
  function fit(){
    if(!loaded||!host.clientWidth)return;
    const paper=getComputedStyle(pages);
    const scale=Math.min(1,host.clientWidth/parseFloat(paper.width));
    host.style.setProperty('--aixora-reader-scale',String(scale));
    host.style.setProperty('--aixora-reader-height',Math.ceil(parseFloat(paper.height)*scale)+'px');
  }
  function renderContents(){
    const nav=root.querySelector('[data-capstone-contents]');if(!nav)return;
    nav.replaceChildren();
    for(const [index,section] of aixoraBodySections.entries()){
      const link=owner.createElement('a');link.href='#'+section.id;link.dataset.capstoneJump=section.id;
      link.setAttribute('aria-label',section.number+' / '+section.title);
      const number=owner.createElement('span');number.textContent=section.number;
      const copy=owner.createElement('span'),title=owner.createElement('strong'),description=owner.createElement('small');
      title.textContent=section.title;description.textContent=section.description;copy.append(title,description);link.append(number,copy);nav.append(link);
      if(index===0){
        const shortcuts=owner.createElement('div');shortcuts.className='capstone-topic-shortcuts';
        for(const [id,label] of [['aixora-motivation','Motivation'],['aixora-research-question','Research question']]){
          const topic=owner.createElement('a');topic.href='#'+id;topic.dataset.capstoneTopicJump=id;topic.textContent=label;shortcuts.append(topic);
        }
        nav.append(shortcuts);
      }
    }
    const count=root.querySelector('[data-capstone-pages]');
    if(count&&loaded)count.textContent='Cover + '+host.dataset.pageCount+' pages';
  }
  function scrollToPaper(target){
    const workspaceHeader=owner.querySelector('#workspace-header')?.getBoundingClientRect().bottom||0;
    const frozenHeader=root.dataset.freezeHeader==='true'?root.querySelector('.sourcing-header')?.getBoundingClientRect().bottom||0:0;
    const top=target.getBoundingClientRect().top+window.scrollY-Math.max(workspaceHeader,frozenHeader)-20;
    window.scrollTo({top:Math.max(0,top),behavior:'instant'});
    root._proposalReader?.refresh();
  }
  root.addEventListener('capstone-navigation-updated',renderContents);
  root.addEventListener('click',event=>{
    const link=event.target.closest('[data-capstone-jump],[data-capstone-topic-jump]');if(!link)return;
    event.preventDefault();
    const target=shadow.getElementById(link.dataset.capstoneTopicJump||link.dataset.capstoneJump);if(!target)return;
    root._capstoneAnchor=target.closest('.sheet')?.querySelector('[data-capstone-heading]')||target;target.focus({preventScroll:true});
    scrollToPaper(link.dataset.capstoneTopicJump?target:(target.closest('.sheet')||target));
  });
  shadow.addEventListener('click',event=>{
    const component=event.target.closest('button[data-arch]');
    if(component){
      const record=architectureDetails.get(component.dataset.arch);
      if(!record)return;
      detail.querySelector('h2').textContent=record.originalTitle;
      detail.querySelector('.classic-detail-copy').textContent=record.originalText;
      detail.querySelector('.classic-detail-source').textContent=record.source+' · '+record.treatment;
      detail.showModal();
      return;
    }
    const link=event.target.closest('.feedback-return,.portrait-pool-link,.classic-sheet .return-link');if(!link)return;
    const target=shadow.getElementById(link.getAttribute('href').slice(1));if(!target)return;
    event.preventDefault();
    scrollToPaper(target);
  });
  function paginate(){
    if(aixoraNote.sourceSha256!==aixoraDocument.sourceSha256)throw new Error('AIXORA note source mismatch');
    pages.replaceChildren();
    for(const [index,spec] of aixoraNote.pages.entries()){
      const page=owner.createElement('article');page.className='sheet aixora-sheet '+(index===0?'opening hybrid-opening':spec.cls);page.id='aixora-page-'+(index+1);page.tabIndex=-1;
      if(spec.architecture)page.classList.add('classic-sheet');
      else if(index!==0)page.classList.add('editorial-sheet');
      page.setAttribute('aria-label','AIXORA · Page '+(index+1)+' of '+aixoraNote.pages.length);
      page.innerHTML=renderCapstoneNotePage(spec,index);
      pages.append(page);
    }
    const errors=[];
    for(const page of pages.children){
      const body=page.querySelector('.page-body'),bound=body.getBoundingClientRect();
      for(const e of body.querySelectorAll('*')){const r=e.getBoundingClientRect();if(r.width&&r.height&&(r.left<bound.left-1||r.right>bound.right+1||r.top<bound.top-1||r.bottom>bound.bottom+1))errors.push(page.id);}
    }
    pages.insertAdjacentHTML('afterbegin',renderAixoraCover(aixoraDocument));
    host.dataset.pageCount=String(aixoraNote.pages.length);host.dataset.edition=aixoraNote.name;host.dataset.layoutErrors=JSON.stringify([...new Set(errors)]);
    if(errors.length)throw new Error('AIXORA content exceeds its page bounds: '+[...new Set(errors)].join(', '));
  }

  async function activate(section){
    if(section!=='inference-autopilot')return;
    const title=root.querySelector('#projects-title');
    if(title){
      title.dataset.sourceBlock=aixoraDocument.blocks[0].key;
      if(!title.querySelector('.aixora-strata-lockup'))title.innerHTML=strataLockup+'<span class="aixora-strata-title">AIXORA</span>';
    }
    if(pending)return;
    renderContents();if(loaded){fit();return;}
    pending=true;
    try{
      await styled;await Promise.all([owner.fonts.load('14px Inter'),owner.fonts.load('600 14px Inter'),owner.fonts.load('600 32px AixoraNoteCinzel'),owner.fonts.load('italic 20px AixoraEditorialSerif'),owner.fonts.load('43px AixoraInvestmentDisplay')]);await owner.fonts.ready;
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
