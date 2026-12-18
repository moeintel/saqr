import {renderTenderMatrix} from './tender.js';

const money = (value, currency) =>
  value == null
    ? "Unknown"
    : !/^[A-Za-z]{3}$/.test(currency || "") ? `${new Intl.NumberFormat("en-AE").format(value)} · currency unknown` : new Intl.NumberFormat("en-AE", {
        style: "currency",
        currency: currency,
        maximumFractionDigits: 2,
      }).format(value);

function purchaseBudget(row, stale) {
  const check = row.purchase_budget;
  if (!check || stale) return '';
  const text = check.status === 'unverified' ? 'Budget check needs a verified all-in AED total'
    : /^[+-]?(?:0+(?:\.0*)?|\.0+)(?:e[+-]?\d+)?$/i.test(String(check.difference)) ? 'At the purchase cap'
    : `${money(check.difference, 'AED')} ${check.status === 'over_budget' ? 'over budget' : 'under budget'}`;
  return `<small>${escapeHtml(text)}<br>cap ${money(check.limit, 'AED')}</small>`;
}

export function markResultsStale(caseData) {
  return {...caseData,
    latest_decision_package: caseData.latest_decision_package ? {...caseData.latest_decision_package,is_stale:true} : null,
    suppliers:(caseData.suppliers||[]).map(s=>s.qualification_checked_at ? {...s,qualification_is_stale:true,qualification_status:'needs_check'} : s),
    qualifications:(caseData.qualifications||[]).map(row=>({...row,is_stale:true})),
  };
}

function factIssues(row) {
  const facts=[...(row.preferences||[]).filter(p=>p.status==='unknown'),...(row.tco?.unresolved_components||[])];
  return facts.map(f=>`<p>${escapeHtml(f.label)}: ${escapeHtml(f.resolution_reason||f.reason||'Review the current evidence')} ${gateSources(f)}</p>`).join('');
}

export function gateSources(gate) {
  const ids=[...new Set([...(gate.evidence_ids||[]),...(gate.evidence_id?[gate.evidence_id]:[])])];
  return ids.length?`<span class="gate-sources">${ids.map((id,index)=>`<button type="button" data-evidence="${escapeHtml(id)}" aria-label="Inspect source ${index+1} for ${escapeHtml(gate.label)}">${ids.length>1?`Source ${index+1}`:'↗'}</button>`).join('')}</span>`:'';
}

function decisionGates(gates, stale) {
  const check = gate => `<span class="gate ${gate.status}" title="${escapeHtml(gate.explanation)}"><i aria-hidden="true">${gate.status === "pass" ? "✓" : gate.status === "fail" ? "×" : "?"}</i><b>${escapeHtml(gate.label)}</b><small>${escapeHtml(gate.status)}</small>${gateSources(gate)}${gate.status==='unknown'&&gate.resolution_reason?`<small class="gate-resolution">${escapeHtml(gate.resolution_reason)}</small>`:''}</span>`;
  const passed = gates.filter(gate=>gate.status==='pass');
  const unresolved = gates.filter(gate=>gate.status!=='pass');
  return `<div class="decision-gates">${unresolved.map(check).join('')}
    ${passed.length?`<button type="button" data-decision-rows aria-expanded="false">${stale?'Historical · ':''}${passed.length} / ${gates.length} passed</button><div hidden>
      ${passed.map(check).join('')}</div>`:''}</div>`;
}

