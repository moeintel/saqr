import {createProposalStatus,proposalStatusStyles} from './proposal-current-status.js';
// Same-origin static documents; no case or runtime API calls.
export function mountAssignmentView(root,{proposal=false}={}) {
  const host=root.querySelector(proposal?'[data-proposal-document]':'[data-assignment-document]');
  const sectionId=proposal?'implementation':'assignment-2';
  if(host)host.dataset.publicationKind=proposal?'proposal':'assignment';
  let prepared=false,loaded=false,pending=false;
  let pageLinks,statusView;
  const jump=id=>{
    const target=host.shadowRoot?.getElementById(id);if(!target)return;
    if(target.matches('details'))target.open=true;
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
    if(!contents||!host?.dataset.documentExtent)return;
    contents.replaceChildren(...pageLinks.map(link=>link.cloneNode(true)));
    const count=root.querySelector(proposal?'[data-proposal-pages]':'[data-assignment-pages]');
    if(count)count.textContent=host.dataset.documentExtent;
  }
  root.addEventListener('assignment-navigation-updated',renderContents);
  host?.addEventListener('assignment-ready',()=>{renderContents();});
  async function activate(section) {
    const panel=host?.closest('[data-sourcing-panel]');
    if(section!==sectionId){statusView?.cancel();return;}
    if(pending||!panel)return;
    if(loaded){renderContents();statusView?.refresh();return;}
    pending=true;
    try {
      if(!prepared){
        const file='fall-2026-v0.11-reader/proposal.html';
        const url=new URL(`./assets/${file}`,import.meta.url);
        const response=await fetch(url);
        if(!response.ok)throw new Error('Document unavailable');
        const source=new DOMParser().parseFromString(await response.text(),'text/html');
        const pages=source.querySelector('.sheets');
        if(!pages?.querySelector('#proposal-cover'))throw new Error('Document incomplete');
        const shadow=host.shadowRoot||host.attachShadow({mode:'open'});
        const css=document.createElement('link');css.rel='stylesheet';css.href=new URL('publication.css',url).href;
        const styled=new Promise((resolve,reject)=>{css.onload=resolve;css.onerror=reject;});
        pageLinks=[...source.querySelectorAll('.preview-index a')];
        for(const link of pageLinks)link.dataset.assignmentJump=link.getAttribute('href').slice(1);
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
        statusView=createProposalStatus(document,location.origin);
        fit.textContent+=proposalStatusStyles;
        shadow.replaceChildren(css,fit,statusView.element,pages);
        if(pages.dataset.readerMode==='flow')host.dataset.readerMode='flow';
        const sourceNotes=source.querySelector('.proposal-source-notes');
        if(sourceNotes)shadow.append(sourceNotes);
        for(const link of shadow.querySelectorAll('a[href]')){
          if(!link.getAttribute('href').startsWith('#'))link.href=new URL(link.getAttribute('href'),url).href;
        }
        for(const image of pages.querySelectorAll('img[src]'))image.src=new URL(image.getAttribute('src'),url).href;
        shadow.addEventListener('click',event=>{
          const link=event.target.closest('a[href^="#"]');
          if(link){event.preventDefault();jump(link.getAttribute('href').slice(1));}
        });
        await styled;prepared=true;
      }
      if(panel.hidden)return;
      const pages=host.shadowRoot.querySelector('.sheets');
      await Promise.all([...pages.querySelectorAll('img')].map(image=>image.decode()));
      if(panel.hidden)return;
      host.replaceChildren();
      host.dataset.pageCount=pages.dataset.readerMode==='flow'?'':String(pages.children.length);
      host.dataset.documentExtent=pages.dataset.documentExtent||`${pages.children.length} pages · ${proposal?'Project proposal':'Main document and annex'}`;
      host.dispatchEvent(new CustomEvent('assignment-ready',{bubbles:true}));
      loaded=true;statusView.refresh();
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
