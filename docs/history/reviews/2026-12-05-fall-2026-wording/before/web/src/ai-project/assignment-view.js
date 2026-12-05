// Same-origin static documents; no case or runtime API calls.
export function mountAssignmentView(root,{proposal=false}={}) {
  const host=root.querySelector(proposal?'[data-proposal-document]':'[data-assignment-document]');
  const sectionId=proposal?'implementation':'assignment-2';
  if(host)host.dataset.publicationKind=proposal?'proposal':'assignment';
  let prepared=false,loaded=false,pending=false;
  let pageLinks;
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
    if(!contents||!host?.dataset.pageCount)return;
    contents.replaceChildren(...pageLinks.map(link=>link.cloneNode(true)));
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
        const file='fall-2026-v0.10-architecture-r1-reader/proposal.html';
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
        shadow.replaceChildren(css,fit,pages);
        const sourceNotes=source.querySelector('.proposal-source-notes');
        if(sourceNotes)shadow.append(sourceNotes);
        for(const link of shadow.querySelectorAll('a[href]')){
          // Only the publication furniture follows later closeout authority.
          // Approved manuscript blocks and immutable reader assets stay exact.
          if(link.closest('[aria-label="Current editorial authority"],.proposal-source-notes')
              && !link.closest('[data-source-id]')
              && link.getAttribute('href')==='/api/documentation/docs/exports/fall-2026-successor-v0.10/EXPORT.json'){
            link.href='/api/documentation/docs/refactor-closeout.json';
            link.textContent='Current closeout and publication records';
          } else if(!link.getAttribute('href').startsWith('#'))link.href=new URL(link.getAttribute('href'),url).href;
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
      host.dataset.pageCount=String(pages.children.length);
      host.dispatchEvent(new CustomEvent('assignment-ready',{bubbles:true}));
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
