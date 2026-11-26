import {roleLabel,ROLE_ROSTER} from '../agents/roles.js';
import {delegationSummary} from './delegation.js';
import {capabilityOf} from '../agents/roles.js';
import {escapeHtml as e} from '../comparisons/table.js';
import {replyMetadata,renderConversationSources} from '../agents/workspace.js';
import {formatReply,renderMessage,renderChatInput,chatAction,renderConversationHeading,renderSpecialistChatFrame,renderSpecialistChatDetails,renderCaseLimitsLink,renderSpecialistCaseNavigation} from '../agents/conversation.js';

const shown = value => value === null ? 'Not decided' : typeof value === 'boolean' ? (value ? 'Yes' : 'No') : typeof value === 'object' ? JSON.stringify(value) : String(value);
const errorLine = '<p class="form-error" role="alert" hidden></p>';
const actions = {check_availability:'check availability',check_affordability:'check affordability',lookup_records:'check saved records',explore_records:'explore saved records',qualify_supplier:'check supplier fit',compare_offers:'compare offers'};

export const chatText = formatReply;

export function briefReplyContextReady(data) {
  const g=data.goal_first;
  return data.status!=='stopped'&&g?.permissions?.can_operate!==false&&g?.control_state==='active'&&g.input_state==='ready'
    &&!g.pending_preparation&&!['pending','running'].includes(g.preparations?.[0]?.status);
}

function source(fact) {
  return `<button type="button" class="text-button goal-source" data-goal-source="${e(fact.id)}" aria-label="Source for ${e(fact.label)}">Source</button>`;
}

export function renderBriefAiStep(data,task,statement=null,formId='goal-ai-form') {
  const status=task==='intake'?data.brief_assistance:data.ai_assistance;
  const review=status?.permission_review, prepare=task==='intake';
  const label=prepare?(['stale','fallback'].includes(data.goal_first.preparations?.[0]?.status)?'Prepare another proposal':'Prepare my brief'):'Send';
  const target=prepare?'data-goal-action="prepare"':`data-goal-reply="${e(statement.id)}"`;
  if(status?.can_send) return prepare?`<div class="brief-chat-next"><button type="button" class="button button-primary" ${target}>${label}</button></div>`:`<div class="brief-message-resume"><span>Not sent to the specialist</span><button type="button" class="text-button" aria-label="Send this saved message to the Sourcing Lead" ${target}>Send</button></div>`;
  const blockers=status?.blockers||[];
  const onlyPermission=blockers.length>0&&blockers.every(b=>b.code==='provider_permission');
  if(onlyPermission&&review?.can_approve) {
    return `<section class="brief-ai-review chat-approval-card" aria-label="Review AI use"><h3>${prepare?'Prepare this brief with AI?':'Use AI for this reply?'}</h3><p class="brief-consent-context">${e(review.provider)} · ${e(review.model)} · This snapshot · 1 hour</p>
      <form id="${e(formId)}" data-task="${e(task)}" data-source-digest="${e(review.source_digest)}" data-provider-binding="${e(review.provider_binding)}" ${statement?`data-statement="${e(statement.id)}"`:''}>
        <section class="brief-review-data"><h4>Review the data and approval note</h4><p>${prepare?'Your original request, saved context, working facts and selected document passages.':'Your request, current brief, saved conversation and permitted case records.'} This case contains ${data.documents?.length||0} documents, ${data.suppliers?.length||0} suppliers, ${data.quotations?.length||0} offers and ${data.evidence?.length||0} evidence records. Changed data needs a fresh review.</p><label>Approval note<textarea name="reason" minlength="30" maxlength="2000" rows="3" required>${e(`Current case request, brief and saved context for ${prepare?'working brief preparation':'one advisory reply'} through ${review.provider}; exact current snapshot only for one hour. No supplier contact, purchase or new collection is authorized.`)}</textarea></label></section>
        <label class="goal-check brief-ai-consent"><input type="checkbox" name="terms" required><span>I have authority to share this data and have reviewed this service’s terms for this use.</span></label>
        <div class="brief-inline-choices"><button type="submit" class="button button-primary">${prepare?'Allow and prepare brief':'Allow and reply'}</button>${prepare?'<button type="button" class="text-button" data-goal-action="add-fact">Shape it myself</button>':''}</div><small class="brief-inline-help">Only this ${prepare?'preparation':'reply'}. No supplier contact or purchase.</small>${errorLine}
      </form></section>`;
  }
  const canReviewLimits = data.goal_first?.permissions?.can_operate !== false && blockers.some(blocker => blocker.code === 'case_budget');
  return `<section class="brief-ai-review brief-ai-blocked" role="status">${prepare?'<p>Brief preparation has not started.</p>':''}${blockers.length?blockers.map(b=>`<p><strong>${e(b.title)}</strong> ${e(b.detail)}</p>`).join(''):'<p>AI setup could not be checked. Your wording is retained.</p>'}${onlyPermission&&!review?.can_approve?'<p>A Data Owner with access to this case must review this use.</p>':''}<div class="brief-inline-choices">${canReviewLimits?'<button type="button" class="text-button" data-goal-action="limits">Review working limits</button>':''}${prepare?'<button type="button" class="text-button" data-goal-action="add-fact">Shape it myself</button>':''}<button type="button" class="text-button" data-goal-action="refresh-ai">Check again</button></div></section>`;
}

