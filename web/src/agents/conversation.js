import {quoteControls} from './quote-pair.js';
import {roleLabel,capabilityTabs} from './roles.js';
import {workSymbol,renderSheetNavigation} from './working-sheet.js?v=20261011-icon-placement';
import {badgeConnections} from './badges.js?v=20261011-icon-placement';
import {replyIdentity,buyerIdentity} from './personas.js?v=20261017-command-final';
import {escapeHtml as e} from '../comparisons/table.js?v=20261009-integration-repairs';

// Escaping precedes the small formatting subset: model HTML is never executable.
const inline=text=>e(text).replace(/\*\*([^*\n]+)\*\*/g,'<strong>$1</strong>').replace(/`([^`\n]+)`/g,'<code>$1</code>');
export function formatReply(text) {
  const blocks=[];let tag=null,lines=[];
  const flush=()=>{if(lines.length)blocks.push(tag==='p'?`<p>${lines.join('<br>')}</p>`:`<${tag}>${lines.map(line=>`<li>${line}</li>`).join('')}</${tag}>`);lines=[];tag=null;};
  for(const line of String(text||'').replace(/\r\n?/g,'\n').split('\n')) {
    if(!line.trim()){flush();continue;}
    const item=line.match(/^\s*(?:([-•])|(\d+)[.)])\s+(.*)$/);
    const next=item?(item[2]?'ol':'ul'):'p';
    if(next!==tag)flush();
    tag=next;lines.push(inline(item?item[3]:line.replace(/^#{1,4}\s+/,'')));
  }
  flush();return blocks.join('');
}
// body and metadata are internally rendered HTML; model text must pass through formatReply.
export function renderMessage(stage,values,body,{buyer=false,label='',metadata='',key='',status=''}={}) {
  return `<article class="conversation-turn ${buyer?'buyer-message':'specialist-message'}${status?' message-'+e(status):''}"${key?` data-message-key="${e(key)}"`:''}>${buyer?buyerIdentity(label||'You'):replyIdentity(stage,values,label)}<div class="chat-content"><div class="chat-bubble">${body}</div>${metadata?`<div class="chat-caption">${metadata}</div>`:''}</div></article>`;
}
export function chatAction(label, attributes, primary=false) {
  return `<button type="button" class="button ${primary?'button-primary':'button-secondary'}" ${attributes}>${e(label)}</button>`;
}
// Action rows point to existing UI controls. Opening a choice cannot grant approval.
export function renderChatChoices(label, choices) {
  return `<section class="chat-choice-card" aria-label="${e(label)}"><h3>${e(label)}</h3>${choices.map(({title,detail,attributes,href=''})=>{
    const content=`<span><strong>${e(title)}</strong><small>${e(detail)}</small></span><span aria-hidden="true">→</span>`;
    return href?`<a href="${e(href)}" ${attributes}>${content}</a>`:`<button type="button" ${attributes}>${content}</button>`;
  }).join('')}</section>`;
}
export const chatWork = (label='Work & sources') => chatAction(label,'data-chat-work');
export const chatWorkBack = '<button type="button" class="button button-secondary" data-chat-back>← Back to chat</button>';
export function renderPending(label=replyWork,stage='research',values={}) {
  const routine=/^(Replying…|Preparing a reply)$/.test(label);
  return `<article class="conversation-turn specialist-message agent-thinking" role="status" aria-live="polite">${replyIdentity(stage,values)}<div class="chat-content"><div class="chat-bubble agent-typing"><span class="typing-dots" aria-hidden="true"><i></i><i></i><i></i></span>${routine?`<span class="sr-only">${e(label)}</span>`:''}</div>${routine?'':`<div class="chat-caption">${e(label)}</div>`}</div></article>`;
}
export function renderChatInput({id,placeholder,disabled=false,sendDisabled=disabled,value='',minLength=3,maxLength=4000,sendLabel='Send message'}) {
  return `<div class="chat-input-shell"><textarea id="${e(id)}" name="message" required minlength="${minLength}" maxlength="${maxLength}" rows="1" placeholder="${e(placeholder)}" ${disabled?'disabled':''}>${e(value)}</textarea><button class="chat-send" type="submit" aria-label="${e(sendLabel)}" title="${e(sendDisabled?'Resolve AI setup before sending':sendLabel)}" ${disabled||sendDisabled?'disabled':''}><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5m-6 6 6-6 6 6"/></svg></button></div>`;
}

