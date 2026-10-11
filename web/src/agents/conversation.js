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
export function renderPending(label='Preparing your reply') {
  return `<div class="agent-thinking" role="status"><i class="agent-request-orbit" aria-hidden="true"></i><div><strong>${e(label)}</strong><span>Waiting for the current request. You can review the saved conversation.</span></div></div>`;
}
export const replyWork={brief:'Shaping your brief',research:'Understanding your request',qualification:'Reviewing recorded supplier evidence',outreach:'Preparing supplier wording',comparison:'Reviewing recorded offer facts'};

// These describe existing work, not new methods or delegated authority.
export const agentIdentity={
  brief:{strength:'A clear need, ready for supplier enquiries.',steps:['Your request and missing details','Proposed requirements and brief wording','Your review confirms the saved brief'],boundary:'Suggestions stay separate from confirmed requirements.'},
  research:{strength:'Supplier discovery with evidence you can inspect.',steps:['Review the goal, area and allowance','Search, read useful sources and investigate gaps','Save sourced findings and the next useful action'],boundary:'Supplier statements and availability still need appropriate checks.'},
  qualification:{strength:'Supplier fit checked against your requirements.',steps:['Current confirmed requirements','Recorded supplier evidence and validity','Meets, fails or needs evidence for each condition'],boundary:'Missing evidence stays unknown. You decide any exceptions.'},
  outreach:{strength:'Clear supplier questions and negotiation wording.',steps:['Current case facts and supplier questions','Editable requests, clarifications and replies','Separate reviewed sending within the saved authority'],boundary:'Drafting sends nothing. Commercial commitments remain yours.'},
  comparison:{strength:'Offers understood, figures checked, conditions visible.',steps:['The supplier’s original offer','Extracted terms and code-checked figures','Open conditions and a review for your decision'],boundary:'A recommendation does not award, purchase or accept terms.'},
};
export function renderAgentMethod(stage) {
  const identity=agentIdentity[stage];if(!identity)return '';
  return `<section class="agent-method"><span class="eyebrow">SAQR SPECIALIST</span><h3>${e(identity.strength)}</h3><details id="agent-method-${stage}"><summary>How this agent works</summary><ol class="agent-method-flow">${identity.steps.map((step,index)=>`<li><span aria-hidden="true">${String(index+1).padStart(2,'0')}</span>${e(step)}</li>`).join('')}</ol><p class="small-note">Language help uses the shared Model Service. Saved case facts, evidence and controls remain the basis for actions.</p><p class="small-note">${e(identity.boundary)}</p></details></section>`;
}
