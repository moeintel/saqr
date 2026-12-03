import {escapeHtml as e} from '../comparisons/table.js';

export const requestOnly = 'Request only. This message accepts no offer, changes no buyer requirement or contract, and authorizes no award, purchase, signature or payment.';
const active = new Set(['queued','planning','waiting','paused','needs_recheck','escalated']);
const label = value => String(value).replaceAll('_',' ');
const date = value => new Date(value).toLocaleString('en-GB',{dateStyle:'medium',timeStyle:'short'});
const submission=(state,mail)=>({pending:'Awaiting submission',sending:'Submission in progress',sent:mail?'Mail service accepted the submission; recipient delivery is unconfirmed':'Saved in the sandbox; no supplier delivery',uncertain:'Submission uncertain; reconcile the original intent',failed:'Submission refused',cancelled:'Submission cancelled'}[state]||label(state));

function positionForm(index) {
  return `<fieldset data-engagement-position><legend>Approved message ${index+1}</legend>
    <label>Purpose<input name="purpose_${index}" required maxlength="500" placeholder="When should Saqr use this message?"></label>
    <label>Action<select name="action_${index}"><option value="clarify_terms">Ask for clarification</option><option value="follow_up">Follow up</option><option value="request_revision">Request a revised offer</option></select></label>
    <label>Subject<input name="subject_${index}" required maxlength="200"></label>
    <label>Maximum uses of this exact position<input name="max_uses_${index}" type="number" min="1" max="5" value="1" required></label>
    <p class="engagement-request-only">${e(requestOnly)}</p>
    <label>Complete message after the statement above<textarea name="body_${index}" required rows="3" maxlength="9700"></textarea></label>
  </fieldset>`;
}

const topics=['price','quantity','delivery','payment','scope','validity','warranty','exclusions','compliance','other'];

function startForm(data) {
  return `<details class="engagement-setup"><summary>Approve a finite conversation</summary>
  <form id="engage-mandate" class="engagement-form">
    <label>Purpose<select name="mode"><option value="conversation">Supplier conversation</option><option value="negotiation">Request revised commercial terms</option></select></label>
    <label>Delivery<select name="delivery_mode"><option value="sandbox">Sandbox · no supplier delivery</option>${data.native_mailbox_configured?'<option value="approved_mailbox">Reviewed mail account · separate source/use permission required</option>':''}</select></label>
    <label>Exact recipient email<input type="email" name="recipient" required maxlength="254" autocomplete="off"></label>
    <label>Objective<textarea name="objective" required rows="2" maxlength="2000"></textarea></label>
    <div class="engagement-fields"><label>Deadline in your local time<input type="datetime-local" name="deadline" required></label>
    <label>Maximum outgoing messages<input type="number" name="max_turns" min="1" max="10" value="2" required></label>
    <label>Maximum AI calls<input type="number" name="max_model_calls" min="1" max="10" value="3" required></label>
    <label>Conversation operating ceiling (AED)<input name="max_cost_aed" value="0" required inputmode="decimal"></label>
    <label>Wait before a follow-up (minutes)<input type="number" name="follow_up_after_minutes" min="1" max="1440" value="60" required></label></div>
    <div data-engagement-positions>${positionForm(0)}</div>
    <button class="engage-button" type="button" data-engagement-add>Add another approved message</button>
    <details><summary>Questions linked to original supplier replies</summary>
      <label class="engagement-approval"><input type="checkbox" name="allow_source_questions"> Saqr may ask the supplier to confirm, explain or complete the selected topics below, linked to exact passages in that supplier’s reply.</label>
      <div class="engagement-fields">${topics.map(topic=>`<label class="engagement-approval"><input type="checkbox" name="question_topics" value="${topic}">${e(label(topic))}</label>`).join('')}</div>
      <label>Subject for a question-only reply<input name="question_subject" value="Clarification request" maxlength="200" required></label>
      <label class="engagement-approval"><input type="checkbox" name="allow_reply_quotes"> Exact supplier passages may be quoted back to this same approved recipient.</label>
    </details>
    <label class="engagement-approval"><input type="checkbox" name="approved" required> I approve this exact recipient and every complete message above, including the request-only statement, use limits and selected question policy. No other disclosure or commercial commitment is permitted.</label>
    <p class="engage-error" role="alert" hidden></p>
    <button class="engage-button engage-primary" type="submit">Save approved conversation</button>
    <small>External-service conversations are saved paused. Review the current source/use permissions, then resume within the original limits.</small>
  </form></details>`;
}

