import {bindSpecialistResults,syncQuoteFiles} from './agents/specialist-results.js';
import {sourceReviewBody} from "./agents/supplier-shortlist.js";
import {pricingPayload, populateFeedForms, populateRecordedConditions, restorePricingQuery, feedReviewRequestKey} from './cases/pricing.js';
import {renderResearchHistory, mergeResearchHistory} from './agents/research-conversation.js';
import {researchEvidenceSource,currentResearchSource} from './agents/research-evidence.js';
import {handleReplyOfferClick, itemizedReplyOffer} from './cases/reply-offer.js?v=20261207-native-assessment-warnings';
import {createEngageInbox} from './engage/inbox.js?v=20261207-native-assessment-warnings';
import {mountAgentOrbit,layoutAgentOrbit,captureAgentNetwork,syncAgentNetwork,focusAgentNetwork} from './agents/orbit.js?v=20261108-fit-canvas-r5';
import {markResultsStale} from './comparisons/table.js';
import {addTenderSource,tenderAssessmentPayload} from './comparisons/tender.js';
import {createBriefWork,renderBriefWork} from './cases/brief-work.js';
import {bindAiSetup} from './agents/ai-setup.js';
import {bindWorkspaceAiSwitch} from './components/workspace-ai-switch.js';
import {bindGoalFirst,renderGoalWorkspace,goalStatus,goalProjectionSignature,goalResearchSignature} from './cases/goal-first.js';
import {renderGoalEntry} from './cases/sourcing-entry.js';
import {renderGoalInputSettlement} from './cases/brief-chat.js';
import {directoryPayload} from './directory.js';
import {ROLE_ROSTER,ownerOf,capabilityOf} from './agents/roles.js';
import {createSavedSearchController,renderSearchResults,searchDefaults,normalizeSearchQuery,validateRecordTarget,recordTargetFromParams} from './components/saved-search.js?v=20261017-command-final';
import {renderWorkspaceNavigation,renderWorkspaceHeader,workspaceHeading,syncWorkspaceHeader,requestHandoff,observeWorkspaceHeader} from './components/workspace-shell.js?v=20261206-fall-documents';
import {syncWorkspaceControls,bindWorkspaceControls} from './components/workspace-controls.js?v=20261015-sidebar-usage';
import {mountFamilyIconSlots,bindFamilyIconClicks} from './icon-library/application.js?v=20261017-static-orbit-plugs';
import {openWorkSection} from './agents/working-sheet.js?v=20261011-icon-placement';
import {sendOnEnter, renderPending, renderMessage, formatReply, sizeChatInput, markMessageArrivals, takeChatDraft, restoreChatDraft, replyWork} from './agents/conversation.js?v=20261011-icon-placement';
import {resolveAgentGuide,renderAgentGuide} from './agents/guide-view.js';
import { renderIntroduction, shouldShowIntroduction } from './about-view.js';
import { personaDialog, avatarContent } from './agents/personas.js?v=20261017-command-final';
import {createWorkspaceAppearance} from './components/workspace-appearance.js?v=20261017-command-final';
import { api, setAuthenticationHandler, invalidateAuthentication } from "./api.js?v=20261020-local-login";
import { mountAuthGate, signOut, removePrivateOverlays } from './auth.js?v=20261020-local-login';
import { researchSource, researchActivity, researchAllowance, researchPending, researchProgress, syncResearchPlan } from "./agents/research.js?v=20261011-icon-placement";
import { deliveryAreaUndecided } from "./agents/research-chat.js";
import { researchRequestGoal, startSavedResearch } from "./agents/research-discovery.js";
import { AGENTS, reviewedOffer, renderAgentPanel, renderAgentNewConversation, renderSavedJob, renderAdvisorySource, renderSpecialistSearch } from "./agents/workspace.js?v=20261207-direct-images";
import { createMapExperience } from "./cases/map-experience.js?v=20261011-shorter-map";
import { renderSourcingDesk, sourcingDeskHeading, agentPortfolio, SCENARIO_CASES } from "./cases/desk.js?v=20261108-descriptive-headings";
import { badgeAvatarTheme, badgeCaseKey, badgeConnectionSummary, badgeMetrics, renderBadgeMetrics, renderBadgeMetricsPopout, renderAgentBadgeDetails, renderBadgeAutonomyPopout, renderBadgeAuthorityEditor, renderBadgeConnectionsPopout, renderAgentContext } from "./agents/badges.js?v=20261017-command-final";
import { currentTitle, renderCaseFacts, renderTab, requirementRow } from "./cases/workspace.js?v=20261017-command-final";
import {
  commandCaseDestination,
  decisionState,
  label,
  workState,
} from "./cases/presentation.js?v=20261009-integration-repairs";
import { renderDocumentSource, renderEvidenceSource } from "./components/source-inspector.js?v=20261016-review-fixes-2";
import { renderCaseNavigation } from "./components/workflow-view.js?v=20261011-icon-placement";
import { bindRequestForm, decodeValue } from "./requests/form.js";
import { authorityPayload } from "./cases/authority.js?v=20261017-command-final";
import { renderSettingsCenter, renderSettingsNavigation, renderSettingsDialog, independentWorkReview } from "./settings-center.js?v=20261017-command-final";
import {resolveSettingsRoute, configurationPayload, mailboxProfilePayload, collectionJobPayload, academicRunPayload} from "./settings-definition.js?v=20261010-falcon";
import {projectEntryPath} from "./ai-project/navigation.js?v=20261009-integration-repairs";
import { portfolioContentFingerprint, renderPortfolioWorkspace } from "./portfolio.js?v=20261017-command-final";
import { escapeHtml as escape } from "./comparisons/table.js?v=20261009-integration-repairs";

import {usageDefaults,usageSummaryCsv,renderUsageWorkspace,findUsageCall} from './components/usage-analyst.js?v=20261015-shared-shell';

const $ = (id) => document.getElementById(id);
const TABS = ["desk", "suppliers", "evidence", "decision", ...AGENTS.map((item) => `agent-${item.stage}`)];
const PORTFOLIO_PAGES = new Set(["cases", "suppliers", "quotations", "knowledge"]);
const aliases = { overview: "desk", requirements: "desk", activity: "desk", conversations: "suppliers", comparison: "decision", knowledge: "evidence" };
const VISUAL_PROFILE_KEY = "saqr.visualProfile";
const VISUAL_STYLES = new Set(["precision", "editorial", "command"]);
const APPEARANCES = new Set(["light", "dark"]);
let preferenceWarning = null;
let settingsDialogContext = null;
let navigationIndex = history.state?.saqrIndex || 0;
let restoringHistory = false;
let conversationPresentation={key:null,messages:null};
let goalFirst;
let refreshSpecialistResults;
let softwareReview=null, softwareReviewLoad=null, softwareReviewAbort=null;
function sourcingEntryOpen(){return state.page==='desk'&&state.deskMode==='recorded'&&state.deskAgent==='brief'&&state.agentEntry==='new'&&!state.agentRosterVisible&&state.health?.goal_first_entry===true;}
function parkSourcingEntry(){
  const host=$('sourcing-entry-workspace'),home=$('workspace-content');
  if(host&&home&&host.parentElement!==home)home.append(host);
}
function syncSourcingEntry(){
  const host=$('sourcing-entry-workspace');if(!host)return;
  const active=sourcingEntryOpen();host.hidden=!active;document.documentElement.dataset.briefEntry=String(active);
  if(active){
    if(!host.childElementCount)host.innerHTML=renderGoalEntry({allowAttachments:!state.health?.local_fixture_intake});
    $('agent-new-conversation-slot')?.append(host);
  }else parkSourcingEntry();
}
function openSidebarSourcing() {
  const inResearch = state.page==='desk'&&state.deskAgent==='research'&&!state.agentRosterVisible ||
    inlineAgentCase()&&state.tab==='agent-research';
  if (inResearch&&state.health?.goal_first_entry) return openResearchDraft();
  return openNewSourcing();
}
function openNewSourcing(){
  if(state.busy)return;
  if(sourcingEntryOpen()){$('goal-input')?.focus({preventScroll:true});return;}
  if(!state.health?.goal_first_entry){$('request-dialog').showModal();return;}
  if(!canNavigate())return;
  ++state.openEpoch;saveAgentStartDraft();state.current=null;state.supplier=null;state.dirty=false;
  state.deskMode='recorded';state.deskAgent='brief';state.agentEntry='new';state.agentRosterVisible=false;state.agentBadgeDetail=null;
  showPage('desk');renderDeskAgent();updateUrl('push');focusAgentWorkspace({reveal:true});
}
let briefWork=null;
function currentBriefWork(){return briefWork??=createBriefWork({render:work=>{
  const root=$('tab-content')?.querySelector('.brief-chat-working');
  if(!root)return;
  const sameCase=work&&(!work.caseId||work.caseId===state.current?.id);
  root.hidden=!sameCase||!work.steps.length;
  if(!sameCase)return;
  // Repeated polls must not announce or restart the same status animation.
  const content=renderBriefWork(work),stamp=JSON.stringify([work.steps,work.active,work.failed]);
  const thread=root.closest('.goal-chat-thread'),follow=thread&&thread.scrollHeight-thread.scrollTop-thread.clientHeight<64;
  if(root.dataset.stamp!==stamp){
    root.innerHTML=content;root.dataset.stamp=stamp;
    if(follow)thread.scrollTop=thread.scrollHeight;
  }
  const label=$('tab-content')?.querySelector('.agent-heading-state');
  if(label&&work.active&&work.steps.length){label.dataset.restingHidden??=String(Boolean(label.hidden));label.hidden=false;label.dataset.restingLabel??=label.innerHTML;label.dataset.restingState??=label.dataset.workState;label.dataset.workState='working';label.innerHTML='<i aria-hidden="true"></i>'+escape(work.steps.at(-1));}
  else if(label?.dataset.restingLabel){label.hidden=label.dataset.restingHidden==='true';delete label.dataset.restingHidden;label.innerHTML=label.dataset.restingLabel;delete label.dataset.restingLabel;label.dataset.workState=label.dataset.restingState||'saved';delete label.dataset.restingState;}
}});}
const stepBriefWork=(label,caseId,failed=false)=>{currentBriefWork().step(label,caseId);if(failed)currentBriefWork().fail();};
function setGoalBusy(value){
  state.busy=value;
  if(!value)briefWork?.finish();
  const tab=$('tab-content');if(!tab)return;
  tab.inert=false;tab.setAttribute('aria-busy',String(Boolean(value&&state.current?.goal_first)));
  if(!state.current?.goal_first)return;
  const editor=tab.querySelector('.goal-inline-editor:not([hidden])'),editing=Boolean(editor?.querySelector('form'));
  for(const form of tab.querySelectorAll('[data-goal-workspace] form, #research-chat-reply, #goal-limits-form')){
    form.inert=Boolean(value||editing&&!editor.contains(form));
  }
  for(const suggestion of tab.querySelectorAll('button[form="research-chat-reply"]'))suggestion.disabled=Boolean(value||editing);
  if(value)currentBriefWork().begin(state.current.id);
  briefWork?.sync();
}
const readPreference = (key) => {
  try { return localStorage.getItem(key); }
  catch { preferenceWarning = "Browser storage is unavailable. Preferences will last for this session only."; return null; }
};
const savePreference = (key, value) => {
  try { localStorage.setItem(key, value); preferenceWarning = null; return true; }
  catch { preferenceWarning = "Could not save this preference. It will last for this session only."; return false; }
};
function directoryDefaults(){return {kind:'Suppliers',query:'',offset:0,items:[],loaded:false,loading:false,review:'all',pageSize:50,sort:'updated',direction:'desc',dataClass:'recorded',summary:null,total:null,editing:null,notice:'',error:'',template:null,history:null};}
let researchDraftConversation = null;
let researchConversationLoad = 0;
const state = {
  agentEntry: 'lobby', agentRosterVisible:false, agentConversationQueries: {}, agentStartDrafts: {}, specialistChats: {}, researchHandoff: null, agentBadgeDetail: null, badgeRecords: {}, healthAt: null, healthError: null, healthRecoveryPending:false, cases: [], current: null, page: "about", tab: "desk", supplier: null,
  systemCaseId: null, session: null,
  preferences: null, agentGuide: null, settingsTab: "personal", settingsPage: "appearance", settingsSearch: "",
  settingsNotice: null, settingsDirty: false, settingsOrigin: null, systemRecord: null, systemError: null, administration: null,
  administrationError: null, academicSettings: null, academicError: null,
  usageData:null, usageError:null, usageLoading:false, usageFilters:{days:30}, usageSelected:null, usageOffset:0, usageEpoch:0,
  usageNotice:null, usageReturnFocus:null,
  filter: "All", deskRegion: "all", deskAgent: "all", deskCase: "all", deskMode: "recorded", health: {},
  commandSummary: null, recordTarget: null,
  directory:directoryDefaults(),supplierDirectory:null,knowledgeDirectory:null,supplierView:'directory',
  portfolioSummary: null, portfolioData: null, portfolioLoading:false,
  portfolioError: null, portfolioDataClass: "recorded",
  portfolioRegion: "", portfolioStage: "", portfolioState: "", portfolioActivity: null,
  portfolioPageNotice: null, portfolioRecordId: '',
  lastPortfolioSuccess: null, pollFailures: 0, nextPollAt: 0,
  person: readPreference("saqr.assistantAppearance") === "rami" ? "rami" : "mira",
  reducedMotion: readPreference("saqr.reducedMotion") === "true",
  motion: {}, loadError: null, busy: false, dirty: false, hydrated: false, openEpoch: 0, editEpoch: 0,
};
const initialState=JSON.stringify(state);
const scalar = raw => raw === "" ? null : decodeValue(raw).value;
let toastTimer;
let sourceReturnFocus;
let closingSourceForNavigation=false;
let savedSearch;
let deskLeaseTimer;
let unmountAgentOrbit=()=>{};
let mapExperience;
let workspaceAppearance;
let portfolioLoadSequence = 0;
let pollInFlight = false;
let pollTimer;
let caseListRefresh = 0;
let authenticationEnded=false;
let aiSetup;
let workspaceAi;
let engageInbox;
function clearAuthenticatedScreen() {
  researchDraftConversation = null;
  softwareReviewAbort?.abort();softwareReviewAbort=null;
  softwareReview?.destroy();softwareReview=null;softwareReviewLoad=null;
  researchConversationLoad += 1;
  engageInbox?.stop();
  parkSourcingEntry();
  goalFirst?.clear();
  if($('sourcing-entry-workspace'))$('sourcing-entry-workspace').replaceChildren();
  if(authenticationEnded)return;
  authenticationEnded=true;invalidateAuthentication();caseListRefresh+=1;clearInterval(pollTimer);clearTimeout(deskLeaseTimer);clearTimeout(toastTimer);
  aiSetup?.destroy();workspaceAi?.destroy();removePrivateOverlays(document);conversationPresentation={key:null,messages:null};
  sourceReturnFocus=null;badgeControlCase=null;badgeControlCaseId='';
  const epoch=state.openEpoch+1;
  unmountAgentOrbit();badgeFigureSnapshots.clear();badgeStateSnapshots.clear();
  Object.assign(state,JSON.parse(initialState),{openEpoch:epoch,page:'signin',session:{authenticated:false}});
  document.getElementById('app').replaceChildren();
}
let portfolioRequests = 0;
let preferenceSave = Promise.resolve();
let badgeStatusRequest = 0;
let badgeReturnFocus;
let badgePopoutReturnFocus,personaReturnFocus;
let badgeControlCase=null,badgeControlCaseId='',badgeControlDirty=false,badgeControlBusy=false,badgeControlPendingCase=null,badgeControlRequest=0;
const badgeFigureSnapshots = new Map();
const badgeStateSnapshots = new Map();
const systemMotionPreference = window.matchMedia?.("(prefers-reduced-motion: reduce)");
const motionIsReduced = () => state.reducedMotion || Boolean(systemMotionPreference?.matches);

function syncWorkspaceAppearance() {
  syncWorkspaceControls(document,document.documentElement.dataset.appearance);
}
async function toggleWorkspaceAppearance(button) {
  if (state.busy || state.dirty) return;
  state.busy = true;
  const controls = [...document.querySelectorAll('[data-workspace-theme],[data-workspace-profile]')];
  for (const control of controls) control.disabled = true;
  try {
    const appearance = document.documentElement.dataset.appearance === 'dark' ? 'light' : 'dark';
    await persistPreferences({appearance});
    workspaceAppearance?.setAppearanceMode(appearance);
  } catch {
    toast('Appearance was not saved. Your previous choice is retained.');
  } finally {
    state.busy = false;
    for (const control of controls) control.disabled = false;
    syncWorkspaceAppearance();
  }
}

function applyVisualProfile({ style, appearance } = {}) {
  const root = document.documentElement;
  const nextStyle = VISUAL_STYLES.has(style) ? style : root.dataset.visualStyle || "precision";
  const nextAppearance = APPEARANCES.has(appearance) ? appearance : root.dataset.appearance || "light";
  root.dataset.visualStyle = nextStyle;
  root.dataset.appearance = nextAppearance;
  syncWorkspaceAppearance();
  savePreference(VISUAL_PROFILE_KEY, JSON.stringify({ style: nextStyle, appearance: nextAppearance }));
  const capitalize = (value) => `${value[0].toUpperCase()}${value.slice(1)}`;
  if ($("appearance-summary")) $("appearance-summary").textContent = `${capitalize(nextStyle)} · ${capitalize(nextAppearance)}`;
  document.querySelector('meta[name="theme-color"]').content = nextAppearance === "dark" ? "#07141b" : "#f4f1e9";
  document.querySelectorAll("button[data-visual-style]").forEach((button) => button.setAttribute("aria-pressed", String(button.dataset.visualStyle === nextStyle)));
  document.querySelectorAll("button[data-appearance]").forEach((button) => button.setAttribute("aria-pressed", String(button.dataset.appearance === nextAppearance)));
}

