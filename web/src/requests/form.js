export function bindRequestForm({ dialog, form, onCreate }) {
  form.addEventListener("submit", async (event) => {
    const submitter = event.submitter;
    if (submitter?.value === "cancel") return;
    event.preventDefault();
    const error = form.querySelector("#request-error");
    error.hidden = true;
    const data = new FormData(form);
    const payload = {
      title: data.get("title"),
      description: data.get("description"),
      category: data.get("category"),
      jurisdiction: data.get("jurisdiction"),
      language: "en",
    };
    submitter.disabled = true;
    submitter.textContent = "Creating brief…";
    try {
      await onCreate(payload, data.get("file"));
      form.reset();
      form.elements.category.value = "repeat-purchase-goods";
      form.elements.jurisdiction.value = "UAE";
      dialog.close();
    } catch (cause) {
      error.textContent = cause.message;
      error.hidden = false;
    } finally {
      submitter.disabled = false;
      submitter.textContent = "Create sourcing brief";
    }
  });
}
