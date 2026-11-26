import {centreBanner, workstreamGroup, tableRegion, workstreamRowMenu} from './portfolio-table.js';
import {nextAction} from './cases/presentation.js';
import {renderDirectory,renderSupplierDirectory} from './directory.js';
import {renderSavedSearchForm, renderSavedSearchWorkspace, searchDefaults, normalizeSearchQuery} from './components/saved-search.js?v=20261017-command-final';
import { buyerPlanningText, escapeHtml as e } from "./comparisons/table.js?v=20261009-integration-repairs";


export function portfolioContentFingerprint(value) {
  return JSON.stringify(value, (key, item) => ["as_of", "next_cursor"].includes(key) ? undefined : item);
}

const dateTime = (value) => {
  if (!value) return "Not recorded";
  const parsed = new Date(value);
  return Number.isNaN(parsed.getTime())
    ? "Recorded time unavailable"
    : new Intl.DateTimeFormat("en-GB", { dateStyle: "medium", timeStyle: "short", timeZone:"Asia/Dubai" }).format(parsed);
};

function stateLabel(item) {
  if (item.status!=='stopped'&&item.execution?.state!=='stopped'&&
      !item.execution?.case_processing&&!item.execution?.lease_expired&&Number(item.replies_needing_review)>0)
    return 'Reply needs review';
  const checkId=item.run?.state?.goal_check?.id;
  if(item.execution?.state==='queued'&&item.run?.status==='queued'&&typeof checkId==='string'&&checkId&&!['queued','running'].includes(item.agent_activity?.research?.status))return 'Check queued';
  return item.execution?.label || item.execution?.state?.replaceAll("_", " ") || "Not started";
}

function environmentBar(summary, error) {
  const age = summary?.as_of ? `Recorded ${dateTime(summary.as_of)}` : "Recorded time unavailable";
  const stale = summary?.as_of && Date.now() - new Date(summary.as_of).getTime() > 10_000;
  const label = error || stale ? "LAST RECORDED SNAPSHOT" : "RECORDED CASE STATE";
  const detail = error ? `${e(error)} Saved data remains visible where available.` : `${e(age)} · ${summary?.data_class === "fixture" ? "Labelled fixture" : "Recorded workspace"}${stale ? " · refresh age exceeds 10 seconds" : ""}`;
  return `<div class="portfolio-status" role="status" data-error="${String(Boolean(error || stale))}"><span>${label}</span><p>${detail}</p>${error ? '<button type="button" data-action="portfolio-retry">Retry recorded reads</button>' : ""}</div>`;
}

function selected(value, current) {
  return value === current ? " selected" : "";
}

function portfolioFilters(options) {
  return `<form class="portfolio-filters" aria-label="Portfolio filters">
    <label>Records<select name="data_class"><option value="recorded"${selected("recorded", options.dataClass)}>Workspace records</option><option value="fixture"${selected("fixture", options.dataClass)}>Labelled fixture</option></select></label>
    <label>Region<select name="region"><option value=""${selected("", options.region)}>All regions</option><option value="abu_dhabi"${selected("abu_dhabi", options.region)}>Abu Dhabi</option><option value="dubai"${selected("dubai", options.region)}>Dubai</option><option value="sharjah"${selected("sharjah", options.region)}>Sharjah</option><option value="ajman"${selected("ajman", options.region)}>Ajman</option><option value="umm_al_quwain"${selected("umm_al_quwain", options.region)}>Umm Al Quwain</option><option value="ras_al_khaimah"${selected("ras_al_khaimah", options.region)}>Ras Al Khaimah</option><option value="fujairah"${selected("fujairah", options.region)}>Fujairah</option></select></label>
    <label class="workstreams-filter-popover" id="register-stage" style="position-anchor: --register-stage" popover>Stage<select name="stage"><option value=""${selected("", options.stage)}>All stages</option><option value="brief"${selected("brief", options.stage)}>Brief</option><option value="research"${selected("research", options.stage)}>Research</option><option value="qualification"${selected("qualification", options.stage)}>Qualification</option><option value="outreach"${selected("outreach", options.stage)}>Outreach &amp; negotiation</option><option value="comparison"${selected("comparison", options.stage)}>Comparison</option></select></label>
    <label class="workstreams-filter-popover" id="register-state" style="position-anchor: --register-state" popover>Case state<select name="state"><option value=""${selected("", options.state)}>All states</option><option value="needs_buyer"${selected("needs_buyer", options.state)}>Needs buyer</option><option value="running"${selected("running", options.state)}>Case processing</option><option value="queued"${selected("queued", options.state)}>Queued</option><option value="waiting"${selected("waiting", options.state)}>Waiting</option><option value="blocked"${selected("blocked", options.state)}>Blocked</option><option value="ready"${selected("ready", options.state)}>Decision ready</option><option value="recorded"${selected("recorded", options.state)}>Recorded</option><option value="not_started"${selected("not_started", options.state)}>Not started</option><option value="stopped"${selected("stopped", options.state)}>Stopped</option></select></label>
  </form>`;
}

