const jsonHeaders = { "Content-Type": "application/json" };

async function request(path, options = {}) {
  const response = await fetch(path, options);
  const payload = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = typeof payload?.detail === "string" ? payload.detail : JSON.stringify(payload?.detail || payload || {});
    throw new Error(detail || `Request failed with status ${response.status}`);
  }
  return payload;
}

export const api = {
  health: () => request("/api/health"),
  listCases: () => request("/api/cases"),
  getCase: caseId => request(`/api/cases/${caseId}`),
  getKnowledge: caseId => request(`/api/cases/${caseId}/knowledge`),
  createCase: payload => request("/api/cases", { method: "POST", headers: jsonHeaders, body: JSON.stringify(payload) }),
  createDemo: () => request("/api/demo", { method: "POST" }),
  reviseRequirements: (caseId, payload) => request(`/api/cases/${caseId}/requirements`, { method: "PUT", headers: jsonHeaders, body: JSON.stringify(payload) }),
  compare: caseId => request(`/api/cases/${caseId}/compare`, { method: "POST" }),
  controller: caseId => request(`/api/cases/${caseId}/controller`, { method: "POST" }),
  stop: (caseId, reason) => request(`/api/cases/${caseId}/stop`, { method: "POST", headers: jsonHeaders, body: JSON.stringify({ reason }) }),
};
