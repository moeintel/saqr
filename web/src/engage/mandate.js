import {escapeHtml as e} from '../comparisons/table.js';

export const requestOnly = 'Request only. This message accepts no offer, changes no buyer requirement or contract, and authorizes no award, purchase, signature or payment.';
const active = new Set(['queued','planning','waiting','paused','needs_recheck','escalated']);
const label = value => String(value).replaceAll('_',' ');
const date = value => new Date(value).toLocaleString('en-GB',{dateStyle:'medium',timeStyle:'short'});

function positionForm(index) {
  return `<fieldset data-engagement-position><legend>Approved message ${index+1}</legend>
    <label>Purpose<input name="purpose_${index}" required maxlength="500" placeholder="When should Saqr use this message?"></label>
    <label>Action<select name="action_${index}"><option value="clarify_terms">Ask for clarification</option><option value="follow_up">Follow up</option><option value="request_revision">Request a revised offer</option></select></label>
    <label>Subject<input name="subject_${index}" required maxlength="200"></label>
    <p class="engagement-request-only">${e(requestOnly)}</p>
    <label>Complete message after the statement above<textarea name="body_${index}" required rows="3" maxlength="9700"></textarea></label>
  </fieldset>`;
}

function startForm() {
  return `<details class="engagement-setup"><summary>Approve a finite conversation</summary>
  <form id="engage-mandate" class="engagement-form">
    <label>Purpose<select name="mode"><option value="conversation">Supplier conversation</option><option value="negotiation">Request revised commercial terms</option></select></label>
    <label>Exact recipient email<input type="email" name="recipient" required maxlength="254" autocomplete="off"></label>
    <label>Objective<textarea name="objective" required rows="2" maxlength="2000"></textarea></label>
    <div class="engagement-fields"><label>Deadline in your local time<input type="datetime-local" name="deadline" required></label>
    <label>Maximum outgoing messages<input type="number" name="max_turns" min="1" max="10" value="2" required></label>
    <label>Maximum AI calls<input type="number" name="max_model_calls" min="1" max="10" value="3" required></label>
    <label>Conversation operating ceiling (AED)<input name="max_cost_aed" value="0" required inputmode="decimal"></label>
    <label>Wait before a follow-up (minutes)<input type="number" name="follow_up_after_minutes" min="1" max="1440" value="60" required></label></div>
    <div data-engagement-positions>${positionForm(0)}</div>
    <button class="engage-button" type="button" data-engagement-add>Add another approved message</button>
    <label class="engagement-approval"><input type="checkbox" name="approved" required> I approve this exact recipient and every complete message above, including the request-only statement. No other disclosure or commercial commitment is permitted.</label>
    <p class="engage-error" role="alert" hidden></p>
    <button class="engage-button engage-primary" type="submit">Approve and start sandbox conversation</button>
  </form></details>`;
}