function bannerMetrics(summary, data, page) {
  const counts = summary?.counts || {};
  const pageCounts = data?.counts || {};
  const values = page === "cases"
    ? [["Cases", counts.cases, 'data-case-register-view=""'], ["Needs buyer", counts.needs_buyer_cases, 'data-case-register-view="needs_buyer"'], ["Processing", counts.processing_cases, 'data-case-register-view="running"'], ["Area unresolved", counts.unmapped_cases]]
    : page === "suppliers"
      ? [["Supplier records", pageCounts.supplier_records], ["Cases", counts.cases], ["Needs buyer", counts.needs_buyer_cases], ["Current quotations", counts.current_quotations]]
      : page === "quotations"
        ? [["Current quotations", pageCounts.quotations], ["Replies to review", pageCounts.replies_needing_review], ["Cases", counts.cases], ["Supplier records", counts.supplier_records]]
        : [["Permitted observations", pageCounts.permitted_observations], ["Cases", counts.cases], ["Supplier records", counts.supplier_records], ["Area unresolved", counts.unmapped_cases]];
  return values;
}

const ref = item => item.display_reference || item.id.slice(-8).toUpperCase();
const initials = name => String(name||'?').split(/\s+/).map(s=>s[0]).slice(0,2).join('').toUpperCase();
function categoryMark(item) {
 const c=item.category_metadata;
 return `<span class="portfolio-category" style="--category-accent:${e(c?.accent||'var(--teal)')}">${c?.artwork_url?`<img src="${e(c.artwork_url)}" alt="">`:'<span aria-hidden="true">◇</span>'}<small>${e(c?.name||item.category_name||item.category||'Unassigned')}</small></span>`;
}
function recordColumns(page,item) {
 if(page==='cases') return [item.title,item.location?.label||'Location unresolved',item.buyer_attention?.reason||nextAction(item).label,stateLabel(item)];
 if(page==='suppliers') return [item.name,`${item.case_title||''} · Case-linked supplier record`,[item.website||'Website not recorded',buyerPlanningText(item.latest_quotation)].filter(Boolean).join(' · '),String(item.qualification_status||'Not assessed').replaceAll('_',' ')];
 if(page==='quotations') return [item.supplier_name,item.case_title,item.item_type==='raw_reply'?item.subject:[`Revision ${item.revision} · ${item.currency} ${item.commercial?.quoted_grand_total??item.unit_price??'Price not supplied'}`,buyerPlanningText(item)].filter(Boolean).join(' · '),item.item_type==='raw_reply'?'Reply needs review':'Terms recorded'];
 return [item.claim_key?.replaceAll('_',' '),item.supplier_name||item.case_title,item.source_label,item.evidence_status?.replaceAll('_',' ')];
}
function fact(name,value) {return `<div><dt>${e(name)}</dt><dd>${e(value??'Not recorded')}</dd></div>`;}
function recordDetail(page,item,expanded,options) {
 if(expanded.loading)return '<div class="portfolio-fold" role="status">Reading the saved record…</div>';
 if(expanded.error)return `<div class="portfolio-fold" role="alert">${e(expanded.error)}</div>`;
 const c=expanded.caseData;
 if(!c)return '';
 const caseAction=page==='cases'?nextAction(c):null;
 const target=caseAction?(caseAction.view||'desk'):page==='knowledge'?'evidence':'suppliers';
 const actionLabel=caseAction?(caseAction.view?caseAction.label:'Review current work'):page==='knowledge'?'Inspect source':'Review record';
 const supplier=c.suppliers?.find(s=>s.id===(item.supplier_id||item.id));
 let title,description,details;
 if(page==='cases') {title='Sourcing brief';description=c.description;details=fact('Requirements',c.requirements?.requirements?.length||0)+fact('Suppliers',c.suppliers?.length||0)+fact('Brief version',c.active_requirement_version);}
 else if(page==='suppliers') {title='Recorded identity';description=item.website||'No website recorded';details=fact('Qualification',item.qualification_status?.replaceAll('_',' '))+fact('Latest quotation',item.latest_quotation?`${item.latest_quotation.currency} · revision ${item.latest_quotation.revision}`:'None captured')+fact('Replies to review',item.pending_replies||0);}
 else if(page==='quotations') {title=item.item_type==='raw_reply'?'Original supplier reply':'Recorded terms';description=item.item_type==='raw_reply'?item.body:(buyerPlanningText(item)||item.case_title);details=fact('Lead time',item.lead_time_days!=null?`${item.lead_time_days} days`:null)+fact('Minimum order',item.minimum_order_quantity)+fact('Valid until',item.valid_until);}
 else {title='Source observation';description=item.passage;details=fact('Source',item.source_label)+fact('Observed',dateTime(item.observed_at))+fact('Scope',item.scope);}
 const canControl=options.roles?.includes('buyer');
 const canOperate=options.roles?.some(r=>['buyer','operator'].includes(r));
 return `<div class="portfolio-fold"><div class="portfolio-fold-copy"><span class="eyebrow">${e(title)}</span><p>${e(description||'No detail recorded.')}</p><dl>${details}</dl></div><div class="portfolio-fold-action"><strong>${e(page==='cases'?(item.buyer_attention?.reason||stateLabel(item)):page==='knowledge'?(item.freshness_warning||'Review the retained source'):recordColumns(page,item)[3])}</strong><button type="button" class="button button-secondary" data-portfolio-tools="${e(target)}">${e(actionLabel)} →</button><small>${e(c.display_reference||ref(c))} · ${e(c.title)}</small></div><footer><button type="button" data-portfolio-tools="evidence">Sources (${c.evidence?.length||0})</button><button type="button" data-portfolio-tools="suppliers">Suppliers (${c.suppliers?.length||0})</button>${page==='cases'&&canControl&&!options.toolsOpen?`<section data-record-section class="portfolio-category-edit"><h3 class="record-section-heading">Edit category</h3><form data-category-assignment><label>Category<select name="category_id"><option value="">Unassigned · keep original text</option>${(options.categories||[]).filter(x=>!x.archived_at||x.id===c.category_id).map(x=>`<option value="${e(x.id)}" ${x.id===c.category_id?'selected':''} ${x.archived_at?'disabled':''}>${e(x.name)}</option>`).join('')}</select></label><button type="submit">Save</button></form></section>`:''}${page==='suppliers'&&canOperate&&supplier&&!options.toolsOpen?`<label class="portfolio-logo-edit">Record logo<input type="file" data-supplier-logo="${e(supplier.id)}" accept="image/png,image/jpeg,image/webp"></label>${supplier.logo_asset_id?`<button type="button" data-logo-remove="${e(supplier.id)}">Remove logo</button>`:''}`:''}<span class="form-error" role="alert" hidden></span></footer></div><div id="portfolio-case-slot" ${options.toolsOpen?'':'hidden'}></div>`;
}
const registerNames = {
  cases: ['All sourcing cases', 'See what needs your decision and pick up the current work.', 'Sourcing case'],
  suppliers: ['Suppliers in cases', 'Review supplier records, qualification and current offers.', 'Supplier'],
  quotations: ['Quotations & replies', 'Review quoted terms and supplier replies alongside their case.', 'Quotation'],
  knowledge: ['Evidence & knowledge', 'Trace saved observations to their sources and current scope.', 'Observation'],
};

