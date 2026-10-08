import { api } from "./api.js";
import { renderSourcingDesk } from "./cases/desk.js?v=20261007-3";
import { currentTitle, renderTab, requirementRow } from "./cases/workspace.js?v=20261006-7";
import {
  decisionState,
  importantRequirements,
  label,
  requirementText,
  workState,
} from "./cases/presentation.js?v=20261006-7";
import { renderDocumentSource, renderEvidenceSource } from "./components/source-inspector.js?v=20261006-7";
import { renderCaseJourney } from "./components/workflow-view.js?v=20261006-7";
import { bindRequestForm } from "./requests/form.js";
import { authorityPayload } from "./cases/authority.js";
import { renderSettingsCenter } from "./settings-center.js?v=20261008-3";
import { portfolioContentFingerprint, renderPortfolioWorkspace } from "./portfolio.js?v=20261008-5";
import { escapeHtml as escape } from "./comparisons/table.js?v=20261006-7";

const $ = (id) => document.getElementById(id);
const TABS = ["desk", "suppliers", "evidence", "decision"];
const PORTFOLIO_PAGES = new Set(["cases", "suppliers", "quotations", "knowledge"]);
const aliases = { overview: "desk", requirements: "desk", activity: "desk", conversations: "suppliers", comparison: "decision", knowledge: "evidence" };
const VISUAL_PROFILE_KEY = "saqr.visualProfile";
const VISUAL_STYLES = new Set(["precision", "editorial", "command"]);
const APPEARANCES = new Set(["light", "dark"]);
let preferenceWarning = null;
const readPreference = (key) => {
  try { return localStorage.getItem(key); }
  catch { preferenceWarning = "Browser storage is unavailable. Preferences will last for this session only."; return null; }
};
const savePreference = (key, value) => {
  try { localStorage.setItem(key, value); preferenceWarning = null; return true; }
  catch { preferenceWarning = "Could not save this preference. It will last for this session only."; return false; }
};
const state = {
  cases: [], current: null, page: "desk", tab: "desk", supplier: null,
  systemCaseId: null, session: null,
  preferences: null, settingsTab: "personal", administration: null,
  administrationError: null, academicSettings: null, academicError: null,
  filter: "All", deskRegion: "all", deskAgent: "all", deskCase: "all", deskMode: "recorded", workflowExpanded: false, health: {},
  portfolioSummary: null, portfolioData: null, portfolioSearch: null,
  portfolioError: null, portfolioQuery: "", portfolioDataClass: "recorded",
  portfolioRegion: "", portfolioStage: "", portfolioState: "", portfolioActivity: null,
  portfolioPageNotice: null,
  lastPortfolioSuccess: null, pollFailures: 0, nextPollAt: 0,
  person: readPreference("saqr.assistantAppearance") === "rami" ? "rami" : "mira",
  reducedMotion: readPreference("saqr.reducedMotion") === "true",
  motion: {}, loadError: null, busy: false, dirty: false, hydrated: false, openEpoch: 0,
};
const scalar = (raw) => raw === "" ? null : raw === "true" ? true : raw === "false" ? false : Number.isFinite(Number(raw)) ? Number(raw) : raw;
let toastTimer;
let sourceReturnFocus;
let journeyReplayTimer;
let portfolioSearchTimer;
let deskLeaseTimer;
let portfolioLoadSequence = 0;
let pollInFlight = false;
let portfolioRequests = 0;
const systemMotionPreference = window.matchMedia?.("(prefers-reduced-motion: reduce)");
const motionIsReduced = () => state.reducedMotion || Boolean(systemMotionPreference?.matches);

function applyVisualProfile({ style, appearance } = {}) {
  const root = document.documentElement;
  const nextStyle = VISUAL_STYLES.has(style) ? style : root.dataset.visualStyle || "precision";
  const nextAppearance = APPEARANCES.has(appearance) ? appearance : root.dataset.appearance || "light";
  root.dataset.visualStyle = nextStyle;
  root.dataset.appearance = nextAppearance;
  savePreference(VISUAL_PROFILE_KEY, JSON.stringify({ style: nextStyle, appearance: nextAppearance }));
  const capitalize = (value) => `${value[0].toUpperCase()}${value.slice(1)}`;
  if ($("appearance-summary")) $("appearance-summary").textContent = `${capitalize(nextStyle)} · ${capitalize(nextAppearance)}`;
  document.querySelector('meta[name="theme-color"]').content = nextAppearance === "dark" ? "#07141b" : "#f4f1e9";
  document.querySelectorAll("button[data-visual-style]").forEach((button) => button.setAttribute("aria-pressed", String(button.dataset.visualStyle === nextStyle)));
  document.querySelectorAll("button[data-appearance]").forEach((button) => button.setAttribute("aria-pressed", String(button.dataset.appearance === nextAppearance)));
}

function toast(message) {
  $("toast").textContent = message;
  $("toast").hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => ($("toast").hidden = true), 6000);
}
function showError(error, container) {
  const node = container?.querySelector(".form-error") || container?.querySelector(".generation-error");
  if (node) { node.textContent = error.message; node.hidden = false; return; }
  $("global-error").querySelector("span").textContent = error.message;
  $("global-error").hidden = false;
}
function canNavigate() {
  if (state.busy) { toast("Wait for the current request to finish."); return false; }
  return !state.dirty || window.confirm("Leave these unsaved edits? Saved wording and case records will be retained.");
}
function applyMotionPreference() {
  document.documentElement.classList.toggle("reduced-motion", motionIsReduced());
  $("reduce-motion").setAttribute("aria-pressed", String(state.reducedMotion));
  $("reduce-motion").textContent = state.reducedMotion
    ? "Use recorded motion"
    : systemMotionPreference?.matches ? "System is reducing motion" : "Reduce motion";
}
function settingsMarkup() {
  return renderSettingsCenter({
    active: state.settingsTab,
    personal: state.preferences,
    administration: state.administration,
    administrationError: state.administrationError,
    academic: state.academicSettings,
    academicError: state.academicError,
    roles: state.session?.principal?.roles || [],
    systemReducedMotion: systemMotionPreference?.matches || false,
    warning: preferenceWarning,
  });
}

function applyPersonalSettings() {
  const values = state.preferences?.values;
  if (!values) return;
  state.person = values.assistant;
  state.reducedMotion = Boolean(values.reduced_motion);
  document.documentElement.dataset.textScale = values.text_scale;
  applyVisualProfile({ style: values.visual_style, appearance: values.appearance });
  savePreference("saqr.assistantAppearance", state.person);
  savePreference("saqr.reducedMotion", String(state.reducedMotion));
  savePreference("saqr.textScale", values.text_scale);
  savePreference("saqr.startDestination", values.start_destination);
  applyMotionPreference();
}

