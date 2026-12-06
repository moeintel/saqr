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
        current.innerHTML=`<h2>Read the proposal with the current software update</h2><p><strong>Adopted status content · 6 December 2026 v3.</strong> The 26-page v0.10 / Architecture r1 manuscript below keeps its original date. Its earlier “not started” and future-work statements are read with the current status companion. The seven-member paired reading package has been generated and combines both; the original PDF remains exact.</p><p><strong>Implemented now:</strong> F47 product identities, F48 documentary price history, F50 controlled reuse, finite supplier conversations and revision requests, reviewed flat JSON/CSV benchmark capture, and exact comparable historical trends. Offer/reply drafts keep native financial facts separate from source-bound AI questions. Requests to the buyer are separate from suggested supplier questions. The source follow-up retains complementary OCR readings, one to eight exact supporting citations, neutral copied prerequisites and other literal reply text. Original review is mandatory; literal +VAT remains unresolved tax. Citations and literal coverage are not proof of meaning. The implementation checks each proposed question against the complete source before showing the batch. Cited OCR alternatives or a failed automatic check withhold the whole batch; the buyer can review the original and deliberately start deterministic fallback. A dispatched check is an additional separately recorded model call, not a retry or a quality guarantee. The dated v11 software checkpoint passed; its live comparison closed partial, with two useful PDF questions, one withheld batch and a reply timeout. Unknown usage remains held; two replies and the actual AI counteroffer save were not tested. Continuation remains blocked until genuine provider-completion evidence is available. Implementation merge and safe normal-app activation are verified in the current status companion, with saved data and original accounting preserved. Latest full-suite checkpoint: 5,398 backend passes / 2 inapplicable skips and all 1,537 frontend tests, syntax checks and build. This notice-only update has separate publication checks. This development safeguard does not satisfy or revise the original proposed one-request product gate. The current companion records exact source-specific checks, native outcomes, remaining faults and separate merge/activation evidence. Older rounds remain dated history. Exact citations do not prove correct item association or useful questions; mixed-image pages and drawings need original review. The separately identified archive owns its install/demo verification. Independent accuracy remains unproven. Advisory review grants no financial eligibility and clears no HOLD. Older AI table-question reviews remain saved as history; a fresh permitted review is required before current reuse. Final save of an AI draft rechecks the original processing permission; withheld drafts retain completed usage and charges without retry. The current source changes retain the same four roles, five capabilities, one case, SQLite, shared Model Service, ACC and deterministic controls.</p><p><strong>Still unverified:</strong> independent quotation/reply accuracy and buying benefit, the unseen product evaluation and frozen academic studies, the receiving professor Mac, real mail/feed qualification, full CPU/GPU integration and operating acceptance. The ordinary buyer profile admits uploaded-table commercial review and only the current saved reply awaiting review. General clarification inference, finite conversations, sending and new price analysis remain blocked. Fresh processing permission and budget still apply. An exact Docker image has not been qualified by these source/process checks.</p><p><a href="/api/documentation/docs/reference/fall-2026-software-status-2026-12-06-v3/index.html">Adopted status, partial result and exact remaining work</a> · <a href="/api/documentation/docs/exports/fall-2026-status-2026-12-06-v3/saqr-proposal-and-current-status.zip" download>Download proposal + current status</a> · <a href="/api/documentation/docs/reference/fall-2026-successor-v0.10/saqr-fall-2026-v0.10-architecture-r1.pdf">Preserved original PDF</a> · <a href="/?view=software-review&topic=project">Full project and deployment</a></p>`;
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
