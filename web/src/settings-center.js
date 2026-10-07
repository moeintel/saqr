const e = (value) => String(value ?? "")
  .replaceAll("&", "&amp;")
  .replaceAll("<", "&lt;")
  .replaceAll(">", "&gt;")
  .replaceAll('"', "&quot;");

const label = (value) => String(value || "").replaceAll("_", " ").replace(/\b\w/g, (letter) => letter.toUpperCase());
const has = (permissions, permission) => permissions?.includes(permission);
const pressed = (current, value) => String(current === value);
const choice = (key, value, current, text, detail = "") => `<button type="button" class="setting-choice-button" data-setting-key="${key}" data-setting-value="${value}" aria-pressed="${pressed(current, value)}"><strong>${e(text)}</strong>${detail ? `<small>${e(detail)}</small>` : ""}</button>`;
const status = (active, yes = "Ready", no = "Not configured") => `<span class="configuration-state ${active ? "ready" : "blocked"}">${e(active ? yes : no)}</span>`;

function workspaceTabs(active, availability) {
  return `<nav class="settings-tabs" aria-label="Settings workspaces" role="tablist">
    <button type="button" role="tab" data-settings-tab="personal" aria-selected="${active === "personal"}"><span>01</span>My workspace<small>Personal</small></button>
    <button type="button" role="tab" data-settings-tab="administration" aria-selected="${active === "administration"}" ${availability.administration ? "" : "aria-disabled=\"true\""}><span>02</span>Administration<small>${availability.administration ? "Server enforced" : "No permission"}</small></button>
    <button type="button" role="tab" data-settings-tab="academic" aria-selected="${active === "academic"}" ${availability.academic ? "" : "aria-disabled=\"true\""}><span>03</span>Academic<small>${availability.academic ? "Controlled research" : "No permission"}</small></button>
  </nav>`;
}

function personalPanel(personal, systemReducedMotion, warning) {
  const values = personal?.values || {};
  return `<div class="settings-workspace-grid">
    <aside class="settings-index" aria-label="My workspace sections"><a href="#settings-appearance">Appearance</a><a href="#settings-reading">Reading &amp; motion</a><a href="#settings-start">Start destination</a><a href="#settings-privacy">Data &amp; privacy</a><a href="#settings-reset">Reset</a></aside>
    <div class="settings-flow">
      ${warning ? `<div class="settings-warning" role="status">${e(warning)}</div>` : ""}
      <section id="settings-appearance" class="settings-block"><header><span>01</span><div><h2>Appearance</h2><p>Choose the editorial grammar and canvas that help you read commercial state quickly.</p></div></header><div class="settings-preview" data-preview-style="${e(values.visual_style)}" data-preview-appearance="${e(values.appearance)}" aria-label="Current visual profile preview"><span>SAQR COMMAND</span><strong>Recorded sourcing field</strong><small>${e(label(values.visual_style))} · ${e(label(values.appearance))}</small></div><div class="settings-control"><div><strong>Visual profile</strong><small>Structure and emphasis only. Sourcing records do not change.</small></div><div class="settings-choice-row">${choice("visual_style", "precision", values.visual_style, "Precision")}${choice("visual_style", "editorial", values.visual_style, "Editorial")}${choice("visual_style", "command", values.visual_style, "Command")}</div></div><div class="settings-control"><div><strong>Canvas</strong><small>The regional command map remains deep navy in every profile.</small></div><div class="settings-choice-row">${choice("appearance", "light", values.appearance, "Light")}${choice("appearance", "dark", values.appearance, "Dark")}</div></div></section>
      <section id="settings-reading" class="settings-block"><header><span>02</span><div><h2>Reading &amp; motion</h2><p>These choices follow your authenticated Saqr profile.</p></div></header><div class="settings-control"><div><strong>Reading scale</strong><small>Increase operating text without changing the fixed desktop composition.</small></div><div class="settings-choice-row">${choice("text_scale", "standard", values.text_scale, "Standard")}${choice("text_scale", "large", values.text_scale, "Large")}${choice("text_scale", "larger", values.text_scale, "Larger")}</div></div><div class="settings-control"><div><strong>Motion</strong><small>${systemReducedMotion ? "Your operating system requests reduced motion." : "Your operating system permits recorded motion."}</small></div><div class="settings-choice-row">${choice("reduced_motion", "false", String(values.reduced_motion), "Recorded")}${choice("reduced_motion", "true", String(values.reduced_motion), "Reduced")}</div></div><div class="settings-control"><div><strong>Commercial companion</strong><small>Mira and Rami share the same model boundary and authority controls.</small></div><div class="settings-choice-row">${choice("assistant", "mira", values.assistant, "Mira")}${choice("assistant", "rami", values.assistant, "Rami")}</div></div></section>
      <section id="settings-start" class="settings-block"><header><span>03</span><div><h2>Start destination</h2><p>Choose what Saqr opens after your identity is verified.</p></div></header><div class="settings-control"><div><strong>Open Saqr at</strong><small>Direct links always override this preference.</small></div><div class="settings-choice-row">${choice("start_destination", "command", values.start_destination, "Command", "Regional sourcing field")}${choice("start_destination", "last_workspace", values.start_destination, "Last workspace", label(values.last_workspace))}</div></div></section>
      <section id="settings-privacy" class="settings-block"><header><span>04</span><div><h2>Data &amp; privacy</h2><p>Your preferences are separate from cases, evidence, quotations and academic records.</p></div></header><dl class="settings-facts"><div><dt>Profile owner</dt><dd>Authenticated person</dd></div><div><dt>Validated language</dt><dd>English · read only</dd></div><div><dt>Legacy import</dt><dd>${personal?.legacy_imported ? "Completed once" : "Waiting for browser preferences"}</dd></div><div><dt>Last saved</dt><dd>${e(personal?.updated_at || "Defaults in use")}</dd></div></dl></section>
      <section id="settings-reset" class="settings-block danger-zone"><header><span>05</span><div><h2>Reset preferences</h2><p>Restore personal display defaults. Cases, evidence, authority and research records are never removed.</p></div></header><button class="button" type="button" data-action="reset-preferences">Reset my workspace preferences</button></section>
    </div>
  </div>`;
}

