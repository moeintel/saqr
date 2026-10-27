import {escapeHtml as e} from '../comparisons/table.js';
import {AGENTS} from '../agents/workspace.js';
import {authorityPayload} from './authority.js';

const key = () => crypto.randomUUID();
const names = {edit_brief:'Edit brief',parse_attachment:'Read attachment',summarize_attachment:'Summarize attachment',lookup_records:'Check saved records',explore_records:'Explore saved records',check_availability:'Check availability',check_affordability:'Check affordability',qualify_supplier:'Check supplier fit',draft_outreach:'Prepare outreach',compare_offers:'Compare offers',save_candidates:'Save reviewed candidates'};
const shown = value => value === null ? 'Not decided' : typeof value === 'object' ? JSON.stringify(value) : String(value);
const errorLine = '<p class="form-error" role="alert" hidden></p>';
const sourceButton = fact => `<button class="text-button goal-source" type="button" data-goal-source="${e(fact.id)}">View source</button>`;
const patchFacts = g => g.facts.map(f => ({...f,state:f.state==='confirmed'?'proposed':f.state}));
const patchQuestions = (g, facts) => g.questions.filter(q => ['open','deferred'].includes(q.status) && facts.some(f=>f.key===q.fact_key&&f.state==='unknown')).map(({id,fact_key,text,reason,kind,blocks,deferrable})=>({id,fact_key,text,reason,kind,blocks,deferrable}));

// Passive evaluation timestamps do not represent a changed case or remount editors.
export const goalProjectionSignature = projection => JSON.stringify(projection,(key,value)=>key==='evaluated_at'?undefined:value);

export const goalResearchSignature = research => JSON.stringify(research?.report
  ? {...research,report:{...research.report,request:{...research.report.request,as_of:undefined}}}
  : research);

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

