import { researchChatTurns, researchVisibleTurns, renderResearchApproval, renderResearchChat, renderResearchSuggestions } from './research-chat.js';
import {renderResearchReport} from './research-report.js?v=20261022-report-consistency-v1';
import {renderWorkingSheet,sheetBack} from './working-sheet.js?v=20261011-icon-placement';
import {formatReply as researchReply, renderPending as researchPending, renderMessage, renderChatInput, renderConversationHelp, renderAgentMethod, renderAgentSetup, renderAssistanceStatus, chatAction, renderChatChoices, attachmentTools, renderSpecialistChatFrame, renderCaseLimitsLink, renderSpecialistCaseNavigation} from './conversation.js?v=20261011-icon-placement';
import { escapeHtml as e } from '../comparisons/table.js?v=20261009-buyer-context-2';
import { renderResearchMethods, renderResearchOrder } from './research-methods.js?v=20261009-research-methods';
import {formatTokens} from '../components/token-counts.js';
import {roleLabel} from './roles.js';
import { renderInspectedSupplierComparison, renderPublicSupplierComparison, researchSourceLink } from './research-supplier-comparison.js';

import {renderResearchHistory} from './research-conversation.js';

const maxInitialResearchMinutes = 60;
const stateNames = { prepared:'Ready to review', answer_ready:'Answer ready', internal_only:'Internal records only', needs_review:'Evidence needs review', queued:'Queued', running:'Researching', paused:'Paused', limit:'Allowance reached', unavailable:'Connection needed', failed:'Action needs review', changed:'Brief changed', needs_detail:'A detail from you will help', ready_for_qualification:'Findings ready', diminishing_returns:'Partial research result', no_candidates:'No supported candidates found', stopped:'Stopped' };
const control = (action, text, primary=false) => `<button type="button" class="button ${primary?'button-primary':'button-secondary'}" data-research-control="${action}">${text}</button>`;
const localRunTime = new Intl.DateTimeFormat('en-AE', {dateStyle:'medium',timeStyle:'short',timeZone:'Asia/Dubai'});
const compactRunTime = new Intl.DateTimeFormat('en-GB', {day:'numeric',month:'short',hour:'2-digit',minute:'2-digit',hourCycle:'h23',timeZone:'Asia/Dubai'});
const shortDate = value => value && Number.isFinite(Date.parse(value)) ? localRunTime.format(new Date(value)) : 'Date unavailable';
const runDeadline = (value,compact=false) => value && Number.isFinite(Date.parse(value))
  ? `<time datetime="${e(value)}"${compact?` title="${e(shortDate(value))} GST" aria-label="${e(shortDate(value))} GST"`:''}>${e(compact?compactRunTime.format(new Date(value)):shortDate(value))} GST</time>` : 'Not recorded';
const researchWindowContext = data => !data.goal_first ? '' : data.research?.state
  ? `<p class="small-note">Research window deadline: ${runDeadline(data.research.state.deadline)}. The original research window continues while waiting. A reply does not renew this deadline.</p>`
  : '<p class="small-note">These initial limits apply to the case. A reply does not create a new allowance.</p>';

export {formatReply as researchReply, renderPending as researchPending} from './conversation.js?v=20261011-icon-placement';

export const researchActionLabel=action=>action?.input?.task==='research_review'?({scan:'Checking saved source sections',adjudicate:'Checking combined evidence'}[action.input.review_stage]||'Checking final evidence'):action?.input?.task==='research_intake'?'Interpreting your research request':({model:'Planning the next research step',read:'Reading a source',map:'Exploring a website',search:'Searching permitted local information'}[action?.kind]||'Research action');

export function researchStep(action) {
  const label=researchActionLabel(action);
  const status={running:'In progress',completed:'Saved',interrupted:'Interrupted · usage retained',failed:'Needs review'}[action.status]||action.status;
  return `<li data-step-state="${e(action.status)}"><i class="research-step-symbol" aria-hidden="true">${action.status==='completed'?'✓':action.status==='running'?'':action.status==='interrupted'?'Ⅱ':'!'}</i><div><strong>${label}</strong><p>${e(action.input?.query||action.input?.url||action.result?.decision?.rationale||(action.input?.task==='research_intake'?'Interpreting the details you provided.':'Preparing the next research action.'))}</p><small>${e(status)} · <time>${e(shortDate(action.started_at))}</time></small></div></li>`;
}

export function renderResearchAttemptUsage(data) {
  const research=data.research,actions=research?.actions||[];
  if(['queued','running'].includes(research?.status)||
    actions.some(action=>action.status==='running'&&(!research.request_key||!action.request_key||action.request_key===research.request_key)))return '';
  const action=actions.findLast(item=>item.kind==='model'),model=action?.result?.model;
  if(typeof data.id!=='string'||!data.id||typeof action?.id!=='string'||!action.id||action.case_id!==data.id||typeof action.model_call_id!=='string'||!action.model_call_id||action.model_call_id!==model?.attempt_id||!['completed','failed','interrupted'].includes(action.status))return '';
  const component=(value,name,direction)=>{
    if(value==null)return `${name} not reported`;
    try{return `${formatTokens(value)} ${direction}`;}catch{return `${name} unavailable`;}
  };
  const usage=model.not_sent===true?'No provider request':model.input_units==null&&model.output_units==null?'Usage not reported':`${component(model.input_units,'Input','in')} · ${component(model.output_units,'Output','out')}`;
  return `<p class="chat-caption" data-research-attempt="${e(action.id)}"><span>Latest Research attempt</span><span class="chat-usage">${e(usage)}</span></p>`;
}


export function researchModeHelp(mode) {
  const lanes={saved:'Saved public sources, permitted saved cases and your private directory only. No new website reads or crawling.',private:'Your permitted private directory only. No public discovery or website reads.',case:'Permitted saved evidence from this case only. No public discovery or website reads.',public:'Public saved sources and permitted finite public discovery. Your private directory and saved cases are excluded.',all:'All permitted saved sources, cases and private records, plus permitted finite public discovery.'};
  return (lanes[mode]||lanes.saved)+' Private records stay local. '+(['all','public'].includes(mode)?'Public ceilings: up to 200 HTTP attempts / 64 MiB / 20 new domains / three pages per domain, reduced by current permissions, remaining quotas and the confirmed time. ':'')+'Supplier contact and purchases stay disabled.';
}
export function syncResearchPlan(form) {
  if(form?.id!=='research-start-form')return;
  const value=name=>form.elements.namedItem(name)?.value||'';
  form.querySelector('[data-research-plan-goal]').textContent=value('goal');
  const limits=form.dataset?.researchWindow==='goal-first'?`${value('max_requests')} total case requests / ${value('minutes')} initial minutes`:`${value('max_requests')} requests / ${value('minutes')} minutes`;
  form.querySelector('[data-research-plan-summary]').textContent=`${value('location')||'Area still open'} · ${value('depth')} depth · ${limits}`;
  form.querySelector('[data-research-mode-help]').textContent=researchModeHelp(value('source_mode'));
}

function researchLeads(data) {
  const research = data.research;
  return research?.report?.suppliers || research?.state?.candidates || [];
}

function publicIndexOutOfScope(research) {
  return research?.state?.report_retrieval?.pools?.public_index?.status==='out_of_scope';
}

function savedRecordChecks(research) {
  const pools=research?.state?.report_retrieval?.pools;
  if (!pools) return [];
  const labels = {saved_case:'Saved cases', internal_directory:'Supplier directory', public_index:'Public supplier index'};
  const outcomes = {
    zero:'checked, no matches', out_of_scope:'outside its reviewed coverage',
    disabled:'not available in this search', denied:'access unavailable',
    failed:'could not check', blocked:'check blocked',
  };
  return Object.entries(labels).map(([key,label])=>{
    const pool=pools[key];
    const count=pool?.records_returned;
    const outcome=pool?.status==='results'&&Number.isInteger(count)
      ? `checked, ${count} matching ${count===1?'record':'records'}`
      : outcomes[pool?.status] || 'check not recorded';
    return `${label} · ${outcome}`;
  });
}

export function renderResearchChatResult(data, values={}, {offerEvidence=false}={}) {
  const research = data.research, report = research?.report;
  const rows = researchLeads(data);
  const coverage = savedRecordChecks(research);
  if (!rows.length && (!research || (!report && !coverage.length) ||
      ['queued','running','prepared','needs_detail'].includes(research.status))) return '';
  const current = research.state?.review_current === true && !research.is_stale;
  const area = report?.request?.area || research.state?.location;
  const where = area ? ` for ${area}` : '';
  const summary = rows.length
    ? `Saved records · I found ${rows.length} possible supplier${rows.length === 1 ? '' : 's'}${where}.`
    : publicIndexOutOfScope(research)
      ? `The saved public index didn’t cover this request${where}. Here’s what the saved records returned.`
      : coverage.length
        ? `The saved records checked didn’t support a supplier lead${where}.`
        : `I have no supported supplier lead${where}. See the run details for which checks finished.`;
  const leads = rows.map(row => {
    const line = current && row.summary_review_status === 'reviewed' && row.proposed_summary?.length <= 300
      ? row.proposed_summary
      : '';
    return `<li class="explore-lead"><strong>${e(row.name)}</strong>${line ? `<p>${e(line)}</p>` : ''}
      ${!offerEvidence && row.source_id ? chatAction('View source',`data-research-source="${e(row.source_id)}"`) : ''}</li>`;
  }).join('');
  const pendingReview = rows.length && rows.some(row => !(current && row.summary_review_status === 'reviewed'));
  if(data.goal_first&&data.research_online?.sources?.some(source=>source.comparison)&&!report?.recommendation?.handover_available)
    return renderMessage('research',values,`<div class="research-saved-check"><p>${e(summary)}</p>${chatAction('Saved knowledge','data-agent-section="research-sources"')}</div>`,{key:'research-findings-'+research.request_key});
  return renderMessage('research',values,`<p>${e(summary)}</p>${rows.length ? `<ul class="research-saved-leads">${leads}</ul>` : ''}
    ${pendingReview ? '<p class="small-note">Saved matches still need a supplier-fit review.</p>' : ''}
    ${!rows.length&&coverage.length?`<ul class="explore-checked">${coverage.map(line=>`<li>${e(line)}</li>`).join('')}</ul>`:''}
    ${!rows.length && research.state?.index_only && !data.research_online && !data.research_web_search?.requests ? '<p>This run checked saved records only. It made no live web requests.</p>' : ''}
    ${current && report?.recommendation?.handover_available ? chatAction('Review leads for Qualification','data-agent-section="research-work-tools"',true) : ''}`,
    {key:'research-findings-'+research.request_key,metadata:current && report?.review?.status==='reviewed'?'Current source review complete':''});
}