function legacyPreferences() {
  let profile = {};
  try { profile = JSON.parse(readPreference(VISUAL_PROFILE_KEY) || "{}"); } catch { profile = {}; }
  return {
    visual_style: VISUAL_STYLES.has(profile.style) ? profile.style : "precision",
    appearance: APPEARANCES.has(profile.appearance) ? profile.appearance : "light",
    reduced_motion: readPreference("saqr.reducedMotion") === "true",
    assistant: readPreference("saqr.assistantAppearance") === "rami" ? "rami" : "mira",
    text_scale: ["standard", "large", "larger"].includes(readPreference("saqr.textScale")) ? readPreference("saqr.textScale") : "standard",
    start_destination: readPreference("saqr.startDestination") === "last_workspace" ? "last_workspace" : "command",
    legacy_import: true,
  };
}

async function hydratePreferences() {
  state.preferences = await api.preferences();
  if (!state.preferences.legacy_imported) {
    state.preferences = await api.updatePreferences(legacyPreferences());
  }
  applyPersonalSettings();
}

async function savePersonalSetting(key, rawValue) {
  const value = key === "reduced_motion" ? rawValue === "true" : rawValue;
  state.preferences = await api.updatePreferences({ [key]: value });
  applyPersonalSettings();
  $("secondary-workspace").innerHTML = settingsMarkup();
}
function renderNavigation() {
  $("case-count").textContent = state.cases.length;
  $("sourcing-desk").setAttribute("aria-current", state.page === "desk" ? "page" : "false");
  for (const page of PORTFOLIO_PAGES) {
    $(`${page}-nav`).setAttribute("aria-current", state.page === page ? "page" : "false");
  }
  $("settings-nav").setAttribute("aria-current", state.page === "settings" ? "page" : "false");
  $("new-request").hidden = state.page === "desk";
  $("mobile-case-select").innerHTML = '<option value="">Sourcing desk</option>' + state.cases.map((item) => `<option value="${item.id}" ${state.current?.id === item.id ? "selected" : ""}>${escape(currentTitle(item))}</option>`).join("");
  $("case-list").innerHTML = state.cases.map((item) => {
    const work = workState(item);
    return `<button type="button" data-case="${item.id}" aria-current="${state.current?.id === item.id ? "page" : "false"}"><span class="status-dot ${escape(work.tone)}"></span><span><strong>${escape(currentTitle(item))}</strong><small>${escape(work.label)} · ${item.supplier_count} suppliers</small></span></button>`;
  }).join("");
}
function renderDesk({ playFalcon = false } = {}) {
  const cases = state.deskMode === "recorded" && state.portfolioSummary
    ? state.portfolioSummary.items
    : state.cases;
  $("desk-workspace").innerHTML = renderSourcingDesk(cases, {
    filter: state.filter,
    region: state.deskRegion,
    agent: state.deskAgent,
    caseId: state.deskCase,
    mode: state.deskMode,
    loadError: state.loadError || state.portfolioError,
    summary: state.portfolioSummary,
    activity: state.portfolioActivity,
    playFalcon,
  });
  clearTimeout(deskLeaseTimer);
  if (state.deskMode === "recorded") {
    const deadlines = cases
      .filter((item) => item.execution?.case_processing && item.execution.lease_until)
      .map((item) => new Date(item.execution.lease_until).getTime() - Date.now())
      .filter((delay) => delay > 0);
    if (deadlines.length) deskLeaseTimer = setTimeout(renderDesk, Math.min(...deadlines) + 20);
  }
}
async function refreshCases({ silent = false } = {}) {
  const previousLoadError = state.loadError;
  try {
    const cases = await api.listCases();
    const changed = JSON.stringify(cases) !== JSON.stringify(state.cases);
    const previousPortfolio = portfolioContentFingerprint([state.portfolioSummary, state.portfolioActivity]);
    const previousPortfolioError = state.portfolioError;
    state.cases = cases;
    const [summaryResult, activityResult] = await Promise.allSettled([
      api.portfolio({ data_class: "recorded", limit: 100 }),
      api.portfolioActivity({ data_class: "recorded", limit: 8 }),
    ]);
    if (summaryResult.status === "fulfilled") {
      state.portfolioSummary = summaryResult.value;
      state.lastPortfolioSuccess = state.portfolioSummary.as_of;
      state.portfolioError = null;
    } else {
      state.portfolioError = summaryResult.reason.message;
    }
    if (activityResult.status === "fulfilled") state.portfolioActivity = activityResult.value;
    else if (!state.portfolioError) state.portfolioError = activityResult.reason.message;
    const portfolioChanged = previousPortfolio !== portfolioContentFingerprint([state.portfolioSummary, state.portfolioActivity]);
    const errorChanged = previousPortfolioError !== state.portfolioError || previousLoadError !== null;
    state.loadError = null;
    if (changed || !state.hydrated) renderNavigation();
    if (state.page === "desk" && (changed || portfolioChanged || errorChanged || !state.hydrated)) renderDesk();
    return true;
  } catch (error) {
    state.loadError = error.message;
    if (state.page === "desk" && previousLoadError !== state.loadError) renderDesk();
    if (!silent) throw error;
    return false;
  }
}
function renderHeader() {
  const data = state.current;
  const work = workState(data);
  const decision = decisionState(data);
  $("case-title").textContent = currentTitle(data);
  $("case-reference").textContent = data.id.slice(-8).toUpperCase();
  $("data-label").textContent = data.data_label === "development_fixture" ? "DEVELOPMENT REPLAY · ILLUSTRATIVE DATA" : `${data.category} · ${data.jurisdiction}`;
  $("case-work-status").textContent = work.label;
  $("case-work-status").className = `state-badge ${work.tone}`;
  $("case-decision-status").textContent = decision.label;
  $("case-decision-status").className = `state-badge ${decision.tone}`;
  const requirements = importantRequirements(data, 3);
  const mandatoryCount = data.requirements.requirements.filter(
    (item) => item.mandatory,
  ).length;
  $("case-facts").innerHTML = `<div><span>Current request</span><strong>${requirements.length ? requirements.map((item) => escape(requirementText(item, { includeLabel: false }))).join(" · ") : "Not recorded"}</strong><small>${escape(label(data.category))} · ${escape(data.jurisdiction)}</small></div><div><span>Requirement set</span><strong>Version ${data.active_requirement_version}</strong><small>${mandatoryCount} mandatory ${mandatoryCount === 1 ? "condition" : "conditions"}</small></div><div><span>Supplier position</span><strong>${data.suppliers.length} ${data.suppliers.length === 1 ? "candidate" : "candidates"}</strong><small>${escape(decision.label)}</small></div><div><span>Commercial authority</span><strong>Buyer decides</strong><small>No purchase authority delegated</small></div>`;
}
function renderCase() {
  renderHeader();
  $("case-journey").innerHTML = renderCaseJourney(state.current, state.motion);
  $("case-tabs").querySelectorAll("[data-tab]").forEach((button) => {
    const selected = button.dataset.tab === state.tab;
    button.setAttribute("aria-selected", String(selected));
    button.tabIndex = selected ? 0 : -1;
  });
  $("tab-content").setAttribute("aria-labelledby", `tab-${state.tab}`);
  $("tab-content").innerHTML = renderTab(state.current, state.tab, state.supplier, { workflowExpanded: state.workflowExpanded, motion: state.motion, person: state.person, health: state.health });
  state.dirty = false;
  $("refresh-notice").hidden = true;
}
function showPage(page) {
  state.page = page;
  $("desk-workspace").hidden = page !== "desk";
  $("case-workspace").hidden = page !== "case";
  $("secondary-workspace").hidden = !["settings", ...PORTFOLIO_PAGES].includes(page);
  renderNavigation();
  const destination = page === "case" ? "desk" : page;
  if (state.preferences?.values && ["desk", "cases", "suppliers", "quotations", "knowledge", "settings"].includes(destination) && state.preferences.values.last_workspace !== destination) {
    state.preferences.values.last_workspace = destination;
    api.updatePreferences({ last_workspace: destination }).then((saved) => { state.preferences = saved; }).catch(() => {});
  }
}
function updateUrl(mode = "replace") {
  const params = new URLSearchParams();
  if (state.page === "case" && state.current) {
    params.set("case", state.current.id); params.set("view", state.tab);
    if (state.tab === "suppliers" && state.supplier) params.set("supplier", state.supplier);
  } else {
    params.set("view", state.page);
    if (state.page === "settings") {
      params.set("workspace", state.settingsTab);
      if (state.systemCaseId) params.set("case_id", state.systemCaseId);
    }
    if (PORTFOLIO_PAGES.has(state.page)) {
      if (state.portfolioQuery) params.set("q", state.portfolioQuery);
      if (state.portfolioDataClass !== "recorded") params.set("data_class", state.portfolioDataClass);
      if (state.portfolioRegion) params.set("region", state.portfolioRegion);
      if (state.portfolioStage) params.set("stage", state.portfolioStage);
      if (state.portfolioState) params.set("state", state.portfolioState);
    }
    if (state.page === "desk") {
      if (state.deskMode !== "recorded") params.set("mode", state.deskMode);
      if (state.deskRegion !== "all") params.set("region", state.deskRegion);
      if (state.deskAgent !== "all") params.set("agent", state.deskAgent);
      if (state.deskCase !== "all") params.set("selected_case", state.deskCase);
      if (state.filter !== "All") params.set("state", state.filter);
    }
  }
  history[`${mode}State`]({}, "", `?${params}`);
}
function openDesk(navigate = true) {
  if (navigate && !canNavigate()) return;
  state.current = null; state.supplier = null; state.workflowExpanded = false;
  showPage("desk"); renderDesk({ playFalcon: true }); updateUrl(navigate ? "push" : "replace");
  window.scrollTo(0, 0);
  $("workspace").focus({ preventScroll: true });
}
function applyDeskParams(params) {
  state.deskMode = params.get("mode") === "scenario" ? "scenario" : "recorded";
  state.deskRegion = params.get("region") || "all";
  state.deskAgent = params.get("agent") || "all";
  state.deskCase = params.get("selected_case") || "all";
  state.filter = validDeskFilter(params.get("state"));
}
function validDeskFilter(value) {
  return ["All", "Needs you", "In progress", "Ready", "Waiting"].includes(value) ? value : "All";
}
function renderPortfolioPage() {
  const active = document.activeElement;
  const restoreSearch = active?.id === "portfolio-search-input";
  const selection = restoreSearch ? [active.selectionStart, active.selectionEnd] : null;
  const scrollY = window.scrollY;
  $("secondary-workspace").innerHTML = renderPortfolioWorkspace(
    state.page,
    { summary: state.portfolioSummary, data: state.portfolioData, search: state.portfolioSearch },
    {
      query: state.portfolioQuery, error: state.portfolioError,
      dataClass: state.portfolioDataClass, region: state.portfolioRegion,
      stage: state.portfolioStage, state: state.portfolioState,
      pageNotice: state.portfolioPageNotice,
    },
  );
  if (restoreSearch) {
    const input = $("portfolio-search-input");
    input?.focus({ preventScroll: true });
    if (input && selection.every((value) => value != null)) input.setSelectionRange(...selection);
  }
  window.scrollTo(0, scrollY);
}
async function refreshPortfolio({ query = state.portfolioQuery, preserve = true, append = false } = {}) {
  const page = state.page;
  if (!PORTFOLIO_PAGES.has(page)) return;
  const cursor = append ? state.portfolioData?.next_cursor : null;
  if (append && !cursor) return;
  const epoch = state.openEpoch;
  const sequence = ++portfolioLoadSequence;
  const previousContent = portfolioContentFingerprint([
    state.portfolioSummary, state.portfolioData, state.portfolioSearch,
  ]);
  const previousError = state.portfolioError;
  const params = {
    data_class: state.portfolioDataClass, region: state.portfolioRegion,
    stage: state.portfolioStage, state: state.portfolioState, limit: 50,
  };
  portfolioRequests += 1;
  try {
    const pageParams = append ? { ...params, cursor } : params;
    const summaryPromise = append ? Promise.resolve(state.portfolioSummary) : api.portfolio(params);
    const dataPromise = page === "cases" ? api.portfolio(pageParams)
      : page === "suppliers" ? api.portfolioSuppliers(pageParams)
        : page === "quotations" ? api.portfolioQuotations(pageParams)
          : api.portfolioKnowledge(pageParams);
    const searchPromise = !append && query.trim().length >= 2
      ? api.search(query.trim(), { ...params, limit: 20 })
      : Promise.resolve(append ? state.portfolioSearch : null);
    const [summary, data, search] = await Promise.all([summaryPromise, dataPromise, searchPromise]);
    if (epoch !== state.openEpoch || state.page !== page || sequence !== portfolioLoadSequence) return;
    state.portfolioSummary = summary;
    if (append) {
      const merged = new Map();
      for (const item of [...(state.portfolioData?.items || []), ...data.items]) merged.set(item.id, item);
      const duplicateCount = (state.portfolioData?.items.length || 0) + data.items.length - merged.size;
      state.portfolioData = { ...data, items: [...merged.values()] };
      state.portfolioPageNotice = duplicateCount
        ? `${duplicateCount} changed record ${duplicateCount === 1 ? "was" : "were"} refreshed while paging.`
        : null;
    } else {
      state.portfolioData = data;
      state.portfolioPageNotice = null;
    }
    state.portfolioSearch = search;
    state.portfolioError = null;
    state.lastPortfolioSuccess = summary.as_of;
    state.pollFailures = 0;
    state.nextPollAt = 0;
    const contentChanged = previousContent !== portfolioContentFingerprint([
      state.portfolioSummary, state.portfolioData, state.portfolioSearch,
    ]);
    if (!preserve || contentChanged || previousError !== state.portfolioError) renderPortfolioPage();
  } catch (error) {
    if (epoch !== state.openEpoch || state.page !== page || sequence !== portfolioLoadSequence) return;
    state.portfolioError = error.message;
    if (!preserve || !state.portfolioData) state.portfolioData = null;
    if (!preserve || previousError !== state.portfolioError) renderPortfolioPage();
    throw error;
  } finally {
    portfolioRequests -= 1;
  }
}
async function openPortfolio(page, navigate = true, options = {}) {
  if (!PORTFOLIO_PAGES.has(page)) return;
  if (navigate && !canNavigate()) return;
  ++state.openEpoch;
  state.current = null;
  state.supplier = null;
  if (Object.hasOwn(options, "query")) state.portfolioQuery = options.query || "";
  if (Object.hasOwn(options, "dataClass")) state.portfolioDataClass = options.dataClass === "fixture" ? "fixture" : "recorded";
  if (Object.hasOwn(options, "region")) state.portfolioRegion = options.region || "";
  if (Object.hasOwn(options, "stage")) state.portfolioStage = options.stage || "";
  if (Object.hasOwn(options, "state")) state.portfolioState = options.state || "";
  state.portfolioData = null;
  state.portfolioSearch = null;
  state.portfolioPageNotice = null;
  showPage(page);
  updateUrl(navigate ? "push" : "replace");
  $("secondary-workspace").innerHTML = '<div class="desk-loading" role="status">Loading recorded sourcing state…</div>';
  try { await refreshPortfolio({ preserve: false }); }
  catch { /* The portfolio renderer shows the bounded failure state. */ }
  window.scrollTo(0, 0);
  $("workspace").focus({ preventScroll: true });
}
async function openSettings(tab = "personal", navigate = true, caseId = null) {
  if (navigate && !canNavigate()) return;
  const epoch = ++state.openEpoch;
  state.current = null; state.supplier = null;
  state.settingsTab = ["personal", "administration", "academic"].includes(tab) ? tab : "personal";
  state.systemCaseId = state.settingsTab === "administration" ? caseId : null;
  showPage("settings"); updateUrl(navigate ? "push" : "replace");
  $("secondary-workspace").innerHTML = settingsMarkup();
  try {
    if (state.settingsTab === "administration") {
      state.administrationError = null;
      try {
        state.administration = await api.administration();
        if ((state.session?.principal?.roles || []).some((role) => ["buyer", "operator", "release_owner"].includes(role))) {
          try { state.administration.system_record = await api.systemRecord(caseId); }
          catch { state.administration.system_record = null; }
        }
      } catch (error) {
        state.administration = null; state.administrationError = error.message;
      }
    } else if (state.settingsTab === "academic") {
      state.academicError = null;
      try {
        const [evidence, registry] = await Promise.all([
          api.researchEvidence(), api.academicRegistry(),
        ]);
        state.academicSettings = { ...evidence, registry };
      }
      catch (error) { state.academicSettings = null; state.academicError = error.message; }
    }
    if (epoch !== state.openEpoch || state.page !== "settings") return;
    $("secondary-workspace").innerHTML = settingsMarkup();
  } catch (error) {
    if (epoch !== state.openEpoch || state.page !== "settings") return;
    $("secondary-workspace").innerHTML = `<div class="record-panel"><h1>Settings unavailable</h1><p>${escape(error.message)}</p><button type="button" data-action="refresh-settings">Retry →</button></div>`;
  }
  window.scrollTo(0, 0);
  $("workspace").focus({ preventScroll: true });
}
async function openCase(id, requested = "desk", navigate = true, supplierId = null) {
  if (navigate && !canNavigate()) return;
  const epoch = ++state.openEpoch;
  const [data, knowledge] = await Promise.all([api.getCase(id), api.getKnowledge(id)]);
  if (epoch !== state.openEpoch) return;
  const sameCase = state.current?.id === id;
  state.current = { ...data, reusable_knowledge: knowledge.candidates };
  state.tab = aliases[requested] || requested;
  if (!TABS.includes(state.tab)) state.tab = "desk";
  state.supplier = supplierId || (sameCase ? state.supplier : null);
  state.workflowExpanded = sameCase ? state.workflowExpanded : false;
  showPage("case"); renderCase(); updateUrl(navigate ? "push" : "replace");
  window.scrollTo(0, 0);
  await refreshCases({ silent: true });
  const target = { requirements: "requirements-editor", authority: "case-authority", activity: "case-activity", knowledge: "reusable-knowledge" }[requested];
  if (target && $(target)) { if ($(target).tagName === "DETAILS") $(target).open = true; $(target).scrollIntoView({ block: "start" }); }
}
function captureView() {
  const active = document.activeElement;
  return {
    scrollY: window.scrollY,
    details: [...$("tab-content").querySelectorAll("details")].map((item, index) => ({ id: item.id, index, open: item.open })),
    focus: active?.id ? { kind: "id", value: active.id } : active?.name ? { kind: "name", value: active.name } : active?.dataset?.action ? { kind: "action", value: active.dataset.action } : null,
  };
}
function restoreView(view) {
  if (!view) return;
  const details = [...$("tab-content").querySelectorAll("details")];
  for (const item of view.details) {
    const node = item.id ? $(item.id) : details[item.index];
    if (node) node.open = item.open;
  }
  window.scrollTo(0, view.scrollY);
  if (view.focus) {
    const selector = view.focus.kind === "id" ? `#${CSS.escape(view.focus.value)}` : view.focus.kind === "name" ? `[name="${CSS.escape(view.focus.value)}"]` : `[data-action="${CSS.escape(view.focus.value)}"]`;
    $("tab-content").querySelector(selector)?.focus({ preventScroll: true });
  }
}
async function refreshCurrent({ preserve = true } = {}) {
  if (!state.current) return;
  const view = preserve ? captureView() : null;
  const [data, knowledge] = await Promise.all([api.getCase(state.current.id), api.getKnowledge(state.current.id)]);
  state.current = { ...data, reusable_knowledge: knowledge.candidates };
  renderCase(); restoreView(view); updateUrl("replace"); await refreshCases({ silent: true });
}
async function mutation(button, container, operation) {
  if (state.busy) return;
  state.busy = true;
  const old = button?.textContent;
  if (button) { button.disabled = true; button.textContent = "Working…"; }
  container?.querySelectorAll(".form-error,.generation-error").forEach((node) => (node.hidden = true));
  try { await operation(); } catch (error) { showError(error, container); }
  finally { state.busy = false; if (button?.isConnected) { button.disabled = false; button.textContent = old; } }
}
async function createCase(payload, file) {
  const created = await api.createCase(payload);
  await openCase(created.id, "requirements", false);
  if (file?.size) {
    try { await api.uploadDocument(created.id, file); await refreshCurrent(); $("requirements-editor").open = true; }
    catch (error) { showError(new Error(`The case is saved. Document upload failed: ${error.message} Retry from Evidence.`)); }
  }
  toast("Brief created. Review the structured requirements and unresolved questions.");
}
async function loadDemo(button) {
  await mutation(button, null, async () => {
    const data = await api.createDemo();
    await openCase(data.id, "desk", false);
    toast("Labelled development replay loaded. These are illustrative supplier records.");
  });
}
async function generate(button) {
  const field = button.closest("[data-generation]");
  await mutation(button, field, async () => {
    const edited = field.querySelector("[data-draft]");
    if (edited) await api.updateDraft(state.current.id, edited.dataset.draft, { action: "save", body: edited.querySelector("textarea").value });
    const status = $("tab-content").querySelector("#assistant-status");
    if (status) status.textContent = `Generating ${field.querySelector("h3").textContent.toLowerCase()} from the current case context…`;
    const key = field.dataset.requestKey || crypto.randomUUID();
    field.dataset.requestKey = key;
    const result = await api.generate(state.current.id, { surface: field.dataset.surface, supplier_id: field.dataset.supplierId || null, input_text: field.querySelector(".accepted-text").value, request_key: key });
    delete field.dataset.requestKey;
    await refreshCurrent();
    const updated = document.querySelector(`[data-generation="${field.dataset.generation}"]`);
    if (updated?.closest("details")) updated.closest("details").open = true;
    updated?.querySelector("[data-draft-body]")?.focus();
    toast(result.status === "failed" ? "Generation did not complete. Saved text and edited drafts are retained." : "Draft ready for review. Commercial fields are unchanged.");
  });
}
function openSource(html, trigger) {
  sourceReturnFocus = trigger;
  $("evidence-detail").innerHTML = html;
  $("evidence-drawer").showModal();
  $("close-drawer").focus();
}
async function contentClick(event) {
  const button = event.target.closest("button");
  if (!button || !state.current) return;
  if (button.dataset.evidence) {
    const item = state.current.evidence.find((evidence) => evidence.id === button.dataset.evidence);
    if (item) openSource(renderEvidenceSource(item, state.current), button);
    return;
  }
  if (button.dataset.document) {
    try { openSource(renderDocumentSource(await api.document(state.current.id, button.dataset.document)), button); }
    catch (error) { showError(error); }
    return;
  }
  const supplierId = button.dataset.openSupplier || button.dataset.selectSupplier;
  if (supplierId) {
    if (!canNavigate()) return;
    state.supplier = supplierId; state.tab = "suppliers"; renderCase(); updateUrl("replace"); return;
  }
  if (button.dataset.view) {
    await openCase(state.current.id, button.dataset.view, true, button.dataset.supplier || null); return;
  }
  const action = button.dataset.action;
  if (action === "toggle-workflow") {
    const y = window.scrollY; state.workflowExpanded = !state.workflowExpanded; renderCase(); window.scrollTo(0, y); return;
  }
  if (action === "replay-journey") { replayJourney(button); return; }
  if (action === "open-workflow") {
    if (!canNavigate()) return;
    state.workflowExpanded = true;
    renderCase();
    $("case-workflow").scrollIntoView({ block: "start" });
    return;
  }
  if (action === "open-acc") { $("acc-interventions").open = true; $("acc-interventions").scrollIntoView({ block: "start" }); return; }
  if (action === "open-authority") { $("case-authority").scrollIntoView({ block: "start" }); return; }
  if (action === "open-system-record") { await openSettings("administration", true, state.current.id); return; }
  if (action === "open-activity") { $("case-activity").open = true; $("case-activity").scrollIntoView({ block: "start" }); return; }
  if (action === "generate") return generate(button);
  if (["apply-draft", "save-draft", "discard-draft"].includes(action)) {
    const panel = button.closest("[data-draft]"); const field = button.closest("[data-generation]");
    await mutation(button, panel, async () => {
      await api.updateDraft(state.current.id, panel.dataset.draft, { action: action.split("-")[0], body: panel.querySelector("textarea").value });
      await refreshCurrent();
      const updated = document.querySelector(`[data-generation="${field.dataset.generation}"]`);
      if (updated?.closest("details")) updated.closest("details").open = true;
      toast(action === "apply-draft" ? "Wording applied. No requirement was changed and no message was sent." : "Draft saved state updated.");
    }); return;
  }
  if (action === "add-requirement") { $("requirement-rows").insertAdjacentHTML("beforeend", requirementRow()); state.dirty = true; return; }
  if (action === "remove-requirement") { button.closest(".requirement-row").remove(); state.dirty = true; return; }
  if (action === "continue") { await mutation(button, null, async () => { await api.continue(state.current.id); await refreshCurrent(); toast("The case run is recorded. Routine work continues within the mandate."); }); return; }
  if (action === "compare") { await mutation(button, null, async () => { await api.compare(state.current.id); await openCase(state.current.id, "decision", false); toast("Comparison refreshed against current sources and requirements."); }); return; }
  if (action === "controller") await mutation(button, null, async () => { const result = await api.controller(state.current.id); await refreshCurrent(); $("case-activity").open = true; toast(`${label(result.decision.response)} — ${result.decision.reason}`); });
}
function replayJourney(button) {
  if (motionIsReduced()) {
    toast("Recorded motion is reduced. Use the journey rail to inspect each saved stage.");
    return;
  }
  const execution = button.closest(".execution");
  if (!execution) return;
  clearTimeout(journeyReplayTimer);
  execution.classList.remove("journey-replay");
  void execution.offsetWidth;
  execution.classList.add("journey-replay");
  const previous = button.textContent;
  button.disabled = true;
  button.textContent = "Replaying recorded stages…";
  journeyReplayTimer = setTimeout(() => {
    execution.classList.remove("journey-replay");
    if (button.isConnected) {
      button.disabled = false;
      button.textContent = previous;
    }
  }, 4200);
}
async function contentSubmit(event) {
  event.preventDefault();
  const form = event.target; const data = new FormData(form); const id = state.current.id;
  await mutation(event.submitter, form, async () => {
    if (form.id === "requirements-form") {
      const requirements = [...form.querySelectorAll(".requirement-row")].map((row) => {
        const get = (key) => row.querySelector(`[data-field="${key}"]`);
        return { key: get("key").value.trim(), label: get("label").value.trim(), value: scalar(get("value").value), operator: get("operator").value, unit: get("unit").value || null, mandatory: get("mandatory").checked };
      });
      if (new Set(requirements.map((item) => item.key)).size !== requirements.length) throw new Error("Each requirement needs a distinct field key.");
      await api.reviseRequirements(id, { requirements, unresolved_questions: data.get("unresolved_questions").split("\n").map((value) => value.trim()).filter(Boolean), correction_note: data.get("correction_note"), expected_version: state.current.active_requirement_version });
    } else if (form.id === "authority-form") {
      await api.reviseAuthority(id, authorityPayload(form, state.current));
    } else if (form.dataset.question) await api.resolveQuestion(id, form.dataset.question, data.get("answer"));
    else if (form.id === "supplier-form") { const supplier = await api.addSupplier(id, { name: data.get("name"), website: data.get("website") || null }); state.supplier = supplier.id; }
    else if (form.id === "document-form") await api.uploadDocument(id, data.get("file"));
    else if (form.id === "evidence-form") {
      const old = state.current.evidence.find((item) => item.id === data.get("supersedes_id"));
      await api.addEvidence(id, { supplier_id: data.get("supplier_id") || null, document_id: data.get("document_id") || null, claim_key: data.get("claim_key"), claim_type: "sourcing_claim", value: scalar(data.get("value")), evidence_status: data.get("evidence_status"), source_label: data.get("source_label"), passage: data.get("passage"), scope: data.get("scope"), valid_until: data.get("valid_until") ? `${data.get("valid_until")}T23:59:59+00:00` : null, supersedes_id: old?.id || null, version: old ? old.version + 1 : 1 });
    } else if (form.id === "reply-form") {
      const payload = { supplier_id: form.dataset.supplier, subject: data.get("subject"), body: data.get("body") };
      if (data.get("include_quote")) payload.quotation = quotationTerms(data);
      const key = form.dataset.eventKey || `reply-${crypto.randomUUID()}`; form.dataset.eventKey = key;
      await api.recordReply(id, { event_id: key, event_type: "supplier_reply", payload });
    } else if (form.id === "message-form") {
      const supplier = state.current.suppliers.find((item) => item.id === form.dataset.supplier);
      const result = await api.sendMessage(id, { supplier_id: supplier.id, subject: data.get("subject"), body: data.get("body"), action_type: data.get("action_type"), context_fingerprint: supplier.context_fingerprint });
      if (result.delivery.status !== "sent") throw new Error(`Message ${result.delivery.status}: ${result.delivery.last_error || "Check case activity before retrying."}`);
    } else if (form.classList.contains("message-review-form")) {
      await api.reviewMessage(id, form.dataset.message, {
        note: data.get("note").trim(),
        quotation: data.get("include_quote")
          ? { ...quotationTerms(data), supplier_id: form.dataset.supplier }
          : null,
      });
    }
    state.dirty = false; await refreshCurrent(); toast("Saved to the sourcing case. Versions and history are retained.");
  });
}