export function renderAssistanceStatus(status) {
  if(status?.can_send)return `<div class="ai-assistance-status is-checked"><span title="Local setup checks passed. Availability, current permission and allowance are checked again when you send.">${e(status.label)}</span><button type="button" class="text-button" data-ai-setup>Review AI setup</button></div>`;
  const first=status?.blockers?.[0];
  return `<div class="ai-assistance-status" role="status"><strong>${e(first?.title||'AI status needs checking')}</strong><p>${e(first?.detail||'Check this case’s AI setup before sending. You can keep writing your draft.')}</p><button type="button" class="text-button" data-ai-setup>Review AI setup${status?.blockers?.length>1?` · ${status.blockers.length} items`:''}</button><small>Your draft stays here. Checking setup sends nothing.</small></div>`;
}

// Keep historical error records exact; translate known setup failures for the reader.
export function conversationFailure(turn) {
  const error=String(turn.error||''),notSent=turn.model?.not_sent===true;
  if(error.includes('SAQR_MODEL_INPUT_AED_PER_MILLION')||error.includes('SAQR_MODEL_OUTPUT_AED_PER_MILLION'))return 'AI prices were missing when this message was submitted. '+(notSent?'Your message is saved; no request was sent to the AI service.':'Your message and recorded usage are saved. Check the saved outcome before trying again.');
  if(error.includes('No current permission names this case data'))return notSent?'This case did not have current approval for the receiving AI service. Your message is saved; no request was sent.':'Current AI data permission did not permit publication of this reply. Your message and recorded usage are saved; no retry was started.';
  if(error.includes('reply cited an unavailable source'))return 'The answer’s source references did not pass validation, so it was withheld. Your message and usage are saved; no case facts changed.';
  if(error.includes('draining'))return 'AI work was paused when this message was submitted. Your message is saved.';
  return `Reply unavailable. ${notSent?'The request was not sent.':'Check saved usage before retrying; an unanswered request may still have a charge.'} Your message is saved.`;
}
export function renderConversationHelp(id, description='Your messages stay with this case. Enter sends; Shift+Enter adds a line. Suggestions remain separate from confirmed case decisions.') {
  return `<span class="saved-search-help agent-context-help"><button type="button" class="agent-help-trigger" aria-label="About this conversation" aria-describedby="${id}">i</button><span id="${id}" class="saved-search-hint" role="tooltip">${e(description)}</span></span>`;
}

export function renderSpecialistChatFrame(chat, details) {
  return `<div class="agent-focus-layout unified-chat-layout explore-chat-layout texting-conversation">${chat}${details}</div>`;
}

export function renderSpecialistCaseNavigation(stage, data = null, health = {}) {
  const disabled = data ? '' : 'disabled';
  const briefDetails = stage === 'brief' && data
    ? '<button type="button" class="button button-secondary" data-goal-action="details" aria-controls="goal-case-editor">Case details</button>'
    : `<button type="button" class="button button-secondary" data-view="desk" ${disabled}>Case overview</button>`;
  const coverage = data?.documents?.length && health?.document_coverage_version === 2;
  return `<div class="explore-case-nav">
    ${data && stage!=='research' ? `<h2 id="agent-heading" class="sr-only" tabindex="-1">${e(roleLabel(stage))}</h2>` : ''}
    ${capabilityTabs(stage,{caseId:data?.id})}
    <nav class="explore-case-actions" aria-label="Case actions">
      ${briefDetails}
      <button type="button" class="button button-secondary" data-goal-action="requirements" ${disabled}>Review the brief</button>
      ${coverage ? '<button type="button" class="button button-secondary" data-goal-action="coverage">Review document text</button>' : ''}
    </nav>
  </div>`;
}

export function renderCaseLimitsLink(data, {tab = false} = {}) {
  if (!data) return '<p class="small-note">Save a case to set its working limits.</p>';
  const target = data.goal_first
    ? 'data-goal-action="limits" aria-controls="goal-case-editor" aria-expanded="false"'
    : 'data-view="authority"';
  return `<button id="specialist-case-limits" type="button" class="${tab ? 'side-limits-tab' : 'text-button specialist-case-limits'}" ${target}>Working limits</button>`;
}