function peoplePanel(admin) {
  const canManage = has(admin.permissions, "membership:manage");
  const roles = ["buyer", "operator", "data_owner", "release_owner", "researcher", "reviewer", "workspace_admin"];
  return `<section id="admin-people" class="settings-block"><header><span>01</span><div><h2>People &amp; access</h2><p>Roles grant responsibilities. Separate case grants decide which sourcing records those responsibilities may reach.</p></div></header><div class="people-list">${admin.people.map((person) => `<article class="person-row"><div class="person-identity"><strong>${e(person.display_name)}</strong><small>${e(person.email || person.subject)} · ${e(person.status)}</small></div><div class="role-cloud" aria-label="Roles for ${e(person.display_name)}">${roles.map((role) => `<button type="button" data-role-principal="${e(person.id)}" data-role="${role}" aria-pressed="${person.roles.includes(role)}" ${canManage ? "" : "disabled"}>${e(label(role))}</button>`).join("")}</div><div class="case-grants"><small>Visible case grants</small>${person.case_access.length ? person.case_access.map((grant) => `<span>${e(grant.case_title)} · ${e(grant.access_level)}</span>`).join("") : "<span>None in your visible case scope</span>"}${canManage && admin.cases.length ? `<form data-membership-case-form data-principal="${e(person.id)}"><select name="case_id" aria-label="Case"><option value="">Choose visible case</option>${admin.cases.map((item) => `<option value="${e(item.id)}">${e(item.title)}</option>`).join("")}</select><select name="access_level" aria-label="Access level"><option value="view">View</option><option value="operate">Operate</option><option value="owner">Owner</option><option value="">Remove grant</option></select><button type="submit">Apply</button></form>` : ""}</div></article>`).join("")}</div><p class="settings-note">Workspace Administrator alone receives no case visibility, recovery permission or commercial authority. Case grants can be managed here only for cases the administrator is separately allowed to view.</p></section>`;
}

function activeConfiguration(admin) {
  return admin.configurations.find((item) => item.status === "active") || admin.configurations[0];
}

function configPanel(admin) {
  const active = activeConfiguration(admin);
  const config = active?.config || {};
  const scope = config.operating_scope || {};
  const retention = config.retention || {};
  const canDraft = has(admin.permissions, "config:draft");
  return `<section id="admin-scope" class="settings-block"><header><span>02</span><div><h2>Operating scope &amp; configuration</h2><p>Changes create a new version. They do not alter the locked Master Proposal.</p></div>${active ? `<span class="version-badge">Active · v${active.version}</span>` : ""}</header><form class="configuration-form" data-configuration-form><label>Category<input name="category" value="${e(scope.category)}" ${canDraft ? "" : "readonly"}></label><label>Jurisdiction<input name="jurisdiction" value="${e(scope.jurisdiction)}" ${canDraft ? "" : "readonly"}></label><label>Language<input value="English (en)" readonly></label><label>Session minutes<input name="session_minutes" type="number" min="15" max="1440" value="${e(config.session_minutes || admin.identity.session_minutes)}" ${canDraft ? "" : "readonly"}></label><label>Case retention · days<input name="case_days" type="number" min="30" max="3650" value="${e(retention.case_days)}" ${canDraft ? "" : "readonly"}></label><label>Access audit · days<input name="access_audit_days" type="number" min="90" max="3650" value="${e(retention.access_audit_days)}" ${canDraft ? "" : "readonly"}></label><label>Research records · days<input name="research_days" type="number" min="90" max="3650" value="${e(retention.research_days)}" ${canDraft ? "" : "readonly"}></label><label class="wide">Reason for the new version<textarea name="reason" ${canDraft ? "required" : "readonly"} placeholder="Explain the controlled operating change"></textarea></label>${canDraft ? '<button class="button button-primary" type="submit">Create configuration draft</button>' : ""}</form></section>`;
}

