import {escapeHtml as e} from '../comparisons/table.js';

// Actual application events; successful feedback is temporary, failures persist.
export function createBriefWork({render,now=()=>Date.now(),schedule=fn=>setInterval(fn,1000),cancel=id=>clearInterval(id)}) {
  let work=null,timer=null;
  const stop=()=>{if(timer!==null)cancel(timer);timer=null;};
  const sync=()=>{
    if(work&&!work.active&&!work.failed&&now()-work.ended>=2000){work=null;stop();}
    render(work?{...work,elapsed:Math.max(0,Math.floor(((work.ended??now())-work.started)/1000))}:null);
  };
  function begin(caseId=null) {
    if(work?.active)return;
    stop();
    work={caseId,active:true,started:now(),steps:[],failed:false};timer=schedule(sync);sync();
  }
  return {begin,sync,step(label,caseId=null){
    if(!work?.active)begin(caseId);
    if(caseId)work.caseId=caseId;
    if(work.steps.at(-1)!==label)work.steps.push(label);
    sync();
  },fail(){if(work?.active){work.failed=true;sync();}},finish(){
    if(!work?.active)return;
    work.active=false;work.ended=now();if(work.failed||!work.steps.length)stop();sync();
  }};
}
export function renderBriefWork(work) {
  if(!work?.steps.length)return '';
  const summary=work.active?work.steps.at(-1):work.failed?'Step needs attention':'Saved';
  return `<div class="brief-work-status${work.active?' is-active':work.failed?' is-attention':' is-saved'}">${work.active?'<span class="typing-dots" aria-hidden="true"><i></i><i></i><i></i></span>':`<span aria-hidden="true">${work.failed?'!':'✓'}</span>`}<span data-brief-work-label>${e(summary)}</span></div>`;
}