function permissionForm(run,data,kind) {
  const mail=kind==='mailbox';
  const grants=mail?run.mailbox_permissions:run.processing_permissions;
  const account=data.mail_account;
  const allowed=data.can_approve_data && (!mail||data.can_control) && ['queued','waiting','paused','escalated'].includes(run.status) && !run.deadline_elapsed;
  return `<details class="engagement-setup"><summary>${mail?'Mail account source/use':'AI processing'} permission</summary>
    ${(grants||[]).map(p=>`<p>${e(label(p.scope||'exact mail mandate'))} · expires ${e(date(p.expires_at))} · ${e(p.revoked_at?'revoked':label(p.status||'recorded'))}${p.reason?' · '+e(p.reason):''}${mail?` · ${e(p.operations)} / ${e(p.max_operations)} mail operations`:''}
      ${data.can_approve_data&&(!mail||data.can_control)&&!p.revoked_at?`<button class="engage-button" type="button" data-engagement-revoke="${kind}" data-run="${e(run.id)}" data-approval="${e(p.id)}">Revoke permission</button>`:''}</p>`).join('')}
    ${!mail?`<p>Receiving model: ${e(data.model?.model_id||'unconfigured')} · ${e(data.model?.kind||'unavailable')}. Check its receiving-service details in Settings → Connected services.</p>`:account?`<p>${e(account.sender)} · ${e(account.smtp_host)} / ${e(account.imap_host)}. Send cost: ${e(account.send_cost_aed??'unknown')} AED; read cost: ${e(account.read_cost_aed??'unknown')} AED.</p>`:'<p>Configure and review a mail account in Settings first.</p>'}
    ${allowed&&(!mail||account?.status==='current')?`<form class="engagement-form" data-engagement-permission="${kind}" data-run="${e(run.id)}">
      ${mail?`<div class="engagement-fields"><label>Maximum mail operations<input name="max_operations" type="number" min="1" max="100" value="10" required></label><label>Mail operating ceiling (AED)<input name="max_cost_aed" inputmode="decimal" required></label></div>`:`<label>Input scope<select name="scope"><option value="saved_snapshot">Saved case snapshot · new sources require fresh permission</option>${run.mandate.delivery_mode==='approved_mailbox'?'<option value="approved_mailbox_thread">This approved supplier mail thread · includes future verified replies until expiry</option>':''}</select></label>`}
      <label>Permission expiry in your local time<input type="datetime-local" name="expires_at" required></label>
      <label>Receiving-service terms, source rights and permitted use reviewed<textarea name="reason" minlength="30" maxlength="2000" rows="2" required></textarea></label>
      <label class="engagement-approval"><input type="checkbox" name="terms_and_source_rights_confirmed" required> I am the Data Owner and confirm current terms and rights for this exact input scope, recipient, service and finite use. This grants no wider case sharing or live collection.</label>
      <p class="engage-error" role="alert" hidden></p><button class="engage-button" type="submit">Record ${mail?'mail source/use':'AI processing'} permission</button>
    </form>`:''}</details>`;
}

