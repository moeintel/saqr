import {escapeHtml as e} from '../comparisons/table.js';

export function renderAiSetup(status, title) {
  const review=status?.permission_review;
  const needsPermission=status?.blockers?.some(b=>b.code==='provider_permission');
  const destinations={operations:'Operations',integrations:'AI connection setup',budget:'Case spending limits'};
  return `<header class="ai-setup-heading"><div><small>THIS CASE</small><h2 id="ai-setup-title" tabindex="-1">AI setup</h2><p>${e(title)}</p></div><button type="button" data-ai-close aria-label="Close AI setup">×</button></header>
    <p class="ai-setup-summary">${status?.can_send?'Local setup checks passed. The receiving service has not been called.':'Resolve the items below before sending. Your draft and saved work are kept.'}</p>
    <ol class="ai-setup-checks">${(status?.blockers||[]).map(b=>`<li><strong>${e(b.title)}</strong><p>${e(b.detail)}</p>${destinations[b.action]?`<button type="button" class="text-button" data-ai-destination="${b.action}">${destinations[b.action]} →</button>`:''}</li>`).join('')}</ol>
    ${review?`<dl class="ai-setup-recipient"><div><dt>Receiving service</dt><dd>${e(review.provider)}</dd></div><div><dt>Model</dt><dd>${e(review.model)}</dd></div><div><dt>Use</dt><dd>${review.task==='research_intake'?'Interpret this case’s research request':review.task==='intake'?'Prepare this case’s working brief':'Reply to conversations in this case'}</dd></div></dl>`:''}
    ${needsPermission&&review?.can_approve?`<form id="ai-permission-form"><h3>Approve this case’s current data</h3><p>The request can include the purchasing need, current requirements, supplier and offer records, evidence, document details and conversation. Review the data and the provider’s terms before approving.</p><p>Approval is limited to the receiving service and use above. Changed case data, expiry or revoked access requires a new review. This does not increase spending limits or start AI work.</p><label>Approval duration<select name="hours"><option value="1">1 hour</option><option value="8">8 hours</option><option value="24">24 hours</option></select></label><label>What data and use have you reviewed?<textarea name="reason" required minlength="30" maxlength="2000" rows="3" placeholder="Record the data, purpose and provider terms you reviewed."></textarea></label><label class="ai-setup-consent"><input name="terms" type="checkbox" required>I have authority to approve this data and have reviewed the receiving service’s terms for this use.</label><button type="submit" class="button button-primary">Approve this use only</button></form>`:needsPermission?'<p class="ai-setup-owner">A Data Owner with access to this case must record this approval. Your current account cannot approve it.</p>':''}
    <p class="form-error" role="alert" hidden></p><footer><button type="button" class="text-button" data-ai-refresh>Check again</button><span>Nothing is sent or resumed automatically.</span></footer>`;
}

export function bindAiSetup({api, getCase, getTask, refresh, navigate, onError}) {
  const dialog=document.createElement('dialog');
  dialog.className='ai-setup-dialog';dialog.setAttribute('aria-labelledby','ai-setup-title');
  document.body.append(dialog);
  let review=null,caseId=null,opener=null,busy=false,epoch=0,disposed=false,taskOverride=null;
  const selectedTask=()=>taskOverride||getTask();
  const fail=error=>{if(disposed)return;const n=dialog.querySelector('.form-error');if(n){n.textContent=error.message;n.hidden=false;}else onError(error);};
  async function load(){
    const id=getCase()?.id;if(disposed||!id)return;
    const generation=++epoch,task=selectedTask();
    const data=await api.getCase(id);
    if(disposed||generation!==epoch||getCase()?.id!==id||selectedTask()!==task)return;
    caseId=id;const status=task==='research_intake'?data.research_assistance:task==='intake'?data.brief_assistance:data.ai_assistance;
    if(!status)throw new Error('AI setup checks are not available from this server yet. The updated API must be loaded before sending.');
    review=status.permission_review;
    dialog.innerHTML=renderAiSetup(status,data.title);
    if(!dialog.open)dialog.showModal();
    dialog.querySelector('h2').focus();
  }
  const open=event=>{
    const control=event.target.closest('[data-ai-setup]');
    if(disposed||!control||busy)return;
    opener=control;taskOverride=control.dataset?.aiTask||null;load().catch(error=>{if(!disposed)onError(error);});
  };
  document.addEventListener('click',open);
  dialog.addEventListener('cancel',event=>{if(busy)event.preventDefault();});
  dialog.addEventListener('close',()=>{epoch++;review=null;caseId=null;if(opener?.isConnected)opener.focus();else document.querySelector('[data-ai-setup]')?.focus();});
  dialog.addEventListener('click',async event=>{
    const button=event.target.closest('button');if(!button||busy)return;
    if(button.hasAttribute('data-ai-close'))dialog.close();
    if(button.hasAttribute('data-ai-refresh')){
      if(dialog.querySelector('[name="reason"]')?.value){fail(new Error('Close and reopen setup to refresh. Your approval wording is kept until you close.'));return;}
      try{await load();await refresh();}catch(error){fail(error);}
    }
    if(button.dataset.aiDestination){dialog.close();navigate(button.dataset.aiDestination);}
  });
  dialog.addEventListener('submit',async event=>{
    event.preventDefault();if(busy||!review||!caseId)return;
    if(getCase()?.id!==caseId){fail(new Error('The selected case changed. Reopen AI setup.'));return;}
    const form=event.target,fields=new FormData(form),id=caseId,approvedReview=review;
    if(!form.reportValidity())return;
    busy=true;const controls=[...dialog.querySelectorAll('input,select,textarea,button')];controls.forEach(n=>n.disabled=true);
    try{
      await api.approveProviderData(id,{tasks:[approvedReview.task],hours:Number(fields.get('hours')),reason:fields.get('reason').trim(),terms_confirmed:fields.get('terms')==='on',expected_source_digest:approvedReview.source_digest,expected_provider_binding:approvedReview.provider_binding});
      if(!disposed){await load();await refresh();}
    }catch(error){fail(error);}finally{busy=false;controls.forEach(n=>n.disabled=false);}
  });
  return {destroy(){disposed=true;epoch++;review=null;caseId=null;opener=null;document.removeEventListener('click',open);dialog.remove();}};
}
