import {capabilityOf} from './roles.js';
import {latestPair} from './quote-pair.js';
import {requirementText} from '../cases/presentation.js';
import {renderFamilyIcon} from '../icon-library/icons.js';
import {decisionIsStale, escapeHtml as e} from '../comparisons/table.js?v=20261009-integration-repairs';
import {supplierThreadParams,visibleThreadSupplier} from '../engage/thread-link.js';

const symbols = {method:'method',setup:'settings',sources:'sources',record:'saved',connection:'connections',inspect:'search',review:'warning',verified:'complete',authority:'locked',message:'messages'};
export function workSymbol(name) {
  if (!Object.hasOwn(symbols,name)) return '';
  return `<span class="work-symbol" data-work-symbol="${name}" aria-hidden="true">${renderFamilyIcon(symbols[name],{size:24})}</span>`;
}
const titles = {brief:'Purchasing brief',research:'Research findings',qualification:'Supplier checks',outreach:'Supplier correspondence',comparison:'Offer review'};
const textValue = value => Array.isArray(value) ? value.join(', ') : value == null ? 'Not recorded' : String(value);
const row = (title, detail, status='', attributes='', glyph='') => {
  const tag = attributes.startsWith('href=') ? 'a' : attributes ? 'button' : 'div';
  return `<${tag} class="sheet-row" ${tag==='button'?'type="button" ':''}${attributes}>${glyph?workSymbol(glyph):''}<span class="sheet-row-copy"><strong>${e(title)}</strong><small>${e(detail)}</small></span>${status?`<em>${e(status)}</em>`:''}${attributes?'<span class="sheet-row-arrow" aria-hidden="true">↗</span>':''}</${tag}>`;
};
const tools = stage => stage === 'research' ? 'research-work-tools' : 'agent-work-tools';
const current = stage => stage === 'research' ? 'research-current-work' : 'agent-current-work';
const action = (stage,label,style='sheet-primary') => `<button type="button" class="${style}" data-agent-section="${tools(stage)}">${e(label)}<span aria-hidden="true">→</span></button>`;
const needsReplyReview = message => message.direction==='inbound'&&message.status==='needs_review';

