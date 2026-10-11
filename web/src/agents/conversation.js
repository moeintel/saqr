import {replyIdentity} from './personas.js';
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
export function renderPending(label='Preparing your reply',stage='research',values={}) {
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

export const replyWork={brief:'Shaping your brief',research:'Understanding your request',qualification:'Reviewing recorded supplier evidence',outreach:'Preparing supplier wording',comparison:'Reviewing recorded offer facts'};

// These describe existing work, not new methods or delegated authority.
export const agentIdentity={
  brief:{strength:'A clear need, ready for supplier enquiries.',steps:['Your request and missing details','Proposed requirements and brief wording','Your review confirms the saved brief'],boundary:'Suggestions stay separate from confirmed requirements.'},
  research:{strength:'Supplier discovery with evidence you can inspect.',steps:['Review the goal, area and allowance','Search, read useful sources and investigate gaps','Save sourced findings and the next useful action'],boundary:'Supplier statements and availability still need appropriate checks.'},
  qualification:{strength:'Supplier fit checked against your requirements.',steps:['Current confirmed requirements','Recorded supplier evidence and validity','Meets, fails or needs evidence for each condition'],boundary:'Missing evidence stays unknown. You decide any exceptions.'},
  outreach:{strength:'Clear supplier questions and negotiation wording.',steps:['Current case facts and supplier questions','Editable requests, clarifications and replies','Review wording before any permitted send'],boundary:'Drafting sends nothing. Commercial commitments remain yours.'},
  comparison:{strength:'Offers understood, figures checked, conditions visible.',steps:['The supplier’s original offer','Offer terms and independently checked figures','Open conditions and a review for your decision'],boundary:'A recommendation does not award, purchase or accept terms.'},
};
export function renderAgentMethod(stage,{visual=false}={}) {
  const identity=agentIdentity[stage];if(!identity)return '';
  const icons={brief:'<path d="M6 3h9l3 3v15H6zM9 10h6M9 14h6M9 18h4"/>',research:'<circle cx="10" cy="10" r="6"/><path d="m15 15 6 6"/>',qualification:'<path d="m5 12 4 4L20 5M5 21h15"/>',outreach:'<path d="M4 4h16v12H9l-5 4zM8 8h8M8 12h5"/>',comparison:'<path d="M5 3h14v18H5zM8 7h8M8 11h3M8 15h3M15 11v7"/>'};
  const flow=visual?`<div class="agent-method-visual" aria-label="This agent’s method"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">${icons[stage]}</svg><ol>${identity.steps.map((text,i)=>`<li><b>${String(i+1).padStart(2,'0')}</b><span>${e(text)}</span></li>`).join('')}</ol></div>`:'';
  return `<section class="agent-method${visual?' agent-method-workspace':''}"><span class="eyebrow">SAQR SPECIALIST</span><h3>${e(identity.strength)}</h3>${flow}<details id="agent-method-${stage}"><summary>How this agent works</summary>${visual?'':`<ol class="agent-method-flow">${identity.steps.map((step,index)=>`<li><span aria-hidden="true">${String(index+1).padStart(2,'0')}</span>${e(step)}</li>`).join('')}</ol>`}<p class="small-note">AI helps interpret and write. Saved facts and sources support the work; purchasing rules still control actions.</p><p class="small-note">${e(identity.boundary)}</p></details></section>`;
}