function renderExploreChoices() {
  return renderChatChoices('What would you like to do?',[
    {title:'Explore the evidence',detail:'See the sources and what still needs checking',attributes:'data-agent-section="research-sources"'},
    {title:'Start a fresh search',detail:'Review a new request before searching',attributes:'data-explore-compose'},
  ]);
}

function renderExploreNextStep() {
  return `<form class="chat-choice-card chat-question-card" id="research-next-step">
    <fieldset><legend>What would you like to do next?</legend>
      <label><input type="radio" name="next_step" value="supplier" required>
        <span><strong>Add a supplier you know</strong><small>Save a name and website to this case</small></span></label>
      <label><input type="radio" name="next_step" value="activity" required>
        <span><strong>See what I checked</strong><small>Open the saved search history</small></span></label>
    </fieldset>
    <button type="submit" class="button button-primary">Continue</button>
  </form>`;
}

function renderRegistryDetails(detail) {
  const {address, email, phone} = detail.contacts;
  const map = 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(address);
  return `<dl class="explore-registry-details">
    ${phone?`<div><dt>Phone</dt><dd>${e(phone)}</dd></div>`:''}
    ${email?`<div><dt>Email</dt><dd>${e(email)}</dd></div>`:''}
  </dl>
  <div class="explore-registry-links">
    ${researchSourceLink(detail.source_url, 'Registry contact details')}
    ${researchSourceLink(map, 'Find listed address')}
    ${researchSourceLink(detail.certificate_url, 'Certificate and industry scope')}
  </div>`;
}

function renderOnlineSources(online) {
  const options = online.refinement?.options || [];
  const evidenceOrder = source => source.sector_match?.coverage === 'full' ? 2 : Number(Boolean(source.certificate_scope));
  return [...online.sources].sort((a, b) => evidenceOrder(b) - evidenceOrder(a)).map(source => {
    const registry = source.kind === 'register';
    const directory = source.kind === 'directory';
    const directoryFit = source.product_mentioned ? 'Watch details in the mall directory' : 'Mall directory lead · product details unconfirmed';
    const fit = options.filter(option => source.fit?.[option.value]).map(option => option.label);
    const excerpt = 'online-evidence-' + source.id;
    const sector = source.sector_match, cert = source.certificate_scope;
    return `<li class="explore-lead-card"><div>
      <h4>${researchSourceLink(source.url, source.name)}</h4>
      <p class="explore-lead-fit">${registry ? e(source.scope)+' · '+e(source.reference) : directory ? directoryFit : fit.map(e).join(' · ') || 'Supplier describes the requested service'}</p>
      ${registry ? `<p>${e(source.registry_detail?.contacts.address || source.location)}</p>
        ${source.registry_detail ? renderRegistryDetails(source.registry_detail) : ''}
        <small>Listed as ${e(source.status)}. ${source.registry_detail && !sector ? 'Review the certificate for industry coverage and confirm availability with the supplier.' : !sector ? 'Confirm exact ' + e(online.scope) + ' scope and availability.' : ''}</small>`
        : `<button class="text-button explore-lead-excerpt" type="button" data-explore-gap="${e(excerpt)}"
          aria-controls="${e(excerpt)}" aria-expanded="false">${directory?'Read the directory listing':'Read the supplier’s wording'}</button>
          <blockquote id="${e(excerpt)}" hidden>${researchReply(source.passage)}</blockquote>`}
      ${sector&&cert?`<div class="explore-sector-evidence">
        <strong>${e(sector.label)} · IAF ${e(sector.code)} · ISO 9001:${e(cert.edition)}</strong>
        <small>${sector.coverage==='limited'?'Limited scope. Check the activities covered in the certificate.':'Full sector as listed on the certificate. Confirm the audit scope with the supplier.'} Certificate valid through ${e(cert.valid_until)}.</small>
        ${researchSourceLink(cert.source_url+'#page='+sector.page, `Read the scope on page ${sector.page}`)}
      </div>`:''}
      <footer><small>${registry ? researchSourceLink(source.source_url, source.source_name) : directory ? e(source.source_name) : 'Supplier website'}
        · Checked ${e(shortDate(source.checked_at))}</small>
      ${online.status==='running'||source.may_review===false?'':chatAction('Review in Qualification', `data-online-lead="${e(source.id)}"`)}</footer>
    </div></li>`;
  }).join('');
}

function renderShortlistStartingPoints(online) {
  const filter = online.refinement;
  if (online.status === 'running' || !filter || online.industry?.selected) return '';
  const issuers = online.sources.filter(source => source.certificate_scope);
  if (issuers.length && ['all', 'certification'].includes(filter.choice)) {
    const names = issuers.map(source => e(source.name)).join(', ');
    const internal = online.sources.filter(source => source.fit?.['internal-audit']).map(source => e(source.name));
    return `<p><strong>For certification, start with ${names}.</strong> Choose your industry to check the scope in the official ${issuers.length===1?'certificate':'certificates'}.</p>
      ${filter.choice === 'all' && internal.length ? `<p>For internal audit, start with <strong>${internal.join(', ')}</strong>. The supplier’s wording is on the card.</p>` : ''}`;
  }
  if (filter.choice !== 'all') return '';
  const choices = filter.options.filter(option => option.value !== 'all');
  if (choices.length < 2) return '';
  const coveringAll = online.sources.filter(source => choices.every(option => source.fit?.[option.value]));
  if (coveringAll.length !== 1) return '';
  const labels = new Intl.ListFormat('en', {style:'long', type:'conjunction'}).format(choices.map(option => option.label.toLowerCase()));
  return `<p><strong>Start with ${e(coveringAll[0].name)} if you want to compare the options.</strong> Its source describes ${e(labels)}.</p>`;
}

function renderShortlistChoices(online) {
  const filter = online.refinement;
  if (!filter || online.status === 'running') return '';
  return `<form id="research-refine-form" class="explore-chat-approval explore-approval-card">
    <fieldset>
      <legend>${e(filter.question)}</legend>
      ${filter.options.map(option => `<label><input type="radio" name="choice" value="${e(option.value)}" required
        ${option.value === filter.choice ? 'checked' : ''}>
        <span>${e(option.label)} <small>· ${e(option.count)} ${option.count === 1 ? 'lead' : 'leads'}</small></span>
      </label>`).join('')}
    </fieldset>
    <input type="hidden" name="basis" value="${e(online.basis)}">
    <button class="button" type="submit">Update shortlist</button>
    <p class="form-error" role="alert" hidden></p>
  </form>`;
}

function renderIndustryChoices(online) {
  const industry = online.industry;
  if (!industry?.options.length || online.status === 'running' || online.refinement?.choice === 'internal-audit') return '';
  return `<form id="research-industry-form" class="explore-chat-approval explore-approval-card">
    <label for="research-industry-code"><strong>Which industry needs certification?</strong></label>
    <select id="research-industry-code" name="industry_code" required>
      <option value="">Choose an industry</option>
      ${industry.options.map(option=>`<option value="${e(option.code)}"${option.code===industry.selected?' selected':''}>
        ${e(option.label)} · IAF ${e(option.code)}
      </option>`).join('')}
    </select>
    <input type="hidden" name="basis" value="${e(online.basis)}">
    <button class="button" type="submit">Check certificate scope</button>
    <p class="form-error" role="alert" hidden></p>
  </form>`;
}

function savedPublicPages(pages) {
  if(!pages?.length)return '';
  return `<section class="research-panel-section"><h3>Saved public pages (${pages.length})</h3>
    <p>Research automatically includes eligible saved pages. Name an item to check it, or ask about “those suppliers” to keep the previous sources.</p>
    ${pages.map(page=>`<article class="research-evidence-supplier">
      <strong>${researchSourceLink(page.url,page.name)}</strong>
      <p class="small-note">${e(page.item)} · Checked ${e(shortDate(page.checked_at))}</p>
      ${page.broader_area?'<p class="small-note">UAE-wide page · Local delivery and service unconfirmed</p>':''}
      ${page.kind==='partial'?`<p>Partial match · These details may describe different options.</p>
        ${page.excerpts.map(line=>`<blockquote>${e(line)}</blockquote>`).join('')}`:''}
      ${page.comparison?.rate_note?`<p>Published rate · <q>${e(page.comparison.rate_note)}</q> Confirm the total.</p>`:''}
      ${page.comparison?.price?`<p>Listed price · ${e(page.comparison.price)}</p>`:''}
    </article>`).join('')}
    <p>Confirm availability, quantities and timing with the supplier.</p></section>`;
}

function partialPages(online,compact=false) {
  const pages=online?.partial_sources||[];
  if(!pages.length)return '';
  return `<section class="research-panel-section"><h3>Partial matches (${pages.length})</h3>
    <p>These pages mention parts of your request. The details may describe different options.</p>
    ${pages.map(page=>`<article class="research-evidence-supplier"><strong>${researchSourceLink(page.url,page.name)}</strong>
      <p class="small-note">${e(page.item)} · Checked ${e(shortDate(page.checked_at))}</p>
      ${compact?'':page.excerpts.map(line=>`<blockquote>${e(line)}</blockquote>`).join('')}</article>`).join('')}
    <p>Confirm the exact specification, quantity and timing with the supplier.</p></section>`;
}