function groupFor(page, item) {
  if (page === 'cases') return item.buyer_attention?.needs_buyer
    ? ['Needs buyer', 'attention'] : item.execution?.state === 'running'
      ? ['Processing', 'active'] : ['Other cases', 'recorded'];
  if (page === 'quotations') return item.item_type === 'raw_reply'
    ? ['Replies to review', 'attention'] : ['Current quotations', 'recorded'];
  if (page === 'knowledge') return item.evidence_status === 'supported'
    ? ['Supported evidence', 'recorded'] : ['Supplier statements', 'active'];
  return [String(item.qualification_status || 'Not assessed').replaceAll('_', ' '), 'active'];
}

function portfolioRows(page, items, options) {
  const groups = new Map();
  for (const [index, item] of items.entries()) {
    const [label, tone] = groupFor(page, item);
    if (!groups.has(label)) groups.set(label, {label, tone, columns: 8, rows: []});
    const [title, context, signal, status] = recordColumns(page, item);
    const open = options.expanded?.id === item.id;
    const recordAction = `data-portfolio-record="${e(item.id)}"`;
    const updated = item.updated_at || item.sort_time || item.created_at;
    const name = title || 'Untitled record';
    const category = page === 'suppliers'
      ? `<span class="portfolio-supplier-logo">${item.logo_url ? `<img src="${e(item.logo_url)}" alt="">` : `<span>${e(initials(item.name))}</span>`}</span>`
      : categoryMark(item);
    groups.get(label).rows.push(`<tr class="workstreams-row" data-record-id="${e(item.id)}" data-selected="${open}">
      <td class="workstreams-ref">${e(ref(item))}</td><td>${category}</td>
      <td><button class="workstreams-name" type="button" data-portfolio-record="${e(item.id)}" aria-current="${open}" title="${e(name)}">${e(name)}</button></td>
      <td class="workstreams-muted" title="${e(context || '')}">${e(context || '—')}</td>
      <td class="portfolio-record-next" title="${e(signal || '')}">${e(signal || '—')}</td>
      <td class="portfolio-record-status" title="${e(status || '')}"><span class="workstreams-state" aria-hidden="true"></span>${e(status || '—')}</td>
      <td class="workstreams-muted"><time datetime="${e(updated || '')}" title="UAE time">${e(dateTime(updated))}</time></td>
      <td>${workstreamRowMenu({id: `portfolio-row-menu-${index}`, name, action: recordAction})}</td>
    </tr>`);
  }
  return [...groups.values()].map(workstreamGroup).join('');
}

