import {mountPublication} from './assets/publication-v3.1-r3/paginate.js';

// Same-origin static documents; no case or runtime API calls.
export function mountAssignmentView(root,{proposal=false}={}) {
  const host=root.querySelector(proposal?'[data-proposal-document]':'[data-assignment-document]');
  const sectionId=proposal?'implementation':'assignment-2';
  if(host)host.dataset.publicationKind=proposal?'proposal':'assignment';
  let prepared=false,loaded=false,pending=false;
  let proposalLinks;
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
    if(!contents||!host.dataset.pageCount)return;
    if(proposal){
      contents.replaceChildren(...proposalLinks.map(link=>link.cloneNode(true)));
    }else{
      const plan=host.shadowRoot.querySelector('#page-plan');
      if(!plan)return;
      contents.replaceChildren();
      for(const [index,page] of JSON.parse(plan.textContent).entries()){
        const id='page-'+(index+1);
        const pageTitle=host.shadowRoot.getElementById(id)?.dataset.title || page.title;
        const link=document.createElement('a');link.href='#'+id;link.dataset.assignmentJump=id;
        const label=document.createElement('span');label.textContent=String(index+1).padStart(2,'0');
        link.setAttribute('aria-label',`${index+1}. ${pageTitle}`);
        const title=document.createElement('span');title.textContent=pageTitle;
        link.append(label,title);contents.append(link);
      }
    }
    const count=root.querySelector(proposal?'[data-proposal-pages]':'[data-assignment-pages]');
    if(count&&host.dataset.pageCount)count.textContent=`${host.dataset.pageCount} pages · ${proposal?'Project proposal':'Main document and annex'}`;
  }
  root.addEventListener('assignment-navigation-updated',renderContents);
  host?.addEventListener('assignment-ready',()=>{renderContents();});
  async function activate(section) {
    const panel=host?.closest('[data-sourcing-panel]');
    if(section!==sectionId||pending||!panel)return;
    if(loaded){renderContents();return;}
    pending=true;
    try {
      if(!prepared){
        const file=proposal?'fall-2026-approved-reader/proposal.html':'publication-v3.1-r3/assignment.html';
        const url=new URL(`./assets/${file}`,import.meta.url);
        const response=await fetch(url);
        if(!response.ok)throw new Error('Document unavailable');
        const source=new DOMParser().parseFromString(await response.text(),'text/html');
        const template=source.querySelector('#document-source'),toolbar=source.querySelector('.toolbar'),plan=source.querySelector('#page-plan');
        const pages=proposal?source.querySelector('.sheets'):document.createElement('main');
        if(proposal ? !pages?.querySelector('#proposal-cover') : !template||!toolbar||!plan)throw new Error('Document incomplete');
        const shadow=host.shadowRoot||host.attachShadow({mode:'open'});
        const css=document.createElement('link');css.rel='stylesheet';css.href=new URL('publication.css',url).href;
        const styled=new Promise((resolve,reject)=>{css.onload=resolve;css.onerror=reject;});
        if(proposal){
          proposalLinks=[...source.querySelectorAll('.preview-index a')];
          for(const link of proposalLinks)link.dataset.assignmentJump=link.getAttribute('href').slice(1);
        }else{
          pages.className='sheets';
          pages.setAttribute('aria-label','Assignment 2 and technical annex');
        }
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
        if(proposal)shadow.replaceChildren(css,fit,pages);
        else shadow.replaceChildren(css,fit,toolbar,template,plan,pages);
        const sourceNotes=source.querySelector('.proposal-source-notes');
        if(sourceNotes)shadow.append(sourceNotes);
        for(const link of shadow.querySelectorAll('a[href]')){
          if(!link.getAttribute('href').startsWith('#'))link.href=new URL(link.getAttribute('href'),url).href;
        }
        const imageSource=proposal?pages:template.content;
        for(const image of imageSource.querySelectorAll('img[src]'))image.src=new URL(image.getAttribute('src'),url).href;
        if(template)for(const link of template.content.querySelectorAll('a[href]'))if(!link.getAttribute('href').startsWith('#'))link.href=new URL(link.getAttribute('href'),url).href;
        shadow.addEventListener('click',event=>{
          const link=event.target.closest('a[href^="#"]');
          if(link){event.preventDefault();jump(link.getAttribute('href').slice(1));}
        });
        await styled;prepared=true;
      }
      if(panel.hidden)return;
      host.replaceChildren();
      if(proposal){
        const pages=host.shadowRoot.querySelector('.sheets');
        await Promise.all([...pages.querySelectorAll('img')].map(image=>image.decode()));
        host.dataset.pageCount=String(pages.children.length);
        host.dispatchEvent(new CustomEvent('assignment-ready',{bubbles:true}));
      }else{
        await mountPublication(host.shadowRoot);
        // Hidden assignment panels have no measurable page bounds; rebuild on return.
        if(panel.hidden){
          host.shadowRoot.querySelector('.sheets')?.replaceChildren();
          delete host.dataset.pageCount;
          return;
        }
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
