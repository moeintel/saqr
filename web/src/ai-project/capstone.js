import {aixoraDocument} from './assets/aixora/document.js?v=20261106-editorial';
import {aixoraLayout} from './assets/aixora/layout.js?v=20261106-editorial';
import {aixoraInvestment as aixoraNote} from './assets/aixora/investment-note.js?v=20261107-investment';
import {classicArchitectureHtml,classicArchitectureTitle} from './assets/aixora/classic-architecture.js';
import {noteIcon} from './assets/aixora/annotated-note.js';
export {aixoraDocument,aixoraLayout};
export {aixoraNote};
const proposalGuide=[
  {title:'Why this problem matters',description:'Problem, motivation and research question'},
  {title:'What AIXORA proposes',description:'Proposed solution, inputs and outputs'},
  {title:'How AIXORA is designed',description:'System architecture and responsibilities'},
  {title:'How it will be evaluated',description:'Study design, baselines and measures'},
  {title:'What the capstone will deliver',description:'Build plan, outputs and scope limits'},
  {title:'Existing tools and next steps',description:'Related work, future direction and references'}
];
export const aixoraBodySections=aixoraNote.pages.map((page,index)=>({id:'aixora-note-'+(index+1),...proposalGuide[index],kicker:proposalGuide[index].title.toUpperCase()}));
const architectureDetails=new Map(aixoraNote.architecture.map(detail=>[detail.id,detail]));

export function renderCapstoneNotePage(spec,index){
  const displayTitle=spec.architecture?aixoraBodySections[index].title:spec.title;
  const title=displayTitle.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const heading=index===0?'h1':'h2';
  const label='<'+heading+' class="page-title" id="aixora-note-'+(index+1)+'"'+(spec.architecture?' data-capstone-section-label':'')+' data-capstone-heading tabindex="-1">'+title+'</'+heading+'>';
  const pageNumber=String(index+1).padStart(2,'0')+' / '+aixoraNote.pages.length;
  if(spec.architecture){
    return '<header class="run-head"><strong>AIXORA</strong>'+label+'</header><h3 class="classic-page-title">'+classicArchitectureTitle+'</h3><div class="page-body">'+classicArchitectureHtml+'</div><footer class="folio"><span>CORE · RECOMMENDATION MODE · HIGH-IMPACT CHANGES NEED HUMAN APPROVAL</span><strong>'+pageNumber+'</strong></footer>';
  }
  const icons={'CUSTOMER HYPOTHESIS':'person','VALUE HYPOTHESIS':'chart','RISK TO THE THESIS':'shield'};
  let body=spec.html.replace(/<span class="micro">(CUSTOMER HYPOTHESIS|VALUE HYPOTHESIS|RISK TO THE THESIS)<\/span>/g,(match,name)=>match+'<span class="hypothesis-icon">'+noteIcon(icons[name])+'</span>');
  if(index===0){
    body=body.replace('<p class="lead">','<h3 class="proposal-topic" id="aixora-problem" tabindex="-1">The problem: workload settings and resources affect each other</h3><p class="lead">')
      .replace(/(<blockquote class="investment-statement">[\s\S]*?<\/blockquote>)/,'<section class="proposal-motivation"><h3 class="proposal-topic" id="aixora-motivation" tabindex="-1">The motivation: better decisions for each workload</h3>$1</section>')
      .replace('FORMAL RESEARCH QUESTION · SOURCE WORDING','RESEARCH QUESTION')
      .replace('<blockquote class="research-question">','<blockquote id="aixora-research-question" tabindex="-1" class="research-question">');
  }
  return '<header class="run-head"><strong>AIXORA</strong></header><div class="page-body"><p class="page-kicker" data-capstone-section-label>'+aixoraBodySections[index].kicker+'</p>'+label+'<div class="page-content">'+body+'</div></div><footer class="folio"><span>NOVEMBER 2026 · MBZUAI · MOHAMMAD ABU JAFAR</span><strong>'+pageNumber+'</strong></footer>';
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
  const styled=Promise.all(['assets/aixora/investment-note.css?v=20261107-investment','assets/aixora/submission-polish.css?v=20261107-annotations','assets/aixora/classic-architecture.css'].map(path=>{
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
    if(count&&loaded)count.textContent=host.dataset.pageCount+' pages';
  }
  root.addEventListener('capstone-navigation-updated',renderContents);
  root.addEventListener('click',event=>{
    const link=event.target.closest('[data-capstone-jump],[data-capstone-topic-jump]');if(!link)return;
    event.preventDefault();
    const target=shadow.getElementById(link.dataset.capstoneTopicJump||link.dataset.capstoneJump);if(!target)return;
    root._capstoneAnchor=target.closest('.sheet')?.querySelector('[data-capstone-heading]')||target;target.focus({preventScroll:true});
    const offset=Math.max(root.querySelector('.sourcing-header')?.getBoundingClientRect().bottom||0,owner.querySelector('#workspace-header')?.getBoundingClientRect().bottom||0)+20;
    const paper=link.dataset.capstoneTopicJump?target:(target.closest('.sheet')||target);
    window.scrollTo({top:Math.max(0,paper.getBoundingClientRect().top+window.scrollY-offset),behavior:'instant'});
    root._proposalReader?.refresh();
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
    const offset=Math.max(root.querySelector('.sourcing-header')?.getBoundingClientRect().bottom||0,owner.querySelector('#workspace-header')?.getBoundingClientRect().bottom||0)+20;
    window.scrollTo({top:Math.max(0,target.getBoundingClientRect().top+window.scrollY-offset),behavior:'instant'});
    root._proposalReader?.refresh();
  });
  function paginate(){
    if(aixoraNote.sourceSha256!==aixoraDocument.sourceSha256)throw new Error('AIXORA note source mismatch');
    pages.replaceChildren();
    for(const [index,spec] of aixoraNote.pages.entries()){
      const page=owner.createElement('article');page.className='sheet aixora-sheet '+spec.cls;page.id='aixora-page-'+(index+1);page.tabIndex=-1;
      if(spec.architecture)page.classList.add('classic-sheet');
      page.setAttribute('aria-label','AIXORA · Page '+(index+1)+' of '+aixoraNote.pages.length);
      page.innerHTML=renderCapstoneNotePage(spec,index);
      pages.append(page);
    }
    const errors=[];
    for(const page of pages.children){
      const body=page.querySelector('.page-body'),bound=body.getBoundingClientRect();
      for(const e of body.querySelectorAll('*')){const r=e.getBoundingClientRect();if(r.width&&r.height&&(r.left<bound.left-1||r.right>bound.right+1||r.top<bound.top-1||r.bottom>bound.bottom+1))errors.push(page.id);}
    }
    host.dataset.pageCount=String(aixoraNote.pages.length);host.dataset.edition=aixoraNote.name;host.dataset.layoutErrors=JSON.stringify([...new Set(errors)]);
    if(errors.length)throw new Error('AIXORA content exceeds its page bounds: '+[...new Set(errors)].join(', '));
  }

  async function activate(section){
    if(section!=='inference-autopilot'||pending)return;
    const title=root.querySelector('#projects-title');if(title)title.dataset.sourceBlock=aixoraDocument.blocks[0].key;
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
