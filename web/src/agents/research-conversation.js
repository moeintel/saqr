import {formatReply, renderMessage} from './conversation.js';
import {renderResearchEvidence} from './research-evidence.js';
import {escapeHtml as e} from '../comparisons/table.js';

function formatResearchReply(turn) {
  if(turn.content?.type!=='research_note'||turn.content.purpose!=='request')return formatReply(turn.reply);
  return String(turn.reply).split(/\n\n/).map(part=>{
    const summary=part.match(/^(Original request|Current request) — ([\s\S]+)$/);
    return summary ? `<p><strong>${e(summary[1])}</strong><br>${e(summary[2])}</p>` : formatReply(part);
  }).join('');
}

// The server owns history. Its positions wrap the native Research result.
function failedReply(turn) {
  if (!turn.case_context_id && turn.error === 'The AI reply could not be read. The request usage is saved.')
    return '<p>The AI reply failed validation. Your message and usage are saved. No retry started.</p><p>To continue, try listing the items together, then give quantities and dates in a separate sentence.</p>';
  if (!turn.case_context_id && /^OpenAI request failed: HTTP 401(?: |$)/.test(turn.error || ''))
    return '<p>OpenAI rejected the API key (401). Check the configured key before sending another message. No retry started.</p>';
  if (turn.error === 'Active or uncertain work occupies the account/shared capacity')
    return '<p>Your message was saved but never sent to AI. Another request held the available capacity. Check Settings → Operations. No retry started.</p>';
  if (/case operating budget|approved specialist chat limit/i.test(turn.error || ''))
    return '<p>AI reply paused by the operating allowance. Review Working limits and Run &amp; usage in the right panel. Your message is saved.</p>';
  return '<p>This reply did not complete. Your message and usage are retained. No retry started.</p>';
}

export function renderResearchHistory(thread, values={}, {phase='all', formId='research-fresh-form'}={}) {
  if (!thread) return '';
  const attachedGoals=new Set((thread.turns||[]).filter(turn=>turn.case_context_id&&turn.intent==='sourcing'&&!turn.reply).map(turn=>turn.message));
  const turns=(thread.turns||[]).filter(turn => !(turn.intent==='sourcing'&&!turn.reply) &&
    !(turn.intent==='sourcing'&&attachedGoals.has(turn.message)) &&
    (phase==='all'||(phase==='before'?!turn.case_context_id:Boolean(turn.case_context_id))));
  const earlier=phase!=='after'&&thread.earlier_before
    ? '<button type="button" class="button button-secondary" data-research-earlier>Earlier messages</button>' : '';
  return earlier+turns.map(turn => {
    const action=turn.id===thread.turns.at(-1)?.id&&turn.intent==='sourcing'&&!thread.case_id
      ? `<div class="chat-actions"><button class="button button-secondary" type="submit" form="${formId}" value="confirm-research-topic" formnovalidate>Continue research</button></div>` : '';
    const review=turn.id===thread.turns.at(-1)?.id&&turn.status==='local'&&turn.content?.type==='research_note'
      &&turn.content.purpose==='allowance'&&thread.case_id&&turn.content.case_id===thread.case_id&&turn.case_context_id===thread.case_id
      ? '<div class="chat-actions"><button type="button" class="button button-secondary" data-goal-action="limits" aria-controls="goal-case-editor" aria-expanded="false">Review working limits</button></div>' : '';
    const structured=turn.case_context_id===thread.case_id&&turn.content?.case_id===thread.case_id
      ?renderResearchEvidence(turn.content,turn.id):'';
    const legacy=turn.status==='local'&&turn.shareable===false&&turn.reply?.length>1500&&/^Source: https:\/\//m.test(turn.reply);
    const reply=turn.reply?(structured|| (legacy
      ? `<section class="research-saved-prose"><button type="button" class="text-button" data-explore-gap="research-legacy-${e(turn.id)}" aria-controls="research-legacy-${e(turn.id)}" aria-expanded="false">Earlier saved comparison <span>Read original reply</span></button><div id="research-legacy-${e(turn.id)}" hidden>${formatReply(turn.reply)}</div></section>`
      : `<div data-reply-prose>${formatResearchReply(turn)}</div>`))+action+review:turn.status==='pending'
      ? '<p>Reply pending. Your message is saved; no second request was sent.</p>'
      : failedReply(turn);
    return renderMessage('research',values,formatReply(turn.message),{buyer:true,key:turn.id+'-buyer'})+
      renderMessage('research',values,reply,{key:turn.id+'-reply',status:turn.status==='failed'?'failed':''});
  }).join('');
}

export function mergeResearchHistory(current, page) {
  if (!current||current.id!==page.id) return page;
  const ids=new Set(current.turns.map(turn=>turn.id));
  return {...current, turns:[...page.turns.filter(turn=>!ids.has(turn.id)),...current.turns], earlier_before:page.earlier_before};
}