function renderExploreOnline(data,values) {
  const online=data.research_online;
  if(!online)return '';
  const sources=renderOnlineSources(online);
  const comparison=renderInspectedSupplierComparison(online.sources,online.area,
    (data.research_web_search?.items || []).map(entry=>entry.item), data.research_web_search?.service_items);
  const running=online.status==='running';
  const available=online.status==='available';
  const refinement=online.refinement;
  const selected=refinement?.options.find(option=>option.value===refinement.choice && option.value!=='all');
  const industry=online.industry;
  const sector=industry?.options.find(option=>option.code===industry.selected);
  const compact=Boolean(comparison&&!running&&!available&&!refinement&&!industry?.selected&&online.sources.every(source=>source.kind==='supplier'));
  const heading=sector?`Certificate scope · ${e(sector.label)}`:sources?(selected?e(selected.label):`${online.sources.length} public ${online.sources.length===1?'lead':'leads'} for ${e(online.area)}`):running?'Checking public sources'
    :selected?'No sourced matches for this choice'
    :online.status==='blocked'?'Public search did not start'
    :online.status==='partial'?'Online check incomplete'
    :online.partial_sources?.length?'The pages support only part of this request'
    :researchLeads(data).length||data.research_saved_pages?.length?'No additional supplier pages saved':'No checked page supported a supplier match for this request';
  const checked=(online.checks||[]).filter(check=>!['queued','running'].includes(check.status)).length;
  const saved=(online.checks||[]).filter(check=>check.status==='saved').length;
  const nextCheck = {
    'ISO 9001': 'For external certification, confirm the exact accreditation scope for your industry. For internal audit, confirm the audit scope and deliverables.',
    'branded shirts': 'Before requesting quotes, confirm the minimum order, whether the supplier can use your artwork, and delivery timing.',
  }[online.scope] || (online.directory_catalogue ? 'These listings identify retailers. Ask for current stock, bulk pricing and delivery before shortlisting.' : '');
  const shortlist=compact||available&&!checked ? '' : renderMessage('research',values,`<div class="explore-online-result"><h3>${heading}</h3>
    ${saved?`<p>Reused ${saved} current public ${saved===1?'source':'sources'} already saved in Saqr.</p>`:''}
    ${running?`<p role="status">${checked} of ${online.checks.length} sources processed. Leads appear as their evidence is saved.</p>`:''}
    ${online.status==='partial'?'<p>Some pages could not be checked. See the source details for their status.</p>':''}
    ${online.blocked_reason?`<p>${e(online.blocked_reason)} Update the case’s Working limits to search online.</p>`:''}
    ${industry?.selected?`<p class="small-note">${online.sources.length} listed for this industry · ${industry.absent} checked without a listing · ${industry.unknown} awaiting certificate evidence.</p>`:''}
    ${renderShortlistStartingPoints(online)}
    ${selected&&!sources?'<p>The public sources checked did not support a lead for this choice. Try another option.</p>':''}
    ${renderShortlistChoices(online)}
    ${renderIndustryChoices(online)}
    ${sources?`<ul class="explore-source-list explore-shortlist">${sources}</ul>`:''}
    ${sources&&nextCheck&&!running?`<p class="small-note">${e(nextCheck)}</p>`:''}
    <div class="chat-actions">${refinement&&!running&&online.sources.length>3?chatAction('Refine shortlist','data-shortlist-choices'):''}
      ${chatAction(industry?.selected ? 'See certificate coverage' : 'Online source details','data-agent-section="research-online-sources"')}</div></div>`,{key:'research-online-results'});
  const autoStart=available && online.automatic === true;
  const approved=autoStart ? renderMessage('research',values,`<div class="explore-online-result">
    <p role="status" data-approved-crawl-status>Checking ${e(online.offer_sources.map(source=>source.name).join(', '))} within your approved limit.</p>
    <p class="small-note">Up to ${e(online.max_requests)} web requests · ${e(online.max_bytes / 1048576)} MiB</p>
  </div>`,{key:'research-online-auto'}) : '';
  const offer=available && !autoStart && !data.goal_first ? renderMessage('research',values,`<form id="research-online-form" class="explore-chat-approval explore-approval-card">
      <h3>${online.directory_catalogue?'Find retailers for':online.catalogue?'Search public catalogues for':'Search online for'} ${e(online.scope)}?</h3>
      <p>${sources?'I can check these additional public sources.':`I found no leads in the saved sources checked for ${e(online.area)}. I can check these public sources next.`}</p>
      ${online.directory_catalogue?'<p>I’ll check the mall’s public directory for brand-name watch retailers and follow up to four listings. Results come back here in chat. This uses Saqr’s crawler. No supplier messages are sent.</p>':online.catalogue?'<p>Saqr reads the listed supplier catalogues and follows relevant product links on those sites. This uses no search API and sends no messages to suppliers.</p>':''}
      <ul>${online.offer_sources.map(source=>`<li>${researchSourceLink(source.url, source.name)}</li>`).join('')}</ul>
      <p class="small-note">${online.max_requests ? `Up to ${e(online.max_requests)} web requests${online.max_bytes ? ` · ${e((online.max_bytes / 1048576).toLocaleString('en', {maximumFractionDigits: 3}))} MiB` : ''} · AED ${e(online.max_cost_aed)} crawler limit`
        : `The current collection ${({bytes:'data', cost:'cost'})[online.limited_by] || 'request'} allowance is used up.`}</p>
      <input type="hidden" name="basis" value="${e(online.basis)}">
      <input type="hidden" name="offer_basis" value="${e(online.offer_basis)}">
      <button class="button button-primary" type="submit"${online.max_requests?'':' disabled'}>Search online</button>
      <p class="form-error" role="alert" hidden></p>
    </form>`,{key:'research-online-offer',status:'approval'}) : '';
  const comparisonTurn=comparison && !running && !available
    ? renderMessage('research',values,`${compact?`<div class="research-shortlist-status"><strong>${online.sources.length} checked ${online.sources.length===1?'page':'pages'}</strong>${online.status==='partial'?'<button type="button" class="text-button" data-agent-section="research-run-usage">Some checks incomplete</button>':''}</div>`:''}${comparison}`,{key:'research-inspected-comparison'}) : '';
  const partial=!running&&!available&&partialPages(online);
  return shortlist+approved+offer+comparisonTurn+(partial?renderMessage('research',values,partial,{key:'research-partial-pages'}):'');
}

function renderWebSearch(data,values) {
  const result = data.research_web_search;
  if (!result || data.research_online?.sources?.length) return '';
  const notes = {
    running: 'Checking Tavily for public supplier pages.',
    zero: 'Tavily returned no usable supplier links for this request.',
    expired: 'The case’s public search window ended before Tavily could start.',
    setup_required: 'Tavily needs a server API key before it can search.',
    quota_exhausted: 'Saqr has reserved this month’s free Tavily allowance.',
    needs_public_terms: 'Start the request with a short public product or service name to search Tavily.',
    insufficient_requests: 'The case request cap cannot cover one search per item. Review Working limits on the right.',
    interrupted: 'The web search stopped before Saqr could save the results.',
    failed: result.reason || 'Tavily could not complete the search.',
  };
  const links = result.links || [];
  const body = links.length
    ? renderPublicSupplierComparison(links, data.research?.state?.location, result.historical)
    : `<p role="status">${e(notes[result.status] || '')}</p>`;
  return renderMessage('research',values,body,{key:'research-web-search'});
}

function renderPublicSearchNextStep(data) {
  const online = data.research_online;
  const discovery = data.research_web_search;
  if(data.goal_first&&online?.status==='available'&&online.automatic!==true){
    return '<div class="research-public-next"><p>Online checks are waiting for current case limits. Review Working limits above.</p></div>';
  }
  if (discovery || !data.research_browser_search || online?.sources?.length
      || online?.status === 'running' || (online?.status === 'available' && online.max_requests)) {
    return '';
  }
  const limits = data.mandate?.public_research;
  const canSetLimits = data.id && data.goal_first && data.local_research_available && !limits?.discover_web
    && data.status !== 'stopped';
  return `<div class="research-public-next">
    <p>${canSetLimits
      ? 'Review Working limits above to continue with public sources.'
      : 'There’s no further public supplier check available for this request.'}</p>
    ${chatAction('Add a supplier', 'data-agent-section="research-saved-tools" data-sheet-target="research-add-supplier"')}
  </div>`;
}

function renderOnlineDetails(online) {
  if(!online?.checks?.length)return '';
  const outcomes={completed:'Checked',saved:'Current saved source',needs_refresh:'Needs a fresh check',
    outside_window:'Outside the current collection window',partial:'Check incomplete',stopped:'Stopped',queued:'Queued',running:'Checking',paused:'Paused'};
  const sector = online.industry?.options.find(option => option.code === online.industry.selected);
  const groups = [
    ['Awaiting current certificate evidence', online.industry?.pending_sources],
    ['Sector absent from checked certificate', online.industry?.checked_without_sector],
  ];
  return `<section id="research-online-sources" class="sheet-view explore-section" data-sheet-view hidden>
    ${sheetBack('research')}
    ${sector?`<h3>Certificate coverage · ${e(sector.label)}</h3>${groups.map(([label, sources]) => sources?.length
      ? `<h4>${e(label)}</h4><ul class="explore-source-list">${sources.map(source =>
        `<li>${researchSourceLink(source.url, source.name)}</li>`).join('')}</ul>` : '').join('')}`:''}
    <h3>Online source details</h3><ul class="explore-source-list">${online.checks.map(check=>
      `<li>${researchSourceLink(check.url, check.name)}
      <small>${e(outcomes[check.status]||check.status)} · ${e(check.published)} saved</small></li>`).join('')}</ul>
  </section>`;
}

function researchChatTitle(data, purchase, location) {
  if (data.goal_first) {
    // The adjacent brief label already contains its location. A truncated first
    // message can display an obsolete quantity after the buyer changes it.
    const items = (data.research_web_search?.items || []).map(row=>row.item).filter(Boolean);
    if (items.length) return [...new Set(items)].join(' · ');
    if (purchase || data.research_online?.scope) return purchase || data.research_online.scope;
    const savedItems = [...new Set((data.research_saved_pages || []).map(page=>page.item).filter(Boolean))];
    if (savedItems.length) return savedItems.join(' · ');
  }
  if (purchase && location) return `${purchase} for ${location}`;
  return purchase || data.title || 'Research chat';
}

function renderEvidenceMap(data) {
  const savedSources = new Map((data.research?.state?.sources || []).map(source => [source.id,source]));
  return researchLeads(data).map((row,index) => {
    const sources = [...new Set([row.source_id,...(row.evidence_sources || []).map(source => source.source_id)])]
      .map(id => savedSources.get(id)).filter(Boolean);
    const gaps = (row.gaps || []).filter(Boolean);
    const gapId = `explore-gaps-${index}`;
    const status = (row.status || 'Saved lead').replace('Public lead — needs evidence review', 'Review pending');
    return `<li class="explore-map-lead">
      <div class="explore-map-root"><strong>${e(row.name)}</strong><small>${e(status)}</small></div>
      <ul class="explore-map-branches">
        ${sources.map(source => `<li><button type="button" class="explore-map-node" data-research-source="${e(source.id)}" aria-label="View source${sources.length===1?'':': '+e(source.title || 'Saved source')}">
          <strong>${sources.length===1?'Source':e(source.title || 'Source')}</strong>
        </button></li>`).join('')}
        ${gaps.length ? `<li class="explore-map-gap-action"><button type="button" class="explore-map-node" data-explore-gap="${gapId}" aria-controls="${gapId}" aria-expanded="false" aria-label="${gaps.length} ${gaps.length===1?'point':'points'} to check">
          <strong>${gaps.length} open</strong>
        </button></li>` : ''}
      </ul>
      ${gaps.length ? `<ul class="explore-map-gaps" id="${gapId}" hidden>${gaps.map(gap=>`<li>${e(gap)}</li>`).join('')}</ul>` : ''}
    </li>`;
  }).join('');
}

