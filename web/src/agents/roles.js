import {ROLE_CONTRACT} from './role-contract.js';

export const ownerOf = value => ROLE_CONTRACT.capability_owner[value] || (ROLE_CONTRACT.roles[value] ? value : null);
export const roleLabel = value => ROLE_CONTRACT.labels[ownerOf(value)] || 'Unassigned';
export const capabilityOf = row => row.effective_capability || row.capability || ROLE_CONTRACT.legacy_aliases[row.agent]?.capability || null;
const journeyOrder = ['lead', 'supplier_intelligence', 'supplier_engagement', 'commercial_intelligence'];
export const ROLE_ROSTER = journeyOrder.map(role => {
  const capabilities = ROLE_CONTRACT.roles[role];
  const name = ROLE_CONTRACT.labels[role];
  return {role, stage: capabilities[0], capabilities, name, short: name};
});
export const displayNumber = value => ROLE_ROSTER.findIndex(item => item.role === ownerOf(value)) + 1;
export function capabilityTabs(stage, {caseId=null}={}) {
  if(ownerOf(stage)!=='supplier_intelligence')return '';
  return `<nav class="capability-tabs" aria-label="Supplier Intelligence tools">${ROLE_CONTRACT.roles.supplier_intelligence.map(capability=>`<button type="button" ${caseId?`data-view="agent-${capability}"`:`data-desk-agent="${capability}"`} aria-current="${stage===capability?'page':'false'}">${ROLE_CONTRACT.capability_labels[capability]}</button>`).join('')}</nav>`;
}

// Immutable older execution receipts used display labels, not role IDs.
export const legacyRoleCapability = {'Sourcing Brief Agent':'brief','Market Research Agent':'research','Qualification Agent':'qualification','Outreach & Negotiation Agent':'outreach','Commercial Intelligence Agent':'comparison'};