function quotationTerms(data) {
  return { currency: data.get("currency").toUpperCase(), unit_price: data.get("unit_price") || null, delivery_charge: data.get("delivery_charge") || null, quantity: scalar(data.get("quantity")), lead_time_days: scalar(data.get("lead_time_days")), minimum_order_quantity: scalar(data.get("minimum_order_quantity")), valid_until: data.get("valid_until") ? `${data.get("valid_until")}T23:59:59+00:00` : null };
}
function bindEvents() {
  bindRequestForm({
    dialog: $("request-dialog"),
    form: $("request-form"),
    onInterpret: api.interpretIntake,
    onAuthorityTemplate: api.authorityTemplate,
    onCreate: createCase,
  });
  $("sourcing-desk").addEventListener("click", () => openDesk());
  for (const page of PORTFOLIO_PAGES) {
    $(`${page}-nav`).addEventListener("click", () => openPortfolio(page));
  }
  $("settings-nav").addEventListener("click", () => openSettings("personal"));
  $("back-to-desk").addEventListener("click", () => openDesk());
  $("new-request").addEventListener("click", () => { if (!state.busy) $("request-dialog").showModal(); });
  $("load-demo").addEventListener("click", (event) => loadDemo(event.currentTarget));
  $("secondary-workspace").addEventListener("click", async (event) => {
    const button = event.target.closest("button");
    if (!button) return;
    if (button.dataset.settingsTab) { await openSettings(button.dataset.settingsTab); return; }
    if (button.dataset.action === "portfolio-retry") { refreshPortfolio({ preserve: false }).catch(() => {}); return; }
    if (button.dataset.action === "portfolio-more") { refreshPortfolio({ append: true }).catch(() => {}); return; }
    if (button.dataset.case) { openCase(button.dataset.case, button.dataset.view || "desk", true, button.dataset.supplier || null).catch(showError); return; }
    if (button.dataset.systemCase) { await openSettings("administration", true, button.dataset.systemCase); return; }
    if (button.dataset.page) {
      const workspace = button.dataset.page === "research" ? "academic" : button.dataset.page === "system" ? "administration" : "personal";
      await openSettings(workspace, true, button.dataset.systemCase || null); return;
    }
    if (button.dataset.action === "refresh-settings") { await openSettings(state.settingsTab, false, state.systemCaseId); return; }
    if (button.dataset.action === "load-demo") { loadDemo(button); return; }
    try {
      if (button.dataset.settingKey) {
        await savePersonalSetting(button.dataset.settingKey, button.dataset.settingValue); return;
      }
      if (button.dataset.action === "reset-preferences") {
        state.preferences = await api.resetPreferences(); applyPersonalSettings();
        $("secondary-workspace").innerHTML = settingsMarkup(); toast("Your workspace preferences were reset. Cases and evidence were retained."); return;
      }
      if (button.dataset.rolePrincipal) {
        state.administration = await api.setMembershipRole(button.dataset.rolePrincipal, {
          role: button.dataset.role, enabled: button.getAttribute("aria-pressed") !== "true",
        });
        $("secondary-workspace").innerHTML = settingsMarkup(); return;
      }
      if (button.dataset.configValidate) {
        await api.validateConfiguration(button.dataset.configValidate);
        await openSettings("administration", false, state.systemCaseId); return;
      }
      if (button.dataset.configActivate) {
        await api.activateConfiguration(button.dataset.configActivate);
        await openSettings("administration", false, state.systemCaseId); return;
      }
      if (button.dataset.datasetDecision) {
        await api.decideAcademicDataset(button.dataset.datasetDecision, {
          decision: button.dataset.decision,
          permission_basis: button.dataset.decision === "permitted"
            ? "Data Owner approved the recorded intended use only"
            : "Data Owner restricted this snapshot pending a revised permission basis",
        });
        await openSettings("academic", false); return;
      }
      if (button.dataset.academicRun) {
        const actions = {
          freeze: api.freezeAcademicRun,
          queue: api.queueAcademicRun,
          "attach-result": api.attachAcademicResult,
        };
        await actions[button.dataset.runAction](button.dataset.academicRun);
        await openSettings("academic", false); return;
      }
      if (button.dataset.action === "run-recovery") {
        const result = await api.runRecovery();
        toast(`Recovery checked ${result.resumable_cases?.length || 0} resumable cases.`);
        await openSettings("administration", false, state.systemCaseId); return;
      }
    } catch (error) { showError(error, $("secondary-workspace")); }
  });
  $("secondary-workspace").addEventListener("submit", (event) => {
    if (event.target.matches("[data-configuration-form]")) {
      event.preventDefault();
      const form = new FormData(event.target);
      const active = state.administration?.configurations.find((item) => item.status === "active");
      const base = active?.config || {};
      api.createConfiguration({
        reason: form.get("reason"),
        config: {
          ...base,
          operating_scope: { category: form.get("category"), jurisdiction: form.get("jurisdiction"), primary_language: "en" },
          session_minutes: Number(form.get("session_minutes")),
          retention: { case_days: Number(form.get("case_days")), access_audit_days: Number(form.get("access_audit_days")), research_days: Number(form.get("research_days")) },
        },
      }).then(() => openSettings("administration", false, state.systemCaseId)).catch((error) => showError(error, event.target));
      return;
    }
    if (event.target.matches("[data-membership-case-form]")) {
      event.preventDefault();
      const form = new FormData(event.target);
      if (!form.get("case_id")) return;
      api.setCaseAccess(event.target.dataset.principal, {
        case_id: form.get("case_id"), access_level: form.get("access_level") || null,
      }).then((snapshot) => { state.administration = snapshot; $("secondary-workspace").innerHTML = settingsMarkup(); }).catch((error) => showError(error, event.target));
      return;
    }
    if (event.target.matches("[data-academic-dataset-form]")) {
      event.preventDefault();
      const form = new FormData(event.target);
      api.requestAcademicDataset({
        track: form.get("track"), name: form.get("name"),
        source_key: form.get("source_key"), permission_basis: form.get("permission_basis"),
        intended_use: form.get("intended_use"),
      }).then(() => openSettings("academic", false)).catch((error) => showError(error, event.target));
      return;
    }
    if (event.target.matches("[data-academic-reviewer-form]")) {
      event.preventDefault();
      const form = new FormData(event.target);
      api.assignAcademicReviewer({
        track: form.get("track"), principal_id: form.get("principal_id"),
        review_role: form.get("review_role"),
      }).then(() => openSettings("academic", false)).catch((error) => showError(error, event.target));
      return;
    }
    if (event.target.matches("[data-academic-run-form]")) {
      event.preventDefault();
      const form = new FormData(event.target);
      const tracks = {
        nlp_development_fixture: "applied_nlp",
        production_local_replay: "ai_in_production",
        acc_protocol_check: "acc",
      };
      const reviewer = form.get("reviewer_assignment_id");
      api.createAcademicRun({
        track: tracks[form.get("job_key")], job_key: form.get("job_key"),
        dataset_snapshot_id: form.get("dataset_snapshot_id") || null,
        reviewer_assignment_ids: reviewer ? [reviewer] : [],
        objective: form.get("objective"), limitations: form.get("limitations"),
        random_seed: Number(form.get("random_seed")),
      }).then(() => openSettings("academic", false)).catch((error) => showError(error, event.target));
      return;
    }
    if (!event.target.matches(".portfolio-search")) return;
    event.preventDefault();
    clearTimeout(portfolioSearchTimer);
    state.portfolioQuery = new FormData(event.target).get("q").trim();
    updateUrl("replace");
    refreshPortfolio().catch(() => {});
  });
  $("secondary-workspace").addEventListener("input", (event) => {
    if (event.target.id !== "portfolio-search-input") return;
    clearTimeout(portfolioSearchTimer);
    state.portfolioQuery = event.target.value;
    updateUrl("replace");
    portfolioSearchTimer = setTimeout(() => refreshPortfolio().catch(() => {}), 320);
  });
  $("secondary-workspace").addEventListener("change", (event) => {
    if (!event.target.closest(".portfolio-filters")) return;
    const form = event.target.form;
    state.portfolioDataClass = form.elements.data_class.value;
    state.portfolioRegion = form.elements.region.value;
    state.portfolioStage = form.elements.stage.value;
    state.portfolioState = form.elements.state.value;
    state.portfolioData = null;
    state.portfolioSearch = null;
    state.portfolioPageNotice = null;
    updateUrl("replace");
    refreshPortfolio({ preserve: false }).catch(() => {});
  });
  $("desk-workspace").addEventListener("click", (event) => {
    const control = event.target.closest("button,[data-desk-region]"); if (!control) return;
    if (control.dataset.case) openCase(control.dataset.case, control.dataset.view || "desk").catch(showError);
    else if (control.dataset.deskMode) {
      state.deskMode = control.dataset.deskMode;
      state.filter = "All"; state.deskRegion = "all"; state.deskAgent = "all"; state.deskCase = "all";
      renderDesk(); updateUrl("replace");
    }
    else if (control.dataset.deskCase) { state.deskCase = control.dataset.deskCase; state.deskRegion = "all"; state.deskAgent = "all"; renderDesk(); updateUrl("replace"); }
    else if (control.dataset.deskRegion) { state.deskRegion = control.dataset.deskRegion; state.deskAgent = "all"; state.deskCase = "all"; renderDesk(); updateUrl("replace"); }
    else if (control.dataset.deskAgent) { state.deskAgent = control.dataset.deskAgent; state.deskRegion = "all"; state.deskCase = "all"; renderDesk(); updateUrl("replace"); }
    else if (control.dataset.filter) { state.filter = control.dataset.filter; renderDesk(); updateUrl("replace"); }
    else if (control.dataset.action === "new-request") $("request-dialog").showModal();
    else if (control.dataset.action === "load-demo") loadDemo(control);
    else if (control.dataset.action === "retry-cases") refreshCases().catch(showError);
  });
  $("desk-workspace").addEventListener("keydown", (event) => {
    const region = event.target.closest('[role="button"][data-desk-region]');
    if (!region || !["Enter", " "].includes(event.key)) return;
    event.preventDefault(); region.dispatchEvent(new MouseEvent("click", { bubbles: true }));
  });
  $("mobile-case-select").addEventListener("change", (event) => event.target.value ? openCase(event.target.value, "desk").catch(showError) : openDesk());
  $("case-list").addEventListener("click", (event) => { const button = event.target.closest("[data-case]"); if (button) openCase(button.dataset.case, "desk").catch(showError); });
  $("case-tabs").addEventListener("click", (event) => { const button = event.target.closest("[data-tab]"); if (button && state.current) openCase(state.current.id, button.dataset.tab).catch(showError); });
  $("case-tabs").addEventListener("keydown", (event) => {
    if (!["ArrowLeft", "ArrowRight"].includes(event.key)) return;
    event.preventDefault(); const tabs = [...$("case-tabs").querySelectorAll("button")]; const index = tabs.indexOf(document.activeElement);
    const next = tabs[(index + (event.key === "ArrowRight" ? 1 : -1) + tabs.length) % tabs.length]; next.focus(); next.click();
  });
  $("case-journey").addEventListener("click", (event) => {
    const button = event.target.closest("[data-view]");
    if (button && state.current) openCase(state.current.id, button.dataset.view).catch(showError);
  });
  $("tab-content").addEventListener("click", (event) => {
    const person = event.target.closest("[data-person]");
    if (person) { state.person = person.dataset.person; savePreference("saqr.assistantAppearance", state.person); const view = captureView(); renderCase(); restoreView(view); return; }
    contentClick(event).catch(showError);
  });
  $("tab-content").addEventListener("submit", (event) => contentSubmit(event).catch(showError));
  $("tab-content").addEventListener("input", (event) => { if (!event.target.readOnly) state.dirty = true; });
  $("tab-content").addEventListener("change", (event) => { if (event.target.name === "include_quote") event.target.closest("form").querySelector(".quote-inputs").hidden = !event.target.checked; });
  $("tab-content").addEventListener("change", (event) => {
    if (event.target.name !== "recipient_mode") return;
    const textarea = event.target.closest("form").elements.allowed_recipients;
    textarea.disabled = event.target.value !== "named";
    if (textarea.disabled) textarea.value = "";
    state.dirty = true;
  });
  $("reduce-motion").addEventListener("click", () => { state.reducedMotion = !state.reducedMotion; savePreference("saqr.reducedMotion", String(state.reducedMotion)); applyMotionPreference(); });
  $("more-actions").addEventListener("click", () => { $("action-menu").hidden = !$("action-menu").hidden; $("more-actions").setAttribute("aria-expanded", String(!$("action-menu").hidden)); });
  $("stop-case").addEventListener("click", () => { $("action-menu").hidden = true; $("stop-dialog").showModal(); });
  $("stop-form").addEventListener("submit", (event) => {
    if (event.submitter.value === "cancel") return;
    event.preventDefault(); mutation(event.submitter, event.target, async () => { await api.stop(state.current.id, new FormData(event.target).get("reason")); $("stop-dialog").close(); event.target.reset(); await refreshCurrent(); toast("Case stopped. Pending supplier actions are cancelled."); });
  });
  $("close-drawer").addEventListener("click", () => $("evidence-drawer").close());
  $("evidence-drawer").addEventListener("close", () => { sourceReturnFocus?.focus({ preventScroll: true }); sourceReturnFocus = null; });
  $("dismiss-error").addEventListener("click", () => ($("global-error").hidden = true));
  $("session-status").addEventListener("click", async (event) => {
    if (!event.target.closest("[data-logout]")) return;
    try { await api.logout(); } finally { location.assign("/?view=desk"); }
  });
  $("refresh-state").addEventListener("click", () => { if (canNavigate()) refreshCurrent().catch(showError); });
  window.addEventListener("popstate", () => {
    if (!canNavigate()) { history.forward(); return; }
    const params = new URL(location.href).searchParams; const id = params.get("case");
    if (id) openCase(id, params.get("view") || "desk", false, params.get("supplier")).catch(showError);
    else if (PORTFOLIO_PAGES.has(params.get("view"))) openPortfolio(params.get("view"), false, {
      query: params.get("q") || "", dataClass: params.get("data_class"),
      region: params.get("region"), stage: params.get("stage"), state: params.get("state"),
    });
    else if (["system", "research", "settings"].includes(params.get("view"))) {
      const workspace = params.get("view") === "system" ? "administration" : params.get("view") === "research" ? "academic" : params.get("workspace") || "personal";
      openSettings(workspace, false, params.get("case_id"));
    }
    else { applyDeskParams(params); openDesk(false); }
  });
  window.addEventListener("beforeunload", (event) => { if (state.dirty) { event.preventDefault(); event.returnValue = ""; } });
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) { state.nextPollAt = 0; poll(); }
  });
  systemMotionPreference?.addEventListener?.("change", () => {
    applyMotionPreference();
    if (state.page === "settings") $("secondary-workspace").innerHTML = settingsMarkup();
  });
}
function observedMotion(previous, fresh) {
  if (!state.hydrated || motionIsReduced()) return {};
  const previousMessages = new Set((previous.messages || []).map((item) => item.id));
  const previousQuotes = new Set((previous.quotations || []).map((item) => item.id));
  return {
    stage:
      previous.run?.stage !== fresh.run?.stage
        ? fresh.run?.stage || null
        : null,
    inbound: (fresh.messages || []).some(
      (item) => item.direction === "inbound" && !previousMessages.has(item.id),
    ),
    quote: (fresh.quotations || []).some(
      (item) => !previousQuotes.has(item.id),
    ),
    comparison:
      previous.latest_decision_package?.id !==
      fresh.latest_decision_package?.id,
  };
}
async function poll() {
  if (state.busy || document.hidden || pollInFlight || portfolioRequests) return;
  if (Date.now() < state.nextPollAt) return;
  pollInFlight = true;
  try {
    if (PORTFOLIO_PAGES.has(state.page)) {
      await refreshPortfolio();
      return;
    }
    if (!state.current) {
      if (!await refreshCases({ silent: true })) throw new Error("Command refresh failed");
      state.pollFailures = 0;
      state.nextPollAt = 0;
      return;
    }
    const caseId = state.current.id;
    const epoch = state.openEpoch;
    const fresh = await api.getCase(caseId);
    if (state.current?.id !== caseId || state.openEpoch !== epoch) return;
    const changed = fresh.context_fingerprint !== state.current.context_fingerprint || JSON.stringify(fresh.run) !== JSON.stringify(state.current.run) || fresh.latest_decision_package?.id !== state.current.latest_decision_package?.id || JSON.stringify(fresh.drafts) !== JSON.stringify(state.current.drafts) || JSON.stringify(fresh.messages) !== JSON.stringify(state.current.messages) || JSON.stringify(fresh.quotations) !== JSON.stringify(state.current.quotations);
    if (!changed) return;
    if (state.dirty) { $("refresh-notice").hidden = false; return; }
    const view = captureView(); state.motion = observedMotion(state.current, fresh);
    state.current = { ...fresh, reusable_knowledge: state.current.reusable_knowledge };
    renderCase(); restoreView(view); await refreshCases({ silent: true }); setTimeout(() => (state.motion = {}), 1800);
    state.pollFailures = 0;
    state.nextPollAt = 0;
  } catch {
    state.pollFailures += 1;
    state.nextPollAt = Date.now() + [6000, 12000, 30000][Math.min(state.pollFailures - 1, 2)];
    $("runtime-status").textContent = "Server unavailable · saved data is retained";
  } finally {
    pollInFlight = false;
  }
}
async function boot() {
  state.session = await api.authStatus();
  if (!state.session.authenticated) {
    const login = state.session.login_url
      ? `<a class="button button-primary" href="${state.session.login_url}?return_to=${encodeURIComponent(location.pathname + location.search)}">Sign in</a>`
      : "";
    $("app").innerHTML = `<main class="auth-gate"><section><span class="eyebrow">SAQR ACCESS</span><h1>${state.session.ready ? "Sign in to continue." : "Identity configuration is required."}</h1><p>${escape(state.session.reason || "A verified session is required before sourcing records can be read.")}</p>${login}</section></main>`;
    $("app").setAttribute("aria-busy", "false");
    return;
  }
  bindEvents();
  await hydratePreferences();
  const principal = state.session.principal;
  $("session-status").innerHTML = `<strong>${escape(principal.display_name)}</strong><small>${principal.development ? "Development identity · loopback only" : escape(principal.roles.join(" · ") || "No workspace role")}</small>${principal.development ? "" : '<button class="text-button" type="button" data-logout>Sign out</button>'}`;
  try { state.health = await api.health(); } catch { state.health = {}; }
  $("runtime-status").textContent = state.health.model_configured ? `Model configured: ${state.health.model}` : "K2 · not connected";
  await refreshCases();
  const params = new URL(location.href).searchParams; const id = params.get("case");
  if (id && state.cases.some((item) => item.id === id)) await openCase(id, params.get("view") || params.get("tab") || "desk", false, params.get("supplier"));
  else if (PORTFOLIO_PAGES.has(params.get("view"))) await openPortfolio(params.get("view"), false, {
    query: params.get("q") || "", dataClass: params.get("data_class"),
    region: params.get("region"), stage: params.get("stage"), state: params.get("state"),
  });
  else if (["system", "research", "settings"].includes(params.get("view"))) {
    const workspace = params.get("view") === "system" ? "administration" : params.get("view") === "research" ? "academic" : params.get("workspace") || "personal";
    await openSettings(workspace, false, params.get("case_id"));
  } else if (!params.has("view") && state.preferences.values.start_destination === "last_workspace" && state.preferences.values.last_workspace !== "desk") {
    const destination = state.preferences.values.last_workspace;
    if (PORTFOLIO_PAGES.has(destination)) await openPortfolio(destination, false);
    else if (destination === "settings") await openSettings("personal", false);
    else { applyDeskParams(params); openDesk(false); }
  } else { applyDeskParams(params); openDesk(false); }
  state.hydrated = true; $("app").setAttribute("aria-busy", "false"); setInterval(poll, 3000);
}
boot().catch((error) => { showError(error); $("app").setAttribute("aria-busy", "false"); });