function renderResearchSources(data, id = "research-sources") {
  const map = renderEvidenceMap(data);
  const online = data.research_online;
  const publicSources = online?.sources?.filter(source => source.id) || [];
  const checked = savedRecordChecks(data.research);
  const checkItems = checked.map(line=>`<li>${e(line)}</li>`).join('');
  const compactCheckItems = checked.map(line=>{
    const [label,outcome] = line.split(' · ');
    const summary = (outcome || '').replace(/^checked, /,'').replace(/^(\d+) matching (records?)$/,'$1 $2');
    return `<li title="${e(line)}"><span>${e(label)}</span><small>${e(summary)}</small></li>`;
  }).join('');
  let savedContent = '';
  if (map) {
    savedContent = `<div class="research-panel-section"><header class="research-panel-heading"><h3>Saved matches</h3>
      <span>${researchLeads(data).length}</span></header>
      <ul class="explore-map" aria-label="Supplier leads and their evidence">${map}</ul></div>
      ${checkItems ? `<div class="research-panel-section"><h3>Saved-record checks</h3><ul class="research-check-list">${compactCheckItems}</ul></div>` : ''}`;
  } else if (publicSources.length || online?.partial_sources?.length || data.research_saved_pages?.length) {
    if (checkItems) {
      savedContent = `<div class="explore-initial-check"><button type="button" class="text-button"
        data-explore-gap="research-initial-check" aria-controls="research-initial-check" aria-expanded="false">Initial saved-record check</button>
        <ul id="research-initial-check" hidden>${checkItems}</ul></div>`;
    }
  } else {
    const empty = data.research?.report ? 'No supporting sources were saved for this run.' : 'Sources will appear here as research saves them.';
    savedContent = `<h3>Saved sources</h3>${checkItems ? `<ul>${checkItems}</ul>` : `<p>${empty}</p>`}`;
  }
  const sourceGroups=new Map();
  for(const source of publicSources){const label=source.item||online.scope||'Checked sources';if(!sourceGroups.has(label))sourceGroups.set(label,[]);sourceGroups.get(label).push(source);}
  const itemOrder=(data.research_web_search?.items||[]).map(entry=>entry.item);
  const groupOrder=item=>{const position=itemOrder.indexOf(item);return position<0?Number.MAX_SAFE_INTEGER:position;};
  const incomplete=(online?.checks||[]).filter(check=>!['completed','saved'].includes(check.status)).length;
  return `<section id="${id}" class="sheet-view explore-section" data-sheet-view>
    ${publicSources.length ? `<div class="research-source-state"><strong>${publicSources.length} checked ${publicSources.every(source=>source.kind==='supplier')?(publicSources.length===1?'page':'pages'):(publicSources.length===1?'reference':'references')}</strong>${incomplete?`<span>${incomplete} ${incomplete===1?'check':'checks'} incomplete</span>`:''}</div>
      ${[...sourceGroups].sort(([left],[right])=>groupOrder(left)-groupOrder(right)).map(([item,sources])=>`<div class="research-source-group"><h3>${e(item)} <span>${sources.length}</span></h3><ul>${sources.map(source=>`<li><div><strong>${e(source.name)}</strong><small>${e(source.comparison?.area||source.source_name||'Checked public page')}</small></div><button type="button" data-research-online-source="${e(source.id)}" aria-label="View saved source for ${e(source.name)}">Source</button></li>`).join('')}</ul></div>`).join('')}` : ''}
    ${publicSources.length&&savedContent?`<div class="research-saved-disclosure"><button type="button" class="text-button" data-explore-gap="${id}-saved" aria-expanded="false" aria-controls="${id}-saved">Saved knowledge <span>${researchLeads(data).length} matches</span></button><div id="${id}-saved" hidden>${savedContent}</div></div>`:savedContent}
    ${savedPublicPages(data.research_saved_pages)}
    ${partialPages(online,true)}
    ${!data.id?'<div class="research-panel-section"><h3>Recent chats</h3><div data-research-recent></div></div>':''}
    ${renderPublicSearchNextStep(data)}
    ${online?.checks?.length || data.research ? `<div class="research-panel-actions">
      ${online?.checks?.length ? chatAction('Online checks','data-agent-section="research-online-sources" aria-label="See online checks"') : ''}
      ${data.research ? chatAction('Research record','data-agent-section="research-current-work" aria-label="Open research record"') : ''}
    </div>` : ''}
    ${data.id ? `<div class="research-tools-disclosure"><button class="text-button" type="button" data-explore-gap="${id}-tools" aria-controls="${id}-tools" aria-expanded="false">Research tools &amp; setup</button><div class="explore-utility-links" id="${id}-tools" hidden>
      ${chatAction('Research tools','data-agent-section="research-work-tools"')}
      ${chatAction('Saved work','data-agent-section="research-saved-tools"')}
      ${chatAction('Setup','data-agent-section="agent-setup-controls"')}
      ${chatAction('How it works','data-agent-section="agent-method-research"')}
    </div></div><p class="research-source-boundary">A checked page supports its listed facts. Supplier qualification stays open.</p>` : ''}
  </section>`;
}

function renderOnlineRunHistory(online, discovery) {
  if (!online?.run_history?.length && !discovery?.requests) return '';
  const stages = {queued:'Queued',running:'Checking',completed:'Checked',partial:'Check incomplete',
    stopped:'Stopped',paused:'Paused',failed:'Check failed'};
  const requestCount = count => Number.isInteger(count) ? `${count} web ${count === 1 ? 'request' : 'requests'}` : 'Request count unavailable';
  return `<section class="research-run-checks"><h4>Public web activity</h4><ul class="explore-source-list">
    ${discovery?.requests ? `<li><div><strong>Web discovery</strong><span>${e(stages[discovery.status] || discovery.status)}</span></div>
      <small>${e(requestCount(discovery.requests))}</small></li>` : ''}
    ${(online?.run_history || []).map(run=>`
    <li><div><strong>${e(run.name)}</strong><span>${e(stages[run.status] || run.status)}</span></div>
      <small>${e(shortDate(run.at))} · ${e(requestCount(run.requests))}</small>
      ${run.reason ? `<small>${e(run.reason)}</small>` : ''}
      ${run.reserved_bytes ? '<small>Some data usage is still reserved.</small>' : ''}
    </li>`).join('')}</ul></section>`;
}
function renderRunBudget(data) {
  const run = data.research, state = run?.state, limits = state?.limits;
  if (!limits) return '';
  const used = run.usage?.requests, max = limits.max_requests;
  const measured = Number.isInteger(used) && used >= 0 && Number.isInteger(max) && max > 0;
  const deadline = Date.parse(state.deadline);
  const ended = Number.isFinite(deadline) && deadline <= Date.now();
  const scope = data.mandate?.public_research;
  return `<section class="research-run-budget" aria-label="Research allowance summary">
    <div class="research-run-counter"><span>Research requests</span><strong>${measured ? `${used} / ${max}` : 'Not recorded'}</strong></div>
    ${measured ? `<meter aria-label="Research requests used" min="0" max="${max}" value="${Math.min(used,max)}"></meter>` : ''}
    <dl class="research-run-facts">
      ${state.initial_minutes == null ? '' : `<div><dt>Initial window</dt><dd>${e(state.initial_minutes)} min</dd></div>`}
      ${data.goal_first ? `<div><dt>${ended ? 'Window ended' : 'Deadline'}</dt><dd>${runDeadline(state.deadline,true)}</dd></div>` : ''}
      ${scope ? `<div><dt>Public web cap</dt><dd>${e(scope.max_requests)} requests · AED ${e(scope.max_cost_aed)}
        ${scope.minutes == null ? '' : `<small>${e(scope.minutes)} min approval window</small>`}</dd></div>` : ''}
    </dl>
    ${data.goal_first && Number.isFinite(deadline) ? '<p class="small-note">New research uses this window. Saved-evidence answers stay local.</p>' : ''}
  </section>`;
}
function renderResearchUsage(data, interpretationLimits, id = "research-run-usage") {
  const research=data.research, review=research?.report?.review, budget=data.operating_budget;
  const holds=(budget?.reservations || []).filter(row=>['uncertain','overrun'].includes(row.status));
  const needsReview=holds.length || budget?.legacy_usage_unknown
    || (budget?.needs_reconciliation && !(budget.reservations || []).some(row=>row.status==='reserved'));
  const publicRuns=data.research_online?.run_history||[];
  const measuredPublic=publicRuns.length&&publicRuns.every(run=>Number.isInteger(run.requests))&&Number.isInteger(data.research_web_search?.requests||0);
  const publicUsed=measuredPublic?publicRuns.reduce((sum,run)=>sum+run.requests, data.research_web_search?.requests||0):null;
  const publicCap=data.mandate?.public_research;
  return `<section id="${id}" class="sheet-view explore-section research-run-panel" data-sheet-view hidden>
    <header class="research-run-header"><h3>Run &amp; usage</h3></header>
    <div class="research-run-state"><strong>${research ? e(stateNames[research.status] || 'Saved research') : 'No research run yet'}</strong>
      ${review?.total_items ? `<small>${e(review.completed_items || 0)} of ${e(review.total_items)} statements checked</small>` : ''}
    </div>
    ${publicCap?`<div class="research-public-metrics"><div><strong>${publicUsed==null?'—':publicUsed}</strong><span>Recorded public requests<small>Current cap ${e(publicCap.max_requests)}</small></span></div><div><strong>AED ${e(publicCap.max_cost_aed)}</strong><span>Public spend cap</span></div></div>`:''}
    ${needsReview ? `<div class="explore-charge" role="status">
      <strong>Earlier AI charge needs review</strong>
      ${holds.map(row=>`<p>${data.operating_budget?.accounting_status==='unsupported'?'Amount unavailable':`AED ${e(row.status==='overrun'?row.charged_aed:row.reserved_aed)}`} ${row.status==='overrun'?'recorded over the allowance':'reserved'}</p>`).join('')}
      <p>Paid work in this case is blocked until the charge is reviewed.</p>
    </div>` : ''}
    ${renderResearchAttemptUsage(data)}
    ${renderRunBudget(data)}${interpretationLimits || ''}
    ${data.research_online?.status === 'running' ? '<p role="status">Checking approved public sources.</p>' : ''}
    ${renderOnlineRunHistory(data.research_online,data.research_web_search)}
    ${research ? `<div class="chat-actions research-run-actions">
      ${data.status!=='stopped'&&['queued','running'].includes(research.status) ? control('pause','Pause research',true) : ''}
      ${chatAction('Run history','data-research-detail="activity"')}
      ${research.state?.limits ? chatAction('Research allowance','data-research-detail="allowance"') : ''}
    </div>` : ''}
  </section>`;
}

