// Static assessed report only. No case, runtime or model endpoint is used.
export async function mountAnlpFinalReport(host,{section='report',signal,architecture}={}) {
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
  fit.textContent=`:host{display:block;color:#2b2d2f}
    .sheet.architecture{padding:0}
    .architecture img{display:block;width:100%;height:100%}
    .original-edition{padding-bottom:14px;border-bottom:1px solid #d6d8d5}
    .original-edition a{color:#742d3e}
    .sheets[hidden],.submission-guide[hidden]{display:none!important}.submission-guide{margin-top:0}@media screen{.sheets{align-items:start;overflow:clip}.sheets>.sheet{zoom:calc(1 / var(--workspace-fit,1));transform:scale(var(--workspace-fit,1));transform-origin:top left;margin-block-end:calc((var(--workspace-fit,1) - 1) * 297mm)}}@media print{.submission-guide{display:none!important}.sheets{display:block!important}}`;
  // Keep the native text and references. The submitted PDF adds the diagram on page seven.
  const page=owner.createElement('article');
  page.className='sheet architecture';
  page.append(owner.importNode(architecture,true));
  sheets.append(page);
  for(const link of source.querySelectorAll('a[href]'))link.href=new URL(link.getAttribute('href'),url).href;
  const pdf=source.querySelector('[data-report-pdf],.review-toolbar a[download]');
  if(pdf){
    const earlier=owner.createElement('p');
    earlier.className='original-edition';
    earlier.textContent='This guide accompanied the six-page report. The submitted PDF includes the architecture diagram on page 7. ';
    pdf.textContent='Original six-page PDF';
    earlier.append(pdf);
    guide.prepend(earlier);
  }
  host.dataset.mainPages='4';host.dataset.totalPages='7';host.dataset.readerMode='a4';
  shadow.replaceChildren(css,fit,sheets,guide);
  const owns=()=>shadow.contains(sheets);
  let destroyed=false;
  const clear=()=>{if(owns())shadow.replaceChildren(owner.createElement('slot'));};
  try{
    await styled;await owner.fonts?.ready;
    if(signal?.aborted)throw new DOMException('Aborted','AbortError');
  }catch(error){clear();throw error;}
  function select(value){
    if(destroyed||!owns())return;
    sheets.hidden=value==='guide';
    guide.hidden=!sheets.hidden;
  }
  select(section);
  return {select,destroy(){destroyed=true;clear();}};
}
