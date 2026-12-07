import {decodeValue} from '../requests/form.js';
import {delegationReview,delegationPayload} from './delegation.js';
import {renderBriefChat,renderBriefDetails,renderSharedRequirementReview,renderBriefAiStep,completeBriefAiStep,updateRequirementReview,confirmationIsCurrent,briefReplyContextReady} from './brief-chat.js';
import {escapeHtml as e} from '../comparisons/table.js';
import {authorityPayload, renderWorkingLimitsForm} from './authority.js';
import {renderDocumentCoverage,coverageDecisions} from './document-coverage.js';
import {takeChatDraft,restoreChatDraft,renderMessage,renderPending,formatReply} from '../agents/conversation.js';

const key = () => crypto.randomUUID();
const names = {edit_brief:'Edit brief',parse_attachment:'Read attachment',summarize_attachment:'Summarize attachment',lookup_records:'Check saved records',explore_records:'Explore saved records',check_availability:'Check availability',check_affordability:'Check affordability',qualify_supplier:'Check supplier fit',draft_outreach:'Prepare outreach',compare_offers:'Compare offers',save_candidates:'Save reviewed candidates'};
const shown = value => value === null ? 'Not decided' : typeof value === 'object' ? JSON.stringify(value) : String(value);
const errorLine = '<p class="form-error" role="alert" hidden></p>';
const patchFacts = g => g.facts.map(f => ({...f,state:f.state==='confirmed'?'proposed':f.state}));
const patchQuestions = (g, facts) => g.questions.filter(q => ['open','deferred'].includes(q.status) && facts.some(f=>f.key===q.fact_key&&f.state==='unknown')).map(({id,fact_key,text,reason,kind,blocks,deferrable})=>({id,fact_key,text,reason,kind,blocks,deferrable}));

export function sourceLocationLabel(source, documents=[]) {
  if(source.kind!=='document')return '';
  const document=(Array.isArray(documents)?documents:[]).find(item=>item.id===source.id);
  const isPdf=document && (document.media_type==='application/pdf'||/\.pdf$/i.test(document.filename||''));
  return isPdf&&source.page?` · page ${source.page}`:' · document text';
}

// Passive evaluation timestamps do not represent a changed case or remount editors.
export const goalProjectionSignature = projection => JSON.stringify(projection,(key,value)=>key==='evaluated_at'?undefined:value);

export const goalResearchSignature = research => JSON.stringify(research?.report
  ? {...research,report:{...research.report,request:{...research.report.request,as_of:undefined}}}
  : research);

export function editedRequirement(previous, fields, sourceChoice) {
  const requirement={...previous,...fields};
  if(previous?.value_type==='money'&&fields.value_type!=='money')delete requirement.currency;
  if(previous?.tolerance!=null && (!['number','money'].includes(fields.value_type)||!['equals','lte','gte'].includes(fields.operator)))
    throw new Error('This requirement has a numeric tolerance. Keep a numeric value and an Equals, At most or At least rule.');
  if(previous?.source_evidence_id||previous?.source_note){
    if(!['recorded','buyer'].includes(sourceChoice))throw new Error('Choose the source for this edited requirement.');
    if(sourceChoice==='buyer'){requirement.source_evidence_id=null;requirement.source_note=null;}
  }
  return requirement;
}

export function goalStatus(data) {
  const g=data.goal_first;
  if(g.progress)return g.progress;
  if(data.status==='stopped')return {status:'stopped',label:'Stopped',detail:'Saved work remains available.'};
  if(g.control_state==='paused')return {status:'paused',label:'Paused',detail:'Resume when you are ready.'};
  if(g.input_state!=='ready')return {status:'preparing_context',label:'Inputs need attention',detail:'Settle the selected files before preparing work.'};
  if(g.preparations?.[0]?.status==='pending')return {status:'preparing_context',label:'Preparation pending',detail:'An interrupted or uncertain request needs recovery; it is never replayed automatically.'};
  if(g.questions.some(q=>q.status==='open'))return {status:'waiting_for_answer',label:'Waiting for your answer',detail:'The next material question is below.'};
  if(g.facts.some(f=>f.role==='supplier_requirement'&&f.state==='proposed'))return {status:'needs_confirmation',label:'Requirements need review',detail:'Review the exact constraints before confirming.'};
  return {status:'blocked',label:'Saved · ready to shape',detail:g.preparations?.[0]?.result?.notice||'Prepare the working brief or add a requirement directly.'};
}

export {renderGoalEntry} from './sourcing-entry.js';

export function renderGoalWorkspace(data,options={}) {
  return renderBriefChat(data,goalStatus(data),options);
}

