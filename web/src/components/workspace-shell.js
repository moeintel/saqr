import {escapeHtml as e} from '../comparisons/table.js';
import {currentTitle,workState} from '../cases/presentation.js';
import {renderWorkspaceControls} from './workspace-controls.js?v=20261015-sidebar-usage';
import {settingsGroups,settingsPages} from '../settings-definition.js';

export const workspaceLinks = [
  ['sourcing-desk','Command','/?view=desk'],
  ['cases-nav','Cases','/?view=cases'],
  ['suppliers-nav','Suppliers','/?view=suppliers'],
  ['quotations-nav','Quotations','/?view=quotations'],
  ['knowledge-nav','Evidence & knowledge','/?view=knowledge'],
  ['new-request','New sourcing request','/?view=desk&request=new'],
  ['settings-nav','Settings','/?view=settings&workspace=personal&section=appearance'],
  ['usage-analyst-nav','Usage Analyst','/?view=usage'],
  ['introduction-nav','About','/?view=about'],
  ['ai-project-nav','AI project','/src/ai-project/index.html'],
];
export const portfolioHeadings = {
  cases:['CASE COMMAND','All sourcing cases','Attention, stage and commercial readiness across the recorded portfolio.'],
  suppliers:['SUPPLIER FIELD','Supplier records in context','Qualification, current quotation and unresolved replies stay tied to the sourcing case.'],
  quotations:['COMMERCIAL INBOX','Quotations and supplier replies','Review changing terms without losing the original message, revision or request context.'],
  knowledge:['EVIDENCE & KNOWLEDGE','Permitted sourcing knowledge','Reusable observations retain their source, scope, age and recheck requirement.'],
};

export function renderWorkspaceNavigation({project=false}={}) {
  let markup = `
        <div class="sidebar-brand-row"><a class="saqr-home" data-brand-home href="/?view=desk" aria-label="Saqr home" title="Go to Saqr home">
          <span class="saqr-home-lockup">
            <span class="saqr-home-emblem"><img src="/src/assets/saqr-core-icon.png?v=20261010-elegant" alt="" width="38" height="32" /></span>
            <strong>Saqr</strong>
          </span>
        </a><button class="sidebar-toggle" type="button" data-sidebar-toggle aria-expanded="true" aria-label="Collapse sidebar" title="Collapse sidebar"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m14 7-5 5 5 5"/></svg></button></div>
        <button id="sourcing-desk" class="desk-nav" type="button" aria-label="Command" title="Command">
          <span class="nav-icon" data-saqr-icon="command" aria-hidden="true"></span><span class="nav-copy"><strong>Command</strong><small>Your sourcing work</small></span>
        </button>
        <nav class="portfolio-nav" aria-label="Portfolio workspaces">
          <button id="cases-nav" type="button" data-portfolio-page="cases" aria-label="Cases" title="Cases"><span class="nav-icon" data-saqr-icon="cases" aria-hidden="true"></span><span class="nav-copy"><strong>Cases</strong><small>Attention and readiness</small></span></button>
          <button id="suppliers-nav" type="button" data-portfolio-page="suppliers" aria-label="Suppliers" title="Suppliers"><span class="nav-icon" data-saqr-icon="suppliers" aria-hidden="true"></span><span class="nav-copy"><strong>Suppliers</strong><small>Records in case context</small></span></button>
          <button id="quotations-nav" type="button" data-portfolio-page="quotations" aria-label="Quotations" title="Quotations"><span class="nav-icon" data-saqr-icon="quotations" aria-hidden="true"></span><span class="nav-copy"><strong>Quotations</strong><small>Replies and revisions</small></span></button>
          <button id="knowledge-nav" type="button" data-portfolio-page="knowledge" aria-label="Evidence & knowledge" title="Evidence & knowledge"><span class="nav-icon" data-saqr-icon="evidence" aria-hidden="true"></span><span class="nav-copy"><strong>Evidence &amp; knowledge</strong><small>Permitted observations</small></span></button>
        </nav>
        <button id="new-request" class="button button-primary sidebar-new-request" type="button" aria-label="New sourcing request" title="New sourcing request">
          <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg><span class="nav-copy">New sourcing request</span>
        </button>
        <div class="nav-label">
          <span class="case-list-heading">CURRENT CASES <span id="case-count" class="count">0</span></span>
        </div>
        <select
          id="mobile-case-select"
          class="mobile-case-select"
          aria-label="Saved sourcing case"
        >
          <option value="">Choose a case</option>
        </select>
        <nav
          id="case-list"
          class="case-list"
          aria-label="Saved sourcing cases"
        ></nav>
        <button id="case-list-more" type="button" aria-controls="case-list" aria-expanded="false" hidden>Show more</button>
        <nav class="utility-nav" aria-label="Saqr tools">
          <button id="settings-nav" type="button" aria-label="Settings" title="Settings"><span class="nav-icon" data-saqr-icon="settings" aria-hidden="true"></span><span class="nav-copy">Settings<small>Personal · admin · academic</small></span></button>
          <button id="usage-analyst-nav" type="button" aria-label="Usage Analyst" title="Usage Analyst"><span class="nav-icon" data-saqr-icon="working" aria-hidden="true"></span><span class="nav-copy">Usage Analyst<small>Tokens · calls · coverage</small></span></button>
          <button id="introduction-nav" type="button" aria-label="About" title="About"><span class="nav-icon" data-saqr-icon="method" aria-hidden="true"></span><span class="nav-copy">About</span></button>
          <button id="ai-project-nav" type="button" aria-label="AI project" title="AI project"><span class="nav-icon" data-saqr-icon="sources" aria-hidden="true"></span><span class="nav-copy">AI project<small>Complete proposal · five document tabs</small></span></button>
        </nav>
        <div class="nav-foot">
          <strong>Commercial authority stays with you.</strong>
          <details class="workspace-details"><summary>Workspace details</summary><p>
            Local workspace · sandbox mailbox<br />No external supplier sends
          </p>
          <span id="runtime-status" class="connection"
            >Checking model connection…</span
          ><div id="session-status" class="session-status"></div
          ><button id="load-demo" class="text-button" type="button">
            Load labelled development replay
          </button></details>
        </div>
      `;
  if (project) {
    for (const [id,,href] of workspaceLinks) {
      const pattern=new RegExp('<button([^>]*id="'+id+'"[^>]*)>([\\s\\S]*?)<\\/button>');
      markup=markup.replace(pattern,(_,attrs,content)=>'<a'+attrs.replace(/ type="button"/,'')+' href="'+e(href)+'">'+content+'</a>');
    }
    markup=markup.replace('id="load-demo"','id="load-demo" hidden');
    markup=markup.replace('Checking model connection…','Runtime status is not checked in the document viewer.');
  }
  return markup;
}

