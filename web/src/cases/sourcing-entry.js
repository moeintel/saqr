import {renderChatInput,renderConversationHeading,renderSpecialistChatFrame,renderSpecialistChatDetails,renderCaseLimitsLink,renderSpecialistCaseNavigation} from '../agents/conversation.js';
import {roleLabel} from '../agents/roles.js';
import {escapeHtml as e} from '../comparisons/table.js';

export const SOURCING_EXAMPLES = [
  ['An event', 'Find a caterer for a 200-person breakfast in Abu Dhabi. Include vegetarian options and on-site service.'],
  ['Equipment', 'Source two NVIDIA A2000 GPUs for our workstation. Help me confirm compatibility and delivery.'],
  ['Professional services', 'Prepare a tender to appoint an external auditor. Help me define the scope and selection requirements.'],
];

export function renderGoalEntry({allowAttachments=true}={}) {
  const chat = `<section class="specialist-conversation" aria-label="Sourcing Lead chat">
    ${renderConversationHeading('brief','',null,{shared:true,subtitle:'New sourcing case'})}
    <section class="brief-entry-thread conversation-messages" role="log" aria-label="Sourcing Lead conversation">
      <article class="brief-entry-welcome"><div><h2 id="brief-entry-heading">Tell me what you need to source.</h2><p>A product, a service or an outcome. Start with what you know.</p></div></article>
      <div class="brief-entry-examples" aria-label="Example messages">${SOURCING_EXAMPLES.map(([label,text])=>`<button type="button" data-entry-example="${e(text)}">${e(label)}</button>`).join('')}</div>
    </section>
    <div class="agent-composer-dock"><div class="agent-composer"><label class="sr-only" for="goal-input">Message ${roleLabel('brief')}</label>
      ${renderChatInput({id:'goal-input',placeholder:`Message ${roleLabel('brief')}…`,maxLength:10000,sendLabel:'Send request'}).replace('name="message"','name="goal"')}
      ${allowAttachments?`<label class="goal-file-label">＋ Attach<input name="files" type="file" multiple aria-label="Optional sourcing documents"></label>`:''}
      <p class="brief-entry-files" data-entry-files aria-live="polite"></p><p class="form-error" role="alert" hidden></p>
    </div></div>
  </section>`;
  const details = renderSpecialistChatDetails(`<fieldset class="entry-modes"><legend>How would you like to work?</legend><label><input type="radio" name="intent" value="lead_requested" required><span><strong>Lead my case</strong><small>Shape the request, then review a finite delegation.</small></span></label><label><input type="radio" name="intent" value="specialist_task" required><span><strong>Use a specialist</strong><small>Choose one tool. Keep control of the next step.</small></span></label></fieldset><label class="entry-specialist" hidden>Specialist tool<select name="capability"><option value="brief">Sourcing Lead · Brief &amp; strategy</option><option value="research">Supplier Intelligence · Research</option><option value="qualification">Supplier Intelligence · Qualification</option><option value="comparison">Commercial Intelligence</option><option value="outreach">Supplier Engagement &amp; Negotiation</option></select></label>
    ${renderCaseLimitsLink()}<button type="button" class="text-button" data-entry-cases>Your cases →</button>`);
  return `<form id="goal-start-form" class="specialist-chat-first">${renderSpecialistCaseNavigation('brief')}${renderSpecialistChatFrame(chat,details)}</form>`;
}
