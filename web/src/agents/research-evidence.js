import {escapeHtml as e} from '../comparisons/table.js';

const fields = [['area','Area'],['delivery','Delivery'],['price','Listed price']];
const checkedTime=value=>{
  const stamp=new Date(value);
  return Number.isFinite(stamp.getTime())?new Intl.DateTimeFormat('en-GB',{day:'numeric',month:'short',year:'numeric',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Dubai'}).format(stamp)+' GST':'Check time unavailable';
};
const valid=content=>content?.type==='research_evidence'&&content.version===1&&Array.isArray(content.groups)
  &&content.groups.every(group=>Array.isArray(group?.sources)&&group.sources.every(source=>source&&typeof source.id==='string'&&typeof source.name==='string'));

export function renderResearchEvidence(content,turnId) {
  if(!valid(content))return '';
  const contact=content.purpose==='contacts';
  return `<section class="research-evidence-reply" aria-label="Saved supplier evidence" data-native-evidence="${e(content.purpose)}">
    ${content.support_changed?'<p class="research-evidence-change" role="status">Some support from the earlier answer changed or is unavailable. No replacement supplier was inferred.</p>':''}
    <p class="research-evidence-intro" data-reply-prose>${e(content.intro)}</p>
    ${content.groups.map(group=>`<section class="research-evidence-item"><header><h3>${e(group.item)}</h3><span>${group.sources.length} checked ${group.sources.length===1?'page':'pages'}</span></header>
      ${group.sources.length?group.sources.map(source=>{
        const facts=source.facts||{},channels=facts.contact||{};
        const keys=contact?[]:content.purpose==='price'?[['price','Listed price']]:content.purpose==='delivery'?fields.slice(0,2):fields;
        const unknown=keys.filter(([key])=>!facts[key]).map(([key])=>({area:'Area unconfirmed',delivery:'Delivery coverage unconfirmed',price:'Price not listed'}[key]));
        return `<article class="research-evidence-supplier"><div class="research-evidence-supplier-head"><strong>${e(source.name)}</strong><button type="button" class="research-evidence-source" data-research-evidence-turn="${e(turnId)}" data-research-evidence-source="${e(source.id)}">Source</button></div>
          ${contact?`<p class="research-evidence-contact">${[channels.email,channels.phone].filter(Boolean).map(e).join(' · ')||'No email or phone on the checked page.'}</p>`:
          `${content.purpose==='rationale'?`<p class="research-evidence-match">${facts.offering?`The checked page lists <q>${e(facts.offering)}</q>.`:'Product match not established by the checked page.'}</p>`:''}
          <dl class="research-evidence-facts">${keys.filter(([key])=>facts[key]).map(([key,label])=>`<div><dt>${label}</dt><dd>${e(facts[key])}</dd></div>`).join('')}</dl>
          ${unknown.length?`<p class="research-evidence-gaps">${unknown.map(e).join(' · ')}</p>`:''}`}
        </article>`;
      }).join(''):'<p class="research-evidence-gaps">No current checked page supports this item in the referenced answer.</p>'}
    </section>`).join('')}
    <p class="research-evidence-boundary">${e(contact?'Saved public contact details. This reply sends no message.':content.boundary)}</p>
  </section>`;
}

export function researchEvidenceSource(content,sourceId) {
  if(!valid(content))return '<h2>Saved source unavailable</h2>';
  const source=content.groups.flatMap(group=>group.sources).find(source=>source.id===sourceId);
  if(!source)return '<h2>Saved source unavailable</h2><p>This reference is not part of the saved answer.</p>';
  const facts=source.facts||{},channels=facts.contact||{};
  return `<section class="research-evidence-inspection"><h2>${e(source.name)}</h2><p class="small-note">Saved page snapshot · checked ${e(checkedTime(source.checked_at))}</p>
    ${content.support_changed?'<p role="status">Support changed after the earlier answer. Check the current Sources before relying on these saved facts.</p>':''}
    <dl>${[['offering','Products'],...fields].filter(([key])=>facts[key]).map(([key,label])=>`<div><dt>${label}</dt><dd>${e(facts[key])}</dd></div>`).join('')}
    ${Object.entries(channels).map(([key,value])=>`<div><dt>${e({email:'Email',phone:'Phone',address:'Address'}[key]||key)}</dt><dd>${e(value)}</dd></div>`).join('')}</dl>
    ${/^https:\/\//.test(source.url)?`<a class="button research-source-link" href="${e(source.url)}" target="_blank" rel="noopener noreferrer">Supplier page</a>`:''}
    <p class="small-note">This is the reference saved with that answer. A page statement is not supplier qualification or a delivery promise.</p></section>`;
}

export function currentResearchSource(source) {
  const facts={...(source.comparison||{})};delete facts.photo;
  if(source.registry_detail?.contacts)facts.contact=source.registry_detail.contacts;
  return researchEvidenceSource({type:'research_evidence',version:1,groups:[{sources:[{...source,facts}]}]},source.id)
    + (source.may_review!==false?`<button type="button" class="research-supplier-review" data-online-lead="${e(source.id)}">Review fit</button>`:'')
    + (source.passage?`<section class="research-evidence-inspection"><h3>Published wording</h3><blockquote>${e(source.passage)}</blockquote></section>`:'');
}
