import {escapeHtml as e} from '../comparisons/table.js';

export function renderAiSetup(status, title) {
  const review=status?.permission_review;
  const needsPermission=status?.blockers?.some(b=>b.code==='provider_permission');
  const destinations={operations:'Operations',integrations:'AI connection setup',budget:'Case spending limits'};
  const use=review?.task==='research_intake'&&review.tasks?.includes('research_review')
    ? 'Interpret this request, research suppliers and review supporting evidence'
    : review?.task==='lead_decision'?'Reason about the case and review every material statement (up to two accounted calls per decision)'
    : review?.task==='research_intake'?'Interpret this case’s research request'
    : review?.task==='intake'?'Prepare this case’s working brief':'Reply to conversations in this case';
  return `<header class="ai-setup-heading"><div><small>THIS CASE</small><h2 id="ai-setup-title" tabindex="-1">AI setup</h2><p>${e(title)}</p></div><button type="button" class="text-button" data-ai-close>← Back to work</button></header>
    <p class="ai-setup-summary">${status?.can_send?'Local setup checks passed. Checking setup does not contact the receiving service.':'Resolve the items below before sending. Your draft and saved work are kept.'}</p>
    <ol class="ai-setup-checks">${(status?.blockers||[]).map(b=>`<li><strong>${e(b.title)}</strong><p>${e(b.detail)}</p>${destinations[b.action]?`<button type="button" class="text-button" data-ai-destination="${b.action}">${destinations[b.action]} →</button>`:''}</li>`).join('')}</ol>
    ${review?`<dl class="ai-setup-recipient"><div><dt>Receiving service</dt><dd>${e(review.provider)}</dd></div><div><dt>Model</dt><dd>${e(review.model)}</dd></div><div><dt>Use</dt><dd>${e(use)}</dd></div></dl>`:''}
    ${needsPermission&&review?.can_approve?`<form id="ai-permission-form"><h3>Approve this case’s current data</h3><p>The request can include the purchasing need, current requirements, supplier and offer records, evidence, document details and conversation. Review the data and the provider’s terms before approving.</p><p>Approval is limited to the receiving service and use above. Changed case data, expiry or revoked access requires a new review. This does not increase spending limits or start AI work.</p><label>Approval duration<select name="hours"><option value="1">1 hour</option><option value="8">8 hours</option><option value="24">24 hours</option></select></label><label>What data and use have you reviewed?<textarea name="reason" required minlength="30" maxlength="2000" rows="3" placeholder="Record the data, purpose and provider terms you reviewed."></textarea></label><label class="ai-setup-consent"><input name="terms" type="checkbox" required>I have authority to approve this data and have reviewed the receiving service’s terms for this use.</label><button type="submit" class="button button-primary">Approve this use only</button></form>`:needsPermission?'<p class="ai-setup-owner">A Data Owner with access to this case must record this approval. Your current account cannot approve it.</p>':''}
    <p class="form-error" role="alert" hidden></p><footer><button type="button" class="text-button" data-ai-refresh>Check again</button><span>Nothing is sent or resumed automatically.</span></footer>`;
}