function reviewedOutcome(outcome,onWork,caseId) {
  if(['failed','stale','fallback'].includes(outcome?.status))onWork('Saved result needs attention',caseId,true);
  return outcome;
}
function replyBody(data,turn) {
  if(!turn.error)return (turn.reply?`<div data-reply-prose>${chatText(turn.reply)}</div>`:chatText('Reply pending. Your message is saved.'))+(!['pending','failed'].includes(turn.status)?renderConversationSources(data,turn.source_ids||[]):'');
  const invalid=/invalid JSON|invalid reply/i.test(turn.error);
  return `<p>${invalid?'The AI reply could not be read safely.':'This reply did not complete.'} Your message and confirmed requirements are saved.</p><section class="brief-review-data"><h4>What happened?</h4><p>${e(turn.error)}</p><p>No answer was applied and no retry starts automatically. Any unknown usage remains recorded.</p></section>`;
}
function preparationMetadata(preparation) {
  if(preparation.batches?.length){
    const accepted=preparation.batches.filter(b=>b.status==='accepted').length;
    return `<span>${accepted}/${preparation.batches.length} text packets processed${preparation.result?.reused_packet_ids?.length?` · ${preparation.result.reused_packet_ids.length} revalidated from saved work`:""} · original-file review required</span>${(preparation.model_attempts||[]).map(model=>replyMetadata({model,created_at:model.created_at||preparation.created_at},{missingUsage:'Packet usage not reported'})).join('')}`;
  }
  return replyMetadata(preparation,{missingUsage:'Usage unavailable · no exact model attempt linked'});
}

export async function completeBriefAiStep(api,data,reviewed,isCurrent=()=>true,onWork=()=>{},onPrepare=()=>{}) {
  const {task,sourceDigest,providerBinding,statementId,reason,terms,requestKey,continueFrom}=reviewed;
  if(!['intake','agent_conversation'].includes(task)||terms!==true||!isCurrent()
    ||!/^[a-f0-9]{64}$/.test(sourceDigest||'')||!/^[a-f0-9]{64}$/.test(providerBinding||'')
    ||typeof reason!=='string'||reason.trim().length<30||typeof requestKey!=='string'||!requestKey)throw new Error('Review this case and use before allowing AI.');
  const statement=task==='agent_conversation'?data.goal_first.statements.find(s=>s.id===statementId):null;
  if(task==='agent_conversation'&&!statement)throw new Error('The saved message changed. Review the current conversation.');
  onWork('Saving your reviewed AI approval',data.id);
  await api.approveProviderData(data.id,{tasks:[task],hours:1,reason:reason.trim(),terms_confirmed:true,
    expected_source_digest:sourceDigest,expected_provider_binding:providerBinding});
  onWork('Approval saved · checking current case',data.id);
  const fresh=await api.getCase(data.id),status=task==='intake'?fresh.brief_assistance:fresh.ai_assistance;
  if(!isCurrent()||fresh.id!==data.id||status?.permission_review?.source_digest!==sourceDigest||status?.permission_review?.provider_binding!==providerBinding||status?.permission_review?.task!==task) {
    throw new Error('Case data or receiving service changed. Review the current snapshot before continuing.');
  }
  if(!status.can_send||fresh.goal_first?.control_state!=='active'||fresh.goal_first?.input_state!=='ready') {
    throw new Error(status?.blockers?.[0]?.detail||'This action is currently blocked. Your saved wording is retained.');
  }
  if(task==='intake'){onPrepare();onWork('Preparing your working brief',data.id);return reviewedOutcome(await api.prepareGoal(data.id,{request_key:requestKey+':prepare',
    expected_draft_version:fresh.goal_first.draft_version,expected_input_version:fresh.goal_first.input_version,
    ...(continueFrom?{continue_from:continueFrom}:{})}),onWork,data.id);}
  if(!briefReplyContextReady(fresh))throw new Error('Finish or review the current preparation before requesting a reply. Your saved message is retained.');
  if(!fresh.goal_first.statements.some(s=>s.id===statement.id&&s.body===statement.body))throw new Error('The saved message changed. Review the current conversation.');
  onWork('Preparing your reply',data.id);
  return reviewedOutcome(await api.converse(data.id,'brief',{request_key:'context-reply:'+statement.id,message:statement.body}),onWork,data.id);
}

