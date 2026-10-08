export const projectDocumentPath = '/src/ai-project/index.html';

// Return only to Saqr's root workspace. Never accept an external destination.
export function projectReturnPath(value) {
  if (typeof value !== 'string' || !/^\/(?:\?|#|$)/.test(value)) return '/?view=desk';
  try {
    const url = new URL(value, 'https://saqr.local');
    return url.origin === 'https://saqr.local' && url.pathname === '/' ? url.pathname + url.search + url.hash : '/?view=desk';
  } catch { return '/?view=desk'; }
}

export function projectEntryPath(returnTo) {
  const query = new URLSearchParams({return: projectReturnPath(returnTo)});
  return `${projectDocumentPath}?${query}#view=projects&project=implementation`;
}