export function renderGoalWorkspace(data) {
  const g=data.goal_first, status=goalStatus(data), stopped=data.status==='stopped'||g.permissions?.can_operate===false, paused=g.control_state==='paused', canControl=g.permissions?.can_control!==false;
  const q=Object.hasOwn(g,'next_question_id')?g.questions.find(q=>q.id===g.next_question_id):g.questions.find(q=>q.status==='open');
  const candidates=g.facts.filter(f=>f.role==='supplier_requirement'&&f.requirement&&f.state!=='unknown');
  const current=data.requirements?.requirements||[];
  const needsConfirmation=candidates.some(f=>f.state!=='confirmed')||candidates.length!==current.length;
  const turns=data.agent_conversations?.filter(t=>t.agent==='brief')||[];
  const preparation=g.preparations?.[0];
  const facts=g.facts.filter(f=>!(f.key==='goal'&&f.value===g.original_goal));
  const preparationUnavailable=preparation?.status==='fallback';
  const requestBody=`<p>${e(g.original_goal)}</p>${g.facts.find(f=>f.key==='goal'&&f.value===g.original_goal)?sourceButton(g.facts.find(f=>f.key==='goal'&&f.value===g.original_goal)):''}`;
  return `<div class="goal-workspace" data-goal-workspace data-case-id="${e(data.id)}"><section class="goal-main" aria-label="Sourcing conversation and work"><div id="goal-thread-scroll" class="goal-chat-thread" role="log" aria-label="Brief conversation"><div class="goal-intro"><span class="eyebrow">SOURCING BRIEF · WORKING v${g.draft_version}</span><h2 id="goal-workspace-heading" class="sr-only">Sourcing Brief conversation</h2>${!(preparationUnavailable&&status.status==='needs_confirmation'&&!candidates.length)?`<div class="goal-progress" role="status" data-status="${e(status.status)}"><span class="goal-status-dot"></span><div><strong>${e(status.label)}</strong><p>${e(status.detail)}</p></div></div>`:''}</div>
    <article class="goal-original-request goal-user-message"><span class="eyebrow">YOU</span>${requestBody}</article>
    ${preparation?.status==='succeeded'?'<article class="goal-agent-message"><span class="eyebrow">SOURCING BRIEF AGENT</span><p>Your working brief is prepared. Review the proposed requirements below; undecided details stay open.</p></article>':''}
    ${preparationUnavailable?`<section class="goal-preparation-notice ${candidates.length?'goal-preparation-compact':''}" role="status"><strong>${candidates.length?'AI preparation is unavailable. Your manual brief is saved.':'Your request is saved. AI preparation is unavailable.'}</strong>${!candidates.length?'<p>Add requirements directly, or review AI setup to prepare a proposal.</p>':''}<div class="goal-form-actions">${!candidates.length?`<button class="button button-primary" type="button" data-goal-action="add-fact" ${stopped?'disabled':''}>Add a requirement</button>`:''}<button class="text-button" type="button" data-ai-setup data-ai-task="intake">Review AI setup</button></div></section>`:''}
    ${g.pending_preparation?`<section class="goal-decision"><span class="eyebrow">RECOVERY</span><h3>Preparation needs review</h3><p>${g.pending_preparation.owner_exited?'The previous execution owner has exited. A recovery owner can retire the unavailable proposal.':'The previous execution owner has not proven exit. Saved context and usage are retained; no request will replay.'}</p><button class="text-button" type="button" data-goal-action="recover" ${g.pending_preparation.can_recover?'':'disabled'}>Review recovery →</button></section>`:''}
    ${g.input_state!=='ready'?`<section class="goal-decision goal-inputs"><span class="eyebrow">SELECTED INPUTS</span><h3>Finish adding your context</h3><p>Uploaded files stay saved. Retry failed uploads, or explicitly continue without them.</p><form id="goal-inputs-form">${(data.documents||[]).map(d=>`<div class="goal-check"><label><input type="checkbox" name="document" value="${e(d.id)}" checked><span>${e(d.filename)}<small>${e(d.extraction_status)}</small></span></label>${d.extraction_status==='extracted'?'':`<label><input type="checkbox" name="skip" value="${e(d.id)}"> Skip unreadable file</label>`}</div>`).join('')}<label>Add or retry files<input name="files" type="file" multiple></label><label>Files that could not upload<input name="failed_uploads" placeholder="One filename per line" value=""></label><label class="goal-check"><input type="checkbox" name="continue_without_failed">Continue without the listed failed or skipped files</label><button class="button button-primary" type="submit" ${stopped?'disabled':''}>Settle selected inputs</button>${errorLine}</form></section>`:''}
    ${q?`<section class="goal-decision"><span class="eyebrow">NEXT QUESTION</span><h3>${e(q.text)}</h3><p>${e(q.reason)}</p><p class="small-note">Needed for: ${q.blocks.map(a=>e(names[a]||a)).join(' · ')}</p><form id="goal-answer-form" data-question="${e(q.id)}" data-version="${q.version}"><label class="sr-only" for="goal-answer">Your answer</label><textarea id="goal-answer" name="answer" rows="2" required maxlength="2000" placeholder="Your answer…" ${stopped?'disabled':''}></textarea><div class="goal-form-actions"><button class="button button-primary" type="submit" ${stopped?'disabled':''}>Save answer</button>${q.deferrable?`<button class="text-button" type="submit" name="defer" value="1" formnovalidate ${stopped?'disabled':''}>Not decided</button>`:''}</div>${errorLine}</form></section>`:''}
    ${candidates.length&&needsConfirmation?`<section class="goal-decision"><span class="eyebrow">BUYER DECISION · WORKING v${g.draft_version}</span><h3>Confirm the purchasing constraints</h3><p class="small-note">Only the checked constraints below become the confirmed set. Existing confirmed requirements remain unchanged until you confirm.</p><form id="goal-confirm-form">${candidates.map(f=>`<label class="goal-check"><input type="checkbox" name="fact" value="${e(f.id)}" checked ${stopped?'disabled':''}><span><strong>${e(f.label)}</strong><span>${e(shown(f.value))}${f.requirement.unit?' '+e(f.requirement.unit):''}</span></span></label>`).join('')}${current.length?`<p class="small-note">Current confirmed set: ${current.map(r=>`${e(r.label)}: ${e(shown(r.value))}`).join('; ')}</p>`:'<p class="small-note">No confirmed purchasing requirements yet.</p>'}<label>Reason<input name="note" required minlength="3" maxlength="500" value="Reviewed the shown purchasing constraints"></label><button class="button button-primary" type="submit" ${stopped||!canControl?'disabled':''}>Confirm these requirements</button>${errorLine}</form></section>`:''}
    ${g.research_scope&&!g.research_scope.confirmed&&status.status!=='ready'?`<details class="goal-research-next" ${candidates.length&&!preparationUnavailable?'open':''}><summary>Next: explore saved supplier records</summary><section class="goal-decision"><span class="eyebrow">BOUNDED NEXT ACTION</span><h3>Explore your saved records</h3><p class="small-note">Review the query, service area and finite limits. No new public collection or supplier contact.</p><button class="button button-primary" type="button" data-goal-action="scope" ${stopped||paused||!canControl||g.input_state!=='ready'?'disabled':''}>Review research scope →</button></section></details>`:''}
    <section class="goal-conversation" aria-label="Case conversation">${g.statements.map(s=>{const turn=turns.find(t=>t.message===s.body);return `<article class="goal-message"><span class="eyebrow">YOU · SAVED CONTEXT</span><p>${e(s.body)}</p>${!turn?`<button type="button" class="text-button" data-goal-reply="${e(s.id)}" ${stopped||paused||data.ai_assistance?.can_send!==true?'disabled':''}>Ask Brief Agent →</button>`:''}${turn?`<div class="goal-reply"><strong>Sourcing Brief Agent</strong><p>${e(turn.reply||turn.error||'Reply pending. Saved context is retained.')}</p>${turn.is_stale?'<small>Earlier context · review before reuse</small>':''}${turn.model?.proposed_patch?`<button type="button" class="text-button" data-goal-proposal="${e(turn.id)}" ${turn.is_stale||stopped?'disabled':''}>Review proposed brief changes →</button>`:''}</div>`:''}</article>`;}).join('')}</section>
    </div><form id="goal-chat-form" class="goal-composer"><label for="goal-message">Message Sourcing Brief Agent</label><textarea id="goal-message" name="message" rows="2" maxlength="4000" required placeholder="Message Sourcing Brief Agent…" ${stopped?'disabled':''}></textarea><div><span class="small-note">Context is saved first. Replies are suggestions.</span><button type="button" class="text-button" data-ai-setup data-ai-task="agent_conversation">Reply setup</button><button class="button button-primary" type="submit" ${stopped?'disabled':''}>${data.ai_assistance?.can_send===true?'Send message ↑':'Save context ↑'}</button></div>${errorLine}</form>

</section>
    <aside class="goal-side" aria-label="Working brief and case controls"><section><div class="goal-section-heading"><h3>Working brief</h3><span class="goal-meta">v${g.draft_version}</span></div><p class="small-note">${g.confirmed_requirement_version?`Confirmed requirements v${g.confirmed_requirement_version}`:'No confirmed requirements'}</p>${facts.length?`<dl class="goal-facts">${facts.map(f=>`<div><dt><button type="button" class="text-button" data-goal-fact="${e(f.id)}" aria-label="Edit ${e(f.label)}" ${stopped?'disabled':''}>${e(f.label)}</button><small>${e(f.state)}</small></dt><dd>${e(shown(f.value))}</dd><dd>${sourceButton(f)}</dd></div>`).join('')}</dl>`:'<div class="goal-empty"><strong>Build your brief here</strong><p>Requirements and decisions will appear here as you add or review them.</p></div>'}<button type="button" class="text-button" data-goal-action="add-fact" ${stopped?'disabled':''}>＋ Add a fact or constraint</button></section>
    <section class="goal-control-card"><h3>Case controls</h3><dl class="goal-limits"><div><dt>Authority</dt><dd>${e(g.authority_state==='unconfigured'?'Not set':g.authority_state)}</dd></div><div><dt>Operating allowance</dt><dd>AED ${e(data.operating_budget?.remaining_aed||'0')}</dd></div><div><dt>Purchase budget</dt><dd>${e(shown(g.facts.find(f=>f.key==='purchase_budget')?.value??null))}</dd></div></dl><div class="goal-control-actions"><button class="text-button" type="button" data-goal-action="limits" ${stopped||!canControl?'disabled':''}>Edit working limits</button><div class="goal-form-actions"><button type="button" class="text-button" data-goal-action="${paused?'resume':'pause'}" ${stopped||!g.controls?.pause?'disabled':''}>${paused?'Resume':'Pause'} work</button><button type="button" class="text-button" data-goal-action="stop" ${stopped||!canControl?'disabled':''}>Stop case</button></div></div></section>
    <section class="goal-team-card"><details><summary>Your sourcing team</summary><nav class="goal-specialists" aria-label="Specialist tools for this case">${AGENTS.map(a=>`<button class="text-button" type="button" data-goal-view="agent-${e(a.stage)}"><span>${e(a.name)}</span><span aria-hidden="true">↗</span></button>`).join('')}</nav></details></section><section class="goal-history-card"><details><summary>Case history</summary><ol class="goal-history">${(data.activity||[]).slice(0,7).map(a=>`<li>${e(a.event_type.replaceAll('_',' '))}<small>${e(a.created_at)}</small></li>`).join('')}</ol></details></section>    <section class="goal-outputs" aria-label="Saved sourcing results"><h3>Work in this case</h3><div class="goal-result-links"><button type="button" data-goal-view="suppliers">${data.suppliers?.length||0} suppliers</button><button type="button" data-goal-view="decision">${data.quotations?.length||0} offers</button><button type="button" data-goal-view="evidence">${data.evidence?.length||0} evidence records</button></div>${g.readiness?.length?`<ul class="goal-work-list">${g.readiness.filter(a=>a.eligible&&!['edit_brief','parse_attachment','summarize_attachment'].includes(a.action)).slice(0,3).map(a=>`<li><span>${e(names[a.action]||a.action)}</span><small>${a.eligible?'Eligible for current-state check':e(a.blockers[0]?.detail||'Needs review')}</small></li>`).join('')}</ul>`:''}<div class="goal-form-actions"><button type="button" class="text-button" data-goal-action="prepare" ${stopped||paused||g.input_state!=='ready'||preparation?.status==='pending'?'disabled':''}>${g.facts.length?'Prepare a revised proposal':'Prepare working brief'} →</button><button type="button" class="text-button" data-ai-setup data-ai-task="intake">AI setup</button></div>${preparation?.status==='fallback'?`<p class="goal-notice">${e(preparation.result.notice)}</p>`:''}</section></aside></div>`;
}