const researchEntryMessages = '<div data-research-intake-replies role="status"></div><div data-research-entry-pending hidden></div>';

// A saved match is an intermediate result while public checks are in flight.
// Derive the visible phase from the case so reloads never restart a timer or job.
export function researchProgress(data, starting=false) {
  if (!data) return ['idle',''];
  const {research, research_chat:chat, research_online:online, research_web_search:web}=data;
  if (data.status==='stopped'||research?.status==='stopped') return ['attention','Stopped'];
  if (chat) {
    if (chat.awaiting_event_date || !chat.area || Object.keys(chat.pending_details||{}).length)
      return ['waiting','Waiting for your reply'];
    if (starting && chat.can_check_saved) return ['working','Checking saved records'];
    return ['waiting',chat.can_check_saved?'Ready to check records':'Review search setup'];
  }
  if (['queued','running'].includes(research?.status))
    return ['working',research.status==='queued'?'Research queued':research.state?.index_only?'Checking saved records':'Checking evidence'];
  if (web?.status==='running') return ['working','Finding supplier pages'];
  if (online?.status==='running') {
    const checks=online.checks||[];
    const done=checks.filter(c=>!['queued','running'].includes(c.status)).length;
    return ['working','Checking pages'+(checks.length?' · '+done+' of '+checks.length+' done':'')];
  }
  if (online?.status==='available' && online.automatic) return ['working','Preparing page checks'];
  if (['failed','paused','limit','unavailable','needs_review','changed'].includes(research?.status))
    return ['attention',research.status==='paused'?'Research paused':'Research needs review'];
  if (online?.status==='blocked') return ['attention','Public checks blocked'];
  if (online?.status==='available') return ['waiting','Review public checks'];
  if (web && ['failed','interrupted','expired','quota_exhausted','insufficient_requests','setup_required','needs_public_terms'].includes(web.status))
    return ['attention','Public search incomplete'];
  if (online?.status==='partial'||web?.status==='partial') return ['attention','Finished with gaps'];
  if (online?.status==='completed'||web?.status==='zero') return ['done','Checks finished'];
  if (web?.status==='completed') return ['done','Search finished'];
  if (research?.status==='needs_detail') return ['waiting','Waiting for your reply'];
  if (research?.state?.index_only) return ['done','Saved records checked'];
  return ['idle',''];
}

function renderResearchLayout({messages = '', composer, details, title = '', context = '', draft = false, data = null, progress = researchProgress(data)}) {
  const [phase, label]=progress;
  const prefix = draft ? 'entry-' : '';
  const sources = prefix + 'research-sources';
  const usage = prefix + 'research-run-usage';
  const headingId = draft ? 'research-entry-heading' : 'agent-heading';

  const chat = `<section class="research-conversation specialist-conversation" aria-labelledby="${headingId}">
      <header class="agent-conversation-head explore-chat-head">
        <h2 id="${headingId}" tabindex="-1">${e(roleLabel('research'))} chat</h2>
        <span class="research-status" data-research-progress data-phase="${phase}" role="status" aria-live="polite" aria-atomic="true">${e(label)}</span>
        <p class="explore-chat-context" id="${prefix}research-chat-title">${e([title, context].filter(Boolean).join(' · ') || 'New research')}</p>
        ${renderConversationHelp(prefix+'research-conversation-help', 'Enter sends; Shift+Enter adds a line. Sources and run details stay beside the conversation.')}
      </header>
      <div id="${prefix}research-conversation-scroll" class="conversation-messages" role="region" aria-label="Research conversation" tabindex="0">${messages}</div>
      ${composer}
    </section>`;
  const panel = `<aside class="agent-work-column agent-sheet" id="${prefix}research-work-scroll" data-sheet-view="${sources}" data-chat-side-panel aria-label="Research details" tabindex="0">
      <header class="research-details-head"><h2>Research details</h2>
      <nav class="sheet-navigation explore-details-nav${data ? ' has-working-limits' : ''}" aria-label="Research details sections">
        <button type="button" data-agent-section="${sources}" aria-current="page">Sources</button>
        <button type="button" data-agent-section="${usage}">Run &amp; usage</button>
        ${data ? renderCaseLimitsLink(data,{tab:true}) : ''}
      </nav></header>
      <div class="sheet-viewport">${details}</div>
    </aside>`;
  return renderSpecialistChatFrame(chat, panel);
}

export function renderResearchWorkspace(data, health, content) {
  return `<div class="content-limit agent-workspace agent-research explore-chat-first"${data ? ` data-goal-workspace data-case-id="${e(data.id)}"` : ''}>
    ${renderSpecialistCaseNavigation('research',data,health)}
    <div class="goal-main"><div${data?' id="goal-thread-scroll"':''}>${content}</div></div>
  </div>`;
}

export function renderResearchEntry({allowAttachments = false} = {}) {
  const layout = renderResearchLayout({
    draft:true,
    messages:researchEntryMessages,
    composer:renderNewResearchComposer({allowAttachments}),
    details:renderResearchSources({},'entry-research-sources') + renderResearchUsage({},null,'entry-research-run-usage'),
  });
  return renderResearchWorkspace(null,null,layout);
}

function renderNewResearchComposer({fresh=false,allowAttachments=false}={}) {
  const inputId = fresh ? 'research-fresh-message' : 'agent-start-message';
  const formId = fresh ? 'research-fresh-form' : 'agent-direct-form';
  const input = renderChatInput({
    id:inputId, placeholder:'Message Supplier Intelligence…', minLength:2, maxLength:4000,
  });
  return `<div class="agent-composer-dock"><form id="${formId}" class="agent-form agent-composer" data-agent="research" data-research-entry>
    <label class="sr-only" for="${inputId}">Message Supplier Intelligence</label>
    ${fresh ? input : input.replace('name="message"', 'name="description"')}
    <div class="specialist-entry-tools">
      <span class="small-note">${fresh ? 'Continue this conversation. New research task starts a separate purchase.' : 'Talk here, or describe what you need to source.'}</span>
      ${allowAttachments ? attachmentTools() : ''}
    </div>
    <p class="form-error" role="alert" hidden></p>
  </form>
    <p class="small-note research-chat-notice">AI replies share your message and recent chat. Saved-evidence answers stay local.</p>
  </div>`;
}

