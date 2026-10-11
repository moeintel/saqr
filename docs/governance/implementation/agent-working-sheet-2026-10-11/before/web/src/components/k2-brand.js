import {avatarTheme} from '../agents/personas.js?v=20261011-conversation-redesign';
import {escapeHtml as e} from '../comparisons/table.js';

// Presentation only. Runtime attribution and the replaceable Model Service remain authoritative.
export function renderK2Brand(health={}, {stage, values={}, theme}={}) {
  if (!health.model_configured) return '<span class="k2-credit-unavailable">AI not connected</span>';
  if (!/k2/i.test(health.model||'')) return '<span class="k2-credit-unavailable">AI assistance connected</span>';
  const colour=['prussian','slate','oxblood','obsidian','copper','emerald'].includes(theme)?theme:avatarTheme(stage,values);
  return `<span class="k2-credit" data-avatar-theme="${colour}"${stage?` data-agent-brand="${e(stage)}"`:''} aria-label="Powered by K2 Horizon" title="${e(health.model)}"><span>Powered by</span><b>K2 Horizon</b></span>`;
}
