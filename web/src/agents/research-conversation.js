import {formatReply, renderMessage} from './conversation.js';

// The server owns history. Its positions wrap the native Research result.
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
    const reply=turn.reply?`<div data-reply-prose>${formatReply(turn.reply)}</div>`+action:turn.status==='pending'
      ? '<p>Reply pending. Your message is saved; no second request was sent.</p>'
      : /case operating budget|approved specialist chat limit/i.test(turn.error||'')
        ? '<p>AI reply paused by the operating allowance. Review Working limits and Run &amp; usage in the right panel. Your message is saved.</p>'
        : '<p>This reply did not complete. Your message and usage are retained. No retry started.</p>';
    return renderMessage('research',values,formatReply(turn.message),{buyer:true,key:turn.id+'-buyer'})+
      renderMessage('research',values,reply,{key:turn.id+'-reply',status:turn.status==='failed'?'failed':''});
  }).join('');
}

export function mergeResearchHistory(current, page) {
  if (!current||current.id!==page.id) return page;
  const ids=new Set(current.turns.map(turn=>turn.id));
  return {...current, turns:[...page.turns.filter(turn=>!ids.has(turn.id)),...current.turns], earlier_before:page.earlier_before};
}
