import {centreBanner, workstreamGroup, tableRegion, workstreamRowMenu} from './portfolio-table.js';
import {escapeHtml as e} from './comparisons/table.js?v=20261009-integration-repairs';

export const directoryDefaults=()=>({kind:'Suppliers',query:'',offset:0,items:[],loaded:false,loading:false,review:'all',pageSize:50,sort:'updated',direction:'desc',dataClass:'recorded',summary:null,total:null,editing:null,notice:'',error:'',template:null,history:null});
const title=r=>r.fields['Supplier Name']||r.fields.Title||r.fields['Source Title']||r.fields.Statement||r.fields['Item or Service']||r.reference;
const canWrite=p=>(p?.roles||[]).some(r=>['buyer','operator','data_owner'].includes(r));
const value=(v)=>e(v??'');
export function directoryPayload(form,old,kind,dataClass){
  const fields={};
  for(const input of form.querySelectorAll('[data-directory-field]')){
    const name=input.dataset.directoryField;
    if(old?.legacy_money_fields?.includes(name)){
      if(input.value!==String(old.fields[name]))throw new Error('The saved legacy amount was changed. Use a reviewed exact replacement; original digits cannot be reconstructed.');
    }else fields[name]=input.value===''?null:input.value;
  }
  const replacements=old?.legacy_money_fields?.length?[...form.querySelectorAll('[data-directory-replacement]')].filter(input=>input.value!==''):[];
  if(replacements.length){
    if(old.source_quotation_id)throw new Error('The original source binding is immutable. Create a corrected replacement record.');
    if(!form.elements.namedItem('directory_money_reviewed')?.checked)throw new Error('Review the exact replacements against the original quotation before saving.');
    if(!form.elements.namedItem('directory_quotation').value)throw new Error('A reviewed replacement needs its original quotation ID.');
    for(const input of replacements)fields[input.dataset.directoryReplacement]=input.value;
  }
  const references=Object.fromEntries(Object.entries(old?.references||{}).filter(([k])=>old.fields[k]===fields[k]));
  return {kind,fields,data_label:dataClass==='fixture'?'development_fixture':'user_supplied',expected_version:old?.version||0,references,
    principal_ids:(form.elements.namedItem('directory_principals').value||'').split(/[;,\n]/).map(x=>x.trim()).filter(Boolean),
    case_id:form.elements.namedItem('directory_case').value||null,
    source_evidence_id:form.elements.namedItem('directory_evidence').value||null,
    source_quotation_id:form.elements.namedItem('directory_quotation').value||null};
}
function fieldInput(f,fields,index,record){
  const id=`directory-field-${index}`,v=fields[f.name]??'';
  const legacy=record?.legacy_money_fields?.includes(f.name);
  const help=`${f.meaning}${f.name==='Primary Category'?' For multiple categories, separate each with a semicolon or line break. Commas stay part of a category name.':''}${f.type==='money'?' Enter a decimal amount without currency symbols.':''}`;
  const common=`id="${id}" data-directory-field="${e(f.name)}" ${f.core?'required':''} aria-describedby="${id}-help"`;
  const control=f.choices?`<select ${common}><option value="">Not recorded</option>${f.choices.map(c=>`<option ${v===c?'selected':''}>${e(c)}</option>`).join('')}</select>`
    :f.width>=39?`<textarea ${common} rows="2">${value(v)}</textarea>`
    :`<input ${common} type="${f.type==='date'?'date':'text'}" ${['money','number'].includes(f.type)?'inputmode="decimal"':''} value="${value(v)}" ${legacy||index===0&&fields[f.name]?'readonly':''}>`;
  return `<label class="directory-field" for="${id}"><span>${e(f.name)}${f.core?' *':''} <span tabindex="0" class="directory-help" aria-label="${e(help)}" title="${e(help)}">ⓘ<span id="${id}-help" role="tooltip">${e(help)}</span></span></span>${control}${legacy?'<small>Legacy value · unverified; retained exactly as stored.</small>':''}</label>${legacy&&!record.source_quotation_id?`<label class="directory-field">Reviewed exact replacement · ${e(f.name)}<input data-directory-replacement="${e(f.name)}" inputmode="decimal" type="text" aria-label="Reviewed exact replacement · ${e(f.name)}"><small>Optional. The complete original quotation must explicitly verify this amount, currency and basis.</small></label>`:''}`;
}
function editForm(d,dataClass){
 const sheet=d.template?.sheets.find(s=>s.name===d.kind);if(!sheet)return '';
 const r=d.editing?.id?d.editing:null,fields=r?.fields||{};
 const core=sheet.fields.filter(f=>f.core||['Access Scope','Allowed Users or Groups'].includes(f.name));
 const rest=sheet.fields.filter(f=>!core.includes(f));
 return `<form data-directory-form><header><div><h3>${r?'Edit':'New'} ${e(d.kind)} record</h3><p>${e(sheet.grain)} · ${dataClass==='fixture'?'FICTIONAL FIXTURE':'Recorded data'}${r?` · Version ${r.version}`:''}</p></div><button type="button" data-directory-action="cancel">Close editor</button></header>
 ${r?.legacy_money_fields?.length?`<p class="directory-note" role="status">Legacy prices remain unverified. You can edit unrelated details without changing their stored values. Currency, basis, scope and revision must stay unchanged while a legacy price is retained.${r.source_quotation_id?' The original source binding is immutable; create a separate corrected replacement record for a new quotation.':' A monetary replacement needs explicit review and a current, permitted original quotation with its matching case and supplier.'}</p>`:''}
 <div class="directory-fields">${core.map(f=>fieldInput(f,fields,sheet.fields.indexOf(f),r)).join('')}</div>
 <section data-record-section><h3 class="record-section-heading">All other template fields (${rest.length})</h3><div class="directory-fields">${rest.map(f=>fieldInput(f,fields,sheet.fields.indexOf(f),r)).join('')}</div></section>
 <section data-record-section><h3 class="record-section-heading">Access and original case links</h3><div class="directory-fields"><label>Principal IDs for access grants<input name="directory_principals" value="${value(r?.principal_ids?.join('; '))}" placeholder="Existing principal IDs; separated by semicolons"></label><label>Case ID or PR reference<input name="directory_case" value="${value(r?.case_id)}"></label><label>Original case evidence ID<input name="directory_evidence" value="${value(r?.source_evidence_id)}" ${d.kind==='Evidence'?'':'disabled'}></label><label>Original quotation ID<input name="directory_quotation" value="${value(r?.source_quotation_id)}" ${d.kind==='Offers'?'':'disabled'}></label></div></section>
 ${r?.legacy_money_fields?.length&&!r.source_quotation_id?'<label><input name="directory_money_reviewed" type="checkbox"> I reviewed any exact replacements against the complete original quotation. Leaving replacement inputs blank retains the unverified legacy values.</label>':''}
 <p class="directory-note">Blank means unknown. Sharing needs resolved access. Directory checks and relationship labels never qualify a supplier for a case.</p><button type="submit" class="button">Save record</button></form>`;
}
export function renderDirectory(d=directoryDefaults(),{dataClass='recorded',principal,cases=[]}={}){
 const own=r=>r.owner_id===principal?.id&&canWrite(principal);
 return `<section class="internal-directory" aria-label="Internal supplier directory"><header><div><span class="eyebrow">PRIVATE WORKSPACE RECORDS · ${dataClass==='fixture'?'FICTIONAL FIXTURES':'RECORDED DATA'}</span><h2>Internal supplier directory &amp; reusable knowledge</h2></div>${!d.loaded?'<button type="button" data-directory-action="load">Open directory</button>':''}</header>
 ${d.error?`<p role="alert" class="directory-error">${e(d.error)}</p>`:''}${d.notice?`<p role="status">${e(d.notice)}</p>`:''}
 ${d.loaded?`<form class="directory-filter" data-directory-filter><label>Record type<select name="kind" ${d.editing?'disabled':''}>${d.template.sheets.map(s=>`<option ${s.name===d.kind?'selected':''}>${e(s.name)}</option>`).join('')}</select></label><label>Find a saved record<input name="query" value="${e(d.query)}" ${d.editing?'disabled':''}></label><button ${d.editing?'disabled':''}>Find</button>${canWrite(principal)?`<button type="button" data-directory-action="new" ${d.editing?'disabled':''}>New record</button>`:''}</form>
 ${d.editing?editForm(d,dataClass):`${d.items.length ? tableRegion('Saved knowledge records', `<table class="workstreams-table knowledge-directory-table" aria-label="Saved knowledge records">
   <thead><tr><th scope="col">Reference</th><th scope="col">Record</th><th scope="col">Access &amp; review</th><th scope="col">Actions</th></tr></thead>
   ${workstreamGroup({label: d.kind, tone: 'recorded', columns: 4, rows: d.items.map(r => `<tr class="workstreams-row"><td class="workstreams-ref">${e(r.reference)}</td>
   <td><button class="workstreams-name" type="button" data-directory-action="inspect" data-id="${e(r.id)}" title="${e(title(r))}">${e(title(r))}</button></td>
   <td title="${e(r.access_scope)}">v${e(r.version)} · ${e(r.access_scope)}${r.superseded?' · Superseded for research':''}${r.permission_resolved===false||r.unresolved?.length?' · Needs reference/access review':''}${r.legacy_money_fields?.length?' · Legacy prices unverified':''}</td>
   <td class="knowledge-record-actions"><button data-directory-action="inspect" data-id="${e(r.id)}">Inspect</button>${own(r)?`<button data-directory-action="edit" data-id="${e(r.id)}">Edit</button><button data-directory-action="history" data-id="${e(r.id)}">Versions</button><button data-directory-action="archive" data-id="${e(r.id)}">Archive</button>`:''}</td></tr>`)})}
 </table>`) : '<p>No permitted records in this view.</p>'}${d.offset?'<button data-directory-action="previous">Previous 50</button>':''}${d.next_offset!=null?'<button data-directory-action="next">Next 50</button>':''}`}
 ${d.selected&&!d.editing?`<section data-record-section><h3 class="record-section-heading">${e(title(d.selected))} · saved fields</h3><p class="directory-note">Saved owner: ${e(d.selected.owner_id)} · Version ${d.selected.version} · ${e(d.selected.access_scope)}</p>${d.selected.origin_case_id?`<button type="button" data-case="${e(d.selected.origin_case_id)}" ${d.selected.source_evidence_id?`data-evidence="${e(d.selected.source_evidence_id)}"`:`data-quotation="${e(d.selected.source_quotation_id)}" data-supplier="${e(d.selected.origin_supplier_id)}"`}>Open original ${d.selected.source_evidence_id?'case evidence':'quotation'}</button>`:''}${d.selected.legacy_money_fields?.length?`<p class="directory-note" role="status">Legacy monetary fields remain unverified: ${e(d.selected.legacy_money_fields.join('; '))}. Their original values and types are retained.</p>`:''}${d.selected.unstated_money_fields?.length?`<p class="directory-note" role="status">Not stated in the linked quotation: ${e(d.selected.unstated_money_fields.join('; '))}. These documentary values remain unverified.</p>`:''}<dl class="directory-detail">${Object.entries(d.selected.fields).map(([k,v])=>`<div><dt>${e(k)}</dt><dd>${e(v??'Not recorded')}</dd></div>`).join('')}</dl>${d.selected.superseded?'<p role="status">This record was replaced. It remains inspectable and is excluded from research; archiving its replacement does not restore it.</p>':''}${d.selected.unresolved.length?`<p role="status">Unresolved: ${e(d.selected.unresolved.join('; '))}</p>`:''}${d.selected.kind==='Suppliers'&&canWrite(principal)?`<form data-directory-link><label>Link this identity to a case<select name="case_id" required><option value="">Choose an accessible case</option>${cases.filter(c=>(c.data_label==='development_fixture')===(dataClass==='fixture')).map(c=>`<option value="${e(c.id)}">${e(c.title)}</option>`).join('')}</select></label><label><input type="checkbox" name="identity_reviewed" required> I reviewed the current company name and website. Qualification remains a separate case decision.</label><button>Link reviewed identity</button></form>`:''}</section>`:''}
 ${d.history?`<section data-record-section><h3 class="record-section-heading">Retained version history</h3>${d.history.map(h=>`<section data-record-section><h3 class="record-section-heading">Version ${h.version} · ${e(h.created_at)}</h3><pre>${e(JSON.stringify(h.snapshot,null,2))}</pre></section>`).join('')}</section>`:''}`:''}
 </section>`;
}