export function renderSpecialistChatDetails(body) {
  return `<aside class="agent-work-column agent-sheet" data-chat-side-panel aria-label="Case work" tabindex="0">
    <div class="sheet-viewport specialist-chat-details">${body}</div>
  </aside>`;
}

export function renderConversationHeading(stage, action='', title=null, {caseHeading=false, subtitle='', shared=false}={}) {
  const id=`${stage}-conversation-help`;
  if (shared) return `<header class="agent-conversation-head explore-chat-head specialist-chat-head">
    <h3>${e(roleLabel(stage))} chat</h3><p class="explore-chat-context">${e(subtitle)}</p>
    ${renderConversationHelp(id)}${action}
  </header>`;
  const heading=caseHeading
    ? `<div><h2 id="agent-heading" tabindex="-1"><span id="research-chat-title">${e(title)}</span></h2>${subtitle?`<span class="explore-chat-context">${e(subtitle)}</span>`:''}</div>`
    : title===null?`<h3>${e(roleLabel(stage))} chat</h3>`:`<div><span>Explore / Research</span><h3 id="research-chat-title">${e(title)}</h3></div>`;
  return `<header class="agent-conversation-head${title===null?'':' explore-chat-head'}">${heading}${renderConversationHelp(id)}${action}</header>`;
}
export function sizeChatInput(input) {
  if(!input?.matches?.('.chat-input-shell textarea'))return;
  input.style.height='auto';
  input.style.height=`${Math.min(input.scrollHeight,132)}px`;
}
// Move an admitted message out of the composer before waiting for the server.
// A failed save can restore it, but never replace a newer unsent draft.
export function takeChatDraft(form, message) {
  const field=form?.elements?.message||form?.elements?.description;
  const value=field?.value;
  const cleared=typeof value==='string'&&value.trim()===message.trim();
  if(cleared){field.value='';sizeChatInput(field);delete form.dataset.unsaved;}
  return {field,value,cleared};
}
export function restoreChatDraft(draft, form) {
  if(!draft?.cleared||!draft.field?.isConnected||draft.field.value)return false;
  draft.field.value=draft.value;sizeChatInput(draft.field);form.dataset.unsaved='true';
  return true;
}

// Reveal only validated reply prose. Native cards, source controls and saved
// history remain intact; no tokens from an unvalidated response are published.
export function revealReply(prose, {onProgress=()=>{}}={}) {
  const doc=prose?.ownerDocument, view=doc?.defaultView;
  if(!prose||!view?.requestAnimationFrame||doc.documentElement.classList.contains('reduced-motion')||view.matchMedia?.('(prefers-reduced-motion: reduce)').matches)return;
  const walker=doc.createTreeWalker(prose,4),parts=[];
  for(let node=walker.nextNode();node;node=walker.nextNode())parts.push({node,chars:Array.from(node.data)});
  const length=parts.reduce((sum,part)=>sum+part.chars.length,0);
  if(!length)return;
  const duration=Math.min(1800,Math.max(250,length*5));let start;
  const draw=count=>{for(const part of parts){const take=Math.min(count,part.chars.length);part.node.data=part.chars.slice(0,take).join('');count-=take;}};
  draw(0);prose.setAttribute('aria-busy','true');prose.dataset.revealing='true';onProgress();
  const finish=()=>{draw(length);prose.removeAttribute('aria-busy');delete prose.dataset.revealing;onProgress();};
  const frame=time=>{
    if(!prose.isConnected){finish();return;}
    start??=time;
    const count=Math.min(length,Math.max(1,Math.ceil(length*(time-start)/duration)));
    draw(count);onProgress();
    if(count===length){finish();return;}
    view.requestAnimationFrame(frame);
  };
  view.requestAnimationFrame(frame);
}
// A refresh must never replay the saved history's entrance animation.
export function markMessageArrivals(pane,previous=null) {
  if(!pane)return null;
  const messages=[...pane.querySelectorAll('[data-message-key]')];
  const keys=new Set(messages.map(node=>node.dataset.messageKey));
  if(previous)messages.forEach(node=>{if(!previous.has(node.dataset.messageKey)&&!node.classList?.contains('buyer-message')){
    node.dataset.messageArrival='true';
    let following=pane.scrollHeight-pane.scrollTop-pane.clientHeight<64,programmaticTop=pane.scrollTop,first=true;
    revealReply(node.querySelector?.('[data-reply-prose]'),{onProgress:()=>{
      if(!first&&Math.abs(pane.scrollTop-programmaticTop)>2)following=false;
      first=false;
      if(following){pane.scrollTop=pane.scrollHeight;programmaticTop=pane.scrollTop;}
    }});
  }});
  return keys;
}
// Only conversation composers use Enter-to-send; other document fields remain multiline.
export function sendOnEnter(event, busy=false) {
  if(event.key!=='Enter'||event.shiftKey||event.ctrlKey||event.metaKey||event.altKey||event.isComposing||event.keyCode===229)return false;
  const input=event.target,form=input?.form;
  if(input?.tagName!=='TEXTAREA'||!['agent-direct-form','agent-conversation-form','research-prepare-form','goal-start-form','goal-chat-form','research-chat-reply','research-fresh-form'].includes(form?.id))return false;
  event.preventDefault();
  if(form.elements?.files?.files?.length && form.querySelector('[data-quote-files]')) {
    if(!busy&&!event.repeat)form.requestSubmit();
    return true;
  }
  const button=form.querySelector('button[type="submit"]');
  if(busy||event.repeat||input.disabled||!button||button.disabled)return false;
  if(!form.reportValidity())return false;
  form.requestSubmit(button);return true;
}

