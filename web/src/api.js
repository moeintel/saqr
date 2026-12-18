import {ownerOf} from './agents/roles.js';
const jsonHeaders = { "Content-Type": "application/json" };
let authenticationGeneration=0;
let authenticationHandler=()=>{};
export const setAuthenticationHandler=handler=>{authenticationHandler=handler;};
export const invalidateAuthentication=()=>{authenticationGeneration+=1;};
const cookie = (name) => document.cookie
  .split(";")
  .map((part) => part.trim())
  .find((part) => part.startsWith(`${name}=`))
  ?.slice(name.length + 1);
async function request(path, options = {}) {
  const generation=authenticationGeneration;
  const {responseType,...fetchOptions}=options;
  let response;
  try {
    const headers = new Headers(options.headers || {});
    const method = (options.method || "GET").toUpperCase();
    headers.set("X-Saqr-Money-Contract", "decimal-v1");
    if (!["GET", "HEAD", "OPTIONS"].includes(method)) {
      const csrf = cookie("saqr_csrf");
      if (csrf && !headers.has('X-CSRF-Token')) headers.set("X-CSRF-Token", decodeURIComponent(csrf));
    }
    response = await fetch(path, {
      ...fetchOptions,
      headers,
      credentials: "same-origin",
    });
  } catch (error) {
    if (error.name === "AbortError") throw error;
    throw new Error(
      "The Saqr server could not be reached. Your saved case is retained.",
    );
  }
  if(response.ok&&/^\/api\/(?:cases|portfolio|sourcing-tasks|intake|demo|system-record)(?:[/?]|$)/.test(path)&&response.headers?.get('X-Saqr-Money-Contract')!=='decimal-v1')throw Object.assign(new Error('Reload the updated Saqr client and server before using monetary data.'),{code:'money_contract_required',status:409});
  const payload = response.ok&&responseType==='blob' ? await response.blob() : await response.json().catch(() => null);
  if(generation!==authenticationGeneration)throw Object.assign(new Error('The sign-in session changed.'),{code:'auth_changed'});
  if(response.status===401 && payload?.code==='authentication_required') {invalidateAuthentication();authenticationHandler();}
  if (!response.ok) {
    const detail = Array.isArray(payload?.detail)
      ? payload.detail
          .map((item) => `${item.loc?.slice(1).join(" · ")}: ${item.msg}`)
          .join("; ")
      : typeof payload?.detail === "string"
        ? payload.detail
        : `Request failed (${response.status}).`;
    throw Object.assign(new Error(detail), {status: response.status, code: payload?.code, aiAssistance: payload?.ai_assistance, conversation:payload?.conversation,
      ...(payload?.code==='commercial_questions_withheld'?{reviewReason:payload.reason}: {})});
  }
  return payload;
}
const send = (path, body, method = "POST") =>
  request(path, { method, headers: jsonHeaders, body: JSON.stringify(body) });
