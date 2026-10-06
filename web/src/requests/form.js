const escape = (value) => String(value ?? "")
  .replaceAll("&", "&amp;")
  .replaceAll("<", "&lt;")
  .replaceAll(">", "&gt;")
  .replaceAll('"', "&quot;")
  .replaceAll("'", "&#039;");

const scalar = (value) => {
  const text = String(value ?? "").trim();
  if (text === "true") return true;
  if (text === "false") return false;
  return text !== "" && Number.isFinite(Number(text)) ? Number(text) : text;
};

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
      value: scalar(answer),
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
  };
}

function requirementMarkup(item, index) {
  return `<div class="intake-requirement" data-requirement="${index}">
    <span class="intake-check">✓</span>
    <label>Requirement<input data-field="label" value="${escape(item.label)}" required maxlength="160"></label>
    <label>Recorded value<input data-field="value" value="${escape(item.value)}" required></label>
    <label>Rule<select data-field="operator"><option value="equals">Equals</option><option value="lte">At most</option><option value="gte">At least</option><option value="contains">Contains</option><option value="true">Required</option></select></label>
    <label class="intake-unit">Unit<input data-field="unit" value="${escape(item.unit || "")}" placeholder="None"></label>
    <label class="intake-mandatory"><input data-field="mandatory" type="checkbox" ${item.mandatory ? "checked" : ""}> Mandatory condition</label>
    <input data-field="key" type="hidden" value="${escape(item.key)}">
  </div>`;
}

function questionMarkup(question, index) {
  const rule = question.operator === "lte" ? "at most" : question.operator === "gte" ? "at least" : question.operator === "true" ? "required" : question.operator;
  return `<label class="intake-question"><span>${escape(question.question)}</span><input data-question-answer="${index}" placeholder="Answer now or leave unresolved"><small>${escape(question.label)} · ${escape(rule)}${question.unit ? ` · ${escape(question.unit)}` : ""}</small></label>`;
}

export function bindRequestForm({ dialog, form, onInterpret, onCreate }) {
  const error = form.querySelector("#request-error");
  const interpretButton = form.querySelector("#interpret-request");
  const entry = form.querySelector('[data-intake-stage="request"]');
  const review = form.querySelector('[data-intake-stage="review"]');
  let interpretation = null;

  function setStage(stage) {
    entry.hidden = stage !== "request";
    review.hidden = stage !== "review";
    form.querySelectorAll("[data-intake-progress]").forEach((item) => {
      item.classList.toggle("current", item.dataset.intakeProgress === stage);
    });
  }

  function reset() {
    interpretation = null;
    form.reset();
    error.hidden = true;
    form.querySelector("#intake-requirements").replaceChildren();
    form.querySelector("#intake-questions").replaceChildren();
    setStage("request");
    dialog.scrollTop = 0;
  }

  function showError(cause) {
    error.textContent = cause.message;
    error.hidden = false;
  }

  function renderInterpretation(result) {
    interpretation = result;
    form.elements.title.value = result.title;
    form.elements.category.value = result.category;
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
    setStage("review");
    form.elements.title.focus();
  }

  function collectRequirements() {
    return [...form.querySelectorAll("[data-requirement]")].map((row) => {
      const field = (name) => row.querySelector(`[data-field="${name}"]`);
      return {
        key: field("key").value,
        label: field("label").value.trim(),
        value: scalar(field("value").value),
        mandatory: field("mandatory").checked,
        operator: field("operator").value,
        unit: field("unit").value.trim() || null,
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
      renderInterpretation(await onInterpret({ description: description.value, language: "en" }));
    } catch (cause) {
      showError(cause);
    } finally {
      interpretButton.disabled = false;
      interpretButton.textContent = "Structure my request →";
    }
  });

  form.querySelectorAll("#edit-request, #return-to-request").forEach((button) => {
    button.addEventListener("click", () => {
      error.hidden = true;
      setStage("request");
      form.elements.description.focus();
    });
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
    const payload = buildCasePayload(interpretation, {
      title: form.elements.title.value,
      category: form.elements.category.value,
      jurisdiction: form.elements.jurisdiction.value,
      requirements: collectRequirements(),
      answers,
    });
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
      form.querySelectorAll("[data-intake-progress]").forEach((item) => {
        item.classList.toggle("current", item.dataset.intakeProgress === "review");
      });
    } finally {
      submitter.disabled = false;
      submitter.textContent = "Confirm brief & create case";
    }
  });

  dialog.addEventListener("close", reset);
}
