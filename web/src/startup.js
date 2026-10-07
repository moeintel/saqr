try {
  const saved = JSON.parse(localStorage.getItem("saqr.visualProfile") || "{}");
  const styles = new Set(["precision", "editorial", "command"]);
  const appearances = new Set(["light", "dark"]);
  if (styles.has(saved.style)) document.documentElement.dataset.visualStyle = saved.style;
  if (appearances.has(saved.appearance)) document.documentElement.dataset.appearance = saved.appearance;
} catch {
  // The application shows a session-only preference warning after it starts.
}