export function renderResearch(data, health={}, values={}) {
  const research=data.research, state=research?.state, active=data.status!=='stopped'&&['queued','running'].includes(research?.status);
  const connected=health.search?.configured ?? Boolean(health.search?.provider && health.search.provider!=='unconfigured');
  const intakeOnly=health.local_fixture_intake===true&&data.local_research_available!==true;
  const selfServe=data.local_research_available===true;
  const settling=data.status!=='stopped'&&research?.status==='paused'&&
    (research.actions||[]).some(action=>action.request_key===research.request_key&&action.status==='running');
  const busy=active||settling;
  const chat=data.research_chat;
  const starting=Boolean(health.researchStarting && chat?.can_check_saved && data.status!=='stopped');
  const researchReady=data.research_assistance?.can_send===true;
  const searchScope=health.search?.scope;
  const stopped=data.status==='stopped';
  const findingsReadOnly=stopped||research?.status==='stopped'||Boolean(state?.draft_changed);
  const handoffReadOnly=findingsReadOnly||state?.review_current!==true;
  const proposed=state?.intake_proposal||state;
  const conversationReadOnly=stopped||research?.status==='stopped';
  const originalGoal=String(proposed?.goal||data.description||'');
  const longGoal=originalGoal.length>4000;
  const goal=longGoal?'':originalGoal;
  const location=proposed?.location||(/unknown|unconfirmed|unspecified|requires confirmation|tbd/i.test(data.jurisdiction)?'':data.jurisdiction);
  const initialMinutes = state?.initial_minutes ?? (data.goal_first ? maxInitialResearchMinutes : 15);
  const initialRequests = state?.limits?.max_requests ?? (data.goal_first ? 20 : 16);
  const limitSummary = data.goal_first ? `${initialRequests} total case requests / ${initialMinutes} initial minutes` : `${initialRequests} requests / ${initialMinutes} minutes`;
  const interpretationLimits = `<section data-record-section id="research-interpretation-allowance" class="agent-task-details">
    <h3 class="record-section-heading">${data.goal_first?'Case research limits':'Reply allowance'}</h3>
    <div class="agent-fields">
      <label>Case request limit<input form="research-prepare-form" name="max_requests" type="number" min="4" max="${state?200:40}" value="${initialRequests}" ${state?'readonly':''}></label>
      <label>Initial minutes<input form="research-prepare-form" name="minutes" type="number" min="1" max="${maxInitialResearchMinutes}" value="${initialMinutes}" ${state?'readonly':''}></label>
    </div>
    <p class="small-note">Each interpretation is one model request. No web search starts until you review the goal and press Start research.${data.goal_first?'':' Waiting for your reply uses no research time.'}</p>
    ${researchWindowContext(data)}
    ${data.goal_first&&state?chatAction('Review allowance','data-research-detail="allowance"'):''}
  </section>`;
  const setup=`<form id="research-start-form" class="agent-form research-plan-form"${data.goal_first?' data-research-window="goal-first"':''}><div class="research-plan-summary"><span class="eyebrow">PROPOSED RESEARCH</span><p data-research-plan-goal>${e(goal||'Add a focused research goal. Your full request remains saved in this case.')}</p><small data-research-plan-summary>${e(location||'Area still open')} · ${e(state?.depth||'standard')} depth · ${limitSummary}</small></div><label title="Optional number of distinct supplier options. Several pages from one company still count as one option.">Supplier options wanted<input name="target_supplier_count" type="number" min="1" max="100" value="${e(state?.target_supplier_count??(data.goal_first?'':5))}"></label><label>Sources to use<select name="source_mode">${[['all','All permitted sources'],['saved','Saved only'],['public','Public only'],['case','This case only'],['private','My private directory only']].map(([key,label])=>`<option value="${key}" ${key===(proposed?.source_mode||'all')?'selected':''}>${label}</option>`).join('')}</select></label><p class="small-note" data-research-mode-help>${e(researchModeHelp(proposed?.source_mode||'all'))}</p><section data-record-section id="research-search-preferences" data-area-needed="${!location&&proposed?.mode!=='overview'}" class="agent-task-details" ><h3 class="record-section-heading">Adjust goal, area or search preferences</h3><label>What are you looking for?<textarea name="goal" required minlength="10" maxlength="4000" rows="2">${e(goal)}</textarea></label><div class="agent-fields"><label>Service area · required for local suppliers<input name="location" minlength="2" maxlength="160" value="${e(location)}" placeholder="City or operating area"></label><label>Research depth<select name="depth">${[['quick','Quick'],['standard','Standard'],['deep','Deep']].map(([key,text])=>`<option value="${key}" ${key===(state?.depth||'standard')?'selected':''}>${text}</option>`).join('')}</select></label></div><div class="agent-fields"><label>Research purpose<select name="mode">${[['suppliers','Find suppliers'],['overview','Understand the market'],['company','Investigate a company']].map(([key,text])=>`<option value="${key}" ${key===(proposed?.mode||'suppliers')?'selected':''}>${text}</option>`).join('')}</select></label><label>Category<select name="category_group"><option value="">Choose if useful</option>${(health.research_categories||[]).map(name=>`<option ${name===proposed?.category_group?'selected':''}>${e(name)}</option>`).join('')}</select></label></div><label>Specific purchase<input name="specific_purchase" maxlength="240" value="${e(proposed?.specific_purchase||'')}" placeholder="For example: R6 Scholar research robot arms"></label>${location&&data.jurisdiction&&!/unconfirmed|unknown|unspecified|tbd/i.test(data.jurisdiction)?`<label class="small-note"><input name="area_override_confirmed" type="checkbox"> If I change the area, use it for this research only. Saved case area: ${e(data.jurisdiction)}.</label>`:''}<p class="small-note">A general market overview can leave the area open. Local availability needs supplier confirmation.</p></section><section data-record-section id="research-allowance-setup" class="agent-allowance-setup"><h3 class="record-section-heading">Research allowance · separate from your purchase budget</h3><p>Every search, page read and model request counts. The initial window includes source review and any re-review.</p><div class="agent-fields"><label>Maximum requests for this case<input name="max_requests" type="number" min="4" max="${state?200:40}" required value="${initialRequests}" ${state?'readonly':''}></label><label>Initial time · minutes<input name="minutes" type="number" min="1" max="${maxInitialResearchMinutes}" required value="${initialMinutes}" ${state?'readonly':''}></label></div><p class="small-note">AI input and output are capped. ${research?.price_rates_zero===true?'Configured model/API rates are zero; local infrastructure costs remain separate.':research?.price_rates_zero===false?'Configured AED rates support a cost estimate.':research?.rate_accounting_status==='unsupported'?'Rates unavailable — review required.':'Current rates and allowances are checked before dispatch.'}</p></section><div class="agent-actions"><button type="submit" class="button button-primary" ${stopped||busy||intakeOnly||(selfServe&&!researchReady)?'disabled':''}>${connected?'Start research':'Review saved records'}</button><span class="small-note">${intakeOnly?'This workspace can save requests. Research runs are disabled.':selfServe&&!researchReady?'Review AI setup to start research.':'Requirements stay unchanged.'}</span></div><p class="form-error" role="alert" hidden></p></form>`;
  const turns=researchVisibleTurns(chat?.conversation||state?.conversation||[]);
  // Only the owner-private thread carries the model acknowledgement. Never copy it into shared case evidence.
  const history=data.specialist_chats?.research;
  const first=turns[0]?.text||chat?.original||originalGoal;
  const acknowledgement=history?.case_id===data.id && history?.turns?.findLast(turn=>
    !turn.case_context_id && turn.intent==='sourcing' && turn.status==='succeeded' && turn.message===first && turn.reply);
  if(acknowledgement && turns[0]?.role==='buyer')turns.splice(1,0,{role:'saqr',text:acknowledgement.reply});
  const composerBlocked=busy||conversationReadOnly;
  const setupBlocked=!researchReady;
  const review=research?.report?.review;
  const reviewStopped=research?.status==='failed'&&Number.isInteger(review?.total_items)&&review.total_items>0;
  const expired=Boolean(state?.deadline&&Date.parse(state.deadline)<=Date.now());
  const budgetHeld=Boolean(data.operating_budget?.needs_reconciliation);
  const freshSearch=selfServe&&health.goal_first_entry===true&&!stopped&&!busy&&Boolean(research)&&
    (expired||budgetHeld||['failed','limit','unavailable','diminishing_returns','ready_for_qualification','no_candidates','answer_ready','stopped'].includes(research.status));
  const blockers=(data.research_assistance?.blockers || []).filter(b=>b.code!=='budget_uncertain');
  const showAssistance=!freshSearch&&!researchReady&&!busy&&!expired&&(!budgetHeld||blockers.length>0);
  const chatProgress=researchProgress(data,starting);
  const showNextStep=freshSearch && chatProgress[0]!=='working';
  const offerEvidence = showNextStep && researchLeads(data).length > 0;
  const comparisonShown = data.goal_first && data.research_online?.sources?.some(source=>source.kind==='supplier'&&source.comparison);
  const showReason=!budgetHeld||!/(usage|charge|spend|budget)/i.test(research?.reason||'');
  const attention=['needs_review','failed','limit','unavailable','changed','paused','stopped'].includes(research?.status)&&research?.reason
    ? reviewStopped && offerEvidence
      ? `<div class="explore-run-note"><button class="text-button" type="button" data-agent-section="research-run-usage">Source review incomplete · ${e(review.completed_items ?? 0)} of ${e(review.total_items)} ↗</button></div>`
      : renderMessage('research',values,`<h3>${reviewStopped?'Source review stopped':e(stateNames[research.status]||'Research needs attention')}</h3>${reviewStopped?`<p>${e(review.completed_items??0)} of ${e(review.total_items)} statements checked. The saved leads are provisional.</p>`:''}${showReason?`<p>${e(research.reason)}</p>`:''}${!budgetHeld?`<p>${expired?'This run’s approval window ended.':'Your saved work and usage remain in this case.'}</p>`:''}<div class="chat-actions">${chatAction('Review the run','data-agent-section="research-run-usage"')}</div>`,{key:'research-attention-'+research.request_key+'-'+research.status,status:'failed'}) : '';
  const title=researchChatTitle(data,proposed?.specific_purchase||chat?.purchase,location||chat?.area);
  const messages=`
      <div data-research-history="before">${renderResearchHistory(data.specialist_chats?.research,values,{phase:'before'})}</div>
      ${chat?researchChatTurns(turns.length?{...chat,conversation:turns}:chat,values):turns.length?turns.map((message,index)=>renderMessage('research',values,researchReply(message.text),{buyer:message.role==='buyer',key:`research-${index}-${message.role}`})).join(''):`${originalGoal?renderMessage('research',values,researchReply(originalGoal),{buyer:true,label:'Your saved request',key:'research-saved-request'}):''}<div class="conversation-empty"><h3>Start with what you know.</h3><p>${longGoal?'Your full request is saved above. Write a focused instruction of up to 4,000 characters.':'Tell me what you want to research. I’ll ask only what changes the next useful step.'}</p></div>`}
      ${chat&&!starting?renderResearchApproval(chat,values,stopped):''}
      ${renderResearchChatResult(data,values,{offerEvidence})}
      ${data.research_saved_pages?.length?renderMessage('research',values,savedPublicPages(data.research_saved_pages),{key:'research-saved-public-pages'}):''}
      ${renderExploreOnline(data,values)}
      ${renderWebSearch(data,values)}
      ${!chat&&research?.status==='prepared'?renderMessage('research',values,chatAction('Review the research plan','data-agent-section="research-work-tools"',true),{key:'research-plan-next'}):''}
      ${busy?renderMessage('research',values,
        settling?'<p>Research is paused. The last request is finishing.</p>':
          research.status==='queued'?'<p>Research is queued.</p>':'<p>I’m checking the available evidence. Results appear here as they’re saved.</p>',
        {key:'explore-'+research.status}):''}
      ${attention}
      ${offerEvidence&&!comparisonShown?renderExploreChoices():''}
      <div data-research-intake-replies role="status" data-research-history="after">${renderResearchHistory(data.specialist_chats?.research,values,{phase:'after'})}</div><div data-research-entry-pending hidden></div>
      ${chat&&!stopped?renderResearchSuggestions(chat,busy).replaceAll('form="research-chat-reply"',data.goal_first?'form="research-fresh-form"':'form="research-chat-reply"'):''}
      ${showNextStep&&research?.report&&!researchLeads(data).length&&!data.research_online&&!data.research_browser_search
        ? renderExploreNextStep() : ''}<div id="research-pending" hidden>${researchPending('Interpreting your research request','research',values)}</div>
  `;
  const composer=`${data.goal_first&&!stopped?renderNewResearchComposer({fresh:true}):chat?renderResearchChat(chat,stopped,busy):freshSearch?renderNewResearchComposer({fresh:true}):`<div class="agent-composer-dock">${showAssistance?renderAssistanceStatus(data.research_assistance?.blockers?{...data.research_assistance,blockers}:data.research_assistance):''}${selfServe&&searchScope&&!research?`<p class="small-note">Public index coverage: ${e(searchScope.purchase)} · ${e(searchScope.area)}. Other searches can use permitted saved records.</p>`:''} ${conversationReadOnly||reviewStopped&&(expired||budgetHeld)?`<p class="research-readonly">${conversationReadOnly?'Saved conversation · earlier findings remain available for review.':'This run is saved. A new search starts in a separate conversation.'}</p>`:`<form id="research-prepare-form" class="agent-composer">
      <label class="sr-only" for="research-message">${turns.length?'Your reply or a correction':'What do you want to research?'}</label>
      ${renderChatInput({id:'research-message',placeholder:'Message Supplier Intelligence…',disabled:composerBlocked,sendDisabled:composerBlocked||setupBlocked,value:!turns.length?goal:''})}
      <input name="region_suggestion" type="hidden" value="${e(health.regionSuggestion||state?.region_suggestion||'')}">
      ${intakeOnly?'<p class="small-note research-model-note">Your request is saved. This local workspace cannot run supplier research.</p>':!health.model_configured?'<p class="small-note research-model-note">AI is not connected. Set the goal and area directly in the research plan.</p>':''}<p class="form-error" role="alert" hidden></p></form>`}</div>`}
  `;
  const requirements=data.requirements?.requirements||[];
  const matrix=state?.candidates?.length&&requirements.length?`<section class="editor-section"><h3>Evidence against the request</h3><div class="table-wrap"><table><thead><tr><th>Supplier</th><th>Requirement</th><th>What supports it</th></tr></thead><tbody>${state.candidates.flatMap(candidate=>requirements.map(requirement=>{const claim=(candidate.claims||[]).find(item=>item.claim_key===requirement.key);return `<tr><td>${e(candidate.name)}</td><td>${e(requirement.label)}${requirement.mandatory?' · required':''}</td><td>${claim?`${e(claim.statement)} <button type="button" class="text-button" data-research-source="${e(claim.source_id)}">Source →</button><small>${e(claim.evidence_state==='supplier_stated'?'Supplier statement; qualification still required':'Unverified interpretation')}</small>`:'Unknown · needs appropriate evidence'}</td></tr>`;})).join('')}</tbody></table></div></section>`:'';
  const candidates=state?.candidates||[];
  const saved=`<section data-record-section id="research-saved-suppliers" class="agent-saved"><h3 class="record-section-heading">Saved suppliers · ${data.suppliers.length}</h3>${data.suppliers.map(s=>`<div class="agent-saved-row"><div><strong>${e(s.name)}</strong><small>${e(s.website||'Website not recorded')} · current capability needs evidence</small></div><button type="button" class="text-button" data-view="agent-qualification" data-supplier="${e(s.id)}">Review →</button></div>`).join('')||'<p class="small-note">No suppliers saved in this case yet.</p>'}<section data-record-section id="research-add-supplier"><h3 class="record-section-heading">Add a supplier you already know</h3><form id="supplier-form" class="agent-form"><div class="agent-fields"><label>Supplier name<input name="name" required minlength="2" maxlength="180"></label><label>Website<input name="website" type="url"></label></div><button type="submit" class="button button-secondary" ${stopped?'disabled':''}>Add candidate</button><p class="form-error" role="alert" hidden></p></form></section></section>`;
  const findings=candidates.length?`<div class="agent-section-head"><div><h3>Companies investigated</h3><p>Research candidates; qualification and current availability remain separate checks.</p></div><button type="button" class="text-button" data-research-detail="activity">Searches &amp; sources ↗</button></div><div class="research-candidates">${candidates.map((c,index)=>`<article class="research-candidate"><input type="checkbox" data-research-select="${e(c.source_id+':'+c.name)}" value="${index}" aria-label="Select ${e(c.name)}" ${research.is_stale||handoffReadOnly?'disabled':''}><div><div class="research-company"><h3>${e(c.name)}</h3><span class="agent-tag">${state?.review_current===true?'Reviewed text; qualification pending':'Unreviewed proposal'}</span></div><p class="small-note"><strong>${state?.review_current===true?'Reviewed interpretation':'Unreviewed model interpretation'}</strong><br>${e(c.summary)}</p><small>${e(c.source_type==='page'?'Supplier-stated; current capacity and availability remain unconfirmed.':c.source_type==='historical_record'?'Earlier record; current facts and request conditions require rechecking.':c.source_type==='saved_record'?'Saved case evidence; source status and freshness still apply.':'Search excerpt; inspect the original page before relying on capability.')}</small></div><button type="button" class="text-button" data-research-source="${e(c.source_id)}">Review evidence ↗</button></article>`).join('')}</div>${research.is_stale||handoffReadOnly?'<p class="agent-notice">Findings remain provisional until the complete final evidence review is current. No current handoff is available.</p>':'<div class="research-selection"><span id="research-selected-count">Select companies to keep for qualification.</span><button type="button" class="button button-primary" data-action="research-handoff" disabled>Review selected suppliers →</button></div>'}`:'';
  const runningAction=(research?.actions||[]).findLast(action=>action.status==='running');
  const activityReason=research?.status==='running'&&!stopped?(runningAction?researchActionLabel(runningAction)+'. Results appear as they are saved.':'Waiting for the next recorded action.'):research?.report&&['diminishing_returns','no_candidates'].includes(research.status)?research.report.recommendation.reason:research?.reason;
  const status=research?`<div class="agent-notice" role="status"><strong>${e(stateNames[research.status]||research.status)}</strong><p>${e(activityReason)}</p>${active?'<div class="agent-actions">'+control('pause','Pause research')+control('stop','Stop research')+'</div>':['paused','limit','failed','needs_review'].includes(research.status)?'<div class="agent-actions">'+control('resume','Continue research',true)+control('stop','Stop research')+'</div>':''}${research.status==='changed'?'<button class="text-button" type="button" data-view="agent-brief">Review changed brief →</button>':''}${research.status==='unavailable'?'<button type="button" class="text-button" data-action="research-connections">Review connections →</button>':''}${research.status==='limit'?'<button class="text-button" type="button" data-research-detail="allowance">Review allowance ↗</button>':''}</div>`:'';
  const activity=(research?.actions||[]).filter(a=>a.request_key===research.request_key).slice(-6);
  const methods=renderResearchMethods(data);
  const facts=state?.intake?.known_details?.length?state.intake.known_details:[{label:'Buyer request',value:goal}];
  const outline=`<section class="research-outline"><div class="research-section-top"><h3>Your request so far</h3><span>Saved details</span></div><dl class="research-request-facts">${facts.map(item=>`<div><dt>${e(item.label)}</dt><dd>${e(item.value)}${item.role&&item.role!=='unclassified'?` <small>${e({buyer_fact:'Buyer context',buyer_unknown:'Not confirmed by buyer',research_instruction:'Research instruction',supplier_requirement:'Supplier requirement'}[item.role])}</small>`:''}</dd></div>`).join('')}</dl>${state?.intake?.questions?.length?`<div class="research-open-questions"><h4>Before the next step</h4>${state.intake.questions.map(q=>`<p>${e(typeof q==='string'?q:q.question)}</p>`).join('')}</div>`:''}${state?.intake?.unknowns?.length?`<p class="small-note">Still open: ${state.intake.unknowns.map(e).join(' · ')}</p>`:''}${!location&&health.regionSuggestion?`<p class="small-note">Command map suggestion: ${e(health.regionSuggestion)}. Include it in your reply if that is the area you mean.</p>`:''}</section>`;
  const plan=chat?'':!research||research.status==='needs_detail'?`${outline}<section data-record-section id="research-goal-setup" class="agent-setup"><h3 class="record-section-heading">Know the details? Set the goal directly</h3>${setup}</section>`:research.status==='prepared'?`<section class="research-plan-review"><h3>Review, then start</h3>${setup}</section>`:!active?`<section data-record-section id="research-goal-setup" class="agent-setup"><h3 class="record-section-heading">Review goal or start a fresh plan</h3>${setup}</section>`:'';
  const progress=activity.length?`<section class="research-progress"><div class="research-section-top"><h3>Research steps</h3><button type="button" class="text-button" data-research-detail="activity">Full record →</button></div><ol class="research-steps">${activity.map(researchStep).join('')}</ol><p class="small-note">Actual requests and saved decisions.</p></section>`:'';
  const questions=state?.open_points?.length?`<section class="research-open-questions"><h3>What needs checking</h3>${state.open_points.map(point=>`<p><strong>${e(point.question)}</strong><small>${e({buyer:'You',supplier:'Supplier',public_source:'Further research'}[point.owner]||point.owner)} · ${e(point.next_action)}</small></p>`).join('')}</section>`:'';
  const details=`
    <section id="research-inline-inspection" class="research-inline-inspection sheet-inspection" aria-label="Source and research details" hidden><button type="button" class="sheet-back" data-research-close>← Back to details</button><div id="research-inspection-content"></div></section>
    <div id="research-work-content">${renderResearchSources(data)}${renderResearchUsage(data,!chat&&!freshSearch&&!conversationReadOnly?interpretationLimits:null)}${renderOnlineDetails(data.research_online)}<div data-research-record hidden>${renderResearchReport(research?.report)}${!research?.report&&state?.findings?.length?`<section data-record-section><h3 class="record-section-heading">Saved exact quotations</h3>${state.findings.map(f=>`<blockquote>${e(f.statement)}</blockquote>${chatAction('View source',`data-research-source="${e(f.source_id)}"`)}`).join('')}</section>`:''}${research?.report?'<section data-record-section class="research-case-controls"><h3 class="record-section-heading">Case candidate controls and action record · separate from the leads above</h3>':''}${renderWorkingSheet(data,'research',null,health).replace('</section>',renderResearchOrder(data,{compact:true})+'</section>')}${research?.report?'</section>':''}</div><section id="research-work-tools" class="sheet-view sheet-tools" data-sheet-view hidden>${sheetBack('research')}<h3>Review your research</h3>
    ${health.search?.provider==='replay'?'<p class="small-note fixture-label"><strong>Hypothetical / development replay</strong> · test responses and sources; no live research claimed.</p>':''}
    ${!connected?'<p class="research-connection-note">Supplier discovery is disabled. You can review saved records. <button type="button" class="text-button" data-action="research-connections">Connections →</button></p>':''}
    ${research?.status==='needs_detail'?'':status}${state?.draft_changed?'<p class="agent-notice">Earlier findings are retained below. The revised goal has not been researched; review it and start before handing over results.</p>':''}
    ${plan}${research&&research.status!=='needs_detail'&&state?.intake?`<section data-record-section id="research-provided-details"><h3 class="record-section-heading">Your details &amp; open questions</h3>${outline}</section>`:''}${active?progress:''}${findings}${questions}
    ${matrix?`<section data-record-section id="research-evidence-matrix"><h3 class="record-section-heading">Evidence against the request</h3>${matrix}</section>`:''}
    ${state?.coverage?.length?`<section data-record-section id="research-coverage"><h3 class="record-section-heading">Research coverage</h3>${state.coverage.map(c=>`<div class="research-coverage"><span>${e(c.area)}</span><small>${e({investigated:'Investigated',needs_supplier:'Supplier confirmation needed',open:'Open'}[c.status]||c.status)}</small></div>`).join('')}</section>`:''}
    ${state?.gaps?.length?`<section data-record-section id="research-gaps"><h3 class="record-section-heading">Remaining gaps · ${state.gaps.length}</h3><ul>${state.gaps.map(g=>`<li>${e(g)}</li>`).join('')}</ul></section>`:''}
    </section>${renderAgentSetup(data,'research',health,`<section data-record-section id="research-usage-summary" class="research-allowance"><h3 class="record-section-heading">Research allowance <strong>${research?.usage.requests||0} / ${state?.limits?.max_requests||16} requests</strong></h3><p>${data.goal_first?(state?`${e(state.initial_minutes??'Not recorded')} initial minutes · total case limits`:'Initial case limits apply'):(state?`${Math.max(0,Math.ceil(state.remaining_seconds/60))} minutes available at last pause/checkpoint`:'5 minute trial allowance')} · AI input/output capped</p>${researchWindowContext(data)}<p>${research?.usage.cost_aed!=null?`${e(research.usage.cost_aed)} AED ${research.usage.estimated?'estimated':'calculated from configured rates'}`:(research?.usage.accounting_status==='unsupported'?'Accounting unavailable — review required':'Cost unknown · rates or usage need review')}</p>${research?'<button type="button" class="text-button" data-research-detail="allowance">Review allowance →</button>':''}</section>`).replace('<section id="agent-setup-controls"','<section data-sheet-view hidden id="agent-setup-controls"').replace('<header class="agent-section-heading">',sheetBack('research')+'<header class="agent-section-heading">')}${renderAgentMethod('research',{visual:true}).replace('<section id=','<section data-sheet-view hidden id=').replace('<header class="agent-section-heading">',sheetBack('research')+'<header class="agent-section-heading">')}
    <section id="research-saved-tools" class="sheet-view sheet-record" data-sheet-view hidden>${sheetBack('research')}<h3>Saved research</h3><p class="research-authority">${state?.provisional?'Exploring the market · purchasing requirements still need your review.':'Uses current case context.'} The buyer retains commercial decisions.</p>
    <div class="research-resources">${state?.discovery_mode==='supplier_index'?`<section class="editor-section"><h3>Discovery coverage</h3><p>Own supplier index · trusted hubs and wider-web archives</p><p class="small-note">${e(state.index_coverage?.limitation||'Pilot coverage is limited; an indexed result needs current evidence.')}</p>${state.source_notice?`<p>${e(state.source_notice)}</p>`:''}</section>`:''}${!active?progress:''}${saved}
<section data-record-section id="research-manual-search" class="agent-manual"><h3 class="record-section-heading">Run a specific search</h3><form id="agent-research-form" class="agent-form"><label>Search terms<textarea name="query" minlength="3" maxlength="2000" rows="2" required>${e(data.category+' suppliers '+location)}</textarea></label><p class="small-note">Uses the same case allowance. Pause active research first.</p><button class="button button-secondary" type="submit" ${busy||findingsReadOnly?'disabled':''}>Search available source</button><p class="form-error" role="alert" hidden></p></form>${(data.activity||[]).filter(a=>a.event_type==='market_search_completed').slice(0,3).map(a=>`<article><h4>${e(a.detail.query)}</h4><p>${e(a.detail.limitation||'Search excerpts remain unqualified.')}</p>${(a.detail.candidates||[]).map((c,i)=>`<div class="agent-saved-row"><div><strong>${e(c.name)}</strong><p>${e(c.passage)}</p></div><button type="button" class="text-button" data-research-result="${e(a.id)}" data-candidate-index="${i}" ${stopped||!c.passage?'disabled':''}>Add candidate with source</button></div>`).join('')}</article>`).join('')}</section>
    ${renderResearchOrder(data)}${methods}</div></section>
    </div>`;
  return renderResearchLayout({
    messages, composer, details, title, data, progress:chatProgress,
    context:data.goal_first?[location||chat?.area, data.goal_first.confirmed_requirement_version?'Brief confirmed':'Working brief'].filter(Boolean).join(' · '):'',
  });
}

