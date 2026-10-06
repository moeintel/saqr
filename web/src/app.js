import { api } from "./api.js";
import { renderEvidenceDetail, renderTab, supplierDetail } from "./cases/workspace.js";
import { bindRequestForm } from "./requests/form.js";

const state = { cases: [], current: null, tab: "overview" };
const elements = {
  app: document.querySelector("#app"), caseList: document.querySelector("#case-list"), count: document.querySelector("#case-count"),
  empty: document.querySelector("#empty-state"), workspace: document.querySelector("#case-workspace"), content: document.querySelector("#tab-content"),
  title: document.querySelector("#case-title"), reference: document.querySelector("#case-reference"), description: document.querySelector("#case-description"),
  status: document.querySelector("#case-status"), dataLabel: document.querySelector("#data-label"), tabs: document.querySelector("#case-tabs"),
  dialog: document.querySelector("#request-dialog"), form: document.querySelector("#request-form"), toast: document.querySelector("#toast"),
  drawer: document.querySelector("#evidence-drawer"), detail: document.querySelector("#evidence-detail"), more: document.querySelector("#more-actions"), menu: document.querySelector("#action-menu"),
};

async function boot() {
  bindRequestForm({ dialog: elements.dialog, form: elements.form, onCreate: createCase });
  bindEvents();
  await refreshCases();
  const selected = new URL(location.href).searchParams.get("case");
  if (selected && state.cases.some(item => item.id === selected)) await openCase(selected);
  elements.app.setAttribute("aria-busy", "false");
}

function bindEvents() {
  document.querySelectorAll("[data-action='new-request'],#new-request").forEach(button => button.addEventListener("click", () => elements.dialog.showModal()));
  document.querySelectorAll("[data-action='load-demo'],#load-demo").forEach(button => button.addEventListener("click", loadDemo));
  elements.caseList.addEventListener("click", event => { const button = event.target.closest("button[data-case]"); if (button) openCase(button.dataset.case); });
  elements.tabs.addEventListener("click", event => { const button = event.target.closest("button[data-tab]"); if (button) setTab(button.dataset.tab); });
  elements.tabs.addEventListener("keydown", event => { if (!["ArrowLeft","ArrowRight"].includes(event.key)) return; const tabs=[...elements.tabs.querySelectorAll("button")]; const index=tabs.indexOf(document.activeElement); const next=tabs[(index+(event.key==="ArrowRight"?1:-1)+tabs.length)%tabs.length]; next.focus(); next.click(); });
  elements.content.addEventListener("click", contentClick);
  elements.content.addEventListener("submit", contentSubmit);
  document.querySelector("#close-drawer").addEventListener("click", closeDrawer);
  document.querySelector("#recompute").addEventListener("click", recompute);
  document.querySelector("#run-controller").addEventListener("click", runController);
  elements.more.addEventListener("click", () => { elements.menu.hidden = !elements.menu.hidden; elements.more.setAttribute("aria-expanded", String(!elements.menu.hidden)); });
  elements.menu.addEventListener("click", async event => { if (event.target.dataset.caseAction === "stop") await stopCase(); });
}

async function refreshCases() {
  state.cases = await api.listCases();
  elements.count.textContent = state.cases.length;
  elements.caseList.innerHTML = state.cases.map(item => `<button type="button" class="${item.status}" data-case="${item.id}" aria-current="${state.current?.id === item.id ? "page" : "false"}"><span class="case-dot"></span><span><strong>${escapeHtml(item.title)}</strong><span class="case-meta"><span>${item.supplier_count} suppliers</span><span>${item.status.replaceAll("_"," ")}</span></span></span></button>`).join("");
}

async function createCase(payload) {
  const created = await api.createCase(payload);
  showToast("Sourcing brief created. Review the extracted requirements.");
  await refreshCases();
  await openCase(created.id, "requirements");
}

async function loadDemo() {
  setBusy(true, "Loading the persisted replay…");
  try { const created = await api.createDemo(); await refreshCases(); await openCase(created.id); showToast("Development replay loaded. Every supplier and quotation is labelled fixture data."); }
  catch (cause) { renderError(cause); }
  finally { setBusy(false); }
}

async function openCase(caseId, tab = state.tab) {
  setBusy(true, "Loading case state…");
  try {
    const [caseData, knowledge] = await Promise.all([api.getCase(caseId), api.getKnowledge(caseId)]);
    state.current = { ...caseData, reusable_knowledge: knowledge.candidates }; state.tab = tab;
    history.replaceState({}, "", `?case=${encodeURIComponent(caseId)}`);
    elements.empty.hidden = true; elements.workspace.hidden = false;
    renderHeader(); await refreshCases(); setTab(tab);
  } catch (cause) { renderError(cause); }
  finally { setBusy(false); }
}