const ruleFields={label:'Name',value:'Value',mandatory:'Must-have',operator:'Matching rule',unit:'Unit',currency:'Currency',weight:'Preference weight',value_type:'Value format',tolerance:'Tolerance',source_evidence_id:'Evidence reference',source_note:'Source note',valid_until:'Valid until'};
const ruleDefaults={operator:'equals'};
const stable=value=>JSON.stringify(value,(_,v)=>v&&typeof v==='object'&&!Array.isArray(v)?Object.fromEntries(Object.keys(v).sort().map(k=>[k,v[k]])):v);
const ruleValue=(rule,field)=>rule[field]??ruleDefaults[field]??null;
const ruleShown=(rule,field)=>ruleValue(rule,field)===null?({value_type:'Automatic',unit:'None',valid_until:'Not set',weight:'Not set',tolerance:'Not set',source_note:'Not recorded',source_evidence_id:'Not recorded'}[field]||'Not set'):field==='value_type'?({text:'Text',number:'Number',boolean:'True / false',money:'Money'}[rule.value_type]||shown(rule.value_type)):field==='mandatory'?(rule.mandatory?'Required':'Preference'):field==='operator'?({equals:'Exactly',contains:'Includes',gte:'At least',lte:'At most',true:'Must be true'}[ruleValue(rule,field)]||shown(ruleValue(rule,field))):shown(ruleValue(rule,field));
const ruleDetail=rule=>`${ruleShown(rule,'operator')} ${rule.value_type==='money'?(rule.currency||'currency unknown')+' ':''}${shown(rule.value)}${rule.unit?(rule.value_type==='money'?' / ':' ')+rule.unit:''} · ${ruleShown(rule,'mandatory')}${Object.entries(ruleFields).filter(([field])=>!['label','value','mandatory','operator','unit','currency'].includes(field)&&ruleValue(rule,field)!==null).map(([field,label])=>` · ${label}: ${ruleShown(rule,field)}`).join('')}`;
function factValue(fact,state='') {
  const rule=fact.role==='supplier_requirement'?fact.requirement:null;
  const prefix=['gte','lte','contains'].includes(rule?.operator)?ruleShown(rule,'operator')+' ':'';
  const metadata=[rule?.mandatory===false?'Preference':'',state].filter(Boolean);
  return `${e(prefix)}${fact.value_type==='money'?e(fact.currency||'currency unknown')+' ':''}${e(shown(fact.value))}${(fact.unit||fact.requirement?.unit)?(fact.value_type==='money'?' / ':' ')+e(fact.unit||fact.requirement.unit):''}${metadata.length?` <small class="brief-inline-help">${e(metadata.join(' · '))}</small>`:''}`;
}

export function requirementChanges(current,candidates,selectedIds=candidates.map(f=>f.id)) {
  const selected=new Set(selectedIds),next=candidates.filter(f=>selected.has(f.id)).map(f=>({key:f.key,...f.requirement}));
  const before=new Map(current.map(r=>[r.key,r])),after=new Map(next.map(r=>[r.key,r]));
  return {
    added:next.filter(r=>!before.has(r.key)),removed:current.filter(r=>!after.has(r.key)),
    changed:next.filter(r=>before.has(r.key)).map(r=>({before:before.get(r.key),after:r,fields:Object.keys(ruleFields).filter(field=>stable(ruleValue(before.get(r.key),field))!==stable(ruleValue(r,field)))})).filter(r=>r.fields.length),
    unchanged:next.filter(r=>before.has(r.key)&&Object.keys(ruleFields).every(field=>stable(ruleValue(before.get(r.key),field))===stable(ruleValue(r,field)))).length,
  };
}

export function renderRequirementChanges(current,candidates,selectedIds) {
  const changes=requirementChanges(current,candidates,selectedIds);
  return `<div class="brief-requirement-diff"><h4>Changes you’re confirming</h4><p class="brief-change-counts">${['added','changed','removed'].map(kind=>`<span>${changes[kind].length} ${kind}</span>`).join('')}</p>${['added','changed','removed'].filter(kind=>changes[kind].length).map(kind=>`<section data-requirement-change="${kind}"><h5>${{added:'Added',changed:'Changed',removed:'Removed'}[kind]} <span>${changes[kind].length}</span></h5>${changes[kind].map(rule=>kind==='changed'?`<div class="brief-rule-change"><strong>${e(rule.after.label)}</strong><dl>${rule.fields.map(field=>`<div><dt>${e(ruleFields[field])}</dt><dd><span>Before</span> ${e(ruleShown(rule.before,field))}</dd><dd><span>After</span> ${e(ruleShown(rule.after,field))}</dd></div>`).join('')}</dl></div>`:`<div class="brief-rule-change"><strong>${e(rule.label)}</strong><p>${e(ruleDetail(rule))}</p></div>`).join('')}</section>`).join('')}${changes.unchanged?`<p class="brief-unchanged">${changes.unchanged} unchanged requirement${changes.unchanged===1?'':'s'}</p>`:''}</div>`;
}

