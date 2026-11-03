import {mountPublication} from './assets/publication-v3.1-r2/paginate.js';

// Same-origin static documents; no case or runtime API calls.
export function mountAssignmentView(root,{proposal=false}={}) {
  const host=root.querySelector(proposal?'[data-proposal-document]':'[data-assignment-document]');
  const sectionId=proposal?'implementation':'assignment-2';
  if(host)host.dataset.publicationKind=proposal?'proposal':'assignment';
  let prepared=false,loaded=false,pending=false;
  // Fit physical pages to the reader column without changing their pagination.
  function fitPages() {
    const page=host?.shadowRoot?.querySelector('.sheet');
    if(!page||!host.clientWidth)return;
    const width=parseFloat(getComputedStyle(page).width);
    const scale=String(Math.min(1,host.clientWidth/width));
    if(host.style.getPropertyValue('--assignment-screen-scale')!==scale)host.style.setProperty('--assignment-screen-scale',scale);
  }
  const resize=new ResizeObserver(fitPages);
  if(host)resize.observe(host);
  const jump=id=>{
    const target=host.shadowRoot?.getElementById(id);if(!target)return;
    const header=root.querySelector('.sourcing-header');
    const appHeader=document.querySelector('#workspace-header');
    const offset=Math.max(header?.getBoundingClientRect().bottom||0,appHeader?.getBoundingClientRect().bottom||0)+20;
    const scale=Number(getComputedStyle(host).getPropertyValue('--assignment-screen-scale'))||1;
    target.style.scrollMarginTop=`${offset/scale}px`;
    target.scrollIntoView({block:'start',behavior:'instant'});
    root._proposalReader?.refresh();
  };
  root.addEventListener('click',event=>{
    const link=event.target.closest('[data-assignment-jump]');
    if(link){event.preventDefault();jump(link.dataset.assignmentJump);}
  });
  function renderContents() {
    const contents=root.querySelector(proposal?'[data-proposal-publication-contents]':'[data-assignment-contents]');
    const template=host?.shadowRoot?.querySelector('#document-source');
    if(!contents||!template)return;
    contents.replaceChildren();
    for(const section of template.content.querySelectorAll('section[id]')){
      const heading=section.querySelector('h2,h1');if(!heading)continue;
      const link=document.createElement('a');link.href='#'+section.id;link.dataset.assignmentJump=section.id;
      const marker=(section.querySelector('.eyebrow')?.textContent||'').split(' / ')[0];
      const label=document.createElement('span');label.textContent=/^\d/.test(marker)?marker.replace(/^ANNEX /,''):'—';
      link.setAttribute('aria-label',`${marker} ${heading.textContent}`);
      const title=document.createElement('span');title.textContent=section.hasAttribute('data-cover')?'Cover':heading.textContent;
      link.append(label,title);contents.append(link);
    }
    const count=root.querySelector(proposal?'[data-proposal-pages]':'[data-assignment-pages]');
    if(count&&host.dataset.pageCount)count.textContent=`${host.dataset.pageCount} pages · ${proposal?'Project proposal':'Main document and annex'}`;
  }
  root.addEventListener('assignment-navigation-updated',renderContents);
  host?.addEventListener('assignment-ready',()=>{renderContents();fitPages();});
  async function activate(section) {
    if(section!==sectionId||pending||!host)return;
    if(loaded){renderContents();fitPages();return;}
    pending=true;
    try {
      if(!prepared){
        const url=new URL(`./assets/publication-v3.1-r2/${proposal?'proposal':'assignment'}.html`,import.meta.url);
        const response=await fetch(url);
        if(!response.ok)throw new Error('Document unavailable');
        const source=new DOMParser().parseFromString(await response.text(),'text/html');
        const template=source.querySelector('#document-source'),toolbar=source.querySelector('.toolbar');
        if(!template||!toolbar)throw new Error('Document incomplete');
        const shadow=host.shadowRoot||host.attachShadow({mode:'open'});
        const css=document.createElement('link');css.rel='stylesheet';css.href=new URL('publication.css',url).href;
        const styled=new Promise((resolve,reject)=>{css.onload=resolve;css.onerror=reject;});
        const pages=document.createElement('main');pages.className='sheets';pages.setAttribute('aria-label',proposal?'Approved project proposal':'Assignment 2 and technical annex');
        shadow.replaceChildren(css,toolbar,template,pages);
        for(const link of shadow.querySelectorAll('a[href]')){
          if(!link.getAttribute('href').startsWith('#'))link.href=new URL(link.getAttribute('href'),url).href;
        }
        for(const image of template.content.querySelectorAll('img[src]'))image.src=new URL(image.getAttribute('src'),url).href;
        for(const link of template.content.querySelectorAll('a[href]'))if(!link.getAttribute('href').startsWith('#'))link.href=new URL(link.getAttribute('href'),url).href;
        shadow.addEventListener('click',event=>{
          const link=event.target.closest('a[href^="#"]');
          if(link){event.preventDefault();jump(link.getAttribute('href').slice(1));}
        });
        await styled;prepared=true;
      }
      if(host.closest('[role="tabpanel"]').hidden)return;
      host.replaceChildren();
      await mountPublication(host.shadowRoot);
      // Hidden panels have no measurable page bounds; rebuild on return.
      if(host.closest('[role="tabpanel"]').hidden){
        host.shadowRoot.querySelector('.sheets')?.replaceChildren();
        delete host.dataset.pageCount;
        return;
      }
      loaded=true;
    } catch {
      const notice=document.createElement('p');notice.setAttribute('role','status');
      notice.textContent=`${proposal?'Project proposal':'Assignment 2'} could not load. Use Open full document above, or select another tile and try again.`;
      (host.shadowRoot||host).replaceChildren(notice);prepared=false;
    } finally {pending=false;}
  }
  return {activate};
}