// Presentation of saved records only. No new assessment, model request or sourcing action.
export function sheetModel(data,stage,supplierId=null) {
  const requirements=data.requirements?.requirements||[],suppliers=data.suppliers||[];
  const stopped=data.status==='stopped';
  let summary='',metrics=[],rows=[],label='Review current work',note='',status='Review',threadHref;
  if(stage==='brief') {
    const open=(data.questions||[]).filter(q=>!['answered','resolved','closed'].includes(q.status));
    summary=requirements.length?'Confirmed requirements guide supplier enquiries.':'Prepare and confirm what suppliers must provide.';
    metrics=[[requirements.length,'requirements'],[requirements.filter(r=>r.mandatory).length,'must-haves'],[open.length,'open questions']];
    rows=requirements.slice(0,3).map(r=>row(r.label||r.key,r.value_type==='money'?requirementText(r,{includeLabel:false}):`${({lte:'At most ',gte:'At least ',contains:'Includes '}[r.operator]||'')+textValue(r.value)}${r.unit?' '+r.unit:''}`,r.mandatory?'Must-have':'Preference',`data-agent-section="${tools(stage)}" data-sheet-target="agent-requirements-editor"`));
    label=requirements.length?'Review requirements':'Prepare your brief';
    note='Chat suggests. Your saved version confirms.';
    status=requirements.length?'Saved':'To prepare';
  } else if(stage==='research') {
    const r=data.research,s=r?.state||{},candidates=s.candidates||[];
    const obsolete=r?.is_stale||s.draft_changed;
    const names={prepared:'Plan ready',needs_detail:'Needs a detail',running:s.phase==='review'?'Checking evidence':s.phase==='repair'?'Repairing findings':'Working',queued:'Queued',paused:'Paused',limit:'Allowance reached',failed:'Needs review',unavailable:'Connection needed',changed:'Brief changed',ready_for_qualification:'Findings ready',no_candidates:'No candidates',internal_only:'Saved records',answer_ready:'Answer ready',needs_review:'Needs review',diminishing_returns:'Research saved',stopped:'Stopped'};
    status=obsolete?'Earlier context':names[r?.status]||'To prepare';
    summary=s.phase==='review'?'The draft is saved. Every final statement is being checked against its evidence before release.':obsolete?'These findings belong to an earlier goal or case context. Review the current plan before using them.':candidates.length?'Review the candidate leads and their retained sources. Suitability and availability still need checking.':s.findings?.length?'The research has saved findings you can trace to their sources.':s.intake?.questions?.length?'One detail could change the search. Continue the conversation, or review the plan.':'Start with what you want to learn. Review the goal, area and allowance before research starts.';
    metrics=[[candidates.length,'candidate leads'],[(s.sources||[]).length,'sources saved'],[r?.usage?.requests||0,'requests used']];
    rows=candidates.slice(0,3).map(c=>row(c.name,c.summary,c.source_type==='page'?'Supplier stated':'Discovery lead',`data-research-source="${e(c.source_id)}"`));
    if(!rows.length)rows=(s.findings||[]).slice(0,3).map(f=>row(f.statement,'Retained research finding','Source',`data-research-source="${e(f.source_id)}"`));
    if(!rows.length)rows=(s.intake?.known_details||[]).slice(0,3).map(f=>row(f.label,f.value));
    label=candidates.length&&!obsolete?'Review candidates':r?.status==='prepared'?'Review research plan':'Review goal and details';
    note='Discovery does not establish qualification. Selected handoffs need your review.';
  } else if(stage==='qualification') {
    const checks=(data.qualifications||[]).filter(q=>!q.is_stale);
    const gates=checks.flatMap(q=>(q.gates||[]).map(g=>({...g,supplier:q.supplier_name})));
    const confirmed=data.goal_first?data.goal_first.confirmed_requirement_version!=null:requirements.length>0;
    summary=gates.length?'Each saved check follows the confirmed requirement. Missing evidence stays unknown.':confirmed?'Review supplier evidence against your confirmed requirements before checking fit.':'Confirm the case requirements and review supplier evidence before checking fit.';
    metrics=gates.length?[[gates.filter(g=>g.status==='pass').length,'meets'],[gates.filter(g=>g.status==='fail').length,'fails'],[gates.filter(g=>g.status==='unknown').length,'unknown']]:[[suppliers.length,'suppliers'],[requirements.length,'requirements'],[(data.evidence||[]).length,'sources']];
    rows=gates.slice(0,3).map(g=>row(g.label,g.supplier,{pass:'Meets',fail:'Fails',unknown:'Unknown'}[g.status]||'Unknown',g.evidence_id?`data-evidence="${e(g.evidence_id)}"`:`data-agent-section="${tools(stage)}"`,g.status==='pass'?'verified':g.status==='fail'?'authority':'review'));
    label='Review supplier checks';note='A failed must-have condition blocks fit. Earlier checks stay in the saved case.';
    status=gates.some(g=>g.status==='fail')?'Blocked':gates.some(g=>g.status==='unknown')?'Evidence needed':gates.length?'Checked':'To check';
  } else if(stage==='outreach') {
    const threadSuppliers=new Map(suppliers.filter(s=>visibleThreadSupplier(data,s)).map(s=>[s.id,s]));
    const messages=(data.messages||[]).filter(m=>(!suppliers.length||threadSuppliers.has(m.supplier_id))&&(!supplierId||m.supplier_id===supplierId));
    const open=messages.filter(needsReplyReview);
    const savedWording=(data.drafts||[]).some(d=>['rfq','clarification'].includes(d.surface)&&['proposed','applied'].includes(d.status)&&(!supplierId||d.supplier_id===supplierId));
    const href=(id,message)=>`?${supplierThreadParams(data.data_label,id,message,data.id)}`;
    const next=open.at(-1);
    const latestDraft=(data.drafts||[]).find(d=>threadSuppliers.has(d.supplier_id)&&['rfq','clarification'].includes(d.surface)&&d.status==='proposed'&&!d.applied_at);
    const selected=next?.supplier_id||supplierId||latestDraft?.supplier_id||messages.at(-1)?.supplier_id||threadSuppliers.keys().next().value;
    if(threadSuppliers.has(selected))threadHref=href(selected,next?.id);
    summary=suppliers.length?'Use Engage to review supplier replies and continue unsent drafts.':'Add a supplier to prepare questions and keep its correspondence in this case.';
    metrics=[[suppliers.length,'suppliers'],[messages.length,'messages'],[open.length,'replies to review']];
    const recent=[...open.toReversed(),...messages.filter(m=>!needsReplyReview(m)).reverse()].slice(0,3);
    rows=recent.map(m=>row(
      m.subject,[threadSuppliers.get(m.supplier_id)?.name,m.direction==='inbound'?'Supplier reply':'Outgoing message'].filter(Boolean).join(' · '),
      m.status==='needs_review'?'Needs review':m.status||'Saved',
      threadSuppliers.has(m.supplier_id)&&m.id?`href="${e(href(m.supplier_id,m.id))}" data-open-engage-thread`:'','message'));
    label=threadHref?'Open supplier thread':suppliers.length?'Prepare wording':'Add a supplier';
    note='Drafting sends nothing. Purchases and commercial commitments stay with you.';
    status=open.length?'Needs review':messages.length||savedWording?'Saved':'Not started';
  } else if(stage==='comparison') {
    const all=(data.agent_analyses||[]).filter(a=>capabilityOf(a)==='comparison');
    const latest=all.filter(a=>!a.is_stale&&a.body?.offer&&a.body?.assessment).at(-1);
    const assessment=latest?.body.assessment,offer=latest?.body.offer;
    const recorded=(data.quotations||[]).filter(quote=>!supplierId||quote.supplier_id===supplierId).length;
    summary=latest?'Inspect the original offer, checked amounts and unresolved terms before recording your review.':all.length?'Earlier offer work remains available. Review its context before relying on it.':recorded?'Review saved quotes together in the case comparison, or inspect a new offer.':'Choose an offer to review its scope, figures and conditions together.';
    metrics=[[all.length||recorded,all.length||!recorded?'offer reviews':'recorded offers'],[(offer?.lines||[]).length,'service lines'],[(assessment?.questions||[]).length,'open questions']];
    rows=(offer?.lines||[]).slice(0,3).map(line=>row(line.description||line.category||'Service line',line.quoted_total==null?'Amount not stated':`${textValue(line.quoted_total)} ${offer.currency||'currency unstated'}`,'Source',line.source?`data-analysis-source="${e(latest.id)}" data-source-page="${e(line.source.page)}" data-source-excerpt="${e(line.source.excerpt)}"`:`data-agent-section="${tools(stage)}"`));
    label=all.length?'Review offer and questions':'Choose an offer';note='Supplier terms and buyer assumptions remain separate. Recording is not approval.';
    status=assessment?.commercial_action==='HOLD'?'Hold':latest?.status==='recorded'?'Recorded':'To review';
    const pair=latestPair(data);
    if(pair.length===2 && pair.every(a=>a.body?.trade_review && a.status==='proposed' && a.is_stale===false)){
      status='Buyer review';
      summary='Open the recommendation pack to verify both original PDFs and compare the quoted balances.';
      metrics=[[pair.length,'equipment offers'],[pair.filter(a=>a.body.trade_review.balance!=null).length,'balances read'],
        [pair.reduce((n,a)=>n+a.body.assessment.questions.length,0),'reader questions']];
      rows=pair.map(a=>row(suppliers.find(s=>s.id===a.supplier_id)?.name||'Supplier',
        a.body.trade_review.item,'View pack','data-quote-open="pack"'));
      note='Check the trade-in descriptions, validity and tax before any award.';
    }
    if(pair.length===2 && pair.every(a=>a.body?.pdf_review && !a.body.trade_review && !a.body.pdf_review.items.length &&
        a.status==='proposed' && a.is_stale===false) && !data.quotations?.length && data.documents?.length===2){
      summary='Open the recommendation pack to compare quoted totals, scope, supplier price scores and terms.';
      status='Buyer review';
      metrics=[[pair.length,'PDF quotes'],[new Set(pair.map(a=>a.supplier_id)).size,'suppliers']];
      rows=pair.map(a=>row(suppliers.find(s=>s.id===a.supplier_id)?.name||'Supplier',
        data.documents.find(d=>d.id===a.document_id)?.filename||'PDF','View pack','data-quote-open="pack"'));
      note='Prices and terms are checked against both originals when you open the pack.';
    }
    const decision=data.latest_decision_package;
    if (decision && !decisionIsStale(data, decision)) {
      const comparison=decision.comparison||[];
      const eligible=comparison.filter(item=>item.eligible);
      const supplier=decision.recommendation?.supplier_name;
      summary=supplier?`Saqr recommends ${supplier}. Open the decision to review the totals and evidence.`:'A comparison is saved. Open the decision to see which terms need review.';
      metrics=[[comparison.length,'suppliers assessed'],[eligible.length,'comparable offers']];
      rows=comparison.slice(0,3).map(item=>{
        const total=item.total!=null&&item.currency?`${item.currency} ${new Intl.NumberFormat('en-AE',{minimumFractionDigits:2,maximumFractionDigits:2}).format(item.total)}`:'';
        return row(item.supplier_name,item.eligible?total:'Review open terms',item.eligible?'Comparable':'Needs review');
      });
      status=decision.status==='decision_ready'?'Decision ready':'Needs review';
      label='Review another offer';
    }
  }
  return {title:titles[stage],summary,metrics,rows,label:stopped&&!threadHref?'Review saved work':label,note,status:stopped?'Stopped':status,threadHref};
}