export function updateRequirementReview(form,data) {
  if(!confirmationIsCurrent(form,data)) {
    const error=form.querySelector('.form-error');error.hidden=false;error.textContent='The brief changed. Review the latest saved version before confirming.';
    form.querySelector('[data-stale-review]').hidden=false;
    form.querySelector('button[type="submit"]').disabled=true;return;
  }
  const candidates=data.goal_first.facts.filter(f=>f.role==='supplier_requirement'&&f.requirement&&f.state!=='unknown');
  const selected=[...form.querySelectorAll('input[name="fact"]:checked')].map(input=>input.value);
  form.querySelector('[data-confirmation-diff]').innerHTML=renderRequirementChanges(data.requirements.requirements,candidates,selected);
  const count=form.querySelector('[data-confirmation-selection]');
  if(count)count.textContent=`${selected.length} of ${candidates.length} requirements selected`;
  const button=form.querySelector('button[type="submit"]');
  button.disabled=!selected.length||data.status==='stopped'||data.goal_first.control_state==='paused'||data.goal_first.permissions?.can_control===false;
  form.querySelector('[data-confirmation-empty]').hidden=selected.length>0;
}

export const confirmationIsCurrent=(form,data)=>form.dataset.draftVersion===String(data.goal_first.draft_version)&&form.dataset.nativeVersion===String(data.active_requirement_version)&&form.dataset.confirmedVersion===String(data.goal_first.confirmed_requirement_version??'');

// Match the existing single-investigation condition envelope as a UI cutoff only.
// This does not change the separate native Research limit or confirmation contract.
const LARGE_REQUIREMENT_REVIEW_LIMIT=40;
export function initialRequirementSelection(current,candidates) {
  if(candidates.length<=LARGE_REQUIREMENT_REVIEW_LIMIT)return candidates.map(f=>f.id);
  const saved=new Map(current.map(rule=>[rule.key,rule]));
  return candidates.filter(f=>f.state==='confirmed'&&saved.has(f.key)&&Object.keys(ruleFields).every(field=>
    stable(ruleValue(saved.get(f.key),field))===stable(ruleValue(f.requirement,field)))).map(f=>f.id);
}

function confirmation(g,current,candidates,disabled,nativeVersion) {
  const needed=candidates.some(f=>f.state!=='confirmed')||candidates.length!==current.length;
  if(!candidates.length||!needed)return '';
  const mixed=candidates.some(f=>f.state==='confirmed')&&candidates.some(f=>f.state!=='confirmed');
  const label=mixed?'Requirements to review':candidates[0].state==='confirmed'?'Confirmed requirements':'Proposed requirements';
  const large=candidates.length>LARGE_REQUIREMENT_REVIEW_LIMIT,selectedIds=initialRequirementSelection(current,candidates),selected=new Set(selectedIds);
  const choices=`<div class="brief-requirement-choices" role="group" aria-label="${label}"><h4>${label}</h4>${candidates.map(f=>`<label class="goal-check"><input type="checkbox" name="fact" value="${e(f.id)}" ${selected.has(f.id)?'checked ':''}${disabled?'disabled':''}><span><strong>${e(f.label)}</strong><span>${factValue(f,mixed?(f.state==='confirmed'?'Confirmed':'Proposed'):'')}</span></span></label>`).join('')}</div>`;
  return `<section class="goal-decision chat-approval-card brief-confirmation${large?' brief-confirmation-large':''}"><span class="eyebrow">YOUR REVIEW · WORKING v${g.draft_version}${g.confirmed_requirement_version?' · CONFIRMED v'+g.confirmed_requirement_version:''}</span><h3>Does this capture what the supplier must provide?</h3><p>Only the checked requirements become the confirmed set.</p>${large?'<p class="small-note">This large review keeps new and changed requirements unselected. Unchanged confirmed requirements stay selected. Review every clause before selecting it.</p>':''}<form id="goal-confirm-form" data-draft-version="${g.draft_version}" data-native-version="${nativeVersion}" data-confirmed-version="${g.confirmed_requirement_version??''}">${large?`<p data-confirmation-selection role="status">${selectedIds.length} of ${candidates.length} requirements selected</p>`:''}${choices}<div data-confirmation-diff aria-live="polite">${renderRequirementChanges(current,candidates,selectedIds)}</div><p data-confirmation-empty class="small-note" ${selectedIds.length?'hidden':''}>Select at least one requirement to confirm.</p><button type="button" class="text-button" data-goal-conflict data-stale-review hidden>Review latest saved state</button><section class="brief-review-data"><h4>Add a review note</h4><label>Reason<input name="note" required minlength="3" maxlength="500" value="Reviewed the shown purchasing constraints"></label></section><button class="button button-primary" type="submit" ${disabled||!selectedIds.length?'disabled':''}>Confirm these requirements</button>${errorLine}</form></section>`;
}