// A chat request may be a question, not the specialist’s main task. No inferred intent.
export const replyWork='Preparing a reply';

// These describe existing work, not new methods or delegated authority.
export const agentIdentity={
  brief:{strength:'A clear need, ready for supplier enquiries.',steps:['Your request and missing details','Proposed requirements and brief wording','Your review confirms the saved brief'],boundary:'Suggestions stay separate from confirmed requirements.'},
  research:{strength:'Supplier discovery with a map of saved evidence and open questions beside the chat.',steps:['Review the goal, area and allowance','Search, read useful sources and investigate gaps','Save sourced findings and the next useful action'],boundary:'Supplier statements and availability still need appropriate checks.'},
  qualification:{strength:'Supplier fit checked against your requirements.',steps:['Current confirmed requirements','Recorded supplier evidence and validity','Meets, fails or needs evidence for each condition'],boundary:'Missing evidence stays unknown. You decide any exceptions.'},
  outreach:{strength:'Clear supplier questions and negotiation wording.',steps:['Current case facts and supplier questions','Editable requests, clarifications and replies','Review wording before any permitted send'],boundary:'Drafting sends nothing. Commercial commitments remain yours.'},
  comparison:{strength:'Offers understood, figures checked, conditions visible.',steps:['The supplier’s original offer','Offer terms and independently checked figures','Open conditions and a review for your decision'],boundary:'A recommendation does not award, purchase or accept terms.'},
};
// Concise display copy; detailed Market Research methods remain in the shared Settings guide.
const architectureRows={
  "brief": [
    [
      "Understand the need",
      "Keep what you said separate from assumptions and missing details.",
      "The shared Model Service interprets your saved request. Code checks the structure of its proposed brief."
    ],
    [
      "Review the requirements",
      "Check quantities, dates and must-have conditions, then save your decision.",
      "Saving creates a new requirements version. A chat reply cannot confirm or change these requirements."
    ],
    [
      "Keep later work current",
      "Supplier checks must follow the requirements you last confirmed.",
      "Saved versions and case-context checks identify outdated assessments. Earlier answers remain traceable."
    ]
  ],
  "research": [
    [
      "Describe the goal",
      "Choose what you need to learn: market options, suppliers or a specific company.",
      "Model Service interprets the request; code saves the original wording and proposed fields in the same case. Assumptions stay unconfirmed."
    ],
    [
      "Review the starting point",
      "Check the area, important questions and research allowance.",
      "Code selects permitted current records and relevant category guidance. AI proposes questions; software checks allowed actions. Guidance cannot change requirements."
    ],
    [
      "Investigate and adapt",
      "Search, read useful pages and revisit questions when evidence changes.",
      "AI proposes the next action. Code checks access and versions, reserves usage and saves a checkpoint. Saved passages use SQLite FTS5/BM25; selected pages use HTTPX/Trafilatura."
    ],
    [
      "Review the findings",
      "See supported answers, supplier statements and unresolved questions separately.",
      "Code reuses the accumulated finish draft. A separate fresh context through the same Model Service checks every material final statement against exact evidence before readiness or handoff. Text support does not establish independent truth or supplier qualification."
    ],
    [
      "Continue or hand over",
      "Ask a follow-up or send selected findings to the next specialist.",
      "The same case keeps evidence, versions and cumulative usage. Changed requirements prompt reassessment; supplier questions use the existing Outreach handoff."
    ]
  ],
  "qualification": [
    [
      "Select the evidence",
      "Match each requirement to the relevant supplier evidence.",
      "The workflow selects saved evidence and quotations. A changed case context marks earlier checks as outdated."
    ],
    [
      "Apply the requirement rules",
      "See which conditions are met, failed or still need evidence.",
      "Deterministic rules check exact matches, limits, inclusion and yes/no conditions. A chat model cannot override these results."
    ],
    [
      "Review the gaps",
      "Inspect sources and decide what to do about unresolved conditions.",
      "Saved check results retain their evidence references. A conversation cannot approve a supplier."
    ]
  ],
  "outreach": [
    [
      "Prepare the wording",
      "Use the confirmed brief and the supplier’s unanswered terms.",
      "Model Service proposes editable wording using current case facts, versions and saved evidence."
    ],
    [
      "Check permission",
      "Separate drafting from sending and commercial commitments.",
      "Software checks recipients, permitted actions, follow-ups and negotiation limits. Context concerns can trigger an ACC intervention."
    ],
    [
      "Keep correspondence together",
      "Retain the message, reply and unresolved conditions in this case.",
      "The mailbox adapter records permitted sends and their outcome. The current test mailbox does not deliver to suppliers."
    ]
  ],
  "comparison": [
    [
      "Read the original offer",
      "Separate quoted terms, buyer assumptions and missing information.",
      "Document extraction and Model Service structure the offer with source locations. Code validates the result before saving."
    ],
    [
      "Check the figures",
      "Identify exclusions, duplicated costs and unsupported conditions.",
      "Deterministic code recalculates line values and totals, then checks applicable conditions. Chat text cannot set approved figures."
    ],
    [
      "Prepare your decision",
      "Compare supported terms and keep unresolved conditions visible.",
      "The comparison uses current requirements, evidence and recorded quotations. It cannot award, purchase, pay or sign."
    ]
  ]
};
const workIcons={get file(){return workSymbol('sources');},get plug(){return workSymbol('connection');},get shield(){return workSymbol('authority');},get search(){return workSymbol('inspect');},get settings(){return workSymbol('setup');},arrow:'<span aria-hidden="true">→</span>'};
export function renderAgentMethod(stage,{visual=false}={}) {
 const identity=agentIdentity[stage];if(!identity)return '';
 return `<section id="agent-method-${stage}" data-agent-stage="${stage}" class="agent-method${visual?' agent-method-workspace':''}"><header class="agent-section-heading"><span class="agent-overline">Purpose &amp; method</span><h3>${workSymbol('method')}How it works</h3><p>${e(identity.strength)}</p></header><figure class="agent-architecture"><figcaption>Shared technical architecture</figcaption><div class="agent-method-path"><span><strong>Case &amp; evidence</strong><small>Current records</small></span><i aria-hidden="true">→</i><span><strong>Model Service</strong><small>AI proposes</small></span><i aria-hidden="true">→</i><span><strong>Code checks</strong><small>Access &amp; limits</small></span></div><div class="agent-method-return">Context checked · ACC when needed · outcomes saved to the same case</div></figure><ol class="agent-architecture-steps">${architectureRows[stage].map(([title,business,technical],index)=>`<li><div class="agent-business-step"><span class="agent-step-number">${String(index+1).padStart(2,'0')}</span><h4>${e(title)}</h4><p>${e(business)}</p></div><div class="agent-system-copy"><span>How Saqr does it</span><p>${e(technical)}</p></div></li>`).join('')}</ol><p class="agent-method-boundary">${e(identity.boundary)}</p><p class="agent-method-note">AI handles language and reasoning. Software checks access and allowance before a request and validates actions before execution. This diagram describes the shared pattern, not a fixed sequence of tool calls.</p><p class="agent-method-source">Fall 2026 Final Proposal · Current implementation guide · Local checks do not establish live quality.</p></section>`;
}
export function renderAgentSetup(data,stage,health={},controls='') {
 const connections=badgeConnections(health,stage);
 const keys=stage==='research'?['model','search']:stage==='outreach'?['model','mailbox']:['model'];
 const actions=data.mandate?.allowed_actions||[];
 const mode=data.status==='stopped'?'Work stopped':stage==='outreach'&&actions.some(a=>['sandbox_send','clarify_terms','follow_up','request_revision'].includes(a))?'Routine actions within case limits':'Prepare and review';
 const purpose=data.status==='stopped'?'Saved records remain available. No sourcing work is running.':stage==='research'?'Research stays within your reviewed goal and allowance.':stage==='outreach'?'Wording stays a draft until a permitted send is confirmed.':'The agent prepares suggestions. You confirm changes.';
 const detail={model:'Shared Model Service',search:connections.search.scope|| (connections.search.short==='Web'?'Find new public sources':'Search retained records'),mailbox:health.mailbox==='sandbox'?'Local test messages only':'Supplier correspondence'};
 return `<section id="agent-setup-controls" class="agent-setup-section" aria-label="Agent setup and working limits"><header class="agent-section-heading"><span class="agent-overline">This case</span><h3>${workSymbol('setup')}Agent setup</h3><p>Working limits and the connections this agent uses.</p></header><div class="agent-setup-permissions"><span class="agent-setup-icon">${workIcons.shield}</span><div><span class="agent-setup-label">Working level</span><strong>${mode}</strong><p>${purpose}</p></div><button type="button" class="agent-small-action" data-view="authority" aria-label="Review case permissions">Review ${workIcons.arrow}</button></div><p class="agent-setup-authority">Purchases, awards, payments and signatures stay with you.</p><div class="agent-setup-connections"><header><h4>Connections</h4><button type="button" class="agent-small-action" data-action="research-connections" aria-label="Configure connections">Configure ${workIcons.settings}</button></header><ul>${keys.map(key=>{const c=connections[key];return `<li><span class="agent-setup-icon">${workIcons[key==='model'?'plug':key==='search'?'search':'file']}</span><span><strong>${e(c.title)}</strong><small>${e(detail[key])}</small></span><span class="agent-connection-state" data-setup-state="${c.tone}" title="${e(c.text)}"><i aria-hidden="true"></i>${e(c.state)}</span></li>`;}).join('')}</ul><p class="agent-setup-note">Configured means setup is recorded. Availability is checked when used.</p></div>${controls}</section>`;
}

