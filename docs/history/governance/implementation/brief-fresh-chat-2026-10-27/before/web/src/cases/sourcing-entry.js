import {escapeHtml as e} from '../comparisons/table.js';
import {agentAvatar} from '../agents/personas.js';

export const SOURCING_EXAMPLES = [
  ['An event', 'Find a caterer for a 200-person breakfast in Abu Dhabi. Include vegetarian options and on-site service.'],
  ['Equipment', 'Source two NVIDIA A2000 GPUs for our workstation. Help me confirm compatibility and delivery.'],
  ['Professional services', 'Prepare a tender to appoint an external auditor. Help me define the scope and selection requirements.'],
];

export function renderGoalEntry(values={}) {
  return `<div class="brief-chat-top"><span>New conversation</span><button type="button" class="text-button" data-entry-cases>Your cases</button></div>
    <section class="brief-entry-thread" role="log" aria-label="Sourcing Brief conversation"><article class="brief-entry-welcome">${agentAvatar('brief',values,'brief-entry-avatar')}<div><span class="brief-chat-author">Sourcing Brief Agent</span><h2 id="brief-entry-heading">Tell me what you need to source.</h2><p>A product, a service or an outcome. Start with what you know.</p></div></article><div class="brief-entry-examples" aria-label="Example messages">${SOURCING_EXAMPLES.map(([label,text])=>`<button type="button" data-entry-example="${e(text)}">${e(label)}</button>`).join('')}</div></section>
    <form id="goal-start-form" class="brief-entry-form brief-chat-composer"><label class="sr-only" for="goal-input">Message Sourcing Brief Agent</label><textarea id="goal-input" name="goal" aria-describedby="brief-keyboard-help" required minlength="3" maxlength="10000" rows="2" placeholder="Message Sourcing Brief Agent…"></textarea><div class="goal-entry-footer"><label class="goal-file-label">＋ Attach<input name="files" type="file" multiple aria-label="Optional sourcing documents" aria-describedby="entry-file-help"></label><button class="button button-primary brief-chat-send" type="submit" aria-label="Send request">Send <span aria-hidden="true">↑</span></button></div><span id="brief-keyboard-help" class="sr-only">Enter sends your message. Shift+Enter adds a new line.</span><span id="entry-file-help" class="sr-only">Up to 8 optional documents, 25 MB each. Sending your first message creates a sourcing case.</span><p class="brief-entry-files" data-entry-files aria-live="polite"></p><p class="form-error" role="alert" hidden></p></form>`;
}