export function bindGoalFirst({api,getCase,getPreferences=()=>({}),openCase,refresh,run,notice,onError,isBusy,isDirty,setBusy,onClean,onCreated,onEditing,onWork=()=>{},onSourceIntent=()=>{},onResearchReady=()=>{}}) {
  const editor=document.createElement('section');
  editor.id='goal-case-editor';
  editor.className='goal-dialog goal-inline-editor';editor.hidden=true;editor.tabIndex=-1;editor.setAttribute('role','region');editor.setAttribute('aria-label','Sourcing case details');
  let editorReturn=null,editorOwnsDirty=false,editorScroll=null;
  let limitsPanel = null;
  const limitsSignature = () => JSON.stringify(Array.from(editor.querySelector('form')?.elements || [])
    .filter(field=>field.name).map(field=>[field.name,/^(checkbox|radio)$/.test(field.type)?field.checked:field.value]));
  function showEditor(inChat=false,focus=true,readOnly=false){
    const main=document.querySelector('[data-goal-workspace] .goal-main');
    if(!main)return;
    const thread=main.querySelector('#goal-thread-scroll'),composer=main.querySelector('#goal-chat-form');
    if(!thread)return;
    if(focus)onSourceIntent();
    if(editor.hidden){editorReturn=document.activeElement;if(thread)editorScroll={top:thread.scrollTop,atEnd:thread.scrollHeight-thread.scrollTop-thread.clientHeight<30,pageY:globalThis.window?.scrollY};}
    // Switch views without replacing the chat or its unsent inputs.
    thread.after(editor);thread.hidden=!inChat;if(composer)composer.hidden=true;
    editor.hidden=false;editor.className='goal-dialog goal-inline-editor'+(inChat?' goal-chat-editor':'');main.dataset.goalView=inChat?'edit':'details';
    const back=editor.querySelector('header [data-goal-editor-close]');
    if(back){back.className='text-button goal-view-back';back.textContent=inChat?'Cancel edit':'← Back to chat';back.setAttribute('aria-label',inChat?'Cancel brief edit':'Back to chat');}
    editorOwnsDirty=!readOnly&&Boolean(editor.querySelector('form'));
    for(const form of main.querySelectorAll('form'))if(!editor.contains(form))form.inert=editorOwnsDirty;
    onEditing?.(editorOwnsDirty);
    const details=main.closest('[data-goal-workspace]')?.querySelector('[data-goal-action="details"]');
    if(inChat)details?.removeAttribute('aria-current');else details?.setAttribute('aria-current','page');
    if(focus){editor.scrollTop=0;editor.focus({preventScroll:true});}
    if(focus&&!inChat){
      const top=editor.getBoundingClientRect?.().top,headerBottom=document.querySelector('#workspace-header')?.getBoundingClientRect?.().bottom||0;
      if(Number.isFinite(top))globalThis.window?.scrollTo(0,Math.max(0,(globalThis.window?.scrollY||0)+top-headerBottom-12));
    }
  }
  function closeEditor(){
    if(editor.hidden)return;
    onSourceIntent();
    if(limitsPanel){
      const {pane,viewport,nav,trigger,top}=limitsPanel;
      limitsPanel=null;
      editor.hidden=true;
      delete viewport.dataset.limitsOpen;
      if(nav)nav.inert=false;
      trigger?.setAttribute('aria-expanded','false');
      for(const form of pane.closest('.unified-chat-layout').querySelectorAll('form'))form.inert=false;
      viewport.scrollTop=top;
      onClean?.();
      editorOwnsDirty=false;
      if(trigger?.isConnected)trigger.focus({preventScroll:true});
      return;
    }
    const main=editor.closest('.goal-main'),thread=main?.querySelector('#goal-thread-scroll'),composer=main?.querySelector('#goal-chat-form');
    editor.hidden=true;if(thread)thread.hidden=false;if(composer)composer.hidden=false;
    if(main)main.dataset.goalView='chat';
    for(const form of main?.querySelectorAll('form')||[])form.inert=false;
    if(editorOwnsDirty)onClean?.();editorOwnsDirty=false;
    document.querySelector('[data-goal-action="details"]')?.removeAttribute('aria-current');
    if(thread&&editorScroll)thread.scrollTop=editorScroll.atEnd?thread.scrollHeight:editorScroll.top;
    if(Number.isFinite(editorScroll?.pageY))globalThis.window?.scrollTo(0,editorScroll.pageY);
    if(editorReturn?.isConnected)editorReturn.focus({preventScroll:true});
  }
  function inspectSource(html,trigger,focus=true){
    if(!document.querySelector('[data-goal-workspace] .goal-main'))return false;
    if(!editor.hidden&&editorOwnsDirty){notice('Save or close the current edit before reviewing this source.');return true;}
    editor.innerHTML=`<header><button type="button" class="text-button" data-goal-editor-close aria-label="Back to chat">← Back to chat</button></header>${html}`;
    showEditor(false,focus,true);if(focus&&trigger)editorReturn=trigger;
    return true;
  }

  let startKey=key(),savedId=null,entrySignature=null,uploadResults=[],activeFact=null,editorBasis=null,coverageDraft=null,documentSource=null;
  const fileKeys=new Map();
  const fail=(error,root)=>{const target=root.querySelector('.form-error');if(target){target.hidden=false;target.textContent=error.message+(error.status===409?' Your wording is kept. Review the latest saved state before applying it.':'');if(error.status===409&&root.tagName==='FORM'){const review=document.createElement('button');review.type='button';review.className='text-button';review.dataset.goalConflict='';review.textContent='Review latest saved state';target.append(document.createElement('br'),review);}}else onError(error);};
  const payload=(g,request_key=key())=>({request_key,expected_draft_version:g.draft_version});
  const requestKey=form=>{const signature=JSON.stringify([...new FormData(form)].map(([name,value])=>[name,typeof value==='string'?value:[value.name,value.size,value.lastModified]]));if(form.dataset.requestSignature!==signature){form.dataset.requestSignature=signature;form.dataset.requestKey=key();}return form.dataset.requestKey||(form.dataset.requestKey=key());};
  const current=()=>getCase();
  async function reviewConflict(form){
    const id=current().id;
    if(editor.contains(form)){
      const fresh=await api.getCase(id),fact=activeFact?fresh.goal_first.facts.find(f=>f.id===activeFact.id):null;
      const area=form.querySelector('.form-error');area.textContent=`Current saved draft v${fresh.goal_first.draft_version}${fact?`: ${fact.label}: ${shown(fact.value)}`:''}. Your entered values are still above.`;
      const rebase=document.createElement('button');rebase.type='button';rebase.className='text-button';rebase.textContent='Use my edit with this reviewed version';
      rebase.onclick=()=>{editorBasis=fresh;delete form.dataset.requestKey;delete form.dataset.requestSignature;area.textContent='Latest version selected. Review your values and save again.';};area.append(document.createElement('br'),rebase);return;
    }
    const values=[...new FormData(form)],formId=form.id,question=form.dataset.question;
    await refresh();
    const target=document.getElementById(formId);
    if(!target||question&&target.dataset.question!==question){
      editor.innerHTML='<header><h2>Your unsaved wording</h2><button class="icon-button" type="button" data-goal-editor-close aria-label="Close saved wording">×</button></header><p>The question changed. Review the current case before using this wording.</p><textarea readonly rows="6"></textarea>';
      editor.querySelector('textarea').value=values.map(([name,value])=>`${name}: ${value}`).join('\n');showEditor();return;
    }
    for(const field of target.elements){if(!field.name||field.type==='file')continue;const saved=values.filter(([name])=>name===field.name).map(([,value])=>value);if(field.type==='checkbox'||field.type==='radio')field.checked=saved.includes(field.value);else if(saved.length)field.value=saved[0];}
    if(formId==='goal-confirm-form')updateRequirementReview(target,current());
    target.dataset.unsaved='true';target.dispatchEvent(new Event('input',{bubbles:true}));
    const area=target.querySelector('.form-error');area.hidden=false;area.textContent='Latest state loaded. Your wording is kept; review the updated question or constraint set before submitting again.';
  }
  async function prepare(continueFrom=null){const data=current(),g=data.goal_first;onWork('Preparing your working brief',data.id);const outcome=await api.prepareGoal(data.id,{...payload(g),expected_input_version:g.input_version,...(continueFrom?{continue_from:continueFrom}:{})});if(['failed','fallback','stale'].includes(outcome?.status))onWork('Saved result needs attention',data.id,true);await refresh();}
  async function upload(files,id,stage=current()?.entry_capability||'brief'){
    if(files.length>8)throw new Error('Choose at most 8 files.');
    const results=[];
    for(const [i,file] of [...files].entries()){
      if(file.size>25*1024*1024){results.push({file,error:'File exceeds 25 MB'});continue;}
      const identity=JSON.stringify([id,stage,file.name,file.size,file.lastModified]);if(!fileKeys.has(identity))fileKeys.set(identity,key());
      try{const doc=await api.uploadDocument(id,file,{request_key:fileKeys.get(identity),agent:stage});results.push({file,doc});}
      catch(error){results.push({file,error:error.message});}
    }
    return results;
  }
  async function start(goal,files=[],stage=null,intent='brief_only',source='entry',beforeOpen,conversation={}){
    if(files.length>8||[...files].some(file=>file.size>25*1024*1024))throw new Error('Choose up to 8 documents, no larger than 25 MB each.');
    const signature=JSON.stringify([goal,intent,stage,[...files].map(f=>[f.name,f.size,f.lastModified]),conversation]);
    if(entrySignature!==signature){if(savedId)throw new Error('The previous case is saved. Open it to finish its inputs before starting another.');startKey=key();entrySignature=signature;}
    onWork('Saving your first message');
    const created=await api.createSourcing({goal,entry_capability:stage||'brief',entry_intent:stage&&stage!=='brief'?'specialist_task':intent,request_key:startKey,has_initial_attachments:files.length>0,initial_attachment_count:files.length,...conversation});
    savedId=created.id;onWork('Case saved · opening your conversation',created.id);
    beforeOpen?.(created.id);
    await openCase(created.id,stage?`agent-${stage}`:'agent-brief',false,null,null,{deferCaseList:stage==='research'});
    onCreated?.(created.id,{source,stage});
    savedId=null;entrySignature=null;startKey=key();
    if(files.length){
      uploadResults=await upload(files,created.id,stage||'brief');await refresh();
      if(uploadResults.some(r=>r.error||r.doc?.extraction_status!=='extracted')){
        const form=document.getElementById('goal-inputs-form');
        if(form){form.elements.failed_uploads.value=uploadResults.filter(r=>r.error).map(r=>r.file.name).join('\n');const summary=document.createElement('p');summary.className='form-error';summary.setAttribute('role','alert');summary.textContent=uploadResults.filter(r=>r.error).map(r=>`${r.file.name}: ${r.error}`).join(' · ');form.prepend(summary);}
        notice('Case saved. Review failed inputs before preparing.');return;
      }
      const g=current().goal_first;
      await api.finalizeGoalInputs(created.id,{...payload(g),expected_input_version:g.input_version,document_ids:uploadResults.map(r=>r.doc.id)});
      await refresh();
    }
    if (stage === 'research') {
      if (current()?.id === created.id && await onResearchReady(created.id, current().research_chat)) await refresh({deferCaseList:true});
    } else if ((!stage || stage === 'brief') && current().brief_assistance?.can_send === true) await prepare();
    else await refresh();
    savedId=null;entrySignature=null;startKey=key();uploadResults=[];

  }
  function editFact(fact=null,source=null){
    activeFact=fact;documentSource=source;editorBasis=structuredClone(current());
    editor.innerHTML=`<form id="goal-fact-form"><header><h2>${fact?'Edit brief detail':'Add to your brief'}</h2><button class="icon-button" type="button" data-goal-editor-close aria-label="Cancel brief edit">×</button></header>${source?`<p class="small-note">Exact document passage</p><blockquote>${e(source.passage)}</blockquote>`:''}<input type="hidden" name="key" value="${e(fact?.key||'fact_'+key().replaceAll('-','').slice(0,16))}"><label>Detail name<input name="label" required maxlength="160" value="${e(fact?.label||'')}" placeholder="For example, guest count or dietary options"></label><label>Detail<input name="value" maxlength="2000" value="${e(fact?.value===null?'':shown(fact?.value??''))}" placeholder="What does the supplier need to provide?"></label><label>Use this as<select name="role">${[['supplier_requirement','Supplier requirement'],['buyer_fact','Buyer context'],['buyer_unknown','Unknown buyer context'],['research_instruction','Research instruction']].map(([v,l])=>`<option value="${v}" ${fact?.role===v?'selected':''}>${l}</option>`).join('')}</select></label><label class="goal-check goal-fact-supplier" ${fact&&fact.role!=='supplier_requirement'?'hidden':''}><input type="checkbox" name="mandatory" ${fact?.requirement?.mandatory!==false?'checked':''}>Must-have supplier requirement</label><label class="goal-check"><input type="checkbox" name="unknown" ${fact?.state==='unknown'?'checked':''}>Not decided yet</label><section class="goal-fact-options"><h3>Detail options</h3><div class="goal-form-grid" data-goal-known><label>Value type<select name="value_type"><option value="text">Text</option><option value="money" ${fact?.value_type==='money'||fact?.requirement?.value_type==='money'?'selected':''}>Money</option><option value="number" ${typeof fact?.value==='number'?'selected':''}>Number</option><option value="boolean" ${typeof fact?.value==='boolean'?'selected':''}>True / false</option></select></label><label class="goal-fact-supplier-rule">Matching rule<select name="operator">${['equals','contains','lte','gte','true'].map(v=>`<option value="${v}" ${fact?.requirement?.operator===v?'selected':''}>${{equals:'Equals',contains:'Contains',lte:'At most',gte:'At least',true:'Required true'}[v]}</option>`).join('')}</select></label><label class="goal-fact-supplier-rule">Unit<input name="unit" maxlength="80" value="${e((fact?.value_type==='money'||fact?.requirement?.value_type==='money')?(fact?.value_type==='money'?(fact.currency||''):(fact?.requirement?.currency||''))+((fact?.unit||fact?.requirement?.unit)?' / '+(fact?.unit||fact?.requirement?.unit):''):fact?.requirement?.unit||'')}"></label></div><label data-goal-unknown>Answer needed for<select name="blocks">${Object.entries(names).filter(([a])=>!['edit_brief','parse_attachment','summarize_attachment'].includes(a)).map(([v,l])=>`<option value="${v}">${l}</option>`).join('')}</select></label>${fact?.requirement?[['Unit',fact.requirement.unit],['Weight',fact.requirement.weight],['Tolerance',fact.requirement.tolerance],['Valid until',fact.requirement.valid_until]].filter(([,v])=>v!=null).map(([label,value])=>`<p class="small-note">${e(label)}: ${e(value)} · retained with this edit</p>`).join(''):''}${fact?.requirement?.source_evidence_id||fact?.requirement?.source_note?`<label class="goal-fact-supplier-rule">Source for this edit<select name="source_choice"><option value="">Choose the supporting source</option><option value="recorded">Keep the recorded source — reviewed for this edit</option><option value="buyer">Use my new statement</option></select></label><p class="small-note">Recorded source: ${e(fact.requirement.source_evidence_id||fact.requirement.source_note)}. Earlier versions remain in the case history.</p>`:''}<label>Additional context<textarea name="statement" rows="2" maxlength="4000"></textarea></label></section><p class="small-note">Saved to the working brief. You confirm the purchasing requirements separately.</p><div class="goal-form-actions"><button class="button button-primary" type="submit">Save to brief</button><button class="text-button" type="button" data-goal-editor-close>Cancel edit</button>${fact?'<button class="text-button" type="button" data-goal-remove-fact>Remove detail</button>':''}</div>${errorLine}</form>`;
    showEditor(true);updateFactFields();editor.scrollIntoView?.({block:'nearest'});editor.querySelector('input:not([type=hidden])').focus();
  }
  function clean(form){delete form.dataset.unsaved;onClean?.();}
  function updateFactFields(){
    const form=editor.querySelector('#goal-fact-form');if(!form)return;
    const supplier=form.elements.role.value==='supplier_requirement',unknown=form.elements.unknown.checked;
    for(const node of editor.querySelectorAll('.goal-fact-supplier,.goal-fact-supplier-rule'))node.hidden=!supplier||unknown;
    const known=editor.querySelector('[data-goal-known]'),question=editor.querySelector('[data-goal-unknown]');
    const money=form.elements.value_type?.value==='money',unitControl=form.elements.unit;
    if(money&&!unknown)unitControl.closest('label').hidden=false;
    if(unitControl)unitControl.maxLength=money?106:80;
    if(unitControl)unitControl.title=money?'State CODE or CODE / unit, for example AED / hour. Missing currency stays unresolved.':'';
    if(known)known.hidden=unknown;if(question)question.hidden=!unknown;
  }
  editor.addEventListener('change',event=>{if(['role','unknown','value_type'].includes(event.target.name))updateFactFields();});
  editor.addEventListener('invalid', event => {
    const section = event.target.closest('[data-limits-section]')?.dataset.limitsSection;
    if (section) event.target.form.elements.limits_section.value = section;
  }, true);
  editor.addEventListener('click',async event=>{
    const sourceButton=event.target.closest('button[data-document],button[data-evidence],button[data-advisory-source]');
    if(!editorOwnsDirty&&sourceButton?.type==='button'&&Object.keys(sourceButton.dataset).length===1
      &&(sourceButton.dataset.document||sourceButton.dataset.evidence||sourceButton.dataset.advisorySource))return;
    event.stopPropagation();
    if(event.target.closest('[data-coverage-save]')){
      const form=event.target.closest('#goal-coverage-form');if(isBusy()||!form||!coverageDraft)return;
      setBusy(true);
      try{
        if(current()?.id!==coverageDraft.caseId)throw new Error('The selected case changed; reopen this document review.');
        const decisions=coverageDecisions(form,coverageDraft.data,{partial:true});
        const saved=await api.saveDocumentCoverage(coverageDraft.caseId,{expected_basis:coverageDraft.data.basis,
          expected_version:coverageDraft.data.draft_version,decisions});
        coverageDraft.data.draft_version=saved.draft_version;coverageDraft.data.draft_decisions=decisions;
        notice('Document review progress saved for this case.');
      }catch(error){fail(error,editor);}finally{setBusy(false);}return;
    }
    if(event.target.closest('[data-coverage-add]')){
      const block=event.target.closest('[data-coverage-segment]'),segment=coverageDraft?.data.segments.find(item=>item.id===block?.dataset.coverageSegment);
      const quote=block?.querySelector('[name="source_quote"]')?.value;
      if(!segment||!quote||!segment.text.includes(quote)){fail(new Error('Copy an exact passage from this section before adding the requirement.'),editor);return;}
      editFact(null,{kind:'document',id:segment.document_id,page:segment.page,passage:quote});return;
    }
    if(event.target.closest('[data-goal-conflict]')){try{await reviewConflict(event.target.closest('form'));}catch(error){fail(error,editor);}return;}
    if(event.target.closest('[data-goal-editor-close]')){if(!limitsPanel||!isBusy())closeEditor();return;}
    if(event.target.closest('button[data-goal-action],button[data-goal-view],button[data-goal-fact],button[data-goal-source]')){await click(event);return;}
    if(event.target.closest('[data-goal-remove-fact]')){
      const data=editorBasis||current(),g=data.goal_first,facts=patchFacts(g).filter(f=>f.id!==activeFact.id);
      try{await api.patchGoal(data.id,{...payload(g),facts,questions:patchQuestions(g,facts)});closeEditor();await refresh();}catch(error){fail(error,editor);}
    }
  });
  editor.addEventListener('submit',async event=>{
    event.stopPropagation();
    event.preventDefault();
    if(['goal-ai-editor-form','goal-confirm-form'].includes(event.target.id)){await submit(event);return;}
    if(isBusy())return;setBusy(true);
    try {
    const form=event.target,data=editorBasis||current(),g=data.goal_first;
    if(form.id==='goal-coverage-form'){
      try{
        if(!coverageDraft||current()?.id!==coverageDraft.caseId)throw new Error('The selected case changed; reopen this document review.');
        const decisions=coverageDecisions(form,coverageDraft.data);
        if(!form.querySelector('[name="original_documents_reviewed"]')?.checked)throw new Error('Confirm that you reviewed the original files, including information that was not extracted.');
        await api.confirmDocumentCoverage(data.id,{request_key:requestKey(form),expected_basis:coverageDraft.data.basis,
          expected_progress_version:coverageDraft.data.draft_version,decisions,original_documents_reviewed:true});
        closeEditor();coverageDraft=null;await refresh();
      }catch(error){fail(error,editor);}return;
    }
    if(form.id==='goal-delegate-form'){
      try{await api.delegateGoal(data.id,delegationPayload(data,new FormData(form),requestKey(form)));closeEditor();await refresh();}catch(error){fail(error,form);}return;
    }
    if(form.id==='goal-close-delegation-form'){
      try{await api.closeDelegation(data.id,{...payload(g,requestKey(form)),run_id:g.coordination.run_id,expected_control_version:g.control_version,reason:String(new FormData(form).get('reason')).trim()});closeEditor();await refresh();}catch(error){fail(error,form);}return;
    }
    if(form.id==='goal-scope-form'){
      const values=new FormData(form);
      try{await api.confirmGoalResearchScope(data.id,{...payload(g,requestKey(form)),expected_native_requirement_version:data.active_requirement_version,goal:String(values.get('goal')).trim(),location:String(values.get('location')).trim(),source_mode:values.get('source_mode'),execution:values.get('execution'),max_requests:Number(values.get('max_requests')),minutes:Number(values.get('minutes'))});closeEditor();await refresh();}catch(error){fail(error,form);}return;
    }
    if(form.id==='goal-recovery-form'){
      try{await api.recoverGoalPreparation(data.id,{...payload(g,requestKey(form)),preparation_id:g.pending_preparation.id,reason:String(new FormData(form).get('reason')).trim()});closeEditor();await refresh();}catch(error){fail(error,form);}return;
    }
    if(form.id==='goal-limits-form'){
      try{await api.reviseAuthority(data.id,authorityPayload(form,data));closeEditor();await refresh();}catch(error){fail(error,form);}return;
    }
    if(form.id!=='goal-fact-form')return;
    const values=new FormData(form),unknown=values.has('unknown'),type=values.get('value_type'),raw=type==='money'?String(values.get('value')):String(values.get('value')).trim();
    let decoded;
    try{decoded=unknown?{value:null}:decodeValue(raw,{value_type:type,unit:String(values.get('unit')||'')});}catch(error){fail(error,form);return;}
    let value=decoded.value;
    if(!unknown&&(raw===''||value===undefined||(typeof value==='number'&&!Number.isFinite(value)))){fail(new Error('Enter a valid value or choose Not decided.'),form);return;}
    const label=String(values.get('label')).trim(),factKey=String(values.get('key')).trim(),selectedRole=String(values.get('role')),role=selectedRole==='buyer_unknown'&&!unknown?'buyer_fact':selectedRole;
    let requirement=null;
    try {if(role==='supplier_requirement'&&!unknown)requirement=editedRequirement(activeFact?.requirement,{key:factKey,label,...decoded,mandatory:values.has('mandatory'),operator:values.get('operator'),value_type:type,...(type==='money'?{}:{unit:String(values.get('unit')||'').trim()||null})},values.get('source_choice'));}
    catch(error){fail(error,form);return;}
    const stated=type==='money'&&!unknown?`${decoded.currency||'currency unknown'} ${raw}${decoded.unit?' / '+decoded.unit:''}`:raw;
    const message=`${label}: ${unknown?'Not decided':stated}${values.get('statement')?'\n'+values.get('statement'):''}`;
    try{
      const receipt=documentSource?{draft_version:g.draft_version}:await api.goalStatement(data.id,{...payload(g,requestKey(form)+':statement'),message});
      const fact={id:activeFact?.id||null,key:factKey,label,role,value,...(type==='money'?{value_type:'money',currency:decoded.currency??null,unit:decoded.unit??null}:{}),state:unknown?'unknown':'proposed',origin:documentSource?'document_extraction':'buyer_statement',sources:documentSource?[documentSource]:[{kind:'statement',id:receipt.statement_id,passage:unknown?`${label}: Not decided`:stated,page:null}],requirement};
      const previous=patchFacts(g),facts=previous.some(f=>f.key===factKey)?previous.map(f=>f.key===factKey?fact:f):[...previous,fact];
      const questions=patchQuestions(g,facts).filter(q=>q.fact_key!==factKey);
      if(unknown)questions.push({fact_key:factKey,text:`What is ${label.toLowerCase()}?`,reason:`Needed to ${String(names[values.get('blocks')]).toLowerCase()}.`,blocks:[values.get('blocks')],deferrable:['check_affordability','check_availability'].includes(values.get('blocks'))});
      await api.patchGoal(data.id,{request_key:requestKey(form)+':patch',expected_draft_version:receipt.draft_version,facts,questions});
      documentSource=null;closeEditor();await refresh();
    }catch(error){fail(error,form);}
    }finally{setBusy(false);}
  });
  async function submit(event){
    const form=event.target;if(!form.id.startsWith('goal-'))return false;event.preventDefault();
    const data=current(),g=data.goal_first,values=new FormData(form),rk=requestKey(form),base=payload(g,rk);
    await run(event.submitter,form,async()=>{
      const workLabel={'goal-confirm-form':'Saving your requirement review','goal-answer-form':'Saving your answer','goal-inputs-form':'Settling your documents'}[form.id];
      if(workLabel)onWork(workLabel,data.id);
      if(['goal-ai-form','goal-ai-editor-form'].includes(form.id)){
        let preparingInChat=false;
        try{
          await completeBriefAiStep(api,data,{task:form.dataset.task,sourceDigest:form.dataset.sourceDigest,
            providerBinding:form.dataset.providerBinding,statementId:form.dataset.statement,
            reason:String(values.get('reason')),terms:values.get('terms')==='on',requestKey:rk,continueFrom:form.dataset.continueFrom},()=>current()?.id===data.id,onWork,()=>{if(form.id==='goal-ai-editor-form'){closeEditor();preparingInChat=true;}});
        }catch(error){
          const chat=preparingInChat&&current()?.id===data.id?document.querySelector('[data-goal-workspace] #goal-chat-form'):null;
          if(chat)fail(error,chat);
          throw error;
        }
      }else if(form.id==='goal-answer-form'){
        const defer=event.submitter?.name==='defer',answer=defer?'Not decided':String(values.get('answer')).trim();
        const question=g.questions.find(q=>q.id===form.dataset.question),fact=g.facts.find(f=>f.key===question?.fact_key);
        let decoded;
        if(!defer&&(fact?.value_type==='money'||['purchase_budget','budget','event_budget'].includes(fact?.key))){
          const match=answer.match(/^([A-Za-z]{3}) ([+-]?[0-9]+(?:\.[0-9]+)?)(?: \/ (.+))?$/);
          if(!match)throw new Error('Answer with the exact amount and stated currency, for example AED 160000.25.');
          decoded=decodeValue(match[2],{value_type:'money',unit:match[1]+(match[3]?' / '+match[3]:'')});
        }else decoded=/^-?\d+(?:\.\d+)?$/.test(answer)?decodeValue(answer):{value:answer};
        const value=decoded.value;
        await api.answerGoal(data.id,form.dataset.question,{...base,expected_question_version:Number(form.dataset.version),answer,...(defer?{defer:true}:decoded)});
      }else if(form.id==='goal-confirm-form'){
        if(!confirmationIsCurrent(form,data))throw Object.assign(new Error('The brief changed. Review the latest saved version before confirming.'),{status:409});
        const proposal={...base,request_key:rk+':decision',expected_confirmed_requirement_version:g.confirmed_requirement_version,expected_native_requirement_version:data.active_requirement_version,selected_fact_ids:values.getAll('fact')};
        if(!proposal.selected_fact_ids.length)throw new Error('Select the constraints you want to confirm.');
        const decision=await api.proposeGoalConfirmation(data.id,proposal);
        onWork('Confirming the reviewed requirements',data.id);
        await api.confirmGoal(data.id,{...proposal,request_key:rk+':confirm',decision_id:decision.decision_id,expected_decision_version:decision.decision_version,correction_note:String(values.get('note')).trim()});

      }else if(form.id==='goal-chat-form'){
        const message=String(values.get('message')).trim();
        const draft=takeChatDraft(form,message),pending=document.querySelector('#brief-message-pending');
        if(pending){const preferences=getPreferences();pending.innerHTML=renderMessage('brief',preferences,formatReply(message),{buyer:true})+renderPending('Replying…','brief',preferences);pending.hidden=false;const thread=pending.closest('.conversation-messages');if(thread)thread.scrollTop=thread.scrollHeight;}
        onWork('Saving your message',data.id);
        let saved;
        try{saved=await api.goalStatement(data.id,{...base,request_key:rk+':context',message});}
        catch(error){restoreChatDraft(draft,form);throw error;}
        finally{if(pending){pending.hidden=true;pending.replaceChildren();}}
        // Show the durable outgoing bubble before awaiting the specialist.
        // A failed save restores the draft; a failed reply keeps it
        // in the conversation and never triggers another automatic request.
        clean(form);form.reset?.();await refresh();
        onWork('Message saved · checking AI availability',data.id);
        const fresh=await api.getCase(data.id);
        if(fresh.ai_assistance?.can_send===true&&briefReplyContextReady(fresh)){onWork('Preparing your reply',data.id);const outcome=await api.converse(data.id,'brief',{request_key:'context-reply:'+saved.statement_id,message});if(outcome.status==='failed')onWork('Saved result needs attention',data.id,true);}
      }else if(form.id==='goal-inputs-form'){
        const files=[...form.elements.files.files];
        const results=files.length?await upload(files,data.id,form.dataset.agent||'brief'):[];
        if(results.some(r=>r.error)){throw new Error('Some uploads failed. Their filenames must be explicitly recorded before continuing.');}
        const fresh=await api.getCase(data.id),fg=fresh.goal_first;
        await api.finalizeGoalInputs(data.id,{request_key:rk,expected_draft_version:fg.draft_version,expected_input_version:fg.input_version,document_ids:[...new Set([...values.getAll('document'),...results.map(r=>r.doc.id)])],skipped_document_ids:values.getAll('skip'),failed_uploads:String(values.get('failed_uploads')||'').split('\n').map(x=>x.trim()).filter(x=>x&&!results.some(r=>r.doc&&r.file.name===x)),continue_without_failed:values.has('continue_without_failed')});
      }
      onWork('Loading the saved result',data.id);clean(form);await refresh();
    });return true;
  }
  function reviewLimits(){
    const data=current();
    if(!data?.goal_first||isBusy?.()||isDirty?.())return false;
    const pane=document.querySelector('#tab-content [data-chat-side-panel]');
    const viewport=pane?.querySelector('.sheet-viewport');
    if(!viewport)return false;
    if(!editor.hidden)closeEditor();
    const trigger=pane.querySelector('[data-goal-action="limits"]');
    const nav=pane.querySelector('.sheet-navigation');
    limitsPanel={pane,viewport,nav,trigger,top:viewport.scrollTop};
    editorBasis=structuredClone(data);
    activeFact=null;
    editor.className='goal-dialog goal-inline-editor working-limits-editor';
    editor.innerHTML=renderWorkingLimitsForm(data);
    limitsPanel.signature=limitsSignature();
    viewport.append(editor);
    viewport.dataset.limitsOpen='';
    viewport.scrollTop=0;
    pane.hidden=false;
    editor.hidden=false;
    if(nav)nav.inert=false;
    trigger?.setAttribute('aria-expanded','true');
    editorOwnsDirty=true;
    for(const form of pane.closest('.unified-chat-layout').querySelectorAll('form')){
      if(!editor.contains(form))form.inert=true;
    }
    onSourceIntent();
    onEditing?.(true);
    editor.querySelector('#working-limits-heading').focus({preventScroll:true});
    return true;
  }
  function reviewDelegation(){
    const data=current();if(!data?.goal_first||isBusy?.()||isDirty?.())return false;
    editorBasis=structuredClone(data);activeFact=null;editor.innerHTML=delegationReview(data);showEditor();return true;
  }
  function reviewPreparation(data,continueFrom=null){
    editor.innerHTML='<header><h2>Review AI preparation</h2><button type="button" class="text-button" data-goal-editor-close>← Back to chat</button></header>'+renderBriefAiStep(data,'intake',null,'goal-ai-editor-form');
    if(continueFrom){
      editor.querySelector('header').insertAdjacentHTML('afterend','<p>Recheck saved packets and continue within the original preparation deadline. This adds no time or money.</p>');
      editor.querySelectorAll('form,[data-goal-action="prepare"]').forEach(node=>{node.dataset.continueFrom=continueFrom;});
    }
    showEditor();
  }
  async function click(event){
    if(event.target.closest('[data-goal-conflict]')){await reviewConflict(event.target.closest('form'));return true;}
    const section=event.target.closest('button[data-agent-section]');
    if(limitsPanel&&section?.dataset.agentSection&&section.closest('.sheet-navigation')===limitsPanel.nav){
      if(limitsSignature()!==limitsPanel.signature){notice('Save or close your changed working limits before switching panels.');return true;}
      closeEditor();
      return false;
    }
    const button=event.target.closest('button[data-goal-action],button[data-goal-view],button[data-goal-fact],button[data-goal-source],button[data-goal-proposal],button[data-goal-reply]');if(!button)return false;
    const data=current(),g=data.goal_first;
    if(button.dataset.goalAction==='ai-status'&&!editor.hidden&&editorOwnsDirty){notice('Save or close the current edit before reviewing AI status.');return true;}
    if(button.dataset.goalAction==='prepare'&&!editor.hidden&&editorOwnsDirty){notice('Save or close the current edit before preparing this brief.');return true;}
    if(isDirty?.()&&(button.dataset.goalFact||button.dataset.goalSource||button.dataset.goalProposal||['details','add-fact','limits','scope','delegate','recover','review-prepare','review-continue','coverage'].includes(button.dataset.goalAction))){notice('Save your current wording before editing another part of this case.');return true;}
    if(button.dataset.goalAction==='ai-status'){editor.innerHTML=`<header><h2>AI assistance</h2><button type="button" class="icon-button" data-goal-editor-close aria-label="Close AI status">×</button></header><p>${e((data.ai_assistance||data.brief_assistance)?.label||'Current case setup')}</p>${(data.ai_assistance?.blockers||[]).map(b=>`<p><strong>${e(b.title)}</strong> ${e(b.detail)}</p>`).join('')}<p>Each preparation or reply checks current data permission, allowance and runtime capacity. Review a pending request in the conversation to continue it.</p>`;showEditor();return true;}
    if(button.dataset.goalAction==='details'){editor.innerHTML=renderBriefDetails(data,goalStatus(data));showEditor();return true;}
    if(button.dataset.goalReply){if(!briefReplyContextReady(data)){notice('Finish or review the current preparation before requesting a reply. Your saved message is retained.');return true;}const statement=g.statements.find(s=>s.id===button.dataset.goalReply);await run(button,null,async()=>{onWork('Preparing your reply',data.id);const outcome=await api.converse(data.id,'brief',{message:statement.body,request_key:'context-reply:'+statement.id});if(outcome.status==='failed')onWork('Saved result needs attention',data.id,true);await refresh();});return true;}
    if(button.dataset.goalView){await openCase(data.id,button.dataset.goalView);return true;}
    if(button.dataset.goalFact){editFact(g.facts.find(f=>f.id===button.dataset.goalFact));return true;}
    if(button.dataset.goalSource){const fact=g.facts.find(f=>f.id===button.dataset.goalSource);editor.innerHTML=`<header><h2>Source for ${e(fact.label)}</h2><button class="icon-button" type="button" data-goal-editor-close aria-label="Close source">×</button></header>${fact.sources.map(s=>`<article><span class="eyebrow">${e(({goal:'Your original request',statement:'Your saved message',document:'Selected document',requirement:'Existing confirmed requirement'})[s.kind]||s.kind)}${e(sourceLocationLabel(s,data.documents))}</span><blockquote>${e(s.passage)}</blockquote><section class="brief-review-data"><h4>Source details</h4><p>${e(s.kind)} · ${e(s.id)}</p></section></article>`).join('')}`;showEditor();return true;}
    if(button.dataset.goalProposal){const turn=data.agent_conversations.find(t=>t.id===button.dataset.goalProposal);editor.innerHTML=`<header><h2>Proposed brief changes</h2><button class="icon-button" type="button" data-goal-editor-close aria-label="Close proposal">×</button></header><p>Review these proposed facts before applying. Confirmed requirements stay unchanged.</p><ul>${turn.model.proposed_patch.facts.map(f=>`<li>${e(f.label)}: ${e(shown(f.value))}</li>`).join('')}</ul><button type="button" class="button button-primary" id="goal-apply-proposal">Apply to working brief</button>${errorLine}`;showEditor();editor.querySelector('#goal-apply-proposal').onclick=async()=>{try{await api.patchGoal(data.id,{...turn.model.proposed_patch,request_key:'proposal:'+turn.id,expected_draft_version:turn.model.proposed_draft_version});closeEditor();await refresh();}catch(error){fail(error,editor);}};return true;}
    if(button.dataset.goalAction==='requirements'){editor.innerHTML=renderSharedRequirementReview(data);showEditor(true);const back=editor.querySelector('header [data-goal-editor-close]');if(back){back.textContent='← Back to specialist';back.setAttribute('aria-label','Back to specialist');}return true;}
    if(button.dataset.goalAction==='coverage'){
      if(!editor.hidden&&editorOwnsDirty){notice('Save or close the current edit before reviewing document text.');return true;}
      try{const review=await api.getDocumentCoverage(data.id);if(current()?.id!==data.id)return true;
        coverageDraft={caseId:data.id,data:review};editorBasis=structuredClone(data);activeFact=null;
        editor.innerHTML=renderDocumentCoverage(review);showEditor(true);
        const back=editor.querySelector('header [data-goal-editor-close]');if(back){back.textContent='← Back to work';back.setAttribute('aria-label','Back to work');}
      }catch(error){onError(error);}return true;
    }
    if(button.dataset.goalAction==='add-fact'){editFact();return true;}
    if(['review-prepare','review-continue'].includes(button.dataset.goalAction)){
      reviewPreparation(data,button.dataset.goalAction==='review-continue'?g.preparations?.[0]?.id:null);return true;
    }
    if(button.dataset.goalAction==='delegate')return reviewDelegation();
    if(button.dataset.goalAction==='scope'){
      editorBasis=structuredClone(data);activeFact=null;
      editor.innerHTML=`<form id="goal-scope-form"><header><h2>Confirm research scope</h2><button type="button" class="icon-button" data-goal-editor-close aria-label="Close research scope">×</button></header><p>Review this exact saved-record check. Supplier requirements stay separate; date and purchase budget can remain unknown.</p><label>Use this investigation<select name="execution" required><option value="">Choose how this work is owned</option><option value="independent">Independent specialist task</option>${g.coordination?.status==='active'?'<option value="delegated">Within the reviewed case delegation</option>':''}</select></label><label>Research goal<textarea name="goal" required minlength="10" maxlength="4000" rows="3">${e(g.original_goal.length<=4000?g.original_goal:'')}</textarea></label><label>Research area<input name="location" required minlength="2" maxlength="160" value="${e(g.context_fields?.research_area?.value??'')}" placeholder="City or delivery area"></label>${g.context_fields?.research_area?.status==='conflict'?'<p class="small-note" role="status">Your saved location details disagree. Review them before choosing the research area.</p>':''}<label>Sources<select name="source_mode"><option value="case">This case only</option><option value="saved">Permitted saved records and local index</option></select></label><div class="goal-form-grid"><label>Requests · maximum<input type="number" name="max_requests" min="4" max="40" value="12" required></label><label>Minutes · maximum<input type="number" name="minutes" min="1" max="15" value="5" required></label></div><p class="small-note">No new public collection or supplier contact. These bounds add no operating money; native source, model and spending controls still apply.</p><button class="button button-primary" type="submit">Confirm scope & check records</button>${errorLine}</form>`;showEditor();return true;
    }
    if(button.dataset.goalAction==='recover'){
      editorBasis=structuredClone(data);activeFact=null;
      editor.innerHTML=`<form id="goal-recovery-form"><header><h2>Review interrupted preparation</h2><button class="icon-button" type="button" data-goal-editor-close aria-label="Close recovery">×</button></header><p>The prior execution owner has exited. This retires the unavailable proposal. Original usage and uncertain charges remain recorded; no model request is replayed.</p><label>Recovery reason<textarea name="reason" minlength="10" maxlength="500" required rows="3"></textarea></label><button class="button button-primary" type="submit">Retire interrupted preparation</button>${errorLine}</form>`;showEditor();return true;
    }
    if(button.dataset.goalAction==='limits')return reviewLimits();
    await run(button,null,async()=>{
      if(button.dataset.goalAction==='prepare'){
        if(data.brief_assistance?.can_send===true){closeEditor();await prepare(button.dataset.continueFrom);return;}
        else {reviewPreparation(data);return;}
      }
      else if(button.dataset.goalAction==='refresh-ai'){await refresh();return;}
      else if(['pause','resume'].includes(button.dataset.goalAction))await api.controlGoal(data.id,{...payload(g),action:button.dataset.goalAction,reason:'Buyer requested '+button.dataset.goalAction});
      else if(button.dataset.goalAction==='stop')await api.stop(data.id,'Buyer stopped this sourcing case');
      await refresh();
    });return true;
  }
  const change=event=>{if(event.target.name==='fact'&&event.target.form?.id==='goal-confirm-form')updateRequirementReview(event.target.form,current());};
  return {start,submit,click,change,closeEditor,inspectSource,reviewLimits,reviewDelegation,clear(){closeEditor();editor.innerHTML='';startKey=key();savedId=null;entrySignature=null;uploadResults=[];activeFact=null;editorBasis=null;fileKeys.clear();}};
}
