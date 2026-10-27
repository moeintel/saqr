import {escapeHtml as e} from '../comparisons/table.js';
import {agentAvatar} from '../agents/personas.js';

export const SOURCING_EXAMPLES = [
  ['An event', 'Find a caterer for a 200-person breakfast in Abu Dhabi. Include vegetarian options and on-site service.'],
  ['Equipment', 'Source two NVIDIA A2000 GPUs for our workstation. Help me confirm compatibility and delivery.'],
  ['Professional services', 'Prepare a tender to appoint an external auditor. Help me define the scope and selection requirements.'],
];

export function renderGoalEntry(values={}) {
  return `<div class="brief-entry-top"><button type="button" class="text-button" data-entry-command>← Command</button><span>NEW SOURCING CASE</span></div>
    <div class="brief-entry-intro"><div class="brief-entry-agent">${agentAvatar('brief',values,'brief-entry-avatar')}<span>Sourcing Brief Agent</span></div><h2 id="brief-entry-heading">What do you need to source?</h2><p>Start with what you know. Build a clear brief as you go.</p></div>
    <form id="goal-start-form" class="brief-entry-form"><label class="sr-only" for="goal-input">Your sourcing request</label><textarea id="goal-input" name="goal" required minlength="3" maxlength="10000" rows="4" placeholder="Describe the product, service or outcome you need…"></textarea><div class="goal-entry-footer"><label class="goal-file-label">＋ Attach documents<input name="files" type="file" multiple aria-label="Optional sourcing documents" aria-describedby="entry-file-help"></label><button class="button button-primary" type="submit">Create sourcing brief →</button></div><span id="entry-file-help" class="sr-only">Up to 8 optional documents, 25 MB each.</span><p class="brief-entry-files" data-entry-files aria-live="polite"></p><p class="form-error" role="alert" hidden></p></form>
    <div class="brief-entry-examples"><span>Try an example</span>${SOURCING_EXAMPLES.map(([label,text])=>`<button type="button" data-entry-example="${e(text)}">${e(label)} <span aria-hidden="true">↗</span></button>`).join('')}</div>
    <p class="brief-entry-note">Your request becomes one saved case. You review the requirements before they are confirmed.</p>
    <section class="brief-entry-recent" aria-label="Recent sourcing cases"><header><h3>Continue a case</h3><button type="button" class="text-button" data-entry-cases>All cases →</button></header><div data-entry-recent></div></section>`;
}

export function renderRecentSourcing(cases=[]) {
  const recent=[...cases].filter(c=>!['development_fixture','illustrative_scenario'].includes(c.data_label)).sort((a,b)=>String(b.updated_at||'').localeCompare(String(a.updated_at||''))).slice(0,3);
  return recent.map(c=>`<button type="button" class="brief-entry-case" data-entry-case="${e(c.id)}" title="${e(c.description||c.title||'Saved case')}"><small>${e(c.display_reference||String(c.id).slice(-8).toUpperCase())}</small><span>${e(c.title||c.description||'Saved case')}</span><span aria-hidden="true">→</span></button>`).join('')||'<p class="small-note">Your sourcing cases will appear here.</p>';
}