function supplierReviewItems(record){
 const f=record.fields,missing=[];
 for(const [key,label] of [['Products or Services','Confirm the services it provides'],['Website','Add a current website if available'],['Areas Served','Confirm where it provides services'],['Confirmation Date','Record when it was checked'],['Confirmed By','Record who checked it']]){
  if(!f[key]||f[key]==='Not provided in the ERP export.')missing.push(label);
 }
 if(typeof f.Notes==='string'&&f.Notes.length<=16384){
  try{const notes=JSON.parse(f.Notes);if(Array.isArray(notes?.review_items))for(const item of notes.review_items.slice(0,10))if(typeof item==='string'&&item.trim()&&item.length<=300)missing.push(item==='Review external record type'?'Confirm this is an external supplier':item);}catch{/* Ordinary source notes remain unchanged below. */}
 }
 return [...new Set(missing)];
}
function supplierDetails(d,principal,cases,dataClass){
 const r=d.selected;if(!r)return '';
 const f=r.fields,checks=supplierReviewItems(r),own=r.owner_id===principal?.id&&canWrite(principal);
 return `<aside class="supplier-detail" aria-label="Selected supplier"><header><div><h3>${e(title(r))}</h3><small>Supplier number · ${e(r.supplier_number||r.reference)}</small></div><button data-directory-action="close" aria-label="Close supplier details">Close</button></header>
 <span class="supplier-review" data-needs-review="${f['Relationship Status']==='Needs review'}">${e(f['Relationship Status']||'Not recorded')}</span>
 ${r.permission_resolved===false||r.unresolved?.length?`<p role="status" class="directory-error">References or access need review${r.unresolved?.length?`: ${e(r.unresolved.join('; '))}`:'.'}</p>`:''}
 ${r.superseded?'<p role="status">Replaced record · excluded from research.</p>':''}
 <section><h4>Saved details</h4><dl>${['Primary Category','City','Country','Products or Services','Areas Served','Website'].map(k=>`<div><dt>${e(k==='City'?'City · saved address':k)}</dt><dd>${e(f[k]||'Not recorded')}</dd></div>`).join('')}</dl></section>
 <section><h4>What needs checking</h4>${checks.length?`<ul>${checks.map(item=>`<li>${e(item)}</li>`).join('')}</ul>`:'<p>No missing details were flagged. Check the saved information before using it for a case.</p>'}</section>
 <section data-record-section><h3 class="record-section-heading">Source and all saved fields</h3><dl class="directory-detail">${Object.entries(f).map(([k,v])=>`<div><dt>${e(k)}</dt><dd>${e(v??'Not recorded')}</dd></div>`).join('')}</dl></section>
 ${own?`<section data-record-section class="supplier-more"><h3 class="record-section-heading">Record actions</h3><button data-directory-action="edit" data-id="${e(r.id)}">Edit saved record</button><button data-directory-action="history" data-id="${e(r.id)}">Versions</button><button data-directory-action="archive" data-id="${e(r.id)}">Archive</button></section>`:''}
 ${canWrite(principal)?`<section data-record-section><h3 class="record-section-heading">Use in a sourcing case</h3><form data-directory-link><label>Link this identity to a case<select name="case_id" required><option value="">Choose an accessible case</option>${cases.filter(c=>(c.data_label==='development_fixture')===(dataClass==='fixture')).map(c=>`<option value="${e(c.id)}">${e(c.title)}</option>`).join('')}</select></label><label><input type="checkbox" name="identity_reviewed" required> I reviewed the current company name and website. Qualification remains a separate case decision.</label><button>Link reviewed identity</button></form></section>`:''}
 ${d.history?`<section data-record-section><h3 class="record-section-heading">Retained version history</h3>${d.history.map(h=>`<section data-record-section><h3 class="record-section-heading">Version ${h.version} · ${e(h.created_at)}</h3><pre>${e(JSON.stringify(h.snapshot,null,2))}</pre></section>`).join('')}</section>`:''}</aside>`;
}
export function renderSupplierDirectory(d=directoryDefaults(),{principal,cases=[],tabs=''}={}){
 const summary=d.loaded&&!d.error?d.summary:null,valid=summary&&Number.isInteger(summary.total_suppliers)&&Number.isInteger(summary.needs_review)&&summary.needs_review>=0&&summary.needs_review<=summary.total_suppliers;
 const ready=d.loaded&&!d.error&&valid;
 const count=ready?summary.total_suppliers:null;
 const pageSize=[25,50,100].includes(d.pageSize)?d.pageSize:50;
 const disabled=d.editing||d.loading?'disabled':'';
 const search=`<form id="supplier-directory-filter" class="centre-hero-search" data-directory-filter role="search" aria-label="Search saved suppliers">
   <input type="hidden" name="kind" value="Suppliers"><label class="centre-sr-only" for="supplier-directory-query">Search saved supplier details</label>
   <div><input id="supplier-directory-query" type="search" name="query" maxlength="200" value="${e(d.query)}" placeholder="Name, supplier number, category or city" ${disabled}><button type="submit" ${disabled}>Search</button><button type="button" data-directory-action="clear" ${disabled}>Clear</button></div>
 </form>`;
 const sortHeading=(key,label)=>`<th scope="col" aria-sort="${d.sort===key?(d.direction==='asc'?'ascending':'descending'):'none'}"><button type="button" data-directory-action="sort" data-sort="${key}" ${key==='city'?'title="Saved address, not service-area proof" aria-description="The saved address does not confirm where it provides services."':''} aria-label="Sort by ${label}${d.sort===key?`, currently ${d.direction==='asc'?'ascending':'descending'}`:''}">${key==='number'?'Supplier no.':label} <span aria-hidden="true">${d.sort===key?(d.direction==='asc'?'↑':'↓'):'↕'}</span></button></th>`;
 const empty=ready&&d.total===0;
 const categories=r=>r.categories?.length?r.categories:[r.fields['Primary Category']||'Not recorded'];
 const preview=r=>`${r.supplier_number||r.reference} · ${title(r)}\nCategories: ${categories(r).join('; ')}\nCity: ${r.fields.City||'Not recorded'} · Country: ${r.fields.Country||'Not recorded'}\nWebsite: ${r.fields.Website||'Not recorded'}\nReview: ${r.fields['Relationship Status']||'Not recorded'} · Access: ${r.private_to_you?'Private to you':r.access_scope||'Not recorded'}`;
 return `<section class="internal-directory supplier-directory" aria-label="Private supplier directory" aria-busy="${Boolean(d.loading)}">
 ${centreBanner({
   page: 'suppliers',
   title: 'Suppliers',
   description: 'Find saved suppliers and see which records need review.',
   fixture: d.dataClass === 'fixture',
   search,
   metrics: [
     ['Saved suppliers', count],
     ['Needs review', ready ? summary.needs_review : null, 'data-directory-action="needs-review"', Boolean(d.editing || d.loading || d.busy)],
     ['In this view', ready ? d.total : null],
   ],
   notes: ready ? `<small class="centre-access">${summary.private_to_you ? 'Private to you' : 'Only records you can access'}</small>` : '',
 })}
 ${tabs}
 ${d.notice?`<p role="status">${e(d.notice)}</p>`:''}
 <div class="directory-filter supplier-search" role="group" aria-label="Supplier directory filters">
   <label>Review<select form="supplier-directory-filter" name="review" ${disabled}><option value="all" ${d.review==='all'?'selected':''}>All suppliers</option><option value="needs_review" ${d.review==='needs_review'?'selected':''}>Needs review</option></select></label>
   <label>Rows per page<select form="supplier-directory-filter" name="page_size" data-directory-page-size ${disabled}>${[25,50,100].map(n=>`<option value="${n}" ${pageSize===n?'selected':''}>${n}</option>`).join('')}</select></label>
   <button form="supplier-directory-filter" type="submit" ${disabled}>Apply filters</button>
   ${canWrite(principal)?`<button type="button" data-directory-action="new" ${disabled}>Add supplier</button>`:''}
 </div>
 ${d.error||(!d.loading&&d.loaded&&!valid)?`<div role="alert" class="directory-error"><p>${e(d.error||'Supplier totals are unavailable.')}</p><button data-directory-action="load">Retry</button></div>`:!ready?'<p role="status">Loading suppliers…</p>':d.editing?editForm(d,d.dataClass):`
 <div class="supplier-list-layout ${d.selected?'has-detail':''}"><section class="supplier-directory-list" aria-label="Saved suppliers"><header><strong>${e(d.query?`${d.total} search ${d.total===1?'match':'matches'}`:d.review==='needs_review'?'Suppliers marked Needs review':'All suppliers')}</strong><span>${d.total?`${d.offset+1}–${Math.min(d.offset+d.items.length,d.total)} of ${d.total}`:'No matches'}</span></header>
 <div class="supplier-table-scroll workstreams-scroll" tabindex="0" role="region" aria-label="Scrollable supplier register"><table class="workstreams-table" aria-label="Saved suppliers"><colgroup>${Array.from({length:8},()=>'<col>').join('')}</colgroup><thead><tr>${sortHeading('number','Supplier number')}${sortHeading('name','Supplier name')}${sortHeading('categories','Categories')}${sortHeading('city','City')}${sortHeading('country','Country')}${sortHeading('website','Website')}${sortHeading('review','Review status')}<th scope="col"><span class="centre-sr-only">Open</span></th></tr></thead>${empty ? `<tbody><tr><td class="workstreams-empty" colspan="8"><div class="supplier-empty"><h3>${count===0?'No saved suppliers yet':'No suppliers match this search'}</h3><p>${count===0?'Add a supplier when you have one to record.':'Your saved suppliers remain in the directory. Change or clear the search and review filter.'}</p>${count?'<button data-directory-action="clear">Clear search</button>':''}</div></td></tr></tbody>` : workstreamGroup({label: d.review === 'needs_review' ? 'Needs review' : 'Saved suppliers', tone: d.review === 'needs_review' ? 'attention' : 'recorded', columns: 8, rows: d.items.map((r,index)=>`<tr class="workstreams-row" data-selected="${r.id===d.selected?.id}"><td class="supplier-number" title="${e(r.supplier_number||r.reference)}">${e(r.supplier_number||r.reference)}</td><td title="${e(title(r))}"><div class="supplier-row-name">${r.permission_resolved===false||r.unresolved?.length?'<span class="supplier-row-warning" role="img" aria-label="References or access need review" title="References or access need review">!</span>':''}${r.superseded?'<span class="supplier-row-warning" title="Replaced record · excluded from research">Replaced</span>':''}<button class="workstreams-name" type="button" data-directory-action="inspect" data-id="${e(r.id)}" title="${e(title(r))}">${e(title(r))}</button>${!r.private_to_you&&r.access_scope?`<small>${e(r.access_scope)}</small>`:''}</div></td><td title="${e(categories(r).join('; '))}"><ul class="supplier-categories">${categories(r).map(c=>`<li>${e(c)}</li>`).join('')}</ul></td><td title="${e(r.fields.City||'Not recorded')}">${e(r.fields.City||'Not recorded')}</td><td title="${e(r.fields.Country||'Not recorded')}">${e(r.fields.Country||'Not recorded')}</td><td class="supplier-website" title="${e(r.fields.Website||'Not recorded')}">${e(r.fields.Website||'Not recorded')}</td><td><span class="workstreams-state" data-attention="${r.fields['Relationship Status']==='Needs review'}" aria-hidden="true"></span><span class="supplier-review" data-needs-review="${r.fields['Relationship Status']==='Needs review'}">${e(r.fields['Relationship Status']||'Not recorded')}</span></td><td class="supplier-row-open">${workstreamRowMenu({id: `supplier-row-menu-${index}`, name: title(r), action: `data-directory-action="inspect" data-id="${e(r.id)}"`, label: 'Review supplier', description: `supplier-preview-${r.id}`})}<span class="supplier-row-preview" id="supplier-preview-${e(r.id)}" role="tooltip">${e(preview(r))}</span></td></tr>`)})}</table></div>
 <footer><span>${d.total?`Page ${Math.floor(d.offset/pageSize)+1} of ${Math.ceil(d.total/pageSize)}`:'Search complete'}</span><div><button data-directory-action="previous" ${!d.offset?'disabled':''}>Previous</button><button data-directory-action="next" ${d.next_offset==null?'disabled':''}>Next ${pageSize}</button></div></footer></section>${supplierDetails(d,principal,cases,d.dataClass)}</div>`}
 </section>`;
}
