import {renderAixoraCover,strataInitial,strataLetters} from './assets/aixora/cover-preview.js?v=20261109-pitch-r2';
import {aixoraSummary} from './assets/aixora/approved-summary-r2.js';
import {aixoraDocument} from './assets/aixora/demand-capacity/document.js';
import {aixoraLayout} from './assets/aixora/layout.js?v=20261106-editorial';
import {aixoraInvestment as aixoraNote} from './assets/aixora/demand-capacity/investment-note.js';
import {classicArchitectureHtml,classicArchitectureTitle} from './assets/aixora/demand-capacity/classic-architecture.js';
import {revisedOpeningHtml} from './assets/aixora/demand-capacity/revised-opening.js';
export {aixoraDocument,aixoraLayout};

export {aixoraNote};
const proposalGuide=[
  {title:'Problem',description:'Background, motivation, hypotheses and research question'},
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
  const ordinaryHead='<header class="run-head"><span class="aixora-running-mark" role="img" aria-label="AIXORA">'+strataInitial+strataLetters+'</span><span data-capstone-section-label>'+sectionLabel+'</span></header>';
  if(index===0)return ordinaryHead+revisedOpeningHtml+footer;
  const title=spec.title.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const headingAttributes=' id="'+section.id+'" data-capstone-heading tabindex="-1"';
  if(spec.architecture){
    return ordinaryHead+'<div class="page-body"><h2 class="page-title classic-page-title"'+headingAttributes+'>'+classicArchitectureTitle+'</h2>'+classicArchitectureHtml+'</div><footer class="folio"><span>CORE · RECOMMENDATION MODE · HIGH-IMPACT CHANGES NEED HUMAN APPROVAL</span><strong>'+pageNumber+'</strong></footer>';
  }
  return ordinaryHead+'<div class="page-body"><h2 class="page-title"'+headingAttributes+'>'+title+'</h2><div class="page-content">'+spec.html+'</div></div>'+footer;
}

// Static, same-origin publication reader. This performs no infrastructure work.
export function mountCapstoneView(root){
  const host=root.querySelector('[data-capstone-document]');
  if(!host)return {activate(){}};
  const shadow=host.attachShadow({mode:'open'}),owner=host.ownerDocument;
  const pages=owner.createElement('main');pages.className='sheets aixora-pages aixora-investment investment';pages.setAttribute('aria-label','AIXORA capstone proposal');
  const styled=Promise.all(['assets/aixora/investment-note.css?v=20261107-investment','assets/aixora/submission-polish.css?v=20261107-annotations','assets/aixora/classic-architecture.css?v=20261108-submission-review','assets/aixora/revised-opening.css?v=20261108-cover-typography','assets/aixora/proposal-editorial.css?v=20261108-cover-typography','assets/aixora/cover-preview.css?v=20261109-compute-economics','assets/aixora/demand-capacity/layout.css?v=20261108-cover-16'].map(path=>{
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
  function scrollToPaper(target){
    const workspaceHeader=owner.querySelector('#workspace-header')?.getBoundingClientRect().bottom||0;
    const top=target.getBoundingClientRect().top+window.scrollY-workspaceHeader-20;
    window.scrollTo({top:Math.max(0,top),behavior:'instant'});
    root._proposalReader?.refresh();
  }
  shadow.addEventListener('click',event=>{
    const component=event.target.closest('button[data-arch]');
    if(component){
      const record=architectureDetails.get(component.dataset.arch);
      if(!record)return;
      detail.querySelector('h2').textContent=record.originalTitle;
      detail.querySelector('.classic-detail-copy').textContent=record.reviewText??record.originalText;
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
      const page=owner.createElement('article');page.className='sheet aixora-sheet '+(index===0?'opening hybrid-opening':spec.architecture?'classic-sheet':spec.cls);page.id='aixora-page-'+(index+1);page.tabIndex=-1;
      if(index!==0&&!spec.architecture)page.classList.add('editorial-sheet');
      page.setAttribute('aria-label','AIXORA · Page '+(index+1)+' of '+aixoraNote.pages.length);
      page.innerHTML=renderCapstoneNotePage(spec,index);
      pages.append(page);
    }
    const errors=[];
    for(const page of pages.children){
      const body=page.querySelector('.page-body'),bound=body.getBoundingClientRect();
      for(const e of body.querySelectorAll('*')){const r=e.getBoundingClientRect();if(r.width&&r.height&&(r.left<bound.left-1||r.right>bound.right+1||r.top<bound.top-1||r.bottom>bound.bottom+1))errors.push(page.id);}
    }
    pages.insertAdjacentHTML('afterbegin',renderAixoraCover(aixoraDocument,aixoraSummary));
    host.dataset.pageCount=String(aixoraNote.pages.length);host.dataset.edition=aixoraNote.name;host.dataset.layoutErrors=JSON.stringify([...new Set(errors)]);
    if(errors.length)throw new Error('AIXORA content exceeds its page bounds: '+[...new Set(errors)].join(', '));
  }

  async function activate(section){
    if(section!=='inference-autopilot')return;
    if(pending)return;
    if(loaded){fit();return;}
    pending=true;
    try{
      await styled;await Promise.all([owner.fonts.load('14px Inter'),owner.fonts.load('600 14px Inter'),owner.fonts.load('600 32px AixoraNoteCinzel'),owner.fonts.load('italic 20px AixoraEditorialSerif'),owner.fonts.load('43px AixoraInvestmentDisplay')]);await owner.fonts.ready;
      if(host.closest('[role="tabpanel"]').hidden)return;
      paginate();loaded=true;fit();root._proposalReader?.refresh();
    }catch(error){
      host.dataset.layoutErrors=JSON.stringify([String(error.message)]);
      const notice=owner.createElement('p');notice.setAttribute('role','status');notice.textContent='AIXORA could not be laid out. The proposal PDF is available below.';if(!pages.children.length)pages.append(notice);else pages.prepend(notice);
    }finally{pending=false;}
  }
  const resize=new ResizeObserver(fit);resize.observe(host);
  return {activate};
}
