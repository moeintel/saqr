import {escapeHtml as e} from '../comparisons/table.js?v=20261009-integration-repairs';

export function renderResearchMethods(data) {
  const r=data.research, s=r?.state;
  if(!s)return '';
  const disabled=data.status==='stopped'||r.is_stale||r.status==='stopped'||Boolean(s.draft_changed);
  const saveDisabled=disabled||s.review_current!==true;
  const active=['queued','running'].includes(r.status);
  const history=(s.sources||[]).filter(source=>source.type==='historical_record');
  const saved=(s.sources||[]).filter(source=>source.type==='saved_record');
  const claims=(s.candidates||[]).flatMap(c=>(c.claims||[]).map(claim=>({...claim,name:c.name})));
  const questions=s.supplier_questions||[];
  return `<section class="editor-section" aria-label="Research methods and supplier questions"><h3>Research basis and next questions</h3>
  <p class="small-note">${s.scope==='internal_only'?'Saved records only · no external market search ran.':'Relevant saved records and external research. Historical observations require rechecking.'}</p>
  <p class="small-note" data-research-review>${s.phase==='review'?'Checking every final statement against its evidence.':s.review_current?'Final text-support review complete. Supplier truth and qualification remain separate.':'Final findings are provisional. A current complete evidence review is required before saving or handoff.'}</p>
  ${s.review?.results?`<details><summary>Final evidence review</summary>${Object.values(s.review.results).map(item=>`<p><strong>${e(item.text_support)}</strong> · ${e(item.reason)}</p>`).join('')}</details>`:''}
  ${saved.length?`<details open><summary>Current case evidence · ${saved.length}</summary>${saved.map(source=>`<article class="agent-saved-row"><div><strong>${e(source.supplier_name||source.title)}</strong><p>${e(source.title)} · ${e(source.retrieved_at||'Source date unknown')} · ${e(source.expired?'Expired or superseded; recheck required':source.evidence_status)}</p></div><button type="button" class="text-button" data-research-source="${e(source.id)}">Inspect source ↗</button></article>`).join('')}</details>`:''}
  ${history.length?`<details id="research-history-sources"><summary>Relevant earlier evidence · ${history.length}</summary>${history.map(source=>`<article class="agent-saved-row"><div><strong>${e(source.supplier_name||source.title)}</strong><p>${e(source.title)} · ${e(source.retrieved_at||'Source date unknown')} · ${source.expired?'Expired; historical lead only':'Request conditions and current facts need rechecking'}</p></div><button type="button" class="text-button" data-research-source="${e(source.id)}">Inspect source ↗</button></article>`).join('')}</details>`:''}
  ${claims.length?`<details id="research-claim-sources"><summary>Claim-specific evidence · ${claims.length}</summary>${claims.map(claim=>`<article><strong>${e(claim.name)} · ${e(claim.claim_key)}</strong><p>${e(claim.statement)}</p><blockquote>${e(claim.passage)}</blockquote><small>${e(claim.source_relationship==='supplier'?'Supplier statement':'Third-party or saved statement; independent verification remains unresolved')}</small><button type="button" class="text-button" data-research-source="${e(claim.source_id)}">Inspect source ↗</button></article>`).join('')}</details>`:''}
  ${(s.candidates||[]).map((c,index)=>(c.questions||[]).length?`<article class="agent-saved-row"><div><strong>${e(c.name)} · supplier confirmation needed</strong><ul>${c.questions.map(q=>`<li>${e(q.question)} <small>${e(q.reason)}</small></li>`).join('')}</ul></div><button type="button" class="text-button" data-research-outreach="${index}" ${saveDisabled?'disabled':''}>Save questions &amp; open Outreach →</button></article>`:'').join('')}
  ${questions.length?`<details id="research-supplier-questions" open><summary>Saved supplier questions · ${questions.length}</summary>${questions.map(q=>{
    const evidence=(data.evidence||[]).filter(item=>item.supplier_id===q.supplier_id&&['supported','supplier_stated'].includes(item.evidence_status)&&(!item.valid_until||new Date(item.valid_until)>=new Date()));
    return `<article class="editor-section"><strong>${e(q.question)}</strong><p>${e(q.reason)}</p><small>${e((q.status||'open').replaceAll('_',' '))} · brief v${e(q.requirement_version)}</small>${q.answer?`<blockquote>${e(q.answer)}</blockquote><p class="small-note">${q.answer_supported?'Linked recorded evidence; source status still applies.':'Unverified recorded answer; link appropriate current evidence before relying on it.'}</p>`:''}<div><label>Recorded evidence answering this question<select name="evidence_id" aria-label="Evidence for ${e(q.question)}" ${disabled||active?'disabled':''}><option value="">Choose this supplier’s saved evidence</option>${evidence.map(item=>`<option value="${e(item.id)}">${e(item.source_label)} · ${e(item.passage.slice(0,100))}</option>`).join('')}</select></label><button type="button" class="button button-secondary" data-research-answer="${e(q.id)}" ${disabled||active?'disabled':''}>Link answer evidence</button></div></article>`;
  }).join('')}<p class="small-note">Record supplier replies with their source observation date in this case first. Undated or stale replies stay unverified. Linking evidence sends no message. Pause active research before linking an answer.</p></details>`:''}
  ${!disabled&&!active&&questions.some(q=>q.answer)&&['ready_for_qualification','answer_ready','diminishing_returns','no_candidates','needs_review'].includes(r.status)?'<button type="button" class="button button-secondary" data-research-control="resume">Continue research with recorded answers</button>':''}
  </section>`;
}

export function renderOutreachResearchQuestions(data,supplierId) {
  const questions=(data.research?.state.supplier_questions||[]).filter(q=>q.supplier_id===supplierId);
  return questions.length?`<section class="editor-section"><h3>Questions from Market Research</h3><p>Use these questions in permitted correspondence. Opening this screen sends nothing.</p>${questions.map(q=>`<article><strong>${e(q.question)}</strong><p>${e(q.reason)}</p><small>${e((q.status||'open').replaceAll('_',' '))} · brief v${e(q.requirement_version)}${data.research.is_stale?' · earlier brief; reassess before use':''}</small></article>`).join('')}</section>`:'';
}
