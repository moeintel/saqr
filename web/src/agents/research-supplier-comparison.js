import { escapeHtml as e } from '../comparisons/table.js';
import { supplierCatalogue, supplierCatalogueChecked, supplierPriceSnapshots } from './research-supplier-details.js';

const samePage = url => url.replace(/\/$/, '');
const byURL = new Map(supplierCatalogue.flatMap(supplier =>
  [supplier.product, ...supplier.discovery].map(url => [samePage(url), supplier])));
const rows = [
  ['area', 'Supplier area'],
  ['offering', 'Products'],
  ['delivery', 'Delivery coverage'],
  ['price', 'Listed price'],
];

export function researchSourceLink(url, label, accessibleLabel) {
  return `<a class="research-source-link" href="${e(url)}" target="_blank" rel="noopener noreferrer"${accessibleLabel ? ` aria-label="${e(accessibleLabel)}"` : ''}>${e(label)}</a>`;
}

function supplierHeader(supplier, tag='th') {
  const { photo } = supplier;
  const image = photo?.webp && /^[A-Za-z0-9+/]+={0,2}$/.test(photo.webp)
    ? `data:image/webp;base64,${photo.webp}`
    : photo?.asset ? `/src/assets/research-suppliers/${photo.asset}` : '';
  const photoSource = photo?.original || photo?.url;
  const searchTitle = supplier.searchResult ? ' class="research-supplier-search-title"' : '';
  return `<${tag}${tag==='th'?' scope="col"':''}>
    <div class="research-supplier-heading">
      ${supplier.item ? `<span class="research-supplier-item">${e(supplier.item)}</span>` : ''}
      ${image ? `<figure class="research-supplier-figure">
        <span class="research-supplier-photo">
          <img src="${e(image)}" width="108" height="144" alt="${e(photo.alt)}" decoding="async">
        </span>
        <figcaption>${/^https:\/\//i.test(photoSource || '')
          ? researchSourceLink(photoSource, 'from supplier website', `Original photo from ${supplier.name}`)
          : 'from supplier website'}</figcaption>
      </figure>` : `<span class="research-supplier-photo-state">${!supplier.product ? 'No checked page for this item' : supplier.checked ? 'Photo unavailable from checked page' : 'Supplier page awaiting review'}</span>`}
      <div class="research-supplier-meta"><strong${searchTitle} title="${e(supplier.name)}">${e(supplier.name)}</strong>
        ${supplier.product ? researchSourceLink(supplier.product, 'Supplier page', `Supplier page for ${supplier.name}`) : ''}</div>
    </div>
  </${tag}>`;
}

const priceSnapshotCutoff = Date.parse('2026-11-18T00:00:00+04:00');
const publishedPrice = supplier => supplier.price?.[0] || (!supplier.product || Date.parse(supplier.checkedAt) >= priceSnapshotCutoff
  ? undefined : supplierPriceSnapshots.get(samePage(supplier.product)));

function supplierFact(supplier, key) {
  const fact = supplier[key];
  if (key === 'price') {
    const amount = publishedPrice(supplier);
    const note = fact ? '' : ` title="Supplier page checked ${e(supplierCatalogueChecked)}"`;
    return amount ? `<td class="research-supplier-price"${note}><span class="research-supplier-fact" tabindex="0" title="${e(amount)}" aria-label="${e(amount)}">${e(amount)}</span></td>`
      : `<td class="research-supplier-unknown">${supplier.checked || supplier.photo ? 'Not listed' : 'Not checked'}</td>`;
  }
  if (!fact) return `<td class="research-supplier-unknown">${supplier.checked || supplier.photo ? 'Confirm with supplier' : 'Not checked'}</td>`;
  const [value] = fact;
  return `<td><span class="research-supplier-fact" tabindex="0" title="${e(value)}" aria-label="${e(value)}">${e(value)}</span></td>`;
}

function renderTable(suppliers) {
  const visibleRows = suppliers.some(publishedPrice) ? rows : rows.filter(([key]) => key !== 'price');
  return `<div class="research-supplier-table-scroll">
    <table class="research-supplier-table">
      <caption class="sr-only">Public supplier details</caption>
      <thead><tr><th scope="col"><span class="sr-only">Supplier</span></th>${suppliers.map(supplier=>supplierHeader(supplier)).join('')}</tr></thead>
      <tbody>${visibleRows.map(([key, label]) => `<tr><th scope="row">${label}</th>${suppliers.map(
        supplier => supplierFact(supplier, key)).join('')}</tr>`).join('')}</tbody>
    </table>
  </div>`;
}

