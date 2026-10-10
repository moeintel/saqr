import { escapeHtml as e } from '../comparisons/table.js';

const names=['Orion','Aria','Circuit','Nova','Cipher','Rafiq','Lyra','Eliot','Yuki','Jax','Noor','Forge','Prism','Dante','Saya','Reef','Blaze','Aurora','Ghost','Zara'];
export const PERSONAS=names.map((name,index)=>({id:`gen-${index+1}`,name,src:`/src/assets/personas/av-gen-${String(index+1).padStart(2,'0')}.png`}));
const symbols={brief:'✎',research:'◎',qualification:'✓',outreach:'↗',comparison:'≋'};
export function personaFor(stage,values={}) {return PERSONAS.find(item=>item.id===values.agent_personas?.[stage])||null;}
export function avatarContent(stage,values={}) {
  const persona=personaFor(stage,values);
  return persona?`<img src="${persona.src}" alt="" loading="lazy" width="48" height="48">`:`<span aria-hidden="true">${symbols[stage]||'◎'}</span>`;
}
export function agentAvatar(stage,values={},className='') {
  return `<span class="specialist-avatar ${e(className)}" data-agent-avatar="${e(stage)}">${avatarContent(stage,values)}</span>`;
}
export function personaDialog(agent,values={}) {
  const selected=personaFor(agent.stage,values)?.id||'role';
  return `<form method="dialog"><header><div><span class="eyebrow">PERSONAL APPEARANCE</span><h2 id="persona-title">${e(agent.name)}</h2></div><button type="submit" class="text-button" aria-label="Close persona chooser">Close ×</button></header><p>Choose a familiar face, or keep the role symbol. Its job and authority stay the same.</p><div class="persona-options" role="group" aria-label="Choose an agent persona"><button type="button" data-persona-choice="role" data-persona-stage="${agent.stage}" aria-pressed="${selected==='role'}"><span class="specialist-avatar">${avatarContent(agent.stage,{})}</span><strong>Role symbol</strong></button>${PERSONAS.map(persona=>`<button type="button" data-persona-choice="${persona.id}" data-persona-stage="${agent.stage}" aria-pressed="${selected===persona.id}"><img src="${persona.src}" alt="" loading="lazy" width="64" height="64"><strong>${persona.name}</strong></button>`).join('')}</div><p class="small-note">Original generated personas from your AgentCTRL collection. Selection saves to your personal Saqr profile.</p><p class="form-error" role="alert" hidden></p><p data-persona-status role="status"></p></form>`;
}