const casePath = (id) => `/api/cases/${encodeURIComponent(id)}`;
const queryPath = (path, params = {}) => {
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== null && value !== undefined && value !== "") query.set(key, value);
  }
  return `${path}${query.size ? `?${query}` : ""}`;
};
export const api = {
  directoryTemplate:()=>request('/api/directory/template'),
  directoryRecords:params=>request(queryPath('/api/directory/records',params)),
  directoryRecord:id=>request(`/api/directory/records/${encodeURIComponent(id)}`),
  directoryVersions:id=>request(`/api/directory/records/${encodeURIComponent(id)}/versions`),
  saveDirectory:(body,id)=>send(id?`/api/directory/records/${encodeURIComponent(id)}`:'/api/directory/records',body,id?'PUT':'POST'),
  archiveDirectory:(id,version)=>send(queryPath(`/api/directory/records/${encodeURIComponent(id)}/archive`,{expected_version:version}),{}),
  linkDirectory:(id,caseId,version)=>send(queryPath(`${casePath(caseId)}/directory/${encodeURIComponent(id)}/link`,{expected_version:version,identity_reviewed:true}),{}),
  categories: () => request('/api/categories'),
  saveCategory: (body,id=null) => send(id?`/api/categories/${encodeURIComponent(id)}`:'/api/categories',body,id?'PATCH':'POST'),
  removeCategory: (id,version) => request(queryPath(`/api/categories/${encodeURIComponent(id)}`,{expected_version:version}),{method:'DELETE'}),
  uploadArtwork: (file,caseId=null) => {const body=new FormData();body.set('file',file);return request(queryPath('/api/catalogue-assets',{case_id:caseId}),{method:'POST',body});},
  assignCategory: (id,body) => send(`${casePath(id)}/category`,body,'PUT'),
  assignLogo: (id,supplier,body) => send(`${casePath(id)}/suppliers/${encodeURIComponent(supplier)}/logo`,body,'PUT'),
  readiness: () => request("/api/health"),
  authStatus: () => request("/api/auth/status"),
  localLoginContext:()=>request('/api/auth/local/context'),
  localLogin:(body,csrf)=>request('/api/auth/local/login',{method:'POST',headers:{...jsonHeaders,'X-CSRF-Token':csrf},body:JSON.stringify(body)}),
  logout: () => request("/api/auth/logout", { method: "POST" }),
  health: () => request("/api/runtime-status"),
  preferences: () => request("/api/settings/preferences"),
  updatePreferences: (body) => send("/api/settings/preferences", body, "PUT"),
  resetPreferences: () => request("/api/settings/preferences", { method: "DELETE" }),
  administration: () => request("/api/settings/administration"),
  setMembershipRole: (principal, body) =>
    send(`/api/settings/memberships/${encodeURIComponent(principal)}/role`, body, "PUT"),
  setCaseAccess: (principal, body) =>
    send(`/api/settings/memberships/${encodeURIComponent(principal)}/case`, body, "PUT"),
  startRetrievalBuild: body => send('/api/settings/retrieval/builds',body),
  controlRetrievalBuild: (id,body) => send(`/api/settings/retrieval/builds/${encodeURIComponent(id)}/control`,body),
  collectionItems: (id,offset=0) => request(`/api/settings/research-index/jobs/${encodeURIComponent(id)}/items?offset=${encodeURIComponent(offset)}&limit=50`),
  startCollection: (body) => send("/api/settings/research-index/jobs", body),
  controlCollection: (id,body) => send(`/api/settings/research-index/jobs/${encodeURIComponent(id)}/control`, body),
  createConfiguration: (body) => send("/api/settings/configurations", body),
  previewMailboxProfile: body => send('/api/settings/mailbox/preview',body),
  approveMailboxProfile: body => send('/api/settings/mailbox/releases',body),
  revokeMailboxProfile: id => send(`/api/settings/mailbox/releases/${encodeURIComponent(id)}/revoke`,{}),
  createMailboxConfiguration: body => send('/api/settings/mailbox/configurations',body),
  validateConfiguration: (id) => send(`/api/settings/configurations/${encodeURIComponent(id)}/validate`, {}),
  activateConfiguration: (id) => send(`/api/settings/configurations/${encodeURIComponent(id)}/activate`, {}),
  controlRuntime: (action,payload) => send(`/api/settings/runtime-control/${encodeURIComponent(action)}`,payload),
  runtimeControl: () => request('/api/settings/runtime-control'),
  academicRegistry: () => request("/api/settings/academic"),
  requestAcademicDataset: (body) => send("/api/settings/academic/datasets", body),
  decideAcademicDataset: (id, body) =>
    send(`/api/settings/academic/datasets/${encodeURIComponent(id)}/decision`, body),
  assignAcademicReviewer: (body) => send("/api/settings/academic/reviewers", body),
  createAcademicRun: (body) => send("/api/settings/academic/runs", body),
  freezeAcademicRun: (id) => send(`/api/settings/academic/runs/${encodeURIComponent(id)}/freeze`, {}),
  queueAcademicRun: (id) => send(`/api/settings/academic/runs/${encodeURIComponent(id)}/queue`, {}),
  attachAcademicResult: (id) => send(`/api/settings/academic/runs/${encodeURIComponent(id)}/attach-result`, {}),
  runRecovery: () => send("/api/recovery/run", {}),
  authorityTemplate: () => request("/api/authority-template"),
  modelUsage: (params = {}) => request(queryPath("/api/model-usage", params)),
  systemRecord: (caseId = null) => request(`/api/system-record${caseId ? `?case_id=${encodeURIComponent(caseId)}` : ""}`),
  researchEvidence: () => request("/api/research-evidence"),
  interpretIntake: (body) => send("/api/intake/interpret", body),
  listCases: () => request("/api/cases"),
  portfolio: (params = {}) => request(queryPath("/api/portfolio", params)),
  portfolioSuppliers: (params = {}) => request(queryPath("/api/portfolio/suppliers", params)),
  portfolioQuotations: (params = {}) => request(queryPath("/api/portfolio/quotations", params)),
  engageInbox: (params, signal) => request(queryPath("/api/portfolio/engage", params), {signal}),
  engageThread: (id, supplier, signal) => request(`${casePath(id)}/engage/${encodeURIComponent(supplier)}`, {signal}),
  engagementRuns: (id, supplier, signal) => request(`${casePath(id)}/engage/${encodeURIComponent(supplier)}/runs`, {signal}),
  mailAttachment: (id,supplier,run,source,part) => request(`${casePath(id)}/engage/${encodeURIComponent(supplier)}/runs/${encodeURIComponent(run)}/mail-sources/${encodeURIComponent(source)}/parts/${encodeURIComponent(part)}`, {responseType:'blob'}),
  startEngagement: (id, supplier, body) => send(`${casePath(id)}/engage/${encodeURIComponent(supplier)}/runs`, body),
  controlEngagement: (id, supplier, run, body) => send(`${casePath(id)}/engage/${encodeURIComponent(supplier)}/runs/${encodeURIComponent(run)}/control`, body),
  stepEngagement: (id, supplier, run) => send(`${casePath(id)}/engage/${encodeURIComponent(supplier)}/runs/${encodeURIComponent(run)}/step`, {}),
  reconcileEngagement: (id,supplier,run,body) => send(`${casePath(id)}/engage/${encodeURIComponent(supplier)}/runs/${encodeURIComponent(run)}/reconcile`,body),
  approveEngagementPermission: (id,supplier,run,kind,body) => send(`${casePath(id)}/engage/${encodeURIComponent(supplier)}/runs/${encodeURIComponent(run)}/${encodeURIComponent(kind)}-permission`,body),
  revokeEngagementPermission: (id,supplier,run,kind,approval) => send(`${casePath(id)}/engage/${encodeURIComponent(supplier)}/runs/${encodeURIComponent(run)}/${encodeURIComponent(kind)}-permissions/${encodeURIComponent(approval)}/revoke`,{}),
  saveEngageDraft: (id, supplier, body) => send(`${casePath(id)}/engage/${encodeURIComponent(supplier)}/draft`, body),
  editEngageDraft: (id, supplier, draft, body) => send(`${casePath(id)}/engage/${encodeURIComponent(supplier)}/draft/${encodeURIComponent(draft)}`, body, "PATCH"),
  portfolioActivity: (params = {}) => request(queryPath("/api/portfolio/activity", params)),
  portfolioKnowledge: (params = {}) => request(queryPath("/api/portfolio/knowledge", params)),
  search: (q, params = {}, options = {}) => request(queryPath("/api/search", { ...params, q }), options),
  getCase: (id) => request(casePath(id)),
  getKnowledge: (id) => request(`${casePath(id)}/knowledge`),
  getPricing: (id) => request(`${casePath(id)}/pricing`),
  getProductCatalogue: (id) => request(`${casePath(id)}/pricing/catalogue`),
  getPricingSource: (id, evidence) => request(`${casePath(id)}/pricing/sources/${encodeURIComponent(evidence)}`),
  saveProduct: (id, body, product = null) => send(`${casePath(id)}/pricing/products${product?`/${encodeURIComponent(product)}/revisions`:''}`, body),
  savePrice: (id, body) => send(`${casePath(id)}/pricing/observations`, body),
  reusePrices: (id, body) => send(`${casePath(id)}/pricing/reuse`, body),
  analysePrices: (id, body) => send(`${casePath(id)}/pricing/analysis`, body),
  getMarketFeeds: (id) => request(`${casePath(id)}/pricing/feeds`),
  previewMarketFeed: (id, source) => request(`${casePath(id)}/pricing/feeds/${encodeURIComponent(source)}`),
  attachMarketFeed: (id, body) => send(`${casePath(id)}/pricing/feed-records`, body),
  createCase: (body) => send("/api/cases", body),
  createSourcing: body => send('/api/sourcing-tasks',body),
  patchGoal: (id,body) => send(`${casePath(id)}/working-brief`,body,'PATCH'),
  goalStatement: (id,body) => send(`${casePath(id)}/working-brief/statements`,body),
  answerGoal: (id,question,body) => send(`${casePath(id)}/working-brief/questions/${encodeURIComponent(question)}/answer`,body),
  proposeGoalConfirmation: (id,body) => send(`${casePath(id)}/working-brief/decisions`,body),
  confirmGoal: (id,body) => send(`${casePath(id)}/working-brief/confirm`,body),
  getDocumentCoverage: id => request(`${casePath(id)}/working-brief/document-coverage`),
  confirmDocumentCoverage: (id,body) => send(`${casePath(id)}/working-brief/document-coverage`,body),
  saveDocumentCoverage: (id,body) => send(`${casePath(id)}/working-brief/document-coverage`,body,'PUT'),
  finalizeGoalInputs: (id,body) => send(`${casePath(id)}/working-brief/inputs/finalize`,body),
  prepareGoal: (id,body) => send(`${casePath(id)}/working-brief/prepare`,body),
  controlGoal: (id,body) => send(`${casePath(id)}/working-brief/control`,body),
  delegateGoal:(id,body)=>send(`${casePath(id)}/working-brief/delegate`,body),
  adoptGoal:(id,body)=>send(`${casePath(id)}/working-brief/adopt`,body),
  closeDelegation:(id,body)=>send(`${casePath(id)}/working-brief/close-delegation`,body),
  confirmGoalResearchScope: (id,body) => send(`${casePath(id)}/working-brief/research-scope`,body),
  recoverGoalPreparation: (id,body) => send(`${casePath(id)}/working-brief/recover-preparation`,body),
  createDemo: () => send("/api/demo", {}),
  reviseRequirements: (id, body) =>
    send(`${casePath(id)}/requirements`, body, "PUT"),
  reviseAuthority: (id, body) => send(`${casePath(id)}/authority`, body, "PUT"),
  continue: (id) => send(`${casePath(id)}/continue`, {}),
  qualify: (id) => send(`${casePath(id)}/qualify`, {}),
  compare: (id) => send(`${casePath(id)}/compare`, {}),
  recordTenderAssessment: (id, body) => send(`${casePath(id)}/tender-assessments`, body),
  controller: (id) => send(`${casePath(id)}/controller`, {}),
  stop: (id, reason) => send(`${casePath(id)}/stop`, { reason }),
  approveProviderData: (id, body) => send(`${casePath(id)}/provider-data`, body),
  converse: (id, agent, body) => send(`${casePath(id)}/agents/${encodeURIComponent(ownerOf(agent)||agent)}/conversation`, {...body,capability:body.capability||agent}),
  generate: (id, body) => send(`${casePath(id)}/drafts`, body),
  updateDraft: (id, draft, body) =>
    send(`${casePath(id)}/drafts/${draft}`, body, "PATCH"),
  addSupplier: (id, body) => send(`${casePath(id)}/suppliers`, body),
  addEvidence: (id, body) => send(`${casePath(id)}/evidence`, body),
  reconcileBudget: (id, reservation, body) => send(`${casePath(id)}/operating-budget/${encodeURIComponent(reservation)}/reconcile`, body),
  recordReply: (id, body) => send(`${casePath(id)}/events`, body),
  simulatePrototypeReply: (id, draftId) => send(`${casePath(id)}/prototype/simulated-reply`, {draft_id:draftId}),
  sendMessage: (id, body) => send(`${casePath(id)}/messages`, body),
  reviewMessage: (id, message, body) =>
    send(`${casePath(id)}/messages/${encodeURIComponent(message)}/review`, body),
  prepareReplyOffer: (id,message,body) => send(`${casePath(id)}/messages/${encodeURIComponent(message)}/offer-review`,body),
  resolveQuestion: (id, question, answer) =>
    send(`${casePath(id)}/questions/${question}/resolve`, { answer }),
  analyseAgent: (id, agent, body) => send(`${casePath(id)}/agents/${encodeURIComponent(ownerOf(agent)||agent)}/analyses`, {...body,capability:body.capability||agent}),
  prepareResearch: (id, body) => send(`${casePath(id)}/agents/research/prepare`, body),
  searchOnline: (id, body) => send(`${casePath(id)}/agents/research/chat/online`, body),
  refineOnlineSearch: (id, body) => send(`${casePath(id)}/agents/research/chat/refine`, body),
  saveOnlineLead: (id, body) => send(`${casePath(id)}/agents/research/chat/lead`, body),
  specialistMessage: body => send('/api/specialists/chat', body),
  specialistConversation: (id,before=null) => request(queryPath(`/api/specialists/conversations/${encodeURIComponent(id)}`,{before})),
  specialistConversations: (before=null) => request(queryPath('/api/specialists/conversations',{capability:'research',before})),
  replyToResearchChat: (id, body) => send(`${casePath(id)}/agents/research/chat/reply`, body),
  approveResearchChat: (id, body) => send(`${casePath(id)}/agents/research/chat/start`, body),
  authorizeResearchCollection: (id, body) => send(`${casePath(id)}/agents/research/collection-jobs`, body),
  startResearch: (id, body) => send(`${casePath(id)}/agents/research/start`, body),
  controlResearch: (id, body) => send(`${casePath(id)}/agents/research/control`, body),
  saveResearchCandidate: (id, body) => send(`${casePath(id)}/agents/research/candidates`, body),
  answerResearchQuestion: (id, questionId, evidenceId) => send(`${casePath(id)}/agents/research/questions/${encodeURIComponent(questionId)}/answer`, {evidence_id:evidenceId}),
  researchSearch: (id, query) => send(`${casePath(id)}/agents/research/search`, { query }),
  readAnalysis: (id, analysis) => request(`${casePath(id)}/agent-analyses/${encodeURIComponent(analysis)}`),
  readConditions: (id, first, second) => request(queryPath(casePath(id)+'/quote-condition-reviews',{first,second})),
  saveConditions: (id, body) => send(casePath(id)+'/quote-condition-reviews',body),
  readPdfPair: (id, first, second, pack_version) => request(queryPath(`${casePath(id)}/agent-analyses/${encodeURIComponent(first)}`, {paired_with:second,pack_version})),
  recordOffer: (id, analysis, body) => send(`${casePath(id)}/agent-analyses/${encodeURIComponent(analysis)}/record`, body),
  uploadDocument: (id, file, options = {}) => {
    const body = new FormData();
    body.append("file", file);
    return request(queryPath(`${casePath(id)}/documents`, options.agent?{...options,agent:ownerOf(options.agent)||options.agent,capability:options.capability||options.agent}:options), { method: "POST", body });
  },
  document: (id, document) => request(`${casePath(id)}/documents/${document}`),
};
