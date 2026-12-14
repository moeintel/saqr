import { escapeHtml as e } from '../comparisons/table.js';
import { renderChatInput, renderMessage } from './conversation.js';

export function deliveryAreaUndecided(message) {
  const answer = message.toLowerCase().trim().replace(/[’']/g, '').replace(/[.!?]+$/, '');
  return /^(?:idk(?: yet)?|i (?:do not|dont) know(?: yet)?|(?:i(?: am|m) )?not sure(?: yet)?|(?:still )?undecided|(?:delivery (?:city|area|location) )?(?:(?:is|isnt|is not) )?(?:not set|not decided|unknown)(?: yet)?|no (?:city|area|location) yet|tbd)$/.test(answer);
}

export function researchVisibleTurns(conversation) {
  return conversation.filter((turn, index) => {
    const scope = candidate => candidate?.role === 'buyer' &&
      candidate.text.startsWith('Saqr discovery scope: check suppliers in ');
    return !scope(turn) &&
      !(turn.role !== 'buyer' && turn.text === 'Where should the suppliers deliver?' &&
        scope(conversation[index + 1]));
  });
}

export function researchChatTurns(chat, values) {
  if (Array.isArray(chat.conversation)) {
    return researchVisibleTurns(chat.conversation).map(({role,text}, index) => renderMessage('research', values,
      '<p>'+e(text)+'</p>', {buyer:role==='buyer', key:'explore-intake-'+index})).join('');
  }
  const question = renderMessage('research', values, '<p>Where should the suppliers deliver?</p>',
    {key:'explore-delivery-question'});
  return renderMessage('research', values, '<p>'+e(chat.original)+'</p>', {buyer:true,key:'explore-original'})
    + (!chat.area || chat.reply ? question : '')
    + (chat.reply ? renderMessage('research', values, '<p>'+e(chat.reply)+'</p>',
        {buyer:true,key:'explore-delivery-answer'}) : '');
}

export function renderResearchApproval(chat, values, stopped) {
  if (stopped || Object.keys(chat.pending_details || {}).length || chat.awaiting_event_date) return '';
  const sources = {
    public:'Saved pages in the approved public supplier index.',
    case:'Permitted evidence in this case.',
    private:'Permitted records in your supplier directory.',
    saved:chat.purchase?'Saved cases, your supplier directory and matching pages in the public index.':'Saved cases and your supplier directory.',
    all:'Permitted saved cases, supplier records and matching pages in the public index.',
  };
  const scope = chat.public_scope;
  const publicGap = scope && !chat.purchase && ['saved','all'].includes(chat.source_mode);
  if (chat.can_check_saved || (chat.area && chat.index_only && !chat.blockers.length)) return renderMessage('research',values,`<form id="research-chat-approval" class="explore-chat-approval explore-approval-card">
    <h3>Check saved records in ${e(chat.area)}?</h3>
    <p>I’ll check saved cases and the supplier directory first. This uses no AI or online requests.</p>
    <input type="hidden" name="basis" value="${e(chat.basis)}">
    <input type="hidden" name="saved_records_only" value="on">
    <button type="submit" class="button button-primary">Check saved records</button>
    <p class="form-error" role="alert" hidden></p>
  </form>`,{key:'explore-approval',status:'approval'});
  if (chat.area && !chat.blockers.length) return renderMessage('research',values,`<form id="research-chat-approval" class="explore-chat-approval explore-approval-card">
      <h3>${publicGap?'Check saved records':'Search for suppliers'} in ${e(chat.area)}?</h3>
      <p>I’ll look for ${chat.purchase?e(chat.purchase.toLowerCase()):'matches for your request'} and check the evidence.</p>
      <dl class="explore-approval-plan">
        <div><dt>Where</dt><dd>${sources[chat.source_mode]||sources.saved}${publicGap?` <span class="explore-scope-note">Public search is unavailable for this request. The index covers ${e(scope.purchase.toLowerCase())} in ${e(scope.area)} only.</span>`:''}</dd></div>
        <div><dt>Limits</dt><dd><strong>Up to AED ${e(chat.cap_aed)}</strong> · 20 requests · 30 min</dd></div>
      </dl>
      <label class="explore-chat-consent"><input type="checkbox" name="terms" required> <span>I approve sharing my request, delivery area, relevant requirements and eligible public evidence with OpenAI for this search and review. Private records stay local.</span></label>
      <div class="explore-approval-footer"><p class="small-note">${e(chat.model)} · Permission for this case and use expires in 1 hour · <a href="https://openai.com/policies/services-agreement/" target="_blank" rel="noopener noreferrer">OpenAI API terms ↗</a></p>
      <button type="submit" class="button button-primary">Approve &amp; search</button></div>
      <input type="hidden" name="basis" value="${e(chat.basis)}">
      <p class="form-error" role="alert" hidden></p>
    </form>`,{key:'explore-approval',status:'approval'});
  if (chat.blockers.length) return renderMessage('research',values,`<h3>Search needs attention</h3><ul>${chat.blockers.map(item=>`<li>${e(item)}</li>`).join('')}</ul>`,{key:'explore-blocked',status:'failed'});
  return '';
}

export function renderResearchSuggestions(chat, locked) {
  const pending = chat.pending_details;
  if (!locked && pending && Object.keys(pending).length) {
    const choices = pending.spelling ? [['Use ' + pending.spelling.join(', '), 'Use suggested spelling'], ['Keep my spelling', 'Keep my spelling']]
      : [pending.area && ['Search across the UAE', 'Search UAE-wide'],
         pending.date && ['The date is not set yet', 'Date still open'],
         pending.hours && ['Timing is flexible', 'Flexible timing']].filter(Boolean);
    return '<div class="explore-suggestions" role="group" aria-label="Suggested replies">' +
      choices.map(([message, label]) => '<button type="submit" form="research-chat-reply" name="suggestion" formnovalidate value="' +
        e(message) + '">' + e(label) + ' <span aria-hidden="true">↗</span></button>').join('') + '</div>';
  }
  if (!locked && chat.awaiting_event_date) return `<div class="explore-suggestions" role="group" aria-label="Suggested replies">
    <button type="submit" form="research-chat-reply" name="suggestion" formnovalidate value="The event date isn’t set yet">Date isn’t set yet <span aria-hidden="true">↗</span></button>
  </div>`;
  if (locked || chat.area) return '';
  return `<div class="explore-suggestions" role="group" aria-label="Suggested replies">
    <button type="submit" form="research-chat-reply" name="suggestion" formnovalidate
      value="Search saved supplier records across the UAE for now. The delivery city is still undecided.">
      Check saved records across the UAE <span aria-hidden="true">↗</span></button>
  </div>`;
}

export function renderResearchChat(chat, stopped, locked) {
  if (stopped) return '';
  return `<div class="agent-composer-dock explore-chat-dock">
    <form id="research-chat-reply" class="agent-composer">
      <label class="sr-only" for="explore-chat-message">Message Supplier Intelligence</label>
      ${renderChatInput({id:'explore-chat-message',placeholder:chat.awaiting_event_date?'Enter the event date (day, month, year)…':'Message Supplier Intelligence…',disabled:locked}).replace('maxlength="4000"','maxlength="400"')}
      <p class="small-note" data-delivery-help role="status" hidden></p>
      <p class="form-error" role="alert" hidden></p>
    </form>
  </div>`;
}

export { startSavedResearch } from './research-discovery.js';