function renderInspectedCards(suppliers,groupIndex) {
  return `<div class="research-supplier-card-grid" aria-label="Public supplier details">${suppliers.map((supplier,supplierIndex)=>{
    const facts=[['area','Area'],supplier.service?['availability','Availability']:['delivery','Delivery'],['price','Listed price']];
    const productId=`research-product-${groupIndex}-${supplierIndex}-${encodeURIComponent(supplier.product||supplier.item||'missing')}`;
    return `<article class="research-supplier-card">${supplierHeader(supplier,'header')}
      <dl class="research-supplier-card-facts">${facts.map(([key,label])=>{
        const value=key==='price'?(publishedPrice(supplier)||(supplier.rateNote?'See rate below':null)):supplier[key]?.[0];
        const unknown=key==='price'?'Not listed':'Unconfirmed';
        return `<div${!value?' class="research-supplier-unknown"':''}><dt>${label}</dt><dd>${value?`<span class="research-supplier-fact" tabindex="0" title="${e(value)}" aria-label="${e(value)}">${e(value)}</span>`:unknown}</dd></div>`;
      }).join('')}</dl>${supplier.rateNote?`<p class="small-note">Published rate · <q>${e(supplier.rateNote)}</q> Confirm your total.</p>`:''}${supplier.offering?`<div class="research-supplier-product"><button class="text-button" type="button" data-explore-gap="${e(productId)}" aria-controls="${e(productId)}" aria-expanded="false">${supplier.service?'Service details':'Product details'}</button><p id="${e(productId)}" hidden>${e(supplier.offering[0])}</p></div>`:''}
      ${supplier.reviewId?`<button type="button" class="research-supplier-review" data-online-lead="${e(supplier.reviewId)}">Review fit</button>`:''}
    </article>`;
  }).join('')}</div>`;
}

function comparisonHeader(title, area, context = '') {
  return `<header class="research-supplier-top">
    <h3>${e(title)}</h3>
    ${area || context ? `<div class="research-supplier-scope">
      ${area ? `<span>Search area <strong>${e(area === 'UAE' ? 'UAE-wide' : area)}</strong></span>` : ''}
      ${context ? `<span>${e(context)}</span>` : ''}
    </div>` : ''}
  </header>`;
}

export function renderInspectedSupplierComparison(sources, area, requestedItems = [], serviceItems = []) {
  const checked = sources.filter(source => source.kind === 'supplier' && source.comparison);
  const items = requestedItems.length > 1 ? requestedItems : [...new Set(checked.map(source => source.item).filter(Boolean))];
  const selected = items.length > 1 ? items.map(item => {
    const matches = checked.filter(source => source.item === item);
    return matches.find(source => source.comparison.photo) || matches[0]
      || {item,name:'No checked supplier yet',comparison:{}};
  }) : checked.slice(0, 3);
  const suppliers = selected.map(source => {
      const service = source.service || serviceItems.includes(source.item);
      const photo = source.comparison.photo;
      const facts = Object.fromEntries(rows.flatMap(([key, label]) =>
        source.comparison[key] ? [[key, [source.comparison[key], label]]] : []));
      return {
        ...facts, service, rateNote:source.comparison.rate_note, product: source.url, name: source.name, checked: Boolean(source.url), checkedAt: source.checked_at,
        ...(service && source.passage ? {offering:[source.passage]} : {}),
        reviewId:source.may_review===false?null:source.id,
        ...(items.length > 1 ? {item: source.item} : {}),
        ...(photo ? {photo: {...photo, alt: `${service?'Service':'Product'} photo from ${source.name}`}} : {}),
      };
    });
  if (!suppliers.length) return '';
  return Array.from({length:Math.ceil(suppliers.length/3)},(_,index)=>{
    const group=suppliers.slice(index*3,index*3+3);
    return `<section class="research-supplier-comparison" aria-label="Supplier comparison" style="--supplier-columns:${group.length}">
      ${comparisonHeader('Supplier comparison', area)}
      ${renderInspectedCards(group,index)}
    </section>`;
  }).join('');
}

export function renderPublicSupplierComparison(links, area, historical) {
  const reviewed = new Set();
  const other = [];
  for (const link of links) {
    const supplier = byURL.get(samePage(link.url));
    if (supplier) reviewed.add(supplier);
    else other.push(link);
  }
  const suppliers = [...reviewed];
  if (!suppliers.length) {
    const results=other.map(link=>'<li>'+researchSourceLink(link.url,link.title||link.url)+'</li>').join('');
    return '<button type="button" class="text-button research-supplier-more" data-explore-gap="research-more-web-results" ' +
      'aria-controls="research-more-web-results" aria-expanded="false">' +
      (historical?'Saved web links':'Web links') + ' (' + other.length + ') · supplier fit unverified</button>' +
      '<div id="research-more-web-results" hidden><p>These search results may be unrelated. They do not establish capability or availability.</p>' +
      '<ul class="explore-source-list">' + results + '</ul></div>';
  }
  const extra = other;
  const otherLinks = extra.map(link => `<li>${researchSourceLink(link.url, link.title || link.url)}</li>`).join('');
  const sourceNotes = suppliers.flatMap(supplier => [supplier.area, supplier.delivery]
    .filter(fact => fact?.[2] && fact[2] !== supplier.product)
    .map(([, label, url]) => researchSourceLink(url, `${supplier.name} · ${label}`))).join('');
  const context = [historical ? 'Saved web results' : '',
    reviewed.size ? 'Checked ' + supplierCatalogueChecked : ''].filter(Boolean).join(' · ');
  return `<section class="research-supplier-comparison" aria-label="Supplier comparison" style="--supplier-columns:${suppliers.length}">
    ${comparisonHeader('Supplier comparison', area, context)}
    ${renderTable(suppliers)}
    ${sourceNotes || otherLinks ? `<footer>
      ${sourceNotes ? `<p class="research-supplier-source-note">${sourceNotes}</p>` : ''}
      ${otherLinks ? `<button type="button" class="text-button research-supplier-more" data-explore-gap="research-more-web-results"
        aria-controls="research-more-web-results" aria-expanded="false">More web results (${extra.length})</button>
        <ul id="research-more-web-results" class="explore-source-list" hidden>${otherLinks}</ul>` : ''}
    </footer>` : ''}
  </section>`;
}