export function renderWorkNavigation(stage) {
 return renderSheetNavigation(stage);
}

// Pre-case chat sends only typed messages. Native case actions remain explicit.
export function specialistChatEntry(stage, {allowAttachments=false}={}) {
  const name = roleLabel(stage);
  const input = renderChatInput({id:'agent-start-message', placeholder:`Message ${name}…`, minLength:2,
    maxLength:10000, sendLabel:'Reply with AI'});
  return `
    <div class="conversation-messages specialist-entry-messages" data-specialist-transcript aria-live="polite" aria-relevant="additions" hidden></div>
    <div class="agent-composer-dock"><form id="agent-direct-form" data-agent="${e(stage)}" data-specialist-entry class="agent-form agent-composer">
      <label for="agent-start-message" class="sr-only">Message ${e(name)}</label>
      ${input.replace('name="message"', 'name="description"')}
      <div class="specialist-entry-tools">
        <span class="small-note" data-chat-note>Send shares recent chat messages with the configured AI service.</span>
        ${stage==='comparison' ? quoteControls(null,allowAttachments) : allowAttachments ? attachmentTools() : ''}
        <button class="text-button" name="mode" value="case" type="submit">Save as a task</button>
      </div>
      <p class="form-error" role="alert" hidden></p>
    </form></div>`;
}

export function attachmentTools() {
  return '<label class="goal-file-label">Attach to task<input name="files" type="file" multiple aria-label="Optional sourcing documents"></label><span class="small-note">Saved before AI</span><span data-agent-files aria-live="polite"></span>';
}