// Every page uses this stable title/controls node outside its own content styles.
export function renderWorkspaceHeader(options={}) {
  return `<div class="workspace-header-copy"><span id="workspace-eyebrow" class="eyebrow">SAQR</span><h1 id="workspace-title" tabindex="-1">Saqr</h1><p id="workspace-description"></p></div><div id="workspace-header-controls">${renderWorkspaceControls(options)}</div>`;
}
export function workspaceHeading(state,commandHeading={}) {
  const agent=state.agentName;
  if (agent) return {eyebrow:'Saqr / Command',title:agent,description:state.current?currentTitle(state.current):'Your saved conversations, sources and current work.'};
  if (state.page==='unavailable') return {eyebrow:'Saqr / Saved record',title:'Record unavailable',description:'The requested destination could not be opened. Saved work remains available from the sidebar.'};
  if (state.page==='case') return {eyebrow:'Saqr / Cases',title:currentTitle(state.current||{}),description:'Saved case · existing evidence, current state and buyer authority.'};
  if (state.page==='settings') {
    const def=settingsPages[state.settingsPage]||settingsPages.appearance;
    const group=settingsGroups.find(g=>g.id===state.settingsTab);
    return {eyebrow:`Saqr / Settings / ${group?.name||'Personal'}`,title:def.name,description:def.desc};
  }
  if (state.page==='usage') return {eyebrow:'Saqr / AI usage',title:'Usage Analyst',description:'See where your AI work goes. Recorded tokens, calls and gaps across your accessible cases.'};
  if (state.page==='about') return {eyebrow:'Saqr / About',title:'About Saqr',description:'Autonomous Sourcing Intelligence'};
  if (state.page==='project') return {eyebrow:'Saqr / AI project',title:'Your AI project',description:'Master Proposal · Academic plan · Course proposals · Supporting Appendix'};
  if (portfolioHeadings[state.page]) return {eyebrow:`Saqr / ${workspaceLinks.find(([id])=>id===state.page+'-nav')?.[1]||'Evidence & knowledge'}`,title:portfolioHeadings[state.page][1],description:portfolioHeadings[state.page][2]};
  return {eyebrow:'Saqr / Command',title:commandHeading.title||'Your sourcing work, in focus.',description:commandHeading.description||'Your cases, the next useful step and five specialists ready to help.'};
}
export function syncWorkspaceHeader(root,heading) {
  const fields={'workspace-eyebrow':heading.eyebrow,'workspace-title':heading.title,'workspace-description':heading.description};
  for (const [id,text] of Object.entries(fields)) {const node=root.getElementById(id);if(node&&node.textContent!==text)node.textContent=text;}
}
export function sidebarCaseView(cases=[],{expanded=false,currentId=null,error=null,project=false}={}) {
  const remaining=Math.max(0,cases.length-5),open=Boolean(remaining&&expanded);
  const markup=(open?cases:cases.slice(0,5)).map(item=>{
    const work=workState(item),title=currentTitle(item),suppliers=item.supplier_count==null?'Suppliers not reported':`${item.supplier_count} suppliers`;
    const content=`<span class="status-dot ${e(work.tone)}"></span><span><strong>${e(title)}</strong><small>${e(work.label)} · ${e(suppliers)}</small></span>`;
    const attrs=`data-case="${e(item.id)}" title="${e(title+' · '+work.label+' · '+suppliers)}" aria-current="${currentId===item.id?'page':'false'}"`;
    return project?`<a ${attrs} href="/?case=${encodeURIComponent(item.id)}&amp;view=desk">${content}</a>`:`<button type="button" ${attrs}>${content}</button>`;
  }).join('') || `<p class="case-list-empty">${error?'Saved cases unavailable. Return to Command to retry.':'No saved cases yet.'}</p>`;
  return {markup,count:error&&!cases.length?'Unavailable':cases.length,expanded:open,moreHidden:!remaining,moreText:open?'Show less':`Show more (${remaining})`};
}
export function requestHandoff(params) {return params.get('view')==='desk'&&params.get('request')==='new'&&!params.has('case');}

export function observeWorkspaceHeader(root=document) {
  const header=root.getElementById('workspace-header'),app=root.getElementById('app');
  const update=()=>app.style.setProperty('--workspace-header-height',`${header.getBoundingClientRect().height}px`);
  update();const observer=new ResizeObserver(update);observer.observe(header);return observer;
}