export function bindGoalFirst({api,getCase,openCase,refresh,run,notice,onError,isBusy,isDirty,setBusy,onClean,onCreated,onEditing}) {
  const editor=document.createElement('section');
  editor.className='goal-dialog goal-inline-editor';editor.hidden=true;editor.tabIndex=-1;editor.setAttribute('role','region');editor.setAttribute('aria-label','Sourcing case details');
  let editorReturn=null,editorOwnsDirty=false;
  function showEditor(){
    editorReturn=document.activeElement;
    const main=document.querySelector('[data-goal-workspace] .goal-main');
    if(!main)return;
    main.querySelector('.goal-intro').after(editor);editor.hidden=false;
    editorOwnsDirty=Boolean(editor.querySelector('form'));
    for(const form of main.querySelectorAll('form'))if(!editor.contains(form))form.inert=editorOwnsDirty;
    onEditing?.(editorOwnsDirty);
    editor.scrollIntoView({block:'nearest'});editor.focus({preventScroll:true});
  }
  function closeEditor(){
    if(editor.hidden)return;
    editor.hidden=true;
    for(const form of editor.closest('.goal-main')?.querySelectorAll('form')||[])form.inert=false;
    if(editorOwnsDirty)onClean?.();editorOwnsDirty=false;
    if(editorReturn?.isConnected)editorReturn.focus({preventScroll:true});
  }

  let startKey=key(),savedId=null,entrySignature=null,uploadResults=[],activeFact=null,editorBasis=null;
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
    target.dataset.unsaved='true';target.dispatchEvent(new Event('input',{bubbles:true}));
    const area=target.querySelector('.form-error');area.hidden=false;area.textContent='Latest state loaded. Your wording is kept; review the updated question or constraint set before submitting again.';
  }
  async function prepare(){const data=current(),g=data.goal_first;await api.prepareGoal(data.id,{...payload(g),expected_input_version:g.input_version});await refresh();}
  async function upload(files,id){
    if(files.length>8)throw new Error('Choose at most 8 files.');
    const results=[];
    for(const [i,file] of [...files].entries()){
      if(file.size>25*1024*1024){results.push({file,error:'File exceeds 25 MB'});continue;}
      const identity=JSON.stringify([id,file.name,file.size,file.lastModified]);if(!fileKeys.has(identity))fileKeys.set(identity,key());
      try{const doc=await api.uploadDocument(id,file,{request_key:fileKeys.get(identity)});results.push({file,doc});}
      catch(error){results.push({file,error:error.message});}
    }
    return results;
  }
  async function start(goal,files=[],stage=null){
    if(files.length>8||[...files].some(file=>file.size>25*1024*1024))throw new Error('Choose up to 8 documents, no larger than 25 MB each.');
    const signature=JSON.stringify([goal,[...files].map(f=>[f.name,f.size,f.lastModified])]);
    if(entrySignature!==signature){if(savedId)throw new Error('The previous case is saved. Open it to finish its inputs before starting another.');startKey=key();entrySignature=signature;}
    const created=await api.createSourcing({goal,request_key:startKey,has_initial_attachments:files.length>0,initial_attachment_count:files.length});
    savedId=created.id;
    await openCase(created.id,stage?`agent-${stage}`:'agent-brief',false);
    onCreated?.(created.id);
    savedId=null;entrySignature=null;startKey=key();
    if(files.length){
      uploadResults=await upload(files,created.id);await refresh();
      if(uploadResults.some(r=>r.error||r.doc?.extraction_status!=='extracted')){
        const form=document.getElementById('goal-inputs-form');
        if(form){form.elements.failed_uploads.value=uploadResults.filter(r=>r.error).map(r=>r.file.name).join('\n');const summary=document.createElement('p');summary.className='form-error';summary.setAttribute('role','alert');summary.textContent=uploadResults.filter(r=>r.error).map(r=>`${r.file.name}: ${r.error}`).join(' · ');form.prepend(summary);}
        notice('Case saved. Review failed inputs before preparing.');return;
      }
      const g=current().goal_first;
      await api.finalizeGoalInputs(created.id,{...payload(g),expected_input_version:g.input_version,document_ids:uploadResults.map(r=>r.doc.id)});
      await refresh();
    }
    await prepare();
    savedId=null;entrySignature=null;startKey=key();uploadResults=[];

  }
  function editFact(fact=null){
    activeFact=fact;editorBasis=structuredClone(current());
    editor.innerHTML=`<form id="goal-fact-form"><header><h2>${fact?'Edit brief detail':'Add to your brief'}</h2><button class="icon-button" type="button" data-goal-editor-close aria-label="Cancel brief edit">×</button></header><input type="hidden" name="key" value="${e(fact?.key||'fact_'+key().replaceAll('-','').slice(0,16))}"><label>Requirement or fact<input name="label" required maxlength="160" value="${e(fact?.label||'')}" placeholder="For example, guest count or dietary options"></label><label>Detail<input name="value" maxlength="2000" value="${e(fact?.value===null?'':shown(fact?.value??''))}" placeholder="What does the supplier need to provide?"></label><label class="goal-check"><input type="checkbox" name="mandatory" ${fact?.requirement?.mandatory!==false?'checked':''}>Must-have supplier requirement</label><label class="goal-check"><input type="checkbox" name="unknown" ${fact?.state==='unknown'?'checked':''}>Not decided yet</label><details class="goal-fact-options"><summary>More options</summary><label>Use this as<select name="role">${[['supplier_requirement','Supplier requirement'],['buyer_fact','Buyer context'],['buyer_unknown','Unknown buyer context'],['research_instruction','Research instruction']].map(([v,l])=>`<option value="${v}" ${fact?.role===v?'selected':''}>${l}</option>`).join('')}</select></label><div class="goal-form-grid"><label>Value type<select name="value_type"><option value="text">Text</option><option value="number" ${typeof fact?.value==='number'?'selected':''}>Number</option><option value="boolean" ${typeof fact?.value==='boolean'?'selected':''}>True / false</option></select></label><label>Matching rule<select name="operator">${['equals','contains','lte','gte','true'].map(v=>`<option value="${v}" ${fact?.requirement?.operator===v?'selected':''}>${{equals:'Equals',contains:'Contains',lte:'At most',gte:'At least',true:'Required true'}[v]}</option>`).join('')}</select></label></div><label>Answer needed for<select name="blocks">${Object.entries(names).filter(([a])=>!['edit_brief','parse_attachment','summarize_attachment'].includes(a)).map(([v,l])=>`<option value="${v}">${l}</option>`).join('')}</select></label><label>Additional context<textarea name="statement" rows="2" maxlength="4000"></textarea></label></details><p class="small-note">Saved to the working brief. You confirm the purchasing requirements separately.</p><div class="goal-form-actions"><button class="button button-primary" type="submit">Save to brief</button><button class="text-button" type="button" data-goal-editor-close>Cancel edit</button>${fact?'<button class="text-button" type="button" data-goal-remove-fact>Remove detail</button>':''}</div>${errorLine}</form>`;
    showEditor();editor.querySelector('input:not([type=hidden])').focus();
  }
  function clean(form){delete form.dataset.unsaved;onClean?.();}
  editor.addEventListener('click',async event=>{
    event.stopPropagation();
    if(event.target.closest('[data-goal-conflict]')){try{await reviewConflict(event.target.closest('form'));}catch(error){fail(error,editor);}return;}
    if(event.target.closest('[data-goal-editor-close]')){closeEditor();return;}
    if(event.target.closest('[data-goal-remove-fact]')){
      const data=editorBasis||current(),g=data.goal_first,facts=patchFacts(g).filter(f=>f.id!==activeFact.id);
      try{await api.patchGoal(data.id,{...payload(g),facts,questions:patchQuestions(g,facts)});closeEditor();await refresh();}catch(error){fail(error,editor);}
    }
  });
  editor.addEventListener('submit',async event=>{
    event.stopPropagation();
    event.preventDefault();if(isBusy())return;setBusy(true);
    try {
    const form=event.target,data=editorBasis||current(),g=data.goal_first;
    if(form.id==='goal-scope-form'){
      const values=new FormData(form);
      try{await api.confirmGoalResearchScope(data.id,{...payload(g,requestKey(form)),expected_native_requirement_version:data.active_requirement_version,goal:String(values.get('goal')).trim(),location:String(values.get('location')).trim(),source_mode:values.get('source_mode'),max_requests:Number(values.get('max_requests')),minutes:Number(values.get('minutes'))});closeEditor();await refresh();}catch(error){fail(error,form);}return;
    }
    if(form.id==='goal-recovery-form'){
      try{await api.recoverGoalPreparation(data.id,{...payload(g,requestKey(form)),preparation_id:g.pending_preparation.id,reason:String(new FormData(form).get('reason')).trim()});closeEditor();await refresh();}catch(error){fail(error,form);}return;
    }
    if(form.id==='goal-limits-form'){
      try{await api.reviseAuthority(data.id,authorityPayload(form,data));closeEditor();await refresh();}catch(error){fail(error,form);}return;
    }
    if(form.id!=='goal-fact-form')return;
    const values=new FormData(form),unknown=values.has('unknown'),type=values.get('value_type'),raw=String(values.get('value')).trim();
    let value=unknown?null:type==='number'?Number(raw):type==='boolean'?(raw==='true'?true:raw==='false'?false:undefined):raw;
    if(!unknown&&(raw===''||value===undefined||(typeof value==='number'&&!Number.isFinite(value)))){fail(new Error('Enter a valid value or choose Not decided.'),form);return;}
    const label=String(values.get('label')).trim(),factKey=String(values.get('key')).trim(),selectedRole=String(values.get('role')),role=selectedRole==='buyer_unknown'&&!unknown?'buyer_fact':selectedRole;
    const message=`${label}: ${unknown?'Not decided':raw}${values.get('statement')?'\n'+values.get('statement'):''}`;
    try{
      const receipt=await api.goalStatement(data.id,{...payload(g,requestKey(form)+':statement'),message});
      const fact={id:activeFact?.id||null,key:factKey,label,role,value,state:unknown?'unknown':'proposed',origin:'buyer_statement',sources:[{kind:'statement',id:receipt.statement_id,passage:unknown?`${label}: Not decided`:raw,page:null}],requirement:role==='supplier_requirement'&&!unknown?{key:factKey,label,value,mandatory:values.has('mandatory'),operator:values.get('operator'),value_type:type}:null};
      const facts=patchFacts(g).filter(f=>f.key!==factKey);facts.push(fact);
      const questions=patchQuestions(g,facts).filter(q=>q.fact_key!==factKey);
      if(unknown)questions.push({fact_key:factKey,text:`What is ${label.toLowerCase()}?`,reason:`Needed to ${String(names[values.get('blocks')]).toLowerCase()}.`,blocks:[values.get('blocks')],deferrable:['check_affordability','check_availability'].includes(values.get('blocks'))});
      await api.patchGoal(data.id,{request_key:requestKey(form)+':patch',expected_draft_version:receipt.draft_version,facts,questions});
      closeEditor();await refresh();
    }catch(error){fail(error,form);}
    }finally{setBusy(false);}
  });
  async function submit(event){
    const form=event.target;if(!form.id.startsWith('goal-'))return false;event.preventDefault();
    const data=current(),g=data.goal_first,values=new FormData(form),rk=requestKey(form),base=payload(g,rk);
    await run(event.submitter,form,async()=>{
      if(form.id==='goal-answer-form'){
        const defer=event.submitter?.name==='defer',answer=defer?'Not decided':String(values.get('answer')).trim();
        const value=/^-?\d+(?:\.\d+)?$/.test(answer)?Number(answer):answer;
        await api.answerGoal(data.id,form.dataset.question,{...base,expected_question_version:Number(form.dataset.version),answer,...(defer?{defer:true}:{value})});
      }else if(form.id==='goal-confirm-form'){
        const proposal={...base,request_key:rk+':decision',expected_confirmed_requirement_version:g.confirmed_requirement_version,expected_native_requirement_version:data.active_requirement_version,selected_fact_ids:values.getAll('fact')};
        if(!proposal.selected_fact_ids.length)throw new Error('Select the constraints you want to confirm.');
        const decision=await api.proposeGoalConfirmation(data.id,proposal);
        await api.confirmGoal(data.id,{...proposal,request_key:rk+':confirm',decision_id:decision.decision_id,expected_decision_version:decision.decision_version,correction_note:String(values.get('note')).trim()});

      }else if(form.id==='goal-chat-form'){
        const message=String(values.get('message')).trim();
        await api.goalStatement(data.id,{...base,request_key:rk+':context',message});
        const fresh=await api.getCase(data.id);
        if(fresh.ai_assistance?.can_send===true&&fresh.goal_first.control_state==='active'&&fresh.goal_first.input_state==='ready')await api.converse(data.id,'brief',{request_key:rk+':reply',message});
        else notice('Context saved. Review AI setup when you want a reply.');
      }else if(form.id==='goal-inputs-form'){
        const files=[...form.elements.files.files];
        const results=files.length?await upload(files,data.id):[];
        if(results.some(r=>r.error)){throw new Error('Some uploads failed. Their filenames must be explicitly recorded before continuing.');}
        const fresh=await api.getCase(data.id),fg=fresh.goal_first;
        await api.finalizeGoalInputs(data.id,{request_key:rk,expected_draft_version:fg.draft_version,expected_input_version:fg.input_version,document_ids:[...new Set([...values.getAll('document'),...results.map(r=>r.doc.id)])],skipped_document_ids:values.getAll('skip'),failed_uploads:String(values.get('failed_uploads')||'').split('\n').map(x=>x.trim()).filter(x=>x&&!results.some(r=>r.doc&&r.file.name===x)),continue_without_failed:values.has('continue_without_failed')});
      }
      clean(form);await refresh();
    });return true;
  }
  async function click(event){
    if(event.target.closest('[data-goal-conflict]')){await reviewConflict(event.target.closest('form'));return true;}
    const button=event.target.closest('[data-goal-action],[data-goal-view],[data-goal-fact],[data-goal-source],[data-goal-proposal],[data-goal-reply]');if(!button)return false;
    const data=current(),g=data.goal_first;
    if(isDirty?.()&&(button.dataset.goalFact||button.dataset.goalSource||button.dataset.goalProposal||['add-fact','limits','scope','recover'].includes(button.dataset.goalAction))){notice('Save your current wording before editing another part of this case.');return true;}
    if(button.dataset.goalReply){const statement=g.statements.find(s=>s.id===button.dataset.goalReply);await run(button,null,async()=>{await api.converse(data.id,'brief',{message:statement.body,request_key:'context-reply:'+statement.id});await refresh();});return true;}
    if(button.dataset.goalView){await openCase(data.id,button.dataset.goalView);return true;}
    if(button.dataset.goalFact){editFact(g.facts.find(f=>f.id===button.dataset.goalFact));return true;}
    if(button.dataset.goalSource){const fact=g.facts.find(f=>f.id===button.dataset.goalSource);editor.innerHTML=`<header><h2>Fact provenance</h2><button class="icon-button" type="button" data-goal-editor-close aria-label="Close source">×</button></header>${fact.sources.map(s=>`<article><span class="eyebrow">${e(s.kind)} · ${e(s.id)}${s.page?' / '+e(s.page):''}</span><blockquote>${e(s.passage)}</blockquote></article>`).join('')}`;showEditor();return true;}
    if(button.dataset.goalProposal){const turn=data.agent_conversations.find(t=>t.id===button.dataset.goalProposal);editor.innerHTML=`<header><h2>Proposed brief changes</h2><button class="icon-button" type="button" data-goal-editor-close aria-label="Close proposal">×</button></header><p>Review these proposed facts before applying. Confirmed requirements stay unchanged.</p><ul>${turn.model.proposed_patch.facts.map(f=>`<li>${e(f.label)}: ${e(shown(f.value))}</li>`).join('')}</ul><button type="button" class="button button-primary" id="goal-apply-proposal">Apply to working brief</button>${errorLine}`;showEditor();editor.querySelector('#goal-apply-proposal').onclick=async()=>{try{await api.patchGoal(data.id,{...turn.model.proposed_patch,request_key:'proposal:'+turn.id,expected_draft_version:turn.model.proposed_draft_version});closeEditor();await refresh();}catch(error){fail(error,editor);}};return true;}
    if(button.dataset.goalAction==='add-fact'){editFact();return true;}
    if(button.dataset.goalAction==='scope'){
      editorBasis=structuredClone(data);activeFact=null;
      editor.innerHTML=`<form id="goal-scope-form"><header><h2>Confirm research scope</h2><button type="button" class="icon-button" data-goal-editor-close aria-label="Close research scope">×</button></header><p>Review this exact saved-record check. Supplier requirements stay separate; date and purchase budget can remain unknown.</p><label>Research goal<textarea name="goal" required minlength="10" maxlength="4000" rows="3">${e(g.original_goal.length<=4000?g.original_goal:'')}</textarea></label><label>Research area<input name="location" required minlength="2" maxlength="160" value="${e(g.facts.find(f=>['location','jurisdiction','research_area'].includes(f.key)&&typeof f.value==='string')?.value||'')}" placeholder="City or delivery area"></label><label>Sources<select name="source_mode"><option value="case">This case only</option><option value="saved">Permitted saved records and local index</option></select></label><div class="goal-form-grid"><label>Requests · maximum<input type="number" name="max_requests" min="4" max="40" value="12" required></label><label>Minutes · maximum<input type="number" name="minutes" min="1" max="15" value="5" required></label></div><p class="small-note">No new public collection or supplier contact. These bounds add no operating money; native source, model and spending controls still apply.</p><button class="button button-primary" type="submit">Confirm scope & check records</button>${errorLine}</form>`;showEditor();return true;
    }
    if(button.dataset.goalAction==='recover'){
      editorBasis=structuredClone(data);activeFact=null;
      editor.innerHTML=`<form id="goal-recovery-form"><header><h2>Review interrupted preparation</h2><button class="icon-button" type="button" data-goal-editor-close aria-label="Close recovery">×</button></header><p>The prior execution owner has exited. This retires the unavailable proposal. Original usage and uncertain charges remain recorded; no model request is replayed.</p><label>Recovery reason<textarea name="reason" minlength="10" maxlength="500" required rows="3"></textarea></label><button class="button button-primary" type="submit">Retire interrupted preparation</button>${errorLine}</form>`;showEditor();return true;
    }
    if(button.dataset.goalAction==='limits'){
      editorBasis=structuredClone(data);activeFact=null;
      editor.innerHTML=`<form id="goal-limits-form"><header><h2>Working limits</h2><button type="button" class="icon-button" data-goal-editor-close aria-label="Close limits">×</button></header><p>Review the exact permitted work and finite operating allowance. Purchase budget is separate.</p><label class="goal-check"><input name="allowed_action" type="checkbox" value="draft_rfq" ${(data.mandate.allowed_actions||[]).includes('draft_rfq')?'checked':''}>Prepare quotation drafts</label><label class="goal-check"><input name="allowed_action" type="checkbox" value="compare_offers" ${(data.mandate.allowed_actions||[]).includes('compare_offers')?'checked':''}>Compare offers</label><label>Operating allowance · AED<input name="operating_budget" type="number" min="0" step="any" required value="${e(data.mandate.operating_budget||'0')}"></label><label>Qualified suppliers · target<input name="minimum_qualified_suppliers" type="number" min="1" max="20" required value="${data.completion.minimum_qualified_suppliers??''}"></label><label>Comparable offers · target<input name="minimum_comparable_quotes" type="number" min="1" max="20" required value="${data.completion.minimum_comparable_quotes??''}"></label><input type="hidden" name="max_follow_ups" value="0"><input type="hidden" name="max_negotiation_rounds" value="0"><label>Reason<input name="reason" required minlength="3" maxlength="500"></label><button class="button button-primary" type="submit">Save reviewed limits</button>${errorLine}</form>`;showEditor();return true;
    }
    await run(button,null,async()=>{
      if(button.dataset.goalAction==='prepare')await prepare();
      else if(['pause','resume'].includes(button.dataset.goalAction))await api.controlGoal(data.id,{...payload(g),action:button.dataset.goalAction,reason:'Buyer requested '+button.dataset.goalAction});
      else if(button.dataset.goalAction==='stop')await api.stop(data.id,'Buyer stopped this sourcing case');
      await refresh();
    });return true;
  }
  return {start,submit,click,closeEditor,clear(){closeEditor();editor.innerHTML='';startKey=key();savedId=null;entrySignature=null;uploadResults=[];activeFact=null;editorBasis=null;fileKeys.clear();}};
}
