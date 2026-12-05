import {strataSymbol} from '../ai-project/assets/aixora/strata-brand.js';
import {escapeHtml as e} from '../comparisons/table.js';
import {currentTitle,workState} from '../cases/presentation.js';
import {renderWorkspaceControls} from './workspace-controls.js?v=20261015-sidebar-usage';

export const workspaceLinks = [
  ['sourcing-desk','Command','/?view=desk'],
  ['cases-nav','Cases','/?view=cases'],
  ['engage-nav','Engage','/?view=engage'],
  ['quotations-nav','Quotations','/?view=engage&folder=quotations'],
  ['suppliers-nav','Suppliers','/?view=suppliers'],
  ['knowledge-nav','Evidence & knowledge','/?view=knowledge'],
  ['new-request','New sourcing case','/?view=desk&request=new'],
  ['settings-nav','Settings','/?view=settings&workspace=personal&section=appearance'],
  ['usage-analyst-nav','Usage Analyst','/?view=usage'],
  ['introduction-nav','About','/?view=about'],
  ['ai-project-nav','Fall 2026 Project','/src/ai-project/index.html'],
  ['software-review-nav','Software review','/?view=software-review'],
  ['capstone-nav','Capstone','/src/ai-project/index.html#view=projects&project=inference-autopilot'],
];
export const portfolioHeadings = {
  cases:['CASE COMMAND','All sourcing cases','Attention, stage and commercial readiness across the recorded portfolio.'],
  suppliers:['SUPPLIER DIRECTORY','Saved supplier directory','Search saved supplier details and see which records need review.'],
  quotations:['COMMERCIAL INBOX','Quotations and supplier replies','Review changing terms without losing the original message, revision or request context.'],
  knowledge:['EVIDENCE & KNOWLEDGE','Permitted sourcing knowledge','Reusable observations retain their source, scope, age and recheck requirement.'],
};