function caseViews(options) {
  const views = [['', 'All cases'], ['needs_buyer', 'Needs buyer'], ['running', 'Processing']];
  return `<nav class="workstreams-tabs" aria-label="Case views">${views.map(([key, label]) =>
    `<button type="button" data-case-register-view="${key}" aria-pressed="${key === (options.state || '')}">${label}</button>`).join('')}</nav>`;
}

function headerFilter(name, label, active) {
  return `<button type="button" class="workstreams-header-filter" popovertarget="register-${name}" style="anchor-name: --register-${name}" aria-label="${label}" data-filter-active="${Boolean(active)}" title="${label}"><span aria-hidden="true">▿</span></button>`;
}

function portfolioTable(page, items, options) {
  const subject = registerNames[page][2];
  const headings = ['Reference', page === 'suppliers' ? 'Logo' : 'Category', subject,
    page === 'cases' ? 'Location' : 'Context', page === 'cases' ? 'Next step' : page === 'knowledge' ? 'Source' : 'Details',
    'Status', 'Updated', 'Open'];
  const empty = page === 'suppliers' ? 'No suppliers linked to your cases match this view. Saved suppliers are available in Directory.'
    : `No recorded ${page === 'knowledge' ? 'observations' : page} match this view.`;
  return tableRegion(`${subject} register`, `<table class="workstreams-table portfolio-register-table" aria-label="${subject} register">
    <colgroup><col class="register-ref"><col class="register-category"><col><col class="register-context"><col class="register-signal"><col class="register-state"><col class="register-date"><col class="register-open"></colgroup>
    <thead><tr>${headings.map((label, index) => `<th scope="col">${index === 7 ? '<span class="centre-sr-only">Open</span>' : label}${index === 1 ? headerFilter('category', 'Filter category', options.categoryId) : index === 4 ? headerFilter('stage', 'Filter case stage', options.stage) : index === 5 ? headerFilter('state', 'Filter case state', options.state) : ''}</th>`).join('')}</tr></thead>
    ${portfolioRows(page, items, options) || `<tbody><tr><td class="workstreams-empty" colspan="8">${empty}</td></tr></tbody>`}
  </table>`);
}