function runCard(run, data) {
  const plan=run.mandate, controls=data.can_control && active.has(run.status);
  const recheck=run.status==='needs_recheck'||run.context_changed&&['paused','escalated'].includes(run.status);
  return `<article class="engagement-run" data-engagement-run="${e(run.id)}">
    <div class="engagement-run-heading"><strong>${e(label(run.status))}${run.deadline_elapsed?' · deadline elapsed':''}</strong><small>${e(plan.mode)} · ${e(plan.recipient)} · ${plan.delivery_mode==='approved_mailbox'?'Explicit mail mandate':'Sandbox'}</small></div>
    ${run.mailbox_permission?.status==='blocked'?`<p class="engage-error">Mail operation held: ${e(run.mailbox_permission.reason)}</p>`:''}
    <p>${e(run.reason)}</p>
    <dl class="engagement-limits"><div><dt>Messages saved</dt><dd>${run.turns.filter(t=>t.intent_key||t.position_id).length} / ${e(plan.max_turns)}</dd></div>
    <div><dt>AI attempts reserved</dt><dd>${e(run.model_calls)} / ${e(plan.max_model_calls)}</dd></div>
    <div><dt>Known operating cost</dt><dd>${run.total_known_cost_aed===null?'Uncertain · review required':'AED '+e(run.total_known_cost_aed??run.known_cost_aed)}</dd></div>
    <div><dt>Cost reserved across attempts</dt><dd>AED ${e(run.total_max_cost_held_aed??run.max_cost_held_aed)} / ${e(plan.max_cost_aed)}</dd></div></dl>
    <small>Original deadline: ${e(date(plan.deadline))}</small>
    ${data.model?.kind==='live'?permissionForm(run,data,'processing'):''}
    ${plan.delivery_mode==='approved_mailbox'?permissionForm(run,data,'mailbox'):''}
    ${recheck?'<p class="engagement-attention">Review the original sources and any supported revised offer first. Then recheck supplier fit and the case comparison. Resuming requires a separate buyer decision.</p>':''}
    ${recoverySection(run,data)}
    ${data.can_operate && ['queued','waiting'].includes(run.status) && !run.deadline_elapsed?`<button class="engage-button" type="button" data-engagement-step="${e(run.id)}">Check next turn</button>`:''}
    ${controls?`<form class="engagement-form" data-engagement-control="${e(run.id)}" data-version="${e(run.version)}">
      <label>Reason for this decision<input name="reason" required minlength="3" maxlength="1000"></label>
      ${recheck?'<label class="engagement-approval"><input type="checkbox" name="approve_current_context"> I reviewed the current sources and changed terms. Recheck Qualification and Comparison using the current case.</label>':''}
      <p class="engage-error" role="alert" hidden></p><div class="engage-card-actions">
      ${['queued','waiting','planning'].includes(run.status)?'<button class="engage-button" name="action" value="pause">Pause</button>':''}
      ${run.status==='escalated'&&!recheck?'<button class="engage-button" name="action" value="pause">Pause for setup review</button>':''}
      ${run.status==='paused'&&!recheck?'<button class="engage-button" name="action" value="resume">Resume within original limits</button>':''}
      ${recheck?'<button class="engage-button" name="action" value="recheck">Recheck current case</button>':''}
      <button class="engage-button" name="action" value="take_over">Buyer takes over</button>
      <button class="engage-button" name="action" value="stop">Stop conversation</button></div></form>`:''}
    <details><summary>Approved messages and retained turns</summary><p>${e(plan.objective)}</p>
      ${plan.positions.map(p=>`<div class="engagement-approved-message"><strong>${e(p.subject)}</strong><small>${e(p.purpose)} · ${e(label(p.action))} · at most ${e(p.max_uses||1)} use(s)</small><pre>${e(p.body)}</pre></div>`).join('')}
      ${run.turns.map(t=>`<div class="engagement-turn"><strong>Turn ${e(t.ordinal)} · ${e(label(t.status))}</strong>
        ${t.selection?`<small>Decision: ${e(label(t.selection.decision))}</small>`:''}
        ${t.submission_status?`<small>${e(submission(t.submission_status,plan.delivery_mode==='approved_mailbox'))}</small>`:''}
        ${t.message?`<strong>${e(t.message.subject)}</strong><pre>${e(t.message.body)}</pre>`:''}
        ${(t.selection?.source_slots||[]).map(i=>`<blockquote>${e(t.source[i]?.excerpt||'Source unavailable')}</blockquote>`).join('')}
        ${t.model?.error?`<p class="engage-error">${e(t.model.error)}</p>`:''}</div>`).join('')}
    </details>
    ${run.mail_sources?.length?`<section><h4>Retained original emails</h4>${run.mail_sources.map(source=>`<div><p><a href="${mailSourcePath(data,run,source)}/original">Download original email</a> · ${e(label(source.status))}${source.review_reason?' · '+e(source.review_reason):''}</p>
      ${(source.parts||[]).filter(part=>part.attachment).map(part=>`<p><a href="${mailSourcePath(data,run,source)}/parts/${encodeURIComponent(part.path)}">${e(part.filename||'Unnamed attachment')}</a> · ${e(part.size)} bytes${data.can_operate?` <button type="button" class="engage-button" data-mail-import="${e(part.path)}" data-run="${e(run.id)}" data-source="${e(source.id)}">Add attachment to case</button>`:''}</p>`).join('')}
      ${(source.parts||[]).some(part=>part.attachment)?'<small>Adding retains a separate case document for original-source review in Comparison. The conversation remains held; adding a file approves no offer or reply.</small>':''}</div>`).join('')}</section>`:''}</article>`;
}

