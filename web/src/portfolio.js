import {nextAction} from './cases/presentation.js';
import {renderDirectory,renderSupplierDirectory} from './directory.js';
import {renderSavedSearch, searchDefaults, normalizeSearchQuery} from './components/saved-search.js?v=20261017-command-final';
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
    <label>Stage<select name="stage"><option value=""${selected("", options.stage)}>All stages</option><option value="brief"${selected("brief", options.stage)}>Brief</option><option value="research"${selected("research", options.stage)}>Research</option><option value="qualification"${selected("qualification", options.stage)}>Qualification</option><option value="outreach"${selected("outreach", options.stage)}>Outreach &amp; negotiation</option><option value="comparison"${selected("comparison", options.stage)}>Comparison</option></select></label>
    <label>State<select name="state"><option value=""${selected("", options.state)}>All states</option><option value="needs_buyer"${selected("needs_buyer", options.state)}>Needs buyer</option><option value="running"${selected("running", options.state)}>Case processing</option><option value="queued"${selected("queued", options.state)}>Queued</option><option value="waiting"${selected("waiting", options.state)}>Waiting</option><option value="blocked"${selected("blocked", options.state)}>Blocked</option><option value="ready"${selected("ready", options.state)}>Decision ready</option><option value="recorded"${selected("recorded", options.state)}>Recorded</option><option value="not_started"${selected("not_started", options.state)}>Not started</option><option value="stopped"${selected("stopped", options.state)}>Stopped</option></select></label>
  </form>`;
}

function compactCounts(summary, data, page) {
  const counts = summary?.counts || {};
  const pageCounts = data?.counts || {};
  const values = page === "cases"
    ? [["Cases", counts.cases], ["Processing", counts.processing_cases], ["Needs buyer", counts.needs_buyer_cases], ["Area unresolved", counts.unmapped_cases]]
    : page === "suppliers"
      ? [["Supplier records", pageCounts.supplier_records], ["Cases", counts.cases], ["Needs buyer", counts.needs_buyer_cases], ["Current quotations", counts.current_quotations]]
      : page === "quotations"
        ? [["Current quotations", pageCounts.quotations], ["Replies to review", pageCounts.replies_needing_review], ["Cases", counts.cases], ["Supplier records", counts.supplier_records]]
        : [["Permitted observations", pageCounts.permitted_observations], ["Cases", counts.cases], ["Supplier records", counts.supplier_records], ["Area unresolved", counts.unmapped_cases]];
  return `<dl class="portfolio-counts">${values.map(([label, value]) => `<div><dt>${e(label)}</dt><dd>${value ?? "—"}</dd></div>`).join("")}</dl>`;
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
 return `<div class="portfolio-fold"><div class="portfolio-fold-copy"><span class="eyebrow">${e(title)}</span><p>${e(description||'No detail recorded.')}</p><dl>${details}</dl></div><div class="portfolio-fold-action"><strong>${e(page==='cases'?(item.buyer_attention?.reason||stateLabel(item)):page==='knowledge'?(item.freshness_warning||'Review the retained source'):recordColumns(page,item)[3])}</strong><button type="button" class="button button-secondary" data-portfolio-tools="${e(target)}">${e(actionLabel)} →</button><small>${e(c.display_reference||ref(c))} · ${e(c.title)}</small></div><footer><button type="button" data-portfolio-tools="evidence">Sources (${c.evidence?.length||0})</button><button type="button" data-portfolio-tools="suppliers">Suppliers (${c.suppliers?.length||0})</button>${page==='cases'&&canControl&&!options.toolsOpen?`<section data-record-section class="portfolio-category-edit"><h3 class="record-section-heading">Edit category</h3><form data-category-assignment><label>Category<select name="category_id"><option value="">Unassigned · keep original text</option>${(options.categories||[]).filter(x=>!x.archived_at||x.id===c.category_id).map(x=>`<option value="${e(x.id)}" ${x.id===c.category_id?'selected':''} ${x.archived_at?'disabled':''}>${e(x.name)}</option>`).join('')}</select></label><button type="submit">Save</button></form></section>`:''}${page==='suppliers'&&canOperate&&supplier&&!options.toolsOpen?`<label class="portfolio-logo-edit">Record logo<input type="file" data-supplier-logo="${e(supplier.id)}" accept="image/png,image/jpeg,image/webp"></label>${supplier.logo_asset_id?`<button type="button" data-logo-remove="${e(supplier.id)}">Remove logo</button>`:''}`:''}<span class="form-error" role="alert" hidden></span></footer><div id="portfolio-case-slot" ${options.toolsOpen?'':'hidden'}></div></div>`;
}
function portfolioRows(page,items,options) {
 return items.map(item=>{const cols=recordColumns(page,item),open=options.expanded?.id===item.id;
 return `<article class="portfolio-record" data-record-id="${e(item.id)}"><button class="portfolio-row" type="button" data-portfolio-record="${e(item.id)}" aria-current="${open?'true':'false'}" aria-label="${e([ref(item),item.category_metadata?.name||item.category_name||item.category||'Unassigned',...cols,dateTime(item.updated_at||item.sort_time||item.created_at)].join(' · '))}" title="${e([ref(item),item.category_metadata?.name||item.category_name||item.category||'Unassigned',...cols].join(' · '))}"><span class="portfolio-reference">${e(ref(item))}</span>${page==='suppliers'?`<span class="portfolio-supplier-logo">${item.logo_url?`<img src="${e(item.logo_url)}" alt="">`:`<span>${e(initials(item.name))}</span>`}</span>`:categoryMark(item)}<span class="portfolio-record-title"><strong>${e(cols[0])}</strong><small>${e(cols[1])}</small></span><span class="portfolio-record-next">${e(cols[2])}</span><span class="portfolio-record-status">${e(cols[3])}</span><time datetime="${e(item.updated_at||item.sort_time||item.created_at||'')}" title="UAE time">${e(dateTime(item.updated_at||item.sort_time||item.created_at))}</time><i aria-hidden="true">→</i></button></article>`;}).join('');
}

export function renderPortfolioWorkspace(page, payload, options = {}) {
  const supplierDirectory=page==='suppliers'&&options.supplierView!=='cases';
  const supplierTabs=page==='suppliers'?`<nav class="supplier-view-tabs" aria-label="Supplier views"><button type="button" data-supplier-view="directory" aria-current="${supplierDirectory?'page':'false'}">Directory</button><button type="button" data-supplier-view="cases" aria-current="${!supplierDirectory?'page':'false'}">Used in cases</button></nav>`:'';
  if(supplierDirectory)return `<div class="supplier-workspace">${supplierTabs}${renderSupplierDirectory(options.directory,{principal:options.principal,cases:options.cases})}</div>`;
  const summary = payload?.summary;
  const data = page === "cases" ? (payload?.data || summary) : payload?.data;
  const items = data?.items || [];
  const rows=portfolioRows(page,items,options);
  const current=items.find(item=>item.id===options.expanded?.id);
  const detail=current?`<section class="portfolio-selected-record" aria-labelledby="portfolio-record-heading"><h2 id="portfolio-record-heading" tabindex="-1">${e(ref(current))} · ${e(recordColumns(page,current)[0])}</h2>${recordDetail(page,current,options.expanded,options)}</section>`:'';
  return `<div class="portfolio-workspace" data-page="${e(page)}" data-search-active="${Boolean(normalizeSearchQuery(options.searchState?.query))}">
    ${supplierTabs}
    <header class="portfolio-dashboard-head"><div><span class="eyebrow">${summary?.data_class==='fixture'?'LABELLED FIXTURE':'YOUR WORKSPACE'}</span><h2>${({cases:'Case overview',suppliers:'Suppliers in cases',quotations:'Quotations & replies',knowledge:'Evidence overview'})[page]}</h2><p>${({cases:'See what needs your decision and continue the current brief.',suppliers:'Follow supplier records, qualification and current offers.',quotations:'Review recorded terms and supplier replies in their case.',knowledge:'Trace saved observations to their sources and current scope.'})[page]}</p></div></header>
    ${renderSavedSearch(options.searchState || {query:"",scope:searchDefaults(),status:"idle",groups:[]})}
    ${compactCounts(summary, data, page)}
    <div class="portfolio-controls">${portfolioFilters(options)}
    <label class="portfolio-category-filter">Category<select data-portfolio-category><option value="">All categories</option>${(options.categories||[]).map(c=>`<option value="${e(c.id)}" ${options.categoryId===c.id?'selected':''}>${e(c.name)}${c.archived_at?' · Archived':''}</option>`).join('')}</select></label></div>
    ${environmentBar(summary, options.error)}
    ${options.loading && !data ? '<p role="status">Loading the current workspace…</p>' : `
    <section class="portfolio-list"><header><div><span class="eyebrow">${summary?.data_class === "fixture" ? "LABELLED FIXTURE" : "RECORDED WORKSPACE"}</span><h2>${data?.total ?? 0} ${page === "knowledge" ? "observations" : page} in this view</h2></div><span>Updated ${e(dateTime(data?.as_of))}</span></header>
      <div class="portfolio-table-head" aria-hidden="true"><span>Reference</span><span>${page==='suppliers'?'Logo':'Category'}</span><span>${page==='cases'?'Sourcing case':page==='suppliers'?'Supplier':page==='quotations'?'Quotation':'Observation'}</span><span>${page==='cases'?'Next step':'Context'}</span><span>Status</span><span>Updated</span><span></span></div>${rows || `<div class="portfolio-empty"><h3>${page==='suppliers'?'No suppliers linked to your cases in this view.':`No recorded ${e(page==='knowledge'?'observations':page)} match this view.`}</h3><p>${page==='suppliers'?'Your saved directory suppliers are available in Directory.':'Change the search or open a sourcing case. Missing data is not replaced with demo content.'}</p></div>`}
      ${options.pageNotice ? `<p class="portfolio-page-notice" role="status">${e(options.pageNotice)}</p>` : ""}
      ${data?.next_cursor ? `<div class="portfolio-pagination"><span>${items.length} of ${data.total} records shown</span><button type="button" data-action="portfolio-more">Load next 50</button></div>` : ""}
    </section>`}
    ${detail}
    ${page==="knowledge"?renderDirectory(options.directory,{dataClass:options.dataClass,principal:options.principal,cases:options.cases}):""}
  </div>`;
}
