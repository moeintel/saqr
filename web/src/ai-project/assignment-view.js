import {mountPublication} from './assets/publication-v3.1-r3/paginate.js';
import {mountMasterProposal} from './assets/master-2026-11-09-reader/reader.js?v=20261109-proposal-layout';

// Same-origin static documents; no case or runtime API calls.
export function mountAssignmentView(root,{proposal=false}={}) {
  const host=root.querySelector(proposal?'[data-proposal-document]':'[data-assignment-document]');
  const sectionId=proposal?'implementation':'assignment-2';
  if(host)host.dataset.publicationKind=proposal?'proposal':'assignment';
  let prepared=false,loaded=false,pending=false;
  const jump=id=>{
    const target=host.shadowRoot?.getElementById(id);if(!target)return;
    const header=root.querySelector('.sourcing-header');
    const appHeader=document.querySelector('#workspace-header');
    const headerBottom=root.dataset.freezeHeader==='true'?header?.getBoundingClientRect().bottom||0:0;
    const offset=Math.max(headerBottom,appHeader?.getBoundingClientRect().bottom||0)+20;
    const top=target.getBoundingClientRect().top+window.scrollY-offset;
    window.scrollTo({top,left:0,behavior:'instant'});
    root._proposalReader?.refresh();
  };
  root.addEventListener('click',event=>{
    if(root.dataset.activePanel!==sectionId)return;
    const link=event.target.closest('[data-assignment-jump]');
    if(link){event.preventDefault();jump(link.dataset.assignmentJump);}
  });
  function renderContents() {
    const contents=root.querySelector(proposal?'[data-proposal-publication-contents]':'[data-assignment-contents]');
    const template=host?.shadowRoot?.querySelector('#document-source');
    const plan=host?.shadowRoot?.querySelector('#page-plan');
    if(!contents||!template||!plan)return;
    contents.replaceChildren();
    const cover=host.shadowRoot.getElementById('proposal-cover');
    if(cover){
      const link=document.createElement('a');
      link.href='#'+cover.id;link.dataset.assignmentJump=cover.id;
      const label=document.createElement('span');label.textContent='—';
      const title=document.createElement('span');title.textContent=cover.getAttribute('aria-label');
      link.append(label,title);contents.append(link);
    }
    for(const [index,page] of JSON.parse(plan.textContent).entries()){
      const id='page-'+(index+1);
      const link=document.createElement('a');link.href='#'+id;link.dataset.assignmentJump=id;
      const label=document.createElement('span');label.textContent=String(index+1).padStart(2,'0');
      link.setAttribute('aria-label',`${index+1}. ${page.title}`);
      const title=document.createElement('span');title.textContent=page.title;
      link.append(label,title);contents.append(link);
    }
    const count=root.querySelector(proposal?'[data-proposal-pages]':'[data-assignment-pages]');
    if(count&&host.dataset.pageCount)count.textContent=`${host.dataset.pageCount} pages · ${proposal?'Project proposal':'Main document and annex'}`;
  }
  root.addEventListener('assignment-navigation-updated',renderContents);
  host?.addEventListener('assignment-ready',()=>{renderContents();});
  async function activate(section) {
    if(section!==sectionId||pending||!host)return;
    if(loaded){renderContents();return;}
    pending=true;
    try {
      if(!prepared){
        const file=proposal?'master-2026-11-09-editorial/proposal.html':'publication-v3.1-r3/assignment.html';
        const url=new URL(`./assets/${file}`,import.meta.url);
        const response=await fetch(url);
        if(!response.ok)throw new Error('Document unavailable');
        const source=new DOMParser().parseFromString(await response.text(),'text/html');
        const template=source.querySelector('#document-source'),toolbar=source.querySelector('.toolbar'),plan=source.querySelector('#page-plan');
        const cover=source.querySelector('#proposal-cover-source');
        if(!template||!toolbar||!plan||(proposal&&!cover))throw new Error('Document incomplete');
        const shadow=host.shadowRoot||host.attachShadow({mode:'open'});
        const css=document.createElement('link');css.rel='stylesheet';css.href=new URL('publication.css',url).href;
        const styled=new Promise((resolve,reject)=>{css.onload=resolve;css.onerror=reject;});
        const pages=document.createElement('main');pages.className='sheets';pages.setAttribute('aria-label',proposal?'Approved project proposal':'Assignment 2 and technical annex');
        const fit=document.createElement('style');
        // Render A4 text at its authored size before scaling the painted page.
        // This keeps font rounding from changing the approved page breaks.
        fit.textContent=`@media screen {
          :host .sheets { align-items: start; overflow: clip; }
          :host .sheets > .sheet {
            zoom: calc(1 / var(--workspace-fit,1));
            transform: scale(var(--workspace-fit,1));
            transform-origin: top left;
            margin-block-end: calc((var(--workspace-fit,1) - 1) * 297mm);
          }
        }`;
        shadow.replaceChildren(css,fit,toolbar,template,plan,pages);
        if(cover)shadow.append(cover);
        const sourceNotes=source.querySelector('.proposal-source-notes');
        if(sourceNotes)shadow.append(sourceNotes);
        for(const link of shadow.querySelectorAll('a[href]')){
          if(!link.getAttribute('href').startsWith('#'))link.href=new URL(link.getAttribute('href'),url).href;
        }
        for(const section of [template,cover]){
          if(!section)continue;
          for(const image of section.content.querySelectorAll('img[src]'))image.src=new URL(image.getAttribute('src'),url).href;
        }
        for(const link of template.content.querySelectorAll('a[href]'))if(!link.getAttribute('href').startsWith('#'))link.href=new URL(link.getAttribute('href'),url).href;
        shadow.addEventListener('click',event=>{
          const link=event.target.closest('a[href^="#"]');
          if(link){event.preventDefault();jump(link.getAttribute('href').slice(1));}
        });
        await styled;prepared=true;
      }
      if(host.closest('[role="tabpanel"]').hidden)return;
      host.replaceChildren();
      const mount=proposal?mountMasterProposal:mountPublication;
      await mount(host.shadowRoot);
      // Hidden panels have no measurable page bounds; rebuild on return.
      if(host.closest('[role="tabpanel"]').hidden){
        host.shadowRoot.querySelector('.sheets')?.replaceChildren();
        delete host.dataset.pageCount;
        return;
      }
      loaded=true;
    } catch {
      const notice=document.createElement('p');notice.setAttribute('role','status');
      notice.textContent=proposal
        ? 'Project proposal could not load. Select another tile and try again.'
        : 'Assignment 2 could not load. Use Open full document above, or select another tile and try again.';
      (host.shadowRoot||host).replaceChildren(notice);prepared=false;
    } finally {pending=false;}
  }
  return {activate};
}