const mailSourcePath=(data,run,source)=>`/api/cases/${encodeURIComponent(data.case_id)}/engage/${encodeURIComponent(data.supplier_id)}/runs/${encodeURIComponent(run.id)}/mail-sources/${encodeURIComponent(source.id)}`;

function recoverySection(run,data) {
  const operations=run.mail_operations||[],pending=operations.filter(o=>o.kind==='send'&&o.status==='uncertain'&&!o.resolution_operation_id);
  const liveWorker=op=>!op.owner_exit_confirmed||operations.some(o=>o.kind==='reconcile'&&o.original_operation_id===op.id&&o.status==='uncertain'&&!o.owner_exit_confirmed);
  if(!pending.length&&!operations.some(o=>o.kind==='reconcile'))return '';
  return `<section class="engagement-recovery"><h4>Original submission recovery</h4>
    <p>A read-only check never resends a message. The previous worker must have exited. A paid check requires reconciled operating charges; an explicitly free read keeps unknown original charges held. The original account permission, deadline and limits still apply.</p>
    ${operations.filter(o=>o.kind==='reconcile').map(o=>`<p>Saved copy check: ${e(label(o.lookup_status||o.status))}. ${o.lookup_status==='sent'?'An exact sent copy was observed; recipient delivery and billing remain separate.':'A missing or ambiguous copy does not establish that the message was unsent.'}</p>`).join('')}
    ${pending.map(op=>`<div class="engagement-turn"><strong>Original submission remains uncertain</strong><small>${e(op.id)} · reserved AED ${e(op.reserved_aed)}</small>
      ${liveWorker(op)?'<p class="engagement-attention">The previous mail worker has not exited. Stop that worker before an Operator requests recovery.</p>':''}
      ${run.mail_recovery_permission?.status==='blocked'?`<p class="engagement-attention">${e(run.mail_recovery_permission.reason)}</p>`:''}
      ${data.can_recover&&data.can_operate&&!liveWorker(op)&&run.mail_recovery_permission?.status==='current'?`<form class="engagement-form" data-engagement-reconcile="${e(run.id)}" data-operation="${e(op.id)}" data-version="${e(run.version)}">
        <label>Reason for this read-only recovery<input name="reason" minlength="10" maxlength="1000" required></label>
        <p class="engage-error" role="alert" hidden></p><button class="engage-button" type="submit">Check original sent copy</button></form>`:!data.can_recover?'<p>An Operator with current case access must perform this check.</p>':''}</div>`).join('')}
  </section>`;
}

