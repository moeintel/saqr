const escape = (value) => String(value ?? "")
  .replaceAll("&", "&amp;")
  .replaceAll("<", "&lt;")
  .replaceAll(">", "&gt;")
  .replaceAll('"', "&quot;")
  .replaceAll("'", "&#039;");

// One decoder for existing controls. Money never enters JavaScript Number.
export function decodeValue(raw, {value_type=null, unit=null, tolerance=null}={}) {
  const source=String(raw??''), text=source.trim();
  if(value_type==='money') {
    if(source.length>100||!/^[-+]?[0-9]+(?:\.[0-9]+)?$/.test(source))throw new Error('Money needs an exact plain decimal, without grouping, symbols or exponent.');
    const declaration=String(unit||'').trim();
    const match=declaration.match(/^([A-Za-z]{3})?(?:\s*\/\s*(\S(?:.*\S)?))?$/);
    if(declaration&&!match)throw new Error('State currency and basis as CODE or CODE / unit, for example AED / hour.');
    if(tolerance!==null&&tolerance!==''&&(!/^[+-]?[0-9]+(?:\.[0-9]+)?$/.test(String(tolerance))||String(tolerance).length>100||String(tolerance).startsWith('-')&&/[1-9]/.test(String(tolerance))))throw new Error('Money tolerance needs an exact nonnegative decimal.');
    return {value:source,value_type:'money',currency:match?.[1]?match[1].toUpperCase():null,unit:match?.[2]||null,...(tolerance!==null?{tolerance:tolerance===''?null:String(tolerance)}:{})};
  }
  if(value_type==='text')return {value:source};
  if(text==='true'||text==='false'){
    if(value_type==='number')throw new Error('Enter a finite number.');
    return {value:text==='true'};
  }
  if(value_type==='boolean')throw new Error('Enter true or false.');
  if(text!==''&&Number.isFinite(Number(text))) {
    const number=Number(text);
    // Reject observable literal loss on ambiguous, untyped numeric entry.
    const signature=value=>{const m=String(value).match(/^([+-]?)([0-9]*)(?:\.([0-9]*))?(?:e([+-]?[0-9]+))?$/i);if(!m)return null;let digits=(m[2]+(m[3]||'')).replace(/^0+/,''),exp=Number(m[4]||0)-(m[3]||'').length;while(digits.endsWith('0')){digits=digits.slice(0,-1);exp++;}return digits?`${m[1]==='-'?'-':''}${digits}:${exp}`:'0';};
    if(signature(text)!==signature(number)||Number.isInteger(number)&&!Number.isSafeInteger(number))throw new Error('This number loses precision. For a monetary amount choose Money and state its currency.');
    return {value:number};
  }
  if(value_type==='number')throw new Error('Enter a finite number.');
  return {value:source};
}


export function buildCasePayload(interpretation, edits) {
  const requirements = edits.requirements.map((item) => ({ ...item }));
  const unresolvedQuestions = [];
  interpretation.unresolved_questions.forEach((question, index) => {
    const answer = String(edits.answers[index] ?? "").trim();
    if (!answer) {
      unresolvedQuestions.push(question.question);
      return;
    }
    requirements.push({
      key: question.key,
      label: question.label,
      ...decodeValue(answer,{value_type:question.value_type,unit:question.value_type==='money'?(question.currency||'')+(question.unit?' / '+question.unit:''):question.unit}),
      mandatory: question.mandatory,
      operator: question.operator,
      unit: question.unit || null,
    });
  });
  return {
    title: edits.title.trim(),
    description: interpretation.description,
    category: edits.category.trim(),
    jurisdiction: edits.jurisdiction.trim(),
    language: interpretation.language || "en",
    requirements,
    unresolved_questions: unresolvedQuestions,
    mandate: { ...edits.mandate, allowed_actions: [...edits.mandate.allowed_actions], allowed_recipients: [...edits.mandate.allowed_recipients] },
    completion: { ...edits.completion },
  };
}

const actionLabels = {
  draft_rfq: "Draft quotation requests",
  sandbox_send: "Send quotation requests to the sandbox",
  clarify_terms: "Clarify supplier terms",
  follow_up: "Follow up with suppliers",
  request_revision: "Ask for a revised offer",
  compare_offers: "Compare current offers",
};

