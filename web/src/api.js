const jsonHeaders = { "Content-Type": "application/json" };
async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(path, options);
  } catch {
    throw new Error(
      "The Saqr server could not be reached. Your saved case is retained.",
    );
  }
  const payload = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = Array.isArray(payload?.detail)
      ? payload.detail
          .map((item) => `${item.loc?.slice(1).join(" · ")}: ${item.msg}`)
          .join("; ")
      : typeof payload?.detail === "string"
        ? payload.detail
        : `Request failed (${response.status}).`;
    throw new Error(detail);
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
  health: () => request("/api/health"),
  authorityTemplate: () => request("/api/authority-template"),
  systemRecord: (caseId = null) => request(`/api/system-record${caseId ? `?case_id=${encodeURIComponent(caseId)}` : ""}`),
  researchEvidence: () => request("/api/research-evidence"),
  interpretIntake: (body) => send("/api/intake/interpret", body),
  listCases: () => request("/api/cases"),
  portfolio: (params = {}) => request(queryPath("/api/portfolio", params)),
  portfolioSuppliers: (params = {}) => request(queryPath("/api/portfolio/suppliers", params)),
  portfolioQuotations: (params = {}) => request(queryPath("/api/portfolio/quotations", params)),
  portfolioActivity: (params = {}) => request(queryPath("/api/portfolio/activity", params)),
  portfolioKnowledge: (params = {}) => request(queryPath("/api/portfolio/knowledge", params)),
  search: (q, params = {}) => request(queryPath("/api/search", { ...params, q })),
  getCase: (id) => request(casePath(id)),
  getKnowledge: (id) => request(`${casePath(id)}/knowledge`),
  createCase: (body) => send("/api/cases", body),
  createDemo: () => send("/api/demo", {}),
  reviseRequirements: (id, body) =>
    send(`${casePath(id)}/requirements`, body, "PUT"),
  reviseAuthority: (id, body) => send(`${casePath(id)}/authority`, body, "PUT"),
  continue: (id) => send(`${casePath(id)}/continue`, {}),
  compare: (id) => send(`${casePath(id)}/compare`, {}),
  controller: (id) => send(`${casePath(id)}/controller`, {}),
  stop: (id, reason) => send(`${casePath(id)}/stop`, { reason }),
  generate: (id, body) => send(`${casePath(id)}/drafts`, body),
  updateDraft: (id, draft, body) =>
    send(`${casePath(id)}/drafts/${draft}`, body, "PATCH"),
  addSupplier: (id, body) => send(`${casePath(id)}/suppliers`, body),
  addEvidence: (id, body) => send(`${casePath(id)}/evidence`, body),
  addQuotation: (id, body) => send(`${casePath(id)}/quotations`, body),
  recordReply: (id, body) => send(`${casePath(id)}/events`, body),
  sendMessage: (id, body) => send(`${casePath(id)}/messages`, body),
  reviewMessage: (id, message, body) =>
    send(`${casePath(id)}/messages/${encodeURIComponent(message)}/review`, body),
  resolveQuestion: (id, question, answer) =>
    send(`${casePath(id)}/questions/${question}/resolve`, { answer }),
  uploadDocument: (id, file) => {
    const body = new FormData();
    body.append("file", file);
    return request(`${casePath(id)}/documents`, { method: "POST", body });
  },
  document: (id, document) => request(`${casePath(id)}/documents/${document}`),
};