export function renderComparison(caseData, options = {}) {
  const decision = caseData.latest_decision_package;
  if (!decision) {
    const canCompare = caseData.status !== 'stopped' && caseData.mandate?.allowed_actions?.includes('compare_offers')
      && caseData.requirements?.requirements?.length && caseData.quotations?.length;
    const intro=options.pairedReviews?`<h2>Recommendation pack</h2><p>Hold · ${options.pairedReviews} of 2 draft reviews saved. Check prices, scope and missing evidence before formal comparison.</p><button type="button" class="button button-primary" data-quote-open="pack">Open recommendation pack</button> <button type="button" class="button button-secondary" data-nlp-results="comparison">NLP Evaluation</button>`:
      '<h2>No comparison yet</h2><p>Record supplier evidence and quotations, then refresh the comparison.</p>';
    return `${renderTenderMatrix(caseData)}${renderSourceSummary(caseData.source_summary)}<div class="error-state">${intro}${canCompare || caseData.completion?.tender_scoring?'<button class="button button-secondary" type="button" data-action="compare">Refresh comparison</button>':''}</div>`;
  }
  const stale = decisionIsStale(caseData, decision);
  const recommendation = decision.recommendation;
  const completion = recommendation.completion;
  const completionSummary = completion ? `<p class="completion-counts">${stale?'Historical counts — recheck required: ':''}<strong>${escapeHtml(completion.qualified_supplier_count)} / ${escapeHtml(completion.minimum_qualified_suppliers)}</strong> qualified suppliers · <strong>${escapeHtml(completion.comparable_offer_count)} / ${escapeHtml(completion.minimum_comparable_quotes)}</strong> comparable offers</p>` : '';
  const buyerControlLabel =
    decision.status === "decision_ready" && !stale
      ? "Buyer authority"
      : "Buyer next action";
  // A stored comparison row keeps the quotation revision used to calculate it.
  const quotesByRevision = new Map((caseData.quotations || []).map(
    quote => [`${quote.supplier_id}:${quote.revision}`, quote],
  ));
  const comparableCount = stale
    ? 0
    : decision.comparison.filter((row) => row.eligible).length;
  const reviewCount = decision.comparison.filter(
    (row) =>
      row.unknowns.length || row.gates.some((gate) => gate.status !== "pass"),
  ).length;
  const rows = decision.comparison
    .map(
      (row) => {
        const quote = quotesByRevision.get(`${row.supplier_id}:${row.quote_revision}`);
        const comparable = row.eligible && !stale;
        const scored = row.ranking?.score!=null && Number.isFinite(Number(row.ranking.score)) &&
          comparable && decision.status==='decision_ready';
        const verifiedOverBudget = !stale && row.purchase_budget?.status === 'over_budget';
        return `
    <tr>
      <td><button type="button" class="supplier-link" data-open-supplier="${row.supplier_id}">${escapeHtml(row.supplier_name)} ↗</button><span class="offer-inline">${quote?.commercial?.lines ? `${quote.commercial.lines.filter((line) => line.rate_basis !== "component").length} priced lines` : quote?.unit_price == null ? "Unit price unknown" : `${escapeHtml(quote.currency)} ${escapeHtml(quote.unit_price)} / unit`}</span><small>Quotation v${row.quote_revision ?? "—"}${quote?.quantity ? ` · ${escapeHtml(quote.quantity)} units` : ""}</small></td>
      <td>${decisionGates(row.gates,stale)}</td>
      <td>${row.unknowns.length ? `<ul class="unknown-list">${row.unknowns.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>` : '<span class="resolved-state">None reported</span>'}${factIssues(row)}</td>
      <td class="number">${comparable || verifiedOverBudget ? `<strong>${money(row.total, row.currency)}</strong><small>${quote?.commercial?.lines ? "Verified all-in total" : `For ${escapeHtml(quote?.quantity ?? "recorded")} units`}</small>` : `<strong>Not comparable</strong><small>${row.total == null ? "No supported total" : `Quoted amount ${money(row.total, row.currency)}${quote?.commercial?.lines ? " · conditional service total" : ` for ${escapeHtml(quote?.quantity ?? "recorded")} units`}`}</small>`}${buyerPlanningText(quote) ? `<small>${escapeHtml(buyerPlanningText(quote))}</small>` : ""}${purchaseBudget(row, stale)}</td>
      <td>${comparable ? '<span class="decision-outcome eligible">Comparable</span>'  : `<span class="decision-outcome ${stale ? "historical" : "blocked"}">${stale ? "Historical" : "Not comparable"}</span>`}
        ${scored?`<button type="button" data-decision-rows aria-expanded="false" data-reveal="query" title="Show score breakdown">${(Number(row.ranking.score)*(row.ranking.scale===100?1:100)).toFixed(2)} / 100</button>`:''}</td>
    </tr>
    ${scored ? `<tr class="comparison-ranking" hidden><td colspan="5"><div class="score-basis">${row.ranking.scale===100?'Tender score':'Weighted score'} ${escapeHtml(Number(row.ranking.score).toFixed(4))}${row.ranking.scale===100?' / 100':''}</div><div class="ranking-details">${row.ranking.criteria.map(c=>`<p><strong>${escapeHtml(c.label)}</strong> · weight ${escapeHtml(c.weight)} · utility ${escapeHtml(c.utility)} · contribution ${escapeHtml(Number(c.contribution).toFixed(4))}${gateSources(c)}<small>${escapeHtml(c.method)}</small></p>`).join('')}${row.tco ? `<p>Lifecycle cost: ${money(row.tco.total,row.currency)} over ${escapeHtml(row.tco.years)} years. ${escapeHtml(row.tco.method)}</p>${row.tco.components.map(c=>`<p>${escapeHtml(c.label)}: ${money(c.amount,row.currency)} × ${escapeHtml(c.multiplier)}${c.included_in_offer?' · already included':' · additional'} ${gateSources(c)}</p>`).join('')}`:''}</div></td></tr>` : ''}`;
      },
    )
    .join("");
  return `
    <div class="content-limit decision-workspace ${options.motion?.comparison ? "observed-panel" : ""}">
      <div class="section-heading"><div><span class="eyebrow">COMMERCIAL DECISION</span><h2>Commercial Intelligence</h2><p>Mandatory gates are applied before price or preference.</p></div><div class="comparison-actions"><span class="small-badge">Requirement v${decision.requirement_version}</span><button class="button button-secondary" type="button" data-action="compare" ${caseData.status === "stopped" ? "disabled" : ""}>Refresh comparison</button></div></div>
      <div class="comparison-actions">${stale?'':'<button type="button" class="button button-primary" data-quote-open="decision">Recommendation pack</button>'}
        ${options.pairedReviews?'<button type="button" class="button button-secondary" data-quote-open="pack">Review latest pair</button>':''}
        <button type="button" class="button button-secondary" data-nlp-results="comparison">NLP Evaluation</button></div>
      ${renderTenderMatrix(caseData)}
      ${stale ? `<div class="stale-warning"><strong>Refresh required.</strong> This package no longer matches current requirements, evidence, terms or validity. Keep it for history, but do not rely on it for a commercial decision.</div>` : ""}
      <div class="decision-summary" aria-label="Commercial decision summary"><span><strong>${decision.comparison.length}</strong> suppliers assessed</span><span><strong>${comparableCount}</strong> currently comparable</span><span><strong>${reviewCount}</strong> requiring review</span><span><strong>v${decision.requirement_version}</strong> requirement basis</span></div>
      ${completionSummary}<section class="recommendation ${decision.status === "incomplete" || stale ? "incomplete" : ""}" aria-label="Saqr recommendation"><div><span class="eyebrow">${stale ? "HISTORICAL SAQR ASSESSMENT" : "SAQR ASSESSMENT"}</span><h3>${stale ? "Refresh before deciding" : decision.status === "decision_ready" ? "Decision-ready recommendation" : "Commercial position remains incomplete"}</h3></div><div class="recommendation-supplier"><span>${stale?'Historical recommendation':'Current recommendation'}</span><strong>${recommendation.supplier_name ? escapeHtml(recommendation.supplier_name) : "No supplier recommended"}</strong></div><p>${escapeHtml(recommendation.reason)}</p><div class="buyer-authority"><span>${buyerControlLabel}</span><strong>${escapeHtml(recommendation.buyer_authority)}</strong></div></section>
      <div class="table-wrap comparison-wrap" tabindex="0" role="region" aria-label="Commercial comparison; scroll horizontally on small screens"><table class="record-table comparison-table"><colgroup><col class="comparison-supplier"><col class="comparison-gates"><col class="comparison-issues"><col class="comparison-total"><col class="comparison-state"></colgroup><thead><tr><th>Supplier and offer</th><th>Mandatory conditions</th><th>Open issues</th><th class="number">Commercial total</th><th>State &amp; score</th></tr></thead><tbody>${rows}</tbody></table></div>
      <button class="text-button" type="button" data-view="agent-comparison">Upload and review commercial offers →</button>
      ${renderSourceSummary(caseData.source_summary)}
      <p class="comparison-truth">Only current, supported and comparable amounts can lead the decision. Historical or conditional amounts remain visible as context.</p>
    </div>`;
}

export function renderSourceSummary(data) {
  if(!data)return '';
  if(data.status!=='complete')return `<p class="stale-warning">${escapeHtml(data.notice)}</p>`;
  const label=key=>key.replaceAll('_',' ');
  const fields=value=>Array.isArray(value)?`<ol>${value.map(item=>`<li>${fields(item)}</li>`).join('')}</ol>`:value&&typeof value==='object'?`<dl>${Object.entries(value).map(([key,v])=>`<dt>${escapeHtml(label(key))}</dt><dd>${fields(v)}</dd>`).join('')}</dl>`:escapeHtml(value==null?'Unknown':String(value));
  return `<section data-record-section class="editor-section source-summary"><h3 class="record-section-heading">Current offers, conditions &amp; exact sources</h3><p>${escapeHtml(data.notice)}</p>${data.case_stopped?'<p>Buyer stopped this case. These records grant no further action.</p>':''}${data.offers.map(offer=>`<article><h3>${escapeHtml(offer.supplier_name)} · offer v${escapeHtml(offer.revision)}</h3><p>${escapeHtml(offer.label)}</p>${offer.issues.map(issue=>`<p class="stale-warning">${escapeHtml(issue)}</p>`).join('')}${offer.source_evidence_id?`<button class="text-button" data-evidence="${escapeHtml(offer.source_evidence_id)}">Inspect offer source ↗</button>`:''}<section data-record-section><h3 class="record-section-heading">Every recorded term and unknown</h3>${fields(offer.fields)}${offer.unknown_fields.length?`<p>Unknown: ${offer.unknown_fields.map(k=>escapeHtml(label(k))).join(', ')}</p>`:''}</section></article>`).join('')}${(data.incoming_messages||[]).length?`<section data-record-section><h3 class="record-section-heading">Received messages (${data.incoming_messages.length}) · review status retained</h3>${data.incoming_messages.map(m=>`<article><h3>${escapeHtml(m.subject)}</h3><p>${escapeHtml(m.status)} · ${escapeHtml(m.created_at)}</p><blockquote>${escapeHtml(m.body)}</blockquote></article>`).join('')}</section>`:''}${data.open_questions.length?`<h3>Unresolved questions</h3><ul>${data.open_questions.map(q=>`<li>${escapeHtml(q.question)}</li>`).join('')}</ul>`:''}<section data-record-section><h3 class="record-section-heading">Exact current evidence excerpts (${data.sources.length})</h3>${data.sources.map(source=>`<article><button class="text-button" data-evidence="${escapeHtml(source.id)}">${escapeHtml(source.source_label)} ↗</button><p>${escapeHtml(source.evidence_status)}${source.expired?' · Expired':''} · observed ${escapeHtml(source.observed_at||'Unknown')} · page ${escapeHtml(source.page??'Unknown')}</p><blockquote>${escapeHtml(source.passage)}</blockquote></article>`).join('')||'<p>No source evidence recorded.</p>'}</section></section>`;
}

export function decisionIsStale(
  caseData,
  decision = caseData.latest_decision_package,
) {
  if (!decision) return false;
  if (typeof decision.is_stale === "boolean") return decision.is_stale;
  if (
    Number(decision.requirement_version) !==
    Number(caseData.active_requirement_version)
  )
    return true;
  const currentRevision = new Map();
  for (const quote of caseData.quotations || []) {
    currentRevision.set(
      quote.supplier_id,
      Math.max(
        currentRevision.get(quote.supplier_id) || 0,
        Number(quote.revision),
      ),
    );
  }
  return (decision.comparison || []).some(
    (row) =>
      Number(row.quote_revision || 0) !==
      Number(currentRevision.get(row.supplier_id) || 0),
  );
}

export function escapeHtml(value) {
  return String(value ?? "").replace(
    /[&<>'"]/g,
    (char) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;" })[
        char
      ],
  );
}

export function buyerPlanningText(quote) {
  const offer = quote?.commercial;
  const assumptions = offer?.buyer_assumptions;
  if (!assumptions) return "";
  const parts = [];
  if (!offer.currency && assumptions.currency) parts.push(`Buyer assumes ${assumptions.currency}`);
  if (assumptions.delivery_date) parts.push(`Buyer plans delivery ${assumptions.delivery_date}`);
  return parts.length ? `${parts.join(" · ")} · supplier confirmation required` : "";
}
