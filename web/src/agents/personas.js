import {ownerOf,roleLabel} from './roles.js';
import { escapeHtml as e } from '../comparisons/table.js';

// Cutout padding is a fraction of native width; portraits share the badge edge treatment.
export const PERSONAS=[
  {id:'gen-2',name:'Reem',stage:'brief',role:'Sourcing Brief',src:'/src/assets/personas/saqr-reem.webp',workspaceSrc:'/src/assets/personas/saqr-reem-workspace-v2.webp',workspaceBottomEdge:'flat',workspaceBottomInset:0,bottomInset:5/267,leftInset:8/267},
  {id:'gen-1',name:'Emma',stage:'research',role:'Market Research',src:'/src/assets/personas/saqr-emma.webp',workspaceSrc:'/src/assets/personas/saqr-emma-workspace-v2.webp',workspaceBottomEdge:'flat',workspaceBottomInset:0,bottomInset:1/267,leftInset:6/267},
  {id:'gen-3',name:'Alex',stage:'qualification',role:'Qualification',src:'/src/assets/personas/saqr-alex.webp',workspaceSrc:'/src/assets/personas/saqr-alex-workspace-v2.webp',workspaceBottomEdge:'flat',workspaceBottomInset:0,bottomInset:6/267,leftInset:6/267},
  {id:'gen-4',name:'Moe',stage:'outreach',role:'Outreach & Negotiation',src:'/src/assets/personas/saqr-moe.webp',workspaceSrc:'/src/assets/personas/saqr-moe-workspace-v2.webp',workspaceBottomEdge:'flat',workspaceBottomInset:0,bottomInset:2/267,leftInset:3/267},
  {id:'gen-5',name:'Ethan',stage:'comparison',role:'Commercial Intelligence',src:'/src/assets/personas/saqr-ethan.webp',workspaceSrc:'/src/assets/personas/saqr-ethan-workspace-v2.webp',workspaceBottomEdge:'flat',workspaceBottomInset:0,bottomInset:3/267,leftInset:3/267},
  {id:'gen-6',name:'Rashid',role:'Emirati man',src:'/src/assets/personas/saqr-rashid.webp',workspaceSrc:'/src/assets/personas/saqr-rashid-workspace-v2.webp',workspaceBottomEdge:'flat',workspaceBottomInset:0,bottomEdge:'flat',bottomInset:13/267,leftInset:6/267},
  {id:'gen-7',name:'Maryam',role:'Emirati woman',src:'/src/assets/personas/saqr-maryam.webp',workspaceSrc:'/src/assets/personas/saqr-maryam-workspace-v2.webp',workspaceBottomEdge:'flat',workspaceBottomInset:0,bottomEdge:'flat',leftInset:8/267},
  {id:'gen-8',name:'Karim',role:'Levantine man',src:'/src/assets/personas/saqr-karim.webp',workspaceSrc:'/src/assets/personas/saqr-karim-workspace-v2.webp',workspaceBottomEdge:'flat',workspaceBottomInset:0,bottomInset:3/267,leftInset:2/267},
  {id:'gen-9',name:'Dima',role:'Levantine woman',src:'/src/assets/personas/saqr-dima.webp',workspaceSrc:'/src/assets/personas/saqr-dima-workspace-v2.webp',workspaceBottomEdge:'flat',workspaceBottomInset:0,bottomEdge:'flat',leftInset:7/267},
  {id:'gen-10',name:'Aisha',role:'Oxblood jacket',src:'/src/assets/personas/saqr-aisha.webp',workspaceSrc:'/src/assets/personas/saqr-aisha-workspace-v2.webp',workspaceBottomEdge:'flat',workspaceBottomInset:0,bottomInset:3/267,leftInset:6/267},
  {id:'gen-11',name:'Sophia',role:'Slate hijab',src:'/src/assets/personas/saqr-sophia.webp',workspaceSrc:'/src/assets/personas/saqr-sophia-workspace-v2.webp',workspaceBottomEdge:'flat',workspaceBottomInset:0,bottomEdge:'flat',leftInset:7/267},
  {id:'gen-12',name:'Khalid',role:'Blond hair',src:'/src/assets/personas/saqr-khalid.webp',workspaceSrc:'/src/assets/personas/saqr-khalid-workspace-v2.webp',workspaceBottomEdge:'flat',workspaceBottomInset:0,bottomInset:4/267,leftInset:2/267},
  {id:'gen-13',name:'Adnan',role:'Dark hair',src:'/src/assets/personas/saqr-adnan.webp',workspaceSrc:'/src/assets/personas/saqr-adnan-workspace-v2.webp',workspaceBottomEdge:'flat',workspaceBottomInset:0,bottomInset:4/267,leftInset:4/267},
  {id:'gen-14',name:'Priya',role:'Copper tailoring',src:'/src/assets/personas/saqr-priya.webp',workspaceSrc:'/src/assets/personas/saqr-priya-workspace-v2.webp',workspaceBottomEdge:'flat',workspaceBottomInset:0,bottomInset:4/267,leftInset:6/267},
  {id:'gen-15',name:'Kenji',role:'Graphite detail',src:'/src/assets/personas/saqr-kenji.webp',workspaceSrc:'/src/assets/personas/saqr-kenji-workspace-v2.webp',workspaceBottomEdge:'flat',workspaceBottomInset:0,bottomInset:5/267,leftInset:5/267},
];
const symbols={brief:'✎',research:'◎',qualification:'✓',outreach:'↗',comparison:'≋'};
export function personaFor(stage,values={}) {
  const saved=values.agent_personas||{},owner=ownerOf(stage);
  const conflict=owner==='supplier_intelligence'&&saved.research&&saved.qualification&&saved.research!==saved.qualification;
  const selected=saved[owner]??(conflict?null:owner==='supplier_intelligence'?(saved.research??saved.qualification):saved[stage]);
  if(conflict&&!saved[owner])return null;
  if(selected==='role')return null;
  // Earlier collection choices fall back to this role's refreshed portrait.
  return PERSONAS.find(item=>item.id===selected)||PERSONAS.find(item=>item.stage===(owner==='supplier_intelligence'?'research':stage))||null;
}
export function avatarContent(stage,values={},workspace=false) {
  const persona=personaFor(stage,values);
  const src=persona&&(workspace&&persona.workspaceSrc||persona.src);
  return persona?`<img src="${src}" alt="" loading="lazy" width="48" height="48">`:`<span aria-hidden="true">${symbols[stage]||'◎'}</span>`;
}
export function agentAvatar(stage,values={},className='') {
  const workspace=className==='workspace-photo';
  const portrait=workspace||className==='compact-photo'?personaFor(stage,values):null;
  const bottomEdge=workspace?(portrait?.workspaceBottomEdge||portrait?.bottomEdge):portrait?.bottomEdge;
  const bottomInset=workspace?(portrait?.workspaceBottomInset??portrait?.bottomInset):portrait?.bottomInset;
  const edge=portrait?` data-avatar-edge="${bottomEdge||'natural'}" style="--avatar-bottom-inset:${bottomInset||0};--avatar-left-inset:${portrait.leftInset||0}"`:'';
  return `<span class="specialist-avatar ${e(className)}" data-agent-avatar="${e(stage)}"${edge}>${avatarContent(stage,values,className==='workspace-photo')}</span>`;
}
export function personaDialog(agent,values={},compact=false) {
  const selected=personaFor(agent.stage,values)?.id||'role';
  const saved=values.agent_personas||{};
  const conflict=ownerOf(agent.stage)==='supplier_intelligence'&&!saved.supplier_intelligence&&saved.research&&saved.qualification&&saved.research!==saved.qualification;
  const conflictNote=conflict?'<p class="persona-conflict" role="status">Your Research and Qualification avatar choices differ. Both are preserved. Choose one avatar for Supplier Intelligence.</p>':'';
  if(compact)return `<form method="dialog"><header><div><small>${e(agent.name)}</small><h2 id="persona-title">Choose avatar</h2></div><button type="submit" aria-label="Close persona chooser">×</button></header>${conflictNote}<div class="persona-options" role="group" aria-label="Choose an agent persona">${PERSONAS.map(persona=>`<button type="button" data-persona-choice="${persona.id}" data-persona-stage="${agent.stage}" aria-pressed="${selected===persona.id}" aria-label="${e(persona.name+' · '+persona.role)}" title="${e(persona.role)}"><img src="${persona.src}" alt="" loading="lazy" width="40" height="48"><strong>${e(persona.name)}</strong></button>`).join('')}</div><button class="persona-role-choice" type="button" data-persona-choice="role" data-persona-stage="${agent.stage}" aria-pressed="${selected==='role'}">Use role symbol</button><p class="form-error" role="alert" hidden></p><p data-persona-status role="status"></p></form>`;
  return `<form method="dialog"><header><div><span class="eyebrow">PERSONAL APPEARANCE</span><h2 id="persona-title">${e(agent.name)}</h2></div><button type="submit" class="text-button" aria-label="Close persona chooser">Close ×</button></header><p>Choose a face or the role symbol. The agent's job and authority stay the same.</p>${conflictNote}<div class="persona-options" role="group" aria-label="Choose an agent persona">${PERSONAS.map((persona,index)=>`<button type="button" data-persona-choice="${persona.id}" data-persona-stage="${agent.stage}" aria-pressed="${selected===persona.id}"><img src="${persona.src}" alt="" loading="lazy" width="80" height="88"><strong>Avatar ${String(index+1).padStart(2,'0')}</strong><small>${e(persona.role)}</small>${persona.stage===agent.stage?'<span class="persona-recommended">Suggested</span>':''}</button>`).join('')}</div><button class="persona-role-choice" type="button" data-persona-choice="role" data-persona-stage="${agent.stage}" aria-pressed="${selected==='role'}"><span class="specialist-avatar">${avatarContent(agent.stage,{agent_personas:{[agent.stage]:'role'}})}</span><strong>Use role symbol</strong><small>A simpler view</small></button><p class="small-note">15 Saqr portraits based on your AgentCTRL characters. Your choice saves to your personal profile.</p><p class="form-error" role="alert" hidden></p><p data-persona-status role="status"></p></form>`;
}