export function renderWorkingSheet(data,stage,supplierId=null,health={}) {
  const m=sheetModel(data,stage,supplierId),r=data.research;
  const running=stage==='research'&&data.status!=='stopped'&&['running','queued'].includes(r?.status);
  const next=running?`<button type="button" class="sheet-primary" data-research-control="pause">Pause research${renderFamilyIcon('paused',{size:18})}</button>`:
    m.threadHref?`<a class="sheet-primary" href="${e(m.threadHref)}" data-open-engage-thread>${e(m.label)}<span aria-hidden="true">→</span></a>`:action(stage,m.label);
  const wording=m.threadHref?action(stage,'Prepare wording','sheet-back'):'';
  const connected=health.search?.configured??Boolean(health.search?.provider&&health.search.provider!=='unconfigured');
  const connection=stage==='research'&&!connected?'<p class="sheet-connection-note">Live web search is not connected. Saved records remain available.</p>':'';
  const decisionLabel = data.completion?.tender_scoring ? 'Review tender scoring and comparison'
    : data.latest_decision_package || data.quotations?.length ? 'Open decision' : '';
  const decision = stage==='comparison'&&decisionLabel
    ? `<button type="button" class="text-button" data-case="${e(data.id)}" data-view="decision">${decisionLabel} →</button>` : '';
  return `<section id="${current(stage)}" class="sheet-view sheet-current" data-sheet-view><p class="sheet-summary">${e(m.summary)}</p><dl class="sheet-metrics">${m.metrics.map(([value,label])=>`<div><dd>${e(value)}</dd><dt>${e(label)}</dt></div>`).join('')}</dl><div class="sheet-rows">${m.rows.join('')||`<p class="sheet-empty">${stage==='qualification'?'No current supplier checks saved.':stage==='outreach'?'No supplier correspondence saved.':stage==='comparison'?'No current offer lines to display.':'Current results will appear here as they are saved.'}</p>`}</div><div class="sheet-next">${connection}${decision}${next}${wording}<p>${e(m.note)}</p></div></section>`;
}

