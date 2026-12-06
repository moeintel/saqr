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
        // Current explanatory furniture stays outside the preserved 26-page manuscript.
        const current=document.createElement('aside');
        current.className='current-software-status';
        current.ariaLabel='Current software status, separate from preserved proposal';
        current.innerHTML=`<h2>Read the proposal with the current software update</h2><p><strong>Adopted status content · 6 December 2026 v4.</strong> The preserved 26-page v0.10 / Architecture r1 manuscript keeps its original date and exact PDF. Read it with the current companion; no manuscript or frozen study is revised.</p><p>The v4 follow-up adds final-write recovery checks, future request correlation and advisory OCR geometry within the same architecture. It has offline authored/software evidence, not a new live-AI result. Genuine completion evidence for the earlier uncertain provider operation is still missing; continuation and hold release remain blocked. The complete software checkpoint, PR 197 implementation merge and safe normal-app update are verified in the current companion. Separately paired release receipts own exact documentary/static, final UI and software archive/install/demo verification. Existing API-key use for confirmation is authorized; genuine provider-completion evidence, not additional key consent, blocks the old timeout. Earlier v3 results retain their own dates and source. A delivered software archive owns its separate paired PACKAGE/install/demo identity.</p><p>Existing software retains F47 product identities, F48 documentary price history and F50 controlled reuse. Recovery requires genuine evidence for the exact old provider operation. Future request correlation changes no body, content fingerprint, store:false setting, retry, permission or allowance. Advisory word/image-region bounds are not product association or reliable visual understanding. Exact citations and correct arithmetic do not clear HOLD or establish independent quality.</p><p><strong>Still unverified:</strong> independent quotation/reply accuracy and buying benefit. Source software checks, local authored-fixture closure, PR 197 merge and safe normal-app update are verified. Recorded I2 UI proof and separately paired release verification retain their own scopes; the external paired package owns exact archive/install/demo verification. Independent unseen human value, receiving-Mac acceptance, frozen studies, real services and all seven full-project groups remain open.</p><p><a href="/api/documentation/docs/reference/fall-2026-software-status-2026-12-06-v4/index.html">Current status, checks and remaining work</a> · <a href="/api/documentation/docs/exports/fall-2026-status-2026-12-06-v4/saqr-proposal-and-current-status.zip" download>Download proposal + current status</a> · <a href="/api/documentation/docs/reference/fall-2026-successor-v0.10/saqr-fall-2026-v0.10-architecture-r1.pdf">Preserved original PDF</a> · <a href="/?view=software-review&topic=project">Full project and deployment</a></p>`;
        fit.textContent+=`.current-software-status{box-sizing:border-box;margin:0 0 18px;padding:16px 18px;border:1px solid #d6d8d5;border-left:3px solid #742d3e;background:#fbf9f4;color:#2b2d2f;font:14px/1.5 system-ui,sans-serif}.current-software-status h2{margin:0 0 8px;color:#173b57;font-size:18px;line-height:1.25}.current-software-status p{margin:8px 0}.current-software-status a{color:#742d3e;text-underline-offset:3px}`;
        shadow.replaceChildren(css,fit,current,pages);
        const sourceNotes=source.querySelector('.proposal-source-notes');
        if(sourceNotes)shadow.append(sourceNotes);
        for(const link of shadow.querySelectorAll('a[href]')){
          // Publication furniture distinguishes current status from dated closeout.
          // Approved manuscript blocks and immutable reader assets stay exact.
          if(link.closest('[aria-label="Current editorial authority"],.proposal-source-notes')
              && !link.closest('[data-source-id]')
              && link.getAttribute('href')==='/api/documentation/docs/exports/fall-2026-successor-v0.10/EXPORT.json'){
            link.href='/api/documentation/docs/refactor-closeout.json';
            link.textContent='Historical 26 November closeout and publication records';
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