export function bindAiSetup({api, getCase, getTask, getViewVersion=()=>null, refresh, navigate, onError}) {
  const view=document.createElement('section');
  view.id='agent-ai-setup-view';view.className='ai-setup-view sheet-view';view.hidden=true;
  view.setAttribute('data-sheet-view','');view.setAttribute('role','region');view.setAttribute('aria-labelledby','ai-setup-title');
  let review=null,caseId=null,opener=null,busy=false,epoch=0,disposed=false,taskOverride=null,placement=null,formDraft=null;
  const selectedTask=()=>taskOverride||getTask();
  const fail=error=>{if(disposed)return;const n=!view.hidden&&view.querySelector('.form-error');if(n){n.textContent=error.message;n.hidden=false;}else onError(error);};
  const captureDraft=()=>{
    const form=view.querySelector('#ai-permission-form');
    return form&&review&&caseId?{caseId,task:review.task,digest:review.source_digest,binding:review.provider_binding,
      hours:form.elements.hours.value,reason:form.elements.reason.value,terms:form.elements.terms.checked}:null;
  };
  function mount(){
    const pane=document.querySelector('#research-work-scroll')||document.querySelector('#agent-work-scroll');
    const viewport=pane?.querySelector('.sheet-viewport');
    const content=pane?.querySelector('#research-work-content,#agent-work-content');
    if(!pane||!viewport||!content)throw new Error('Open a saved specialist conversation to review AI setup.');
    const inspection=pane.querySelector('#research-inline-inspection,#agent-inline-inspection');
    const chat=pane.closest?.('.unified-chat-layout')?.querySelector('.specialist-conversation');
    if(placement?.pane!==pane)placement={pane,viewport,content,inspection,chat,paneHidden:pane.hidden,chatHidden:chat?.hidden,contentHidden:content.hidden,
      inspectionHidden:inspection?.hidden,scrollTop:viewport.scrollTop,section:pane.dataset.sheetView,
      navigation:[...pane.querySelectorAll('.sheet-navigation button')].map(button=>[button,button.getAttribute('aria-current')])};
    if(chat){
      const sidePanel=pane.hasAttribute?.('data-chat-side-panel');
      chat.hidden=!sidePanel;
      pane.hidden=false;
      if(sidePanel){
        const toggle=chat.querySelector('[data-chat-work]');
        toggle?.setAttribute('aria-expanded','true');
        if(toggle)toggle.textContent='Hide details';
      }
    }
    viewport.append(view);content.hidden=true;if(inspection)inspection.hidden=true;view.hidden=false;
    pane.dataset.sheetView=view.id;for(const [button] of placement.navigation)button.removeAttribute('aria-current');
    viewport.scrollTop=0;view.querySelector('h2').focus({preventScroll:true});
  }
  function restorePlacement(){
    view.hidden=true;
    if(!placement)return;
    const {pane,viewport,content,inspection,chat,paneHidden,chatHidden,contentHidden,inspectionHidden,section,scrollTop,navigation}=placement;
    if(chat){
      chat.hidden=chatHidden;
      pane.hidden=paneHidden;
      if(pane.hasAttribute?.('data-chat-side-panel')){
        const toggle=chat.querySelector('[data-chat-work]');
        toggle?.setAttribute('aria-expanded',String(!paneHidden));
        if(toggle)toggle.textContent=paneHidden?'Show details':'Hide details';
      }
    }
    content.hidden=contentHidden;if(inspection)inspection.hidden=inspectionHidden;
    if(section===undefined)delete pane.dataset.sheetView;else pane.dataset.sheetView=section;
    for(const [button,value] of navigation){if(value===null)button.removeAttribute('aria-current');else button.setAttribute('aria-current',value);}
    viewport.scrollTop=scrollTop;placement=null;
  }
  function returnToWork(preserveDraft=true){
    formDraft=preserveDraft?(captureDraft()||formDraft):null;epoch++;review=null;caseId=null;restorePlacement();
    if(opener?.isConnected)opener.focus({preventScroll:true});else document.querySelector('[data-ai-setup]')?.focus({preventScroll:true});
  }
  function close(){
    if(busy)return false;
    returnToWork();
    return true;
  }
  async function load(){
    const id=getCase()?.id;if(disposed||!id)return;
    const generation=++epoch,task=selectedTask(),version=getViewVersion();
    const current=()=>!disposed&&generation===epoch&&getCase()?.id===id&&selectedTask()===task&&getViewVersion()===version;
    try{
      const data=await api.getCase(id);
      if(!current())return;
      const status=task==='lead_decision'?data.lead_assistance:task==='research_intake'?data.research_assistance:task==='intake'?data.brief_assistance:data.ai_assistance;
      if(!status)throw new Error('AI setup checks are not available from this server yet. The updated API must be loaded before sending.');
      const draft=captureDraft()||formDraft;caseId=id;review=status.permission_review;
      const displayStatus=task==='research_intake'&&status.blockers?.some(b=>b.code==='budget_uncertain')
        ? {...status,blockers:status.blockers.filter(b=>b.code!=='budget_uncertain')}
        : status;
      view.innerHTML=renderAiSetup(displayStatus,data.title);
      const form=view.querySelector('#ai-permission-form');
      if(form&&draft&&draft.caseId===id&&draft.task===review?.task&&draft.digest===review.source_digest&&draft.binding===review.provider_binding){
        form.elements.hours.value=draft.hours;form.elements.reason.value=draft.reason;form.elements.terms.checked=draft.terms;
      }else formDraft=null;
      mount();
    }catch(error){if(current())onError(error);}
  }
  const open=event=>{
    const control=event.target.closest('[data-ai-setup]');
    if(disposed||!control||busy)return;
    if(view.hidden)placement=null;
    opener=control;taskOverride=control.dataset?.aiTask||null;load();
  };
  document.addEventListener('click',open);
  // This explicit permission review has its own custody; it is not a case edit.
  for(const type of ['input','change'])view.addEventListener(type,event=>event.stopPropagation());
  view.addEventListener('click',async event=>{
    const button=event.target.closest('button');if(!button||busy)return;event.stopPropagation();
    if(button.hasAttribute('data-ai-close')){close();return;}
    if(button.hasAttribute('data-ai-refresh')){
      if(view.querySelector('[name="reason"]')?.value){fail(new Error('Return to work to keep this review, or finish its approval before checking again.'));return;}
      const id=caseId,task=selectedTask(),version=getViewVersion();returnToWork();
      try{await refresh();}catch(error){if(!disposed&&getCase()?.id===id&&selectedTask()===task&&getViewVersion()===version)fail(error);}
    }
    if(button.dataset.aiDestination){close();navigate(button.dataset.aiDestination);}
  });
  view.addEventListener('submit',async event=>{
    event.preventDefault();event.stopPropagation();if(busy||!review||!caseId||view.hidden)return;
    if(getCase()?.id!==caseId||selectedTask()!==review.task){fail(new Error('The selected case or use changed. Reopen AI setup.'));return;}
    const form=event.target,fields=new FormData(form),id=caseId,approvedReview=review,task=selectedTask(),version=getViewVersion();
    if(!form.reportValidity())return;
    busy=true;const controls=[...view.querySelectorAll('input,select,textarea,button')];controls.forEach(n=>n.disabled=true);
    try{
      await api.approveProviderData(id,{tasks:approvedReview.tasks||[approvedReview.task],hours:Number(fields.get('hours')),reason:fields.get('reason').trim(),terms_confirmed:fields.get('terms')==='on',expected_source_digest:approvedReview.source_digest,expected_provider_binding:approvedReview.provider_binding});
      if(!disposed&&getCase()?.id===id&&selectedTask()===task&&getViewVersion()===version){returnToWork(false);await refresh();}
    }catch(error){if(!disposed&&getCase()?.id===id&&selectedTask()===task&&getViewVersion()===version)fail(error);}finally{busy=false;controls.forEach(n=>n.disabled=false);}
  });
  return {isOpen:()=>!view.hidden&&Boolean(view.isConnected),close,
    destroy(){disposed=true;epoch++;review=null;caseId=null;opener=null;formDraft=null;document.removeEventListener('click',open);restorePlacement();view.remove();}};
}
