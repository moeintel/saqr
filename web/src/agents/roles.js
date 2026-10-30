import {ROLE_CONTRACT} from './role-contract.js';

export const ownerOf = value => ROLE_CONTRACT.capability_owner[value] || (ROLE_CONTRACT.roles[value] ? value : null);
export const roleLabel = value => ROLE_CONTRACT.labels[ownerOf(value)] || 'Unassigned';
export const capabilityOf = row => row.effective_capability || row.capability || ROLE_CONTRACT.legacy_aliases[row.agent]?.capability || null;
export const ROLE_ROSTER = Object.entries(ROLE_CONTRACT.roles).map(([role, capabilities]) => ({
  role, stage: capabilities[0], capabilities, name: ROLE_CONTRACT.labels[role], short: ROLE_CONTRACT.labels[role],
}));
export const displayNumber = value => ROLE_ROSTER.findIndex(item => item.role === ownerOf(value)) + 1;
export function capabilityTabs(stage, {caseId=null}={}) {
  if(ownerOf(stage)!=='supplier_intelligence')return '';
  return `<nav class="capability-tabs" aria-label="Supplier Intelligence tools">${ROLE_CONTRACT.roles.supplier_intelligence.map(capability=>`<button type="button" ${caseId?`data-view="agent-${capability}"`:`data-desk-agent="${capability}"`} aria-current="${stage===capability?'page':'false'}">${ROLE_CONTRACT.capability_labels[capability]}</button>`).join('')}</nav>`;
}

// Immutable older execution receipts used display labels, not role IDs.
export const legacyRoleCapability = {'Sourcing Brief Agent':'brief','Market Research Agent':'research','Qualification Agent':'qualification','Outreach & Negotiation Agent':'outreach','Commercial Intelligence Agent':'comparison'};