export function renderSheetHeader(data,stage,supplierId=null) {
  const m=sheetModel(data,stage,supplierId);
  return `<header class="sheet-heading"><span class="sheet-kicker">Current work</span><div><h3>${e(m.title)}</h3><span class="sheet-state" data-sheet-state="${['Working','Queued'].includes(m.status)?'working':['Hold','Blocked'].includes(m.status)?'blocked':'saved'}">${e(m.status)}</span></div><small>Requirements v${e(data.active_requirement_version||data.requirements?.version||1)} · same saved case</small></header>`;
}

export function sheetBack(stage) {
  return `<button type="button" class="sheet-back" data-agent-section="${current(stage)}"><span aria-hidden="true">←</span> Current work</button>`;
}

export function renderSheetNavigation(stage) {
  const saved=stage==='research'?'research-saved-tools':'agent-work-record';
  return `<nav class="sheet-navigation" aria-label="Workspace sections"><button type="button" data-agent-section="${current(stage)}" aria-label="Current work" aria-current="page">${workSymbol('sources')}<span>Work</span></button><button type="button" data-agent-section="agent-method-${stage}">${workSymbol('method')}<span>How it works</span></button><button type="button" data-agent-section="agent-setup-controls">${workSymbol('setup')}<span>Setup</span></button><button type="button" data-agent-section="${saved}">${workSymbol('record')}<span>Saved</span></button></nav>`;
}

// Hide existing DOM instead of replacing it, retaining every form value and source trigger.
export function openWorkSection(root,id,{focus=true,targetId=null}={}) {
  const views=[...root.querySelectorAll('[data-sheet-view]')];
  const view=views.find(node=>node.id===id);
  if(!view)return false;
  for(const node of views)node.hidden=node!==view;
  const record=root.querySelector?.('[data-research-record]');
  if(record?.contains)record.hidden=!record.contains(view);
  root.dataset.sheetView=id;
  root.querySelectorAll('.sheet-navigation button').forEach(button=>{
    if(button.dataset.agentSection===(id.endsWith('-work-tools')?id.replace('-work-tools','-current-work'):id))button.setAttribute('aria-current','page');
    else button.removeAttribute('aria-current');
  });
  const scroll=root.querySelector('.sheet-viewport');
  if(scroll)scroll.scrollTop=0;
  const target=targetId?[...view.querySelectorAll('[id]')].find(node=>node.id===targetId):null;
  if(target){target.scrollIntoView({block:'nearest'});}
  if(focus){const heading=(target||view).querySelector('h3,h4')||view;heading.setAttribute('tabindex','-1');heading.focus({preventScroll:true});}
  return true;
}