function authorityMarkup(template) {
  const mandate = template.mandate;
  const completion = template.completion;
  return `<fieldset class="authority-actions"><legend>Routine actions Saqr may take</legend>${mandate.allowed_actions.map((name) => `<label class="checkbox-label"><input name="allowed_action" type="checkbox" value="${escape(name)}" checked> ${escape(actionLabels[name] || name)}</label>`).join("")}</fieldset>
    <div class="authority-grid">
      <label>Supplier recipient rule<select name="recipient_mode"><option value="case">Any supplier added to this case · sandbox only</option><option value="named">Only the exact supplier names below</option></select></label>
      <label>Named supplier recipients · one per line<textarea name="allowed_recipients" rows="2" disabled placeholder="Enter exact supplier names"></textarea></label>
      <label>Follow-ups per supplier<input name="max_follow_ups" type="number" min="0" max="5" required value="${mandate.max_follow_ups}"></label>
      <label>Revised-offer rounds per supplier<input name="max_negotiation_rounds" type="number" min="0" max="5" required value="${mandate.max_negotiation_rounds}"></label>
      <label>Minimum qualified suppliers<input name="minimum_qualified_suppliers" type="number" min="1" max="20" required value="${completion.minimum_qualified_suppliers}"></label>
      <label>Minimum comparable quotations<input name="minimum_comparable_quotes" type="number" min="1" max="20" required value="${completion.minimum_comparable_quotes}"></label>
    </div>
    <p class="small-note">Every mandatory condition still needs support. No purchase, award, payment or contract authority is delegated. Operating spend control is not active in this local build.</p>`;
}

function requirementMarkup(item, index) {
  return `<div class="intake-requirement" data-requirement="${index}" data-value-type="${escape(item.value_type||'')}">
    <span class="intake-check">✓</span>
    <label>Requirement<input data-field="label" value="${escape(item.label)}" required maxlength="160"></label>
    <label>Recorded value<input data-field="value" value="${escape(item.value)}" required></label>
    <label>Rule<select data-field="operator"><option value="equals">Equals</option><option value="lte">At most</option><option value="gte">At least</option><option value="contains">Contains</option><option value="true">Required</option></select></label>
    <label class="intake-unit">Unit<input data-field="unit" value="${escape(item.value_type==='money'?(item.currency||'')+(item.unit?' / '+item.unit:''):item.unit || "")}" placeholder="None"></label>
    <label class="intake-mandatory"><input data-field="mandatory" type="checkbox" ${item.mandatory ? "checked" : ""}> Mandatory condition</label>
    <input data-field="key" type="hidden" value="${escape(item.key)}">
  </div>`;
}

function questionMarkup(question, index) {
  const rule = question.operator === "lte" ? "at most" : question.operator === "gte" ? "at least" : question.operator === "true" ? "required" : question.operator;
  return `<label class="intake-question"><span>${escape(question.question)}</span><input data-question-answer="${index}" placeholder="Answer now or leave unresolved"><small>${escape(question.label)} · ${escape(rule)}${question.unit ? ` · ${escape(question.unit)}` : ""}</small></label>`;
}

