import {escapeHtml as e} from './comparisons/table.js?v=20261009-integration-repairs';

export function centreBanner({page, title, description, metrics, fixture, search, notes = ''}) {
  return `<header class="centre-banner" data-banner-page="${e(page)}">
    <span class="centre-banner-art" aria-hidden="true"></span>
    <div class="centre-banner-copy">
      ${fixture ? '<span class="centre-kicker">Labelled fixture</span>' : ''}
      <h2 class="centre-banner-title">${e(title)}</h2><p>${e(description)}</p>
      ${search}
      <dl class="centre-metrics">${metrics.map(([label, value, action, disabled]) => `<div><dt>${e(label)}</dt><dd>${action && value != null ? `<button type="button" ${action}${disabled ? ' disabled' : ''} aria-label="${e(`${label}: ${value}`)}">${e(value)}</button>` : e(value ?? '—')}</dd></div>`).join('')}</dl>
      ${notes}
    </div>
  </header>`;
}

export function workstreamGroup({label, tone, rows, columns}) {
  return `<tbody class="workstreams-group" data-tone="${tone}">
    <tr class="workstreams-band"><th colspan="${columns}" scope="rowgroup"><button type="button" data-workstream-group aria-expanded="true"><span class="workstreams-dot" aria-hidden="true"></span><strong>${e(label)}</strong><span>${rows.length}</span></button></th></tr>
    ${rows.join('')}
  </tbody>`;
}

export function tableRegion(label, markup) {
  return `<div class="workstreams-scroll" tabindex="0" role="region" aria-label="${e(label)}">${markup}</div>`;
}

export function workstreamRowMenu({id, name, action, label = 'Open record', description = ''}) {
  return `<button class="workstreams-open" type="button" popovertarget="${e(id)}" style="anchor-name: --${e(id)}" aria-label="${e(`Actions for ${name}`)}"${description ? ` aria-describedby="${e(description)}"` : ''}>⋮</button>
    <div id="${e(id)}" class="workstreams-row-menu" style="position-anchor: --${e(id)}" popover>
      <button type="button" ${action} aria-label="${e(`${label} · ${name}`)}">${e(label)}</button>
    </div>`;
}