export function renderEngagement(data, error) {
  if(error) return `<section class="engagement-panel"><h3>Controlled conversation</h3><p class="engage-error" role="alert">${e(error)}</p></section>`;
  if(!data) return '';
  return `<section class="engagement-panel" aria-label="Controlled supplier conversation"><h3>Controlled conversation <small>${data.runs.some(r=>r.mandate.delivery_mode==='approved_mailbox')?'Explicit mailbox mandates · see each run’s current permission':'Sandbox · no supplier delivery'}</small></h3>
    <p class="engagement-notice">${e(data.notice)}</p>
    ${data.runs.map(run=>runCard(run,data)).join('')}
    ${data.can_control && !data.runs.some(run=>active.has(run.status))?startForm(data):''}
    <p class="engage-error" data-engagement-error role="alert" hidden></p>
  </section>`;
}

export function addEngagementPosition(form) {
  const container=form.querySelector('[data-engagement-positions]');
  const count=container.querySelectorAll('[data-engagement-position]').length;
  if(count>=10) throw new Error('Approve at most ten complete messages.');
  container.insertAdjacentHTML('beforeend',positionForm(count));
}

export function engagementPayload(form, data, key) {
  const fields=new FormData(form),values=Object.fromEntries(fields);
  if(!values.approved) throw new Error('Approve the exact recipient and complete wording before starting.');
  if(!values.deadline || !Number.isFinite(new Date(values.deadline).getTime())) throw new Error('Choose an explicit future deadline in your local time.');
  const questionTopics=fields.getAll?.('question_topics')||[];
  if(Boolean(values.allow_source_questions)!==Boolean(questionTopics.length)||values.allow_reply_quotes&&!values.allow_source_questions)throw new Error('Approve source-linked questions and their exact topics before allowing supplier passages to be quoted.');
  const positions=[...form.querySelectorAll('[data-engagement-position]')].map((_,i)=>({id:`position_${i+1}`,action:values[`action_${i}`],purpose:values[`purpose_${i}`],subject:values[`subject_${i}`],body:requestOnly+'\n\n'+values[`body_${i}`],max_uses:Number(values[`max_uses_${i}`]||1)}));
  return {request_key:key,mode:values.mode,recipient:values.recipient,objective:values.objective,deadline:new Date(values.deadline).toISOString(),
    delivery_mode:values.delivery_mode||'sandbox',start_paused:data.model?.kind!=='replay'||values.delivery_mode==='approved_mailbox',
    allow_source_questions:Boolean(values.allow_source_questions),allow_reply_quotes:Boolean(values.allow_reply_quotes),question_topics:questionTopics,question_subject:values.question_subject||'Clarification request',
    max_turns:Number(values.max_turns),max_model_calls:Number(values.max_model_calls),max_cost_aed:values.max_cost_aed,
    follow_up_after_minutes:Number(values.follow_up_after_minutes),positions,approved_context:data.context_fingerprint,
    exact_recipient_and_wording_approved:true};
}

export function engagementPermissionPayload(form,data,run,key) {
  const values=Object.fromEntries(new FormData(form));
  if(!values.terms_and_source_rights_confirmed)throw new Error('Explicit source and receiving-service permission is required.');
  if(!values.expires_at||!Number.isFinite(new Date(values.expires_at).getTime()))throw new Error('Choose an explicit permission expiry in your local time.');
  const mail=form.dataset.engagementPermission==='mailbox';
  const payload={request_key:key,expected_plan_digest:run.plan_digest,expires_at:new Date(values.expires_at).toISOString(),reason:values.reason,terms_and_source_rights_confirmed:true};
  return mail?{...payload,expected_binding:data.mail_account?.binding,max_operations:Number(values.max_operations),max_cost_aed:values.max_cost_aed}
    :{...payload,expected_provider_binding:data.model?.binding,scope:values.scope};
}
