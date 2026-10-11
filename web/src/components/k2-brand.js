// Exact wordmark from CRISP's login; runtime attribution remains explicit.
export function renderK2Brand(health={}) {
  if (!health.model_configured) return '<span class="k2-credit-unavailable">AI not connected</span>';
  if (!/k2/i.test(health.model||'')) return '<span class="k2-credit-unavailable">AI assistance connected</span>';
  return '<span class="k2-credit" aria-label="Powered by K2 Think"><span>Powered by</span><img src="/src/assets/k2think-logo.png" alt="K2 Think" width="106" height="28"></span>';
}
