import {escapeHtml as e} from '../comparisons/table.js';

// A trail of application events. No simulated model reasoning or timed stages.
export function createBriefWork({render,now=()=>Date.now(),schedule=fn=>setInterval(fn,1000),cancel=id=>clearInterval(id)}) {
  let work=null,timer=null;
  const sync=()=>render(work?{...work,elapsed:Math.max(0,Math.floor(((work.ended??now())-work.started)/1000))}:null);
  function begin(caseId=null) {
    if(work?.active)return;
    work={caseId,active:true,started:now(),steps:[],failed:false};timer=schedule(sync);sync();
  }
  return {begin,sync,step(label,caseId=null){
    if(!work?.active)begin(caseId);
    if(caseId)work.caseId=caseId;
    if(work.steps.at(-1)!==label)work.steps.push(label);
    sync();
  },fail(){if(work?.active){work.failed=true;sync();}},finish(){
    if(!work?.active)return;
    work.active=false;work.ended=now();cancel(timer);timer=null;sync();
  }};
}
export function renderBriefWork(work) {
  if(!work?.steps.length)return '';
  const summary=work.active?work.steps.at(-1):work.failed?'Step needs attention':'Saved';
  const steps=work.active?work.steps.slice(-3):work.steps;
  return `<section class="brief-work-trail" aria-label="Application work"><div class="brief-work-status"><span class="brief-work-dot" ${work.active?'data-active="true"':''} aria-hidden="true"></span><span data-brief-work-label>${e(summary)}</span><time aria-label="Elapsed time">${work.elapsed}s</time></div><ol aria-label="Work steps">${steps.map((label,i)=>`<li ${work.active&&i===steps.length-1?'aria-current="step"':''}>${e(label)}</li>`).join('')}</ol></section>`;
}
