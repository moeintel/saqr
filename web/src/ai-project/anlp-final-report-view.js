// Static assessed report only. No case, runtime or model endpoint is used.
export async function mountAnlpFinalReport(host,{section='report',signal,onNavigate=()=>{}}={}) {
  const url=new URL('./assets/anlp-submission-2026-12-10/report.html',import.meta.url);
  const response=await fetch(url,{signal});
  if(!response.ok)throw new Error('The Applied NLP submission could not be opened.');
  const source=new DOMParser().parseFromString(await response.text(),'text/html');
  const sheets=source.querySelector('.sheets'),guide=source.querySelector('.submission-guide');
  if(sheets?.querySelectorAll('[data-report-kind="main"]').length!==4||sheets.children.length!==6||!guide)throw new Error('The report source is incomplete.');
  if(signal?.aborted)throw new DOMException('Aborted','AbortError');
  const owner=host.ownerDocument,shadow=host.shadowRoot||host.attachShadow({mode:'open'});
  const css=owner.createElement('link');css.rel='stylesheet';css.href=new URL('publication.css',url).href;
  const styled=new Promise((resolve,reject)=>{
    const aborted=()=>reject(new DOMException('Aborted','AbortError'));
    const clean=()=>signal?.removeEventListener('abort',aborted);
    signal?.addEventListener('abort',aborted,{once:true});
    css.onload=()=>{clean();resolve();};
    css.onerror=()=>{clean();reject(new Error('The report stylesheet could not load.'));};
  });
  const fit=owner.createElement('style');
  fit.textContent=`:host{display:block;color:#2b2d2f}.report-nav{display:flex;gap:8px;align-items:center;margin:0 auto 14px;width:210mm;font:12px/1.5 system-ui,sans-serif}.report-nav button{font:inherit;background:#fbf9f4;border:1px solid #d6d8d5;color:#173b57;padding:6px 10px;cursor:pointer}.report-nav button[aria-pressed="true"]{color:#742d3e;border-color:#742d3e}.report-nav button:focus-visible{outline:2px solid #742d3e;outline-offset:2px}.report-nav span{margin-left:auto;font:10px/1.5 ui-monospace,monospace;color:#6d6b67}.sheets[hidden],.submission-guide[hidden]{display:none!important}.submission-guide{margin-top:0}@media screen{.sheets{align-items:start;overflow:clip}.sheets>.sheet{zoom:calc(1 / var(--workspace-fit,1));transform:scale(var(--workspace-fit,1));transform-origin:top left;margin-block-end:calc((var(--workspace-fit,1) - 1) * 297mm)}}@media print{.report-nav,.submission-guide{display:none!important}.sheets{display:block!important}}`;
  const nav=owner.createElement('nav');nav.className='report-nav';nav.setAttribute('aria-label','Applied NLP submission views');
  const buttons=new Map();let selected='report',destroyed=false;
  for(const [id,label] of [['report','Submission'],['submission','What to submit']]){
    const button=owner.createElement('button');button.type='button';button.textContent=label;button.dataset.reportSection=id;
    button.addEventListener('click',()=>{if(!destroyed){select(id);onNavigate(id);}});nav.append(button);buttons.set(id,button);
  }
  const extent=owner.createElement('span');extent.textContent='4 main pages · references · appendix';nav.append(extent);
  for(const link of source.querySelectorAll('a[href]'))link.href=new URL(link.getAttribute('href'),url).href;
  const pdf=source.querySelector('[data-report-pdf],.review-toolbar a[download]');if(pdf){pdf.style.cssText='color:#742d3e;font:inherit;padding:6px 0';nav.append(pdf);}
  host.dataset.mainPages='4';host.dataset.totalPages='6';host.dataset.readerMode='a4';
  shadow.replaceChildren(css,fit,nav,sheets,guide);
  const owns=()=>shadow.contains(nav);
  const clear=()=>{if(owns())shadow.replaceChildren(owner.createElement('slot'));};
  try{
    await styled;await owner.fonts?.ready;
    if(signal?.aborted)throw new DOMException('Aborted','AbortError');
  }catch(error){clear();throw error;}
  function select(value){
    if(destroyed||!owns())return;
    selected=value==='submission'?'submission':'report';sheets.hidden=selected!=='report';guide.hidden=selected!=='submission';
    for(const [id,button] of buttons)button.setAttribute('aria-pressed',String(id===selected));
  }
  select(section);
  return {select,setActive(active){if(owns())host.toggleAttribute('data-report-active',Boolean(active));},focus(){if(!owns())return;const heading=selected==='report'?sheets.querySelector('h1'):guide.querySelector('h2');heading?.setAttribute('tabindex','-1');heading?.focus({preventScroll:true});},destroy(){destroyed=true;clear();}};
}
