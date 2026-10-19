import {escapeHtml as e} from './comparisons/table.js?v=20261009-integration-repairs';

export const directoryDefaults=()=>({kind:'Suppliers',query:'',offset:0,items:[],loaded:false,editing:null,notice:'',error:'',template:null,history:null});
const title=r=>r.fields['Supplier Name']||r.fields.Title||r.fields['Source Title']||r.fields.Statement||r.fields['Item or Service']||r.reference;
const canWrite=p=>(p?.roles||[]).some(r=>['buyer','operator','data_owner'].includes(r));
const value=(v)=>e(v??'');
export function directoryPayload(form,old,kind,dataClass){
  const fields={};
  for(const input of form.querySelectorAll('[data-directory-field]'))fields[input.dataset.directoryField]=input.value===''?null:input.value;
  const references=Object.fromEntries(Object.entries(old?.references||{}).filter(([k])=>old.fields[k]===fields[k]));
  return {kind,fields,data_label:dataClass==='fixture'?'development_fixture':'user_supplied',expected_version:old?.version||0,references,
    principal_ids:(form.elements.namedItem('directory_principals').value||'').split(/[;,\n]/).map(x=>x.trim()).filter(Boolean),
    case_id:form.elements.namedItem('directory_case').value||null,
    source_evidence_id:form.elements.namedItem('directory_evidence').value||null,
    source_quotation_id:form.elements.namedItem('directory_quotation').value||null};
}
function fieldInput(f,fields,index){
  const id=`directory-field-${index}`,v=fields[f.name]??'';
  const help=`${f.meaning}${f.type==='money'?' Enter a decimal amount without currency symbols.':''}`;
  const common=`id="${id}" data-directory-field="${e(f.name)}" ${f.core?'required':''} aria-describedby="${id}-help"`;
  const control=f.choices?`<select ${common}><option value="">Not recorded</option>${f.choices.map(c=>`<option ${v===c?'selected':''}>${e(c)}</option>`).join('')}</select>`
    :f.width>=39?`<textarea ${common} rows="2">${value(v)}</textarea>`
    :`<input ${common} type="${f.type==='date'?'date':'text'}" ${['money','number'].includes(f.type)?'inputmode="decimal"':''} value="${value(v)}" ${index===0&&fields[f.name]?'readonly':''}>`;
  return `<label class="directory-field" for="${id}"><span>${e(f.name)}${f.core?' *':''} <span tabindex="0" class="directory-help" aria-label="${e(help)}" title="${e(help)}">ⓘ<span id="${id}-help" role="tooltip">${e(help)}</span></span></span>${control}</label>`;
}
function editForm(d,dataClass){
 const sheet=d.template?.sheets.find(s=>s.name===d.kind);if(!sheet)return '';
 const r=d.editing?.id?d.editing:null,fields=r?.fields||{};
 const core=sheet.fields.filter(f=>f.core||['Access Scope','Allowed Users or Groups'].includes(f.name));
 const rest=sheet.fields.filter(f=>!core.includes(f));
 return `<form data-directory-form><header><div><h3>${r?'Edit':'New'} ${e(d.kind)} record</h3><p>${e(sheet.grain)} · ${dataClass==='fixture'?'FICTIONAL FIXTURE':'Recorded data'}${r?` · Version ${r.version}`:''}</p></div><button type="button" data-directory-action="cancel">Close editor</button></header>
 <div class="directory-fields">${core.map(f=>fieldInput(f,fields,sheet.fields.indexOf(f))).join('')}</div>
 <details><summary>All other template fields (${rest.length})</summary><div class="directory-fields">${rest.map(f=>fieldInput(f,fields,sheet.fields.indexOf(f))).join('')}</div></details>
 <details><summary>Access and original case links</summary><div class="directory-fields"><label>Principal IDs for access grants<input name="directory_principals" value="${value(r?.principal_ids?.join('; '))}" placeholder="Existing principal IDs; separated by semicolons"></label><label>Case ID or PR reference<input name="directory_case" value="${value(r?.case_id)}"></label><label>Original case evidence ID<input name="directory_evidence" value="${value(r?.source_evidence_id)}" ${d.kind==='Evidence'?'':'disabled'}></label><label>Original quotation ID<input name="directory_quotation" value="${value(r?.source_quotation_id)}" ${d.kind==='Offers'?'':'disabled'}></label></div></details>
 <p class="directory-note">Blank means unknown. Sharing needs resolved access. Directory checks and relationship labels never qualify a supplier for a case.</p><button type="submit" class="button">Save record</button></form>`;
}
export function renderDirectory(d=directoryDefaults(),{dataClass='recorded',principal,cases=[]}={}){
 const own=r=>r.owner_id===principal?.id&&canWrite(principal);
 return `<section class="internal-directory" aria-label="Internal supplier directory"><header><div><span class="eyebrow">PRIVATE WORKSPACE RECORDS · ${dataClass==='fixture'?'FICTIONAL FIXTURES':'RECORDED DATA'}</span><h2>Internal supplier directory &amp; reusable knowledge</h2></div>${!d.loaded?'<button type="button" data-directory-action="load">Open directory</button>':''}</header>
 ${d.error?`<p role="alert" class="directory-error">${e(d.error)}</p>`:''}${d.notice?`<p role="status">${e(d.notice)}</p>`:''}
 ${d.loaded?`<form class="directory-filter" data-directory-filter><label>Record type<select name="kind" ${d.editing?'disabled':''}>${d.template.sheets.map(s=>`<option ${s.name===d.kind?'selected':''}>${e(s.name)}</option>`).join('')}</select></label><label>Find a saved record<input name="query" value="${e(d.query)}" ${d.editing?'disabled':''}></label><button ${d.editing?'disabled':''}>Find</button>${canWrite(principal)?`<button type="button" data-directory-action="new" ${d.editing?'disabled':''}>New record</button>`:''}</form>
 ${d.editing?editForm(d,dataClass):`<div class="directory-records">${d.items.map(r=>`<article><div><strong>${e(title(r))}</strong><small>${e(r.reference)} · v${r.version} · ${e(r.access_scope)}${r.superseded?' · Superseded for research':''}${r.permission_resolved===false||r.unresolved.length?' · Needs reference/access review':''}</small></div><div><button data-directory-action="inspect" data-id="${e(r.id)}">Inspect</button>${own(r)?`<button data-directory-action="edit" data-id="${e(r.id)}">Edit</button><button data-directory-action="history" data-id="${e(r.id)}">Versions</button><button data-directory-action="archive" data-id="${e(r.id)}">Archive</button>`:''}</div></article>`).join('')||'<p>No permitted records in this view.</p>'}</div>${d.offset?'<button data-directory-action="previous">Previous 50</button>':''}${d.next_offset!=null?'<button data-directory-action="next">Next 50</button>':''}`}
 ${d.selected&&!d.editing?`<details open><summary>${e(title(d.selected))} · saved fields</summary><p class="directory-note">Saved owner: ${e(d.selected.owner_id)} · Version ${d.selected.version} · ${e(d.selected.access_scope)}</p>${d.selected.origin_case_id?`<button type="button" data-case="${e(d.selected.origin_case_id)}" ${d.selected.source_evidence_id?`data-evidence="${e(d.selected.source_evidence_id)}"`:`data-quotation="${e(d.selected.source_quotation_id)}" data-supplier="${e(d.selected.origin_supplier_id)}"`}>Open original ${d.selected.source_evidence_id?'case evidence':'quotation'}</button>`:''}<dl class="directory-detail">${Object.entries(d.selected.fields).map(([k,v])=>`<div><dt>${e(k)}</dt><dd>${e(v??'Not recorded')}</dd></div>`).join('')}</dl>${d.selected.superseded?'<p role="status">This record was replaced. It remains inspectable and is excluded from research; archiving its replacement does not restore it.</p>':''}${d.selected.unresolved.length?`<p role="status">Unresolved: ${e(d.selected.unresolved.join('; '))}</p>`:''}${d.selected.kind==='Suppliers'&&canWrite(principal)?`<form data-directory-link><label>Link this identity to a case<select name="case_id" required><option value="">Choose an accessible case</option>${cases.filter(c=>(c.data_label==='development_fixture')===(dataClass==='fixture')).map(c=>`<option value="${e(c.id)}">${e(c.title)}</option>`).join('')}</select></label><label><input type="checkbox" name="identity_reviewed" required> I reviewed the current company name and website. Qualification remains a separate case decision.</label><button>Link reviewed identity</button></form>`:''}</details>`:''}
 ${d.history?`<details open><summary>Retained version history</summary>${d.history.map(h=>`<details><summary>Version ${h.version} · ${e(h.created_at)}</summary><pre>${e(JSON.stringify(h.snapshot,null,2))}</pre></details>`).join('')}</details>`:''}`:''}
 </section>`;
}