export function renderWorkspaceNavigation({project=false}={}) {
  let markup = `
        <div class="sidebar-brand-row"><a class="saqr-home" data-brand-home href="/?view=desk" aria-label="Saqr home" title="Go to Saqr home">
          <span class="saqr-home-lockup">
            <span class="saqr-home-emblem"><img src="/src/assets/saqr-core-icon.png?v=20261010-elegant" alt="" width="38" height="32" /></span>
            <strong>Saqr</strong>
            <small class="saqr-home-caption">Sourcing team</small>
          </span>
        </a><button class="sidebar-toggle" type="button" data-sidebar-toggle aria-expanded="true" aria-label="Collapse sidebar" title="Collapse sidebar"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9 4v16"/><rect class="sidebar-icon-rail" x="4.5" y="5.5" width="3" height="13" rx=".5" fill="currentColor" stroke="none"/></svg></button></div>
        <button id="sourcing-desk" class="desk-nav" type="button" aria-label="Command" title="Command">
          <span class="nav-icon" data-saqr-icon="command" aria-hidden="true"></span><span class="nav-copy"><strong>Command</strong><small>Your sourcing work</small></span>
        </button>
        <nav class="portfolio-nav" aria-label="Portfolio workspaces">
          <button id="cases-nav" type="button" data-portfolio-page="cases" aria-label="Cases" title="Cases"><span class="nav-icon" data-saqr-icon="cases" aria-hidden="true"></span><span class="nav-copy"><strong>Cases</strong><small>Attention and readiness</small></span></button>
          <div class="engage-navigation">
            <button id="engage-nav" type="button" aria-label="Engage" title="Engage"><span class="nav-icon" data-saqr-icon="messages" aria-hidden="true"></span><span class="nav-copy"><strong>Engage</strong></span><span id="engage-nav-count" hidden></span></button>
            <div id="engage-folders" class="engage-folders" aria-label="Engage folders" hidden>
              <button id="quotations-nav" type="button" data-engage-folder="quotations" aria-label="Quotations" title="Quotations">Quotations</button>
            </div>
          </div>
          <button id="suppliers-nav" type="button" data-portfolio-page="suppliers" aria-label="Suppliers" title="Suppliers"><span class="nav-icon" data-saqr-icon="suppliers" aria-hidden="true"></span><span class="nav-copy"><strong>Suppliers</strong><small>Private directory · review status</small></span></button>
          <button id="knowledge-nav" type="button" data-portfolio-page="knowledge" aria-label="Evidence & knowledge" title="Evidence & knowledge"><span class="nav-icon" data-saqr-icon="evidence" aria-hidden="true"></span><span class="nav-copy"><strong>Evidence &amp; knowledge</strong><small>Permitted observations</small></span></button>
        </nav>
        <button id="new-request" class="button button-primary sidebar-new-request" type="button" aria-label="New sourcing case" title="New sourcing case">
          <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg><span class="nav-copy">New sourcing case</span>
        </button>
        <nav class="utility-nav" aria-label="Saqr tools">
          <div id="workspace-ai-control" class="workspace-ai-control" hidden>
            <button id="workspace-ai-toggle" class="workspace-ai-toggle" type="button" aria-label="Check AI work status" aria-describedby="workspace-ai-help workspace-ai-feedback">
              <span class="nav-icon" data-saqr-icon="connections" aria-hidden="true"></span><span class="nav-copy">AI work</span><span id="workspace-ai-state" class="workspace-ai-state">Checking…</span><span class="workspace-ai-track" aria-hidden="true"></span>
            </button>
            <span id="workspace-ai-help" class="workspace-ai-help" role="tooltip">Pause or resume new AI and automated work for this workspace. Existing work can finish. Case approvals and spending limits still apply; finished test allowances stay closed. Turning on sends no message.</span>
            <p id="workspace-ai-feedback" class="workspace-ai-feedback" role="status" hidden></p>
          </div>
          <button id="settings-nav" type="button" aria-label="Settings" title="Settings"><span class="nav-icon" data-saqr-icon="settings" aria-hidden="true"></span><span class="nav-copy">Settings<small>Personal · admin · academic</small></span></button>
          <button id="usage-analyst-nav" type="button" aria-label="Usage Analyst" title="Usage Analyst"><span class="nav-icon" data-saqr-icon="working" aria-hidden="true"></span><span class="nav-copy">Usage Analyst<small>Tokens · calls · coverage</small></span></button>
          <button id="introduction-nav" type="button" aria-label="About" title="About"><span class="nav-icon" data-saqr-icon="method" aria-hidden="true"></span><span class="nav-copy">About</span></button>
          <button id="ai-project-nav" type="button" aria-label="Fall 2026 Project" title="Fall 2026 Project"><span class="nav-icon" data-saqr-icon="sources" aria-hidden="true"></span><span class="nav-copy">Fall 2026 Project<small>Proposal · agents · course map</small></span></button>
          <button id="software-review-nav" type="button" aria-label="Software review" title="Software review"><span class="nav-icon" data-saqr-icon="evidence" aria-hidden="true"></span><span class="nav-copy">Software review<small>Locked choices · evidence · remaining work</small></span></button>
          <button id="capstone-nav" type="button" aria-label="Capstone" title="Capstone"><span class="nav-icon aixora-strata-nav" aria-hidden="true">${strataSymbol}</span><span class="nav-copy">Capstone<small>AIXORA</small></span></button>
        </nav>
        <div class="nav-foot">
          <button class="workspace-info-toggle" type="button" popovertarget="workspace-info" aria-label="Workspace details" title="Workspace details"><span aria-hidden="true">!</span></button>
          <section id="workspace-info" class="workspace-details" popover aria-labelledby="workspace-info-heading"><h2 id="workspace-info-heading">Workspace details</h2>
          <strong>Commercial authority stays with you.</strong><p>
            Local workspace · sandbox mailbox<br />No external supplier sends
          </p>
          <span id="runtime-status" class="connection"
            >Checking model connection…</span
          ><div id="session-status" class="session-status"></div
          ><button id="load-demo" class="text-button" type="button">
            Load labelled development replay
          </button></section>
        </div>
      `;
  if (project) {
    for (const [id,,href] of workspaceLinks) {
      const pattern=new RegExp('<button([^>]*id="'+id+'"[^>]*)>([\\s\\S]*?)<\\/button>');
      markup=markup.replace(pattern,(_,attrs,content)=>'<a'+attrs.replace(/ type="button"/,'')+' href="'+e(href)+'">'+content+'</a>');
    }
    markup=markup.replace('id="load-demo"','id="load-demo" hidden');
    markup=markup.replace('id="engage-folders" class="engage-folders" aria-label="Engage folders" hidden','id="engage-folders" class="engage-folders" aria-label="Engage folders"');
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
  if (state.page==='brief-entry') return {eyebrow:'Saqr / Sourcing Brief',title:'Sourcing Lead',description:'Start a conversation. Your first message opens a sourcing case.'};
  if (state.page==='case'&&state.current?.goal_first&&['desk','agent-brief'].includes(state.tab)) return {eyebrow:'Saqr / Sourcing Brief',title:'Sourcing Lead',description:`${state.current.display_reference||'Saved case'} · Your request, working brief and decisions.`};
  if (agent) return {eyebrow:'Saqr / Command',title:agent,description:state.current?currentTitle(state.current):'Your saved conversations, sources and current work.'};
  if (state.page==='unavailable') return {eyebrow:'Saqr / Saved record',title:'Record unavailable',description:'The requested destination could not be opened. Open Command to browse your saved cases.'};
  if (state.page==='engage') return {eyebrow:'',title:'Engage',description:''};
  if (state.page==='case'&&state.current?.goal_first) return {eyebrow:'Saqr / Cases',title:'Sourcing workspace',description:'One saved goal · working brief · buyer decisions.'};
  if (state.page==='case') return {eyebrow:'Saqr / Cases',title:currentTitle(state.current||{}),description:'Saved case · existing evidence, current state and buyer authority.'};
  if (state.page==='settings') {
    return {eyebrow:'Saqr / Settings',title:'Settings',description:'Your workspace, connected services and research controls.'};
  }
  if (state.page==='usage') return {eyebrow:'Saqr / AI usage',title:'Usage Analyst',description:'See where your AI work goes. Recorded tokens, calls and gaps across your accessible cases.'};
  if (state.page==='about' && state.agentGuide) return {eyebrow:'Saqr / About',title:'Four roles',description:'One saved case. Clear responsibilities. Your decision.'};
  if (state.page==='about') return {eyebrow:'Saqr / About',title:'About Saqr',description:'Autonomous Sourcing Intelligence'};
  if (state.page==='software-review') return {eyebrow:'Saqr / Software review',title:'Software review',description:'Locked approach, code, proposal and exact remaining work · dated evidence, not a live readiness verdict.'};
  if (state.page==='capstone') return {eyebrow:'Saqr / Capstone',title:'Capstone',description:'AIXORA · Capstone Research Proposal'};
  if (state.page==='project') return {eyebrow:'Saqr / Fall 2026',title:'Fall 2026 Project',description:'Project Proposal / AI in Production · Applied NLP · Supporting · Four roles · Course map'};
  if (portfolioHeadings[state.page]) return {eyebrow:`Saqr / ${workspaceLinks.find(([id])=>id===state.page+'-nav')?.[1]||'Evidence & knowledge'}`,title:portfolioHeadings[state.page][1],description:portfolioHeadings[state.page][2]};
  return {eyebrow:'Saqr / Command',title:commandHeading.title||'Your sourcing command',description:commandHeading.description??''};
}
export function syncWorkspaceHeader(root,heading) {
  const fields={'workspace-eyebrow':heading.eyebrow,'workspace-title':heading.title,'workspace-description':heading.description};
  for (const [id,text] of Object.entries(fields)) {const node=root.getElementById(id);if(node&&node.textContent!==text)node.textContent=text;}
}
export function currentCaseView(cases=[],{currentId=null,error=null,project=false,scenario=false,compact=false}={}) {
  const markup=cases.map(item=>{
    const work=workState(item),title=currentTitle(item),suppliers=item.supplier_count==null?'Suppliers not reported':`${item.supplier_count} suppliers`;
    const reference=item.display_reference||String(item.id||'').slice(-8).toUpperCase()||'—';
    const details=[...(compact?[reference]:[]),title,work.label,suppliers].join(' · ');
    const content=compact
      ? `<span class="case-preview-reference">${e(reference)}</span><strong>${e(title)}</strong><i class="status-dot ${e(work.tone)}" aria-hidden="true"></i><span class="saved-search-hint" role="tooltip" aria-hidden="true">${e(details)}</span>`
      : `<span class="status-dot ${e(work.tone)}"></span><span><strong>${e(title)}</strong><small>${e(work.label)} · ${e(suppliers)}</small></span>`;
    const attrs=`${scenario?'data-desk-case':'data-case'}="${e(item.id)}" title="${e(details)}"${compact?` aria-label="${e(details)}"`:''} aria-current="${currentId===item.id?'page':'false'}"`;
    return project?`<a ${attrs} href="/?case=${encodeURIComponent(item.id)}&amp;view=desk">${content}</a>`:`<button type="button" class="command-list-row" ${attrs}${compact&&!scenario?' data-command-handoff':''}>${content}</button>`;
  }).join('') || `<p class="case-list-empty">${error?'Saved cases unavailable. Use Retry loading above.':'No saved cases yet.'}</p>`;
  return {markup,count:error&&!cases.length?'Unavailable':cases.length};
}
export function requestHandoff(params) {return params.get('view')==='desk'&&params.get('request')==='new'&&!params.has('case');}

export function observeWorkspaceHeader(root=document) {
  const header=root.getElementById('workspace-header'),app=root.getElementById('app');
  const workspace=header.parentElement;
  const update=()=>app.style.setProperty('--workspace-header-height',`${header.getBoundingClientRect().height/(workspace.currentCSSZoom||1)}px`);
  update();
  const observer=new ResizeObserver(update);
  observer.observe(header);
  observer.observe(workspace);
  return observer;
}