function integrationsPanel(admin) {
  const entries = [["Model Service", admin.integrations.model], ["Discovery", admin.integrations.search], ["Mailbox", admin.integrations.mailbox]];
  return `<section id="admin-integrations" class="settings-block"><header><span>03</span><div><h2>Integrations</h2><p>Status and secret presence only. Secret values never enter or return from this screen.</p></div></header><div class="integration-grid">${entries.map(([name, item]) => `<article><span>${e(name)}</span><strong>${e(item.provider || (item.configured ? "Configured" : "Unconfigured"))}</strong>${status(item.active, "Active", "Inactive")}<small>Credential ${item.credential_configured ? "reference present" : "not present"}</small></article>`).join("")}</div></section>`;
}

function operationsPanel(admin) {
  const canRecover = has(admin.permissions, "recovery:run");
  const record = admin.system_record;
  const recordMarkup = record?.case
    ? `<div class="system-record-summary"><strong>${e(record.case.title)}</strong><span>${e(record.case.status)} · ${e(record.case.phase)} · requirement v${e(record.case.requirement_version)} · authority v${e(record.case.authority_version)}</span><small>${record.actions?.length || 0} actions · ${record.interventions?.length || 0} ACC interventions · ${record.model_calls?.length || 0} model calls</small></div>`
    : record?.cases?.length
      ? `<div class="system-record-list">${record.cases.map((item) => `<span><strong>${e(item.title)}</strong><small>${e(item.status)} · ${e(item.run_status)}</small></span>`).join("")}</div>`
      : '<p class="settings-note">No visible operating record is available to this account.</p>';
  return `<section id="admin-operations" class="settings-block"><header><span>04</span><div><h2>Operations &amp; recovery</h2><p>Recovery resumes durable permitted work. It does not create commercial authority or release external actions.</p></div></header><dl class="settings-facts"><div><dt>Active sessions</dt><dd>${e(admin.operations.active_sessions)}</dd></div><div><dt>Mailbox</dt><dd>${e(admin.operations.mailbox)}</dd></div><div><dt>External actions</dt><dd>${e(admin.operations.external_actions)}</dd></div><div><dt>Recovery</dt><dd>${e(label(admin.operations.recovery_permission))}</dd></div></dl>${recordMarkup}${canRecover ? '<button class="button" type="button" data-action="run-recovery">Run protected recovery</button>' : '<p class="settings-note">Operator permission is required to run recovery.</p>'}</section>`;
}

function releasePanel(admin) {
  const canValidate = has(admin.permissions, "config:validate");
  const canActivate = has(admin.permissions, "release:activate");
  return `<section id="admin-release" class="settings-block"><header><span>05</span><div><h2>Release &amp; audit</h2><p>A configuration moves through draft, deterministic validation and release-owner activation.</p></div></header><div class="release-gates">${admin.release_gates.map((gate) => `<article><span>${e(gate.phase)}</span><strong>${e(gate.label)}</strong>${status(false, "Ready", "External input required")}</article>`).join("")}</div><div class="version-list">${admin.configurations.map((item) => `<article><div><span>Version ${item.version}</span><strong>${e(item.reason)}</strong><small>${e(item.created_at)} · ${e(item.status)}</small></div><div>${item.validation?.errors?.length ? `<small class="validation-error">${e(item.validation.errors.join(" "))}</small>` : ""}${item.validation?.warnings?.length ? `<small>${e(item.validation.warnings.join(" "))}</small>` : ""}${item.status === "draft" && canValidate ? `<button type="button" data-config-validate="${e(item.id)}">Validate</button>` : ""}${item.status === "validated" && canActivate ? `<button type="button" data-config-activate="${e(item.id)}">Activate</button>` : ""}</div></article>`).join("")}</div><details class="audit-log"><summary>Recent access decisions · ${admin.access_audit.length}</summary>${admin.access_audit.length ? `<table><thead><tr><th>Time</th><th>Decision</th><th>Action</th><th>Reason</th></tr></thead><tbody>${admin.access_audit.map((item) => `<tr><td>${e(item.created_at)}</td><td>${e(item.decision)}</td><td>${e(item.action)}</td><td>${e(item.reason)}</td></tr>`).join("")}</tbody></table>` : "<p>No access decision recorded.</p>"}</details></section>`;
}