function renderHeader() {
  const item=state.current; elements.title.textContent=item.title; elements.reference.textContent=item.id; elements.description.textContent=item.description;
  elements.status.textContent=item.status.replaceAll("_"," "); elements.status.className=`status-badge ${item.status}`;
  elements.dataLabel.textContent=item.data_label.replaceAll("_"," "); elements.dataLabel.className=`data-label ${item.data_label}`;
}

function setTab(tab) { state.tab=tab; elements.tabs.querySelectorAll("button").forEach(button => button.setAttribute("aria-selected",String(button.dataset.tab===tab))); closeDrawer(); renderCurrentTab(); }
function renderCurrentTab() { elements.content.innerHTML=renderTab(state.current,state.tab); }

async function recompute() {
  if (!state.current) return; setBusy(true,"Rechecking mandatory gates and commercial terms…");
  try { await api.compare(state.current.id); await openCase(state.current.id,"comparison"); showToast("Comparison refreshed against current requirement and evidence versions."); }
  catch(cause){renderError(cause)} finally{setBusy(false)}
}

async function runController() {
  if (!state.current) return; setBusy(true,"Assessing current context…");
  try { const result=await api.controller(state.current.id); await openCase(state.current.id,"activity"); showToast(`ACC response: ${result.decision.response.replaceAll("_"," ")} — ${result.decision.reason}`); }
  catch(cause){renderError(cause)} finally{setBusy(false)}
}

async function stopCase() {
  const reason=window.prompt("Record why the buyer is stopping this case:"); if (!reason) return;
  elements.menu.hidden=true;
  try { await api.stop(state.current.id,reason); await openCase(state.current.id); showToast("Case stopped and the reason was recorded."); } catch(cause){renderError(cause)}
}

async function contentSubmit(event) {
  if (event.target.id !== "requirements-form") return; event.preventDefault();
  const rows=[...event.target.querySelectorAll(".requirement-row")];
  const requirements=rows.map(row => { const get=field=>row.querySelector(`[data-field='${field}']`); const raw=get("value").value; const numeric=raw!==""&&!Number.isNaN(Number(raw))?Number(raw):raw; return { key:get("key").value,label:get("label").value,value:numeric,mandatory:get("mandatory").checked,operator:get("operator").value,unit:get("unit").value||null }; });
  const note=document.querySelector("#correction-note").value;
  try { await api.reviseRequirements(state.current.id,{requirements,unresolved_questions:[],correction_note:note}); await openCase(state.current.id,"requirements"); showToast("New requirement version saved. Existing decisions are now visibly versioned."); } catch(cause){renderError(cause)}
}

function contentClick(event) {
  const evidence=event.target.closest("[data-evidence]"); if(evidence){openEvidence(evidence.dataset.evidence);return}
  const supplier=event.target.closest("[data-supplier]"); if(supplier){elements.content.querySelectorAll("[data-supplier]").forEach(button=>button.setAttribute("aria-selected",String(button===supplier))); document.querySelector("#supplier-detail").innerHTML=supplierDetail(state.current,supplier.dataset.supplier)}
}

function openEvidence(evidenceId) { const item=state.current.evidence.find(record=>record.id===evidenceId); if(!item)return; elements.detail.innerHTML=renderEvidenceDetail(item); elements.drawer.hidden=false; document.querySelector("#close-drawer").focus(); }
function closeDrawer(){elements.drawer.hidden=true}
function setBusy(busy,label="Loading…"){elements.app.setAttribute("aria-busy",String(busy)); if(busy&&elements.workspace.hidden===false)elements.content.innerHTML=`<div class="loading">${escapeHtml(label)}</div>`}
function renderError(cause){elements.content.innerHTML=`<div class="error-state"><h2>That action did not complete</h2><p>${escapeHtml(cause.message)}</p><button class="button button-secondary" type="button" onclick="location.reload()">Reload saved state</button></div>`}
function showToast(message){elements.toast.textContent=message;elements.toast.hidden=false;clearTimeout(showToast.timer);showToast.timer=setTimeout(()=>elements.toast.hidden=true,5200)}
function escapeHtml(value){return String(value??"").replace(/[&<>'"]/g,char=>({"&":"&amp;","<":"&lt;",">":"&gt;","'":"&#39;",'"':"&quot;"})[char])}

boot().catch(cause => { elements.app.setAttribute("aria-busy","false"); elements.empty.innerHTML=`<div class="error-state"><h2>Saqr could not start</h2><p>${escapeHtml(cause.message)}</p></div>`; });