function documentReviewNotice(g) {
  if(g.document_coverage && !g.document_coverage.required)
    return 'No selected document text requires review. Documents excluded from the selected inputs remain outside this review.';
  return g.document_coverage?.required&&g.document_coverage.complete
    ? 'The selected extracted text has a current buyer review. The original files may contain visual information not extracted.'
    : 'Document coverage has not been verified. Review the original documents for missing requirements.';
}

function briefSummary(g,facts,review='',hasDocuments=false,coverageAvailable=false) {
  const known=facts.filter(f=>f.state!=='unknown'&&f.role!=='research_instruction');
  const unknown=facts.filter(f=>f.state==='unknown');
  const groups=[
    ...(review?[]:[
      ['Confirmed requirements',known.filter(f=>f.role==='supplier_requirement'&&f.state==='confirmed')],
      ['Proposed requirements',known.filter(f=>f.role==='supplier_requirement'&&f.state!=='confirmed')],
    ]),
    ['Buyer context',known.filter(f=>f.role!=='supplier_requirement')],
  ];
  return `<div class="brief-summary"><h3>${g.confirmed_requirement_version?'Your sourcing brief':'Here’s your working brief'}</h3>${hasDocuments?`<p class="small-note">${e(documentReviewNotice(g))}</p>${coverageAvailable?'<button type="button" class="text-button" data-goal-action="coverage">Review document text →</button>':''}`:''}${review}${groups.filter(([,items])=>items.length).map(([label,items])=>`<section class="brief-summary-group" aria-label="${label}"><h4>${label}</h4><dl class="chat-brief-list">${items.slice(0,label==='Buyer context'?3:5).map(f=>`<div><dt>${e(f.label)}</dt><dd>${factValue(f)}</dd></div>`).join('')}</dl>${items.length>(label==='Buyer context'?3:5)?'<small>See the full brief for the remaining details.</small>':''}</section>`).join('')}<div class="chat-actions">${chatAction('Open full brief','data-goal-action="details"')}</div>${unknown.length?`<p class="brief-undecided"><strong>Still undecided</strong> ${unknown.map(f=>e(f.label)).join(' · ')}. These details stay open.</p>`:''}${g.confirmed_requirement_version?`<p class="brief-confirmed-state">✓ Requirements confirmed · v${g.confirmed_requirement_version}</p>`:''}</div>`;
}

function details(data,facts,stopped,paused,status) {
  const g=data.goal_first,canControl=g.permissions?.can_control!==false;
  return `<header><h2>Brief &amp; case details</h2><button type="button" class="icon-button" data-goal-editor-close aria-label="Close case details">×</button></header><div class="brief-details-body"><section><h3>Brief details &amp; sources</h3>${facts.length?`<dl class="goal-facts">${facts.map(f=>`<div><dt><button type="button" class="text-button" data-goal-fact="${e(f.id)}" aria-label="Edit ${e(f.label)}" ${stopped?'disabled':''}>${e(f.label)}</button><small>${e(f.state)}</small></dt><dd>${e(shown(f.value))}</dd><dd>${source(f)}</dd></div>`).join('')}</dl>`:'<p>Your brief will appear after preparation. You can also add details yourself.</p>'}<button class="text-button" type="button" data-goal-action="add-fact" ${stopped?'disabled':''}>Add a fact or requirement</button><button type="button" class="text-button" data-goal-action="prepare" ${stopped||paused||g.input_state!=='ready'||g.preparations?.[0]?.status==='pending'?'disabled':''}>Prepare a revised proposal</button></section>
      <section><h3>Case controls</h3><p class="small-note"><strong>${e(status.label)}</strong> ${e(status.detail)}</p><dl class="goal-limits"><div><dt>Authority</dt><dd>${e(g.authority_state==='unconfigured'?'Not set':g.authority_state==='research_only'?'Research only':g.authority_state)}</dd></div><div><dt>Operating allowance</dt><dd>AED ${e(data.operating_budget?.remaining_aed||'0')}</dd></div><div><dt>Purchase budget</dt><dd>${e(g.context_fields?.purchase_budget?.status==='conflict'?'Needs review':shown(g.context_fields?.purchase_budget?.value??null))}</dd></div></dl><div class="goal-form-actions"><button class="text-button" type="button" data-goal-action="limits" ${stopped||!canControl?'disabled':''}>Edit working limits</button><button class="text-button" type="button" data-goal-action="${paused?'resume':'pause'}" ${stopped||!g.controls?.pause?'disabled':''}>${paused?'Resume':'Pause'} work</button><button class="text-button" type="button" data-goal-action="stop" ${stopped||!canControl?'disabled':''}>Stop case</button></div></section>
      ${delegationSummary(data)}<section><h3>Continue sourcing</h3><p>Use a specialist independently or delegate a reviewed scope to the Sourcing Lead.</p><button type="button" class="text-button" data-goal-action="delegate">Review case delegation →</button><div class="goal-form-actions"><button type="button" class="text-button" data-goal-action="scope" ${stopped||paused||!canControl||g.input_state!=='ready'?'disabled':''}>Review research scope</button><button type="button" class="text-button" data-goal-view="suppliers">Suppliers (${data.suppliers?.length||0})</button><button type="button" class="text-button" data-goal-view="decision">Offers (${data.quotations?.length||0})</button><button type="button" class="text-button" data-goal-view="evidence">Evidence (${data.evidence?.length||0})</button></div><section class="brief-review-data"><h4>Your sourcing team</h4><nav class="goal-specialists" aria-label="Specialist tools for this case">${ROLE_ROSTER.map(a=>`<button type="button" class="text-button" data-goal-view="agent-${e(a.stage)}">${e(a.name)}</button>`).join('')}</nav></section><section class="brief-review-data"><h4>Case history</h4><ol class="goal-history">${(data.activity||[]).slice(0,7).map(a=>`<li>${e(a.event_type.replaceAll('_',' '))}<small>${e(a.created_at)}</small></li>`).join('')}</ol></section></section></div>`;
}