function administrationPanel(admin, error) {
  if (error) return `<div class="settings-denied"><span>ADMINISTRATION</span><h2>Server permission required.</h2><p>${e(error)}</p></div>`;
  if (!admin) return '<div class="desk-loading" role="status">Loading controlled administration…</div>';
  return `<div class="settings-workspace-grid"><aside class="settings-index" aria-label="Administration sections"><a href="#admin-people">People &amp; access</a><a href="#admin-scope">Operating scope</a><a href="#admin-integrations">Integrations</a><a href="#admin-operations">Operations &amp; recovery</a><a href="#admin-release">Release &amp; audit</a></aside><div class="settings-flow">${peoplePanel(admin)}${configPanel(admin)}${integrationsPanel(admin)}${operationsPanel(admin)}${releasePanel(admin)}</div></div>`;
}

function academicPanel(academic, error) {
  if (error) return `<div class="settings-denied"><span>ACADEMIC</span><h2>Research permission required.</h2><p>${e(error)}</p></div>`;
  if (!academic) return '<div class="desk-loading" role="status">Loading research evidence…</div>';
  return `<div class="settings-workspace-grid"><aside class="settings-index" aria-label="Academic sections"><a href="#academic-overview">Research overview</a><a href="#academic-datasets">Datasets &amp; permission</a><a href="#academic-runs">Run configuration</a><a href="#academic-results">Results &amp; limits</a></aside><div class="settings-flow"><section id="academic-overview" class="settings-block"><header><span>01</span><div><h2>Research overview</h2><p>Fall contributions and the later capstone remain separate.</p></div></header><div class="academic-tracks">${academic.tracks.map((track) => `<article><span>${e(track.title)}</span><strong>${e(track.contribution)}</strong>${status(track.status !== "future_phase", label(track.status), "Future phase")}<p>${e(track.finding)}</p><small>${e(track.limit)}</small></article>`).join("")}</div></section><section id="academic-datasets" class="settings-block"><header><span>02</span><div><h2>Datasets, permission &amp; reviewers</h2><p>P3 will add registered snapshots and reviewer assignments. The current allowlisted evidence remains read only.</p></div></header><p class="settings-note">No dataset permission, reviewer assignment or training consent is inferred from a file being present.</p></section><section id="academic-runs" class="settings-block"><header><span>03</span><div><h2>Run configuration</h2><p>Applied NLP, Production and ACC run controls arrive in P3. Capstone training remains disabled.</p></div></header><dl class="settings-facts"><div><dt>Applied NLP</dt><dd>Development result recorded</dd></div><div><dt>AI in Production</dt><dd>Local replay recorded</dd></div><div><dt>ACC</dt><dd>Protocol prepared · unrun</dd></div><div><dt>K2 SFT/DPO</dt><dd>Later capstone · disabled</dd></div></dl></section><section id="academic-results" class="settings-block"><header><span>04</span><div><h2>Results &amp; limits</h2><p>${e(academic.sharing)}</p></div></header>${Object.entries(academic.artifacts || {}).map(([key, item]) => `<a class="artifact-link" href="${e(item.url)}" target="_blank" rel="noopener"><span>${e(label(key))}</span><small>${e(item.filename)} · SHA-256 ${e(item.sha256.slice(0, 12))}…</small></a>`).join("")}</section></div></div>`;
}

export function renderSettingsCenter({
  active = "personal",
  personal,
  administration,
  administrationError,
  academic,
  academicError,
  roles = [],
  systemReducedMotion = false,
  warning = null,
}) {
  const availability = {
    administration: roles.some((role) => ["operator", "data_owner", "release_owner", "workspace_admin"].includes(role)),
    academic: roles.some((role) => ["researcher", "reviewer", "data_owner"].includes(role)),
  };
  const tab = ["personal", "administration", "academic"].includes(active) ? active : "personal";
  const content = tab === "personal"
    ? personalPanel(personal, systemReducedMotion, warning)
    : tab === "administration"
      ? administrationPanel(administration, administrationError)
      : academicPanel(academic, academicError);
  return `<div class="settings-center"><header class="settings-hero"><div><span class="eyebrow">SAQR SETTINGS CENTER</span><h1>Configure the workspace without weakening its controls.</h1><p>Personal choices apply to you. Administration is server enforced. Academic controls preserve the locked study boundary.</p></div><aside><span>Current workspace</span><strong>${e(tab === "personal" ? "My workspace" : label(tab))}</strong><small>Desktop configuration</small></aside></header>${workspaceTabs(tab, availability)}<section class="settings-panel" role="tabpanel">${content}</section></div>`;
}
