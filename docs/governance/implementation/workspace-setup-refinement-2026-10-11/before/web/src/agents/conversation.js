import {badgeConnections} from './badges.js?v=20261011-conversation-lobby';
import {researchArchitectureRows} from './market-research-explanation.js?v=20261011-conversation-lobby';
import {replyIdentity} from './personas.js?v=20261011-conversation-lobby';
import {escapeHtml as e} from '../comparisons/table.js?v=20261009-integration-repairs';

// Escaping precedes the small formatting subset: model HTML is never executable.
const inline=text=>e(text).replace(/\*\*([^*\n]+)\*\*/g,'<strong>$1</strong>').replace(/`([^`\n]+)`/g,'<code>$1</code>');
export function formatReply(text) {
  return String(text||'').split(/\n\s*\n/).map(block=>{
    const lines=block.split('\n');
    if(lines.every(line=>/^\s*(?:[-•]|\d+[.)])\s+/.test(line))) {
      const tag=/^\s*\d+[.)]\s+/.test(lines[0])?'ol':'ul';
      return `<${tag}>${lines.map(line=>`<li>${inline(line.replace(/^\s*(?:[-•]|\d+[.)])\s+/,''))}</li>`).join('')}</${tag}>`;
    }
    return `<p>${lines.map(line=>inline(line.replace(/^#{1,4}\s+/,''))).join('<br>')}</p>`;
  }).join('');
}
export function renderPending(label=replyWork,stage='research',values={}) {
  return `<div class="agent-thinking" role="status" aria-live="polite">${replyIdentity(stage,values)}<div class="agent-typing"><span class="typing-dots" aria-hidden="true"><i></i><i></i><i></i></span><strong>${e(label)}</strong></div></div>`;
}
// Only conversation composers use Enter-to-send; other document fields remain multiline.
export function sendOnEnter(event, busy=false) {
  if(event.key!=='Enter'||event.shiftKey||event.ctrlKey||event.metaKey||event.altKey||event.isComposing||event.keyCode===229)return false;
  const input=event.target,form=input?.form;
  if(input?.tagName!=='TEXTAREA'||!['agent-direct-form','agent-conversation-form','research-prepare-form'].includes(form?.id))return false;
  event.preventDefault();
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
  research:{strength:'Supplier discovery with evidence you can inspect.',steps:['Review the goal, area and allowance','Search, read useful sources and investigate gaps','Save sourced findings and the next useful action'],boundary:'Supplier statements and availability still need appropriate checks.'},
  qualification:{strength:'Supplier fit checked against your requirements.',steps:['Current confirmed requirements','Recorded supplier evidence and validity','Meets, fails or needs evidence for each condition'],boundary:'Missing evidence stays unknown. You decide any exceptions.'},
  outreach:{strength:'Clear supplier questions and negotiation wording.',steps:['Current case facts and supplier questions','Editable requests, clarifications and replies','Review wording before any permitted send'],boundary:'Drafting sends nothing. Commercial commitments remain yours.'},
  comparison:{strength:'Offers understood, figures checked, conditions visible.',steps:['The supplier’s original offer','Offer terms and independently checked figures','Open conditions and a review for your decision'],boundary:'A recommendation does not award, purchase or accept terms.'},
};
const architectureRows={
 brief:[['Understand the need','Separate what the buyer said from assumptions and missing details.','The shared Model Service interprets the saved request and recent conversation. Structured brief proposals are validated before display.'],['Review the purchasing brief','Check quantities, dates and must-have conditions before confirming them.','The requirements editor saves a new requirement version through the existing API. Conversation replies cannot update it.'],['Keep work current','Later checks must use the current confirmed requirements.','Case fingerprints and versions identify outdated evidence and assessments. Buyer answers and previous versions remain traceable.']],
 qualification:[['Select current evidence','Match the supplier and source to each confirmed requirement.','The qualification workflow selects supported values from saved evidence and quotations. Changed case fingerprints invalidate earlier checks.'],['Apply the requirement rules','A must-have failure blocks fit; absent support stays unknown.','Deterministic equals, at-most, at-least, contains and boolean rules return pass, fail or unknown. The chat model cannot override these results.'],['Review gaps and exceptions','Inspect the source and decide how an unresolved condition should be handled.','Saved gate rows retain evidence references. The buyer controls exceptions; a conversation does not approve a supplier.']],
 outreach:[['Prepare the supplier question','Use the confirmed brief, current supplier and unanswered terms.','The shared Model Service proposes editable wording. Saved evidence and versioned case context ground the request.'],['Check permission before action','Drafting is separate from sending or negotiating a commitment.','Workflow checks the current mandate, permitted recipient, action type, follow-up and negotiation limits; context assessment can trigger ACC intervention.'],['Send only through the permitted connection','Keep the correspondence, reply and unresolved conditions together.','The configured mailbox adapter handles permitted sends and records the outcome. The current sandbox does not deliver to real suppliers.']],
 comparison:[['Read the original offer','Separate supplier statements from buyer assumptions and missing terms.','Document extraction and the shared Model Service structure offer terms with source locations. Model output is validated before a review is saved.'],['Check figures and conditions','Identify exclusions, overlaps and unsupported commercial conditions.','Deterministic commercial code recalculates line values, totals and applicable condition checks. Conversation text cannot set approved figures.'],['Prepare the buyer decision','Use comparable evidence only when suitable; keep unresolved conditions visible.','The existing comparison uses current requirements, supported evidence and recorded quotations. Recommendations do not award, purchase, pay or sign.']],
};
export function renderAgentMethod(stage,{visual=false}={}) {
 const identity=agentIdentity[stage];if(!identity)return '';
 const rows=stage==='research'?researchArchitectureRows.map(row=>[row[0],row[1],row[2]]):architectureRows[stage];
 return `<section class="agent-method${visual?' agent-method-workspace':''}"><h3>How this agent works</h3><p class="small-note">${e(identity.strength)}</p><details id="agent-method-${stage}"><summary>Business checks &amp; technical architecture</summary><div class="agent-architecture-cycle" aria-label="Shared system architecture"><span>Saved case &amp; evidence</span><i aria-hidden="true">↓</i><span>Software · scope, access &amp; allowance</span><i aria-hidden="true">↓</i><span>Model Service · interpret &amp; propose</span><i aria-hidden="true">↓</i><span>Software · validate, check &amp; save</span><i aria-hidden="true">↺</i><span>Buyer review &amp; next permitted action</span></div><ol class="agent-architecture-steps">${rows.map(([title,business,technical],index)=>`<li><h4><b>${String(index+1).padStart(2,'0')}</b>${e(title.replace(/^\d+\. /,''))}</h4><dl><div><dt>Business check</dt><dd>${e(business)}</dd></div><div><dt>Technical method</dt><dd>${e(technical)}</dd></div></dl></li>`).join('')}</ol><p class="small-note">${e(identity.boundary)}</p><p class="small-note">Locked Master Proposal v1.6 · shared Model Service, case versions, ACC when an intervention is needed, controlled actions and buyer authority. Local checks do not establish live quality.</p></details></section>`;
}
export function renderAgentSetup(data,stage,health={},controls='') {
 const connections=badgeConnections(health);
 const keys=stage==='research'?['model','search']:stage==='outreach'?['model','mailbox']:['model'];
 const actions=data.mandate?.allowed_actions||[];
 const mode=data.status==='stopped'?'Work stopped':stage==='outreach'&&actions.some(a=>['sandbox_send','clarify_terms','follow_up','request_revision'].includes(a))?'Routine actions within case limits':'Prepare and review';
 return `<section id="agent-setup-controls" class="agent-setup-section" aria-label="Agent setup and working limits"><header><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true"><path d="M4 5h12M4 10h12M4 15h12M7 3v4M13 8v4M9 13v4"/></svg><h3>Agent setup</h3></header><div class="agent-setup-limit"><span>Working level</span><strong>${mode}</strong></div><p class="small-note">Purchases, awards, payments and signatures stay with you.</p><button type="button" class="text-button" data-view="authority">Review case permissions →</button><div class="agent-setup-connections"><h4>Connections</h4>${keys.map(key=>{const c=connections[key];return `<div class="agent-setup-connection"><span>${e(c.title)}</span><span class="agent-connection-state" data-setup-state="${c.tone}" title="${e(c.text)}"><i aria-hidden="true"></i>${e(c.state)}</span></div>`;}).join('')}<p class="small-note">Setup status is shown here. Availability is checked when used.${stage==='outreach'?' The mailbox currently records local test messages.':''}</p><button type="button" class="text-button" data-action="research-connections">Manage connections →</button></div>${controls}</section>`;
}

export function renderWorkNavigation(stage) {
 const research=stage==='research';
 const sections=[[research?'research-current-work':'agent-current-work','Work'],['agent-setup-controls','Setup'],[`agent-method-${stage}`,'How it works'],[research?'research-saved-tools':'agent-work-record','Saved']];
 return `<nav class="agent-work-navigation" aria-label="Workspace sections">${sections.map(([id,label])=>`<button type="button" data-agent-section="${id}">${label}</button>`).join('')}</nav>`;
}
