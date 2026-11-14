const escape = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
// Keep threshold boundaries exact; formatting must not turn 74.9998 into 75.
const score = value => value == null ? 'Pending' : `${escape(String(value).replace(/(\.\d*?)0+$/, '$1').replace(/\.$/,''))} / 100`;

function history(records) {
  if(!records?.length)return '';
  return `<section data-record-section><h4>Saved assessment history (${records.length})</h4>${records.map(r=>`<article><h4>${escape(r.created_at)} · ${escape(r.quotation_id)}</h4><p>Reviewed by ${escape(r.reviewed_by)}</p><ul>${r.assessment.criteria.map(c=>`<li><strong>${escape(r.assessment.policy?.criteria.find(x=>x.key===c.key)?.label||c.key)}: ${score(c.score)}</strong> · ${escape(c.rationale)}${c.sources.map(s=>`<blockquote>${escape(s.excerpt)}</blockquote><button type="button" class="text-button" data-evidence="${escape(s.evidence_id)}">Inspect saved source ↗</button>`).join('')}</li>`).join('')}</ul></article>`).join('')}</section>`;
}

function sourceFields(evidence, saved={}) {
  return `<div data-tender-source><label>Supporting evidence<select data-tender-evidence><option value="">Choose a saved source</option>${evidence.map(e=>`<option value="${escape(e.id)}" ${e.id===saved.evidence_id?'selected':''}>${escape(e.source_label)}</option>`).join('')}</select></label><label>Exact source excerpt<textarea data-tender-excerpt maxlength="2000" rows="2">${escape(saved.excerpt||'')}</textarea></label>${saved.evidence_id?`<button type="button" class="text-button" data-evidence="${escape(saved.evidence_id)}">Inspect this source ↗</button>`:''}</div>`;
}

export function addTenderSource(button, data) {
  const field = button.closest('[data-tender-criterion]');
  const host = field.querySelector('[data-tender-sources]');
  if(host.children.length>=8)throw new Error('A criterion supports at most eight exact sources.');
  const supplier = button.closest('form').dataset.tenderSupplier;
  const evidence = (data.evidence||[]).filter(e=>(!e.supplier_id||e.supplier_id===supplier)&&['supported','supplier_stated'].includes(e.evidence_status));
  host.insertAdjacentHTML('beforeend',sourceFields(evidence));
  button.closest('form').dataset.unsaved='true';
}

export function tenderAssessmentPayload(form) {
  const criteria = [...form.querySelectorAll('[data-tender-criterion]')].map(field=>{
    const sources = [...field.querySelectorAll('[data-tender-source]')].flatMap(row=>{
      const evidence_id=row.querySelector('[data-tender-evidence]').value;
      const excerpt=row.querySelector('[data-tender-excerpt]').value.trim();
      if(!evidence_id&&!excerpt)return [];
      if(!evidence_id||!excerpt)throw new Error('Choose a source and quote its exact excerpt.');
      return [{evidence_id,excerpt}];
    });
    const raw = field.querySelector('[data-tender-score]').value.trim();
    if(raw&&!/^(?:\d{1,2}(?:\.\d{1,3})?|100(?:\.0{1,3})?)$/.test(raw))throw new Error('Scores must be from 0 to 100, with at most three decimal places.');
    if(raw&&!sources.length)throw new Error('Each known score needs supporting evidence. Leave an unassessed score blank.');
    return {key:field.dataset.tenderCriterion,score:raw||null,
      rationale:field.querySelector('[data-tender-rationale]').value.trim(),sources};
  });
  if(!form.querySelector('input[name="reviewed"]').checked)throw new Error('Confirm your review before saving the assessment.');
  return {request_key:form.dataset.requestKey||(form.dataset.requestKey=crypto.randomUUID()),
    supplier_id:form.dataset.tenderSupplier,quotation_id:form.dataset.tenderQuotation,
    expected_context_fingerprint:form.dataset.tenderContext,
    expected_assessment_id:form.dataset.tenderAssessment||null,criteria,reviewed:true};
}