// The portrait is presentation; only this separate control opens the chooser.
export function avatarEdit(stage, name) {
  return `<button type="button" class="avatar-edit-icon" data-agent-persona="${e(stage)}" aria-haspopup="dialog" aria-controls="agent-persona-dialog" aria-label="Change ${e(name)} avatar" title="Change avatar"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="m15 5 4 4M4 20l4-1L20 7a2.8 2.8 0 0 0-4-4L4 15z"/></svg></button>`;
}
export function replyIdentity(stage, values={}, label='') {
  return `<div class="reply-identity">${agentAvatar(stage,values,'reply-avatar')}<span>${e(label||roleLabel(stage))}</span></div>`;
}

// Outfit families are display metadata. They never change authority or connection health.
const avatarThemes={'gen-1':'prussian','gen-2':'prussian','gen-3':'slate','gen-4':'prussian','gen-5':'slate','gen-6':'prussian','gen-7':'prussian','gen-8':'slate','gen-9':'slate','gen-10':'oxblood','gen-11':'slate','gen-12':'obsidian','gen-13':'obsidian','gen-14':'copper','gen-15':'obsidian'};
export const avatarTheme=(stage,preferences={})=>avatarThemes[personaFor(stage,preferences)?.id]||'role';

export function buyerIdentity(label='You') {
  return `<div class="reply-identity buyer-identity"><span>${e(label)}</span><span class="buyer-avatar" aria-hidden="true"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.4"><circle cx="10" cy="6" r="3"/><path d="M4 17v-2a6 6 0 0 1 12 0v2"/></svg></span></div>`;
}
