import {escapeHtml as e} from '../comparisons/table.js';

// Text is displayed verbatim and every disposition is deliberately chosen.
export function renderDocumentCoverage(data) {
  const names = new Map((data.confirmed_facts || []).map(f => [f.id, f.label]));
  const saved = new Map((data.draft_decisions || []).map(d => [d.segment_id, d]));
  if (!data.required) return '<header><h2>Document review</h2><button type="button" data-goal-editor-close>← Back</button></header><p>No selected documents require review.</p>';
  const sections = data.segments.map((segment, index) => {
    const previous = saved.get(segment.id);
    const option = segment.linked_fact_ids.length
      ? `<option value="requirement" ${previous?.disposition === 'requirement' ? 'selected' : ''}>The listed requirements cover this passage</option>`
      : `<option value="context" ${previous?.disposition === 'context' ? 'selected' : ''}>No additional supplier requirement</option>`;
    const links = segment.linked_fact_ids.length
      ? `<p>Confirmed requirements citing this passage: ${segment.linked_fact_ids.map(id => e(names.get(id) || id)).join(' · ')}</p>`
      : '<p>No confirmed supplier requirement currently cites this passage.</p>';
    return `<section class="brief-review-data" data-coverage-segment="${e(segment.id)}"><h3>${e(segment.filename)} · ${e(segment.location_label || 'Document text')} · passage ${index + 1}</h3><pre>${e(segment.text)}</pre>${links}
      <label>Your review<select name="disposition"><option value="">Choose a disposition</option>${option}</select></label>
      <label>Review note<input name="note" maxlength="500" value="${e(previous?.note || '')}" placeholder="What did you check?"></label>
      <label>Missing requirement · exact source passage<textarea name="source_quote" maxlength="2000" rows="2" placeholder="Copy the exact supporting words above"></textarea></label>
      <button type="button" class="text-button" data-coverage-add>Add a requirement from this passage →</button>
      <p class="small-note">Adding a requirement changes the case; review choices must be made again after confirmation.</p></section>`;
  }).join('');
  return `<form id="goal-coverage-form" data-basis="${e(data.basis)}"><header><h2>Review selected document text</h2><button type="button" class="text-button" data-goal-editor-close>← Back</button></header>
    <p>Review every extracted passage. Link the confirmed requirements shown or identify text that adds no supplier requirement. Text in images or missing from extraction needs separate review of the original document.</p>
    <p class="small-note">${data.segments.length} passages · ${saved.size} saved · ${data.complete ? 'Current review recorded' : 'Review not complete'} · This review does not contact a supplier or use AI.</p>${sections}
    <p>Confirm only after reviewing every passage and adding all applicable requirements.</p><label class="goal-check"><input type="checkbox" name="original_documents_reviewed">I reviewed the original files, including information not present in the extracted text, and added all applicable requirements.</label>
    <button type="button" class="button button-secondary" data-coverage-save>Save progress</button><button class="button button-primary" type="submit">Confirm document review</button><p class="form-error" role="alert" hidden></p></form>`;
}

export function coverageDecisions(form, data, {partial=false} = {}) {
  const blocks = new Map([...form.querySelectorAll('[data-coverage-segment]')].map(node => [node.dataset.coverageSegment, node]));
  const decisions = [];
  for (const segment of data.segments) {
    const block = blocks.get(segment.id);
    const disposition = block?.querySelector('[name="disposition"]')?.value;
    const note = block?.querySelector('[name="note"]')?.value.trim();
    if (!disposition && !note && partial) continue;
    if (!disposition || !note || note.length < 3) {
      block?.scrollIntoView?.({block:'center'});
      throw new Error(partial ? 'Complete the choice and note for each passage you started.' : 'Choose a disposition and add a review note for every passage.');
    }
    decisions.push({segment_id:segment.id,disposition,fact_ids:disposition === 'requirement' ? segment.linked_fact_ids : [],note});
  }
  return decisions;
}
