try {
  const saved = JSON.parse(localStorage.getItem("saqr.visualProfile") || "{}");
  const styles = new Set(["precision", "editorial", "command"]);
  const appearances = new Set(["light", "dark"]);
  if (styles.has(saved.style)) document.documentElement.dataset.visualStyle = saved.style;
  if (appearances.has(saved.appearance)) document.documentElement.dataset.appearance = saved.appearance;
  const scale = localStorage.getItem('saqr.textScale');
  if (['standard', 'large', 'larger'].includes(scale)) document.documentElement.dataset.textScale = scale;
  document.documentElement.classList.toggle('reduced-motion', localStorage.getItem('saqr.reducedMotion') === 'true' || window.matchMedia?.('(prefers-reduced-motion: reduce)').matches);
} catch {
  // The application shows a session-only preference warning after it starts.
}