export function bindRequestForm({ dialog, form, onInterpret, onAuthorityTemplate, onCreate }) {
  const error = form.querySelector("#request-error");
  const interpretButton = form.querySelector("#interpret-request");
  const entry = form.querySelector('[data-intake-stage="request"]');
  const review = form.querySelector('[data-intake-stage="review"]');
  const authority = form.querySelector('[data-intake-stage="authority"]');
  let interpretation = null;
  let authorityTemplate = null;

  function setStage(stage) {
    entry.hidden = stage !== "request";
    review.hidden = stage !== "review";
    authority.hidden = stage !== "authority";
    form.querySelectorAll("[data-intake-progress]").forEach((item) => {
      item.classList.toggle("current", item.dataset.intakeProgress === (stage === "authority" ? "confirm" : stage));
    });
    dialog.scrollTop = 0;
    requestAnimationFrame(() => { dialog.scrollTop = 0; });
  }

  function reset() {
    interpretation = null;
    authorityTemplate = null;
    form.reset();
    error.hidden = true;
    form.querySelector("#intake-requirements").replaceChildren();
    form.querySelector("#intake-questions").replaceChildren();
    form.querySelector("#intake-authority-fields").replaceChildren();
    setStage("request");
    dialog.scrollTop = 0;
  }

  function showError(cause) {
    error.textContent = cause.message;
    error.hidden = false;
  }

  function renderInterpretation(result, template) {
    interpretation = result;
    authorityTemplate = template;
    form.elements.title.value = result.title;
    form.elements.category.value = result.category;
    let menu=form.querySelector('#intake-category-menu');
    if(!menu){menu=document.createElement('datalist');menu.id='intake-category-menu';form.append(menu);form.elements.category.setAttribute('list',menu.id);}
    menu.innerHTML=(template.categories||[]).filter(c=>!c.archived_at).map(c=>`<option value="${escape(c.name)}"></option>`).join('');
    form.elements.jurisdiction.value = result.jurisdiction;
    form.querySelector("#intake-source-text").textContent = result.description;
    form.querySelector("#intake-model-label").textContent = result.attribution?.label || "Model attribution unavailable";
    form.querySelector("#intake-notice").textContent = result.notice;
    const requirements = form.querySelector("#intake-requirements");
    requirements.innerHTML = result.requirements.length
      ? result.requirements.map(requirementMarkup).join("")
      : '<p class="small-note">No requirement was safely extracted. Resolve the questions below before supplier work.</p>';
    result.requirements.forEach((item, index) => {
      requirements.querySelector(`[data-requirement="${index}"] [data-field="operator"]`).value = item.operator;
    });
    const questions = form.querySelector("#intake-questions");
    questions.innerHTML = result.unresolved_questions.length
      ? result.unresolved_questions.map(questionMarkup).join("")
      : '<p class="small-note">No decision-changing question was detected. Review the known requirements carefully.</p>';
    form.querySelector("#intake-question-heading").textContent = result.unresolved_questions.length
      ? `${result.unresolved_questions.length} ${result.unresolved_questions.length === 1 ? "detail needs" : "details need"} your judgment`
      : "No unresolved detail detected";
    form.querySelector("#intake-authority-fields").innerHTML = authorityMarkup(template);
    const scope = template.operating_scope;
    form.querySelector("#intake-scope").textContent = `Current local scope: ${scope.category}; ${scope.jurisdiction}; ${scope.language.toUpperCase()}; ${scope.mailbox}. External actions disabled.`;
    updateScopeWarning();
    setStage("review");
    form.elements.title.focus({ preventScroll: true });
  }

  function updateScopeWarning() {
    if (!authorityTemplate) return;
    const outside = form.elements.jurisdiction.value.trim().toLowerCase() !== authorityTemplate.operating_scope.jurisdiction.toLowerCase();
    form.querySelector("#intake-scope").textContent = outside
      ? `Outside the validated local scope: this build is configured for ${authorityTemplate.operating_scope.jurisdiction}, ${authorityTemplate.operating_scope.language.toUpperCase()}, one category and a filesystem sandbox. This entry does not establish regional coverage.`
      : `Current local scope: ${authorityTemplate.operating_scope.category}; ${authorityTemplate.operating_scope.jurisdiction}; ${authorityTemplate.operating_scope.language.toUpperCase()}; ${authorityTemplate.operating_scope.mailbox}. External actions disabled.`;
  }

  function collectAuthority() {
    const mode = form.elements.recipient_mode.value;
    const recipients = mode === "named"
      ? [...new Set(form.elements.allowed_recipients.value.split("\n").map((value) => value.trim()).filter(Boolean))]
      : [];
    if (mode === "named" && recipients.length === 0) throw new Error("Enter at least one exact supplier name for the restricted recipient rule.");
    return {
      mandate: {
        allowed_actions: [...form.querySelectorAll('[name="allowed_action"]:checked')].map((item) => item.value),
        allowed_recipients: recipients,
        max_follow_ups: Number(form.elements.max_follow_ups.value),
        max_negotiation_rounds: Number(form.elements.max_negotiation_rounds.value),
        operating_budget: authorityTemplate.mandate.operating_budget,
        purchase_authority: false,
      },
      completion: {
        minimum_qualified_suppliers: Number(form.elements.minimum_qualified_suppliers.value),
        minimum_comparable_quotes: Number(form.elements.minimum_comparable_quotes.value),
        require_all_mandatory_supported: true,
      },
    };
  }

  function collectRequirements() {
    return [...form.querySelectorAll("[data-requirement]")].map((row) => {
      const field = (name) => row.querySelector(`[data-field="${name}"]`);
      return {
        ...interpretation.requirements[Number(row.dataset.requirement)],
        key: field("key").value,
        label: field("label").value.trim(),
        ...decodeValue(row.dataset.valueType==='money'?field("value").value:field("value").value.trim(),{value_type:row.dataset.valueType,unit:field("unit").value}),
        mandatory: field("mandatory").checked,
        operator: field("operator").value,
        ...(row.dataset.valueType==='money'?{}:{unit:field("unit").value.trim() || null}),
      };
    });
  }

  interpretButton.addEventListener("click", async () => {
    const description = form.elements.description;
    if (!description.reportValidity()) return;
    error.hidden = true;
    interpretButton.disabled = true;
    interpretButton.textContent = "Structuring the brief…";
    try {
      const [proposal, template] = await Promise.all([
        onInterpret({ description: description.value, language: "en" }),
        onAuthorityTemplate(),
      ]);
      renderInterpretation(proposal, template);
    } catch (cause) {
      showError(cause);
    } finally {
      interpretButton.disabled = false;
      interpretButton.textContent = "Structure my request →";
    }
  });

  form.elements.jurisdiction.addEventListener("input", updateScopeWarning);
  form.querySelector("#intake-authority-fields").addEventListener("change", (event) => {
    if (event.target.name === "recipient_mode") {
      form.elements.allowed_recipients.disabled = event.target.value !== "named";
      if (event.target.value !== "named") form.elements.allowed_recipients.value = "";
    }
  });

  form.querySelectorAll("#edit-request, #return-to-request").forEach((button) => {
    button.addEventListener("click", () => {
      error.hidden = true;
      setStage("request");
      form.elements.description.focus({ preventScroll: true });
    });
  });
  form.querySelector("#advance-to-authority").addEventListener("click", () => {
    for (const field of [form.elements.title, form.elements.category, form.elements.jurisdiction]) {
      if (!field.reportValidity()) return;
    }
    form.querySelector("#intake-authority-brief").textContent = `${form.elements.title.value.trim()} · ${form.elements.category.value.trim()} · ${form.elements.jurisdiction.value.trim()}`;
    updateScopeWarning();
    setStage("authority");
    authority.querySelector("h3").focus({ preventScroll: true });
  });
  form.querySelectorAll("#return-to-brief, #return-to-brief-bottom").forEach((button) => {
    button.addEventListener("click", () => { error.hidden = true; setStage("review"); form.elements.title.focus({ preventScroll: true }); });
  });

  form.addEventListener("submit", async (event) => {
    const submitter = event.submitter;
    if (submitter?.value === "cancel") return;
    event.preventDefault();
    if (!interpretation) {
      showError(new Error("Structure and review the request before creating the case."));
      return;
    }
    error.hidden = true;
    const answers = interpretation.unresolved_questions.map((_, index) =>
      form.querySelector(`[data-question-answer="${index}"]`)?.value || "",
    );
    let payload;
    try {
      payload = buildCasePayload(interpretation, {
        title: form.elements.title.value,
        category: form.elements.category.value,
        jurisdiction: form.elements.jurisdiction.value,
        requirements: collectRequirements(),
        answers,
        ...collectAuthority(),
      });
    } catch (cause) { showError(cause); return; }
    submitter.disabled = true;
    submitter.textContent = "Creating requirement version 1…";
    form.querySelectorAll("[data-intake-progress]").forEach((item) => {
      item.classList.toggle("current", item.dataset.intakeProgress === "confirm");
    });
    try {
      await onCreate(payload, form.elements.file.files[0]);
      dialog.close();
    } catch (cause) {
      showError(cause);
      setStage("authority");
    } finally {
      submitter.disabled = false;
      submitter.textContent = "Confirm brief and authority";
    }
  });

  dialog.addEventListener("close", reset);
}