export function renderBriefDetails(data,status) {
  const g=data.goal_first,facts=g.facts.filter(f=>!(f.key==='goal'&&f.value===g.original_goal));
  return details(data,facts,data.status==='stopped'||g.permissions?.can_operate===false,g.control_state==='paused',status);
}

export function renderSharedRequirementReview(data) {
  const g=data.goal_first, current=data.requirements?.requirements||[];
  const facts=g.facts.filter(f=>f.role==='supplier_requirement'&&f.requirement&&f.state!=='unknown');
  const disabled=data.status==='stopped'||g.control_state==='paused'||g.permissions?.can_control===false;
  const review=confirmation(g,current,facts,disabled,data.active_requirement_version);
  return `<header><h2>Case requirements</h2><button type="button" class="text-button" data-goal-editor-close>← Back to specialist</button></header><p>These shared requirements stay with the same case. Confirming them does not delegate work.</p>${data.documents?.length?`<p class="small-note">${e(documentReviewNotice(g))}</p>${g.document_coverage?.protocol===2?'<button type="button" class="text-button" data-goal-action="coverage">Review document text →</button>':''}`:''}${facts.length?`<dl class="goal-facts">${facts.map(f=>`<div><dt><button type="button" class="text-button" data-goal-fact="${e(f.id)}" ${disabled?'disabled':''}>${e(f.label)}</button> <small>${e(f.state)}</small></dt><dd>${factValue(f)}</dd></div>`).join('')}</dl>`:'<p>No supplier requirements have been added yet.</p>'}<button type="button" class="text-button" data-goal-action="add-fact" ${disabled?'disabled':''}>Add a requirement</button>${review||(g.confirmed_requirement_version?'<p class="small-note">Review the confirmed set before relying on supplier checks.</p>':'<p class="small-note">Add requirements, then review and confirm them before supplier checks.</p>')}`;
}

export function renderGoalInputSettlement(data,stage='brief') {
  const g=data.goal_first;
  return g.input_state!=='ready'?`<section class="goal-decision"><h3>Finish adding your documents</h3><p>Retry failed uploads, or explicitly continue without them.</p><form id="goal-inputs-form" data-agent="${e(stage)}">${(data.documents||[]).map(d=>`<div class="goal-check"><label><input type="checkbox" name="document" value="${e(d.id)}" checked><span>${e(d.filename)}<small>${e(d.extraction_status)}</small></span></label>${d.extraction_status==='extracted'?'':`<label><input type="checkbox" name="skip" value="${e(d.id)}"> Skip unreadable file</label>`}</div>`).join('')}<label>Add or retry files<input name="files" type="file" multiple></label><label>Files that could not upload<input name="failed_uploads" placeholder="One filename per line"></label><label class="goal-check"><input type="checkbox" name="continue_without_failed" value="1">Continue without the listed failed or skipped files</label><button class="button button-primary" type="submit">Use these documents</button>${errorLine}</form></section>`:'';
}