function runCard(run, data) {
  const plan=run.mandate, controls=data.can_control && active.has(run.status);
  return `<article class="engagement-run" data-engagement-run="${e(run.id)}">
    <div class="engagement-run-heading"><strong>${e(label(run.status))}${run.deadline_elapsed?' · deadline elapsed':''}</strong><small>${e(plan.mode)} · ${e(plan.recipient)} · ${plan.delivery_mode==='approved_mailbox'?'Explicit mail mandate':'Sandbox'}</small></div>
    ${run.mailbox_permission?.status==='blocked'?`<p class="engage-error">Mail operation held: ${e(run.mailbox_permission.reason)}</p>`:''}
    <p>${e(run.reason)}</p>
    <dl class="engagement-limits"><div><dt>Messages saved</dt><dd>${run.turns.filter(t=>t.position_id).length} / ${e(plan.max_turns)}</dd></div>
    <div><dt>AI calls</dt><dd>${e(run.model_calls)} / ${e(plan.max_model_calls)}</dd></div>
    <div><dt>Known operating cost</dt><dd>${run.total_known_cost_aed===null?'Uncertain · review required':'AED '+e(run.total_known_cost_aed??run.known_cost_aed)}</dd></div>
    <div><dt>Cost reserved across attempts</dt><dd>AED ${e(run.total_max_cost_held_aed??run.max_cost_held_aed)} / ${e(plan.max_cost_aed)}</dd></div></dl>
    <small>Original deadline: ${e(date(plan.deadline))}</small>
    ${run.status==='needs_recheck'?'<p class="engagement-attention">Review the original reply and any supported revised offer first. Then recheck supplier fit and the case comparison. Resuming requires a separate buyer decision.</p>':''}
    ${data.can_operate && ['queued','waiting'].includes(run.status) && !run.deadline_elapsed?`<button class="engage-button" type="button" data-engagement-step="${e(run.id)}">Check next turn</button>`:''}
    ${controls?`<form class="engagement-form" data-engagement-control="${e(run.id)}" data-version="${e(run.version)}">
      <label>Reason for this decision<input name="reason" required minlength="3" maxlength="1000"></label>
      ${run.status==='needs_recheck'?'<label class="engagement-approval"><input type="checkbox" name="approve_current_context"> I reviewed the current sources and changed terms. Recheck Qualification and Comparison using the current case.</label>':''}
      <p class="engage-error" role="alert" hidden></p><div class="engage-card-actions">
      ${['queued','waiting','planning'].includes(run.status)?'<button class="engage-button" name="action" value="pause">Pause</button>':''}
      ${run.status==='paused'?'<button class="engage-button" name="action" value="resume">Resume within original limits</button>':''}
      ${run.status==='needs_recheck'?'<button class="engage-button" name="action" value="recheck">Recheck current case</button>':''}
      <button class="engage-button" name="action" value="take_over">Buyer takes over</button>
      <button class="engage-button" name="action" value="stop">Stop conversation</button></div></form>`:''}
    <details><summary>Approved messages and retained turns</summary><p>${e(plan.objective)}</p>
      ${plan.positions.map(p=>`<div class="engagement-approved-message"><strong>${e(p.subject)}</strong><small>${e(p.purpose)} · ${e(label(p.action))}</small><pre>${e(p.body)}</pre></div>`).join('')}
      ${run.turns.map(t=>`<div class="engagement-turn"><strong>Turn ${e(t.ordinal)} · ${e(label(t.status))}</strong>
        ${t.selection?`<small>Decision: ${e(label(t.selection.decision))}</small>`:''}
        ${(t.selection?.source_slots||[]).map(i=>`<blockquote>${e(t.source[i]?.excerpt||'Source unavailable')}</blockquote>`).join('')}
        ${t.model?.error?`<p class="engage-error">${e(t.model.error)}</p>`:''}</div>`).join('')}
    </details>
    ${run.mail_sources?.length?`<section><h4>Retained original emails</h4>${run.mail_sources.map(source=>`<p><a href="/api/cases/${encodeURIComponent(data.case_id)}/engage/${encodeURIComponent(data.supplier_id)}/runs/${encodeURIComponent(run.id)}/mail-sources/${encodeURIComponent(source.id)}/original">Download original email</a> · ${e(label(source.status))}${source.review_reason?' · '+e(source.review_reason):''}</p>`).join('')}</section>`:''}</article>`;
}

export function renderEngagement(data, error) {
  if(error) return `<section class="engagement-panel"><h3>Controlled conversation</h3><p class="engage-error" role="alert">${e(error)}</p></section>`;
  if(!data) return '';
  return `<section class="engagement-panel" aria-label="Controlled supplier conversation"><h3>Controlled conversation <small>${data.runs.some(r=>r.mandate.delivery_mode==='approved_mailbox')?'Explicit mailbox mandates · see each run’s current permission':'Sandbox · no supplier delivery'}</small></h3>
    <p class="engagement-notice">${e(data.notice)}</p>
    ${data.runs.map(run=>runCard(run,data)).join('')}
    ${data.can_control && !data.runs.some(run=>active.has(run.status))?startForm():''}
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
  const values=Object.fromEntries(new FormData(form));
  if(!values.approved) throw new Error('Approve the exact recipient and complete wording before starting.');
  if(!values.deadline || !Number.isFinite(new Date(values.deadline).getTime())) throw new Error('Choose an explicit future deadline in your local time.');
  const positions=[...form.querySelectorAll('[data-engagement-position]')].map((_,i)=>({id:`position_${i+1}`,action:values[`action_${i}`],purpose:values[`purpose_${i}`],subject:values[`subject_${i}`],body:requestOnly+'\n\n'+values[`body_${i}`]}));
  return {request_key:key,mode:values.mode,recipient:values.recipient,objective:values.objective,deadline:new Date(values.deadline).toISOString(),
    max_turns:Number(values.max_turns),max_model_calls:Number(values.max_model_calls),max_cost_aed:values.max_cost_aed,
    follow_up_after_minutes:Number(values.follow_up_after_minutes),positions,approved_context:data.context_fingerprint,
    exact_recipient_and_wording_approved:true};
}
