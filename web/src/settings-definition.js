// Approved Settings route and source definition. No runtime authority is granted here.
import {ROLE_CONTRACT} from './agents/role-contract.js';
export const settingsGroups=[
 {id:'personal',name:'Personal',aliases:'My workspace',accent:'var(--role-brief)',pages:['appearance','branding','comfort','profile']},
 {id:'administration',name:'Workspace',aliases:'Administration',accent:'var(--workspace-brand-accent)',pages:['overview','categories','people','scope','integrations','operations','usage','release']},
 {id:'academic',name:'Research',aliases:'Research & evidence',accent:'var(--role-outreach)',pages:['research','architecture','datasets','runs','results','sources']},
];
export const settingsPages={
 categories:{name:'Categories & artwork',desc:'Shared categories, their artwork and the records that use them.',keywords:'catalogue taxonomy category icon image colour archive sort'},
 appearance:{name:'Appearance',desc:'Make Saqr feel right for the way you work.',keywords:'theme light dark precision editorial command visual'},
 branding:{name:'Brand & logo',desc:'The selected Saqr identity, kept here for reference.',keywords:'logo brand signature elegant modern selected concept html branding'},
 comfort:{name:'Comfort & companion',desc:'Set your reading comfort, motion and commercial companion.',keywords:'text scale accessibility motion mira rami assistant reading & companion'},
 profile:{name:'Profile & start page',desc:'Your preferences, your starting point, and a simple reset.',keywords:'personal privacy language reset start destination profile & defaults'},
 overview:{name:'Workspace status',desc:'The active operating boundary and the connections that support it.',keywords:'admin system readiness status configured environment workspace overview'},
 people:{name:'People & access',desc:'Give people a responsibility and explicit access to the cases they need.',keywords:'identity roles permissions case grants sign in session oidc'},
 scope:{name:'Scope & policy',desc:'Inspect the active version. Prepare a change before anyone activates it.',keywords:'category jurisdiction language data retention configuration draft validate operating configuration'},
 integrations:{name:'Connected services',desc:'See what is connected, what it can do, and what is still needed.',keywords:'model service k2 credentials provider discovery market search mailbox email connections'},
 usage:{name:'Usage & costs',desc:'See where your AI work goes. Recorded tokens, calls and gaps across your accessible cases.',keywords:'tokens usage counter input output failed retries agents categories cases models coverage usage analyst'},
 operations:{name:'Activity & recovery',desc:'Follow saved sourcing work from a role action to its supporting record.',keywords:'runtime system record acc intervention action outbox model costs recovery audit operations & trace'},
 release:{name:'Versions & release',desc:'A clear record of configuration decisions and external release gates.',keywords:'version validation activation history administrator access audit production release & audit'},
 research:{name:'Research overview',desc:'The complete sourcing project, with distinct academic contributions.',keywords:'professor university nlp production capstone assessment purpose proposal'},
 architecture:{name:'Agents & architecture',desc:'How the four roles, shared model and context controller work together.',keywords:'roles acc seven responses workflow state business controls durable layer architecture & agents'},
 datasets:{name:'Datasets & review',desc:'Register an exact source snapshot and keep permission separate from research.',keywords:'dataset snapshot hash permission data owner assign reviewer annotator adjudicator data & reviewers'},
 runs:{name:'Experiments',desc:'Freeze the inputs, preserve the run, and keep every conclusion tied to evidence.',keywords:'run seed draft freeze queue result nlp production acc protocol jobs experiment registry'},
 results:{name:'Findings & limitations',desc:'What the recorded evidence supports, and what remains untested.',keywords:'negative fixture metrics comparison findings lexical recall local replay results & limitations'},
 sources:{name:'Reference library',desc:'Inspect the controlled references, methods and hashed evidence behind each claim.',keywords:'master proposal locked source sha hash methods files assessment documents source library'},
};