export function renderTenderMatrix(data) {
  const tender=data.tender_scoring,policy=data.completion?.tender_scoring;
  if(!policy)return '';
  const bySupplier=new Map((tender?.suppliers||[]).map(s=>[s.supplier_id,s]));
  const latest=new Map();
  for(const quote of data.quotations||[]){const old=latest.get(quote.supplier_id);if(!old||quote.revision>old.revision)latest.set(quote.supplier_id,quote);}
  const currentRows=data.latest_decision_package&&!data.latest_decision_package.is_stale?data.latest_decision_package.comparison:[];
  return `<section class="editor-section tender-matrix" aria-labelledby="tender-matrix-heading"><h3 id="tender-matrix-heading">Tender scoring matrix</h3><p><strong>Technical pass mark ${escape(policy.minimum_technical_score)} / 100 · ${escape(policy.technical_weight)}% technical / ${escape(policy.commercial_weight)}% commercial</strong></p><table><thead><tr><th>Technical criterion</th><th>Weight</th></tr></thead><tbody>${policy.criteria.map(c=>`<tr><td>${escape(c.label)} <span class="badge-info" tabindex="0" aria-label="Guidance for ${escape(c.label)}" title="${escape(c.guidance)}">i</span></td><td>${escape(c.weight)}%</td></tr>`).join('')}</tbody></table><p class="small-note">${escape(policy.source_note)}</p><span class="badge-info" tabindex="0" aria-label="How tender scoring works" title="Each criterion is scored out of 100 with a buyer rationale and exact saved sources. Technical = sum of score × criterion weight / 100. Commercial = lowest eligible comparable cost / this cost × 100; zero cost scores 100. Overall = technical × technical share + commercial × commercial share. Mandatory gates, full source review and buyer questions still apply. Tied highest scores require buyer review. Qualitative preferences remain visible within this matrix; no separate preference weights are added.">Scoring method · i</span>
  ${(data.suppliers||[]).map(s=>{
    const saved=bySupplier.get(s.id),quote=latest.get(s.id),row=currentRows.find(r=>r.supplier_id===s.id)?.tender_scoring;
    const entries=new Map((saved?.assessment?.criteria||[]).map(c=>[c.key,c]));
    const evidence=(data.evidence||[]).filter(e=>(!e.supplier_id||e.supplier_id===s.id)&&['supported','supplier_stated'].includes(e.evidence_status));
    return `<section class="tender-supplier"><h4>${escape(s.name)} · Technical ${score(saved?.technical_score)}${saved?.is_stale?' · Re-review required':''}</h4><p>Commercial ${score(row?.commercial_score)} · Overall ${score(row?.overall_score)}</p>${saved?.status==='fail'?`<p class="stale-warning">Below the technical pass mark of ${escape(policy.minimum_technical_score)} / 100. This offer is excluded from tender ranking.</p>`:''}${history(saved?.history)}${!quote?'<p>No offer recorded. Technical assessment and ranking remain pending.</p>':`<form data-tender-supplier="${escape(s.id)}" data-tender-quotation="${escape(quote.id)}" data-tender-context="${escape(data.context_fingerprint)}" data-tender-assessment="${escape(saved?.assessment_id||'')}"><p>Assess quotation v${escape(quote.revision)}. Saved scores are buyer judgments; sources do not establish mandatory qualification automatically.</p>${saved?.is_stale?'<p class="stale-warning">Earlier scores are retained below for review. They do not count until you save a current assessment.</p>':''}${policy.criteria.map(c=>{
      const entry=entries.get(c.key)||{};
      const contribution=saved?.criteria?.find(x=>x.key===c.key)?.contribution;
      return `<fieldset data-tender-criterion="${escape(c.key)}"><legend>${escape(c.label)} · ${escape(c.weight)}%</legend><span class="badge-info" tabindex="0" title="${escape(c.guidance)}" aria-label="Assessment guidance for ${escape(c.label)}">Criterion guidance · i</span><p>Current contribution: ${contribution==null?'Pending':`${escape(contribution)} / ${escape(c.weight)} technical points`}</p><label>Score out of 100<input data-tender-score name="score-${escape(s.id)}-${escape(c.key)}" type="number" min="0" max="100" step="0.001" value="${escape(entry.score??'')}" placeholder="Pending"></label><label>Buyer rationale<textarea data-tender-rationale name="rationale-${escape(s.id)}-${escape(c.key)}" minlength="3" maxlength="1800" required rows="2">${escape(entry.rationale||'Assessment pending.')}</textarea></label><div data-tender-sources>${(entry.sources?.length?entry.sources:[{}]).map(source=>sourceFields(evidence,source)).join('')}</div><button type="button" class="text-button" data-tender-add-source>Add supporting source</button></fieldset>`;
    }).join('')}<label class="checkbox-label"><input type="checkbox" name="reviewed" required>I reviewed these scores, reasons and exact sources. Blank scores remain pending.</label><button class="button button-primary" type="submit" ${data.status==='stopped'?'disabled':''}>Save reviewed assessment</button><p class="form-error" role="alert" hidden></p></form>`}</section>`;
  }).join('')||'<p>Add a supplier and its offer before recording an assessment.</p>'}</section>`;
}
