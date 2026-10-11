import {renderK2Brand} from './k2-brand.js?v=20261011-conversation-redesign';
import { escapeHtml as escape } from "../comparisons/table.js";

export function renderAssistant(
  caseData,
  appearance = "mira",
  health = {},
  surface = "Sourcing case",
  { title } = {},
) {
  const person = appearance === "rami" ? "Rami" : "Mira";
  const successful = (caseData.drafts || []).find(
    (item) => item.model && Object.keys(item.model).length,
  );
  const model = successful?.model?.model_id || successful?.model?.label || health.model;
  const attribution = successful
    ? `Recorded generation · ${model || "model identity retained"}`
    : health.model_configured
      ? `Model: ${model || "configured K2 model"}`
      : "IFM K2 Horizon candidate · not connected";
  const context = caseData.run?.reason ||
    `I am beside the ${surface.toLowerCase()}. I can help draft wording from the current case; I cannot change commercial facts or approve a supplier.`;
  return `<div class="assistant-identity"><div class="assistant-portrait"><img class="assistant-image" src="/src/assets/${person.toLowerCase()}-idle.png" alt="${person}, Saqr companion appearance"><span aria-hidden="true"></span></div><div><span class="eyebrow">SAQR TEAM · ${escape(surface)}</span><div class="assistant-name"><h2>${escape(title || person)}</h2><span>Commercial companion</span></div><p id="assistant-status">${escape(context)}</p></div></div><div class="assistant-controls"><div class="appearance-switch" role="group" aria-label="Companion appearance"><button type="button" data-person="mira" aria-pressed="${person === "Mira"}">Mira</button><button type="button" data-person="rami" aria-pressed="${person === "Rami"}">Rami</button></div><div class="model-label">${renderK2Brand({model_configured:Boolean(successful)||health.model_configured,model},{theme:person==="Mira"?"emerald":"prussian"})}<span>${escape(attribution)}<small>Shared Model Service · commercial facts remain controlled</small></span></div></div>`;
}