export const roleDescriptions = {
  buyer: 'Reviews the brief, mandate, requirements and commercial recommendation.',
  operator: 'Validates configuration, operates bounded supplier collection and local cache builds, and runs recovery within granted cases.',
  data_owner: 'Permits or restricts the declared use of a registered dataset snapshot.',
  release_owner: 'Activates a validated configuration. External gates still apply.',
  researcher: 'Registers datasets, reviewer assignments and allowlisted run drafts.',
  reviewer: 'Reviews evidence within the permitted research responsibility.',
  workspace_admin: 'Manages membership and drafts configuration. Case grants remain separate.',
};
export function resolveSettingsRoute(workspace = 'personal', section = '', view = 'settings', hash = '') {
  const legacy = {
    'settings-appearance':'appearance', 'settings-reading':'comfort', 'settings-start':'profile',
    'settings-privacy':'profile', 'settings-reset':'profile', 'admin-people':'people',
    'admin-scope':'scope', 'admin-integrations':'integrations', 'admin-operations':'operations',
    'admin-release':'release', 'academic-overview':'research', 'academic-datasets':'datasets', 'academic-data':'datasets', 'academic-reviewers':'datasets',
    'academic-runs':'runs', 'academic-results':'results', 'academic-sources':'sources',
  };
  const anchor=String(hash||'').replace(/^#/, '');
  const selected = Object.hasOwn(settingsPages, section) ? section : Object.hasOwn(legacy,anchor) ? legacy[anchor] : null;
  if (selected) return {workspace: settingsGroups.find(g => g.pages.includes(selected)).id, section: selected};
  const id = view === 'system' ? 'administration' : view === 'research' ? 'academic'
    : settingsGroups.some(g => g.id === workspace) ? workspace : 'personal';
  return {workspace: id, section: view === 'system' ? 'operations' : settingsGroups.find(g => g.id === id).pages[0]};
}
export function searchSettings(query = '') {
  const terms = query.trim().toLowerCase().split(/\s+/).filter(Boolean);
  return settingsGroups.map(group => ({...group, pages: group.pages.filter(id => {
    const text = `${group.name} ${group.aliases||''} ${settingsPages[id].name} ${settingsPages[id].keywords}`.toLowerCase();
    return terms.every(term => text.includes(term));
  })})).filter(group => group.pages.length);
}
export function canReadSettings(section, roles = []) {
  if (settingsGroups[0].pages.includes(section)) return true;
  if (['operations','usage'].includes(section)) return roles.some(r => ['buyer','operator','release_owner'].includes(r));
  if (settingsGroups[1].pages.includes(section)) return roles.some(r => ['operator','data_owner','release_owner','workspace_admin'].includes(r));
  return roles.some(r => ['researcher','reviewer','data_owner'].includes(r));
}
export const canConfigureResearch = (roles = []) => roles.some(r => ['researcher','reviewer'].includes(r));
export function configurationPayload(values, base = {}) {
  return {
    reason: values.reason,
    config: {...base,
      ...(Object.hasOwn(values,'goal_first_entry')?{goal_first_entry:values.goal_first_entry==='true'}:{}),
      ...(values.retrieval?{retrieval:JSON.parse(values.retrieval)}:{}),
      integrations: {...base.integrations,...(values.supplier_index?{supplier_index:JSON.parse(values.supplier_index)}:{})},
      operating_scope: {...base.operating_scope, category: values.category, jurisdiction: values.jurisdiction, primary_language:'en'},
      session_minutes: Number(values.session_minutes),
      retention: {...base.retention, case_days:Number(values.case_days), access_audit_days:Number(values.access_audit_days), research_days:Number(values.research_days)},
    },
  };
}

export function mailboxProfilePayload(values) {
  return {provider:'smtp_imap',smtp_host:values.smtp_host,smtp_tls:values.smtp_tls,smtp_port:values.smtp_tls==='implicit'?465:587,
    imap_host:values.imap_host,imap_port:993,sender:values.sender,username:values.username,password_env:values.password_env,
    inbox_folder:values.inbox_folder,sent_folder:values.sent_folder,send_cost_aed:values.send_cost_aed,read_cost_aed:values.read_cost_aed,
    timeout_seconds:Number(values.timeout_seconds),max_message_bytes:Number(values.max_message_bytes)};
}
export function collectionJobPayload(values, index, requestKey) {
  const config=index?.configuration||{};
  const source=index?.profiles?.find(p=>p.id===values.source_id&&p.permission==='permitted');
  if(!source||source.kind==='wider_web_archive')throw new Error('Choose a reviewed hub or automatic discovery recipe.');
  const fixture=values.fixture==='true',automatic=source.kind==='automatic_wider_web';
  if(fixture!==Boolean(source.fixture))throw new Error('Select the source’s recorded or offline data class.');
  if(!fixture&&(!config.collection||!config.live_approved||!config.enabled))throw new Error('Live collection is disabled. Review the source and operating release first.');
  if(!fixture&&automatic&&!config.automatic_discovery?.enabled)throw new Error('Automatic wider-web discovery is disabled.');
  const requests=Number(values.max_requests),bytes=Number(values.max_bytes);
  if(!Number.isInteger(requests)||requests<1||requests>1000||!Number.isInteger(bytes)||bytes<1024||bytes>524288000)throw new Error('Use finite whole-number collection limits.');
  if(source.market_feed) {
    const limits=index.market_feed_limits;
    if(!limits || requests>limits.max_requests || bytes>limits.max_bytes)throw new Error('Use the server’s bounded price-feed limits; prepare a price-feed capture.');
    return {source_id:source.id,mode:'source',expected_config_id:index.config_id,request_key:requestKey,
      max_requests:requests,max_bytes:bytes,fixture,max_depth:0,max_domains:1,max_pages_per_domain:1,seconds:limits.seconds};
  }
  return {source_id:source.id,mode:automatic?'automatic_wider_web':'source',expected_config_id:index.config_id,request_key:requestKey,max_requests:requests,max_bytes:bytes,fixture};
}

export function academicRunPayload(values, allowedJobs = []) {
  const job = allowedJobs.find(j => j.key === values.job_key);
  if (!job) throw new Error('Choose an allowlisted research job.');
  return {
    track:job.track, job_key:job.key, dataset_snapshot_id:values.dataset_snapshot_id || null,
    reviewer_assignment_ids:values.reviewer_assignment_id ? [values.reviewer_assignment_id] : [],
    objective:values.objective, limitations:values.limitations, random_seed:Number(values.random_seed),
  };
}
export const architecture = {
  source: 'docs/reference/fall-2026/saqr-fall-2026-final.pdf',
  sha256: 'a158807f7d19333455e11095b6c4e87f2cc911170ff61d837e09e1eecf6625c8',
  question: 'Under the same model, tools, information access and total operating budget, can an Adaptive Context Controller reduce incorrect agent actions caused by outdated, conflicting or unrelated context and improve usable sourcing outcomes compared with strong state-management and retrieval baselines?',
  roles: Object.entries(ROLE_CONTRACT.roles).map(([role, capabilities]) => [
    ROLE_CONTRACT.labels[role], capabilities.map(capability => ROLE_CONTRACT.capability_labels[capability]).join('; '),
  ]),
  responses:['continue','retrieve or re-ground','reconstruct context','revise the action','clarify','escalate','stop'],
  variants:['Strong fixed workflow','General tool-using agent with strong state and retrieval','Full context refresh','Same general agent with ACC'],
};