export function renderBriefChat(data,status,{preferences={},health={}}={}) {
  const message=(body,options={})=>renderMessage('brief',preferences,body,options);
  const g=data.goal_first,stopped=data.status==='stopped'||g.permissions?.can_operate===false,paused=g.control_state==='paused';
  const facts=g.facts.filter(f=>!(f.key==='goal'&&f.value===g.original_goal));
  const candidates=facts.filter(f=>f.role==='supplier_requirement'&&f.requirement&&f.state!=='unknown');
  const review=confirmation(g,data.requirements?.requirements||[],candidates,stopped||paused||g.permissions?.can_control===false,data.active_requirement_version);
  const preparation=g.preparations?.[0],prepared=preparation?.status==='succeeded';
  const replyPreparationSettled=['succeeded','fallback','stale','failed'].includes(preparation?.status);
  const preparationMatchesSummary=prepared&&preparation.result?.draft_version===g.draft_version;
  const preparationLabels={succeeded:'Proposal saved',fallback:'No usable proposal',stale:'Proposal not applied',failed:'Preparation failed'};
  const priorPreparations=(g.preparations||[]).filter((p,index)=>(index>0||prepared&&!preparationMatchesSummary)&&p.status!=='pending').reverse();
  const turns=data.agent_conversations?.filter(t=>capabilityOf(t)==='brief')||[],used=new Set();
  const conversations=g.statements.map(statement=>{const turn=turns.find(t=>!used.has(t.id)&&t.message===statement.body);if(turn)used.add(turn.id);return {statement,turn};});
  // A manual edit's exact statement is already represented by its sourced
  // fact. Keep it inspectable through Source without inventing a chat request.
  const represented=new Set(g.facts.flatMap(f=>(f.sources||[]).filter(s=>s.kind==='statement').map(s=>s.id)));
  const visibleConversations=conversations.filter(({statement,turn})=>turn||!represented.has(statement.id));
  const pending=visibleConversations.filter(({statement,turn})=>!turn&&(!prepared||Date.parse(statement.created_at)>Date.parse(preparation.created_at))).at(-1)?.statement;
  const q=Object.hasOwn(g,'next_question_id')?g.questions.find(q=>q.id===g.next_question_id):g.questions.find(q=>q.status==='open');
  const chat = `<section class="goal-main specialist-conversation texting-conversation" aria-label="Sourcing conversation and work">${renderConversationHeading('brief','',null,{shared:true,subtitle:[data.title||'Working brief',g.confirmed_requirement_version?'Requirements confirmed':'Requirements not confirmed'].join(' · ')})}<div id="goal-thread-scroll" class="goal-chat-thread conversation-messages" role="log" aria-label="Brief conversation"><div class="goal-intro"><h2 id="goal-workspace-heading" class="sr-only">Sourcing Lead conversation</h2>${stopped||paused||['partial','blocked','needs_review'].includes(status.status)?`<div class="goal-progress" role="status"><strong>${e(status.label)}</strong><p>${e(status.detail)}</p></div>`:''}</div>
    ${message(chatText(g.original_goal),{buyer:true,key:'goal:'+data.id})}
    ${g.input_state==='ready'&&(data.documents||[]).length?`<section class="brief-review-data" aria-label="Saved documents"><h3>Saved documents</h3><ul>${data.documents.map(d=>{const selection=g.input_manifest?.documents?.find(item=>item.id===d.id);const state=d.extraction_status==='extracted'?'Text extracted':'Text needs attention';return `<li>${e(d.filename)} · ${state}${selection?.included===false?' · Not selected for brief preparation':''}</li>`;}).join('')}</ul><p>Documents are saved to this case. AI preparation is a separate step.</p></section>`:''}
    ${priorPreparations.map(p=>`<p class="chat-caption" data-preparation-id="${e(p.id)}"><span>Earlier preparation · ${e(preparationLabels[p.status]||p.status)}</span>${preparationMetadata(p)}</p>`).join('')}
    ${prepared||facts.length?message(briefSummary(g,facts,review,Boolean(data.documents?.length),health.document_coverage_version===2),{key:'brief:'+g.draft_version,metadata:preparationMatchesSummary?`<span>Preparation · Proposal saved</span>${preparationMetadata(preparation)}`:''}):''}
    ${preparation?.status==='stale'?`<section class="goal-decision" role="status"><h3>That proposal wasn’t applied.</h3><p>Your saved request and confirmed requirements remain unchanged.</p><section class="brief-review-data"><h4>Preparation details</h4><p>${e(preparation.error||'The native validation or current-state check did not permit this proposal.')}</p></section><div class="chat-caption">${preparationMetadata(preparation)}</div></section>`:''}
    ${!stopped&&!paused&&g.input_state==='ready'&&!preparation&&!g.pending_preparation?renderBriefAiStep(data,'intake'):''}
    ${g.pending_preparation?.active_here?`<section class="goal-decision" role="status"><h3>Preparing your document</h3><p>${g.pending_preparation.packet_count?`${e(g.pending_preparation.accepted_packets)} of ${e(g.pending_preparation.packet_count)} text packets processed. `:''}The proposal will be saved after every packet succeeds. Original-file review remains required.</p></section>`:g.pending_preparation?`<section class="goal-decision"><h3>Preparation needs recovery</h3><p>${g.pending_preparation.owner_exited?'The prior owner has exited. Review native recovery; original usage stays recorded.':'The prior owner has not proven exit. Saved context and usage remain; no request will replay.'}</p><button class="text-button" type="button" data-goal-action="recover" ${g.pending_preparation.can_recover?'':'disabled'}>Review interrupted preparation</button></section>`:''}
    ${renderGoalInputSettlement(data)}
    ${preparation?.status==='fallback'?`<div class="brief-preparation-error" role="status"><strong>The last preparation did not produce a usable brief.</strong><p>${(String(preparation.error||'').includes('ModelTransportTimeout')||String(preparation.error||'').startsWith('Configured model request timed out:'))?'The AI did not finish before the request timed out. ':String(preparation.error||'').includes('response budget')?'The AI reached its response limit before finishing. ':''}Your request and attempt history are saved. No AI proposal was applied and no retry starts automatically.</p><section class="brief-review-data"><h4>Preparation details</h4><p>${e(preparation.error||preparation.result?.notice||'Review the current setup before another deliberate attempt.')}</p></section><div class="chat-caption">${preparationMetadata(preparation)}</div></div>`:''}
    ${['fallback','stale'].includes(preparation?.status)&&!stopped&&!paused&&!g.pending_preparation?`<div class="brief-inline-choices">${preparation.status==='fallback'&&preparation.result?.accepted_packets>0&&Date.parse(preparation.result?.deadline)>Date.now()?'<button type="button" class="button button-secondary" data-goal-action="review-continue">Continue saved packets</button>':''}<button type="button" class="button button-secondary" data-goal-action="review-prepare">Review another attempt</button><button type="button" class="text-button" data-goal-action="add-fact">Shape it myself</button></div>`:''}
    ${q?`<section class="goal-decision"><h3>${e(q.text)}</h3><section class="brief-review-data"><h4>Why this detail?</h4><p>${e(q.reason)}</p></section><small>Needed to ${q.blocks.map(a=>e(actions[a]||a.replaceAll('_',' '))).join(' · ')}.</small><form id="goal-answer-form" data-question="${e(q.id)}" data-version="${q.version}"><label class="sr-only" for="goal-answer">Your answer</label><textarea id="goal-answer" name="answer" rows="2" required maxlength="2000" placeholder="Your answer…" ${stopped?'disabled':''}></textarea><div class="goal-form-actions"><button class="button button-primary" type="submit" ${stopped?'disabled':''}>Save answer</button>${q.deferrable?`<button class="text-button" type="submit" name="defer" value="1" formnovalidate ${stopped?'disabled':''}>Not decided</button>`:''}</div>${errorLine}</form></section>`:''}
    <section class="goal-conversation" aria-label="Case conversation">${visibleConversations.map(({statement,turn})=>`${message(chatText(statement.body),{buyer:true,key:statement.id})}${turn?message(replyBody(data,turn),{key:turn.id,status:turn.error?'error':'',metadata:`${turn.status!=='pending'?replyMetadata(turn):''}${turn.is_stale?'<small>Earlier context · review before reuse</small>':''}${turn.model?.proposed_patch?`<button type="button" class="text-button" data-goal-proposal="${e(turn.id)}" ${turn.is_stale||stopped?'disabled':''}>Review proposed brief changes</button>`:''}`}):''}`).join('')}</section>
    ${replyPreparationSettled&&pending&&briefReplyContextReady(data)?renderBriefAiStep(data,'agent_conversation',pending):''}
    <div id="brief-message-pending" hidden></div><div class="brief-chat-working" role="status" aria-live="polite" hidden></div>
    </div><form id="goal-chat-form" class="goal-composer agent-composer-dock"><label class="sr-only" for="goal-message">Message ${roleLabel('brief')}</label>${renderChatInput({id:'goal-message',placeholder:'Message '+roleLabel('brief')+'…',disabled:stopped||paused})}${errorLine}</form></section>`;
  const details = renderSpecialistChatDetails(`<h3>Case work</h3>${renderCaseLimitsLink(data)}
    <button type="button" class="text-button" data-goal-action="requirements">Review case requirements →</button>`);
  return `<div class="content-limit agent-workspace agent-brief goal-workspace brief-chat-workspace specialist-chat-first" data-goal-workspace data-case-id="${e(data.id)}">${renderSpecialistCaseNavigation('brief',data,health)}${renderSpecialistChatFrame(chat,details)}</div>`;
}