export function researchSource(data, sourceId) {
  const source=data.research?.state?.sources?.find(s=>s.id===sourceId);
  if(!source) return '<h2>Source unavailable</h2><p>The source may belong to an earlier investigation. Review the saved research actions.</p>';
  return `<div class="agent-source"><span class="eyebrow">SUPPLIER RESEARCH EVIDENCE</span><h2>${e(source.title)}</h2><dl><div><dt>Source</dt><dd>${e(source.url)}</dd></div><div><dt>Captured / read</dt><dd>${e(shortDate(source.retrieved_at))}</dd></div><div><dt>Discovery route</dt><dd>${e(source.discovery_route||'Current case source')}</dd></div><div><dt>Source purpose</dt><dd>${e(source.source_family||'Supplier statement / unclassified')}</dd></div><div><dt>Material</dt><dd>${e(source.type==='page'?'Inspected page · supplier statement':['saved_record','historical_record'].includes(source.type)?'Saved record · date and request conditions need checking':source.type==='recorded_reply'?'Recorded supplier reply · source status applies':'Search excerpt · discovery only')}</dd></div></dl>${(data.research.state.candidates || []).filter(c=>c.source_id===sourceId).map(c=>`<h3>${e(c.name)} · supporting passage</h3><blockquote>${e(c.passage)}</blockquote><p class="small-note"><strong>${data.research.state.review_current===true?'Reviewed interpretation':'Unreviewed model interpretation'}</strong><br>${e(c.summary)}</p>`).join('')}<p class="agent-notice">A supplier statement is not independent confirmation. Capacity, dates, full scope and prices need appropriate current evidence.</p><section data-record-section><h3 class="record-section-heading">Retained source text</h3><pre>${e(source.text)}</pre></section><p class="small-note">Retrieved text is retained separately from interpretation. ${e(source.extractor||'')} ${e(source.content_hash?.slice(0,16)||'')} · current research brief v${data.research.requirement_version}</p></div>`;
}