export function renderPortfolioWorkspace(page, payload, options = {}) {
  const supplierDirectory=page==='suppliers'&&options.supplierView!=='cases';
  const supplierTabs=page==='suppliers'?`<nav class="supplier-view-tabs workstreams-tabs" aria-label="Supplier views"><button type="button" data-supplier-view="directory" aria-current="${supplierDirectory?'page':'false'}">Directory</button><button type="button" data-supplier-view="cases" aria-current="${!supplierDirectory?'page':'false'}">Used in cases</button></nav>`:'';
  if(supplierDirectory)return `<div class="supplier-workspace centre-workspace">${renderSupplierDirectory(options.directory,{principal:options.principal,cases:options.cases,tabs:supplierTabs})}</div>`;
  const summary = payload?.summary;
  const data = page === "cases" ? (payload?.data || summary) : payload?.data;
  const items = data?.items || [];
  const [title, description] = registerNames[page];
  const searchState = options.searchState || {query:"",scope:searchDefaults(),status:"idle",groups:[]};
  const current=items.find(item=>item.id===options.expanded?.id);
  const detail=current?`<section class="portfolio-selected-record" aria-labelledby="portfolio-record-heading"><h2 id="portfolio-record-heading" tabindex="-1">${e(ref(current))} · ${e(recordColumns(page,current)[0])}</h2>${recordDetail(page,current,options.expanded,options)}</section>`:'';
  return `<div class="portfolio-workspace centre-workspace" data-page="${e(page)}" data-search-active="${Boolean(normalizeSearchQuery(searchState.query))}">
    ${centreBanner({page, title, description, metrics: bannerMetrics(summary, data, page), fixture: summary?.data_class === 'fixture', search: renderSavedSearchForm(searchState,'portfolio-search-input',{hero:true})})}
    ${supplierTabs || (page === 'cases' ? caseViews(options) : '')}
    ${renderSavedSearchWorkspace(searchState)}
    <div class="portfolio-controls">${portfolioFilters(options)}
    <label class="portfolio-category-filter workstreams-filter-popover" id="register-category" style="position-anchor: --register-category" popover>Category<select data-portfolio-category><option value="">All categories</option>${(options.categories||[]).map(c=>`<option value="${e(c.id)}" ${options.categoryId===c.id?'selected':''}>${e(c.name)}${c.archived_at?' · Archived':''}</option>`).join('')}</select></label></div>
    ${environmentBar(summary, options.error)}
    ${options.loading && !data ? '<p role="status">Loading the current workspace…</p>' : `
    <section class="portfolio-list workstreams-register"><header><h2>${registerNames[page][2]} register</h2><span>${data?.total ?? 0} ${data?.total === 1 ? 'record' : 'records'} · Updated ${e(dateTime(data?.as_of))}</span></header>
      ${portfolioTable(page, items, options)}
      ${options.pageNotice ? `<p class="portfolio-page-notice" role="status">${e(options.pageNotice)}</p>` : ""}
      ${data?.next_cursor ? `<div class="portfolio-pagination"><span>${items.length} of ${data.total} records shown</span><button type="button" data-action="portfolio-more">Load next 50</button></div>` : ""}
    </section>`}
    ${detail}
    ${page==="knowledge"?renderDirectory(options.directory,{dataClass:options.dataClass,principal:options.principal,cases:options.cases}):""}
  </div>`;
}