function applySidebarMode(mode = document.documentElement.dataset.sidebarMode) {
  const expanded = mode !== 'icons';
  document.documentElement.dataset.sidebarMode = expanded ? 'expanded' : 'icons';
  document.querySelectorAll('[data-sidebar-toggle]').forEach(button => {
    button.setAttribute('aria-expanded', String(expanded));
    const label = expanded ? 'Collapse sidebar' : 'Expand sidebar';
    button.setAttribute('aria-label', label);
    button.setAttribute('title', label);
  });
}
function handleSidebarControl(event) {
  const control = event.target.closest('[data-sidebar-toggle],[data-sidebar-search]');
  if (!control || event.defaultPrevented) return;
  const search = control.hasAttribute('data-sidebar-search');
  const mode = search || document.documentElement.dataset.sidebarMode === 'icons' ? 'expanded' : 'icons';
  applySidebarMode(mode);
  if (!savePreference('saqr.sidebarMode', mode)) toast(preferenceWarning);
  if (search) $('settings-search')?.focus({preventScroll:true});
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
  if (state.busy || state.directory?.busy) { toast("Wait for the current request to finish."); return false; }
  if($("agent-badge-popout")?.open&&!closeBadgePopout())return false;
  if (state.dirty && !window.confirm("Leave these unsaved edits? Saved wording and case records will be retained.")) return false;
  if($("settings-dialog").open&&!closeSettingsDialog())return false;
  if(state.directory?.editing){state.directory.editing=null;state.dirty=false;}
  return true;
}
function applyMotionPreference() {
  document.documentElement.classList.toggle("reduced-motion", motionIsReduced());
  $("reduce-motion").setAttribute("aria-pressed", String(state.reducedMotion));
  $("reduce-motion").textContent = state.reducedMotion
    ? "Allow map motion"
    : systemMotionPreference?.matches ? "Motion off · system preference" : "Reduce motion";
}
function settingsMarkup() {
  return renderSettingsCenter({
    active: state.settingsTab, section:state.settingsPage, search:state.settingsSearch,
    notice:state.settingsNotice, principal:state.session?.principal,
    systemRecord:state.systemRecord, systemError:state.systemError,
    personal: state.preferences,
    usageData:state.usageData, usageError:state.usageError, usageLoading:state.usageLoading, usageFilters:state.usageFilters, usageSelected:state.usageSelected,
    categories:state.categories||[],
    administration: state.administration,
    administrationError: state.administrationError,
    academic: state.academicSettings,
    academicError: state.academicError,
    roles: state.session?.principal?.roles || [],
    systemReducedMotion: systemMotionPreference?.matches || false,
    warning: preferenceWarning,
    appearance:document.documentElement.dataset.appearance,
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
  workspaceAppearance?.refresh();
  syncWorkspaceAppearance();
  document.querySelectorAll('button[data-setting-key][aria-pressed]').forEach(button => {
    button.setAttribute('aria-pressed', String(String(values[button.dataset.settingKey]) === button.dataset.settingValue));
  });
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
    await persistPreferences(legacyPreferences());
  }
  applyPersonalSettings();
}

function persistPreferences(changes, { reset = false } = {}) {
  // Navigation, display changes and resets share one ordered write stream.
  const pending = preferenceSave.catch(() => {}).then(async () => {
    const saved = reset ? await api.resetPreferences() : await api.updatePreferences(changes);
    state.preferences = saved;
    if (reset) workspaceAppearance?.reset();
    applyPersonalSettings();
    return saved;
  });
  preferenceSave = pending;
  return pending;
}

async function persistPersonalSetting(key, value) {
  await persistPreferences({[key]: value});
}

async function saveShortcutPreference(key, value, button) {
  if (state.busy || state.dirty) { toast("Finish your edits before changing this preference."); return; }
  if (button.getAttribute('aria-pressed') === 'true') return;
  const panel = button.closest('[data-appearance-panel]');
  const feedback = panel?.querySelector('[role="status"]');
  const controls = panel ? [...panel.querySelectorAll('[data-setting-key]')] : [button];
  state.busy = true;
  controls.forEach(control => { control.disabled = true; });
  if (feedback) feedback.textContent = 'Saving preference…';
  try {
    await persistPersonalSetting(key, value);
    if (key === "assistant") { const view = captureView(); renderCase(); restoreView(view); }
    if (feedback) feedback.textContent = 'Saved to your profile. Applies across Saqr.';
    if (!panel) toast("Preference saved to your profile.");
  } catch (error) {
    if (feedback) feedback.textContent = 'Could not save. Your previous choice is retained. Try again.';
    if (!panel) { toast("Preference was not saved. Your previous choice is retained."); showError(error); }
  }
  finally {
    state.busy = false;
    controls.forEach(control => { if (control.isConnected) control.disabled = false; });
    if (panel && button.isConnected && panel.matches(':popover-open')) button.focus({preventScroll:true});
  }
}

async function savePersonalSetting(key, rawValue) {
  if(state.busy)return;
  const value = key === "reduced_motion" ? rawValue === "true" : rawValue;
  state.busy=true;
  const controls=[...document.querySelectorAll('[data-setting-key]')];
  controls.forEach(b=>{b.disabled=true;});
  const feedback=document.querySelector('.settings-feedback');
  feedback.hidden=false;feedback.textContent='Saving preference…';
  try {
    await persistPersonalSetting(key, value);
    if (key === 'appearance') workspaceAppearance?.setAppearanceMode(value);
    state.settingsNotice='Preference saved to your profile.';
    renderSettings(true,{key,value:rawValue});
  } catch(error) { feedback.textContent='Preference was not saved. Your previous choice is retained.';showError(error,$('secondary-workspace')); }
  finally {state.busy=false;controls.forEach(b=>{if(b.isConnected)b.disabled=false;});
    if(controls.some(b=>b.isConnected)) controls.find(b=>b.dataset.settingKey===key && b.dataset.settingValue===rawValue)?.focus({preventScroll:true});
  }
}
function updateWorkspaceHeader() {
  const stage=state.page==='case'&&state.tab.startsWith('agent-')?state.tab.slice(6):state.page==='desk'?state.deskAgent:null;
  const agentName=AGENTS.find(agent=>agent.stage===stage)?.name;
  const command=sourcingDeskHeading(state.cases,{mode:state.deskMode,summary:state.commandSummary,loadError:state.loadError});
  const headerState=inlinePortfolioCase()?{...state,page:state.portfolioContext.page,current:null}:state.page==='desk'||inlineAgentCase()?{...state,page:'desk',current:null,agentName:null}:{...state,agentName};
  syncWorkspaceHeader(document,workspaceHeading(headerState,command));
}

function renderNavigation() {
  $("software-review-nav")?.setAttribute("aria-current",state.page==='software-review'?'page':'false');
  $('new-request')?.setAttribute('aria-current',sourcingEntryOpen()?'page':'false');
  $("introduction-nav")?.setAttribute("aria-current", state.page === "about" ? "page" : "false");
  $("sourcing-desk").setAttribute("aria-current", !sourcingEntryOpen()&&(state.page === "desk" || inlineAgentCase()) ? "page" : "false");
  for (const page of PORTFOLIO_PAGES) {
    $(`${page}-nav`).setAttribute("aria-current", (state.page === page || inlinePortfolioCase()&&state.portfolioContext.page===page) ? "page" : "false");
  }
  const engage = state.page === 'engage';
  $("engage-nav").setAttribute('aria-current',engage?'page':'false');
  $("engage-folders").hidden=!engage;
  $("settings-nav").setAttribute("aria-current", state.page === "settings" ? "page" : "false");
  $("usage-analyst-nav").setAttribute("aria-current",state.page === "usage" ? "page" : "false");
  $("new-request").hidden = false;
}

function bindAgentPersonas() {
  document.addEventListener('keydown',event=>sendOnEnter(event,state.busy));
  const dialog=$('agent-persona-dialog');
  document.addEventListener('click',async event=>{
    const opener=event.target.closest('[data-agent-persona]');
    if(opener) {
      event.preventDefault();event.stopPropagation();
      if(state.busy){toast('Wait for the current action to finish.');return;}
      const agent=AGENTS.find(a=>a.stage===opener.dataset.agentPersona);if(!agent)return;
      if(!closeBadgePopout())return;
      if(dialog.open&&personaReturnFocus?.dataset.agentPersona===opener.dataset.agentPersona){dialog.close();return;}
      personaReturnFocus=opener;dialog.innerHTML=personaDialog(agent,state.preferences?.values,true);dialog.show();placeBadgePanel(dialog,opener);return;
    }
    const choice=event.target.closest('[data-persona-choice]');if(!choice)return;
    event.preventDefault();event.stopPropagation();if(state.busy)return;
    const previousError=dialog.querySelector('.form-error');previousError.hidden=true;previousError.textContent='';
    const controls=[...dialog.querySelectorAll('button')];controls.forEach(node=>node.disabled=true);
    const status=dialog.querySelector('[data-persona-status]');status.textContent='Saving…';state.busy=true;
    try {
      await persistPreferences({agent_personas:{...state.preferences?.values.agent_personas,[ownerOf(choice.dataset.personaStage)]:choice.dataset.personaChoice}});
      document.querySelectorAll('[data-agent-avatar]').forEach(node=>node.innerHTML=avatarContent(node.dataset.agentAvatar,state.preferences?.values));
      document.querySelectorAll('.staff-badge').forEach(node=>node.dataset.avatarTheme=badgeAvatarTheme(node.dataset.agentStage,state.preferences?.values));
      document.querySelectorAll('[data-agent-brand]').forEach(node=>node.dataset.avatarTheme=badgeAvatarTheme(node.dataset.agentBrand,state.preferences?.values));
      renderBadgeDetails();
      dialog.querySelectorAll('[data-persona-choice]').forEach(node=>node.setAttribute('aria-pressed',String(node===choice)));
      status.textContent='Saved to your profile.';
    } catch(error) {const notice=dialog.querySelector('.form-error');notice.hidden=false;notice.textContent=error.message;status.textContent='Previous choice retained.';}
    finally {state.busy=false;controls.forEach(node=>node.disabled=false);}
  },true);
}

function currentBadgeRecords(cases) {
  return Object.fromEntries(cases.flatMap(item=>{
    const cached=state.badgeRecords[item.id];
    return cached?.key===badgeCaseKey(item)&&cached.record?[[item.id,cached.record]]:[];
  }));
}
function syncBadgeMotion(rendered = false) {
  const currentFigures = new Set(), currentStages = new Set();
  for (const card of $('desk-workspace').querySelectorAll('.staff-badge')) {
    const stage = card.dataset.agentStage;
    currentStages.add(stage);
    for (const value of card.querySelectorAll('.metric-value')) {
      const key = `${stage}:${card.dataset.badgeCase}:${value.dataset.metricKey}`;
      currentFigures.add(key);
      if (!/^\d+$/.test(value.textContent)) continue;
      const previous = badgeFigureSnapshots.get(key);
      if (previous !== undefined && previous !== value.textContent) value.classList.add('is-updated');
      badgeFigureSnapshots.set(key, value.textContent);
    }
    if (rendered) {
      const key = `${card.dataset.badgeCase}:${card.dataset.workState}:${card.dataset.workUpdated}`;
      if (badgeStateSnapshots.get(stage) === key) card.querySelector('.state-mark')?.classList.add('is-unchanged');
      badgeStateSnapshots.set(stage, key);
    }
  }
  for (const key of badgeFigureSnapshots.keys()) if (!currentFigures.has(key)) badgeFigureSnapshots.delete(key);
  for (const stage of badgeStateSnapshots.keys()) if (!currentStages.has(stage)) badgeStateSnapshots.delete(stage);
}
function refreshBadgeFigures() {
  const cases=state.deskMode==='recorded'?(state.commandSummary?.items||state.cases):SCENARIO_CASES;
  const records=currentBadgeRecords(cases);
  for(const agent of agentPortfolio(cases)) {
    const card=$('desk-workspace').querySelector(`.staff-badge[data-agent-stage="${agent.stage}"]`);
    if(!card||card.dataset.badgeCase!==(agent.current?.item.id||''))continue;
    const button=card.querySelector('.badge-metrics'),focused=document.activeElement===button;
    const values=[...button.querySelectorAll('.metric-value')];
    const metrics=badgeMetrics(agent.stage,records[agent.current?.item.id]??agent.current?.item,Boolean(state.loadError||state.portfolioError));
    if(metrics.every((metric,index)=>values[index]?.textContent===(metric.value===null?'—':String(metric.value))))continue;
    const expanded=button.getAttribute('aria-expanded');
    button.outerHTML=renderBadgeMetrics(agent,records[agent.current?.item.id],Boolean(state.loadError||state.portfolioError));
    card.querySelector('.badge-metrics').setAttribute('aria-expanded',expanded);
    if(focused)card.querySelector('.badge-metrics').focus({preventScroll:true});
  }
  syncBadgeMotion();
  renderBadgeContext();
  if($('agent-badge-popout').open&&badgePopoutReturnFocus?.dataset.badgePopout==='metrics')renderBadgePopout();
}
async function loadBadgeRecords() {
  if(state.deskMode!=='recorded'||!(state.page==='desk'||inlineAgentCase()))return;
  const cases=state.commandSummary?.items||state.cases;
  const current=[...new Map(agentPortfolio(cases).flatMap(a=>a.current?[[a.current.item.id,a.current.item]]:[])).values()];
  const ids=new Set(current.map(item=>item.id));
  for(const id of Object.keys(state.badgeRecords))if(!ids.has(id))delete state.badgeRecords[id];
  await Promise.allSettled(current.map(async item=>{
    const key=badgeCaseKey(item),cached=state.badgeRecords[item.id];
    if(cached?.key===key&&(cached.record||cached.pending||Date.now()-cached.at<30_000))return;
    const entry={key,pending:true,record:null,at:Date.now()};state.badgeRecords[item.id]=entry;
    try {
      const record=await api.getCase(item.id);
      if(record.active_requirement_version===item.active_requirement_version&&record.context_fingerprint===item.context_fingerprint)entry.record=record;
    } catch { /* Counts stay unknown. Existing polling may retry after the cooldown. */ }
    finally {
      entry.pending=false;
      if(state.badgeRecords[item.id]===entry&&(state.page==='desk'||inlineAgentCase()))refreshBadgeFigures();
    }
  }));
}
function agentCaseHealth(stage) {
  const active = state.tab === `agent-${stage}` ? state.current : null;
  return {
    ...state.health,
    ai_assistance: stage === 'research' ? active?.research_assistance : active?.ai_assistance,
    research_online: stage === 'research' ? active?.research_online : null,
    research_case: stage === 'research' ? active : null,
  };
}

function renderBadgeDetails({ focus = false } = {}) {
  // Retire the legacy figures inspector; figure clicks never replace a workspace.
  if(state.agentBadgeDetail?.kind==='metrics')state.agentBadgeDetail=null;
  if(state.deskMode==='recorded'&&state.agentBadgeDetail?.stage!==state.deskAgent)state.agentBadgeDetail=null;
  renderBadgeContext();
  const panel = $('command-agent-details');
  if (!panel) return;
  const activeId = panel.contains(document.activeElement) ? document.activeElement.id : null;
  const detail = state.agentBadgeDetail;
  const cases = state.deskMode === 'recorded' ? state.commandSummary?.items || state.cases : SCENARIO_CASES;
  const caseRecords = state.current ? state.cases.map(c => c.id === state.current.id ? state.current : c) : state.cases;
  panel.hidden = !detail;
  panel.innerHTML = renderAgentBadgeDetails(detail, {
    agents: agentPortfolio(cases), cases: state.deskMode === 'recorded' ? caseRecords : [],
    preferences: state.preferences?.values, health: agentCaseHealth(detail?.stage), healthAt: state.healthAt,
    error: state.healthError, unavailable: Boolean(state.loadError || state.portfolioError),
  });
  $('desk-workspace').querySelectorAll('[data-agent-info]').forEach(button => button.setAttribute('aria-expanded', String(button.dataset.agentInfo === detail?.kind && button.dataset.infoAgent === detail?.stage)));
  if (activeId) $(activeId)?.focus({preventScroll:true});
  if (focus && detail) {
    panel.scrollIntoView({block:'nearest'});
    panel.querySelector('h3')?.focus({preventScroll:true});
  }
}

function placeBadgePanel(panel,anchor) {
  if(!panel.open||!anchor)return;
  const stage=anchor.dataset.infoAgent||anchor.dataset.agentPersona;
  const card=anchor.isConnected?anchor.closest('.staff-badge'):document.querySelector(`.staff-badge[data-agent-stage="${stage}"]`);
  const source=card||anchor,box=source.getBoundingClientRect();
  panel.style.setProperty('--badge-panel-color',getComputedStyle(source).getPropertyValue('--badge-stat-ink').trim()||getComputedStyle(document.documentElement).getPropertyValue(`--role-${stage}`).trim()||'var(--ink)');
  panel.dataset.agentStage=stage;
  const width=panel.offsetWidth,height=panel.offsetHeight,pad=12,gap=10;
  const left=box.right+gap+width<=innerWidth-pad?box.right+gap:box.left-gap-width>=pad?box.left-gap-width:Math.max(pad,Math.min(innerWidth-width-pad,box.left));
  panel.style.left=`${left}px`;panel.style.top=`${Math.max(pad,Math.min(innerHeight-height-pad,box.top+4))}px`;
}
function positionBadgePanels() {
  placeBadgePanel($('agent-badge-popout'),badgePopoutReturnFocus);
  placeBadgePanel($('agent-persona-dialog'),personaReturnFocus);
}

function closeBadgePopout(force=false) {
  const panel=$('agent-badge-popout');
  if(!panel.open)return true;
  if(badgeControlBusy)return false;
  if(badgeControlDirty&&!force){panel.querySelector('[data-badge-discard-bar]').hidden=false;return false;}
  badgeControlDirty=false;badgeControlPendingCase=null;badgeControlRequest++;
  panel.close();return true;
}
function renderBadgePopout() {
  const panel=$('agent-badge-popout'),active=panel.contains(document.activeElement)?document.activeElement:null;
  const cases=state.deskMode==='recorded'?state.commandSummary?.items||state.cases:SCENARIO_CASES;
  const agent=agentPortfolio(cases).find(a=>a.stage===badgePopoutReturnFocus?.dataset.infoAgent);
  if(!agent)return false;
  panel.dataset.kind=badgePopoutReturnFocus.dataset.badgePopout;
  panel.innerHTML=(panel.dataset.kind==='connections'
    ?renderBadgeConnectionsPopout(agent,{health:agentCaseHealth(agent.stage),error:state.healthError})
    :panel.dataset.kind==='metrics'
      ?renderBadgeMetricsPopout(agent,{record:currentBadgeRecords(cases)[agent.current?.item.id],unavailable:Boolean(state.loadError||state.portfolioError)})
      :renderBadgeAutonomyPopout(agent,{unavailable:Boolean(state.loadError||state.portfolioError),cases:state.cases,caseId:badgeControlCaseId}))
    +'<div class="badge-discard-bar" data-badge-discard-bar hidden><p>Discard unsaved working limits?</p><button type="button" data-badge-keep>Keep editing</button><button type="button" data-badge-discard>Discard changes</button></div>';
  if(active)panel.querySelector(active.hasAttribute('data-badge-refresh')?'[data-badge-refresh]':'#badge-popout-heading')?.focus({preventScroll:true});
  placeBadgePanel(panel,badgePopoutReturnFocus);
  return true;
}
async function loadBadgeAuthority(caseId) {
  const request=++badgeControlRequest,host=$('badge-authority-editor');
  badgeControlCaseId=caseId;badgeControlCase=null;badgeControlDirty=false;
  if(!caseId){host.innerHTML='<p>Choose a saved case to edit its working limits.</p>';return;}
  host.innerHTML='<p role="status">Loading saved working limits…</p>';
  try {
    const record=await api.getCase(caseId);
    if(request!==badgeControlRequest||!$('agent-badge-popout').open)return;
    badgeControlCase=record;host.innerHTML=renderBadgeAuthorityEditor(record,badgePopoutReturnFocus?.dataset.infoAgent);placeBadgePanel($('agent-badge-popout'),badgePopoutReturnFocus);
  } catch(error){if(request===badgeControlRequest)host.innerHTML=`<p class="form-error" role="alert">${escape(error.message)}</p><button type="button" data-badge-authority-retry>Retry loading limits</button>`;}
}
function showBadgePopout(button) {
  if($('agent-badge-popout').open&&badgePopoutReturnFocus?.dataset.badgePopout===button.dataset.badgePopout&&badgePopoutReturnFocus?.dataset.infoAgent===button.dataset.infoAgent){closeBadgePopout();return;}
  // Inspecting figures does not leave the case or discard its unsaved edits.
  if(button.dataset.badgePopout==='metrics'){if(!closeBadgePopout())return;}
  else if(!canNavigate())return;
  badgePopoutReturnFocus=button;badgeControlDirty=false;badgeControlCase=null;
  const cases=state.deskMode==='recorded'?state.commandSummary?.items||state.cases:SCENARIO_CASES;
  const agent=agentPortfolio(cases).find(a=>a.stage===button.dataset.infoAgent);
  badgeControlCaseId=state.deskMode==='recorded'?agent?.current?.item.id||'':'';
  if(!renderBadgePopout())return;
  button.setAttribute('aria-expanded','true');
  $('agent-badge-popout').show();placeBadgePanel($('agent-badge-popout'),button);$('badge-popout-heading').focus({preventScroll:true});
  if(button.dataset.badgePopout==='connections')refreshBadgeConnections();
  else if(button.dataset.badgePopout==='autonomy')loadBadgeAuthority(badgeControlCaseId);
}
function selectBadgeLimitSection(key) {
  const panel=$('agent-badge-popout');
  panel.querySelectorAll('[data-badge-limit-section]').forEach(el=>el.hidden=el.dataset.badgeLimitSection!==key);
  panel.querySelectorAll('[data-badge-limit-tab]').forEach(el=>el.setAttribute('aria-pressed',String(el.dataset.badgeLimitTab===key)));
}
async function saveBadgeAuthority(form) {
  if(badgeControlBusy||!badgeControlCase)return;
  const errorNode=form.querySelector('.form-error');errorNode.hidden=true;
  const invalid=[...form.elements].find(el=>el.willValidate&&!el.checkValidity());
  if(invalid){const section=invalid.closest('[data-badge-limit-section]');if(section)selectBadgeLimitSection(section.dataset.badgeLimitSection);invalid.reportValidity();return;}
  let payload;
  try{payload=authorityPayload(form,badgeControlCase);}catch(error){errorNode.textContent=error.message;errorNode.hidden=false;return;}
  const panel=$('agent-badge-popout'),controls=[...panel.querySelectorAll('button,input,select,textarea')].map(el=>[el,el.disabled]);
  badgeControlBusy=true;state.busy=true;panel.setAttribute('aria-busy','true');controls.forEach(([el])=>el.disabled=true);
  try {
    const result=await api.reviseAuthority(badgeControlCase.id,payload);
    badgeControlCase=result.case;badgeControlDirty=false;
    $('badge-authority-editor').innerHTML=renderBadgeAuthorityEditor(result.case,badgePopoutReturnFocus?.dataset.infoAgent);
    panel.querySelector('.badge-control-feedback').textContent=`Saved version ${result.authority_version}.`;
    await refreshCases({silent:true});
  }catch(error){errorNode.textContent=error.message;errorNode.hidden=false;}
  finally{badgeControlBusy=false;state.busy=false;panel.removeAttribute('aria-busy');controls.forEach(([el,disabled])=>{if(el.isConnected)el.disabled=disabled;});panel.querySelector('#badge-authority-form button[type=submit]')?.focus({preventScroll:true});}
}

function renderBadgeContext() {
  const host=$('command-agent-context');
  if(!host)return;
  if(AGENTS.some(agent=>agent.stage===state.deskAgent)){host.innerHTML='';return;}
  const cases=state.commandSummary?.items||state.cases;
  const agent=agentPortfolio(cases).find(a=>a.stage===state.deskAgent);
  const html=renderAgentContext(agent,{health:state.health,unavailable:Boolean(state.loadError||state.portfolioError),detail:state.agentBadgeDetail});
  if(host.innerHTML!==html) {
    const focused=host.contains(document.activeElement)?document.activeElement.dataset.agentInfo:null;
    const focusedId=host.contains(document.activeElement)?document.activeElement.id:null;
    if(host.querySelector('.workspace-context'))saveAgentStartDraft();
    host.innerHTML=html;
    restoreAgentStartDraft();
    if(focused)host.querySelector(`[data-agent-info="${focused}"]`)?.focus({preventScroll:true});
    else if(focusedId)$(focusedId)?.focus({preventScroll:true});
  }
}

async function refreshRuntimeHealth() {
  const request = ++badgeStatusRequest;
  try {
    const health = await api.health();
    if (request !== badgeStatusRequest || !state.session?.authenticated) return false;
    if (health?.status !== 'ok' || typeof health.model_configured !== 'boolean'
        || (health.model_configured && (typeof health.model !== 'string' || !health.model.trim()))) throw new Error('Runtime status could not be verified.');
    state.health = health; state.healthAt = new Date().toISOString(); state.healthError = null;
    if(health.demonstration){
      let notice=document.getElementById('demonstration-status');
      if(!notice){notice=document.createElement('p');notice.id='demonstration-status';notice.className='prototype-status';document.getElementById('workspace-header').append(notice);}
      notice.textContent=health.demonstration.label;notice.title=health.demonstration.notice;
    }
    if (health.prototype) {
      let notice=document.getElementById('prototype-status');
      if(!notice){notice=document.createElement('p');notice.id='prototype-status';notice.className='prototype-status';document.getElementById('workspace-header').append(notice);}
      const pending=health.prototype.pending_requests||0,uncertain=health.prototype.unsettled_requests-pending;
      notice.textContent=`Synthetic prototype · ${health.model_configured?health.prototype.status:'Inspection only'} · ${health.prototype.accounting_status==='unsupported'?'Accounting unavailable — review required':health.prototype.charged_aed==null||health.prototype.accounting_status!=='supported'?'Cost unknown — review retained charges':`AED ${health.prototype.charged_aed} accounting estimate`}${pending?` · ${pending} pending`:""}${uncertain?` · ${uncertain} unsettled`:""} · ${health.prototype.requests}/${health.prototype.limits?.max_requests??'—'} AI requests`;
      notice.title='Real AI uses constructed cases only. Supplier replies are simulated. Accounting estimates are not provider invoices. The original run allowance cannot reset on restart.';
    }
    state.healthRecoveryPending=false;
    $('runtime-status').textContent=health.model_configured?`Model configured: ${health.model}`:'Model not configured';
    await workspaceAi?.refresh();
    return true;
  } catch(error) {
    if (request !== badgeStatusRequest || !state.session?.authenticated) return false;
    throw error;
  }
}
async function refreshBadgeConnections() {
  try {
    if(!await refreshRuntimeHealth())return;
  } catch {
    state.health = {}; state.healthAt = null;
    state.healthError = 'Setup status could not be checked. Access may be restricted or the service unavailable.';
    state.healthRecoveryPending=true;
    $('runtime-status').textContent='Setup status unavailable · saved data is retained';
  }
  const connections = state.health;
  $('desk-workspace').querySelectorAll('.badge-tools button').forEach(button => {
    const stage=button.dataset.infoAgent;
    const c = badgeConnectionSummary(stage,connections);
    button.removeAttribute('title');
    button.setAttribute('aria-label', `Inspect ${AGENTS.find(agent=>agent.stage===stage)?.name || 'agent'} connections: ${c.title}`);
    button.innerHTML = c.html;
  });
  renderBadgeContext();
  if (state.agentBadgeDetail?.kind === 'connections') renderBadgeDetails();
  if($('agent-badge-popout').open&&badgePopoutReturnFocus?.dataset.badgePopout==='connections')renderBadgePopout();
}

async function openBadgeAuthority(id) {
  await openCase(id, 'desk');
  if (state.current?.id === id && state.tab === 'desk') revealCaseSection('case-authority');
}

function inlinePortfolioCase() {return state.page==='case'&&Boolean(state.portfolioContext);}
function inlineAgentCase() {
  return !state.portfolioContext && state.page === "case" && state.tab.startsWith("agent-");
}
function saveAgentStartDraft() {
  const desk=$("desk-workspace");
  const stage=desk.querySelector('#agent-direct-form')?.dataset.agent;
  const scope=desk.querySelector('#command-agent-panel')||desk;
  if (stage) state.agentStartDrafts[stage] = {
    fields: [...scope.querySelectorAll("#agent-direct-form input:not([type=file]),#agent-direct-form textarea")].map(node => ({name:node.name, form:node.form?.id, value:node.value})),
    fileInput: scope.querySelector("#agent-direct-form input[type=file]"),
    researchSection: scope.querySelector('#entry-research-work-scroll')?.dataset?.sheetView,
  };
}
function showAgentSelectedFiles(input) {
  if(input.hasAttribute?.('data-quote-files'))return syncQuoteFiles(input);
  const summary=input.closest?.('form')?.querySelector('[data-agent-files]');
  if(summary)summary.textContent=[...(input.files||[])].map(file=>file.name).join(' · ');
}
function restoreAgentStartDraft() {
  const form=$('agent-direct-form');
  if(form?.hasAttribute('data-specialist-entry'))specialistTranscript(form);
  if(form?.hasAttribute('data-research-entry')){renderResearchIntakeTurns(form.closest('.explore-chat-layout'), null);void restoreResearchConversation(form.closest('.explore-chat-layout'));}
  const query=$('agent-conversation-search');
  if(query){query.value=state.agentConversationQueries[state.deskAgent]||'';filterAgentConversations(query);}
  if(!form)return;
  const saved = state.agentStartDrafts[state.deskAgent];
  if (!saved) return;
  const researchPane=$('entry-research-work-scroll');
  if(researchPane&&saved.researchSection)openWorkSection(researchPane,saved.researchSection,{focus:false});
  const freshFile=$("desk-workspace").querySelector("#agent-direct-form input[type=file]");
  if(freshFile&&saved.fileInput&&saved.fileInput!==freshFile)freshFile.replaceWith(saved.fileInput);
  if(saved.fileInput)showAgentSelectedFiles(saved.fileInput);
  for (const field of saved.fields) {
    const node = $("desk-workspace").querySelector(`#${CSS.escape(field.form)} [name="${CSS.escape(field.name)}"]`);
    if (node) node.value = field.value;
  }
}
function mountAgentCase() {
  if (inlineAgentCase()) ($('agent-open-case-slot')||$("command-agent-content")).append($("case-workspace"));
}
function researchViewport(layout=$('command-agent-panel')?.querySelector('.explore-chat-layout')) {
  if (!layout) return null;
  return {
    scrollY:window.scrollY,
    section:layout.querySelector('[data-chat-side-panel]')?.dataset.sheetView?.replace(/^entry-/, ''),
  };
}
function focusResearchComposer(viewport) {
  const layout=$('command-agent-panel')?.querySelector('.explore-chat-layout');
  if (!layout) return;
  layout.querySelector('.agent-composer textarea')?.focus({preventScroll:true});
  if (viewport) {
    window.scrollTo({top:viewport.scrollY,behavior:'instant'});
  }
}
function openResearchDraft() {
  if(state.busy||!canNavigate())return;
  researchDraftConversation=null;researchConversationLoad+=1;
  delete state.agentStartDrafts.research;
  try{window.sessionStorage.removeItem('saqr.researchConversation:'+state.session.principal.id);}catch{}
  const pending=openAgentConversations('research',{entry:'new',resetDraft:true});
  delete state.agentStartDrafts.research;
  return pending;
}

function focusAgentWorkspace({reveal=false}={}) {
  const panel=$('command-agent-panel');
  const persistent=$('desk-workspace')?.querySelector('.agent-orbit-viewport')?.dataset.agentLayout==='persistent';
  const target=panel?.closest?.('.command-entry')||panel?.closest?.('.agent-orbit-viewport[data-agent-view=workspace]')||panel;
  const rect=target?.getBoundingClientRect();
  const top=rect?.top;
  const headerBottom=$('workspace-header')?.getBoundingClientRect().bottom||0;
  const revealWholeCase=inlineAgentCase()&&state.tab!=='agent-research'&&rect?.bottom>window.innerHeight;
  if(panel&&(reveal||(!persistent&&(top<headerBottom||top>window.innerHeight/2||revealWholeCase)))) {
    target.scrollIntoView({block:'start',behavior:motionIsReduced()?'auto':'smooth'});
  }
  $(sourcingEntryOpen()?'goal-input':inlineAgentCase() ? "agent-heading" : state.agentEntry==='cases' ? 'agent-existing-case-search' : state.agentEntry==='new' ? "agent-start-message" : "agent-start-heading")?.focus({preventScroll:true});
}
function specialistTranscript(form) {
  const stage = form.dataset.agent;
  const transcript = form.closest('.specialist-conversation').querySelector('[data-specialist-transcript]');
  const chat = state.specialistChats[stage] ??= {turns:[], pending:null, suggested:null};
  const values = state.preferences?.values;
  const previous=new Set([...transcript.querySelectorAll('[data-message-key]')].map(node=>node.dataset.messageKey));
  const messages = chat.turns.map((turn,index) => renderMessage(stage,values,turn.role==='user'?formatReply(turn.text):`<div data-reply-prose>${formatReply(turn.text)}</div>`,{buyer:turn.role==='user',key:stage+'-intake-'+index}));
  const action = stage==='brief' ? 'Open a sourcing brief' : 'Open a sourcing task';
  if (chat.suggested && !chat.pending) {
    messages.push(`<div class="chat-actions"><button class="button button-secondary" type="submit" form="${form.id}"
      name="mode" value="case" data-use-chat-request formnovalidate>${action}</button></div>`);
  }
  if (chat.pending) {
    messages.push(renderMessage(stage,values,formatReply(chat.pending),{buyer:true}),renderPending('Replying…',stage,values));
  }
  transcript.hidden = !messages.length;
  transcript.innerHTML = messages.join('');
  transcript.scrollTop = transcript.scrollHeight;
  markMessageArrivals(transcript,previous);
  return chat;
}

function renderRecentResearchChats(page) {
  return page.conversations.map(thread=>`<button class="button button-secondary" type="button" data-research-resume="${escape(thread.id)}">${escape(thread.title)}</button>`).join('')+
    (page.next_before?`<button class="button button-secondary" type="button" data-research-more="${escape(page.next_before)}">Earlier chats</button>`:'');
}
function researchConversation(caseId=null) {
  return caseId ? state.current?.id===caseId ? state.current.specialist_chats?.research : null : researchDraftConversation;
}
function rememberResearchConversation(thread) {
  if(thread.case_id && state.current?.id===thread.case_id) {
    state.current.specialist_chats ??= {};
    state.current.specialist_chats.research=thread;
  } else if(!thread.case_id) researchDraftConversation=thread;
  try {
    const key='saqr.researchConversation:'+state.session.principal.id;
    if(thread.case_id) window.sessionStorage.removeItem(key);
    else window.sessionStorage.setItem(key,thread.id);
  } catch { /* Native Recent chats remains available without browser storage. */ }
}
async function restoreResearchConversation(root) {
  const epoch=++researchConversationLoad;
  try {
    let ident=researchDraftConversation?.id;
    if(!ident)try{ident=window.sessionStorage.getItem('saqr.researchConversation:'+state.session.principal.id);}catch{}
    if(ident) {
      const thread=await api.specialistConversation(ident);
      if(epoch!==researchConversationLoad||!root.isConnected)return;
      if(thread.case_id){await openCase(thread.case_id,'agent-research',false);return;}
      researchDraftConversation=thread;
      renderResearchIntakeTurns(root,null);
    }
    const recent=await api.specialistConversations();
    if(epoch!==researchConversationLoad||!root.isConnected)return;
    const slot=root.querySelector('[data-research-recent]');
    if(slot)slot.innerHTML=renderRecentResearchChats(recent)||'<p class="small-note">Your conversations are saved here from the first message.</p>';
  } catch(error) {
    if(epoch!==researchConversationLoad||!root.isConnected)return;
    const slot=root.querySelector('[data-research-recent]');
    if(slot)slot.textContent='Conversation history could not be loaded. '+error.message;
  }
}
// A buyer can chat between a question and its answer. Keep those exchanges
// beside the matching setup answer when the native results replace the setup.
function orderResearchClarifications(root, transcript, thread) {
  if (!thread?.case_id || !root.querySelectorAll) return;
  for (const old of root.querySelectorAll('[data-during-setup]')) old.remove();
  const messages=new Map([...transcript.querySelectorAll('[data-message-key]')].map(node=>[node.dataset.messageKey,node]));
  const answers=[...root.querySelectorAll('.buyer-message:is([data-message-key^="explore-intake-"],[data-message-key^="research-"])')];
  const between=[];
  for (const turn of thread.turns) {
    if (turn.case_context_id!==thread.case_id) continue;
    if (turn.intent==='sourcing' && turn.status==='local' && !turn.reply) {
      const index=answers.findIndex(node=>node.querySelector('.chat-bubble')?.textContent.trim()===turn.message.trim());
      if (index>=0) {
        const answer=answers.splice(0,index+1).at(-1);
        for (const node of between) {
          node.dataset.duringSetup='';
          answer.before(node);
        }
      }
      between.length=0;
    } else {
      for (const suffix of ['-buyer','-reply']) {
        const node=messages.get(turn.id+suffix);
        if (node) between.push(node);
      }
    }
  }
}

function renderResearchIntakeTurns(root, caseId) {
  const transcript = root?.querySelector('[data-research-intake-replies]');
  if (!transcript) return null;
  const thread=researchConversation(caseId), values=state.preferences?.values;
  const before=root.querySelector('[data-research-history="before"]');
  if(before)before.innerHTML=renderResearchHistory(thread,values,{phase:'before'});
  transcript.innerHTML=renderResearchHistory(thread,values,{phase:caseId?'after':'all',formId:caseId?'research-fresh-form':'agent-direct-form'});
  if(caseId)orderResearchClarifications(root,transcript,thread);
  return transcript;
}
function finishResearchReply(form, layout, caseId, result) {
  rememberResearchConversation(result.conversation);
  const scroll=layout.querySelector('.conversation-messages'),top=scroll.scrollTop;
  const follow=scroll.scrollHeight-scroll.scrollTop-scroll.clientHeight<64;
  const previous=new Set([...scroll.querySelectorAll('[data-message-key]')].map(node=>node.dataset.messageKey));
  const pending=layout.querySelector('[data-research-entry-pending]');if(pending)pending.hidden=true;
  renderResearchIntakeTurns(layout,caseId);
  scroll.scrollTop=follow?scroll.scrollHeight:top;
  markMessageArrivals(scroll,previous);
  form.querySelector('.form-error').hidden=true;
  const field=form.elements.message||form.elements.description;
  markComposerUnsaved(form);sizeChatInput(field);
  if(form.contains(document.activeElement)||document.activeElement===document.body)field.focus({preventScroll:true});
}

function researchIndicator(root, phase, label) {
  const node=root?.querySelector?.('[data-research-progress]');
  if(!node?.dataset)return ()=>{};
  const previous=[node.dataset.phase,node.textContent];
  node.dataset.phase=phase;
  node.textContent=label;
  return ()=>{
    if(node.isConnected && node.textContent===label) {
      node.dataset.phase=previous[0];node.textContent=previous[1];
    }
  };
}

async function startResearchRequest(form, button, message, files=[]) {
  if(state.busy)return;
  researchConversationLoad+=1;
  const caseId=form.id==='research-fresh-form'?state.current.id:null;
  const layout=form.closest('.explore-chat-layout'), record=caseId?state.current:null;
  // On short desktops centring the input can tuck the status under Command.
  // Only move the page on send, and only if the whole chat still fits.
  const box=layout?.querySelector('.research-conversation')?.getBoundingClientRect?.();
  if (box) {
    const top=($('workspace-header')?.getBoundingClientRect().bottom||0)+8;
    if (box.top<top && box.height+top<=window.innerHeight)
      window.scrollBy({top:box.top-top,behavior:'instant'});
  }
  let thread=researchConversation(caseId);
  const confirmed=button?.value==='confirm-research-topic'?thread?.turns.at(-1):null;
  if(button?.value==='confirm-research-topic'&&!confirmed)return;
  // Keep the exact buyer wording. The native workflow owns scope and search authority.
  let goal=confirmed?.message|| (!state.health?.model_configured&&researchRequestGoal(message)?message:'');
  if(!goal) {
    await mutation(button,form,async()=>{
      const pending=layout.querySelector('[data-research-entry-pending]');
      const draft=takeChatDraft(form,message);markComposerUnsaved(form);
      const restoreStage=researchIndicator(layout,'working','Reading your message');
      pending.innerHTML=renderMessage('research',state.preferences?.values,formatReply(message),{buyer:true})+renderPending('Replying…','research',state.preferences?.values);
      pending.hidden=false;
      const pane=layout.querySelector('.conversation-messages');pane.scrollTop=pane.scrollHeight;
      try {
        if(form.dataset.chatMessage!==message){form.dataset.chatMessage=message;form.dataset.chatRequest=crypto.randomUUID();}
        const result=await api.specialistMessage({capability:'research',message,
          conversation_id:thread?.id||null,case_id:caseId,request_key:form.dataset.chatRequest,
          terms_confirmed:true,use_model:state.health?.model_configured===true});
        if(form.isConnected){
          if(result.intent==='sourcing'&&!result.research_setup){
            rememberResearchConversation(result.conversation);
            thread=result.conversation;
            goal=message;
          } else finishResearchReply(form,layout,caseId,result);
          delete form.dataset.chatRequest;delete form.dataset.chatMessage;
        }
        if(result.research_setup&&caseId){await checkSavedResearch(caseId,result.research_setup);await refreshCurrent({deferCaseList:true});}
      } catch(error) {
        if(error.conversation&&form.isConnected){
          finishResearchReply(form,layout,caseId,error);
          if(caseId)await refreshCurrent({deferCaseList:true});
        }else restoreChatDraft(draft,form);
        if(/case operating budget|approved specialist chat limit/i.test(error.message))error.message='AI reply paused. Review the operating allowance in Working limits on the right. Your message is saved.';
        throw error;
      } finally {restoreStage();pending.hidden=true;pending.replaceChildren();}
    },{conversation:true});
    if(!goal)return;
  }
  if(caseId) {
    await mutation(button,form,async()=>{
      const pending=layout.querySelector('[data-research-entry-pending]'),draft=takeChatDraft(form,goal);
      markComposerUnsaved(form);
      const restoreStage=researchIndicator(layout,'working','Preparing your search');
      pending.innerHTML=renderMessage('research',state.preferences?.values,formatReply(goal),{buyer:true})+renderPending('Preparing your search…','research',state.preferences?.values);pending.hidden=false;
      const pane=layout.querySelector('.conversation-messages');pane.scrollTop=pane.scrollHeight;
      try {
      if(record.research_chat) {
        const setup=await api.replyToResearchChat(caseId,{message:goal});
        await checkSavedResearch(caseId,setup);
      } else {
        const saved=record.research?.state;
        await api.prepareResearch(caseId,{message:goal,region_suggestion:'',
          max_requests:saved?.limits?.max_requests??20,minutes:saved?.initial_minutes??30,request_key:crypto.randomUUID()});
      }
      await refreshCurrent({deferCaseList:true});
      }catch(error){restoreChatDraft(draft,form);throw error;}
      finally{restoreStage();pending.hidden=true;pending.replaceChildren();}
    },{conversation:true});
    return;
  }
  let savedCaseId;
  const field=form.elements.message||form.elements.description;
  const nextDraft=field?.value&&field.value!==message?field.value:'';
  await mutation(button,form,async()=>{
    if(goal.length>4000)throw new Error('Keep your research request under 4,000 characters.');
    const viewport=researchViewport(layout),pending=layout.querySelector('[data-research-entry-pending]');
    const draft=takeChatDraft(form,goal);markComposerUnsaved(form);
    const restoreStage=researchIndicator(layout,'working','Preparing your search');
    pending.innerHTML=renderMessage('research',state.preferences?.values,formatReply(goal),{buyer:true})+renderPending('Preparing your search…','research',state.preferences?.values);
    pending.hidden=false;
    const pane=layout.querySelector('.conversation-messages');pane.scrollTop=pane.scrollHeight;
    try {
      await goalFirst.start(goal,files,'research','specialist_task','specialist',id=>{
        savedCaseId=id;state.researchHandoff={id,...viewport};
      },{retain_conversation:true,...(thread?.id?{conversation_id:thread.id}:{})});
      if(savedCaseId){researchDraftConversation=null;try{window.sessionStorage.removeItem('saqr.researchConversation:'+state.session.principal.id);}catch{}}
      if(form.id==='agent-direct-form'&&state.page==='case')delete state.agentStartDrafts.research;
      if(nextDraft&&savedCaseId===state.current?.id){
        const next=document.querySelector('#research-fresh-form textarea');
        if(next&&!next.value){next.value=nextDraft;markComposerUnsaved(next.form);sizeChatInput(next);}
      }
    } catch(error){
      if(!savedCaseId){restoreChatDraft(draft,form);renderResearchIntakeTurns(layout,null);}
      throw error;
    }
    finally {restoreStage();pending.hidden=true;pending.replaceChildren();}
  });
  if(form.isConnected)(form.elements.message||form.elements.description)?.focus({preventScroll:true});
  else if(savedCaseId&&state.current?.id===savedCaseId&&state.tab==='agent-research'&&document.activeElement===document.body)focusResearchComposer();
}

async function specialistIntake(form, button, message, files=[]) {
  if (state.busy) return;
  const stage = form.dataset.agent;
  const chat = specialistTranscript(form);
  if (button?.value === 'case') {
    const description = button.hasAttribute('data-use-chat-request') ? chat.suggested : message;
    return mutation(button, form, async () => {
      if (!description || description.length < 10) throw new Error('Describe what you want to work on first.');
      await goalFirst.start(description,files,stage,stage==='brief'?'brief_only':'specialist_task','specialist');
      chat.suggested = null;
    });
  }
  await mutation(button, form, async () => {
    if (message.length > 1200) throw new Error('AI chat accepts up to 1,200 characters per message. You can save a longer request as a task.');
    const draft=takeChatDraft(form,message);
    chat.pending = message;
    specialistTranscript(form);
    try {
      const result = await api.specialistMessage({
        capability:stage, message, history:chat.turns.slice(-4), request_key:crypto.randomUUID(), terms_confirmed:true,
      });
      chat.turns.push({role:'user',text:message},{role:'assistant',text:result.reply});
      chat.suggested = result.intent === 'sourcing' && message.length>=10 ? message : null;
    } catch(error){restoreChatDraft(draft,form);throw error;}
    finally {
      chat.pending = null;
      if (form.isConnected) specialistTranscript(form);
    }
  });
  if (form.isConnected) (form.elements.message || form.elements.description)?.focus();
}

async function startAgentTask(form,button) {
  const values=new FormData(form);
  if (form.dataset.researchEntry !== undefined) {
    return startResearchRequest(form,button,String(values.get('description')||'').trim(),[...(form.elements?.files?.files||[])]);
  }
  if (form.dataset.specialistEntry !== undefined) {
    return specialistIntake(form, button, String(values.get('description')||'').trim(), [...(form.elements?.files?.files||[])]);
  }
  if(state.busy)return;state.busy=true;button.disabled=true;
  const message=String(values.get('description')||'').trim(),stage=form.dataset.agent;
  if(state.health?.goal_first_entry){
    const files=[...(form.elements?.files?.files||[])];
    return goalFirst.start(message,files,stage,stage==='brief'?'brief_only':'specialist_task','specialist')
      .catch(error=>showError(error,form.isConnected?form:$('tab-content')))
      .finally(()=>{setGoalBusy(false);if(button.isConnected)button.disabled=false;});
  }
  let createdId=null,firstRequestKey=null;
  return api.createCase({title:String(values.get('title')||'').trim()||message.slice(0,100),auto_title:!String(values.get('title')||'').trim(),description:message,entry_agent:ownerOf(stage),entry_capability:stage,category:'Unclassified purchasing need',jurisdiction:String(values.get('jurisdiction')||'').trim()||'Unconfirmed',language:'en',requirements:[],unresolved_questions:['Confirm purchasing requirements before conclusions about supplier fit.'],mandate:{allowed_actions:['compare_offers','draft_rfq'],allowed_recipients:[],max_follow_ups:0,max_negotiation_rounds:0,purchase_authority:false},completion:{minimum_qualified_suppliers:1,minimum_comparable_quotes:1}})
    .then(async created=>{
      createdId=created.id;
      delete state.agentStartDrafts[stage]; form.reset();
      await openCase(created.id,`agent-${stage}`,false);
      const readiness=stage==='research'?state.current.research_assistance:state.current.ai_assistance;
      if(readiness?.can_send!==true){
        const composer=$(stage==='research'?'research-prepare-form':'agent-conversation-form');
        if(composer){composer.elements.message.value=message;adoptComposerDraft(composer,state.dirty||composerOtherEdits(composer));sizeChatInput(composer.elements.message);}
        toast('Task saved. Review AI setup before sending; your wording is kept.');return;
      }
      firstRequestKey=crypto.randomUUID();
      toast('Task saved. Preparing the first reply…');
      if(stage==='research') {
        if(state.health?.model_configured)showResearchPending('Interpreting your research request',message);
        $('research-prepare-form')?.querySelectorAll('button,input,textarea').forEach(node=>node.disabled=true);
        await api.prepareResearch(created.id,{message,region_suggestion:'',max_requests:12,minutes:5,request_key:firstRequestKey});
      } else {
        state.current.agent_conversations=[...(state.current.agent_conversations||[]),{agent:stage,message,status:'pending',created_at:new Date().toISOString()}];renderCase();
        await api.converse(created.id,stage,{message,request_key:firstRequestKey});
      }
      await refreshCurrent();toast('Conversation saved. Review suggestions and use the agent tools when needed.');
    })
    .catch(async error=>{
      if(createdId&&state.current?.id===createdId&&state.page==='case'){
        await refreshCurrent().catch(()=>{});
        const composer=$(stage==='research'?'research-prepare-form':'agent-conversation-form');
        if(composer){composer.elements.message.value=message;adoptComposerDraft(composer,state.dirty||composerOtherEdits(composer));if(firstRequestKey)composer.dataset.requestKey=firstRequestKey;sizeChatInput(composer.elements.message);}
      }
      showError(error,form.isConnected?form:null);
    }).finally(()=>{state.busy=false;clearResearchPending();if(button.isConnected)button.disabled=false;});
}
function toggleAgentStart(stage) {
  const slot=$('agent-new-conversation-slot'),panel=$('command-agent-panel');
  if(!slot||stage!==state.deskAgent||inlineAgentCase())return;
  if(!$('agent-start-message')&&!canNavigate())return;
  saveAgentStartDraft();const fromCases=state.agentEntry==='cases';
  state.agentEntry='new';
  if(fromCases)renderDeskAgent();
  else {
    panel.dataset.entry='new';slot.hidden=false;
    if(!$('agent-start-message'))slot.innerHTML=renderAgentNewConversation(stage,{
      goalEntry:state.health?.goal_first_entry===true,
      allowAttachments:state.health?.goal_first_entry===true&&!state.health?.local_fixture_intake,
    });
  }
  restoreAgentStartDraft();updateUrl('push');
  $('agent-start-message')?.focus({preventScroll:true});
}
async function toggleAgentPicker(stage) {
  if(stage!==state.deskAgent)return;
  return openAgentConversations(stage,{entry:'cases'});
}
function syncAgentCanvas() {
  syncSourcingEntry();
  const desk=$('desk-workspace');
  const expanded=state.deskMode==='recorded'&&AGENTS.some(agent=>agent.stage===state.deskAgent)&&!state.agentRosterVisible;
  const frame=desk.querySelector('.agent-orbit-viewport');
  if(frame){
    frame.dataset.agentView=frame.dataset.agentLayout==='persistent'?'roster':expanded?'workspace':'roster';
    if(frame.dataset.agentLayout==='persistent'&&$('command-agent-panel'))$('command-agent-panel').hidden=!expanded;
    if(!frame.dataset.agentMotion)layoutAgentOrbit(frame);
  }
  for(const button of desk.querySelectorAll('.staff-badge [data-desk-agent]')) {
    const selected=ownerOf(button.dataset.deskAgent)===ownerOf(state.deskAgent);
    const name=AGENTS.find(agent=>agent.stage===button.dataset.deskAgent).name;
    button.setAttribute('aria-current',String(selected&&expanded));
    const persistent=frame?.dataset.agentLayout==='persistent';
    button.setAttribute('aria-label',`${selected?(expanded?(persistent?'Close':'Current'):'Resume'):'Open'} ${name} workspace`);
    if(persistent)button.setAttribute('aria-expanded',String(selected&&expanded));
  }
}
async function showAgentRoster() {
  const epoch=state.openEpoch;
  const transition=await foldAgentWorkspace();
  if(epoch!==state.openEpoch){transition?.cancel();return;}
  state.agentRosterVisible=true;transition?.cancel();syncAgentCanvas();
  const desk=$('desk-workspace');
  $('agent-roster-heading')?.focus({preventScroll:true});
  if(!transition){
    const persistent=desk.querySelector('.agent-orbit-viewport')?.dataset?.agentLayout==='persistent';
    const overview=desk.querySelector(persistent?'.command-entry':'.command-specialists');
    if(!persistent||overview?.getBoundingClientRect().top<($('workspace-header')?.getBoundingClientRect().bottom||0))overview?.scrollIntoView({block:'start',behavior:motionIsReduced()?'auto':'smooth'});
  }
}
async function openAgentConversations(stage,{reveal=false,entry='lobby',resetDraft=false}={}) {
  if(!canNavigate())return;
  const viewport = stage==='research'&&stage===state.deskAgent&&entry==='new' ? researchViewport() : null;
  saveAgentStartDraft();if(resetDraft)delete state.agentStartDrafts[stage];const epoch=++state.openEpoch;
  const transition=stage!==state.deskAgent?await foldAgentWorkspace({target:stage}):null;
  try {
    if(epoch!==state.openEpoch)return;
    if(entry==='cases')state.deskMode='recorded';
    state.deskAgent=stage;state.agentEntry=entry;state.agentRosterVisible=false;state.agentBadgeDetail=null;
    state.current=null;state.supplier=null;state.dirty=false;
    showPage('desk');renderDeskAgent();updateUrl('push');await transition?.open();
    if(epoch!==state.openEpoch)return;
    if(viewport){
      const pane=$('entry-research-work-scroll');
      if(pane&&viewport.section)openWorkSection(pane,'entry-'+viewport.section,{focus:false});
      focusResearchComposer(viewport);
    }else focusAgentWorkspace({reveal:reveal&&!transition});
  } finally {transition?.cancel();}
}
async function collapseAgentWorkspace() {
  if(!canNavigate())return;
  saveAgentStartDraft();
  const epoch=++state.openEpoch;
  const transition=await foldAgentWorkspace();
  if(epoch!==state.openEpoch){transition?.cancel();return;}
  state.deskAgent='all';state.agentEntry='lobby';state.agentRosterVisible=false;state.agentBadgeDetail=null;
  state.current=null;state.supplier=null;state.dirty=false;
  try {showPage('desk');renderDeskAgent();updateUrl('push');}finally{transition?.cancel();}
  const searchActive=$('desk-workspace').querySelector('.command-home')?.dataset.searchActive==='true';
  const focusTarget=searchActive?$('command-search-input'):$('agent-roster-heading');
  focusTarget?.focus({preventScroll:true});
  const persistent=$('desk-workspace').querySelector('.agent-orbit-viewport')?.dataset?.agentLayout==='persistent';
  const section=searchActive?$('command-saved-search'):$('desk-workspace').querySelector(persistent?'.command-entry':'.command-specialists');
  if((!transition||searchActive)&&(!persistent||searchActive||section?.getBoundingClientRect().top<($('workspace-header')?.getBoundingClientRect().bottom||0)))section?.scrollIntoView({block:'start',behavior:motionIsReduced()?'auto':'smooth'});
}
async function foldAgentWorkspace({target=null}={}) {
  const frame=$('desk-workspace')?.querySelector('.agent-orbit-viewport');
  const panel=$('command-agent-panel');
  if(!frame||!['workspace','roster'].includes(frame.dataset.agentView)||!panel?.animate||!frame.animate||motionIsReduced())return;
  const persistent=frame.dataset.agentLayout==='persistent';
  const board=frame.querySelector('.agent-orbit');
  const nodes=[...frame.querySelectorAll('.orbit-node')];
  const layer=board.querySelector('.orbit-layer');
  const feedback=frame.querySelector('.hub-transition-feedback');
  const label=feedback?.querySelector('.hub-transition-label');
  // Announce outside the inert canvas so assistive technology receives the status.
  const announcement=$('agent-transition-announcement');
  const destination=AGENTS.find(agent=>agent.stage===target);
  const openingLines={
    lead:'Let’s turn your need into a plan.',
    supplier_intelligence:'Let’s find you a supplier.',
    commercial_intelligence:'Let’s find you the best value.',
    supplier_engagement:'Let’s work toward a better deal.',
  };
  const opening=destination?openingLines[ownerOf(destination.stage)]:'Returning to all agents…';
  const animations=[];
  const previousAgent=(persistent?!panel.hidden:frame.dataset.agentView==='workspace')?(ownerOf(state.deskAgent)==='supplier_intelligence'?'research':state.deskAgent):null;
  target=ownerOf(target)==='supplier_intelligence'?'research':target;
  const overflow=frame.style.overflow,layerLeft=layer?.style.left,layerTop=layer?.style.top;
  let networkFrame=0;
  const capture=()=>({height:frame.getBoundingClientRect().height,rects:nodes.map(node=>node.getBoundingClientRect()),network:captureAgentNetwork(frame)});
  const play=(node,frames,options)=>{
    const speed=persistent?.7:1;
    const animation=node.animate(frames,{...options,duration:options.duration*speed,...(options.delay===undefined?{}:{delay:options.delay*speed})});animations.push(animation);return animation.finished;
  };
  const clear=()=>{cancelAnimationFrame(networkFrame);networkFrame=0;for(const animation of animations.splice(0))animation.cancel();};
  const release=()=>{
    clear();frame.inert=false;frame.style.overflow=overflow;delete frame.dataset.agentMotion;delete frame.dataset.transferAgent;delete frame.dataset.agentTransfer;delete frame.dataset.transferDestination;delete frame.dataset.transferSource;
    frame.ariaBusy='false';
    if(feedback){feedback.hidden=true;feedback.style.removeProperty('--opening-color');}
    if(label)label.textContent='';
    if(announcement)announcement.textContent='';
    if(layer){layer.style.left=layerLeft;layer.style.top=layerTop;}
    syncAgentCanvas();
  };
  const move=(from,duration,opening=false)=>{
    // Measure the destination after adapting to its own column width.
    layoutAgentOrbit(frame);
    const ease='cubic-bezier(.22,1,.36,1)';
    const style=getComputedStyle(frame);
    const inset=['paddingTop','paddingBottom','borderTopWidth','borderBottomWidth'].reduce((sum,key)=>sum+(parseFloat(style[key])||0),0);
    const targetNetwork=captureAgentNetwork(frame);
    const started=performance.now();
    const track=now=>{const progress=Math.min(1,(now-started)/duration);syncAgentNetwork(frame,{from:from.network,to:targetNetwork,progress:1-Math.pow(1-progress,3)});if(progress<1)networkFrame=requestAnimationFrame(track);};
    const waits=[play(frame,[{height:`${from.height-inset}px`},{height:`${frame.getBoundingClientRect().height-inset}px`}],{duration,easing:ease,fill:'both'})];
    const arrivals=[];
    nodes.forEach((node,i)=>{
      const next=node.getBoundingClientRect(),previous=from.rects[i];
      const zoom=parseFloat(getComputedStyle(node.parentElement).zoom)||1;
      // Positions are measured in screen pixels; transforms use the destination grid's scale.
      const x=(previous.left-next.left)/zoom,y=(previous.top-next.top)/zoom,sx=previous.width/next.width,sy=previous.height/next.height;
      // Lift, glide along the two axes, then settle into the slot in a short cascade.
      const lift=8/zoom,settle=4/zoom,glide='cubic-bezier(.4,0,.2,1)';
      const raised=`drop-shadow(0 ${8/zoom}px ${7/zoom}px color-mix(in srgb,var(--ink) 14%,transparent))`;
      const keyframes=opening?[
        {transform:`translate(${x}px,${y}px) scale(${sx},${sy})`,filter:'none',offset:0},
        {transform:`translate(${x}px,${y-lift}px) scale(1,1)`,filter:raised,offset:.16,easing:glide},
        {transform:`translate(0,${y-lift}px) scale(1,1)`,filter:raised,offset:.52,easing:glide},
        {transform:`translate(0,${-settle}px) scale(1,1)`,filter:raised,offset:.82},
        {transform:`translate(0,${1/zoom}px) scale(1,1)`,filter:'none',offset:.92},
        {transform:'none',filter:'none',offset:1},
      ]:[
        {transform:`translate(${x}px,${y}px) scale(${sx},${sy})`,filter:'none',offset:0},
        {transform:`translate(${x}px,${y-lift}px) scale(${sx},${sy})`,filter:raised,offset:.16,easing:glide},
        {transform:`translate(${x}px,${-lift}px) scale(${sx},${sy})`,filter:raised,offset:.48,easing:glide},
        {transform:`translate(0,${-lift}px) scale(1,1)`,filter:raised,offset:.78},
        {transform:`translate(0,${2/zoom}px) scale(1,1)`,filter:'none',offset:.9},
        {transform:'none',filter:'none',offset:1},
      ];
      const delay=opening?i*90:(i===0?180:(i-1)*60);
      const tileDuration=duration-(opening?270:180);
      arrivals.push(delay+tileDuration);
      waits.push(play(node,keyframes.map(keyframe=>({transformOrigin:'0 0',easing:ease,...keyframe})),{duration:tileDuration,delay,easing:'linear',fill:'both'}));
    });
    if(opening){
      // The sheet appears halfway through travel; each docking tile completes
      // the next quarter of both perimeter strokes on this same timeline.
      const delay=duration/2,drawDuration=duration-delay;
      const beats=arrivals.sort((a,b)=>a-b).map((arrival,i)=>({
        offset:(arrival-delay)/drawDuration,strokeDashoffset:1-(i+1)/arrivals.length,
        strokeWidth:i===arrivals.length-1?1:1.25,opacity:i===arrivals.length-1?.58:.75,
        filter:i===arrivals.length-1?'none':'drop-shadow(0 0 .8px currentColor)',easing:ease,
      }));
      for(const stroke of $('command-agent-panel')?.querySelectorAll?.('.agent-panel-outline-light')||[]){
        waits.push(play(stroke,[{offset:0,strokeDashoffset:1,strokeWidth:1.25,opacity:.7,filter:'drop-shadow(0 0 .6px currentColor)',easing:ease},...beats],{duration:drawDuration,delay,easing:'linear',fill:'both'}));
      }
    }
    track(started);
    return Promise.all(waits);
  };
  const transfer=async()=>{
    const route=stage=>board.querySelector(`.orbit-route[data-role="${ROLE_ROSTER.map(role=>role.stage).indexOf(ownerOf(stage)==='supplier_intelligence'?'research':stage)+1}"]`);
    const illuminate=(stage,entering)=>{
      const branch=route(stage);
      const waits=[...(branch?.querySelectorAll?.('path.connection-light')||[])].map(line=>{
        const length=Math.max(1,line.getTotalLength()),dash=`${length} ${length}`;
        const start=entering?length:0,end=entering?0:length;
        // A single colored stroke retracts toward the seal or extends to the badge.
        // The grey route stays in place; no glow or separate object travels over it.
        return play(line,[
          {strokeDasharray:dash,strokeDashoffset:start,strokeWidth:2.4,opacity:entering?0:1},
          {strokeDasharray:dash,strokeDashoffset:start+(end-start)*.12,strokeWidth:2.4,opacity:1,offset:.12},
          {strokeDasharray:dash,strokeDashoffset:start+(end-start)*.65,strokeWidth:2.8,opacity:1,offset:.65},
          {strokeDasharray:dash,strokeDashoffset:end,strokeWidth:2.2,opacity:entering?1:0},
        ],{duration:880,easing:'linear',fill:'both'});
      });
      const port=branch?.querySelector?.('.port');
      if(port)waits.push(play(port,[
        {opacity:entering?.25:1,strokeWidth:1.1,fill:entering?'var(--orbit-paper)':'var(--route-color)'},
        {opacity:1,strokeWidth:2.4,fill:'var(--route-color)',offset:.5},
        {opacity:entering?1:.25,strokeWidth:1.1,fill:entering?'var(--route-color)':'var(--orbit-paper)'},
      ],{duration:224,delay:entering?656:0,easing:'ease-in-out',fill:'both'}));
      return Promise.all(waits);
    };
    if(previousAgent){frame.dataset.agentTransfer='inward';await illuminate(previousAgent,false);}
    frame.dataset.agentTransfer='center';frame.dataset.transferAgent='none';focusAgentNetwork(frame,null);
    const ring=feedback?.querySelector('.hub-transition-ring');
    if(ring)await play(ring,[{opacity:.7},{opacity:1,offset:.5},{opacity:.7}],{duration:192,easing:'ease-in-out',fill:'both'});
    if(target){frame.dataset.agentTransfer='outward';frame.dataset.transferAgent=target;focusAgentNetwork(frame,target);await illuminate(target,true);}
  };
  const scrollTarget=frame.closest?.('.command-entry')||frame;
  const bounds=scrollTarget.getBoundingClientRect(),headerBottom=$('workspace-header')?.getBoundingClientRect().bottom||0;
  if(!persistent&&(bounds.top<headerBottom||bounds.top>window.innerHeight/2))scrollTarget.scrollIntoView({block:'start',behavior:'smooth'});
  frame.inert=true;if(!persistent)frame.style.overflow='hidden';frame.dataset.agentMotion='closing';frame.dataset.transferAgent=previousAgent||'none';frame.dataset.transferSource=previousAgent||'none';frame.dataset.transferDestination=target||'none';focusAgentNetwork(frame,previousAgent);
  frame.ariaBusy='true';
  if(feedback){feedback.style.setProperty('--opening-color',`var(--role-${target||previousAgent})`);feedback.hidden=false;}
  if(label)label.textContent=opening;
  if(announcement)announcement.textContent=opening;
  syncAgentNetwork(frame);
  try {
    if(persistent){
      // Retain the authored board. Its route, falcon and sheet cues share the
      // original handoff lifecycle, at 70% timing, without folding the cards.
      if(previousAgent)await play(panel,[{opacity:1},{opacity:0}],{duration:360,easing:'ease-out',fill:'both'});
      frame.dataset.agentMotion='returning';await transfer();
      return {cancel:release,async open(){
        clear();frame.dataset.agentMotion='opening';
        try{
          if(motionIsReduced())return;
          const incoming=$('command-agent-panel');
          layoutAgentOrbit(frame);
          const waits=[play(incoming,[{opacity:0,transform:'translateY(8px)'},{opacity:1,transform:'none'}],{duration:1000,easing:'cubic-bezier(.16,1,.3,1)',fill:'both'})];
          for(const stroke of incoming.querySelectorAll('.agent-panel-outline-light'))waits.push(play(stroke,[{strokeDashoffset:1,opacity:.7},{strokeDashoffset:0,opacity:.58}],{duration:1000,easing:'cubic-bezier(.22,1,.36,1)',fill:'both'}));
          if(feedback)waits.push(play(feedback,[{opacity:1},{opacity:0}],{duration:140,delay:860,easing:'ease-out',fill:'both'}));
          await Promise.all(waits);
        }catch{
          // A cancelled visual cue must leave the selected case usable.
        }finally{release();}
      }};
    }
    if(frame.dataset.agentView==='workspace') {
      await play(panel,[{opacity:1,transform:'translate(0,0)',clipPath:'inset(0)'},{opacity:0,transform:'translate(-16px,-4px)',clipPath:'inset(0 0 8% 0)'}],{duration:360,easing:'cubic-bezier(.4,0,.2,1)',fill:'both'});
      const compact=capture();
      frame.dataset.agentView='roster';frame.dataset.agentMotion='returning';
      syncAgentNetwork(frame);
      const returning=move(compact,900);
      const seal=layer?play(layer,[{opacity:0},{opacity:1,offset:.72},{opacity:1}],{duration:900,easing:'ease-in-out',fill:'both'}):Promise.resolve();
      await Promise.all([returning,seal]);
      // Finish the board movement before measuring and illuminating its stable routes.
      syncAgentNetwork(frame);await transfer();
    } else {frame.dataset.agentMotion='returning';syncAgentNetwork(frame);await transfer();}
    const roster=capture();
    return {
      cancel:release,
      async open() {
        clear();frame.dataset.agentMotion='opening';
        try {
          if(motionIsReduced())return;
          const incoming=$('command-agent-panel');
          if(layer){const box=board.getBoundingClientRect(),outer=frame.getBoundingClientRect();layer.style.left=`${outer.left+(frame.clientLeft||0)-box.left}px`;layer.style.top=`${outer.top+(frame.clientTop||0)-box.top}px`;}
          const fadingSeal=layer?play(layer,[{opacity:1},{opacity:0}],{duration:440,easing:'ease-in-out',fill:'both'}):Promise.resolve();
          const network=board.querySelector('.orbit-network');
          const fadingNetwork=network?play(network,[{opacity:1},{opacity:0}],{duration:440,easing:'ease-in-out',fill:'both'}):Promise.resolve();
          const duration=1000,revealDelay=duration/2;
          const moving=move(roster,duration,true);
          const revealing=play(incoming,[{opacity:0,transform:'translate(24px,8px)',clipPath:'inset(0 0 6% 0)'},{opacity:1,transform:'translate(0,0)',clipPath:'inset(0)'}],{duration:duration-revealDelay,delay:revealDelay,easing:'cubic-bezier(.16,1,.3,1)',fill:'both'});
          const finishing=feedback?play(feedback,[{opacity:1},{opacity:0}],{duration:140,delay:duration-140,easing:'ease-out',fill:'both'}):Promise.resolve();
          await Promise.all([moving,revealing,fadingSeal,fadingNetwork,finishing]);
        } catch {
          // Interrupted motion leaves the newly selected workspace usable.
        } finally {release();}
      },
    };
  } catch {
    // Visual interruption must not block navigation or leave the canvas inert.
    release();
  }
}
async function activateAgentWorkspace(stage,source) {
  if(stage==='all')return collapseAgentWorkspace();
  // An open case keeps its context when another specialist is selected.
  const retainedCase=inlineAgentCase()&&$('desk-workspace')?.querySelector('.agent-orbit-viewport')?.dataset?.agentLayout==='persistent';
  if(source==='badge'&&state.deskMode==='recorded'&&(!state.agentRosterVisible||retainedCase)&&AGENTS.some(agent=>agent.stage===state.deskAgent))source='strip';
  // Role cards toggle the current workspace; capability tabs select their tool.
  if(stage===state.deskAgent||(source!=='switcher'&&ownerOf(stage)===ownerOf(state.deskAgent))) {
    if(!state.agentRosterVisible&&source==='strip'&&$('desk-workspace')?.querySelector('.agent-orbit-viewport')?.dataset.agentLayout==='persistent')return showAgentRoster();
    if(state.agentRosterVisible){const transition=await foldAgentWorkspace({target:stage});try{state.agentRosterVisible=false;syncAgentCanvas();await transition?.open();focusAgentWorkspace({reveal:!transition&&$('desk-workspace')?.querySelector('.agent-orbit-viewport')?.dataset.agentLayout!=='persistent'});}finally{transition?.cancel();}return;}
    if(source==='map')focusAgentWorkspace({reveal:true});
    return;
  }
  if(source==='badge')return openAgentConversations(stage,{reveal:$('desk-workspace')?.querySelector('.agent-orbit-viewport')?.dataset.agentLayout!=='persistent'});
  if(inlineAgentCase())return openCase(state.current.id,`agent-${stage}`).catch(showError);
  if(!canNavigate())return;
  saveAgentStartDraft();const epoch=++state.openEpoch;
  const transition=source==='strip'?await foldAgentWorkspace({target:stage}):null;
  try {
    if(epoch!==state.openEpoch)return;
    state.deskAgent=stage;state.agentEntry='lobby';state.agentRosterVisible=false;
    if(state.deskMode==='recorded')renderDeskAgent();else renderDesk();
    updateUrl('push');await transition?.open();
    if(epoch!==state.openEpoch)return;
    focusAgentWorkspace({reveal:source==='map'});
  } finally {transition?.cancel();}
}
function filterAgentConversations(input) {
  if(!input)return;
  const picker=input.id==='agent-existing-case-search';
  if(!picker)state.agentConversationQueries[state.deskAgent]=input.value;
  const query=input.value.trim().toLowerCase();
  const host=input.closest(picker?'.agent-case-picker':'.agent-conversation-lobby');
  let matches=0;
  host.querySelectorAll(picker?'.agent-conversation-group':'.agent-saved-cases>.agent-conversation-group').forEach(group=>{
    let found=0;
    group.querySelectorAll('[data-conversation-title]').forEach(row=>{
      const matching=row.dataset.conversationTitle.toLowerCase().includes(query);
      row.hidden=!matching;
      if(matching)found++;
    });
    matches+=found;
    group.hidden=Boolean(query)&&!found;
  });
  host.querySelector(picker?'#agent-picker-no-match':'#agent-conversation-no-match').hidden=!query||matches>0;
}
function updateResearchPanel(panel, next) {
  panel.dataset.entry=next.dataset.entry;
  for (const selector of ['.agent-lobby-head','.agent-lobby-sheet']) {
    const current=panel.querySelector(selector);
    const replacement=next.querySelector(selector);
    if (!current.isEqualNode(replacement)) current.replaceChildren(...replacement.childNodes);
  }
}
function renderDeskAgent() {
  const panel=$('command-agent-panel');
  if(!panel){renderDesk();return;}
  parkSourcingEntry();
  saveAgentStartDraft();
  // Move the existing case node before replacing the panel so its listeners survive.
  $("workspace-content").append($("case-workspace"));
  const caseOpen = inlineAgentCase();
  const markup=renderAgentPanel(state.cases,state.deskAgent,state.preferences?.values,caseOpen,state.agentEntry,caseOpen?agentCaseHealth(state.deskAgent):state.health);
  if(panel.dataset.agentStage==='research'&&state.deskAgent==='research'){
    const template=document.createElement('template');
    template.innerHTML=markup;
    updateResearchPanel(panel,template.content.firstElementChild);
  }else panel.outerHTML=markup;
  syncAgentCanvas();
  $("desk-workspace").querySelector(".command-home").dataset.selectedAgent = state.deskAgent;
  $("desk-workspace").querySelector(".command-specialists").dataset.focusAgent = state.deskAgent;
  $("desk-workspace").querySelector(".command-home").dataset.searchActive=String(sharedSearchVisible() && getSavedSearch().active());
  document.documentElement.dataset.researchFocus = String(state.deskAgent === "research");
  document.documentElement.dataset.agentFocus = String(AGENTS.some(agent=>agent.stage===state.deskAgent));
  restoreAgentStartDraft(); mountAgentCase(); renderBadgeDetails(); renderNavigation(); updateWorkspaceHeader();
  if (sharedSearchVisible() && getSavedSearch().active()) getSavedSearch().submit();
}
function openDeskCases() {
  if (state.deskMode !== "scenario") return openPortfolio("cases",true,{
    dataClass:state.portfolioDataClass,query:'',region:'',stage:'',state:'',
  }).catch(showError);
  if (!canNavigate()) return;
  state.filter = "All"; state.deskRegion = "all"; state.deskAgent = "all";
  renderDesk(); updateUrl("replace");
  const heading = $("desk-workspace").querySelector('[data-command-section="cases"] > .record-section-heading');
  heading?.focus({preventScroll:true});
  heading?.scrollIntoView({block:"start",behavior:motionIsReduced()?"instant":"smooth"});
}
function renderDesk({ playFalcon = false } = {}) {
  updateWorkspaceHeader();
  const researchView=inlineAgentCase() && ($('research-conversation-scroll')||$('agent-conversation-scroll')) ? captureView() : null;
  const panel=$('command-agent-panel');
  const researchPanel=panel?.dataset.agentStage==='research'&&state.deskAgent==='research'?panel:null;
  const desk = $("desk-workspace");
  mapExperience ||= createMapExperience({
    readSize: () => readPreference("saqr.commandMapSize"),
    saveSize: value => savePreference("saqr.commandMapSize", value),
  });
  const flightPlaying = mapExperience.prepareFlight(playFalcon, motionIsReduced());
  const mapOpen = Boolean($("command-map-dialog")?.open);
  const active = desk.contains(document.activeElement) ? document.activeElement : null;
  const caseFocus=active?.dataset.case?`${active.closest('#command-current-cases')?'#command-current-cases ':active.closest('.command-recent-activity')?'.command-recent-activity ':''}button[data-case="${CSS.escape(active.dataset.case)}"]`:null;
  const focusKey = active?.form?.id && active.name ? `#${CSS.escape(active.form.id)} [name="${CSS.escape(active.name)}"]` : active?.id ? `#${CSS.escape(active.id)}` : active?.dataset.settingKey ? `[data-setting-key="${CSS.escape(active.dataset.settingKey)}"][data-setting-value="${CSS.escape(active.dataset.settingValue)}"]` : caseFocus ? caseFocus : active?.dataset.deskCase ? `[data-desk-case="${CSS.escape(active.dataset.deskCase)}"]` : active?.dataset.deskRegion ? `[data-desk-region="${CSS.escape(active.dataset.deskRegion)}"]` : active?.dataset.deskAgent ? `button[data-desk-agent="${CSS.escape(active.dataset.deskAgent)}"]` : active?.dataset.filter ? `[data-filter="${CSS.escape(active.dataset.filter)}"]` : null;
  saveAgentStartDraft();
  parkSourcingEntry();
  $("workspace-content").append($("case-workspace"));
  const cases = state.deskMode === "recorded" && state.commandSummary
    ? state.commandSummary.items
    : state.cases;
  $("desk-workspace").innerHTML = renderSourcingDesk(cases, {
    filter: state.filter,
    region: state.deskRegion,
    agent: state.deskAgent,
    agentCase: inlineAgentCase(),
    agentEntry: state.agentEntry,
    agentRoster: state.agentRosterVisible,
    caseId: state.deskCase,
    mode: state.deskMode,
    loadError: state.loadError || state.portfolioError,
    summary: state.commandSummary,
    launchCases: state.cases,
    activity: state.portfolioActivity,
    preferences: state.preferences?.values,
    health: inlineAgentCase() ? agentCaseHealth(state.deskAgent) : state.health, healthAt: state.healthAt, healthError: state.healthError,
    agentDetail: state.agentBadgeDetail,
    badgeRecords: currentBadgeRecords(cases),
    searchState: getSavedSearch().state,
    playFalcon: flightPlaying,
    reducedMotion: motionIsReduced(),
    expandedMap: mapOpen,
  });
  const nextPanel=$('command-agent-panel');
  if(researchPanel&&nextPanel?.dataset.agentStage==='research'){
    updateResearchPanel(researchPanel,nextPanel);
    nextPanel.replaceWith(researchPanel);
  }
  syncAgentCanvas();

  unmountAgentOrbit();
  unmountAgentOrbit=mountAgentOrbit(desk);
  restoreAgentStartDraft(); mountAgentCase();
  renderBadgeDetails();
  if($('agent-badge-popout').open)desk.querySelector(`[data-badge-popout="${badgePopoutReturnFocus?.dataset.badgePopout}"][data-info-agent="${badgePopoutReturnFocus?.dataset.infoAgent}"]`)?.setAttribute('aria-expanded','true');
  syncBadgeMotion(true);
  loadBadgeRecords();
  if (mapOpen) $("command-map-dialog")?.showModal();
  mapExperience.connect(desk);
  const focusScope = mapOpen ? $("command-map-dialog") : desk;
  if (focusKey) focusScope?.querySelector(focusKey)?.focus({preventScroll:true});
  clearTimeout(deskLeaseTimer);
  if (state.deskMode === "recorded") {
    const deadlines = cases
      .filter((item) => item.execution?.case_processing && item.execution.lease_until)
      .map((item) => new Date(item.execution.lease_until).getTime() - Date.now())
      .filter((delay) => delay > 0);
    if (deadlines.length) deskLeaseTimer = setTimeout(renderDesk, Math.min(...deadlines) + 20);
  }
  if(researchView)restoreView(researchView);
}
async function refreshCases({ silent = false } = {}) {
  const request = ++caseListRefresh;
  const previousLoadError = state.loadError;
  try {
    const cases = await api.listCases();
    const [summaryResult, activityResult] = await Promise.allSettled([
      api.portfolio({ data_class: state.health?.prototype ? "fixture" : "recorded", limit: 100 }),
      api.portfolioActivity({ data_class: state.health?.prototype ? "fixture" : "recorded", limit: 8 }),
    ]);
    if (request !== caseListRefresh) return true;
    const changed = JSON.stringify(cases) !== JSON.stringify(state.cases);
    const previousPortfolio = portfolioContentFingerprint([state.commandSummary, state.portfolioActivity]);
    const previousPortfolioError = state.portfolioError;
    state.cases = cases;
    if (summaryResult.status === "fulfilled") {
      state.commandSummary = summaryResult.value;
      state.lastPortfolioSuccess = state.commandSummary.as_of;
      state.portfolioError = null;
    } else {
      state.portfolioError = summaryResult.reason.message;
    }
    if (activityResult.status === "fulfilled") state.portfolioActivity = activityResult.value;
    else if (!state.portfolioError) state.portfolioError = activityResult.reason.message;
    const portfolioChanged = previousPortfolio !== portfolioContentFingerprint([state.commandSummary, state.portfolioActivity]);
    const errorChanged = previousPortfolioError !== state.portfolioError || previousLoadError !== null;
    state.loadError = null;
    if (changed || !state.hydrated) renderNavigation();
    if ((state.page === "desk" || inlineAgentCase()) && (changed || portfolioChanged || errorChanged || !state.hydrated)) renderDesk();
    else loadBadgeRecords();
    return true;
  } catch (error) {
    if (request !== caseListRefresh) return true;
    state.loadError = error.message;
    if (state.page === "desk" && previousLoadError !== state.loadError) renderDesk();
    if (!silent) throw error;
    return false;
  }
}
function renderHeader() {
  $('back-to-desk').textContent=inlinePortfolioCase()?'Close record tools':'Command';
  const data = state.current;
  const work = workState(data);
  const decision = decisionState(data);
  $("case-title").textContent = currentTitle(data);
  updateWorkspaceHeader();
  $("case-reference").textContent = data.display_reference||data.id.slice(-8).toUpperCase();
  $("case-work-status").textContent = work.label;
  $("case-work-status").className = `state-badge ${work.tone}`;
  $("case-decision-status").textContent = decision.label;
  $("case-decision-status").className = `state-badge ${decision.tone}`;
  $("data-label").textContent = `${data.category_name||label(data.category)} · ${data.jurisdiction} · Brief v${data.active_requirement_version}${data.data_label === "development_fixture" ? " · ILLUSTRATIVE DATA" : ""}`;
  $("case-facts").innerHTML = renderCaseFacts(data);
  if(data.goal_first){
    const g=data.goal_first;
    $('data-label').textContent=`SOURCING WORKSPACE · Working v${g.draft_version}`;
    $('case-work-status').textContent=goalStatus(data).label;
    $('case-decision-status').textContent=g.confirmed_requirement_version?`Requirements v${g.confirmed_requirement_version}`:'Requirements not confirmed';
  }
}
function refreshStaleResultViews() {
  renderHeader();
  const navigation=document.createElement('template');
  navigation.innerHTML=renderCaseNavigation(state.current,{specialist:state.tab.startsWith('agent-'),enabled:state.health?.goal_first_entry,preferences:state.preferences?.values});
  const rail=$('case-journey').querySelector('.case-journey-rail');
  if(rail)rail.replaceWith(navigation.content.querySelector('.case-journey-rail'));
  if(state.current.goal_first&&['desk','agent-brief'].includes(state.tab))return;
  const preview=document.createElement('template');
  preview.innerHTML=renderTab(state.current,state.tab,state.supplier,{person:state.person,preferences:state.preferences?.values,health:state.health});
  // Replace only result displays. Keep every mounted editor and its draft intact.
  for(const selector of ['.decision-workspace','.case-next > h2','.case-next > p','.case-next-action',
    '.case-decision-line','.supplier-position-wrap','#case-workflow','.supplier-command-head',
    '.supplier-focus','.supplier-gates','.supplier-list','.qualification-results']){
    const current=$('tab-content').querySelector(selector),replacement=preview.content.querySelector(selector);
    if(current&&!current.querySelector('form,input,textarea,select,[contenteditable="true"]')){
      if(replacement)current.replaceWith(replacement);else current.remove();
    }
  }
}

const approvedCrawlAttempts = new Map();
function startApprovedCrawl(caseId, online) {
  const status = document.querySelector('[data-approved-crawl-status]');
  if (!status || online?.automatic !== true || online.status !== 'available') return;
  const key = [caseId, online.basis, online.offer_basis].join(':');
  if (approvedCrawlAttempts.has(key)) {
    if (approvedCrawlAttempts.get(key)) {
      status.textContent = approvedCrawlAttempts.get(key);
      researchIndicator($('tab-content'),'attention','Page checks could not start');
    }
    return;
  }
  approvedCrawlAttempts.set(key, '');
  api.searchOnline(caseId, {
    expected_basis: online.basis,
    expected_offer: online.offer_basis,
    automatic: true,
  }).catch(error => {
    const message = error.message || 'The approved source check could not start.';
    approvedCrawlAttempts.set(key, message);
    if (state.current?.id === caseId && state.current.research_online?.offer_basis === online.offer_basis) {
      const latest = document.querySelector('[data-approved-crawl-status]');
      if (latest) {
        latest.textContent = message;
        researchIndicator($('tab-content'),'attention','Page checks could not start');
      }
    }
  });
}

function renderCase() {
  if (state.tab === 'agent-research' && inlineAgentCase()) {
    const status = $('command-agent-panel')?.querySelector('[data-specialist-search]');
    if (status) status.outerHTML = renderSpecialistSearch(state.health, state.current.research_online, state.current);
  }
  const previousThread=$('goal-thread-scroll');
  const previousGoal=previousThread?{caseId:previousThread.closest('[data-case-id]').dataset.caseId,top:previousThread.scrollTop,atEnd:previousThread.scrollHeight-previousThread.scrollTop-previousThread.clientHeight<30}:null;
  goalFirst?.closeEditor();
  $('case-workspace').classList.toggle('goal-mode',Boolean(state.current.goal_first));
  $('tab-content').inert=false;
  $('tab-content').setAttribute('aria-busy',String(Boolean(state.current.goal_first&&state.busy)));
  $("case-workspace").classList.toggle("agent-mode", state.tab.startsWith("agent-"));
  $("case-workspace").classList.toggle("case-refresh", !state.tab.startsWith("agent-"));
  renderHeader();
  $("case-journey").innerHTML = renderCaseNavigation(state.current,{specialist:state.tab.startsWith('agent-'),enabled:state.health?.goal_first_entry,motion:state.motion,preferences:state.preferences?.values});
  $('tab-content').classList.toggle('goal-specialist-case',Boolean(state.current.goal_first&&state.tab.startsWith('agent-')&&state.tab!=='agent-brief'));
  $('tab-current-specialist')?.remove();
  if(state.current.goal_first&&state.tab.startsWith('agent-')&&state.tab!=='agent-brief'){
    const names={research:'Research',qualification:'Qualification',outreach:'Outreach',comparison:'Commercial'};
    $('tab-agent-brief').insertAdjacentHTML('afterend',`<button id="tab-current-specialist" type="button" role="tab" aria-controls="tab-content" data-tab="${escape(state.tab)}">${names[state.tab.slice(6)]}</button>`);
  }
  $("case-tabs").querySelectorAll("[data-tab]").forEach((button) => {
    const goal=Boolean(state.current.goal_first);
    if(button.id==='tab-desk')button.hidden=goal;
    if(button.id==='tab-agent-brief')button.textContent=goal?'Sourcing Lead':'Agents';
    const selected = button.dataset.tab === state.tab || (button.dataset.tab === "agent-brief" && (goal?state.tab==='desk':state.tab.startsWith("agent-")));
    button.setAttribute("aria-selected", String(selected));
    button.tabIndex = selected ? 0 : -1;
  });
  $("tab-content").setAttribute("aria-labelledby", state.tab.startsWith("agent-") ? "agent-heading" : `tab-${state.tab}`);
  if(state.current.goal_first&&['desk','agent-brief'].includes(state.tab))$('tab-content').setAttribute('aria-labelledby','goal-workspace-heading');
  $("tab-content").innerHTML = state.current.goal_first&&['desk','agent-brief'].includes(state.tab)?renderGoalWorkspace(state.current,{preferences:state.preferences?.values,health:state.health}):renderTab(state.current, state.tab, state.supplier, { motion: state.motion, person: state.person, preferences: state.preferences?.values,
    health: {...state.health, researchStarting:state.researchHandoff?.id===state.current.id, ai_assistance:state.tab==='agent-research'?state.current.research_assistance:state.current.ai_assistance, regionSuggestion: state.deskRegion === "all" ? "" : state.deskRegion} });
  if (state.tab === 'agent-research') renderResearchIntakeTurns($('tab-content'), state.current.id);
  restorePricingQuery($('tab-content'),state.current.pricing);
  const researchPane=$('research-work-scroll');
  if(researchPane&&state.researchHandoff?.id===state.current.id) {
    openWorkSection(researchPane,state.researchHandoff.section,{focus:false});
  }
  if(state.current.goal_first&&state.tab.startsWith('agent-')&&state.tab!=='agent-brief') {
    const requirements=state.tab==='agent-research'?'':`<section class="specialist-requirements" data-goal-workspace data-case-id="${escape(state.current.id)}"><div class="goal-main"><div id="goal-thread-scroll"></div></div></section>`;
    $('tab-content').insertAdjacentHTML('afterbegin',renderGoalInputSettlement(state.current,state.tab.slice(6))+requirements);
  }
  if(state.current.goal_first)setGoalBusy(state.busy);
  const nextThread=$('goal-thread-scroll');
  if(nextThread)nextThread.scrollTop=previousGoal?.caseId===state.current.id&&!previousGoal.atEnd?previousGoal.top:nextThread.scrollHeight;
  restoreOfferReviewForm();
  refreshSpecialistResults?.();
  if (state.tab === 'agent-research') startApprovedCrawl(state.current.id, state.current.research_online);
  const conversation=$("research-conversation-scroll")||$("agent-conversation-scroll")||nextThread;
  if(conversation) {
    const key=state.current.id+':'+state.tab;
    if(conversation!==nextThread)conversation.scrollTop=conversation.scrollHeight;
    conversationPresentation={key,messages:markMessageArrivals(conversation,conversationPresentation.key===key?conversationPresentation.messages:null)};
    sizeChatInput($('specialist-message')||$('research-message')||$('research-fresh-message')||$('explore-chat-message'));
  }
  state.dirty = false;
  $("refresh-notice").hidden = true;
}
function showPage(page) {
  softwareReview?.setActive(page==='software-review');
  $('software-review-workspace').hidden=page!=='software-review';
  if (state.page==='engage'&&page!=='engage') engageInbox?.stop();
  if($("evidence-drawer").open){closingSourceForNavigation=true;$("evidence-drawer").close();}
  savedSearch?.cancel();
  if(page!=="case")state.recordTarget=null;
  if (page !== "desk" && !(page === "case" && state.tab.startsWith("agent-"))) mapExperience?.stop();
  if(page!=='case'&&state.portfolioContext){$('workspace-content').append($('case-workspace'));state.portfolioContext=null;}
  state.page = page;
  document.documentElement.dataset.page = inlinePortfolioCase()?state.portfolioContext.page:page;
  document.documentElement.dataset.researchFocus = String((page === "case" && state.tab === "agent-research") || (page === "desk" && state.deskAgent === "research"));
  document.documentElement.dataset.agentFocus = String((page === "case" && state.tab.startsWith("agent-")) || (page === "desk" && AGENTS.some(agent=>agent.stage===state.deskAgent)));
  $("introduction-workspace").hidden = page !== "about";
  const embedded = inlineAgentCase();
  const inPortfolio=inlinePortfolioCase();
  if (embedded) {
    state.deskMode = "recorded";
    state.deskAgent = state.tab.slice(6);
    if ($("command-agent-panel")) renderDeskAgent(); else renderDesk();
  } else if ($("desk-workspace").contains($("case-workspace"))) $("workspace-content").append($("case-workspace"));
  $("desk-workspace").hidden = page !== "desk" && !embedded;
  $("case-workspace").hidden = page !== "case";
  $("secondary-workspace").hidden = !inPortfolio && !["engage", "settings", "usage", "unavailable", ...PORTFOLIO_PAGES].includes(page);
  syncSourcingEntry();
  if(inPortfolio){renderPortfolioPage();$('portfolio-case-slot')?.append($('case-workspace'));}
  renderNavigation();
  updateWorkspaceHeader();
  const destination = page === "case" ? "desk" : page;
  if (state.preferences?.values && ["desk", "cases", "suppliers", "quotations", "engage", "knowledge", "settings"].includes(destination) && state.preferences.values.last_workspace !== destination) {
    persistPreferences({ last_workspace: destination }).catch(() => { toast('Your last workspace could not be saved.'); });
  }
}
function openEngage(params=new URLSearchParams(), navigate=true) {
  if (navigate&&!canNavigate()) return;
  ++state.openEpoch;
  state.current=null;
  state.supplier=null;
  state.dirty=false;
  const dataClass=params.get('data_class')||defaultWorkspaceDataClass();
  showPage('engage');
  return engageInbox.open(params.get('folder')||(params.get('view')==='quotations'?'quotations':'action'),{
    navigate,dataClass,group:params.get('group'),query:params.get('q'),selected:params.get('thread'),target:params.get('record'),
    caseId:params.get('case_id'),
  });
}
function syncEngageNavigation(view, mode) {
  const params=new URLSearchParams({view:'engage',folder:view.folder});
  if(view.group!=='case') params.set('group',view.group);
  if(view.dataClass==='fixture'||view.caseId) params.set('data_class',view.dataClass);
  if(view.caseId) params.set('case_id',view.caseId);
  if(view.query) params.set('q',view.query);
  if(view.selected) params.set('thread',view.selected);
  if(view.target) params.set('record',view.target);
  for (const button of $("engage-folders").querySelectorAll('[data-engage-folder]'))
    button.setAttribute('aria-current',button.dataset.engageFolder===view.folder?'page':'false');
  if(mode==='push') navigationIndex+=1;
  history[`${mode}State`]({...history.state,saqrIndex:navigationIndex},'',`?${params}`);
}
function updateEngageCount(count) {
  const badge=$('engage-nav-count');
  badge.hidden=!count;
  badge.textContent=count||'';
  badge.setAttribute('aria-label',`${count||0} reply or conversation alerts need review`);
}
async function navigateAiSetup(destination) {
  const id=state.current?.id;if(!id)return;
  if(destination==='budget'){
    const goal=Boolean(state.current.goal_first);
    await openCase(id,goal?'agent-brief':'authority');
    if(goal&&state.current?.id===id&&state.tab==='agent-brief'&&!state.dirty)goalFirst.reviewLimits();
    return;
  }
  await openSettings('administration',true,id,destination==='operations'?'operations':'integrations');
}
function updateUrl(mode = "replace") {
  const params = new URLSearchParams();
  if (state.page === "case" && state.current) {
    params.set("case", state.current.id); params.set("view", state.tab);
    if ((state.tab === "suppliers" || state.tab.startsWith("agent-")) && state.supplier) params.set("supplier", state.supplier);
    const target=state.recordTarget;
    if(target?.kind==='evidence')params.set('evidence',target.evidence_id);
    if(target?.kind==='quotation')params.set('quotation',target.quotation_id);
    if(target?.kind==='reply')params.set('message',target.message_id);
    if(inlinePortfolioCase()){params.set('portfolio',state.portfolioContext.page);params.set('record',state.portfolioExpanded.id);}
    if (inlineAgentCase() && state.deskRegion !== "all") params.set("map_region", state.deskRegion);
  } else {
    params.set("view", state.page);
    if(state.page === "about" && state.agentGuide){params.set("section","agents");params.set("agent",state.agentGuide.group);params.set("mode",state.agentGuide.mode);}
    if (state.page === "software-review" && state.reviewTopic && state.reviewTopic!=="overview") params.set("topic",state.reviewTopic);
    if (state.page === "usage" && state.usageFilters.case_id) params.set("case_id",state.usageFilters.case_id);
    if (state.page === "settings") {
      params.set("workspace", state.settingsTab); params.set("section",state.settingsPage);
      if (state.systemCaseId) params.set("case_id", state.systemCaseId);
    }
    if (state.page === "desk") {
      if (state.deskMode !== "recorded") params.set("mode", state.deskMode);
      if (state.deskRegion !== "all") params.set("map_region", state.deskRegion);
      if (state.deskAgent !== "all") params.set("agent", state.deskAgent);
      if (state.deskAgent !== "all" && ["new","cases"].includes(state.agentEntry)) params.set("entry",state.agentEntry);
      if (state.deskCase !== "all") params.set("selected_case", state.deskCase);
      if (state.filter !== "All") params.set("map_state", state.filter);
    }
  }
  if (sharedSearchVisible()) {
    const search=getSavedSearch();const query=normalizeSearchQuery(search.state.query);
    if(query)params.set('q',query);
    if(PORTFOLIO_PAGES.has(state.page)&&state.portfolioRecordId&&!query)params.set('record',state.portfolioRecordId);
    if(state.portfolioDataClass!=='recorded')params.set('data_class',state.portfolioDataClass);
    if(state.portfolioRegion)params.set('region',state.portfolioRegion);
    if(state.portfolioStage)params.set('stage',state.portfolioStage);
    if(state.portfolioState)params.set('state',state.portfolioState);
    if(state.deskRegion!=='all')params.set('map_region',state.deskRegion);
  }
  if(state.page==='suppliers'){
    if(state.supplierView==='cases')params.set('supplier_view','cases');
    else if(state.directory.dataClass==='fixture')params.set('data_class','fixture');
  }
  if((PORTFOLIO_PAGES.has(state.page)||inlinePortfolioCase())&&!(state.page==='suppliers'&&state.supplierView!=='cases')&&state.portfolioCategory)params.set('category_id',state.portfolioCategory);
  if(mode === "push") navigationIndex += 1;
  history[`${mode}State`]({...history.state,saqrIndex:navigationIndex}, "", `?${params}`);
}
function openDesk(navigate = true) {
  if (navigate && !canNavigate()) return;
  ++state.openEpoch;
  if (navigate) {state.deskAgent = "all";state.agentRosterVisible=false;}
  state.current = null; state.supplier = null; state.dirty = false;
  showPage("desk"); renderDesk({ playFalcon: true }); updateUrl(navigate ? "push" : "replace");
  if (sharedSearchVisible() && getSavedSearch().active()) getSavedSearch().submit();
  window.scrollTo(0, 0);
  if (state.deskAgent !== "all") focusAgentWorkspace();
  else $("workspace").focus({ preventScroll: true });
}
function openIntroduction(navigate = true, guide = null) {
  if (navigate && !canNavigate()) return;
  ++state.openEpoch;
  saveAgentStartDraft();
  state.current = null; state.supplier = null; state.dirty = false;
  const guideParams = new URLSearchParams(location.search);
  state.agentGuide = guide || (!navigate && guideParams.get('section') === 'agents' ? resolveAgentGuide(guideParams) : null);
  showPage('about');
  $('introduction-workspace').innerHTML = state.agentGuide ? renderAgentGuide({...state.agentGuide,combined:true}) : renderIntroduction({principal:state.session?.principal,appearance:document.documentElement.dataset.appearance});
  syncWorkspaceAppearance();
  updateUrl(navigate ? 'push' : 'replace');
  window.scrollTo(0, 0);
  $('workspace').focus({preventScroll:true});
}
function handleIntroductionGo(event) {
  const link = event.target.closest('[data-introduction-go], [data-agent-guide]');
  if (!link || event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  if(link.hasAttribute('data-agent-guide')){
    const params=new URL(link.href,location.href).searchParams;
    openIntroduction(true,params.get('section')==='agents'?resolveAgentGuide(params):null);
    return;
  }
  openDesk();
}
function defaultWorkspaceDataClass() {
  const fixture=state.health?.local_fixture_intake||
    (state.cases.length&&state.cases.every(item=>item.data_label==='development_fixture'));
  return fixture?'fixture':'recorded';
}
function applyDeskParams(params) {
  state.deskMode=params.get('mode')==='scenario'?'scenario':'recorded';
  const legacyMap=params.get('view')==='desk' && /^[A-Z]/.test(params.get('region')||'');
  state.deskRegion=params.get('map_region')||(legacyMap?params.get('region'):null)||'all';
  state.agentRosterVisible=false;
  state.deskAgent=params.get('agent')||'all';state.agentEntry=['new','cases'].includes(params.get('entry'))?params.get('entry'):'lobby';
  state.deskCase=params.get('selected_case')||'all';
  state.filter=validDeskFilter(params.get('map_state')||(params.get('view')==='desk'?params.get('state'):null));
  restoreSearch(params.get('q')||'',{data_class:params.get('data_class')||defaultWorkspaceDataClass(),region:legacyMap?null:params.get('region'),stage:params.get('stage'),state:params.get('view')==='desk'&&['All','Needs you','In progress','Ready','Waiting'].includes(params.get('state'))?null:params.get('state')});
}
function validDeskFilter(value) {
  return ["All", "Needs you", "In progress", "Ready", "Waiting"].includes(value) ? value : "All";
}
function sharedSearchVisible() {
  return (PORTFOLIO_PAGES.has(state.page)&&!(state.page==='suppliers'&&state.supplierView!=='cases')) || ((state.page === "desk" || inlineAgentCase()) && state.deskMode === "recorded");
}
function getSavedSearch() {
  savedSearch ||= createSavedSearchController({read:(query,params,options)=>api.search(query,params,options),onChange:renderSharedSearch});
  return savedSearch;
}
function searchScope() {
  return {data_class:state.portfolioDataClass,region:state.portfolioRegion||null,stage:state.portfolioStage||null,state:state.portfolioState||null,case_id:null};
}
function restoreSearch(query,scope) {
  const value={...searchDefaults(),...scope};
  state.portfolioDataClass=value.data_class==='fixture'?'fixture':'recorded';
  state.portfolioRegion=value.region||'';state.portfolioStage=value.stage||'';state.portfolioState=value.state||'';
  getSavedSearch().restore(query,{...value,data_class:state.portfolioDataClass});
}
function renderSharedSearch() {
  if(!sharedSearchVisible())return;
  const search=getSavedSearch();updateUrl('replace');
  const onCommand=state.page==='desk'||inlineAgentCase();
  const host=onCommand?$('desk-workspace'):$('secondary-workspace');
  const root=host.querySelector('[data-saved-search]');if(!root)return;
  root.querySelector('[data-search-workspace]').hidden=!search.active();
  const results=root.querySelector('[data-search-results]');
  const focus=document.activeElement;
  const pendingFocus=focus?.closest('[data-search-results]')?.contains(focus) || (focus===$('workspace') && ['ready','empty','failed'].includes(search.state.status));
  results.innerHTML=renderSearchResults(search.state);
  results.setAttribute('aria-busy',String(['loading','loadingMore'].includes(search.state.status)));
  root.closest(onCommand?'.command-home':'.portfolio-workspace').dataset.searchActive=String(search.active());
  if(pendingFocus)results.querySelector('[data-search-heading]')?.focus({preventScroll:true});
}
function handleSavedSearchInput(event) {
  if(!event.target.matches('[data-saved-search-input]'))return false;
  getSavedSearch().change(event.target.value,searchScope());
  if(!getSavedSearch().active() && PORTFOLIO_PAGES.has(state.page)) refreshPortfolio({preserve:false}).catch(()=>{});
  return true;
}
function handleSavedSearchSubmit(event) {
  if(!event.target.matches('[data-saved-search-form]'))return false;
  event.preventDefault();getSavedSearch().change(String(new FormData(event.target).get('q')||''),searchScope(),{immediate:true});return true;
}
function handleSavedSearchScope(event) {
  if(!event.target.closest('[data-search-scope]'))return false;
  const data=new FormData(event.target.form);
  state.portfolioDataClass=data.get('data_class');state.portfolioRegion=data.get('region');state.portfolioStage=data.get('stage');state.portfolioState=data.get('state');
  state.portfolioData=null;
  getSavedSearch().change(getSavedSearch().state.query,searchScope(),{immediate:true});return true;
}
async function handleSavedSearchClick(event) {
  const button=event.target.closest('[data-search-clear],[data-search-retry],[data-search-more],[data-search-target]');if(!button)return false;
  if(button.hasAttribute('data-search-clear')) {
    getSavedSearch().change('',searchScope());
    if(PORTFOLIO_PAGES.has(state.page))await refreshPortfolio({preserve:false}).catch(()=>{});
    else renderDesk();
    const input=(state.page==='desk'?$('desk-workspace'):$('secondary-workspace')).querySelector('[data-saved-search-input]');input?.focus();
  } else if(button.hasAttribute('data-search-retry')) await getSavedSearch().submit();
  else if(button.dataset.searchMore)await getSavedSearch().more(button.dataset.searchMore);
  else {
    try {const target=JSON.parse(button.dataset.searchTarget);await openCase(target.case_id,'desk',true,target.supplier_id||null,target);}
    catch(error){showError(error);}
  }
  return true;
}
function directoryContextCurrent(d,request,epoch){
 return state.directory===d&&d.requestEpoch===request&&state.openEpoch===epoch;
}
function directoryRender(){
 const page=inlinePortfolioCase()?state.portfolioContext.page:state.page;
 if(['suppliers','knowledge'].includes(page))renderPortfolioPage();
}
function directoryLock(d,locked){
 d.busy=locked;
 if(state.directory!==d)return;
 const root=$('secondary-workspace')?.querySelector('.internal-directory');
 if(!root)return;
 root.setAttribute('aria-busy',String(locked));
 for(const control of root.querySelectorAll('button,input,select,textarea')){
  if(locked){control.dataset.directoryWasDisabled=String(control.disabled);control.disabled=true;}
  else if(control.dataset.directoryWasDisabled!==undefined){control.disabled=control.dataset.directoryWasDisabled==='true';delete control.dataset.directoryWasDisabled;}
 }
}
async function loadDirectory({preserve=false}={}){
 const d=state.directory,request=d.requestEpoch=(d.requestEpoch||0)+1,epoch=state.openEpoch;
 const before=portfolioContentFingerprint([d.items,d.total,d.summary,d.selected,d.error]);
 const params={kind:d.kind,q:d.query,data_class:d.dataClass||state.portfolioDataClass,limit:d.kind==='Suppliers'?(d.pageSize||50):50,offset:d.offset,...(d.kind==='Suppliers'?{review:d.review||'all',sort:d.sort||'updated',direction:d.direction||'desc'}:{})};
 d.loading=true;
 if(!preserve){Object.assign(d,{loaded:false,items:[],summary:null,total:null,error:''});directoryRender();}
 try{
  const template=d.template||await api.directoryTemplate();
  const result=await api.directoryRecords(params);
  if(!directoryContextCurrent(d,request,epoch))return;
  if(d.offset&&d.offset>=result.total){d.offset=0;return loadDirectory();}
  const selectedVersion=d.selected?.version;
  Object.assign(d,result,{template,loaded:true,error:'',loading:false});
  d.selected=d.selected?result.items.find(r=>r.id===d.selected.id)||null:null;
  if(!d.selected||d.selected.version!==selectedVersion)d.history=null;
 }catch(error){
  if(!directoryContextCurrent(d,request,epoch))return;
  Object.assign(d,{error:error.message,loaded:false,loading:false,items:[],summary:null,total:null,selected:null,history:null});
 }
 if(!preserve||before!==portfolioContentFingerprint([d.items,d.total,d.summary,d.selected,d.error]))directoryRender();
}
async function switchSupplierView(view){
 if(!['directory','cases'].includes(view)||view===state.supplierView||!canNavigate())return;
 ++state.openEpoch;state.supplierView=view;state.portfolioExpanded=null;state.portfolioRecordId='';state.portfolioData=null;state.portfolioError=null;
 if(inlinePortfolioCase()){$('workspace-content').append($('case-workspace'));state.portfolioContext=null;state.current=null;showPage('suppliers');}
 if(view==='directory')state.directory=state.supplierDirectory||=directoryDefaults();
 renderPortfolioPage();updateUrl('replace');
 try{await refreshPortfolio({preserve:false});}catch{/* Current view displays its error. */}
}
async function directoryClick(button){
 const d=state.directory,action=button.dataset.directoryAction;
 if(d.busy)return;
 if(['inspect','edit','new','close','clear','needs-review','previous','next','sort'].includes(action)&&!canNavigate())return;
 const request=d.requestEpoch=(d.requestEpoch||0)+1,epoch=state.openEpoch;
 d.loading=false;
 let locked=false;
 try{
  d.error='';d.notice='';
  if(action==='load')return loadDirectory();
  if(action==='close'){d.selected=null;d.history=null;}
  if(action==='clear'||action==='needs-review'){d.query='';d.review=action==='needs-review'?'needs_review':'all';d.offset=0;d.selected=null;d.history=null;return loadDirectory();}
  if(action==='sort'){if(!['number','name','categories','city','country','website','review'].includes(button.dataset.sort))return;const key=button.dataset.sort;d.direction=d.sort===key&&d.direction==='asc'?'desc':'asc';d.sort=key;d.offset=0;d.selected=null;d.history=null;return loadDirectory();}
  if(action==='cancel'){d.editing=null;state.dirty=false;}
  if(action==='new'){d.editing={};d.selected=null;d.history=null;state.dirty=true;}
  if(action==='inspect'||action==='edit'){
   d.loading=true;
   const r=await api.directoryRecord(button.dataset.id);
   if(!directoryContextCurrent(d,request,epoch))return;
   d.selected=r;d.history=null;
   if(action==='edit'){d.editing=r;state.dirty=true;}
  }
  if(action==='history'){
   d.loading=true;
   const [r,versions]=await Promise.all([api.directoryRecord(button.dataset.id),api.directoryVersions(button.dataset.id)]);
   if(!directoryContextCurrent(d,request,epoch))return;
   d.selected=r;d.history=versions.items;
  }
  if(action==='archive'){
   const r=d.items.find(r=>r.id===button.dataset.id);directoryLock(d,true);locked=true;
   await api.archiveDirectory(r.id,r.version);
   if(!directoryContextCurrent(d,request,epoch))return;
   d.selected=null;d.notice='Record archived. Versions are retained. Replaced knowledge stays excluded from research.';return await loadDirectory();
  }
  if(action==='previous'||action==='next'){if((action==='next'&&d.next_offset==null)||(action==='previous'&&!d.offset))return;d.offset=action==='previous'?Math.max(0,d.offset-(d.kind==='Suppliers'?(d.pageSize||50):50)):d.next_offset;return loadDirectory();}
 }catch(error){
  if(!directoryContextCurrent(d,request,epoch))return;
  Object.assign(d,{error:error.message,items:[],summary:null,total:null,loaded:false,selected:null,history:null});
 }finally{if(directoryContextCurrent(d,request,epoch))d.loading=false;if(locked)directoryLock(d,false);}
 if(directoryContextCurrent(d,request,epoch))directoryRender();
}
async function directorySubmit(form){
 const d=state.directory;
 if(d.busy)return;
 if(form.matches('[data-directory-filter]')){if(!canNavigate())return;d.kind=form.elements.kind.value;d.query=form.elements.query.value.trim();d.review=form.elements.review?.value||'all';const pageSize=Number(form.elements.page_size?.value||50);d.pageSize=[25,50,100].includes(pageSize)?pageSize:50;d.offset=0;d.selected=null;d.history=null;return loadDirectory();}
 const request=d.requestEpoch=(d.requestEpoch||0)+1,epoch=state.openEpoch;
 d.loading=false;
 let locked=false;
 try{
  d.error='';
  if(form.matches('[data-directory-form]')){
   const payload=directoryPayload(form,d.editing,d.kind,d.dataClass||state.portfolioDataClass),id=d.editing?.id;
   directoryLock(d,true);locked=true;
   const r=await api.saveDirectory(payload,id);
   if(!directoryContextCurrent(d,request,epoch))return;
   d.editing=null;d.selected=r;state.dirty=false;d.notice='Saved. '+(r.legacy_money_fields?.length?'Legacy prices were retained unchanged and remain unverified. ':"")+(r.permission_resolved===false||r.unresolved.length?'References or access still need review.':'Version and access recorded.');return await loadDirectory();
  }
  if(form.matches('[data-directory-link]')){
   const id=d.selected.id,version=d.selected.version,caseId=form.elements.case_id.value;
   directoryLock(d,true);locked=true;await api.linkDirectory(id,caseId,version);
   if(!directoryContextCurrent(d,request,epoch))return;
   d.notice='Identity linked. Case-specific qualification was not changed.';
  }
 }catch(error){
  if(!directoryContextCurrent(d,request,epoch))return;
  d.error=error.message;const slot=form.closest('.internal-directory');let message=slot.querySelector('[role=alert]');
  if(!message){message=document.createElement('p');message.setAttribute('role','alert');slot.prepend(message);}message.textContent=d.error;return;
 }finally{if(locked)directoryLock(d,false);}
 if(directoryContextCurrent(d,request,epoch))directoryRender();
}
function renderPortfolioPage() {
  const page=inlinePortfolioCase()?state.portfolioContext.page:state.page;
  if(inlinePortfolioCase())$('workspace-content').append($('case-workspace'));
  const active = document.activeElement;
  const restoreSearch = ['portfolio-search-input','supplier-directory-query'].includes(active?.id);
  const inputId=active?.id,inputValue=active?.value;
  const selection = restoreSearch ? [active.selectionStart, active.selectionEnd] : null;
  const scrollY = window.scrollY;
  $("secondary-workspace").innerHTML = renderPortfolioWorkspace(
    page,
    { summary: state.portfolioSummary, data: state.portfolioData },
    {
      searchState: getSavedSearch().state, error: state.portfolioError, loading:state.portfolioLoading,
      dataClass: state.portfolioDataClass, region: state.portfolioRegion,
      stage: state.portfolioStage, state: state.portfolioState,
      pageNotice: state.portfolioPageNotice, categories:state.categories||[],categoryId:state.portfolioCategory||'',
      supplierView:state.supplierView,directory:state.directory,cases:state.cases,expanded:state.portfolioExpanded, toolsOpen:inlinePortfolioCase(),roles:state.session?.principal?.roles||[],
      principal:state.session?.principal,appearance:document.documentElement.dataset.appearance,
    },
  );
  if(inlinePortfolioCase())$("portfolio-case-slot")?.append($("case-workspace"));
  if (restoreSearch) {
    const input = $(inputId);
    if(input&&inputId==='supplier-directory-query')input.value=inputValue;
    input?.focus({ preventScroll: true });
    if (input && selection.every((value) => value != null)) input.setSelectionRange(...selection);
  }
  window.scrollTo(0, scrollY);
}
async function refreshPortfolio({ preserve = true, append = false } = {}) {
  const page = inlinePortfolioCase()?state.portfolioContext.page:state.page;
  if (!PORTFOLIO_PAGES.has(page)) return;
  if(page==='suppliers'&&state.supplierView!=='cases'){
    if(state.dirty||state.directory.busy)return;
    return loadDirectory({preserve});
  }
  if(page==='knowledge'&&state.directory.dataClass!==state.portfolioDataClass){state.directory=state.knowledgeDirectory=directoryDefaults();state.directory.dataClass=state.portfolioDataClass;}
  if(getSavedSearch().active()){renderPortfolioPage();return;}
  const cursor = append ? state.portfolioData?.next_cursor : null;
  if (append && !cursor) return;
  const epoch = state.openEpoch;
  const sequence = ++portfolioLoadSequence;
  const previousContent = portfolioContentFingerprint([
    state.portfolioSummary, state.portfolioData,
  ]);
  const previousError = state.portfolioError;
  const params = {
    data_class: state.portfolioDataClass, region: state.portfolioRegion,
    stage: state.portfolioStage, state: state.portfolioState, category_id:state.portfolioCategory, limit: 50,
  };
  portfolioRequests += 1;
  state.portfolioLoading=true;
  if(!preserve)renderPortfolioPage();
  try {
    const pageParams = append ? { ...params, cursor } : params;
    const summaryPromise = append ? Promise.resolve(state.portfolioSummary) : api.portfolio(params);
    const dataPromise = page === "cases" ? (append ? api.portfolio(pageParams) : summaryPromise)
      : page === "suppliers" ? api.portfolioSuppliers(pageParams)
        : page === "quotations" ? api.portfolioQuotations(pageParams)
          : api.portfolioKnowledge(pageParams);
    const [summary, data] = await Promise.all([summaryPromise, dataPromise]);
    if (epoch !== state.openEpoch || (inlinePortfolioCase()?state.portfolioContext.page:state.page) !== page || sequence !== portfolioLoadSequence || getSavedSearch().active()) return;
    state.portfolioSummary = summary;
    if (append) {
      const merged = new Map();
      for (const item of [...(state.portfolioData?.items || []), ...data.items]) merged.set(item.id, item);
      const duplicateCount = (state.portfolioData?.items.length || 0) + data.items.length - merged.size;
      state.portfolioData = { ...data, items: [...merged.values()] };
      state.portfolioPageNotice = duplicateCount
        ? `${duplicateCount} changed record ${duplicateCount === 1 ? "was" : "were"} refreshed while paging.`
        : state.portfolioRecordId&&!state.portfolioExpanded?state.portfolioPageNotice:null;
    } else {
      state.portfolioData = data;
      if(!state.portfolioRecordId||state.portfolioExpanded)state.portfolioPageNotice = null;
    }
    state.portfolioError = null;
    state.lastPortfolioSuccess = summary.as_of;
    state.pollFailures = 0;
    state.nextPollAt = 0;
    const contentChanged = previousContent !== portfolioContentFingerprint([
      state.portfolioSummary, state.portfolioData,
    ]);
    if (!state.dirty && (!preserve || contentChanged || previousError !== state.portfolioError)) renderPortfolioPage();
  } catch (error) {
    if (epoch !== state.openEpoch || (inlinePortfolioCase()?state.portfolioContext.page:state.page) !== page || sequence !== portfolioLoadSequence || getSavedSearch().active()) return;
    state.portfolioLoading=false;
    state.portfolioError = error.message;
    if (!preserve || !state.portfolioData) state.portfolioData = null;
    if (!preserve || previousError !== state.portfolioError) renderPortfolioPage();
    throw error;
  } finally {
    if(sequence===portfolioLoadSequence)state.portfolioLoading=false;
    portfolioRequests -= 1;
  }
}
async function expandPortfolioRecord(id,{navigate=true}={}) {
  if(state.portfolioExpanded?.id===id&&!state.portfolioExpanded.error){$('portfolio-record-heading')?.scrollIntoView({block:'start'});return;}
  if(!canNavigate())return;
  const page=inlinePortfolioCase()?state.portfolioContext.page:state.page;
  if(!PORTFOLIO_PAGES.has(page))return;
  if(inlinePortfolioCase()){$('workspace-content').append($('case-workspace'));state.portfolioContext=null;state.current=null;showPage(page);updateUrl('replace');}
  state.dirty=false;
  const item=(state.portfolioData?.items||state.portfolioSummary?.items||[]).find(x=>x.id===id);
  if(!item)return;
  state.portfolioRecordId=id;state.portfolioPageNotice=null;
  state.portfolioExpanded={id,loading:true};renderPortfolioPage();updateUrl(navigate?'push':'replace');
  const selected=state.portfolioExpanded,epoch=state.openEpoch;
  try {const caseData=await api.getCase(item.case_id||item.id);if(selected!==state.portfolioExpanded||epoch!==state.openEpoch)return;selected.caseData=caseData;}
  catch(error){if(selected!==state.portfolioExpanded||epoch!==state.openEpoch)return;selected.error=error.message;}
  selected.loading=false;renderPortfolioPage();
  const heading=$('portfolio-record-heading');heading?.focus({preventScroll:true});heading?.scrollIntoView({block:'start'});
}
async function restorePortfolioRecord(id,{maxPages=5}={}) {
  if(!id)return;
  const epoch=state.openEpoch,editEpoch=state.editEpoch,page=state.page,cursors=new Set();
  for(let pages=0;pages<=maxPages;pages++) {
    if(epoch!==state.openEpoch||editEpoch!==state.editEpoch||state.page!==page||state.portfolioRecordId!==id||state.dirty||state.busy||getSavedSearch().active())return;
    if((state.portfolioData?.items||state.portfolioSummary?.items||[]).some(item=>item.id===id))return expandPortfolioRecord(id,{navigate:false});
    const cursor=state.portfolioData?.next_cursor;
    if(pages===maxPages||!cursor||cursors.has(cursor))break;
    cursors.add(cursor);
    try {await refreshPortfolio({append:true});}catch{return;}
  }
  if(epoch!==state.openEpoch||editEpoch!==state.editEpoch||state.page!==page||state.portfolioRecordId!==id||state.dirty)return;
  state.portfolioPageNotice='The selected record is not in the loaded results. '+(state.portfolioData?.next_cursor?'Load more to continue, or choose another record.':'Choose another record or review the current filters.');
  renderPortfolioPage();
}
async function refreshSavedState() {
  if(!canNavigate())return;
  if(!PORTFOLIO_PAGES.has(state.page))return refreshCurrent();
  const epoch=state.openEpoch,editEpoch=state.editEpoch,page=state.page,id=state.portfolioRecordId;
  state.portfolioExpanded=null;
  await refreshPortfolio({preserve:false});
  if(epoch!==state.openEpoch||editEpoch!==state.editEpoch||state.page!==page||state.portfolioRecordId!==id||state.dirty)return;
  if(id)await restorePortfolioRecord(id);
  if(epoch===state.openEpoch&&state.page===page&&!state.dirty)$('refresh-notice').hidden=true;
}
async function openPortfolioTools(tab) {
  if(!canNavigate())return;
  const expanded=state.portfolioExpanded;
  const page=state.portfolioContext?.page||state.page;
  if(!expanded?.caseData)return;
  const item=state.portfolioData?.items.find(x=>x.id===expanded.id);
  if(!item)return;
  state.portfolioContext={page};
  const target=tab==='evidence'&&page==='knowledge'?{kind:'evidence',case_id:item.case_id,evidence_id:item.id}:tab==='suppliers'&&page==='quotations'?(item.item_type==='raw_reply'?{kind:'reply',case_id:item.case_id,supplier_id:item.supplier_id,message_id:item.id}:{kind:'quotation',case_id:item.case_id,supplier_id:item.supplier_id,quotation_id:item.id}):null;
  try {await openCase(expanded.caseData.id,tab,false,item.supplier_id||(page==='suppliers'?item.id:null),target);if(inlinePortfolioCase()&&state.current?.id===expanded.caseData.id)updateUrl('push');else state.portfolioContext=null;}
  catch(error){state.portfolioContext=null;showError(error);}
}
async function savePortfolioCategory(form) {
 if(state.busy)return;
 const expanded=state.portfolioExpanded,c=expanded?.caseData;if(!c)return;
 const button=form.querySelector('button');button.disabled=true;state.busy=true;
 try {expanded.caseData=await api.assignCategory(c.id,{category_id:form.elements.category_id.value||null,expected_version:c.category_version});state.dirty=false;await refreshPortfolio({preserve:false});toast('Category saved. Original category wording is retained.');}
 catch(error){const node=form.closest('.portfolio-fold').querySelector('.form-error');node.textContent=error.message;node.hidden=false;}
 finally {state.busy=false;if(button.isConnected)button.disabled=false;}
}
async function savePortfolioLogo(supplierId,file=null) {
 if(state.busy)return;const c=state.portfolioExpanded?.caseData,supplier=c?.suppliers.find(x=>x.id===supplierId);if(!supplier)return;
 state.busy=true;
 try {const asset=file?await api.uploadArtwork(file,c.id):null;await api.assignLogo(c.id,supplierId,{logo_asset_id:asset?.id||null,expected_version:supplier.logo_version});state.portfolioExpanded.caseData=await api.getCase(c.id);await refreshPortfolio({preserve:false});toast('Recorded supplier logo saved. Identity and qualification are unchanged.');}
 catch(error){showError(error,$('secondary-workspace'));}finally{state.busy=false;}
}
async function openPortfolio(page, navigate = true, options = {}) {
  if (state.health?.prototype && !options.dataClass) options={...options,dataClass:'fixture',...(page==='suppliers'&&!options.supplierView?{supplierView:'cases'}:{})};
  if (!PORTFOLIO_PAGES.has(page)) return;
  if (navigate && !canNavigate()) return;
  const supplierView=options.supplierView==='cases'||(options.supplierView!=='directory'&&Boolean(normalizeSearchQuery(options.query)))?'cases':'directory';
  const epoch=++state.openEpoch;
  state.portfolioExpanded=null;state.portfolioRecordId=options.recordId||'';state.portfolioCategory=options.categoryId||'';
  if(page!=='suppliers'||supplierView==='cases')try {state.categories=await api.categories();}catch(error){toast(error.message);}
  if(epoch!==state.openEpoch)return;
  state.current = null;
  state.supplier = null;
  if(page==='suppliers'){
    state.supplierView=supplierView;
    state.directory=state.supplierDirectory||=directoryDefaults();
    state.directory.kind='Suppliers';state.directory.dataClass=options.dataClass==='fixture'?'fixture':'recorded';
    if(state.supplierDirectoryClass!==state.directory.dataClass){state.supplierDirectory=state.directory={...directoryDefaults(),dataClass:state.directory.dataClass};state.supplierDirectoryClass=state.directory.dataClass;}
  }else if(page==='knowledge'){state.directory=state.knowledgeDirectory||=directoryDefaults();}
  const query=Object.hasOwn(options,"query")?options.query||"":getSavedSearch().state.query;
  if (Object.hasOwn(options, "dataClass")) state.portfolioDataClass = options.dataClass === "fixture" ? "fixture" : "recorded";
  if (Object.hasOwn(options, "region")) state.portfolioRegion = options.region || "";
  if (Object.hasOwn(options, "stage")) state.portfolioStage = options.stage || "";
  if (Object.hasOwn(options, "state")) state.portfolioState = options.state || "";
  state.portfolioData = null;
  state.portfolioPageNotice = null;
  if(Object.hasOwn(options,"mapRegion"))state.deskRegion=options.mapRegion||"all";
  restoreSearch(query,searchScope());
  showPage(page);
  updateUrl(navigate ? "push" : "replace");
  $("secondary-workspace").innerHTML = '<div class="desk-loading" role="status">Loading recorded sourcing state…</div>';
  try { if(sharedSearchVisible()&&getSavedSearch().active()){renderPortfolioPage();await getSavedSearch().submit();}else await refreshPortfolio({ preserve: false }); }
  catch { /* The portfolio renderer shows the bounded failure state. */ }
  if(epoch!==state.openEpoch || state.page!==page)return;
  if(state.portfolioRecordId&&!(page==='suppliers'&&state.supplierView!=='cases'))await restorePortfolioRecord(state.portfolioRecordId);
  if(epoch!==state.openEpoch || state.page!==page)return;
  if(state.portfolioRecordId&&state.portfolioExpanded?.id===state.portfolioRecordId)return;
  window.scrollTo(0, 0);
  const heading=getSavedSearch().active() ? $("secondary-workspace").querySelector("[data-search-heading]") : null;
  (heading||$("workspace")).focus({ preventScroll: true });
}
async function openSettings(tab="personal", navigate=true, caseId=null, section="") {
  if(section==='usage')return openUsage(navigate,caseId);
  if (navigate && !canNavigate()) return;
  if(state.page!=='settings'){saveAgentStartDraft();state.settingsOrigin={page:state.page,id:state.current?.id,tab:state.tab,supplier:state.supplier,agent:state.deskAgent,entry:state.agentEntry,usageCaseId:state.usageFilters.case_id,portfolio:state.portfolioContext?.page,record:state.portfolioExpanded?.id};}
  const epoch=++state.openEpoch;
  const route=resolveSettingsRoute(tab,section);
  state.current=null;state.supplier=null;state.dirty=false;
  state.settingsTab=route.workspace;state.settingsPage=route.section;
  state.systemCaseId=route.workspace==='administration'?caseId:null;
  showPage('settings');updateUrl(navigate?'push':'replace');
  if(!state.busy) renderSettings();
  if(route.workspace==='administration') {
    let snapshot=null,error=null,record=null,recordError=null;
    const [adminRead,categoryRead]=await Promise.allSettled([api.administration(),route.section==='categories'?api.categories():Promise.resolve(null)]);
    if(adminRead.status==='fulfilled')snapshot=adminRead.value;else error=adminRead.reason.message;
    if(categoryRead.status==='rejected')error ||= categoryRead.reason.message;
    if(route.section==='operations') {
      try {record=await api.systemRecord(caseId);} catch(err){recordError=err.message;}
    }
    if(epoch!==state.openEpoch||state.page!=='settings')return;
    state.administration=snapshot;state.administrationError=error;
    if(categoryRead.status==='fulfilled'&&categoryRead.value)state.categories=categoryRead.value;
    state.systemRecord=record;state.systemError=recordError;
  } else if(route.workspace==='academic') {
    let snapshot=null,error=null;
    try {const [evidence,registry]=await Promise.all([api.researchEvidence(),api.academicRegistry()]);snapshot={...evidence,registry};}
    catch(err){error=err.message;}
    if(epoch!==state.openEpoch||state.page!=='settings')return;
    state.academicSettings=snapshot;state.academicError=error;
  }
  if(epoch!==state.openEpoch||state.page!=='settings')return;
  renderSettings();window.scrollTo(0,0);$('workspace-title')?.focus({preventScroll:true});
}
async function openSoftwareReview(navigate=true,topic=state.reviewTopic||'overview') {
  if(navigate&&!canNavigate())return;
  saveAgentStartDraft();const epoch=++state.openEpoch;
  state.current=null;state.supplier=null;state.dirty=false;state.reviewTopic=topic||'overview';
  showPage('software-review');updateUrl(navigate?'push':'replace');window.scrollTo(0,0);
  const host=$('software-review-document');
  if(!softwareReviewLoad){
    host.innerHTML='<p class="software-review-loading" role="status">Opening the reviewed software guide…</p>';
    softwareReviewAbort=new AbortController();
    const signal=softwareReviewAbort.signal;
    const loading=import('./software-review/view.js').then(module=>module.mountSoftwareReview(host,{
      signal,
      topic:state.reviewTopic,onNavigate:value=>{
        if(state.page!=='software-review')return;
        state.reviewTopic=value;updateUrl('push');
      },
    })).then(reader=>{
      if(softwareReviewLoad!==loading){reader.destroy();return null;}
      softwareReview=reader;return reader;
    }).catch(error=>{
      if(softwareReviewLoad===loading)softwareReviewLoad=null;
      throw error;
    });
    softwareReviewLoad=loading;
  }
  try{
    const reader=await softwareReviewLoad;
    if(!reader)return;
    if(epoch!==state.openEpoch||state.page!=='software-review'){reader.setActive(false);return;}
    reader.select(state.reviewTopic);reader.setActive(true);reader.focus();
  }catch(error){
    if(error.name==='AbortError')return;
    if(epoch===state.openEpoch&&state.page==='software-review'){
      const notice=document.createElement('p');notice.className='software-review-loading';notice.setAttribute('role','alert');notice.textContent=error.message;
      const retry=document.createElement('button');retry.type='button';retry.className='quiet';retry.textContent='Retry opening review';retry.addEventListener('click',()=>openSoftwareReview(false));
      host.replaceChildren(notice,retry);
    }
  }
}
async function openUsage(navigate=true,caseId=null) {
  if(navigate&&!canNavigate())return;
  saveAgentStartDraft();const epoch=++state.openEpoch;
  state.current=null;state.supplier=null;state.dirty=false;
  state.usageFilters={...usageDefaults,...(caseId?{case_id:caseId}:{})};
  state.usageOffset=0;state.usageSelected=null;state.usageData=null;state.usageNotice=null;state.usageReturnFocus=null;
  showPage('usage');updateUrl(navigate?'push':'replace');
  await loadUsage();
  if(epoch!==state.openEpoch||state.page!=='usage')return;
  window.scrollTo(0,0);$('workspace-title')?.focus({preventScroll:true});
}
function renderUsage() {
  $('secondary-workspace').innerHTML=renderUsageWorkspace({
    roles:state.session?.principal?.roles||[],values:state.preferences?.values||{},
    principal:state.session?.principal,appearance:document.documentElement.dataset.appearance,
    data:state.usageData,error:state.usageError,loading:state.usageLoading,
    filters:state.usageFilters,selectedId:state.usageSelected,notice:state.usageNotice,
  });
  applySidebarMode();
}
function usageControlFocus(control) {
  for(const [key,attribute] of [['usageFilter','data-usage-filter'],['usageAgent','data-usage-agent'],['usageCategory','data-usage-category'],['usageCase','data-usage-case'],['usageCall','data-usage-call'],['usageAction','data-usage-action'],['usageBreakdown','data-usage-breakdown']]) {
    if(control?.dataset[key]!==undefined) return {selector:`[${attribute}]`,key,value:control.dataset[key],...(key==='usageBreakdown'?{breakdownValue:control.dataset.usageValue}:{})};
  }
  return null;
}
function restoreUsageFocus(target) {
  if(!target)return;
  const match=[...document.querySelectorAll(target.selector)].find(node=>(!target.key||node.dataset[target.key]===target.value)&&(target.breakdownValue===undefined||node.dataset.usageValue===target.breakdownValue)&&!node.disabled);
  const fallback=target.fallbackFilter?[...document.querySelectorAll('[data-usage-filter]')].find(node=>node.dataset.usageFilter===target.fallbackFilter):null;
  (match||fallback||$('usage-records-title')||$('workspace-title'))?.focus({preventScroll:!target.scroll});
}
async function loadUsage(focus=null) {
  const epoch=++state.usageEpoch,selectedId=state.usageSelected;
  const query={...state.usageFilters,offset:state.usageOffset,limit:12,...(typeof selectedId==='string'?{call_id:selectedId}:{})};
  state.usageLoading=true;state.usageError=null;state.usageNotice=null;renderUsage();
  if(focus?.key)restoreUsageFocus(focus);
  try {
    const data=await api.modelUsage(query);
    if(epoch!==state.usageEpoch||state.page!=='usage')return;
    state.usageData=data;
    if(selectedId&&!findUsageCall(data,selectedId)) {
      state.usageSelected=null;state.usageReturnFocus=null;
      state.usageNotice='The selected call is no longer available in this authorized view. Its details were closed.';
    }
  } catch(error) {
    if(epoch!==state.usageEpoch||state.page!=='usage')return;
    state.usageError=error.message;state.usageData=null;state.usageSelected=null;state.usageReturnFocus=null;
  } finally {
    if(epoch===state.usageEpoch) {
      state.usageLoading=false;
      if(state.page==='usage') {
        renderUsage();restoreUsageFocus(focus);
      }
    }
  }
}
async function filterUsage(key,value,focus={selector:'[data-usage-filter]',key:'usageFilter',value:key}) {
  if(key==='agent')delete state.usageFilters.capability;
  if(value==='')delete state.usageFilters[key];else state.usageFilters[key]=key==='days'?Number(value):value;
  state.usageOffset=0;state.usageSelected=null;state.usageReturnFocus=null;await loadUsage({...focus,fallbackFilter:key});
}
async function handleUsageClick(button) {
  const focus=usageControlFocus(button),action=button.dataset.usageAction;
  if(action==='close-call') {
    const origin=state.usageReturnFocus;
    ++state.usageEpoch;state.usageLoading=false;state.usageSelected=null;state.usageReturnFocus=null;state.usageNotice=null;
    renderUsage();restoreUsageFocus(origin||{selector:'#usage-records-title'});return;
  }
  if(state.usageLoading&&button.matches('[data-usage-call],[data-usage-open-case],[data-usage-breakdown],[data-usage-category],[data-usage-case]'))return;
  if(button.dataset.usageOpenCase) {await openCase(button.dataset.usageOpenCase);return;}
  if(button.dataset.usageCall) {
    const call=findUsageCall(state.usageData,button.dataset.usageCall);
    if(call) {
      state.usageReturnFocus=focus;state.usageSelected=call.id;state.usageNotice=null;
      // Read explicit retry links under the existing authorized filters; no model request.
      if(!(state.usageData.lineage||[]).some(row=>row.id===call.id)) {
        await loadUsage({selector:'#usage-call-title',scroll:true});
      } else {renderUsage();restoreUsageFocus({selector:'#usage-call-title',scroll:true});}
    }
    return;
  }
  for(const [attr,key] of [['usageAgent','agent'],['usageCategory','category'],['usageCase','case_id']]) {
    if(button.dataset[attr]) {await filterUsage(key,button.dataset[attr],focus);return;}
  }
  if(button.dataset.usageBreakdown) {await filterUsage(button.dataset.usageBreakdown,button.dataset.usageValue,focus);return;}
  if(action==='export') {
    if(state.usageLoading||!state.usageData||state.usageError)return;
    const url=URL.createObjectURL(new Blob([usageSummaryCsv(state.usageData)],{type:'text/csv;charset=utf-8'}));
    const a=document.createElement('a');a.href=url;a.download='usage-analyst-summary.csv';a.click();URL.revokeObjectURL(url);return;
  }
  if(action==='all-agents'){await filterUsage('agent','',focus);return;}
  if(action==='clear'){state.usageFilters={...usageDefaults};state.usageOffset=0;state.usageSelected=null;state.usageReturnFocus=null;}
  if(action==='previous'||action==='next') {
    state.usageOffset=action==='previous'?Math.max(0,state.usageOffset-12):state.usageOffset+12;
    state.usageSelected=null;state.usageReturnFocus=null;
  }
  await loadUsage(focus);
}
function renderSettings(preserveFocus = false, preference = null) {
  const focus = document.activeElement;
  const key = preference?.key || focus?.dataset?.settingKey, value = preference?.value ?? focus?.dataset?.settingValue;
  const scroll = window.scrollY;
  $('secondary-workspace').innerHTML = settingsMarkup();
  updateWorkspaceHeader();
  applySidebarMode();
  if (preserveFocus && key) {
    const choices=[...document.querySelectorAll('[data-setting-key]')];
    (choices.find(b=>b.dataset.settingKey===key && b.dataset.settingValue===value) || choices.find(b=>b.dataset.settingKey===key))?.focus({preventScroll:true});
    window.scrollTo(0,scroll);
  }
}
function closeSettingsDialog() {
  if (state.busy) { toast('Wait for the current request to finish.'); return false; }
  if (state.settingsDirty) {
    if(!$('settings-dialog').querySelector('[data-settings-discard]')) {
      $('settings-dialog').insertAdjacentHTML('beforeend', '<div class="note amber settings-discard" data-settings-discard role="alert"><div><strong>Discard unsaved Settings edits?</strong><p>Saved records will be retained. Your unsaved form values remain visible above.</p><div class="dialog-actions"><button type="button" class="btn" data-settings-action="keep-editing">Keep editing</button><button type="button" class="btn danger" data-settings-action="discard">Discard edits</button></div></div></div>');
      $('settings-dialog').querySelector('[data-settings-action="keep-editing"]').focus();
    }
    return false;
  }
  state.settingsDirty = false;
  $('settings-dialog').close();
  settingsDialogContext = null;
  return true;
}
function openSettingsDialog(kind, extra = {}) {
  settingsDialogContext = {kind,...extra};
  state.settingsDirty = false;
  $('settings-dialog').innerHTML = renderSettingsDialog(kind, {
    administration:state.administration, academic:state.academicSettings, goalFirstSupported:typeof state.health?.goal_first_entry==='boolean', ...extra,
  });
  if (!$('settings-dialog').open) $('settings-dialog').showModal();
  $('settings-dialog-title').focus();
}
function reviewSettingsChange(review) {
  const previous = settingsDialogContext;
  openSettingsDialog('review', {review, previous});
  state.settingsDirty = Boolean(review.back);
}
async function settingsMutation(action, operation, {dialog = true} = {}) {
  if (state.busy) return;
  const container = dialog ? $('settings-dialog') : $('secondary-workspace');
  const returnFocus=document.activeElement;
  const errorNode = container.querySelector('.form-error');
  if (errorNode) errorNode.hidden = true;
  const controls = [...container.querySelectorAll('button,input,select,textarea')].map(node => [node,node.disabled]);
  controls.forEach(([node]) => { node.disabled=true; });
  state.busy = true;
  container.setAttribute('aria-busy','true');
  try {
    state.settingsNotice = null;
    const result = await operation();
    state.settingsDirty = false;
    if (dialog) { $('settings-dialog').close(); settingsDialogContext=null; }
    state.settingsNotice ||= action;
    // Refresh the current page from persisted records; no optimistic authority changes.
    await openSettings(state.settingsTab, false, state.systemCaseId, state.settingsPage);
    return result;
  } catch(error) { showError(error,container); }
  finally {
    state.busy=false;
    container.removeAttribute('aria-busy');
    controls.forEach(([node,disabled]) => { if (node.isConnected) node.disabled=disabled; });
    if(returnFocus?.isConnected) returnFocus.focus({preventScroll:true});
  }
}
async function returnToSourcing() {
  if (!canNavigate()) return;
  const origin = state.settingsOrigin;
  if(origin?.portfolio){await openPortfolio(origin.portfolio,true,{supplierView:'cases'});await expandPortfolioRecord(origin.record);await openPortfolioTools(origin.tab);}
  else if (origin?.page === 'case') await openCase(origin.id,origin.tab,true,origin.supplier);
  else if(origin?.page==='desk'&&AGENTS.some(agent=>agent.stage===origin.agent)) {
    ++state.openEpoch;state.current=null;state.supplier=null;state.dirty=false;
    state.deskAgent=origin.agent;state.agentEntry=origin.entry||'lobby';
    showPage('desk');renderDesk();updateUrl('push');focusAgentWorkspace();
  }
  else if(origin?.page==='usage')await openUsage(true,origin.usageCaseId||null);
  else if (PORTFOLIO_PAGES.has(origin?.page)) await openPortfolio(origin.page);
  else openDesk();
}
async function handleSettingsAction(control) {
  if(state.busy){toast('Wait for the current Settings request to finish.');return;}
  const action = control.dataset.settingsAction, id = control.dataset.id;
  if(action==='workspace-appearance') { workspaceAppearance.open(control); return; }
  if(action==='project-documents') { openProjectDocuments(); return; }
  if(action==='back') { await returnToSourcing(); return; }
  if(action==='keep-editing') { $('settings-dialog').querySelector('[data-settings-discard]')?.remove();$('settings-dialog').querySelector('input,textarea,select')?.focus();return; }
  if(action==='discard') { state.settingsDirty=false;closeSettingsDialog();return; }
  if(action==='close') { closeSettingsDialog(); return; }
  if(action==='refresh') {
    if(canNavigate()) await openSettings(state.settingsTab,false,state.systemCaseId,state.settingsPage);
    return;
  }
  if(action==='logout') { if(canNavigate()) { await signOut($('app'),api,{clear:clearAuthenticatedScreen}); } return; }
  if(action==='open-case') { await openCase(id); return; }
  if(action==='trace-all') { await openSettings('administration',true,null,'operations'); return; }
  if(action==='category-add'||action==='category-edit') {
    openSettingsDialog('category',{category:state.categories?.find(c=>c.id===id)});return;
  }
  if(action==='category-remove') {
    const c=settingsDialogContext.category;
    reviewSettingsChange({title:'Remove unused category',detail:'Only this unused category is removed. Recorded cases and artwork are retained.',rows:[['Category',c.name,'Removed']],operation:()=>api.removeCategory(c.id,c.version)});return;
  }
  if(action==='retrieval-build'){openSettingsDialog('retrieval-build');return;}
  if(action==='retrieval-control'){
    const step=control.dataset.step;
    reviewSettingsChange({title:`${label(step)} local cache build`,detail:'Original limits, deadline and known usage remain saved.',rows:[['Build',id,step]],operation:()=>api.controlRetrievalBuild(id,{action:step})});return;
  }
  if(action==='collection-items') {const items=await api.collectionItems(id,Number(control.dataset.offset||0));openSettingsDialog('collection-items',{id,items});return;}
  if(action==='collection-job') {openSettingsDialog('collection-job');return;}
  if(action==='market-feed-job') {openSettingsDialog('collection-job',{marketFeedsOnly:true});return;}
  if(action==='mailbox-release'||action==='mailbox-configuration'){openSettingsDialog(action);return;}
  if(action==='mailbox-revoke') {
    const receipt=state.administration.integrations?.mailbox?.releases.find(r=>r.id===id);
    if(!receipt)throw new Error('Refresh the current saved mail profile approvals first.');
    reviewSettingsChange({title:'Revoke mail profile approval',detail:'This stops future account operations under this approval. Original messages, receipts and uncertain work remain saved.',rows:[['Sender',receipt.profile.sender,receipt.profile.sender],['Profile approval',receipt.status,'Revoked']],operation:()=>api.revokeMailboxProfile(id)});return;
  }
  if(action==='collection-control') {
    const step=control.dataset.step;
    if(step==='increase'){openSettingsDialog('collection-increase',{id});return;}
    reviewSettingsChange({title:`${label(step)} collection`,detail:'Saved evidence and cumulative allowance are retained. This starts no supplier correspondence.',rows:[['Job',id,step]],operation:()=>api.controlCollection(id,{action:step,reason:'Operator reviewed collection control'})});return;
  }
  if(action==='person') {
    const person=state.administration.people.find(p=>p.id===id);
    openSettingsDialog('person',{person}); return;
  }
  if(['role-info','configuration','dataset','dataset-decision','reviewer','run'].includes(action)) {
    openSettingsDialog(action,{id}); return;
  }
  if(action==='reset') {
    reviewSettingsChange({title:'Reset personal preferences',detail:'Restore default appearance, reading size, motion, companion and start destination. Cases, evidence, permissions and research records remain intact.',rows:[['Personal preferences','Your saved choices','Default personal choices']],confirm:'Reset preferences',operation:()=>persistPreferences({}, {reset:true})});return;
  }
  if(['validate','activate'].includes(action)) {
    const version=state.administration.configurations.find(c=>c.id===id);
    reviewSettingsChange({title:`${action==='validate'?'Validate':'Activate'} configuration v${version.version}`,detail:action==='validate'?'Operator validation checks this draft. It does not activate it.':'Release Owner activation changes the active configuration. External gates and buyer authority remain enforced.',rows:[['Version state',version.status,action==='validate'?'validated if checks pass':'active']],confirm:action==='validate'?'Validate draft':'Activate version',operation:()=>action==='validate'?api.validateConfiguration(id):api.activateConfiguration(id)});return;
  }
  if(action==='recovery') {
    reviewSettingsChange({title:'Run protected recovery',detail:'Check durable work across your permitted cases and resume eligible work. This does not release external sends or create commercial authority.',rows:[['Recovery','Not requested','Operator-authorized check']],confirm:'Run recovery',operation:async()=>{const result=await api.runRecovery();const count=result.resumable_cases?.length||0;state.settingsNotice=`Recovery checked ${count} resumable case${count===1?'':'s'}.`;return result;},success:null});return;
  }
  if(action==='runtime-resume-independent') {
    const current=state.administration?.runtime_control;
    const review=independentWorkReview(state.administration);
    if(!review.available)throw new Error(review.reason||'Independent work cannot be reviewed from the current Operations snapshot.');
    const ids=[...review.uncertainOperationIds];
    const payload={expected_version:current.version,reason:'Release Owner and Operator reviewed independent work with retained uncertain operations in Operations',uncertain_operation_ids:ids};
    reviewSettingsChange({title:'Reopen for independent work',
      detail:'This opens new dispatch for other eligible cases only. Retained uncertain operations and their cases stay blocked. Unknown usage, charges, holds, deadlines and limits remain unchanged. The server rechecks exact operation/case bindings, original-owner exit, current rights and account/shared/24-hour headroom. This sends no model request, retries no old work and performs no reconciliation or policy increase.',
      rows:[['Dispatch',current.state,'accepting for other eligible cases'],['Retained uncertain operations',`${ids.length} · ${ids.join(', ')}`,`${ids.length} · unchanged`],['Held cases','Blocked','Still blocked'],['Usage, charges and holds','Recorded / unknown','Unchanged'],['Rights and budgets','Current native checks','Still required; no limit increase']],confirm:'Open independent work',
      operation:async()=>{const result=await api.controlRuntime('resume-independent',payload);await workspaceAi?.refresh();return result;}});return;
  }
  if(action==='runtime-drain'||action==='runtime-resume') {
    const current=state.administration?.runtime_control;if(!current)return;
    const step=action==='runtime-drain'?'drain':'resume';
    reviewSettingsChange({title:step==='drain'?'Close new work and drain':'Reopen reviewed dispatch',
      detail:step==='drain'?'New dispatch closes across the API and workers. Existing receipts, queued work and uncertain outcomes stay saved. This does not confirm remote cancellation.':'The server rechecks the state version and refuses reopening while active or uncertain work or writer leases remain.',
      rows:[['Dispatch',current.state,step==='drain'?'draining':'accepting']],confirm:step==='drain'?'Drain work':'Reopen dispatch',
      operation:async()=>{const result=await api.controlRuntime(step,{expected_version:current.version,reason:'Release Owner reviewed shared dispatch '+step+' in Operations'});await workspaceAi?.refresh();return result;}});return;
  }
  if(action==='run-step') {
    const step=control.dataset.step;
    const operation={freeze:api.freezeAcademicRun,queue:api.queueAcademicRun,'attach-result':api.attachAcademicResult}[step];
    if(!operation)return;
    await settingsMutation(step==='attach-result'?'Existing result attached with its original claim limit.':`${label(step)} request recorded.`,async()=>{
      const result=await operation(id);
      if(result.validation?.valid===false)state.settingsNotice='Freeze blocked. The draft and validation errors were retained.';
      return result;
    },{dialog:false});return;
  }
  if(action==='edit-draft') {
    const ctx=settingsDialogContext;
    openSettingsDialog(ctx.review.backKind||'configuration',{draft:ctx.review.draft});state.settingsDirty=true;return;
  }
  if(action==='confirm') {
    const review=settingsDialogContext.review;
    await settingsMutation(review.success===null?state.settingsNotice:'Reviewed change saved.',review.operation);return;
  }
}
function handleSettingsFormSubmit(event) {
  event.preventDefault();
  const report=error=>{
      const form=event.target;
      let notice=form.querySelector('[data-settings-error]');
      if(!notice){notice=document.createElement('p');notice.dataset.settingsError='true';notice.setAttribute('role','alert');form.prepend(notice);}
      notice.textContent=error instanceof SyntaxError?'Invalid JSON. Correct the source configuration, then try again.':error.message;
      notice.tabIndex=-1;notice.focus();

  };
  try {const pending=handleSettingsSubmit(event.target);if(pending?.catch)pending.catch(report);}
  catch(error) {report(error);}
}
function handleSettingsSubmit(form) {
  const values=Object.fromEntries(new FormData(form));
  const kind=form.dataset.settingsForm;
  const context=settingsDialogContext;
  if(kind==='mailbox-release')return prepareMailboxApproval(form,values,context);
  if(kind==='mailbox-configuration') {
    const active=state.administration.configurations.find(c=>c.status==='active');
    if(!active)throw new Error('Review the current active configuration first.');
    const receipt=state.administration.integrations?.mailbox?.releases.find(r=>r.id===values.release_id&&r.status==='current');
    if(values.release_id&&!receipt)throw new Error('Refresh and choose a current exact mail profile approval.');
    const payload={expected_config_id:active.id,release_id:values.release_id||null,reason:values.reason};
    reviewSettingsChange({title:'Review mail configuration draft',detail:'Only this mail configuration changes in the draft. Separate validation and activation are required. No supplier delivery, source/use permission or account connection follows from creating the draft.',
      rows:[['Active version',`v${active.version}`,`Draft based on v${active.version}`],['Mail configuration',JSON.stringify(active.config.integrations?.mailbox||{}),JSON.stringify(receipt?{provider:'smtp_imap',enabled:true,profile:receipt.profile,release_id:receipt.id}:{provider:'sandbox',enabled:false})],['Reason','',values.reason]],
      confirm:'Create mail configuration draft',operation:()=>api.createMailboxConfiguration(payload)});return;
  }
  if(kind==='category') {
    const c=context.category||{};
    const file=new FormData(form).get('artwork');
    settingsMutation('Category saved.',async()=>{
      const asset=file?.size?await api.uploadArtwork(file):null;
      return api.saveCategory({name:values.name,description:values.description,accent:values.accent,sort_order:Number(values.sort_order),archived:values.archived==='true',artwork_asset_id:values.remove_artwork?null:asset?.id||c.artwork_asset_id||null,expected_version:c.version||null},c.id);
    });return;
  }
  if(kind==='retrieval-build') {
    const active=state.administration.configurations.find(c=>c.status==='active'),scope=state.administration.supplier_index?.configuration||{};
    if(!active)throw new Error('Review an active configuration first.');
    const payload={expected_config_id:active.id,request_key:crypto.randomUUID(),pool:values.pool,fixture:values.fixture==='true',case_id:values.case_id||null,category:scope.category||'Marketing & Media',area:scope.area||'Dubai',language:'en',max_sources:Number(values.max_sources),max_windows:Number(values.max_windows),seconds:Number(values.seconds)};
    reviewSettingsChange({title:'Review local cache build',detail:'Only this finite saved job is authorized. It starts no website collection or correspondence and does not promote hybrid search.',rows:[['Pool','No new build',label(payload.pool)],['Data class','',payload.fixture?'Fixture':'Recorded saved text'],['Time limit','',`${payload.seconds} seconds`]],operation:()=>api.startRetrievalBuild(payload)});return;
  }
  if(kind==='collection-job') {
    const index=state.administration.supplier_index||{},config=index.configuration||{};
    const key=form.dataset.requestKey||crypto.randomUUID();form.dataset.requestKey=key;
    const payload=collectionJobPayload(values,index,key);
    const source=index.profiles.find(p=>p.id===payload.source_id),automatic=payload.mode==='automatic_wider_web';
    reviewSettingsChange({title:'Review bounded discovery',detail:'Archive pages are selected automatically for wider-web recipes. The collection worker processes only this saved finite job. Supplier correspondence stays separate.',rows:[['Source recipe',source.label,source.label],['Collection type','No new job',automatic?'Automatic wider-web discovery':'Trusted source update'],['Scope',`${config.purchase||'Purchase not configured'} · ${config.area||'Area not configured'}`,`${config.purchase||'Purchase not configured'} · ${config.area||'Area not configured'}`],['Request limit','No new job',values.max_requests],['Response byte limit','No new job',values.max_bytes]],operation:()=>context?.researchGap?api.authorizeResearchCollection(context.researchGap.case_id,{gap_key:context.researchGap.gap_key,expected_coverage_hash:context.researchGap.coverage_hash,job:payload}):api.startCollection(payload)});return;
  }
  if(kind==='collection-increase') {
    const job=state.administration.supplier_index.jobs.find(j=>j.id===context.id);
    const before={...job.input,...job.usage.limits};
    const payload={action:'increase',max_requests:Number(values.max_requests),max_bytes:Number(values.max_bytes),reason:values.reason};
    reviewSettingsChange({title:'Review collection allowance',detail:'Used and uncertain resources remain counted. The deadline stays fixed; resume is a separate decision.',rows:[['Request limit',before.max_requests,payload.max_requests],['Byte limit',before.max_bytes,payload.max_bytes],['Reason','',payload.reason]],operation:()=>api.controlCollection(context.id,payload)});return;
  }
  if(kind==='configuration') {
    const base=state.administration.configurations.find(c=>c.status==='active')?.config||{};
    const payload=configurationPayload(values,base);
    const fields=[['category','Category',base.operating_scope?.category],['jurisdiction','Jurisdiction',base.operating_scope?.jurisdiction],...(Object.hasOwn(values,'goal_first_entry')?[['goal_first_entry','Goal-first entry',Boolean(base.goal_first_entry)]]:[]),['session_minutes','Session minutes',base.session_minutes],['case_days','Case retention · days',base.retention?.case_days],['access_audit_days','Access audit · days',base.retention?.access_audit_days],['research_days','Research records · days',base.retention?.research_days]];
    reviewSettingsChange({title:'Review configuration draft',detail:`Reason: ${values.reason}. The active version stays in place until separate validation and activation. English remains the validated language.`,rows:[...fields.map(([key,title,before])=>[title,before,values[key]]),...(values.supplier_index?[['Supplier research',JSON.stringify(base.integrations?.supplier_index||{}),values.supplier_index]]:[])],confirm:'Create configuration draft',back:true,draft:values,operation:()=>api.createConfiguration(payload)});return;
  }
  if(kind==='role'||kind==='grant') {
    const person=context.person;
    const payload=kind==='role'?{role:values.role,enabled:values.enabled==='true'}:{case_id:values.case_id,access_level:values.access_level||null};
    const before=kind==='role'?(person.roles.includes(values.role)?'Granted':'Not granted'):person.case_access.find(g=>g.case_id===values.case_id)?.access_level||'No grant';
    reviewSettingsChange({title:kind==='role'?'Review role change':'Review case grant',detail:`Person: ${person.display_name}. One responsibility or case grant changes in this operation. The server enforces scope and the last-administrator guard.`,rows:[[kind==='role'?label(values.role):state.administration.cases.find(c=>c.id===values.case_id)?.title,before,kind==='role'?(payload.enabled?'Granted':'Removed'):payload.access_level||'Removed']],operation:()=>kind==='role'?api.setMembershipRole(person.id,payload):api.setCaseAccess(person.id,payload)});return;
  }
  const operations={
    dataset:()=>api.requestAcademicDataset({track:values.track,name:values.name,source_key:values.source_key,permission_basis:values.permission_basis,intended_use:values.intended_use}),
    'dataset-decision':()=>api.decideAcademicDataset(context.id,{decision:values.decision,permission_basis:values.permission_basis}),
    reviewer:()=>api.assignAcademicReviewer({track:values.track,principal_id:values.principal_id,review_role:values.review_role}),
    run:()=>api.createAcademicRun(academicRunPayload(values,state.academicSettings.registry.allowed_jobs)),
  };
  if(operations[kind]) settingsMutation('Research record saved.',operations[kind]);
}

async function prepareMailboxApproval(form,values,context) {
    if(!values.terms_and_source_rights_confirmed)throw new Error('Explicit receiving-service, source and use review is required.');
    if(!values.expires_at||!Number.isFinite(new Date(values.expires_at).getTime()))throw new Error('Choose an explicit approval expiry in your local time.');
    if(state.busy)return;
    const controls=[...form.querySelectorAll('input,textarea,select,button')];
    let preview;
    try {state.busy=true;controls.forEach(c=>c.disabled=true);preview=await api.previewMailboxProfile(mailboxProfilePayload(values));}
    finally {state.busy=false;controls.forEach(c=>{if(c.isConnected)c.disabled=false;});}
    if(settingsDialogContext!==context)return;
    const payload={request_key:crypto.randomUUID(),expected_binding:preview.binding,profile:preview.profile,
      expires_at:new Date(values.expires_at).toISOString(),reason:values.reason,terms_and_source_rights_confirmed:true};
    reviewSettingsChange({title:'Review exact mail profile approval',detail:'This records only the reviewed finite profile and source/use statement. It connects to no account, changes no active configuration and starts no conversation.',
      rows:[...Object.entries(preview.profile).map(([key,value])=>[label(key),'No new profile approval',value??'Unknown']),['Expiry','No new approval',payload.expires_at],['Review basis','',payload.reason]],
      confirm:'Record mail profile approval',back:true,backKind:'mailbox-release',draft:values,operation:()=>api.approveMailboxProfile(payload)});return;
}

async function openCase(id, requested = "desk", navigate = true, supplierId = null, recordTarget = null, {commandHandoff = false, deferCaseList = false} = {}) {
  if (navigate && !canNavigate()) return;
  const epoch = ++state.openEpoch;
  const editEpoch = state.editEpoch;
  const [data, knowledge] = await Promise.all([api.getCase(id), api.getKnowledge(id)]);
  if (epoch !== state.openEpoch) return;
  if (editEpoch !== state.editEpoch) { toast("Navigation paused because you started editing. Your edits are still here."); return; }
  if (commandHandoff) {
    const destination = commandCaseDestination(data);
    if (destination.view === "engage") {
      state.dirty = false;
      return openEngage(new URLSearchParams(destination), navigate);
    }
    requested = destination.view;
  }
  const target=recordTarget||(supplierId?{kind:'supplier',case_id:id,supplier_id:supplierId}:null);
  const resolved=target?validateRecordTarget(data,target):null;
  if(resolved){if(recordTarget)requested=resolved.tab;supplierId=resolved.supplier;}
  const transition=inlineAgentCase()&&requested.startsWith('agent-')&&requested!==state.tab?await foldAgentWorkspace({target:requested.slice(6)}):null;
  if(epoch!==state.openEpoch||editEpoch!==state.editEpoch){transition?.cancel();return;}
  state.agentRosterVisible=false;
  state.recordTarget=recordTarget;
  const sameCase = state.current?.id === id;
  state.current = { ...data, reusable_knowledge: knowledge.candidates };
  state.tab = aliases[requested] || requested;
  if(data.goal_first&&state.tab==='desk'&&!state.portfolioContext)state.tab='agent-brief';
  if (!TABS.includes(state.tab)) state.tab = "desk";
  state.supplier = supplierId || (sameCase ? state.supplier : null);
  try {
    showPage("case"); renderCase(); updateUrl(navigate ? "push" : "replace");
    await transition?.open();
  } finally {transition?.cancel();}
  if(epoch!==state.openEpoch)return;
  if (state.tab==='agent-research' && state.researchHandoff?.id===id) {
    focusResearchComposer(state.researchHandoff);
    state.researchHandoff = null;
  } else if (inlinePortfolioCase()) $("portfolio-case-slot")?.scrollIntoView({block:"nearest",behavior:motionIsReduced()?"auto":"smooth"});
  else if (inlineAgentCase()) focusAgentWorkspace();
  else window.scrollTo(0, 0);
  if (deferCaseList) void refreshCases({silent:true});
  else await refreshCases({silent:true});
  if(epoch!==state.openEpoch || state.current?.id!==id)return;
  const targetSection = { requirements: "requirements-editor", authority: "case-authority", activity: "case-activity", knowledge: "reusable-knowledge" }[requested];
  if (targetSection && revealCaseSection(targetSection)) return;
  $('workspace-title').setAttribute('tabindex','-1');
  if(recordTarget) revealRecordTarget(recordTarget);
  else if(!inlineAgentCase()){$('workspace-title').setAttribute('tabindex','-1');$('workspace-title').focus({preventScroll:true});}
}
async function openCaseLocation(params) {
  let requestedUrl = location.href;
  const editEpoch = state.editEpoch;
  let epoch = ++state.openEpoch;
  try {
    if(PORTFOLIO_PAGES.has(params.get('portfolio'))){await openPortfolio(params.get('portfolio'),false,{supplierView:'cases',recordId:params.get('record')||'',categoryId:params.get('category_id')||'',query:params.get('q')||'',dataClass:params.get('data_class'),region:params.get('region'),stage:params.get('stage'),state:params.get('state'),mapRegion:params.get('map_region')});state.portfolioContext=state.portfolioExpanded?.caseData?.id===params.get('case')?{page:params.get('portfolio')}:null;requestedUrl=location.href;}
    else state.portfolioContext=null;
    applyDeskParams(params);
    const requested = params.get("view") || params.get("tab") || "desk";
    const record = recordTargetFromParams(params);
    const tab = aliases[requested] || requested;
    // Keep supplier context in an explicit case view; record links retain their destination.
    const explicitView = params.has('view') || params.has('tab');
    const target = record?.kind === 'supplier' && explicitView && TABS.includes(tab) && tab !== 'suppliers' ? null : record;
    const request = openCase(params.get("case"), requested, false, params.get("supplier"), target);
    epoch = state.openEpoch;
    await request;
    if (epoch === state.openEpoch && editEpoch !== state.editEpoch && location.href === requestedUrl) updateUrl("replace");
  } catch (error) {
    if (epoch !== state.openEpoch || location.href !== requestedUrl) return;
    if (editEpoch !== state.editEpoch) {
      updateUrl("replace");
      toast("Navigation paused because you started editing. Your edits are still here.");
      return;
    }
    showRecordUnavailable(error);
  }
}
function showRecordUnavailable(error) {
  ++state.openEpoch;
  state.current = null;
  state.supplier = null;
  state.recordTarget = null;
  state.dirty = false;
  showPage("unavailable");
  $("global-error").hidden = true;
  $("refresh-notice").hidden = true;
  $("secondary-workspace").innerHTML = `<section class="saved-search-error" role="alert"><h2 tabindex="-1" data-record-unavailable>Requested record is unavailable</h2><p>${escape(error.message || "The saved record could not be opened.")}</p><p>Use the sidebar to return to saved work.</p></section>`;
  $("secondary-workspace").querySelector("[data-record-unavailable]").focus();
}

function revealRecordTarget(target) {
  if(target.kind==='evidence') {
    const source=state.current.evidence.find(item=>item.id===target.evidence_id);
    openSource(renderEvidenceSource(source,state.current),null);
    const heading=$("evidence-detail").querySelector("h2");heading?.setAttribute("tabindex","-1");heading?.focus({preventScroll:true});return;
  }
  const selector=target.kind==='quotation'?`[data-quotation-id="${CSS.escape(target.quotation_id)}"]`:target.kind==='reply'?`[data-message-id="${CSS.escape(target.message_id)}"]`:'#supplier-detail h2';
  const node=$('tab-content').querySelector(selector);
  if(node){node.setAttribute('tabindex','-1');node.scrollIntoView({block:'center'});node.focus({preventScroll:true});}
  else $('workspace-title').focus({preventScroll:true});
}
function revealCaseSection(id) {
  const target = $(id);
  if (!target) return;
  target.setAttribute("tabindex", "-1");
  target.scrollIntoView({ block: "start" });
  target.focus({ preventScroll: true });
  return true;
}

function workScroll(id) {const root=$(id);return root?.querySelector?.('.sheet-viewport')||root;}
const composerEdits=new WeakMap();
const chatComposerIds=new Set(['goal-chat-form','agent-conversation-form','research-prepare-form','research-chat-reply','research-fresh-form']);
function composerHasUnsavedInput(form) {
  const message=form.elements.message;
  if(message.value.trim())return true;
  return [...form.querySelectorAll('input,textarea,select')].some(field=>{
    if(field===message||['hidden','button','submit','reset'].includes(field.type))return false;
    if(field.type==='file')return Boolean(field.files?.length);
    if(['checkbox','radio'].includes(field.type))return field.checked!==field.defaultChecked;
    return typeof field.defaultValue!=='string'||field.value!==field.defaultValue;
  });
}
function composerOtherEdits(form) {
  return [...$('tab-content').querySelectorAll('[data-unsaved="true"]')].some(node=>node!==form)
    || Boolean($('goal-case-editor')?.hidden===false&&$('goal-case-editor').querySelector('form'))
    || Boolean(state.directory?.editing);
}
function adoptComposerDraft(form,otherDirty=false) {
  if(!chatComposerIds.has(form?.id)||!form.elements?.message)return;
  if(composerHasUnsavedInput(form)){
    form.dataset.unsaved='true';composerEdits.set(form,{epoch:state.editEpoch,otherDirty:Boolean(otherDirty)});state.dirty=true;
  }else {delete form.dataset.unsaved;if(otherDirty)state.dirty=true;}
}
function markComposerUnsaved(form) {
  if(!chatComposerIds.has(form?.id)||!form.elements?.message)return false;
  const prior=composerEdits.get(form),ownsDirty=Boolean(state.dirty&&prior?.epoch===state.editEpoch&&!prior.otherDirty);
  const otherDirty=state.dirty&&!ownsDirty;
  state.editEpoch+=1;
  if(composerHasUnsavedInput(form)){
    form.dataset.unsaved='true';composerEdits.set(form,{epoch:state.editEpoch,otherDirty});state.dirty=true;
  }else {
    delete form.dataset.unsaved;
    if(ownsDirty&&!composerOtherEdits(form))state.dirty=false;
    composerEdits.delete(form);
  }
  return true;
}
let sourceReadIntent=0;
let sourceReturnTop=0,researchReturnTop=0,sourceReturnPageY=0,researchReturnPageY=0;
let sourceReturnChat=false,researchReturnChat=false,researchSourceTrigger=null;
function showChatWork(pane,open,{focus=true}={}) {
  const chat=pane?.closest?.('.unified-chat-layout')?.querySelector('.specialist-conversation');
  if(!chat)return;
  const toggle=chat.querySelector('[data-chat-work]');
  if(pane.hasAttribute?.('data-chat-side-panel')){
    pane.hidden=!open;
    if(toggle){
      toggle.setAttribute('aria-expanded',String(open));
      toggle.textContent=open?'Hide details':'Show details';
    }
    if(focus)toggle?.focus({preventScroll:true});
    return;
  }
  chat.hidden=open;
  pane.hidden=!open;
  if(focus)(open?pane.querySelector('[data-chat-back]'):toggle)?.focus();
}
function captureView() {
  const active = document.activeElement;
  return {
    scrollY: window.scrollY,
    conversationDrafts: ['agent-conversation-form','research-prepare-form','research-chat-reply','research-fresh-form'].map(id=>$(id)).filter(form=>form?.elements?.message).map(form=>({id:form.id,message:form.elements.message.value,quoteFiles:form.elements.files?.files?.length?form.elements.files:null,requestKey:form.dataset.requestKey,chatRequest:form.dataset.chatRequest,chatMessage:form.dataset.chatMessage,unsaved:form.dataset.unsaved,otherDirty:composerOtherEdits(form)||Boolean(state.dirty&&(!composerEdits.has(form)||composerEdits.get(form).epoch!==state.editEpoch||composerEdits.get(form).otherDirty)),limits:Object.fromEntries(['max_requests','minutes'].filter(name=>form.elements[name]).map(name=>[name,form.elements[name].value]))})),
    researchScroll: $('research-conversation-scroll') ? {
      top:$('research-conversation-scroll').scrollTop,
      bottom:$('research-conversation-scroll').scrollHeight-$('research-conversation-scroll').scrollTop-$('research-conversation-scroll').clientHeight<48,
      workOpen:!$('research-work-scroll').hidden,
      workTop:workScroll('research-work-scroll').scrollTop,
      section:$('research-work-scroll').dataset?.sheetView,
      openGaps:[...($('tab-content').querySelectorAll?.('[data-explore-gap][aria-expanded="true"]') || [])].map(button=>button.dataset.exploreGap),
      evidenceTurn:$('research-inline-inspection').dataset.evidenceTurn,
      evidenceSource:$('research-inline-inspection').dataset.evidenceSource,
      onlineSource:$('research-inline-inspection').dataset.onlineSource,
      source:$('research-inline-inspection').dataset.source,
      detail:$('research-inline-inspection').dataset.detail,
    } : null,
    agentScroll: $('agent-conversation-scroll') ? {
      top:$('agent-conversation-scroll').scrollTop,
      bottom:$('agent-conversation-scroll').scrollHeight-$('agent-conversation-scroll').scrollTop-$('agent-conversation-scroll').clientHeight<48,
      workOpen:!$('agent-work-scroll').hidden,
      workTop:workScroll('agent-work-scroll').scrollTop,
      section:$('agent-work-scroll').dataset?.sheetView,
      sourceHtml:$('agent-inline-inspection').hidden?'':$('agent-inspection-content').innerHTML,
      sourceJob:$('agent-inspection-content').querySelector?.('[data-saved-job]')?.dataset?.savedJob,
    } : null,
    researchSelected: [...$("tab-content").querySelectorAll("[data-research-select]:checked")].map(node=>node.dataset.researchSelect),
    focus: active?.id ? { kind: "id", value: active.id } : active?.name ? { kind: "name", value: active.name } : active?.dataset?.action ? { kind: "action", value: active.dataset.action } : null,
  };
}
function restoreView(view) {
  if (!view) return;
  for(const draft of view.conversationDrafts||[]){
    const form=$(draft.id);if(!form)continue;form.elements.message.value=draft.message;
    for(const [name,value] of Object.entries(draft.limits||{}))if(form.elements[name])form.elements[name].value=value;
    if(draft.quoteFiles && form.elements.files?.hasAttribute('data-quote-files')){form.elements.files.replaceWith(draft.quoteFiles);syncQuoteFiles(draft.quoteFiles);}
    if(draft.requestKey)form.dataset.requestKey=draft.requestKey;
    if(draft.chatRequest){form.dataset.chatRequest=draft.chatRequest;form.dataset.chatMessage=draft.chatMessage;}
    if(draft.unsaved)adoptComposerDraft(form,draft.otherDirty);sizeChatInput(form.elements.message);
  }
  for(const node of $("tab-content").querySelectorAll("[data-research-select]")) node.checked = view.researchSelected?.includes(node.dataset.researchSelect) || false;
  updateResearchSelection();
  if(view.researchScroll && $('research-conversation-scroll')) {
    const saved=view.researchScroll, conversation=$('research-conversation-scroll');
    showChatWork($('research-work-scroll'),saved.workOpen,{focus:false});
    if(saved.section)openWorkSection($('research-work-scroll'),saved.section,{focus:false});
    for (const button of $('tab-content').querySelectorAll?.('[data-explore-gap]') || []) {
      if (!saved.openGaps?.includes(button.dataset.exploreGap)) continue;
      const gaps = $(button.dataset.exploreGap);
      if (gaps) {
        gaps.hidden = false;
        button.setAttribute('aria-expanded','true');
      }
    }
    conversation.scrollTop=saved.bottom?conversation.scrollHeight:saved.top;
    if(saved.evidenceTurn&&saved.evidenceSource){
      const turn=state.current.specialist_chats?.research?.turns.find(turn=>turn.id===saved.evidenceTurn);
      if(turn?.content?.case_id===state.current.id)openResearchEvidenceInspection(researchEvidenceSource(turn.content,saved.evidenceSource),{turn:saved.evidenceTurn,source:saved.evidenceSource},null,false);
    }else if(saved.onlineSource){
      const source=state.current.research_online?.sources.find(source=>source.id===saved.onlineSource);
      openResearchEvidenceInspection(source?currentResearchSource(source):'<h2>Source unavailable</h2><p>The current source support changed.</p>',{online:saved.onlineSource},null,false);
    }else if((saved.source||saved.detail) && ($('research-inline-inspection').hidden || $('research-inline-inspection').dataset.source!==(saved.source||'') || $('research-inline-inspection').dataset.detail!==(saved.detail||''))) openResearchInspection(saved.source,saved.detail,false);
    if(!saved.workOpen)showChatWork($('research-work-scroll'),false,{focus:false});
    workScroll('research-work-scroll').scrollTop=saved.workTop;
  }
  if(view.agentScroll && $('agent-conversation-scroll')) {
    const saved=view.agentScroll,conversation=$('agent-conversation-scroll');
    showChatWork($('agent-work-scroll'),saved.workOpen,{focus:false});
    if(saved.section)openWorkSection($('agent-work-scroll'),saved.section,{focus:false});
    conversation.scrollTop=saved.bottom?conversation.scrollHeight:saved.top;
    if(saved.sourceHtml&&$('agent-inline-inspection').hidden)openSource(saved.sourceJob?renderSavedJob(state.current,saved.sourceJob):saved.sourceHtml,null,false);
    workScroll('agent-work-scroll').scrollTop=saved.workTop;
  }
  window.scrollTo(0, view.scrollY);
  if (view.focus) {
    const selector = view.focus.kind === "id" ? `#${CSS.escape(view.focus.value)}` : view.focus.kind === "name" ? `[name="${CSS.escape(view.focus.value)}"]` : `[data-action="${CSS.escape(view.focus.value)}"]`;
    $("tab-content").querySelector(selector)?.focus({ preventScroll: true });
  }
}
async function refreshCurrent({ preserve = true, isCurrent = () => true, deferCaseList = false } = {}) {
  if (!state.current) return false;
  const caseId = state.current.id, epoch = state.openEpoch, editEpoch=state.editEpoch;
  const view = preserve ? captureView() : null;
  const [data, knowledge] = await Promise.all([api.getCase(caseId), api.getKnowledge(caseId)]);
  if (state.current?.id !== caseId || state.openEpoch !== epoch) return false;
  if(state.editEpoch!==editEpoch) {
    const notice=$('refresh-notice'),copy=notice.querySelector?.('span');
    if(copy)copy.textContent='Your newer edits are kept. Refresh the saved state after finishing them.';
    notice.hidden=false;return false;
  }
  if(!isCurrent())return false;
  state.current = { ...data, reusable_knowledge: knowledge.candidates };
  if(inlinePortfolioCase())state.portfolioExpanded.caseData=data;
  if(data.goal_first&&state.tab==='desk'&&!state.portfolioContext){state.tab='agent-brief';showPage('case');}
  renderCase(); restoreView(view); updateUrl("replace");
  if (deferCaseList) {
    void refreshCases({silent:true});
    if (data.research?.state?.index_only && ['queued','running'].includes(data.research.status)) {
      setTimeout(() => {
        if (state.openEpoch === epoch && state.current?.id === caseId && state.tab === 'agent-research') void poll();
      }, 550);
    }
  } else await refreshCases({silent:true});
  return true;
}
async function refreshAiSetup() {
  const otherEdits=[...$("tab-content").querySelectorAll('[data-unsaved="true"]')].some(node=>!['agent-conversation-form','research-prepare-form'].includes(node.id));
  if(otherEdits){toast('AI setup checked. Save your other edits before refreshing the case.');return false;}
  const version=aiSetupViewVersion();
  if(await refreshCurrent({isCurrent:()=>aiSetupViewVersion()===version})===false)return false;
  state.dirty=Boolean($("tab-content").querySelector('#agent-conversation-form[data-unsaved="true"],#research-prepare-form[data-unsaved="true"]'));
  return true;
}
function aiSetupViewVersion(){return `${state.openEpoch}:${state.editEpoch}:${sourceReadIntent}:${state.tab}`;}
async function mutation(button, container, operation, {conversation=false}={}) {
  if (state.busy) return;
  const unsaved = [...$("tab-content").querySelectorAll('[data-unsaved="true"]')];
  if (state.page === "case" && unsaved.some((node) => node !== container && !container?.contains(node))) {
    toast("Save your other edits before this action. Your unsaved wording is still here.");
    return;
  }
  state.busy = true;
  if(state.current?.goal_first&&!conversation)setGoalBusy(true);
  const controls = [...(conversation?container:$("tab-content")).querySelectorAll(conversation?"button":"button:not([data-nlp-results]),input,select,textarea")].map((node) => [node, node.disabled]);
  controls.forEach(([node]) => { node.disabled = true; });
  const old = button?.textContent, chatSend=button?.classList?.contains('chat-send');
  if (button) { button.disabled = true; if(!chatSend)button.textContent = "Working…"; }
  if(['research-prepare-form','research-start-form','agent-research-form','research-chat-approval'].includes(container?.id)) {
    showResearchPending(container.id==='research-prepare-form'?'Interpreting your research request':['research-start-form','research-chat-approval'].includes(container.id)?'Preparing the research plan':'Searching the available source',container.id==='research-prepare-form'?container.elements.message.value:'');
  }
  if($('agent-pending')) {
    const labels={'agent-conversation-form':replyWork,'agent-brief-form':'Preparing proposed requirements','agent-document-form':'Saving and reviewing the offer'};
    const pendingLabel=labels[container?.id]||(button?.dataset.action==='qualify'?'Checking current supplier evidence':container?.dataset.generation?'Preparing editable wording':null);
    if(pendingLabel)showAgentPending(pendingLabel,container?.id==='agent-conversation-form'?container.elements.message.value:'');
  }
  container?.querySelectorAll(".form-error,.generation-error").forEach((node) => (node.hidden = true));
  let operationFailed=false;
  try { await operation(); } catch (error) {
    operationFailed=true;
    if(error.aiAssistance && state.current && container?.id!=='research-chat-approval'){
      const view=captureView();state.current[container?.id==='research-prepare-form'?'research_assistance':'ai_assistance']=error.aiAssistance;
      renderCase();restoreView(view);container=container?.id?$(container.id):null;
    }
    if(state.current?.goal_first)briefWork?.fail();
    if(container?.id==='goal-chat-form'&&container.isConnected===false)container=$('goal-chat-form');
    if(conversation&&container?.id&&container.isConnected===false)container=$(container.id)||container;
    showError(error, container);
  }
  finally {
    state.busy = false;
    // A scope answer can redraw Research during this send. Release the new
    // composer through the same editor-aware guard that locked it on render.
    const lockedResearch=container?.id==='research-fresh-form' && $('research-fresh-form')?.inert;
    if(state.current?.goal_first&&(!conversation||lockedResearch))setGoalBusy(false);
    if(!operationFailed&&state.current?.goal_first&&['goal-chat-form','goal-ai-form','goal-ai-editor-form'].includes(container?.id)) {
      const next=$('goal-ai-form')?.querySelector('input[name="terms"]')||$('goal-message');
      next?.focus({preventScroll:true});
    }
    clearResearchPending();
    clearAgentPending();
    controls.forEach(([node, disabled]) => { if (node.isConnected) node.disabled = disabled; });
    if (button?.isConnected) { button.disabled = controls.find(([node])=>node===button)?.[1]??false; if(!chatSend)button.textContent = old; }
    if(container?.id==='agent-document-form'){
      const primary=container.querySelector('[data-submit-offer-review]');
      if(primary?.dataset.withheldLock==='true'){
        primary.disabled=container.dataset.reviewWithheld==='true'||state.current?.status==='stopped';
        if(container.dataset.reviewWithheld!=='true')delete primary.dataset.withheldLock;
      }
    }
    if(['agent-conversation-form','research-prepare-form','research-chat-reply','research-fresh-form'].includes(container?.id)) {
      const composer=document.querySelector(`#${container.id} textarea[name="message"]`);
      if(composer&&!composer.disabled&&(!conversation||container.contains(document.activeElement)||document.activeElement===document.body))composer.focus({preventScroll:true});
    }
  }
}
async function createCase(payload, file) {
  const created = await api.createCase(payload);
  await openCase(created.id, "requirements", false);
  if (file?.size) {
    try { await api.uploadDocument(created.id, file); await refreshCurrent(); revealCaseSection("requirements-editor"); }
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
    updated?.querySelector("[data-draft-body]")?.focus();
    toast(result.status === "failed" ? "Generation did not complete. Saved text and edited drafts are retained." : "Draft ready for review. Commercial fields are unchanged.");
  });
}
function revealInspectionHeading(heading) {
  heading?.setAttribute('tabindex','-1');heading?.focus({preventScroll:true});
  const top=heading?.getBoundingClientRect?.().top,headerBottom=$('workspace-header')?.getBoundingClientRect?.().bottom||0;
  if(Number.isFinite(top))window.scrollTo(0,Math.max(0,(window.scrollY||0)+top-headerBottom-12));
}
function openSource(html, trigger, focus=true) {
  if(focus)sourceReadIntent+=1;
  if(state.current?.goal_first&&goalFirst?.inspectSource?.(html,trigger,focus))return;
  if($('agent-inline-inspection')) {
    if(focus){sourceReturnChat=$('agent-work-scroll')?.hidden===true;sourceReturnTop=workScroll('agent-work-scroll').scrollTop;sourceReturnPageY=window.scrollY;sourceReturnFocus=trigger;}
    showChatWork($('agent-work-scroll'),true,{focus:false});
    $('agent-inspection-content').innerHTML=html;
    $('agent-work-content').hidden=true;$('agent-inline-inspection').hidden=false;
    if(focus){workScroll('agent-work-scroll').scrollTop=0;revealInspectionHeading($('agent-inspection-content').querySelector('h2'));}
    return;
  }
  sourceReturnFocus = trigger;
  $("evidence-detail").innerHTML = html;
  $("evidence-drawer").showModal();
  $("close-drawer").focus();
}
function closeAgentSource() {
  sourceReadIntent+=1;
  $('agent-inline-inspection').hidden=true;$('agent-work-content').hidden=false;
  if(typeof sourceReturnChat!=='undefined'&&sourceReturnChat)showChatWork($('agent-work-scroll'),false,{focus:false});
  workScroll('agent-work-scroll').scrollTop=sourceReturnTop;
  window.scrollTo(0,sourceReturnPageY);
  let trigger=sourceReturnFocus;
  if(trigger&&!trigger.isConnected){
    const identity=[['agentJob','data-agent-job'],['evidence','data-evidence'],['document','data-document'],['advisorySource','data-advisory-source']].find(([key])=>trigger.dataset?.[key]);
    trigger=identity?$('tab-content').querySelector(`[${identity[1]}="${CSS.escape(trigger.dataset[identity[0]])}"]`):null;
  }
  trigger?.focus({preventScroll:true});
}
function setPendingHeading(label) {
  const indicator=$('tab-content').querySelector?.('.agent-heading-state');
  if(indicator){indicator.dataset.priorHidden=String(Boolean(indicator.hidden));indicator.hidden=false;indicator.dataset.priorState=indicator.dataset.workState;indicator.dataset.workState='working';indicator.dataset.priorLabel=indicator.lastChild.textContent;indicator.lastChild.textContent=label;}
}
function showAgentPending(label,message='') {
  const host=$('agent-pending');if(!host)return;
  const stage=state.tab?.slice(6),values=state.preferences?.values;
  host.innerHTML=(message?renderMessage(stage,values,formatReply(message),{buyer:true,label:'You · sending',status:'sending'}):'')+renderPending(label,stage,values);
  host.querySelectorAll?.('.conversation-turn').forEach(node=>node.dataset.messageArrival='true');
  host.hidden=false;const pane=$('agent-conversation-scroll');pane.setAttribute('aria-busy','true');pane.scrollTop=pane.scrollHeight;
  setPendingHeading(label);
}
function clearAgentPending() {
  const host=$('agent-pending');if(host)host.hidden=true;$('agent-conversation-scroll')?.removeAttribute('aria-busy');
  const indicator=$('tab-content').querySelector?.('.agent-heading-state');
  if(indicator?.dataset.priorState){indicator.hidden=indicator.dataset.priorHidden==='true';delete indicator.dataset.priorHidden;indicator.dataset.workState=indicator.dataset.priorState;indicator.lastChild.textContent=indicator.dataset.priorLabel;delete indicator.dataset.priorState;delete indicator.dataset.priorLabel;}
}
function updateResearchSelection() {
  const count=$("tab-content").querySelectorAll('[data-research-select]:checked').length;
  const button=$("tab-content").querySelector('[data-action="research-handoff"]');
  if(button) button.disabled=count===0;
  if($("research-selected-count")) $("research-selected-count").textContent=count?`${count} ${count===1?'company':'companies'} selected`:'Select companies to keep for qualification.';
}
// A pending transport request is visible; private model reasoning is never displayed.
let researchPendingCaptions=[];
function showResearchPending(label, message='') {
  const host=$('research-pending');if(!host)return;
  for(const node of $('research-conversation-scroll').querySelectorAll('[data-research-attempt]')){
    if(!researchPendingCaptions.some(([saved])=>saved===node))researchPendingCaptions.push([node,node.hidden]);
    node.hidden=true;
  }
  const values=state.preferences?.values;
  host.innerHTML=(message?renderMessage('research',values,formatReply(message),{buyer:true,label:'You · sending',status:'sending'}):'')+researchPending(label,'research',values);
  host.querySelectorAll?.('.conversation-turn').forEach(node=>node.dataset.messageArrival='true');
  host.hidden=false;$('research-conversation-scroll').setAttribute('aria-busy','true');
  const pane=$('research-conversation-scroll');pane.scrollTop=pane.scrollHeight;
  setPendingHeading(label);
}
function clearResearchPending() {
  const host=$('research-pending');if(host)host.hidden=true;
  $('research-conversation-scroll')?.removeAttribute('aria-busy');
  for(const [node,hidden] of researchPendingCaptions)if(node.isConnected)node.hidden=hidden;
  researchPendingCaptions=[];
}
function openResearchInspection(source, detail, focus=true, trigger=null, html=null) {
  const panel=$('research-inline-inspection');if(!panel)return false;
  if(focus){sourceReadIntent+=1;researchSourceTrigger=trigger;}
  if(focus)researchReturnChat=$('research-work-scroll')?.hidden===true;
  panel.dataset.source=source||'';panel.dataset.detail=detail||'';
  delete panel.dataset.evidenceTurn;delete panel.dataset.evidenceSource;delete panel.dataset.onlineSource;
  if(focus){researchReturnTop=workScroll('research-work-scroll').scrollTop;researchReturnPageY=window.scrollY;}
  showChatWork($('research-work-scroll'),true,{focus:false});
  $('research-inspection-content').innerHTML=html??(source?researchSource(state.current,source):detail==='allowance'?researchAllowance(state.current):researchActivity(state.current));
  $('research-work-content').hidden=true;panel.hidden=false;
  if(focus) {
    workScroll('research-work-scroll').scrollTop=0;
    const heading=panel.querySelector('h2');
    if($('research-work-scroll')?.hasAttribute?.('data-chat-side-panel')){
      heading?.setAttribute('tabindex','-1');
      heading?.focus({preventScroll:true});
    }else revealInspectionHeading(heading);
  }
  return true;
}
function openResearchEvidenceInspection(html,reference,trigger,focus=true) {
  if(!openResearchInspection(null,'evidence',focus,trigger,html)){openSource(html,trigger,focus);return;}
  const panel=$('research-inline-inspection');
  if(reference.turn){panel.dataset.evidenceTurn=reference.turn;panel.dataset.evidenceSource=reference.source;}
  if(reference.online)panel.dataset.onlineSource=reference.online;
}
function closeResearchInspection() {
  sourceReadIntent+=1;
  const panel=$('research-inline-inspection'),source=panel.dataset.source,detail=panel.dataset.detail;
  const evidenceTurn=panel.dataset.evidenceTurn,evidenceSource=panel.dataset.evidenceSource,onlineSource=panel.dataset.onlineSource;
  panel.hidden=true;delete panel.dataset.source;delete panel.dataset.detail;$('research-work-content').hidden=false;
  delete panel.dataset.evidenceTurn;delete panel.dataset.evidenceSource;delete panel.dataset.onlineSource;
  const work=$('research-work-scroll');
  if(!work?.hasAttribute?.('data-chat-side-panel')&&researchReturnChat)showChatWork(work,false,{focus:false});
  workScroll('research-work-scroll').scrollTop=researchReturnTop;
  window.scrollTo(0,researchReturnPageY);
  const selector=evidenceTurn?`[data-research-evidence-turn="${CSS.escape(evidenceTurn)}"][data-research-evidence-source="${CSS.escape(evidenceSource)}"]`:onlineSource?`[data-research-online-source="${CSS.escape(onlineSource)}"]`:source?`[data-research-source="${CSS.escape(source)}"]`:`[data-research-detail="${CSS.escape(detail)}"]`;
  const trigger=typeof researchSourceTrigger!=='undefined'&&researchSourceTrigger?.isConnected?researchSourceTrigger:$('tab-content').querySelector(selector);
  researchSourceTrigger=null;
  trigger?.focus({preventScroll:true});
}
function showAgentSection(pane,section,{targetId}={}) {
  if(!pane)return;
  showChatWork(pane,true,{focus:false});
  const research=pane.id==='research-work-scroll';
  const inspection=$(research?'research-inline-inspection':'agent-inline-inspection');
  if(inspection){inspection.hidden=true;delete inspection.dataset.source;delete inspection.dataset.detail;delete inspection.dataset.evidenceTurn;delete inspection.dataset.evidenceSource;delete inspection.dataset.onlineSource;}
  $(research?'research-work-content':'agent-work-content').hidden=false;
  openWorkSection(pane,section,{targetId});
}
async function refreshShortlist(id, epoch, supplierId) {
  const current = () => state.current?.id===id && state.openEpoch===epoch;
  if (!current() || !(await refreshCurrent({isCurrent:current})) || !current()) return;
  const research = $("research-work-scroll");
  showAgentSection(research || $("agent-work-scroll"), research?"research-saved-tools":"agent-work-tools", {targetId:"supplier-shortlist"});
  const list = $("supplier-shortlist");
  const row = [...(list?.querySelectorAll("[data-shortlist-id]") || [])].find(x=>x.dataset.shortlistId===supplierId);
  const heading=row?.querySelector(".si-heading");
  if (heading) {
    heading.setAttribute("aria-expanded","true");
    heading.nextElementSibling.hidden=false;
  }
  const target = heading || list?.querySelector('[data-action="qualify"]');
  target?.focus({preventScroll:true});
  target?.scrollIntoView({block:"nearest"});
}

async function contentClick(event) {
  if(state.current?.goal_first&&await goalFirst.click(event))return;
  const button = event.target.closest("button");
  if (!button || !state.current) return;
  if (button.dataset.siExpand!==undefined) {
    const panel=button.nextElementSibling;
    panel.hidden=!panel.hidden;
    button.setAttribute("aria-expanded",String(!panel.hidden));
    return;
  }
  if (button.dataset.evidence) {
    const item = state.current.evidence.find((evidence) => evidence.id === button.dataset.evidence);
    if (item) openSource(renderEvidenceSource(item, state.current), button);
    return;
  }
  if (state.busy) return;
  if (button.hasAttribute?.('data-pricing-conditions')) {
    try {populateRecordedConditions(button.closest('form'), state.current.pricing);state.dirty=true;}
    catch (error) {toast(error.message);}
    return;
  }
  if (button.hasAttribute?.('data-pricing-load')) {
    await mutation(button, button.closest('section'), async () => {
      const current = state.current, epoch = state.openEpoch;
      const [historyResult, catalogueResult, feedResult] = await Promise.allSettled([api.getPricing(current.id), api.getProductCatalogue(current.id), api.getMarketFeeds(current.id)]);
      if (historyResult.status !== 'fulfilled') throw historyResult.reason;
      if (catalogueResult.status !== 'fulfilled') throw catalogueResult.reason;
      const history=historyResult.value, catalogue=catalogueResult.value;
      const feeds=feedResult.status==='fulfilled'?feedResult.value:{feeds:[],error:feedResult.reason?.message || 'Inspection unavailable'};
      if (state.current !== current || state.openEpoch !== epoch) return;
      current.pricing = {history, catalogue, feeds};
      renderCase();
    });
    return;
  }
  if (button.hasAttribute?.('data-shortlist-choices')) {
    const choice = $('research-refine-form')?.querySelector('input:checked');
    if (choice) {
      choice.scrollIntoView({block:'nearest'});
      choice.focus({preventScroll:true});
    }
    return;
  }
  if (button.hasAttribute?.('data-explore-compose')) {
    $('research-fresh-message')?.focus();
    return;
  }
  if (button.dataset.exploreGap) {
    const gaps = $(button.dataset.exploreGap);
    if (!gaps) return;
    gaps.hidden = !gaps.hidden;
    button.setAttribute('aria-expanded', String(!gaps.hidden));
    return;
  }
  if(button.dataset.action==='new-research-chat') {
    const last=state.current.research?.state;
    const original=last?.conversation?.find(turn=>turn.role==='buyer')?.text||state.current.description;
    const starter=[original,last?.location&&!original.toLowerCase().includes(last.location.toLowerCase())?'Deliver in '+last.location+'.':''].filter(Boolean).join('\n');
    await openAgentConversations('research',{reveal:true,entry:'new'});
    const input=$('agent-start-message');
    if(input&&state.page==='desk'&&!state.current&&state.deskAgent==='research'){input.value=starter;sizeChatInput(input);input.focus();}
    return;
  }
  if(button.dataset.chatWork!==undefined||button.dataset.chatBack!==undefined) {
    const pane=button.closest('.unified-chat-layout')?.querySelector('.agent-work-column');
    if(button.dataset.chatBack!==undefined&&pane?.dataset.sheetView==='agent-ai-setup-view'){aiSetup?.close();return;}
    showChatWork(pane,pane?.hasAttribute('data-chat-side-panel') ? pane.hidden : button.dataset.chatWork!==undefined);return;
  }
  if(button.dataset.tenderAddSource!==undefined){addTenderSource(button,state.current);state.dirty=true;return;}
  if(button.dataset.simulateDraft){
    await mutation(button,null,async()=>{await api.simulatePrototypeReply(state.current.id,button.dataset.simulateDraft);await refreshCurrent();toast('Simulated reply saved for review. No message was sent.');});return;
  }
  if(button.dataset.agentJob){
    if((state.current.agent_jobs||[]).some(job=>job.id===button.dataset.agentJob&&capabilityOf(job)===state.tab.slice(6)))openSource(renderSavedJob(state.current,button.dataset.agentJob),button);
    return;
  }
  if(button.dataset.agentSection) {
    const pane=button.closest('.agent-work-column')||button.closest('.unified-chat-layout')?.querySelector('.agent-work-column')||
      (button.classList?.contains('agent-next-action')?button.closest('.agent-workspace')?.querySelector('.agent-work-column'):null);
    showAgentSection(pane,button.dataset.agentSection,{targetId:button.dataset.sheetTarget});
    return;
  }
  if(button.dataset.agentSourceClose!==undefined){closeAgentSource();return;}
  if(button.dataset.researchSource) {if(!openResearchInspection(button.dataset.researchSource,null,true,button))openSource(researchSource(state.current,button.dataset.researchSource),button);return;}
  if(button.dataset.researchEvidenceSource) {
    const turn=state.current.specialist_chats?.research?.turns.find(turn=>turn.id===button.dataset.researchEvidenceTurn);
    if(turn?.case_context_id===state.current.id&&turn.content?.case_id===state.current.id)
      openResearchEvidenceInspection(researchEvidenceSource(turn.content,button.dataset.researchEvidenceSource),{turn:turn.id,source:button.dataset.researchEvidenceSource},button);
    return;
  }
  if(button.dataset.researchOnlineSource) {
    const source=state.current.research_online?.sources.find(source=>source.id===button.dataset.researchOnlineSource);
    if(source)openResearchEvidenceInspection(currentResearchSource(source),{online:source.id},button);
    return;
  }
  if(button.dataset.researchDetail) {if(!openResearchInspection(null,button.dataset.researchDetail,true,button))openSource(button.dataset.researchDetail==='allowance'?researchAllowance(state.current):researchActivity(state.current),button);return;}
  if(button.dataset.researchClose!==undefined) {closeResearchInspection();return;}
  if(button.dataset.researchCollection) {
    const current=state.current, gap=current?.research?.state?.collection_gaps?.find(g=>g.id===button.dataset.researchCollection);
    if(!gap)throw new Error('Research changed. Refresh the current gap before collection review.');
    const researchGap={case_id:current.id,gap_key:gap.id,coverage_hash:gap.coverage_hash};
    await openSettings('administration',true,current.id,'integrations');
    openSettingsDialog('collection-job',{researchGap});return;
  }
  if(button.dataset.researchControl) {await mutation(button,null,async()=>{await api.controlResearch(state.current.id,{action:button.dataset.researchControl});await refreshCurrent();toast('Research state saved. Earlier findings and usage are retained.');});return;}
  if(button.dataset.action==='research-connections') {await openSettings('administration',true,state.current.id,'integrations');return;}
  if(button.dataset.researchOutreach!==undefined) {
    const candidate=state.current.research.state.candidates[Number(button.dataset.researchOutreach)];
    if(!candidate)return;
    await mutation(button,null,async()=>{
      const saved=await api.saveResearchCandidate(state.current.id,{name:candidate.name,website:candidate.website,source_id:candidate.source_id,passage:candidate.passage,summary:candidate.summary,fit:candidate.fit,handoff_to:'outreach',expected_review_fingerprint:state.current.research?.state.review_fingerprint});
      state.dirty=false;await openCase(state.current.id,'agent-outreach',false,saved.id);
      toast('Research questions saved for Outreach. No message was sent.');
    });return;
  }
  if(button.dataset.researchAnswer) {
    const evidenceId=button.parentElement.querySelector('select[name="evidence_id"]')?.value;
    if(!evidenceId){toast('Choose saved evidence answering this question.');return;}
    await mutation(button,null,async()=>{await api.answerResearchQuestion(state.current.id,button.dataset.researchAnswer,evidenceId);await refreshCurrent();toast('Answer evidence linked. Continue research explicitly when ready.');});return;
  }
  if(button.dataset.onlineLead) {
    await mutation(button,null,async()=>{
      const {current,openEpoch}=state;
      const saved = await api.saveOnlineLead(current.id, {
        expected_basis: state.current.research_online.basis, lead_id: button.dataset.onlineLead,
      });
      await refreshShortlist(current.id,openEpoch,saved.id);
      toast('Lead and sources saved. Run the check when ready.');
    });return;
  }
  if(button.dataset.action==='research-handoff') {
    const selected=[...$("tab-content").querySelectorAll('[data-research-select]:checked')].map(node=>state.current.research.state.candidates[Number(node.value)]);
    if(!selected.length)return;
    await mutation(button,null,async()=>{
      const {current,openEpoch}=state;
      let first=null;
      for(const candidate of selected) {const saved=await api.saveResearchCandidate(current.id,{name:candidate.name,website:candidate.website,source_id:candidate.source_id,passage:candidate.passage,summary:candidate.summary,fit:candidate.fit,handoff_to:'qualification',expected_review_fingerprint:current.research?.state.review_fingerprint});first ||= saved.id;}
      await refreshShortlist(current.id,openEpoch,first);toast('Selected candidates and sources saved. Qualification remains a separate check.');
    });return;
  }
  if (button.dataset.analysisSource) {
    const analysis = state.current.agent_analyses.find((item) => item.id === button.dataset.analysisSource);
    const doc = await api.document(state.current.id, analysis.document_id);
    const page = doc.pages.find((item) => item.page === Number(button.dataset.sourcePage));
    openSource(`<h2>${escape(doc.filename)} · page ${escape(button.dataset.sourcePage)}</h2><h3>Cited passage</h3><pre>${escape(button.dataset.sourceExcerpt)}</pre><h3>Source page text</h3><pre>${escape(page?.text || "Page unavailable")}</pre>`, button); return;
  }
  if (button.dataset.researchResult) {
    const search = state.current.activity.find((item) => item.id === button.dataset.researchResult);
    const candidate = search.detail.candidates[Number(button.dataset.candidateIndex)];
    await mutation(button, button.closest("article"), async () => {
      const {current,openEpoch}=state;
      const supplier = await api.addSupplier(current.id, { name: candidate.name, website: candidate.website || null, data_label: candidate.data_label || "permitted_public" });
      const saved = await api.getCase(current.id);
      const uri = candidate.source_uri || null;
      const present = saved.evidence.some(item=>item.supplier_id===supplier.id && item.claim_key==="discovery"
        && item.passage===candidate.passage && item.source_uri===uri && item.source_label===candidate.source_label);
      if (!present) await api.addEvidence(current.id, { supplier_id: supplier.id, claim_key: "discovery", claim_type: "supplier_identity",
        value: candidate.name, evidence_status: "unresolved", source_uri: uri, source_label: candidate.source_label,
        passage: candidate.passage, scope: "candidate_only" });
      if (state.current?.id!==current.id || state.openEpoch!==openEpoch) return;
      state.dirty=false;
      await refreshShortlist(current.id,openEpoch,supplier.id);
      toast("Candidate and source saved. Qualification still needs checking.");
    }); return;
  }
  if(button.dataset.advisorySource) {
    const source=renderAdvisorySource(state.current,button.dataset.advisorySource);
    if(source)openSource(source,button);else toast('This source is unavailable in the current case view. Refresh the saved state before reviewing it.');
    return;
  }
  if (button.dataset.document) {
    const caseId=state.current?.id,epoch=state.openEpoch,documentId=button.dataset.document,intent=++sourceReadIntent;
    const isCurrent=()=>intent===sourceReadIntent&&state.current?.id===caseId&&state.openEpoch===epoch&&state.current?.documents?.some(item=>item.id===documentId);
    if(!caseId||!isCurrent()){toast('This document is unavailable in the current case view. Refresh the saved state before reviewing it.');return;}
    let document;
    try {
      document=await api.document(caseId,documentId);
    }
    catch (error) { if(isCurrent())showError(error);return; }
    if(!isCurrent())return;
    if(document?.id!==documentId){toast('This document is unavailable in the current case view. Refresh the saved state before reviewing it.');return;}
    openSource(renderDocumentSource(document),button);
    return;
  }
  const supplierId = button.dataset.openSupplier || button.dataset.selectSupplier;
  if (supplierId) {
    if (!canNavigate()) return;
    state.supplier = supplierId; state.tab = "suppliers"; renderCase(); updateUrl("replace"); return;
  }
  if (button.dataset.view) {
    if(button.closest('.agent-workspace-nav')&&button.dataset.view===state.tab)return;
    await openCase(state.current.id, button.dataset.view, true, button.dataset.supplier || null); return;
  }
  const action = button.dataset.action;
  if (action === "qualify") { await mutation(button, null, async () => { const {current,openEpoch}=state;
    const selected=$("supplier-shortlist")?.querySelector('.si-heading[aria-expanded="true"]')?.parentElement.dataset.shortlistId;
    await api.qualify(current.id); await refreshShortlist(current.id,openEpoch,selected); toast("Supplier conditions checked against the current brief."); }); return; }
  if (action === "open-workflow") {
    if (!$("case-workflow")) await openCase(state.current.id, "desk");
    revealCaseSection("case-workflow");
    return;
  }
  if (action === "open-acc") { revealCaseSection("acc-interventions"); return; }
  if (action === "open-authority") { revealCaseSection("case-authority"); return; }
  if (action === "open-system-record") { await openSettings("administration", true, state.current.id,"operations"); return; }
  if (action === "open-activity") { revealCaseSection("case-activity"); return; }
  if (action === "generate") return generate(button);
  if (["apply-draft", "save-draft", "discard-draft"].includes(action)) {
    const panel = button.closest("[data-draft]");
    await mutation(button, panel, async () => {
      await api.updateDraft(state.current.id, panel.dataset.draft, { action: action.split("-")[0], body: panel.querySelector("textarea").value });
      await refreshCurrent();
      toast(action === "apply-draft" ? "Wording applied. No requirement was changed and no message was sent." : "Draft saved state updated.");
    }); return;
  }
  if (action === "add-requirement") { $("requirement-rows").insertAdjacentHTML("beforeend", requirementRow()); $("requirements-form").dataset.unsaved = "true"; state.editEpoch += 1; state.dirty = true; return; }
  if (action === "remove-requirement") { button.closest(".requirement-row").remove(); $("requirements-form").dataset.unsaved = "true"; state.editEpoch += 1; state.dirty = true; return; }
  if (action === "continue") { await mutation(button, null, async () => { await api.continue(state.current.id); await refreshCurrent(); toast("The case run is recorded. Routine work continues within the mandate."); }); return; }
  if (action === "compare") { await mutation(button, null, async () => { await api.compare(state.current.id); await openCase(state.current.id, "decision", false); toast("Comparison refreshed against current sources and requirements."); }); return; }
  if (action === "controller") await mutation(button, null, async () => { const result = await api.controller(state.current.id); await refreshCurrent(); revealCaseSection("case-activity"); toast(`${label(result.decision.response)} — ${result.decision.reason}`); });
}
const withheldOfferReasons = {
  source_reading_unresolved:'The source reading is unresolved or contains conflicting OCR.',
  verification_rejected:'The complete-source and usefulness check did not pass.',
  verification_invalid:'The complete-source and usefulness check did not return a valid result.',
  verification_unavailable:'The complete-source and usefulness check could not be completed.',
};
function loadOfferReviewAttempt(caseId) {
  let raw;
  try { raw = window.sessionStorage.getItem(`saqr.offerReview:${caseId}`); }
  catch { throw new Error("Browser session storage is unavailable. Enable it before reviewing an offer so a lost response can be retried safely."); }
  if (!raw) return null;
  try {
    const attempt = JSON.parse(raw);
    if (typeof attempt.request_key !== "string" || attempt.request_key.length < 3 || attempt.request_key.length > 160 ||
        !["supplier_id", "document_id", "instruction"].every(key => typeof attempt.inputs?.[key] === "string") ||
        attempt.review_status!==undefined && (attempt.review_status!=='withheld'||!Object.hasOwn(withheldOfferReasons,attempt.withheld_reason))) throw new Error();
    return attempt;
  } catch { throw new Error("Saved review information cannot be read. Check your saved reviews, then choose Start a new review if needed."); }
}
function saveOfferReviewAttempt(caseId, attempt) {
  try { window.sessionStorage.setItem(`saqr.offerReview:${caseId}`, JSON.stringify(attempt)); }
  catch { throw new Error("Could not retain this review for a safe retry. Free browser session storage before reviewing the offer."); }
}
function archiveOfferReviewAttempt(caseId, attempt) {
  if(!attempt?.request_key)return;
  const saved={request_key:attempt.request_key,inputs:attempt.inputs,
    ...(attempt.review_status==='withheld'?{review_status:'withheld',withheld_reason:attempt.withheld_reason}:{})};
  try { window.sessionStorage.setItem(`saqr.offerReviewHistory:${caseId}:${attempt.request_key}`,JSON.stringify(saved)); }
  catch { throw new Error('Could not preserve the earlier review key and inputs. Keep this review and restore browser session storage before starting another.'); }
}
function showOfferReviewAttempt(form) {
  const attempt=loadOfferReviewAttempt(state.current.id),withheld=attempt?.review_status==='withheld';
  form.querySelector("[data-new-offer-review]").hidden = false;
  form.querySelector("[data-offer-review-status]").textContent = withheld
    ? `Questions withheld. ${withheldOfferReasons[attempt.withheld_reason]} No questions or offer from this request were published. Earlier attempts and costs remain saved. Choose Deterministic fallback, then Start a new review to review this source without AI; or upload a readable successor and Start a new review. The old request will not be sent again.`
    : "Review offer retries the same review. To change its inputs or run it again, choose Start a new review.";
  const primary=form.querySelector('[data-submit-offer-review]');
  if(withheld){form.dataset.reviewWithheld='true';if(primary){primary.dataset.withheldLock='true';primary.disabled=true;}}
  else delete form.dataset.reviewWithheld;
  const usage=form.querySelector('[data-offer-review-usage]');
  if(usage){usage.hidden=false;usage.href=`/?view=usage&case_id=${encodeURIComponent(state.current.id)}`;}
  const link=form.querySelector('[data-offer-diagnostic]');
  if(link){link.hidden=!attempt?.inputs.retain_diagnostics;link.href=`/api/cases/${encodeURIComponent(state.current.id)}/agent-analysis-requests/${encodeURIComponent(attempt?.request_key||'')}`;}
}
function restoreOfferReviewForm() {
  const form = $("agent-document-form");
  if (!form || !state.current) return;
  try {
    const attempt = loadOfferReviewAttempt(state.current.id);
    if (!attempt) return;
    form.elements.supplier_id.value = attempt.inputs.supplier_id;
    for (const option of form.elements.document_id.options) option.disabled = Boolean(option.dataset.owner && option.dataset.owner !== attempt.inputs.supplier_id);
    form.elements.document_id.value = attempt.inputs.document_id;
    form.elements.instruction.value = attempt.inputs.instruction;
    if(form.elements.method)form.elements.method.value=attempt.inputs.method||'ai';
    if(form.elements.retain_diagnostics)form.elements.retain_diagnostics.checked=Boolean(attempt.inputs.retain_diagnostics);
    showOfferReviewAttempt(form);
  } catch (error) {
    form.querySelector("[data-new-offer-review]").hidden = false;
    showError(error, form);
  }
}
async function checkSavedResearch(id, setup) {
  if(state.current?.id!==id || state.tab!=='agent-research')return false;
  try {
    return await startSavedResearch(api, id, setup, () => {
      researchIndicator($('tab-content'),'working','Checking saved records');
      showResearchPending('Checking saved records');
    });
  } catch(error) {
    if (state.current?.id === id) await refreshCurrent().catch(() => {});
    throw error;
  } finally {
    clearResearchPending();
  }
}

async function contentSubmit(event) {
  event.preventDefault();
  if(state.current?.goal_first&&await goalFirst.submit(event))return;
  const form = event.target; const data = new FormData(form); const id = state.current.id;
  if (form.dataset?.reviewSource) {
    const epoch=state.openEpoch;
    await mutation(event.submitter,form,async()=>{
      const request=sourceReviewBody(state.current,form,data);
      const saved=await api.addEvidence(id,request);
      if (state.current?.id!==id || state.openEpoch!==epoch) return;
      state.dirty=false;
      await refreshShortlist(id,epoch,request.supplier_id);
      toast(saved.replayed?"This review is already saved.":"Fact linked. Run the check again to see the result.");
    });
    return;
  }
  if (form.dataset?.pricingForm) {
    const current = state.current, epoch = state.openEpoch;
    const kind = event.submitter?.dataset.pricingOperation || form.dataset.pricingForm;
    const requestKey = form.dataset.requestKey || crypto.randomUUID();
    form.dataset.requestKey = requestKey;
    await mutation(event.submitter, form, async () => {
      let body = pricingPayload(kind, data, current.pricing, requestKey);
      const signature = JSON.stringify(kind === 'product' ? {...body,body:{...body.body,request_key:null}} : {...body,request_key:null});
      if (kind==='feed-attach') {
        form.dataset.requestKey=await feedReviewRequestKey(body);
        body=pricingPayload(kind,data,current.pricing,form.dataset.requestKey);
      } else if (form.dataset.payloadSignature && form.dataset.payloadSignature !== signature) {
        form.dataset.requestKey = crypto.randomUUID();
        body = pricingPayload(kind, data, current.pricing, form.dataset.requestKey);
      }
      form.dataset.payloadSignature = signature;
      if (kind === 'feed-preview') {
        const feed = await api.previewMarketFeed(id, body.index_document_id);
        if (state.current !== current || state.openEpoch !== epoch) return;
        current.pricing.feed = feed;
      } else if (kind === 'feed-attach') {
        const retained = await api.attachMarketFeed(id, body);
        const fresh = await api.getCase(id);
        if (state.current !== current || state.openEpoch !== epoch) return;
        const pricing = current.pricing;
        Object.assign(current, fresh);
        current.pricing = {...pricing, source:retained.source, feedDraft:{...retained, supplier_id:body.supplier_id}};
      } else if (kind === 'source') {
        const source = await api.getPricingSource(id, body.evidence_id);
        if (state.current !== current || state.openEpoch !== epoch) return;
        current.pricing.source = source;
      } else if (kind === 'reuse') {
        const result = await api.reusePrices(id, body);
        if (state.current !== current || state.openEpoch !== epoch) return;
        current.pricing.reuse = result;
        current.pricing.queryInputs = Object.fromEntries(data);
      } else if (kind === 'analysis') {
        const result = await api.analysePrices(id, body);
        if (state.current !== current || state.openEpoch !== epoch) return;
        current.pricing.analysis = result;
        current.pricing.queryInputs = Object.fromEntries(data);
      } else {
        if (kind === 'product') await api.saveProduct(id, body.body, body.product_id);
        else await api.savePrice(id, body);
        const [history, catalogue] = await Promise.all([api.getPricing(id), api.getProductCatalogue(id)]);
        if (state.current !== current || state.openEpoch !== epoch) return;
        current.pricing = {history, catalogue, source:current.pricing.source, feeds:current.pricing.feeds,
          feed:current.pricing.feed, feedDraft:kind==='product'?current.pricing.feedDraft:null};
      }
      state.dirty = false;
      delete form.dataset.requestKey;
      renderCase();
      if (['feed-attach','product'].includes(kind) && current.pricing.feedDraft) {
        populateFeedForms($('tab-content'), current.pricing.feedDraft, current.pricing.catalogue.products, {product:kind==='feed-attach'});
        state.dirty = true;
      }
    });
    return;
  }
  if(form.id==='research-online-form') {
    await mutation(event.submitter,form,async()=>{
      await api.searchOnline(id,{expected_basis:data.get('basis'),expected_offer:data.get('offer_basis')});
      await refreshCurrent();
    });
    return;
  }
  if(form.id==='research-refine-form') {
    await mutation(event.submitter, form, async () => {
      await api.refineOnlineSearch(id, {expected_basis: data.get('basis'), choice: data.get('choice')});
      await refreshCurrent();
    });
    return;
  }
  if(form.id==='research-industry-form') {
    await mutation(event.submitter,form,async()=>{
      await api.refineOnlineSearch(id,{expected_basis:data.get('basis'),choice:'certification',industry_code:data.get('industry_code')});
      await refreshCurrent();
    });
    return;
  }
  if(form.id==='research-next-step') {
    if(state.busy)return;
    if(data.get('next_step')==='supplier'){
      showAgentSection($('research-work-scroll'),'research-saved-tools',{targetId:'research-add-supplier'});
    } else if(data.get('next_step')==='activity'){
      const trigger=event.submitter;
      if(!openResearchInspection(null,'activity',true,trigger))openSource(researchActivity(state.current),trigger);
    }
    return;
  }
  if(form.id==='research-fresh-form') {
    const message=event.submitter?.name==='suggestion'?event.submitter.value:String(data.get('message')||'').trim();
    await startResearchRequest(form,event.submitter||form.querySelector('button[type="submit"]'),message);
    return;
  }
  // Capture editable values before the request locks the controls.
  const offerReview = form.classList.contains("record-offer-form")
    ? reviewedOffer(form, state.current.agent_analyses.find((item) => item.id === form.dataset.analysis)) : null;
  const authorityReview = form.id === "authority-form" ? authorityPayload(form, state.current) : null;
  const tenderReview = form.dataset.tenderSupplier ? tenderAssessmentPayload(form,state.current) : null;
  await mutation(event.submitter, form, async () => {
    let savedNotice = 'Saved to the sourcing case. Versions and history are retained.';
    if(tenderReview) {
      await api.recordTenderAssessment(id,tenderReview);
      delete form.dataset.requestKey;delete form.dataset.unsaved;
      savedNotice='Reviewed assessment saved. Refresh comparison to apply the current scores.';
    } else if(form.id==='agent-conversation-form') {
      const requestKey=form.dataset.requestKey||crypto.randomUUID();form.dataset.requestKey=requestKey;
      const draft=takeChatDraft(form,data.get('message').trim());
      try{await api.converse(id,form.dataset.agent,{message:data.get('message').trim(),supplier_id:form.dataset.supplier||null,request_key:requestKey});}
      catch(error){restoreChatDraft(draft,form);throw error;}
      delete form.dataset.requestKey;delete form.dataset.unsaved;
    } else if (form.id === "agent-brief-form") {
      const proposal = await api.interpretIntake({ description: data.get("description"), language: state.current.language || "en" });
      $("requirement-rows").innerHTML = proposal.requirements.map(item => requirementRow(item, state.current?.evidence || [])).join("");
      const editor = $("requirements-form");
      editor.elements.unresolved_questions.value = proposal.unresolved_questions.map((item) => item.question).join("\n");
      editor.elements.correction_note.value = "Reviewed a proposed brief from the updated purchasing need";
      delete form.dataset.unsaved;
      editor.dataset.unsaved = "true";
      $("brief-proposal-notice").textContent = `${proposal.attribution?.label || "Brief proposal"}: review the proposed purchasing requirements, then save to confirm. ${(proposal.notice || "").replaceAll("before creating the case", "before saving the brief").replaceAll("before a case exists", "before the brief changes")}`;
      const review=$('agent-requirements-editor');
      if(review){review.querySelector('.record-section-heading').textContent='Review proposed requirements';workScroll('agent-work-scroll').scrollTop=0;}
      state.dirty = true; return;
    } else if(form.id==='research-chat-reply') {
      const suggestion=event.submitter?.name==='suggestion'?event.submitter.value:'';
      const message=suggestion||String(data.get('message')||'').trim();
      const chat=state.current?.research_chat;
      if(!suggestion && chat && !chat.area && deliveryAreaUndecided(message)){
        const help=form.querySelector('[data-delivery-help]');
        help.textContent='Choose Search UAE-wide if the delivery city is still undecided.';
        help.hidden=false;
        return;
      }
      const setup=await api.replyToResearchChat(id,{message});
      if(!suggestion){
        form.elements.message.value='';
        delete form.dataset.unsaved;
      }
      if(await checkSavedResearch(id,setup)){
        state.dirty=false;
        await refreshCurrent({deferCaseList:true});
        return;
      }
      savedNotice='Reply saved.';
    } else if(form.id==='research-chat-approval') {
      await api.approveResearchChat(id,{expected_basis:data.get('basis'),terms_confirmed:data.get('terms')==='on',saved_records_only:data.get('saved_records_only')==='on'});
      delete form.dataset.unsaved;
      savedNotice='Research started. Progress and evidence will appear here.';
    } else if(form.id==='research-prepare-form') {
      const requestKey=form.dataset.requestKey||crypto.randomUUID();form.dataset.requestKey=requestKey;
      await api.prepareResearch(id,{message:data.get('message').trim(),region_suggestion:data.get('region_suggestion')||'',max_requests:Number(data.get('max_requests')),minutes:Number(data.get('minutes')),request_key:requestKey});
      delete form.dataset.requestKey;form.elements.message.value='';delete form.dataset.unsaved;
    } else if(form.id==='research-allowance-form') {
      const payload={action:'increase',reason:data.get('reason').trim(),max_requests:Number(data.get('max_requests')),additional_minutes:Number(data.get('additional_minutes'))};
      if(data.get('max_cost_aed'))payload.max_cost_aed=data.get('max_cost_aed');
      await api.controlResearch(id,payload);
    } else if(form.id==='research-start-form') {
      const requestKey=form.dataset.requestKey||crypto.randomUUID();form.dataset.requestKey=requestKey;
      await api.startResearch(id,{source_mode:data.get('source_mode')||'all',automatic_public:true,target_supplier_count:data.get('target_supplier_count')?Number(data.get('target_supplier_count')):null,goal:data.get('goal').trim(),location:data.get('location').trim(),depth:data.get('depth'),mode:data.get('mode')||'suppliers',category_group:data.get('category_group')||'',specific_purchase:data.get('specific_purchase')||'',area_override_confirmed:data.get('area_override_confirmed')==='on',max_requests:Number(data.get('max_requests')),minutes:Number(data.get('minutes')),request_key:requestKey});
      delete form.dataset.requestKey;
    } else if (form.id === "agent-research-form") {
      await api.researchSearch(id, data.get("query"));
    } else if (form.id === "agent-document-form") {
      const offerEpoch=state.openEpoch,offerEditEpoch=state.editEpoch;
      const fresh = event.submitter?.dataset.newOfferReview !== undefined;
      let attempt;
      try { attempt = loadOfferReviewAttempt(id); }
      catch (error) { if (!fresh) throw error; attempt = {}; }
      if (fresh && attempt && !window.confirm(data.get('method')==='deterministic'
        ? 'Start deterministic fallback as a new review? Earlier attempts and costs stay saved. No AI request will be sent.'
        : 'Start another review? Check the saved reviews first. The earlier review may have already used the model. A new review may add cost.')) return;
      if(attempt?.review_status==='withheld'&&!fresh)throw new Error('Questions were withheld for this request. Select deterministic fallback or a readable successor, then choose Start a new review.');
      if(fresh)archiveOfferReviewAttempt(id,attempt);
      const inputs = {supplier_id:data.get("supplier_id"), document_id:data.get("document_id"), instruction:data.get("instruction") || ""};
      if(data.get('method')==='deterministic')inputs.method='deterministic';
      if(data.get('retain_diagnostics')&&inputs.method!=='deterministic')inputs.retain_diagnostics=true;
      if (attempt && !fresh && (data.get("file")?.size || JSON.stringify(attempt.inputs) !== JSON.stringify(inputs))) {
        throw new Error("This review has retained inputs. Retry those inputs, or choose Start a new review for your changes.");
      }
      let supplierId = data.get("supplier_id");
      if (supplierId === "new") {
        const name = data.get("new_supplier_name").trim();
        if (name.length < 2) throw new Error("Enter the new supplier's name.");
        const supplier = await api.addSupplier(id, { name }); supplierId = supplier.id;
        form.elements.supplier_id.add(new Option(supplier.name, supplier.id, true, true));
      }
      if (!supplierId) throw new Error("Choose the supplier that owns this offer.");
      const file = data.get("file");
      let documentId = data.get("document_id");
      const imagePages = String(data.get('image_pages') || '').trim();
      if (imagePages && !file?.size) throw new Error('Re-upload the original PDF to choose pages for image reading. A saved document keeps its existing reading.');
      if (file?.size) {
        const uploaded = await api.uploadDocument(id, file, { agent: "comparison", supplier_id: supplierId, ...(imagePages ? {image_pages:imagePages} : {}) });
        documentId = uploaded.id; form.elements.file.value = "";
        if (form.elements.image_pages) form.elements.image_pages.value = '';
        const savedDocumentOption = new Option(uploaded.filename, documentId, true, true);
        savedDocumentOption.dataset.owner = supplierId;
        form.elements.document_id.add(savedDocumentOption);
        form.querySelector(".agent-upload-status").textContent = state.current?.goal_first ? "Document saved. Checking selected inputs…" : "Document saved. Reading the offer…";
        showAgentPending(state.current?.goal_first ? "Checking selected inputs" : "Reading the saved offer");
      }
      if (!documentId) throw new Error("Upload an offer or choose a saved document.");
      if (!attempt || fresh) {
        attempt = {request_key:`analysis-${crypto.randomUUID()}`, inputs:{...inputs,supplier_id:supplierId, document_id:documentId}};
        saveOfferReviewAttempt(id, attempt);
      }
      if(state.current?.id!==id||state.openEpoch!==offerEpoch||state.editEpoch!==offerEditEpoch)return;
      showOfferReviewAttempt(form);
      if(state.current.goal_first&&(file?.size||state.current.goal_first.input_state!=='ready'||state.current.goal_first.control_state!=='active')){
        // Inputs are retained above; leave the native selection/resume decision to the buyer.
        delete form.dataset.unsaved;
        state.dirty=false;
        if(await refreshCurrent()===false||state.current?.id!==id||state.openEpoch!==offerEpoch||state.editEpoch!==offerEditEpoch)return;
        const notice=state.current.goal_first?.input_state!=='ready'
          ? 'Offer and review inputs saved. Choose Use these documents to finalize the selected inputs, then choose Review offer to continue this saved review.'
          : state.current.goal_first?.control_state!=='active'
            ? 'Offer and review inputs saved. Resume this case, then choose Review offer to continue this saved review.'
            : 'Offer and review inputs saved. Choose Review offer to continue this saved review.';
        const status=$('agent-document-form')?.querySelector('[data-offer-review-status]');
        if(status)status.textContent=notice;
        toast(notice);
        return;
      }
      try { await api.analyseAgent(id, "comparison", { ...attempt.inputs, request_key:attempt.request_key }); }
      catch(error) {
        if(error.code==='commercial_questions_withheld'){
          attempt={...attempt,review_status:'withheld',withheld_reason:Object.hasOwn(withheldOfferReasons,error.reviewReason)?error.reviewReason:'verification_unavailable'};
          saveOfferReviewAttempt(id,attempt);showOfferReviewAttempt(form);
          form.querySelector('[data-offer-review-status]')?.scrollIntoView?.({block:'center'});
        }
        throw error;
      }
      state.supplier = supplierId;
    } else if (form.classList.contains("record-offer-form")) {
      const analysis = state.current.agent_analyses.find((item) => item.id === form.dataset.analysis);
      const recorded = await api.recordOffer(id, analysis.id, { offer: offerReview, review_note: data.get("review_note") });
      if(recorded.comparison_refresh?.status==='needs_refresh')savedNotice='Offer saved once. Comparison needs refresh: '+recorded.comparison_refresh.reason;
    } else if (form.id === "requirements-form") {
      const requirements = [...form.querySelectorAll(".requirement-row")].map((row) => {
        const get = (key) => row.querySelector(`[data-field="${key}"]`);
        if (!get("key").value.trim()) get("key").value = `buyer_condition_${crypto.randomUUID().slice(0,8)}`;
        return { key: get("key").value.trim(), label: get("label").value.trim(), ...decodeValue(get("value").value,{value_type:get("value_type").value,unit:get("unit").value,tolerance:get("tolerance").value}), operator: get("operator").value, ...(get("value_type").value==='money'?{}:{unit:get("unit").value || null}), mandatory: get("mandatory").checked, weight: get("weight").value === "" ? null : Number(get("weight").value), value_type: get("value_type").value || null, ...(get("value_type").value==='money'?{}:{tolerance:get("tolerance").value === "" ? null : Number(get("tolerance").value)}), source_evidence_id: get("source_evidence_id").value || null, source_note: get("source_note").value || null, valid_until: get("valid_until").value ? `${get("valid_until").value}T23:59:59+00:00` : null };
      });
      if (new Set(requirements.map((item) => item.key)).size !== requirements.length) throw new Error("Each requirement needs a distinct field key.");
      await api.reviseRequirements(id, { requirements, unresolved_questions: data.get("unresolved_questions").split("\n").map((value) => value.trim()).filter(Boolean), correction_note: data.get("correction_note"), expected_version: state.current.active_requirement_version });
    } else if (form.dataset.budgetReservation) {
      await api.reconcileBudget(id, form.dataset.budgetReservation, {actual_aed:data.get("actual_aed"), billing_evidence_id:data.get("billing_evidence_id"), note:data.get("note")});
    } else if (form.id === "authority-form") {
      await api.reviseAuthority(id, authorityReview);
    } else if (form.dataset.question) await api.resolveQuestion(id, form.dataset.question, data.get("answer"));
    else if (form.id === "supplier-form") {
      const epoch=state.openEpoch;
      const supplier = await api.addSupplier(id, { name: data.get("name"), website: data.get("website") || null });
      if (state.current?.id!==id || state.openEpoch!==epoch) return;
      state.supplier=supplier.id;
      if (["agent-research","agent-qualification"].includes(state.tab)) {
        state.dirty=false;
        await refreshShortlist(id,epoch,supplier.id);
        toast("Supplier saved. Check the available evidence when ready.");
        return;
      }
    }
    else if (form.id === "document-form") await api.uploadDocument(id, data.get("file"), data.get('supplier_id') ? {agent:'comparison', supplier_id:data.get('supplier_id')} : {});
    else if (form.id === "lifecycle-cost-form") {
      const component = state.current.completion.tco.components.find(c => c.key === data.get('component'));
      if (!component) throw new Error('The lifecycle scope changed. Reload before saving.');
      const quoteId=data.get('quotation_id'), documentId=data.get('document_id');
      if (quoteId) {
        const quote=(state.current.quotations||[]).find(q=>q.id===quoteId&&q.supplier_id===data.get('supplier_id'));
        if (!quote || state.current.quotations.some(q=>q.supplier_id===quote.supplier_id&&q.revision>quote.revision)) throw new Error('Choose this supplier’s current quotation before binding the cost.');
      }
      if (documentId && !(state.current.documents||[]).some(d=>d.id===documentId&&d.supplier_id===data.get('supplier_id'))) throw new Error('Choose a retained source belonging to this supplier.');
      await api.addEvidence(id, {supplier_id:data.get('supplier_id'), document_id:documentId||null, scope:quoteId?'offer:'+quoteId:'case', claim_key:component.key, claim_type:'lifecycle_cost', value:{amount:data.get('amount'), currency:data.get('currency')?String(data.get('currency')).toUpperCase():null, period:component.period, included_in_offer:data.get('included')==='true'?true:data.get('included')==='false'?false:null}, evidence_status:data.get('evidence_status'), source_label:data.get('source_label'), passage:data.get('passage'), observed_at:data.get('observed_at') ? `${data.get('observed_at')}T00:00:00+00:00` : null, valid_until:data.get('valid_until') ? `${data.get('valid_until')}T23:59:59+00:00` : null});
    }
    else if (form.id === "evidence-form") {
      const old = state.current.evidence.find((item) => item.id === data.get("supersedes_id"));
      const selectedRule=state.current.requirements?.requirements?.find(r=>r.key===data.get('claim_key')&&r.value_type==='money');
      const sourceUnit=data.get('source_unit')?.trim();
      if (sourceUnit && !selectedRule && (!data.get('supplier_id') || !['case','company'].includes(data.get('scope')))) throw Error('Choose the supplier and a case or company scope. Use the quotation for offer terms.');
      const evidenceValue=selectedRule?{...decodeValue(data.get('value'),{value_type:'money',unit:(selectedRule.currency||'')+(selectedRule.unit?' / '+selectedRule.unit:'')}),subject_kind:'case',subject_ref:data.get('supplier_id'),case_id:id,requirement_version:state.current.active_requirement_version}:sourceUnit?{
        value:data.get("value").trim(), unit:sourceUnit, subject_ref:data.get("supplier_id"),subject_kind:data.get("scope"),
        ...(data.get("scope")==="case"?{case_id:id,requirement_version:state.current.active_requirement_version}:{})
      }:scalar(data.get('value'));
      await api.addEvidence(id, { supplier_id: data.get("supplier_id") || null, document_id: data.get("document_id") || null, claim_key: data.get("claim_key"), claim_type: data.get("claim_type") || "sourcing_claim", confidentiality: data.get("confidentiality") || "case", value: evidenceValue, evidence_status: data.get("evidence_status"), source_label: data.get("source_label"), passage: data.get("passage"), scope: data.get("scope"), observed_at: data.get("observed_at") ? `${data.get("observed_at")}T00:00:00+00:00` : null, valid_until: data.get("valid_until") ? `${data.get("valid_until")}T23:59:59+00:00` : null, supersedes_id: old?.id || null, version: old ? old.version + 1 : 1 });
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
      const terms = event.submitter?.hasAttribute('data-save-itemized-offer')
        ? itemizedReplyOffer(form, form.dataset.supplier, Number(form.dataset.requirementVersion))
        : {quotation:data.get("include_quote") ? {...quotationTerms(data), supplier_id:form.dataset.supplier} : null};
      await api.reviewMessage(id, form.dataset.message, {note:data.get("note").trim(), ...terms});
      if (terms.quotation?.commercial) savedNotice = 'Reviewed offer saved. Refresh the comparison.';
    }
    // A successful document review is saved; retaining its draft blocks recording the result.
    if(form.id === "agent-document-form") delete form.dataset.unsaved;
    state.dirty = false; await refreshCurrent(); toast(savedNotice);
  });
}

function quotationTerms(data) {
  return { currency: data.get("currency").toUpperCase() || null, unit_price: data.get("unit_price") || null, delivery_charge: data.get("delivery_charge") || null, quantity: scalar(data.get("quantity")), lead_time_days: scalar(data.get("lead_time_days")), minimum_order_quantity: scalar(data.get("minimum_order_quantity")), valid_until: data.get("valid_until") ? `${data.get("valid_until")}T23:59:59+00:00` : null };
}
function openProjectDocuments() {
  if (canNavigate()) location.assign(projectEntryPath(location.pathname + location.search + location.hash));
}
function handleBrandHome(event) {
  const link = event.target.closest("[data-brand-home]");
  if (!link || event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  openDesk();
}
function bindEvents() {
  refreshSpecialistResults=bindSpecialistResults({api,state,openCase,otherEdits:composerOtherEdits,showError,setGoalBusy,
    openReview:targetId=>showAgentSection($('agent-work-scroll'),'agent-work-tools',{targetId})});
  mountFamilyIconSlots(document);
  bindFamilyIconClicks(document);
  const badgePopout=$('agent-badge-popout'),personaPanel=$('agent-persona-dialog');
  document.addEventListener('click',event=>{
    if(badgePopout.open&&!event.target.closest('#agent-badge-popout,[data-badge-popout]')&&!closeBadgePopout()){event.preventDefault();event.stopImmediatePropagation();return;}
    if(personaPanel.open&&!event.target.closest('#agent-persona-dialog,[data-agent-persona]')){if(state.busy){event.preventDefault();event.stopImmediatePropagation();}else personaPanel.close();}
  },true);
  document.addEventListener('keydown',event=>{if(event.key!=='Escape')return;if(badgePopout.open){event.preventDefault();closeBadgePopout();}if(personaPanel.open&&!state.busy){event.preventDefault();personaPanel.close();}});
  personaPanel.addEventListener('close',()=>{if(personaReturnFocus?.isConnected)personaReturnFocus.focus({preventScroll:true});});
  window.addEventListener('resize',positionBadgePanels);window.addEventListener('scroll',positionBadgePanels,true);
  badgePopout.addEventListener('cancel',event=>{event.preventDefault();closeBadgePopout();});
  badgePopout.addEventListener('close',()=>{
    badgePopoutReturnFocus?.setAttribute('aria-expanded','false');
    const replacement=$('desk-workspace').querySelector(`[data-badge-popout="${badgePopoutReturnFocus?.dataset.badgePopout}"][data-info-agent="${badgePopoutReturnFocus?.dataset.infoAgent}"]`);
    replacement?.setAttribute('aria-expanded','false');
    (badgePopoutReturnFocus?.isConnected?badgePopoutReturnFocus:replacement)?.focus({preventScroll:true});
  });
  badgePopout.addEventListener('input',event=>{if(event.target.closest('#badge-authority-form'))badgeControlDirty=true;});
  badgePopout.addEventListener('change',event=>{
    if(event.target.matches('[data-badge-authority-case]')){
      const caseId=event.target.value;
      if(badgeControlDirty){badgeControlPendingCase=caseId;event.target.value=badgeControlCaseId;badgePopout.querySelector('[data-badge-discard-bar]').hidden=false;}
      else loadBadgeAuthority(caseId);
    }
    if(event.target.name==='recipient_mode'){event.target.form.elements.allowed_recipients.disabled=event.target.value!=='named';event.target.form.querySelector('[data-recipient-names]').hidden=event.target.value!=='named';}
  });
  badgePopout.addEventListener('submit',event=>{if(event.target.id==='badge-authority-form'){event.preventDefault();saveBadgeAuthority(event.target);}});
  badgePopout.addEventListener('click',async event=>{
    const button=event.target.closest('button');if(!button)return;
    if(button.dataset.badgeLimitTab)selectBadgeLimitSection(button.dataset.badgeLimitTab);
    if(button.hasAttribute('data-close-badge-popout'))closeBadgePopout();
    if(button.hasAttribute('data-badge-keep')){badgeControlPendingCase=null;badgePopout.querySelector('[data-badge-discard-bar]').hidden=true;badgePopout.querySelector('#badge-authority-form [name=reason]')?.focus({preventScroll:true});}
    if(button.hasAttribute('data-badge-discard')){
      badgeControlDirty=false;badgePopout.querySelector('[data-badge-discard-bar]').hidden=true;
      if(badgeControlPendingCase!==null){const id=badgeControlPendingCase;badgeControlPendingCase=null;badgePopout.querySelector('[data-badge-authority-case]').value=id;loadBadgeAuthority(id);}else closeBadgePopout(true);
    }
    if(button.hasAttribute('data-badge-authority-retry'))loadBadgeAuthority(badgeControlCaseId);
    if(button.hasAttribute('data-badge-refresh')){button.disabled=true;badgePopout.setAttribute('aria-busy','true');await refreshBadgeConnections();badgePopout.removeAttribute('aria-busy');badgePopout.querySelector('[data-badge-refresh]')?.focus({preventScroll:true});}
  });
  document.addEventListener("click", handleBrandHome);
  document.addEventListener("click", handleIntroductionGo);
  $("introduction-nav").addEventListener("click", () => openIntroduction());
  bindWorkspaceControls({
    root:document,
    onTheme:toggleWorkspaceAppearance,
    onAppearance:button=>workspaceAppearance?.open(button),
    onNavigate:destination=>destination==='about' ? openIntroduction() : openSettings('personal',true,null,destination==='profile'?'profile':'appearance'),
    onLogout:async()=>{if(canNavigate()){await signOut($('app'),api,{clear:clearAuthenticatedScreen});}},
    onError:()=>toast('The requested action could not finish. Your saved work is retained.'),
  });
  document.addEventListener("click", handleSidebarControl);
  document.addEventListener('click',async event=>{
    const button=event.target.closest('[data-research-earlier],[data-research-resume],[data-research-more]');
    if(!button||state.busy)return;
    try {
      button.disabled=true;
      if(button.dataset.researchMore){
        const page=await api.specialistConversations(button.dataset.researchMore);
        if(button.isConnected)button.outerHTML=renderRecentResearchChats(page);
      } else if(button.dataset.researchResume) {
        if(!canNavigate())return;
        const thread=await api.specialistConversation(button.dataset.researchResume);
        if(thread.case_id){await openCase(thread.case_id,'agent-research',false);return;}
        rememberResearchConversation(thread);
        delete state.agentStartDrafts.research;
        await openAgentConversations('research',{entry:'new',resetDraft:true});
        delete state.agentStartDrafts.research;
      } else {
        const layout=button.closest('.explore-chat-layout'),caseId=state.page==='case'?state.current?.id:null;
        const current=researchConversation(caseId),scroll=layout.querySelector('.conversation-messages');
        const oldHeight=scroll.scrollHeight,top=scroll.scrollTop;
        const page=await api.specialistConversation(current.id,current.earlier_before);
        if(!button.isConnected)return;
        rememberResearchConversation(mergeResearchHistory(current,page));
        renderResearchIntakeTurns(layout,caseId);
        scroll.scrollTop=top+scroll.scrollHeight-oldHeight;
      }
    } catch(error){showError(error);} finally {if(button.isConnected)button.disabled=false;}
  });
  window.matchMedia?.("(prefers-color-scheme: dark)")?.addEventListener?.("change", () => queueMicrotask(syncWorkspaceAppearance));
  // Routine explanations use the same hover, focus and Escape behavior throughout the workspace.
  $("workspace-content").addEventListener('keydown',event=>{
    if(event.key==='Escape') event.target.closest?.('.saved-search-help')?.setAttribute('data-dismissed','');
  });
  for(const eventName of ['focusin','pointerover','click']) $("workspace-content").addEventListener(eventName,event=>{
    event.target.closest?.('.saved-search-help')?.removeAttribute('data-dismissed');
  });
  bindRequestForm({
    dialog: $("request-dialog"),
    form: $("request-form"),
    onInterpret: api.interpretIntake,
    onAuthorityTemplate:async()=>{const [template,categories]=await Promise.all([api.authorityTemplate(),api.categories()]);return {...template,categories};},
    onCreate: createCase,
  });
  goalFirst=bindGoalFirst({api,getCase:()=>state.current,getPreferences:()=>state.preferences?.values||{},openCase,refresh:refreshCurrent,run:mutation,notice:toast,onError:showError,isBusy:()=>state.busy,isDirty:()=>state.dirty,setBusy:setGoalBusy,onWork:stepBriefWork,onResearchReady:checkSavedResearch,onSourceIntent:()=>{sourceReadIntent+=1;},onClean:()=>{state.dirty=false;},onEditing:editable=>{if(editable){state.dirty=true;state.editEpoch+=1;}},onCreated:(_id,{source,stage}={})=>{
    if(source==='specialist'){delete state.agentStartDrafts[stage];return;}
    const form=$('goal-start-form');if(form){form.reset();form.querySelector('.entry-specialist').hidden=true;form.querySelector('.form-error').hidden=true;form.querySelector('[data-entry-files]').textContent='';}
    delete state.agentStartDrafts.brief;
  }});
  $('sourcing-entry-workspace').addEventListener('click',event=>{
    const button=event.target.closest('button');if(!button)return;
    if(button.hasAttribute('data-entry-command')){$('sourcing-desk').click();return;}
    if(button.hasAttribute('data-entry-cases')){openAgentConversations('brief');return;}
    if(button.dataset.entryCase){openCase(button.dataset.entryCase,'agent-brief').catch(showError);return;}
    if(button.dataset.entryExample){$('goal-input').value=button.dataset.entryExample;$('goal-input').focus();}
  });
  $('sourcing-entry-workspace').addEventListener('change',event=>{
    if(event.target.name==='intent'){$('goal-start-form').querySelector('.entry-specialist').hidden=event.target.value!=='specialist_task';return;}
    if(event.target.name!=='files')return;
    const files=[...event.target.files];$('sourcing-entry-workspace').querySelector('[data-entry-files]').textContent=files.map(f=>f.name).join(' · ');
  });
  $('sourcing-entry-workspace').addEventListener('submit',async event=>{
    event.preventDefault();if(state.busy)return;
    const form=event.target,button=event.submitter,files=[...(form.elements.files?.files||[])],error=form.querySelector('.form-error');
    error.hidden=true;
    if(files.length>8||files.some(f=>f.size>25*1024*1024)){error.textContent='Choose up to 8 documents, no larger than 25 MB each.';error.hidden=false;return;}
    const restingLabel=button.innerHTML;setGoalBusy(true);button.disabled=true;button.textContent='Sending…';form.setAttribute('aria-busy','true');
    try{const intent=form.elements.intent.value,stage=intent==='specialist_task'?form.elements.capability.value:'brief';await goalFirst.start(form.elements.goal.value.trim(),files,stage,intent);}
    catch(failure){if(state.page==='case'&&state.current?.goal_first)showError(failure,$('tab-content'));else{error.textContent=failure.message;error.hidden=false;}}
    finally{setGoalBusy(false);button.disabled=false;button.innerHTML=restingLabel;form.setAttribute('aria-busy','false');}
  });
  $("sourcing-desk").addEventListener("click", () => openDesk());
  for (const page of PORTFOLIO_PAGES) {
    if(page!=='quotations') $(`${page}-nav`).addEventListener("click", () => openPortfolio(page));
  }
  $("engage-nav").addEventListener('click',()=>openEngage());
  $("engage-folders").addEventListener('click',event=>{
    const folder=event.target.closest('[data-engage-folder]')?.dataset.engageFolder;
    if(folder) engageInbox.folder(folder);
  });
  $("settings-nav").addEventListener("click", () => openSettings("personal"));
  $("usage-analyst-nav").addEventListener("click", () => openUsage());
  $("software-review-nav")?.addEventListener("click",()=>openSoftwareReview());
  $("ai-project-nav").addEventListener("click", openProjectDocuments);
  $("capstone-nav").addEventListener("click", () => {
    if (!canNavigate()) return;
    const path = projectEntryPath(location.pathname + location.search + location.hash);
    location.assign(path.replace(/#.*$/, "#view=projects&project=inference-autopilot"));
  });
  $("back-to-desk").addEventListener("click", async () => {
    if(inlinePortfolioCase()) {if(!canNavigate())return;const page=state.portfolioContext.page;state.portfolioContext=null;state.current=null;state.dirty=false;$('workspace-content').append($('case-workspace'));showPage(page);await refreshPortfolio({preserve:false});updateUrl('replace');return;}
    openDesk();
  });
  aiSetup=bindAiSetup({api,getCase:()=>state.current,getTask:()=>state.tab==='agent-research'?'research_intake':state.current?.goal_first&&state.tab==='desk'?'intake':'agent_conversation',getViewVersion:aiSetupViewVersion,refresh:refreshAiSetup,onError:showError,navigate:navigateAiSetup});
  $("new-request").addEventListener("click", openSidebarSourcing);
  $("load-demo").addEventListener("click", (event) => loadDemo(event.currentTarget));
  $("secondary-workspace").addEventListener("click", async (event) => {
    if(event.target.closest("#case-workspace"))return;
    const button = event.target.closest("button,[data-settings-page]");
    if (!button) return;
    if(button.hasAttribute('data-workstream-group')){
      button.setAttribute('aria-expanded', String(button.getAttribute('aria-expanded') !== 'true'));
      return;
    }
    if(button.hasAttribute('data-case-register-view')){
      const stateFilter=button.closest('.portfolio-workspace')?.querySelector('.portfolio-filters select[name="state"]');
      if(stateFilter&&stateFilter.value!==button.dataset.caseRegisterView){
        stateFilter.value=button.dataset.caseRegisterView;
        stateFilter.dispatchEvent(new Event('change',{bubbles:true}));
      }
      return;
    }
    if(button.dataset.supplierView){await switchSupplierView(button.dataset.supplierView);return;}
    if(button.dataset.directoryAction){await directoryClick(button);return;}
    if(button.dataset.portfolioRecord){await expandPortfolioRecord(button.dataset.portfolioRecord);return;}
    if(button.dataset.portfolioTools){await openPortfolioTools(button.dataset.portfolioTools);return;}
    if(button.dataset.logoRemove){await savePortfolioLogo(button.dataset.logoRemove);return;}
    if(await handleSavedSearchClick(event))return;
    if(button.matches("[data-usage-action],[data-usage-agent],[data-usage-category],[data-usage-case],[data-usage-call],[data-usage-breakdown],[data-usage-open-case]")) {try{await handleUsageClick(button);}catch(error){showError(error,$('secondary-workspace'));}return;}
    if(button.dataset.settingsPage)event.preventDefault();
    if (button.dataset.settingsPage) {state.settingsNotice=null;await openSettings(null,true,state.systemCaseId,button.dataset.settingsPage);return;}
    if (button.dataset.settingsAction) {try{await handleSettingsAction(button);}catch(error){showError(error,$('secondary-workspace'));}return;}
    if (button.dataset.action === "portfolio-retry") { refreshPortfolio({ preserve: false }).catch(() => {}); return; }
    if (button.dataset.action === "portfolio-more") { refreshPortfolio({ append: true }).then(()=>state.portfolioRecordId&&!state.portfolioExpanded?restorePortfolioRecord(state.portfolioRecordId,{maxPages:0}):null).catch(() => {}); return; }
    if (button.dataset.case) {
      const target=button.dataset.evidence?{kind:'evidence',case_id:button.dataset.case,evidence_id:button.dataset.evidence}:button.dataset.quotation?{kind:'quotation',case_id:button.dataset.case,supplier_id:button.dataset.supplier,quotation_id:button.dataset.quotation}:button.dataset.message?{kind:'reply',case_id:button.dataset.case,supplier_id:button.dataset.supplier,message_id:button.dataset.message}:null;
      openCase(button.dataset.case,button.dataset.view||'desk',true,button.dataset.supplier||null,target).catch(showError);return;
    }
    if (button.dataset.systemCase) { await openSettings("administration", true, button.dataset.systemCase,"operations"); return; }
    if (button.dataset.page) {
      const workspace = button.dataset.page === "research" ? "academic" : button.dataset.page === "system" ? "administration" : "personal";
      await openSettings(workspace, true, button.dataset.systemCase || null,button.dataset.page === "system"?"operations":""); return;
    }
    if (button.dataset.action === "load-demo") {loadDemo(button);return;}
    if (button.dataset.settingKey) await savePersonalSetting(button.dataset.settingKey,button.dataset.settingValue);
  });
  $("secondary-workspace").addEventListener("keydown",event=>{if(event.target.id==='settings-search'&&event.key==='Escape'){event.target.value='';state.settingsSearch='';$('settings-navigation').innerHTML=renderSettingsNavigation(state.settingsPage,'',state.session.principal.roles);}});
  $("secondary-workspace").addEventListener("submit",event=>{if(event.target.matches("[data-directory-form],[data-directory-filter],[data-directory-link]")){event.preventDefault();directorySubmit(event.target);return;}if(event.target.matches('[data-category-assignment]')){event.preventDefault();savePortfolioCategory(event.target);return;}handleSavedSearchSubmit(event);});
  $("secondary-workspace").addEventListener("input", (event) => {
    if(event.target.closest("[data-category-assignment]")){state.dirty=true;state.editEpoch++;}
    if(event.target.closest("#case-workspace"))return;
    if(event.target.id === "settings-search") {
      state.settingsSearch=event.target.value;
      $("settings-navigation").innerHTML=renderSettingsNavigation(state.settingsPage,state.settingsSearch,state.session.principal.roles);return;
    }
    handleSavedSearchInput(event);
  });
  $("secondary-workspace").addEventListener("change", (event) => {
    if(event.target.closest("#case-workspace"))return;
    if(event.target.matches('[data-directory-page-size]')){directorySubmit(event.target.form);return;}
    if(event.target.dataset.supplierLogo){if(event.target.files[0])savePortfolioLogo(event.target.dataset.supplierLogo,event.target.files[0]);return;}
    if(event.target.matches('[data-portfolio-category]')){if(!canNavigate())return;if(inlinePortfolioCase()){$('workspace-content').append($('case-workspace'));const page=state.portfolioContext.page;state.portfolioContext=null;state.current=null;showPage(page);}state.dirty=false;state.portfolioCategory=event.target.value;state.portfolioExpanded=null;state.portfolioRecordId='';updateUrl('replace');refreshPortfolio({preserve:false}).catch(()=>{});return;}
    if(event.target.matches("[data-usage-filter]")) {filterUsage(event.target.dataset.usageFilter,event.target.value);return;}
    if(event.target.matches("[data-settings-case]")) {openSettings("administration",true,event.target.value||null,"operations");return;}
    if(handleSavedSearchScope(event))return;
    if (!event.target.closest(".portfolio-filters")) return;
    if(!canNavigate()) {const previous={data_class:state.portfolioDataClass,region:state.portfolioRegion,stage:state.portfolioStage,state:state.portfolioState};event.target.value=previous[event.target.name]||'';return;}
    if(inlinePortfolioCase()){$('workspace-content').append($('case-workspace'));const page=state.portfolioContext.page;state.portfolioContext=null;state.current=null;showPage(page);}
    state.portfolioExpanded=null;state.portfolioRecordId='';state.dirty=false;
    const form = event.target.form;
    state.portfolioDataClass = form.elements.data_class.value;
    state.portfolioRegion = form.elements.region.value;
    state.portfolioStage = form.elements.stage.value;
    state.portfolioState = form.elements.state.value;
    state.portfolioData = null;
      state.portfolioPageNotice = null;
    restoreSearch(getSavedSearch().state.query,searchScope());
    updateUrl("replace");
    refreshPortfolio({ preserve: false }).catch(() => {});
  });
  bindAgentPersonas();
  for(const eventName of ['input','change'])$('desk-workspace').addEventListener(eventName,event=>syncResearchPlan(event.target.closest('#research-start-form')));
  $('desk-workspace').addEventListener('input',event=>{if(['agent-conversation-search','agent-existing-case-search'].includes(event.target.id))filterAgentConversations(event.target);});
  $("desk-workspace").addEventListener("input", handleSavedSearchInput);
  $("desk-workspace").addEventListener("click", async (event) => {
    if (event.target.closest("#case-workspace")) return;
    const badgePopout=event.target.closest("[data-badge-popout]");
    if(badgePopout){event.preventDefault();showBadgePopout(badgePopout);return;}
    if(await handleSavedSearchClick(event))return;
    const control = event.target.closest("button,[data-desk-region]"); if (!control) return;
    if(control.dataset.agentSection?.startsWith('entry-research-')) {
      const pane=control.closest('#entry-research-work-scroll');
      if(pane)openWorkSection(pane,control.dataset.agentSection);
      return;
    }
    if(control.dataset.agentNew) {
      if(control.dataset.agentNew==='brief'&&state.health?.goal_first_entry){openNewSourcing();return;}
      if(control.dataset.agentNew==='research'&&state.health?.goal_first_entry){await openResearchDraft();return;}
      if(inlineAgentCase())await openAgentConversations(control.dataset.agentNew);
      toggleAgentStart(control.dataset.agentNew);return;
    }
    if(control.dataset.agentExisting) {
      await openAgentConversations(control.dataset.agentExisting,{entry:'cases'});return;
    }
    if (control.dataset.agentInfo) {
      const stage=control.dataset.infoAgent;
      if(state.deskMode==='recorded'&&state.deskAgent!==stage) {
        if(!canNavigate())return;
        state.agentRosterVisible=false;
        if(inlineAgentCase()) {
          try { await openCase(state.current.id,`agent-${stage}`); } catch(error) { showError(error); return; }
        } else { state.deskAgent=stage; renderDeskAgent(); updateUrl('push'); }
      }
      if(state.agentRosterVisible){state.agentRosterVisible=false;syncAgentCanvas();}
      const same = state.agentBadgeDetail?.kind === control.dataset.agentInfo && state.agentBadgeDetail?.stage === control.dataset.infoAgent;
      const cases=state.commandSummary?.items||state.cases;
      const caseId=control.dataset.infoCase||state.current?.id||agentPortfolio(cases).find(a=>a.stage===stage)?.current?.item.id||'';
      state.agentBadgeDetail = same ? null : {kind:control.dataset.agentInfo, stage, caseId};
      badgeReturnFocus = `[data-agent-info="${control.dataset.agentInfo}"][data-info-agent="${control.dataset.infoAgent}"]`;
      renderBadgeDetails({focus:!same});
      if (!same && control.dataset.agentInfo === 'connections') refreshBadgeConnections();
      return;
    }
    if (control.hasAttribute('data-close-agent-info')) {
      state.agentBadgeDetail = null; renderBadgeDetails();
      $('desk-workspace').querySelector(badgeReturnFocus)?.focus({preventScroll:true}); return;
    }
    if (control.hasAttribute('data-badge-refresh')) {refreshBadgeConnections();return;}
    if (control.hasAttribute('data-badge-settings')) {openSettings('administration',true,null,'integrations');return;}
    if (control.dataset.badgeAuthority) {openBadgeAuthority(control.dataset.badgeAuthority).catch(showError);return;}
    if(control.dataset.agentExample) {
      const field=$("agent-start-message");
      if(!field||state.busy)return;
      field.value=control.dataset.agentExample;
      field.focus();
      return;
    }
    if (control.dataset.settingKey) { saveShortcutPreference(control.dataset.settingKey, control.dataset.settingValue, control); return; }
    if (control.dataset.action === 'appearance-settings') { openSettings('personal',true,null,'appearance'); return; }
    if (control.dataset.case) {
      try {
        await openCase(control.dataset.case, control.dataset.view || "desk", true, control.dataset.supplier || null,
          null, {commandHandoff: control.hasAttribute('data-command-handoff')});
      } catch(error) {showError(error);}
    }
    else if (control.dataset.deskMode) {
      if (!canNavigate()) return;
      if (inlineAgentCase()) { ++state.openEpoch; state.current = null; state.dirty = false; showPage("desk"); }
      state.deskMode = control.dataset.deskMode;
      state.filter = "All"; state.deskRegion = "all"; state.deskAgent = "all"; state.deskCase = "all";
      renderDesk(); updateUrl("replace");
      if (sharedSearchVisible() && getSavedSearch().active()) getSavedSearch().submit();
    }
    else if (control.dataset.deskCase) { state.deskCase = control.dataset.deskCase; state.deskRegion = "all"; renderDesk(); updateUrl("replace"); }
    else if (control.dataset.deskRegion) { state.deskRegion = control.dataset.deskRegion; state.deskCase = "all"; renderDesk(); updateUrl("replace"); }
    else if (control.dataset.deskAgent) {
      if (control.closest("#command-map-dialog")) $("command-map-dialog").close();
      await activateAgentWorkspace(control.dataset.deskAgent,control.closest('.staff-badge')?'badge':control.closest('.agent-workspace-nav,.capability-tabs')?'switcher':'map');
    }
    else if (control.dataset.filter) { state.filter = control.dataset.filter; renderDesk(); updateUrl("replace"); }
    else if (control.dataset.action === "new-request") openNewSourcing();
    else if (control.dataset.action === "all-cases") openDeskCases();
    else if (control.dataset.action === "expand-map") { $("command-map-dialog").showModal(); renderDesk({ playFalcon: true }); }
    else if (control.dataset.action === "close-map") { $("command-map-dialog").close(); renderDesk(); $("desk-workspace").querySelector('[data-action="expand-map"]')?.focus(); }
    else if (control.dataset.action === "load-demo") loadDemo(control);
    else if (control.dataset.action === "retry-cases") refreshCases().catch(showError);
  });
  $("desk-workspace").addEventListener("change", (event) => {
    if(event.target.matches('#agent-direct-form input[type=file]')){showAgentSelectedFiles(event.target);return;}
    if(handleSavedSearchScope(event))return;
    if (event.target.id === 'badge-authority-case' && state.agentBadgeDetail) {
      state.agentBadgeDetail.caseId = event.target.value; renderBadgeDetails();
      $('badge-authority-case')?.focus({preventScroll:true}); return;
    }
    if (!event.target.matches("[data-command-region]")) return;
    state.deskRegion = event.target.value; state.deskCase = "all";
    renderDesk(); updateUrl("replace");
  });
  $("desk-workspace").addEventListener("cancel", (event) => {
    if (event.target.id !== "command-map-dialog") return;
    event.preventDefault(); event.target.close(); renderDesk();
    $("desk-workspace").querySelector('[data-action="expand-map"]')?.focus();
  }, true);
  $("desk-workspace").addEventListener("keydown", (event) => {
    const region = event.target.closest('[role="button"][data-desk-region]');
    if (!region || !["Enter", " "].includes(event.key)) return;
    event.preventDefault(); region.dispatchEvent(new MouseEvent("click", { bubbles: true }));
  });
  $("desk-workspace").addEventListener("submit", (event) => {
    if (event.target.closest("#case-workspace")) return;
    if (handleSavedSearchSubmit(event)) return;
    if(event.target.id==='agent-direct-form') {event.preventDefault();startAgentTask(event.target,event.submitter||event.target.querySelector('button[type="submit"]'));return;}
  });
  $("tab-content").addEventListener("keydown",event=>{if(event.key==='Escape'&&!$('research-inline-inspection')?.hidden&&$('research-inline-inspection')){event.preventDefault();closeResearchInspection();}});
  $("tab-content").addEventListener("keydown",event=>{if(event.key==='Escape'&&$('agent-inline-inspection')&&!$('agent-inline-inspection').hidden){event.preventDefault();closeAgentSource();}});
  $("case-tabs").addEventListener("click", (event) => { const button = event.target.closest("[data-tab]"); if (button && state.current) openCase(state.current.id, button.dataset.tab).catch(showError); });
  $("case-tabs").addEventListener("keydown", (event) => {
    if (!["ArrowLeft", "ArrowRight"].includes(event.key)) return;
    event.preventDefault(); const tabs = [...$("case-tabs").querySelectorAll("button")]; const index = tabs.indexOf(document.activeElement);
    const next = tabs[(index + (event.key === "ArrowRight" ? 1 : -1) + tabs.length) % tabs.length]; next.focus(); next.click();
  });
  $("case-journey").addEventListener("submit",async event=>{
    const form=event.target;if(!form.matches('[data-case-adoption]'))return;
    event.preventDefault();if(state.busy||form.dataset.reviewing!=='true'||state.current?.id!==form.dataset.caseId)return;
    await mutation(event.submitter,form,async()=>{
      form.dataset.requestKey ||= crypto.randomUUID();
      const values=new FormData(form),id=form.dataset.caseId;
      await api.adoptGoal(id,{request_key:form.dataset.requestKey,expected_context_fingerprint:values.get('fingerprint'),expected_native_requirement_version:Number(values.get('requirements')),expected_authority_version:Number(values.get('authority'))});
      state.dirty=false;await openCase(id,'agent-brief',false);
    });
    if(state.current?.goal_first)goalFirst.reviewDelegation();
  });
  $("case-journey").addEventListener("click", async (event) => {
    const mode=event.target.closest('[data-case-mode]');
    if(mode){
      if(state.busy||state.dirty&&mode.dataset.caseMode!=='cancel-adopt'){toast('Save or close your current edit before changing modes.');return;}
      if(mode.dataset.caseMode==='adopt'||mode.dataset.caseMode==='cancel-adopt'){
        const form=$('case-journey').querySelector('[data-case-adoption]');form.hidden=mode.dataset.caseMode==='cancel-adopt';form.dataset.reviewing=String(!form.hidden);state.dirty=!form.hidden;state.editEpoch+=1;if(!form.hidden)form.querySelector('button').focus();return;
      }
      await openCase(state.current.id,'agent-brief');goalFirst.reviewDelegation();return;
    }
    const button = event.target.closest("[data-view]");
    if (button && state.current) openCase(state.current.id, button.dataset.view).catch(showError);
  });
  $("case-facts").addEventListener("click", (event) => contentClick(event).catch(showError));
  $("tab-content").addEventListener("click", (event) => {
    const engageLink=event.target.closest('a[data-open-engage-thread]');
    if (engageLink) {
      if (event.metaKey||event.ctrlKey||event.shiftKey||event.altKey) return;
      event.preventDefault();
      Promise.resolve(openEngage(new URL(engageLink.href).searchParams)).catch(showError);
      return;
    }
    const person = event.target.closest("[data-person]");
    if (person) {
      if (state.busy || state.dirty) { toast("Finish your edits before changing the companion appearance."); return; }
      saveShortcutPreference("assistant", person.dataset.person, person); return;
    }
    contentClick(event).catch(showError);
  });
  $("tab-content").addEventListener("submit", (event) => contentSubmit(event).catch(showError));
  const markUnsaved = (event) => {
    sizeChatInput(event.target);
    if (event.target.readOnly || event.target.form?.id==='research-next-step' || event.target.matches("[data-research-select]") || event.target.closest('#goal-ai-form,#goal-ai-editor-form')) return;
    const editor = event.target.closest("form,[data-draft],[data-generation]");
    if(markComposerUnsaved(editor))return;
    if (editor) editor.dataset.unsaved = "true";
    state.editEpoch += 1;
    state.dirty = true;
  };
  $("tab-content").addEventListener("input", markUnsaved);
  $("tab-content").addEventListener("change", markUnsaved);
  $("tab-content").addEventListener("change",event=>{if(state.current?.goal_first)goalFirst.change(event);});
  $("tab-content").addEventListener("change",event=>{if(event.target.matches("[data-research-select]"))updateResearchSelection();});
  $("tab-content").addEventListener("click", handleReplyOfferClick);
  $("tab-content").addEventListener("change", (event) => { if (event.target.name === "include_quote") event.target.closest("form").querySelector(".quote-inputs").hidden = !event.target.checked; });
  $("tab-content").addEventListener("change", (event) => {
    const form=event.target.form;
    if(form?.id !== "agent-document-form") return;
    if(event.target.name === "file" && event.target.files.length) form.elements.document_id.value="";
    if(event.target.name === "document_id" && event.target.value) form.elements.file.value="";
    if(event.target.name !== "supplier_id") return;
    form.querySelector("[data-new-supplier]").hidden = event.target.value !== "new";
    form.elements.new_supplier_name.required = event.target.value === "new";
    for(const option of form.elements.document_id.options) {
      option.disabled = Boolean(option.dataset.owner && option.dataset.owner !== event.target.value);
      if(option.disabled && option.selected) form.elements.document_id.value="";
    }
  });
  $("tab-content").addEventListener("change", (event) => {
    if (event.target.name !== "recipient_mode") return;
    const textarea = event.target.closest("form").elements.allowed_recipients;
    textarea.disabled = event.target.value !== "named";
    if (textarea.disabled) textarea.value = "";
    state.dirty = true;
  });
  $("reduce-motion").addEventListener("click", (event) => saveShortcutPreference("reduced_motion", !state.reducedMotion, event.currentTarget));
  $("more-actions").addEventListener("click", () => { $("action-menu").hidden = !$("action-menu").hidden; $("more-actions").setAttribute("aria-expanded", String(!$("action-menu").hidden)); });
  $("stop-case").addEventListener("click", () => { $("action-menu").hidden = true; $("more-actions").setAttribute("aria-expanded", "false"); $("stop-dialog").showModal(); });
  $("stop-form").addEventListener("submit", (event) => {
    if (event.submitter.value === "cancel") return;
    event.preventDefault(); mutation(event.submitter, event.target, async () => { await api.stop(state.current.id, new FormData(event.target).get("reason")); $("stop-dialog").close(); event.target.reset(); await refreshCurrent(); toast("Case stopped. Pending supplier actions are cancelled."); });
  });
  $("evidence-detail").addEventListener('submit',event=>{
    if(event.target.id!=='research-allowance-form')return;event.preventDefault();const form=event.target,values=new FormData(form);
    const payload={action:'increase',reason:values.get('reason').trim(),max_requests:Number(values.get('max_requests')),additional_minutes:Number(values.get('additional_minutes'))};
    if(values.get('max_cost_aed'))payload.max_cost_aed=values.get('max_cost_aed');
    mutation(event.submitter,form,async()=>{await api.controlResearch(state.current.id,payload);$('evidence-drawer').close();await refreshCurrent();toast('Allowance updated. Research continues only when you choose Continue.');});
  });
  $("close-drawer").addEventListener("click", () => $("evidence-drawer").close());
  $("evidence-drawer").addEventListener("close", () => { if(closingSourceForNavigation){closingSourceForNavigation=false;sourceReturnFocus=null;return;} if(state.recordTarget?.kind==='evidence'){state.recordTarget=null;updateUrl('replace');$('workspace-title').focus({preventScroll:true});} const replacement=sourceReturnFocus?.dataset.researchSource?document.querySelector(`[data-research-source="${CSS.escape(sourceReturnFocus.dataset.researchSource)}"]`):sourceReturnFocus?.dataset.researchDetail?document.querySelector(`[data-research-detail="${CSS.escape(sourceReturnFocus.dataset.researchDetail)}"]`):null;(sourceReturnFocus?.isConnected?sourceReturnFocus:replacement||$('agent-heading'))?.focus({preventScroll:true});sourceReturnFocus=null; });
  $("dismiss-error").addEventListener("click", () => ($("global-error").hidden = true));
  $('settings-dialog').addEventListener('cancel',event=>{event.preventDefault();closeSettingsDialog();});
  $('settings-dialog').addEventListener('input',()=>{state.settingsDirty=true;});
  $('settings-dialog').addEventListener('change',()=>{state.settingsDirty=true;});
  $('settings-dialog').addEventListener('submit',handleSettingsFormSubmit);
  $('settings-dialog').addEventListener('click',event=>{
    const control=event.target.closest('[data-settings-action]');
    if(control)handleSettingsAction(control).catch(error=>showError(error,$('settings-dialog')));
  });
  $("session-status").addEventListener("click", async (event) => {
    if (!event.target.closest("[data-logout]")) return;
    if(canNavigate())await signOut($('app'),api,{clear:clearAuthenticatedScreen});
  });
  $("refresh-state").addEventListener("click", () => refreshSavedState().catch(showError));
  window.addEventListener("popstate", (event) => {
    if(restoringHistory) {restoringHistory=false;return;}
    if (!canNavigate()) {
      const targetIndex=event.state?.saqrIndex;
      if(Number.isInteger(targetIndex) && targetIndex!==navigationIndex) {
        restoringHistory=true;history.go(navigationIndex-targetIndex);
      } else history.forward();
      return;
    }
    navigationIndex=event.state?.saqrIndex ?? navigationIndex;
    const params = new URL(location.href).searchParams; const id = params.get("case");
    if (shouldShowIntroduction(params, state.preferences?.values)) openIntroduction(false);
    else if (id) openCaseLocation(params);
    else if (['engage','quotations'].includes(params.get('view'))) openEngage(params,false);
    else if (params.get("view")==="software-review") openSoftwareReview(false,params.get("topic")||"overview");
    else if (params.get("view")==="usage") openUsage(false,params.get("case_id"));
    else if (PORTFOLIO_PAGES.has(params.get("view"))) openPortfolio(params.get("view"), false, {
      supplierView:params.get('supplier_view'),recordId:params.get('record')||'',categoryId:params.get("category_id")||"", query: params.get("q") || "", dataClass: params.get("data_class"),
      region: params.get("region"), stage: params.get("stage"), state: params.get("state"), mapRegion:params.get("map_region"),
    });
    else if (["system", "research", "settings"].includes(params.get("view"))) {
      const workspace = params.get("view") === "system" ? "administration" : params.get("view") === "research" ? "academic" : params.get("workspace") || "personal";
      const route=resolveSettingsRoute(workspace,params.get("section"),params.get("view"),location.hash);
      openSettings(route.workspace,false,params.get("case_id"),route.section);
    }
    else { applyDeskParams(params); openDesk(false); }
  });
  window.addEventListener("beforeunload", (event) => { if (state.dirty || state.settingsDirty || $("goal-input")?.value.trim() || $("goal-start-form")?.elements.files?.files.length) { event.preventDefault(); event.returnValue = ""; } });
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) { state.nextPollAt = 0; poll(); }
  });
  systemMotionPreference?.addEventListener?.("change", () => {
    applyMotionPreference();
    if (state.page === "desk") renderDesk();
    if (state.page === "settings" && !$("settings-dialog").open) renderSettings();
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
  if(!state.session?.authenticated)return;
  if (["about", "unavailable"].includes(state.page) || state.busy || document.hidden || pollInFlight || portfolioRequests || (sharedSearchVisible() && getSavedSearch().active())) return;
  if (Date.now() < state.nextPollAt) return;
  pollInFlight = true;
  try {
    await workspaceAi?.refresh({force:false});
    if(state.healthRecoveryPending||state.health?.prototype)await refreshRuntimeHealth();
    if(!state.session?.authenticated)return;
    if (state.page==='engage') return;
    if (PORTFOLIO_PAGES.has(state.page)) {
      if(state.portfolioRecordId&&!(state.page==='suppliers'&&state.supplierView!=='cases')) {
        const notice=$('refresh-notice'),copy=notice.querySelector?.('span');
        if(copy)copy.textContent='Automatic updates are paused to preserve your selected record.';
        notice.hidden=false;return;
      }
      if(state.page==='suppliers'&&state.supplierView!=='cases'&&(state.dirty||state.directory.loading||document.activeElement?.closest('[data-directory-filter]')))return;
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
    if (state.busy) return;
    state.pollFailures = 0;
    state.nextPollAt = 0;
    const changed = JSON.stringify(fresh.research_online)!==JSON.stringify(state.current.research_online) ||
      JSON.stringify(fresh.research_web_search)!==JSON.stringify(state.current.research_web_search) ||
      goalProjectionSignature(fresh.goal_first)!==goalProjectionSignature(state.current.goal_first) || JSON.stringify(fresh.ai_assistance)!==JSON.stringify(state.current.ai_assistance) || JSON.stringify(fresh.research_assistance)!==JSON.stringify(state.current.research_assistance) || JSON.stringify(fresh.agent_conversations) !== JSON.stringify(state.current.agent_conversations) || (state.current.goal_first?goalResearchSignature(fresh.research)!==goalResearchSignature(state.current.research):JSON.stringify(fresh.research)!==JSON.stringify(state.current.research)) || fresh.context_fingerprint !== state.current.context_fingerprint || JSON.stringify(fresh.run) !== JSON.stringify(state.current.run) || fresh.latest_decision_package?.id !== state.current.latest_decision_package?.id || JSON.stringify(fresh.drafts) !== JSON.stringify(state.current.drafts) || JSON.stringify(fresh.messages) !== JSON.stringify(state.current.messages) || JSON.stringify(fresh.quotations) !== JSON.stringify(state.current.quotations);
    if (state.tab==='agent-research' && $('tab-content')?.querySelector?.('[data-research-progress][data-phase="offline"]')) {
      researchIndicator($('tab-content'),...researchProgress(fresh));
    }
    if (!changed) return;
    if (state.dirty || $("agent-ai-setup-view")?.hidden === false || (state.current.goal_first && $("goal-case-editor")?.hidden === false)) {
      refreshSpecialistResults?.(fresh);
      if(state.tab==='agent-research' && $('tab-content')?.querySelector?.('[data-research-progress][data-phase="working"]')) {
        const [phase,label]=researchProgress(fresh);
        researchIndicator($('tab-content'),phase,phase==='working'?label:'Updates ready · refresh');
      }
      const materialChange=fresh.context_fingerprint!==state.current.context_fingerprint;
      if(materialChange){
        state.current=markResultsStale(state.current);
        refreshStaleResultViews();
      }
      const notice=$("refresh-notice"),copy=notice.querySelector?.('span');
      if(copy)copy.textContent=materialChange?'Saved evidence, terms or validity changed. Previous results need a fresh check; your edits are preserved.':'The saved case changed. Your current view is preserved.';
      notice.hidden = false; return;
    }
    const view = captureView(); state.motion = observedMotion(state.current, fresh);
    state.current = { ...fresh, reusable_knowledge: state.current.reusable_knowledge };
    renderCase(); restoreView(view); await refreshCases({ silent: true }); setTimeout(() => (state.motion = {}), 1800);
  } catch {
    if(!state.session?.authenticated)return;
    if (!state.busy && state.tab==='agent-research' && $('tab-content')?.querySelector?.('[data-research-progress][data-phase="working"]')) {
      researchIndicator($('tab-content'),'offline','Reconnecting…');
    }
    state.pollFailures += 1;
    state.nextPollAt = Date.now() + [6000, 12000, 30000][Math.min(state.pollFailures - 1, 2)];
    state.healthRecoveryPending=true;
    $("runtime-status").textContent = "Server unavailable · saved data is retained";
  } finally {
    pollInFlight = false;
  }
}
async function boot() {
  setAuthenticationHandler(()=>{clearAuthenticatedScreen();location.replace('/?view=desk&signed_out=expired');});
  state.session = await api.authStatus();
  if (!state.session.authenticated) {
    mountAuthGate($('app'),state.session,api,{notice:new URLSearchParams(location.search).get('signed_out')==='expired'?'Your session ended. Sign in again. Unsaved edits were not saved.':''});
    return;
  }
  $("workspace-navigation").innerHTML=renderWorkspaceNavigation();
  engageInbox=createEngageInbox($("secondary-workspace"),{
    api,canNavigate,onNavigation:syncEngageNavigation,onCount:updateEngageCount,saved:toast,
    dirty:value=>{state.dirty=value;state.editEpoch++;},
    busy:value=>value===undefined?state.busy:(state.busy=value),
    navigateCase:(thread,quote)=>openCase(thread.case_id,'suppliers',true,thread.supplier_id,quote?
      {kind:'quotation',case_id:thread.case_id,supplier_id:thread.supplier_id,quotation_id:quote}:null).catch(showError),
  });
  $("workspace-header").innerHTML=renderWorkspaceHeader({principal:state.session.principal,appearance:document.documentElement.dataset.appearance});
  observeWorkspaceHeader();
  bindEvents();
  workspaceAi=bindWorkspaceAiSwitch({api,canControl:state.session.principal.roles.includes('release_owner'),
    onChanged:async runtime=>{
      if(state.current)await refreshAiSetup();
      toast(runtime.state==='accepting'?'AI work is on. Case approvals and spending limits still apply.':'AI work is off. Saved work is kept; existing work can finish.');
    }});
  applySidebarMode();
  await hydratePreferences();
  workspaceAppearance = createWorkspaceAppearance({
    readProfile:()=>state.preferences?.values,
    saveProfile:async changes=>{ state.busy=true;try { await persistPreferences(changes); } finally { state.busy=false; } },
    canOpen:()=>{ if (state.busy || state.dirty) { toast('Finish your edits before changing appearance.');return false; } return true; },
    onSaved:toast,
  });
  const principal = state.session.principal;
  $("session-status").innerHTML = `<strong>${escape(principal.display_name)}</strong><small>${principal.development ? "Development identity · loopback only" : escape(principal.roles.join(" · ") || "No workspace role")}</small>${principal.development ? "" : '<button class="text-button" type="button" data-logout>Sign out</button>'}`;
  try { await refreshRuntimeHealth(); } catch { state.health = {};state.healthAt=null;state.healthRecoveryPending=true;$("runtime-status").textContent='Setup status unavailable · saved data is retained'; }
  if(!state.session?.authenticated)return;
  await refreshCases();
  const params = new URL(location.href).searchParams; const id = params.get("case");
  if (shouldShowIntroduction(params, state.preferences.values)) openIntroduction(false);
  else if (id) await openCaseLocation(params);
  else if (['engage','quotations'].includes(params.get('view'))) await openEngage(params,false);
  else if (params.get("view")==="software-review") await openSoftwareReview(false,params.get("topic")||"overview");
  else if (params.get("view")==="usage") await openUsage(false,params.get("case_id"));
  else if (PORTFOLIO_PAGES.has(params.get("view"))) await openPortfolio(params.get("view"), false, {
    supplierView:params.get('supplier_view'),recordId:params.get('record')||'',categoryId:params.get("category_id")||"", query: params.get("q") || "", dataClass: params.get("data_class"),
    region: params.get("region"), stage: params.get("stage"), state: params.get("state"), mapRegion:params.get("map_region"),
  });
  else if (["system", "research", "settings"].includes(params.get("view"))) {
    const workspace = params.get("view") === "system" ? "administration" : params.get("view") === "research" ? "academic" : params.get("workspace") || "personal";
    const route=resolveSettingsRoute(workspace,params.get("section"),params.get("view"),location.hash);
    await openSettings(route.workspace,false,params.get("case_id"),route.section);
  } else if (!params.has("view") && state.preferences.values.start_destination === "last_workspace") {
    const destination = state.preferences.values.last_workspace;
    if (['engage','quotations'].includes(destination)) await openEngage(new URLSearchParams({view:destination}),false);
    else if (PORTFOLIO_PAGES.has(destination)) await openPortfolio(destination, false);
    else if (destination === "settings") await openSettings("personal", false);
    else { applyDeskParams(params); openDesk(false); }
  } else { applyDeskParams(params); openDesk(false); }
  if(requestHandoff(params)&&!state.busy) openNewSourcing();
  else refreshSpecialistResults?.openPackLocation(params);
  state.hydrated = true; $("app").setAttribute("aria-busy", "false"); pollTimer=setInterval(poll, 3000);
}
boot().catch((error) => {
  if(authenticationEnded)return;
  showError(error);
  if(new URLSearchParams(location.search).has("case") && state.session?.authenticated && $("workspace-title")) showRecordUnavailable(error);
  $("app").setAttribute("aria-busy", "false");
});