function renderRunCoverage(pools) {
  const labels={saved_case:'Saved cases',internal_directory:'Supplier directory',public_index:'Public supplier index'};
  const statuses={zero:'No matches',out_of_scope:'Outside coverage',disabled:'Unavailable',denied:'Access denied',failed:'Check failed',not_selected:'Outside search scope'};
  const rows=Object.entries(labels).filter(([key])=>pools?.[key]).map(([key,label])=>{
    const pool=pools[key];
    const count=pool.records_returned;
    const outcome=pool.status==='results'&&Number.isInteger(count)
      ? `${count} ${count===1?'record':'records'} returned` : statuses[pool.status]||pool.status?.replaceAll('_',' ')||'Status unavailable';
    return `<div><dt>${e(label)}</dt><dd>${e(outcome)}</dd></div>`;
  });
  return rows.length?`<section><h3>Sources checked</h3><dl class="research-history-coverage">${rows.join('')}</dl></section>`:'';
}

export function researchActivity(data) {
  const research=data.research;
  const actions=research?.actions||[];
  const queries=new Map();
  for(const action of actions){
    const query=action.input?.query;
    if(query&&!queries.has(query))queries.set(query,queries.size+1);
  }
  const notices=[...new Set(actions.map(action=>action.result?.notice).filter(Boolean))];
  const states={completed:'Completed',running:'In progress',interrupted:'Interrupted',failed:'Needs review'};
  const steps=actions.map(action=>{
    const input=action.input||{}, result=action.result||{};
    const query=queries.get(input.query);
    const detail=input.url||result.decision?.rationale;
    const usage=[
      action.charged_units>0?`${action.charged_units} AI units`:'',
      action.charged_credits>0?`${action.charged_credits} search credits`:'',
      action.usage_state&&action.usage_state!=='reported'?`Usage ${action.usage_state.replaceAll('_',' ')}`:'',
    ].filter(Boolean);
    const title=action.kind==='search'?'Search supplier records':researchActionLabel(action);
    return `<li>
      <header><strong>${e(title)}</strong><span class="research-history-status">${e(states[action.status]||action.status)}</span></header>
      <small><time datetime="${e(action.started_at||'')}">${e(shortDate(action.started_at))}</time>${query?` · Search terms ${query}`:''}${usage.length?' · '+e(usage.join(' · ')):''}</small>
      ${detail?`<p>${e(detail)}</p>`:''}
      ${(result.sources||[]).map(source=>`<p><strong>${e(source.title||'Saved source')}</strong><br>${e(source.url||'')}</p>`).join('')}
    </li>`;
  });
  const usage=research?.usage;
  const cost=usage?.cost_aed==null?'':`AED ${e(usage.cost_aed)} ${usage.estimated?'estimated':'recorded'}`;
  return `<div class="research-history"><h2>Run history</h2>
    ${renderRunCoverage(research?.state?.report_retrieval?.pools)}
    ${queries.size?`<section><h3>Search terms</h3><ol class="research-history-queries">${[...queries.keys()].map(query=>`<li>${e(query)}</li>`).join('')}</ol></section>`:''}
    ${steps.length?`<section><header class="research-history-meta"><h3>Steps</h3>${cost?`<small>${cost}</small>`:''}</header><ol class="research-history-steps">${steps.join('')}</ol></section>`:'<p>No actions recorded yet.</p>'}
    ${renderOnlineRunHistory(data.research_online,data.research_web_search)}
    ${notices.length?`<section class="research-history-notes"><h3>Run notes</h3>${notices.map(notice=>`<p>${e(notice)}</p>`).join('')}</section>`:''}
  </div>`;
}

export function researchAllowance(data) {
  const r=data.research,l=r.state.limits;
  return `<div class="agent-source research-allowance-detail"><h2>Research allowance</h2><p>This allowance covers research. Your purchase budget is separate.</p>${researchWindowContext(data)}<dl><div><dt>Requests</dt><dd>${r.usage.requests} / ${l.max_requests}</dd></div><div><dt>AI input/output units</dt><dd>${r.usage.model_units} / ${l.max_model_units}</dd></div><div><dt>Search credits</dt><dd>${r.usage.tool_credits} / ${l.max_tool_credits}</dd></div><div><dt>Cost</dt><dd>${r.usage.cost_aed==null?(r.usage.accounting_status==='unsupported'?'Accounting unavailable — review required':!r.state.price_rates?'Unavailable · AED rates are not configured; usage remains unknown':'Unknown · rates or usage need review'):e(r.usage.cost_aed)+' AED'} · ${!r.usage.requests?'no requests made':r.usage.estimated?'includes retained estimates':'reported usage'}</dd></div></dl><p class="small-note">Earlier and uncertain requests stay counted. A request already in flight can finish after a pause.</p>${data.status==='stopped'?'':`<form id="research-allowance-form" class="agent-form"><h3>Confirm an increase</h3><p>Only confirm if you want Saqr to be allowed to do more research. This does not start it automatically.</p><label>New case request limit<input name="max_requests" type="number" min="${l.max_requests}" max="200" value="${Math.min(200,l.max_requests+8)}" required></label><label>Additional minutes<input name="additional_minutes" type="number" min="0" max="15" value="2" required></label>${r.state.price_rates?`<label>Maximum cost in AED<input name="max_cost_aed" type="text" inputmode="decimal" min="${l.max_cost_aed||'0.01'}" max="500" value="${e(l.max_cost_aed||'')}"></label>`:''}<label>Why is more research useful?<textarea name="reason" rows="2" minlength="3" maxlength="500" required></textarea></label><button type="submit" class="button button-primary">Confirm allowance increase</button><p class="form-error" role="alert" hidden></p></form>`}</div>`;
}
