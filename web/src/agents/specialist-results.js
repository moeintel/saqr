import {reviewSummary,reviewPanel,readStep} from './condition-review.js';
import {escapeHtml as e} from '../comparisons/table.js';
import {currentDecision,decisionPack,recordedPdf,refreshSteps,refreshTarget} from './recommendation-pack.js';
import {evaluationDashboard,savedReport,supplierResults} from './nlp-results.js';
import {assertReady,checkPair,latestPair,quoteReport,reviewPair,savePair,savedDocuments,validateFiles} from './quote-pair.js';

import {suggestIssuer,goal,canConfirm,reviewBrief,confirmRates} from './quote-brief.js';

import {libraryHeader,showLibrary,canReadPdfPair} from './pack-library.js';
import {resultHeader,selectedRun,historyTable,otherCases} from './result-history.js';
const supplier=(data,id)=>data.suppliers.find(s=>s.id===id)?.name||'Supplier';
const fileList=(docs,data)=>`<ul class="nlp-files">${docs.map(d=>`<li>${e(d.filename)} · ${e(d.supplier_id?supplier(data,d.supplier_id):'Case document')}</li>`).join('')}</ul>`;
const action=(label)=>`<button type="submit" class="nlp-primary">${label}</button>`;
const err=message=>`<p role="alert" class="nlp-warn">${e(message)}</p>`;
const reviewMethod=`<label>Review method<select name="method"><option value="deterministic">Local prices and terms · no AI call</option>
  <option value="ai">AI-assisted review · two requests, charges may apply</option></select></label>
  <p class="nlp-note">Local rules check printed totals, price tables and labelled service rates. Other wording can need review. Each AI review needs current source permission and case allowance, and may include separate question checks.</p>
  <label hidden data-cost><input type="checkbox" name="cost"> I want two AI-assisted reviews under the existing case limits.</label>`;

function ownerFields(files,data) {
  const options=(data?.suppliers||[]).map(s=>`<option value="${e(s.id)}">${e(s.name)}${s.website?' · '+e(s.website):''}</option>`).join('');
  return files.map((f,i)=>`<fieldset><legend>${i+1} · ${e(f.name)}</legend>
    ${options?`<label>Supplier<select name="id${i}" data-owner> <option value="">Add a supplier</option>${options}</select></label>`:''}
    <label>Supplier name<input name="name${i}" autocomplete="off" required minlength="2" maxlength="180"></label></fieldset>`).join('');
}

function owners(values,data) {
  const pair=[0,1].map(i=>{
    const id=values.get('id'+i);
    if(id) {
      const row=data?.suppliers.find(s=>s.id===id);
      if(!row)throw Error('Choose a current supplier.');
      return row;
    }
    const name=values.get('name'+i).trim();
    if(name.length<2)throw Error('Enter each supplier’s name.');
    const matches=(data?.suppliers||[]).filter(s=>s.name.toLowerCase()===name.toLowerCase());
    if(matches.length)throw Error('Choose the existing supplier from the list to confirm its identity.');
    return {name};
  });
  if(pair[0].name.toLowerCase()===pair[1].name.toLowerCase() && !(pair[0].id && pair[1].id && pair[0].id!==pair[1].id))
    throw Error('Choose two different suppliers. Use Review an offer for a revision.');
  return pair;
}

export function bindSpecialistResults({api,state,openCase,otherEdits,showError,setGoalBusy,openReview}) {
  const dialog=document.getElementById('specialist-results');
  let page,record,plan,rateCheck,busy=false,readVersion=0;
  const current=()=>state.page==='case'?state.current:null;
  function display(heading,body) {
    dialog.innerHTML=`<header><div><span class="nlp-label">${page?.stage==='research'?'Supplier':'Commercial'} Intelligence</span>
      <h2 id="specialist-results-title">${e(heading)}</h2></div><button type="button" data-close-results>Close ×</button></header>
      <div class="nlp-body">${body}</div>`;
    if(!dialog.open)dialog.showModal();
    dialog.scrollTop=0;
  }
  const packTabs=['pack','review','language','dashboard','evidence'];
  function resultsArea(stage,tab){
    if(tab!=='dashboard')return '<div class="nlp-result" aria-live="polite"></div>';
    const run=selectedRun(page.data,stage,page.runId);
    return evaluationDashboard(stage==='research',!!run,stage==='comparison' && !!(run||page.data?.latest_decision_package));
  }
  function report(tab) {
    const {stage,data}=page;
    readVersion++;
    rateCheck=null;
    if(tab==='decision')tab='pack';
    if(!['history','search','quotes'].includes(tab))page.returnTab=tab;
    const changeArea=tab==='dashboard' || page.tab==='dashboard';
    const reuse=page.verified && packTabs.includes(page.tab) && packTabs.includes(tab) &&
      page.verified.runId===selectedRun(data,'comparison',page.runId)?.id;
    page.tab=tab;
    if(reuse){
      if(changeArea){
        dialog.querySelector('.nlp-body').innerHTML=resultsArea(stage,tab);
        dialog.scrollTop=0;
      }
      showPair(data,dialog.querySelector('.nlp-result'),tab);
      return;
    }
    dialog.innerHTML=resultHeader(page)+'<div class="nlp-body">'+resultsArea(stage,tab)+'</div>';
    if(!dialog.open)dialog.showModal();
    dialog.scrollTop=0;
    const body=dialog.querySelector('.nlp-result');
    if(tab==='history')showHistory(data,stage,body);
    else if(tab==='dashboard' && !data)body.innerHTML=stage==='research'?
      '<p>Open a search from <strong>Saved runs</strong> to inspect its sources and rankings.</p>':
      '<p>Open a comparison from <strong>All packs</strong> to inspect its extraction and review results.</p>';
    else if(tab==='current' || (tab==='dashboard' && stage==='research'))showSearch(data,body);
    else if(tab==='search'||tab==='quotes')body.innerHTML=savedReport(tab);
    else showPair(data,body,tab);
  }
  async function showHistory(data,stage,body){
    const version=++readVersion;
    body.textContent='Checking access to saved runs…';
    try{
      const [fresh,cases]=await Promise.all([data?api.getCase(data.id):null,api.listCases()]);
      if(!dialog.open||version!==readVersion||!body.isConnected||fresh?.id!==current()?.id)return;
      page.data=fresh;
      const selected=selectedRun(fresh,stage,page.runId);
      body.innerHTML=historyTable(fresh,stage,selected?.id)+otherCases(cases,fresh,stage);
    }catch(error){if(body.isConnected&&version===readVersion)body.innerHTML=err(error.message);}
  }
  async function showSearch(data,body) {
    if(!data){body.innerHTML=supplierResults(null);return;}
    const version=++readVersion;
    body.textContent='Checking the current search and access…';
    try{
      const fresh=await api.getCase(data.id);
      if(!dialog.open||!body.isConnected||version!==readVersion)return;
      if(fresh.id!==data.id || current()?.id!==fresh.id)throw Error('The current case changed.');
      page.searchHtml=supplierResults(fresh,page.runId,page.tab==='dashboard');
      body.innerHTML=page.searchHtml;
    }catch(error){if(body.isConnected&&version===readVersion)body.innerHTML=err(error.message);}
  }
  async function showPair(data,body,tab) {
    rateCheck=null;
    const version=++readVersion;
    const run=selectedRun(data,'comparison',page.runId);
    const pair=run?.rows||[];
    const historical=!!run && run.id!==selectedRun(data,'comparison')?.id;
    const owner=page, epoch=state.openEpoch;
    const active=()=>dialog.open && body.isConnected && version===readVersion &&
      owner===page && epoch===state.openEpoch && state.session?.authenticated && current()?.id===data.id;
    const saved=owner.verified;
    if(saved && saved.runId===run?.id && saved.epoch===epoch && saved.historical===historical &&
       current()?.context_fingerprint===saved.fresh.context_fingerprint &&
       saved.checked.every((a,i)=>a.id===pair[i]?.id && a.request_key===pair[i]?.request_key)){
      body.inert=true;
      const slow=setTimeout(()=>{if(active())body.textContent='Checking saved results…';},220);
      try{
        const [a,b]=saved.checked;
        const reply=await api.readPdfPair(data.id,a.id,b.id,saved.result.pack_version);
        if(!active())return;
        if(reply.unchanged && reply.pack_version===saved.result.pack_version &&
           current().context_fingerprint===saved.fresh.context_fingerprint){
          saved.result.condition_review=reply.condition_review;
          renderPair(saved,body,tab);
          return;
        }
      }catch(error){
        if(active()){owner.verified=null;body.innerHTML=err(error.message);}
        return;
      }finally{
        clearTimeout(slow);
        if(body.isConnected && version===readVersion)body.inert=false;
      }
    }
    if(!active())return;
    owner.verified=null;
    body.inert=false;
    if(tab==='dashboard' && !pair.length){
      body.innerHTML='<p>No quote reading for this selection. Open <strong>All packs</strong> to inspect a saved comparison.</p>';return;
    }
    if(!pair.length && !data?.latest_decision_package){
      body.innerHTML='<h3>No comparison selected</h3><p>Attach two quotes in chat or open Saved runs to review an earlier case.</p>';return;
    }
    body.textContent='Checking both originals and the current case…';
    try {
      const fresh=await api.getCase(data.id);
      if(!dialog.open||!body.isConnected||version!==readVersion)return;
      if(current()?.id!==fresh.id || fresh.id!==data.id || current().context_fingerprint!==fresh.context_fingerprint)
        throw Error('The case changed. Reopen the comparison to check the current sources.');
      if(!pair.length && !page.runId){
        body.innerHTML=decisionPack(fresh,currentDecision(fresh));return;
      }
      const latest=selectedRun(fresh,'comparison',run?.id)?.rows||[];
      if(!latest.length || (!historical && run?.id!==selectedRun(fresh,'comparison')?.id))
        throw Error('The selected review changed. Reopen Saved runs.');
      if(latest.length!==pair.length||latest.some((a,i)=>a.id!==pair[i].id))throw Error('A new review is available. Reopen the latest pair.');
      const originals=await Promise.all(latest.map(a=>api.document(data.id,a.document_id)));
      if(!dialog.open||!body.isConnected||version!==readVersion)return;
      if(latest.length===2){
        const docs=latest.map((a,i)=>fresh.documents.find(d=>d.id===a.document_id && d.id===originals[i].id &&
          d.sha256===originals[i].sha256 && d.supplier_id===a.supplier_id && d.supplier_id===originals[i].supplier_id));
        if(docs.some(d=>!d))throw Error('Check the current document selection.');
        checkPair(fresh,docs);
      }
      const decision=!historical && currentDecision(fresh,latest);
      if(decision && tab==='pack'){body.innerHTML=decisionPack(fresh,decision);return;}
      if(decision && latest.some(a=>a.is_stale)){
        // Never use a stale draft. These terms and checks come from the
        // independently refreshed, source-bound case decision.
        const records=latest.map(a=>{
          const row=decision.comparison.find(r=>r.supplier_id===a.supplier_id);
          const q=fresh.quotations.find(q=>q.supplier_id===row.supplier_id && q.revision===row.quote_revision);
          const saved=fresh.agent_analyses.find(x=>x.quotation_id===q.id && x.document_id===a.document_id && x.status==='recorded');
          const rate_review=saved?.model?.fact_method==='quoted_rates_v1' && !saved.body.original_offer?saved.body.rate_review:null;
          return {case_id:fresh.id,supplier_id:a.supplier_id,document_id:a.document_id,status:'recorded',is_stale:decision.is_stale,
            body:{offer:q.commercial,assessment:row.commercial,rate_review,pdf_review:recordedPdf(fresh,q)},model:rate_review?saved.model:{display_name:'Recorded quotation · case review'}};
        });
        body.innerHTML=quoteReport(fresh,records,tab==='language',originals,false,null,tab);
        return;
      }
      if(latest.some(a=>a.is_stale!==false)){
        body.innerHTML=historical?'<p class="nlp-warn">The case changed after this run. The original record is retained. Its figures cannot support a current decision.</p>':refreshSteps(fresh,latest);return;
      }
      if(!dialog.open||!body.isConnected||version!==readVersion)return;
      const pdfPair=canReadPdfPair(fresh,latest);
      if(pdfPair)body.textContent='Checking prices, scope and both original PDFs…';
      let result=null;
      if(pdfPair){
        // One verification in flight even if another tab is selected mid-read.
        if(owner.reading?.runId!==run.id){
          const promise=api.readPdfPair(data.id,latest[0].id,latest[1].id,'open');
          owner.reading={runId:run.id,promise};
        }
        const reading=owner.reading;
        try{result=await reading.promise;}
        finally{if(owner.reading===reading)owner.reading=null;}
      }
      const checked=result?.pair??await Promise.all(pair.map(a=>api.readAnalysis(data.id,a.id)));
      if(!dialog.open||!body.isConnected||version!==readVersion)return;
      if(current()?.id!==data.id || checked.some((a,i)=>a.id!==pair[i].id || a.request_key!==pair[i].request_key || a.context_fingerprint!==current()?.context_fingerprint))
        throw Error('The case changed. Reopen the comparison to check the current sources.');
      if(!active())return;
      const loaded={fresh,checked,originals,result,historical,runId:run.id,epoch};
      if(result?.pack_version && !canConfirm(fresh,checked))owner.verified=loaded;
      renderPair(loaded,body,tab);
    }catch(error){if(body.isConnected&&version===readVersion)body.innerHTML=err(error.message);}
  }
  function renderPair({fresh,checked,originals,result,historical},body,tab){
      const header=dialog.querySelector('[data-pack-tab]');
      if(header)header.dataset.packTab=tab;
      dialog.querySelectorAll('nav [data-report]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.report===(tab==='language'?'dashboard':tab))));
      if(header && header.contains(document.activeElement)){
        header.querySelector('nav [aria-pressed="true"]')?.focus({preventScroll:true});
      }
      dialog.scrollTop=0;
      if(!historical && tab==='pack' && canConfirm(fresh,checked)){
        rateCheck={id:fresh.id,pair:checked,originals,basis:fresh.context_fingerprint,epoch:state.openEpoch};
        body.innerHTML=reviewBrief(checked,originals,fresh);
        return;
      }
      const notice=historical?'<p class="nlp-warn">Earlier run · The saved comparison is read only. The latest review remains unchanged.</p>':'';
      const rebuilt=result?.comparison && !result.saved?'<p class="nlp-note">Reconstructed using current rules and verified originals. No original score was stored.</p>':'';
      if(historical && checked.some(a=>a.is_stale!==false)){
        body.innerHTML=notice+'<p class="nlp-warn">This earlier reading no longer passes the source checks. Its record is preserved. Open the latest pack to review current figures.</p>';return;
      }
      if(historical && !result?.comparison && tab==='pack'){
        body.innerHTML=notice+'<p>Open Offers or NLP Evaluation for the saved review. Only the latest pair can create a decision.</p>';return;
      }
      const back=tab==='language'?'<button class="nlp-back" type="button" data-report="dashboard">← NLP Evaluation</button>':'';
      body.innerHTML=back+notice+rebuilt+quoteReport(fresh,checked,tab==='language',originals,tab==='pack',result?.comparison,tab,result);
      const slot=body.querySelector('[data-condition-slot]');
      if(tab==='language' && result?.pair && slot){
        const rights=fresh.goal_first?.permissions;
        slot.innerHTML=reviewSummary(result.condition_review,checked.map(a=>supplier(fresh,a.supplier_id)),
          rights?.can_control && rights?.can_operate);
        const start=slot.querySelector('[data-condition-review]');
        if(start){start.dataset.first=checked[0].id;start.dataset.second=checked[1].id;}
      }
  }
  async function openEvaluation(button){
    const {data,runId}=page;
    const pair=selectedRun(data,'comparison',runId)?.rows;
    if(pair?.length!==2 || state.busy || busy)return;
    const [first,second]=pair.map(a=>a.id);
    if(first!==button.dataset.first || second!==button.dataset.second)return;
    const version=++readVersion,epoch=state.openEpoch;
    const valid=()=>dialog.open && dialog.isConnected && readVersion===version &&
      state.openEpoch===epoch && current()?.id===data.id && state.session?.authenticated &&
      current().context_fingerprint===data.context_fingerprint;
    page.tab='evaluation';
    display('Condition accuracy','Checking the two original PDFs and saved review…');
    function show(result){
      if(!valid())return;
      const names=pair.map(a=>supplier(data,a.supplier_id));
      display('Condition accuracy',reviewPanel(result,names,data.id));
      for(const form of dialog.querySelectorAll('form[data-evaluation]')){
        form.addEventListener('submit',async event=>{
          event.preventDefault();event.stopPropagation();
          if(busy || state.busy || !valid())return;
          const values=new FormData(form),status=form.querySelector('[data-error]');
          lock(true);
          try{
            status.textContent='Checking the original PDFs and review version…';
            const step=await readStep(values,result,event.submitter?.value);
            if(!valid() || !form.isConnected)return;
            const saved=await api.saveConditions(data.id,{first,second,version:result.version,binding:result.binding,step});
            if(!valid())return;
            if(saved.stage==='scored')report('language');
            else show(saved);
          }catch(error){
            if(valid() && status.isConnected)status.innerHTML=err(error.message);
          }finally{lock(false);}
        });
      }
    }
    try{show(await api.readConditions(data.id,first,second));}
    catch(error){
      if(valid())display('Condition accuracy',err(error.message)+'<button type="button" data-report="language">← Case details</button>');
    }
  }
  function openPacks(){
    const version=++readVersion;
    rateCheck=null;
    page={stage:'comparison',tab:'library',data:current()};
    dialog.innerHTML=libraryHeader+'<div class="nlp-body library-body"></div>';
    if(!dialog.open)dialog.showModal();
    dialog.scrollTop=0;
    dialog.querySelector('input[type=search]').focus();
    showLibrary(dialog,api,()=>dialog.open && version===readVersion && state.session?.authenticated);
  }
  function openPackLocation(params){
    if(dialog.open || !state.session?.authenticated)return;
    if(params.get('packs')==='1' && state.page==='desk' && state.deskAgent==='comparison')return openPacks();
    const runId=params.get('pack'),data=current(),dashboard=params.get('nlp')==='1';
    if(dashboard && !runId){
      const stage=data?.id===params.get('case')?state.tab?.replace(/^agent-/,''):
        state.page==='desk'?state.deskAgent:null;
      if(['comparison','research'].includes(stage))openReport(stage,'dashboard');
      return;
    }
    if(!runId || !data || data.id!==params.get('case') || state.tab!=='agent-comparison')return;
    const run=selectedRun(data,'comparison',runId);
    if(!run?.paired){
      display('Recommendation pack','<p role="alert">This run is unavailable. Open Recommendation packs to check the current list.</p>');
      return;
    }
    page={stage:'comparison',data,runId};
    report(dashboard?'dashboard':run.rows.length===2?'pack':'language');
  }
  function openReport(stage,tab) {
    const data=current();
    page={stage,data};
    report(tab || (stage==='research'?'current':selectedRun(data,stage)?'language':'pack'));
  }
  function reveal(field) {
    const body=field.dataset.reveal==='query'?field.closest('tr').nextElementSibling:field.nextElementSibling;
    body.hidden=!body.hidden;
    field.setAttribute('aria-expanded',String(!body.hidden));
  }
  const guard=()=>{
    if(!dialog.isConnected||!dialog.open || !state.session?.authenticated || record.epoch!==state.openEpoch ||
       record.caseId!==(current()?.id||null))throw Error('The open case changed. Check saved work before continuing.');
  };
  function start(form,saved=false) {
    if(state.busy||dialog.open)return;
    const data=current();
    if(data && otherEdits(form))return showError(Error('Save other edits before comparing quotes.'),form);
    const instruction=(form.elements.description||form.elements.message).value.trim()||'Compare these two supplier quotations.';
    if(instruction.length>4000 || instruction.length<3)return showError(Error('Use 3 to 4,000 characters for your comparison request.'),form);
    const files=[...form.elements.files.files];
    if(!saved && files.length!==2)return showError(Error('Attach two files together, one per supplier.'),form);
    const options=savedDocuments(data).map(d=>`<option value="${e(d.id)}">${e(supplier(data,d.supplier_id))} · ${e(d.filename)}</option>`).join('');
    record={form,saved,files,instruction,caseId:data?.id||null,epoch:state.openEpoch,key:'pair-'+crypto.randomUUID()};
    page={stage:'comparison',data};
    display('Compare two quotes',`<form data-pair-step="${saved?'saved':'upload'}">
      <blockquote>${e(instruction)}</blockquote>
      ${saved?`<p>Choose two selected documents from different suppliers. Each starts a new review.</p>
        ${[0,1].map(i=>`<label>Quote ${i+1}<select name="doc${i}" required><option value="">Choose a document</option>${options}</select></label>`).join('')}${reviewMethod}`:
      `<p>Enter each supplier’s name as printed on its quote. ${data?'Both will be added to this case.':'Saqr will save one new case for this request.'}</p>
        <div class="nlp-owners">${ownerFields(files,data)}</div><div data-brief-option></div><p class="nlp-note">Up to 25 MB per file. Saving the originals makes no AI request.</p>`}
      <div data-error></div>${action(saved?'Compare saved quotes':'Save both documents')}</form>`);
    if(!saved && !data){
      const picker=dialog.querySelector('[data-pair-step="upload"]');
      Promise.all(files.map(suggestIssuer)).then(hints=>{
        if(!picker?.isConnected || busy)return;
        hints.forEach((hint,i)=>{
          const field=picker.elements['name'+i];
          if(hint && !field.value)field.value=hint.name;
        });
        if(hints.every(h=>h?.r6))picker.querySelector('[data-brief-option]').innerHTML=
          `<label><input name="classroom" type="checkbox"> Use the R6 Scholar classroom brief</label>
          <p class="nlp-note">${e(goal)} Review both offers before confirming the comparison.</p>`;
      }).catch(()=>{}); // An unreadable header leaves the manual issuer fields available.
    }
  }
  function lock(value) {
    busy=value;state.busy=value;
    if(!value && current()?.goal_first)setGoalBusy(false);
    if(dialog.isConnected)dialog.querySelectorAll('button,form').forEach(el=>el.inert=value);
  }
  async function moveToCase(id) {
    const {form}=record;
    form.reset();
    if(form.elements.files)form.elements.files.firstQuote=null;
    delete form.dataset.unsaved;
    delete state.agentStartDrafts.comparison;
    state.dirty=false;
    await openCase(id,'agent-comparison',false);
    if(current()?.id!==id) throw Error('Open the saved case to review the results.');
    record.epoch=state.openEpoch;
    record.caseId=id;
    page.data=current();
  }
  async function upload(values,status) {
    const {files,key,instruction}=record;
    const pairOwners=owners(values,current());
    await validateFiles(files);
    guard();
    status.textContent='Saving both sources in one case…';
    const data=current() ? await api.getCase(record.caseId) : await api.createSourcing({
      goal:values.has('classroom')?goal:instruction,entry_capability:'comparison',entry_intent:'specialist_task',
      request_key:key+(values.has('classroom')?'-r6-case':files.every(f=>/\.pdf$/i.test(f.name))?'-pdf-case':'-case'),
      has_initial_attachments:false,initial_attachment_count:0
    });
    record.savedId=data.id;
    guard();
    const saved=await savePair(api,data,files,pairOwners,key,guard);
    plan={...saved,key,instruction};
    guard();
    await moveToCase(data.id);
    const docs=saved.documents.map(x=>saved.fresh.documents.find(d=>d.id===x.id&&d.sha256===x.sha256));
    if(docs.some(x=>!x))throw Error('Review the current selection. A document has changed.');
    const excluded=[...saved.skipped.map(x=>saved.fresh.documents.find(d=>d.id===x.id)?.filename||x.id),...saved.failed];
    display('Confirm the selected documents',`<form data-pair-step="review">
      <p>${docs.length} documents selected. The two new quotes will be reviewed separately under the same request.</p>
      ${fileList(docs,saved.fresh)}
      ${excluded.length?`<label><input type="checkbox" required> Continue without previously skipped or failed files · ${excluded.map(e).join(' · ')}</label>`:''}
      ${reviewMethod}<div data-error></div>${action('Use these documents &amp; compare')}</form>`);
  }
  async function compare(values,status) {
    const data=current(),{key,instruction}=record;
    if(record.saved) {
      const docs=savedDocuments(data);
      const pair=[0,1].map(i=>docs.find(d=>d.id===values.get('doc'+i)));
      if(pair.some(d=>!d))throw Error('Choose both saved quotes.');
      checkPair(data,pair);
      plan={fresh:data,pair,key,instruction};
    }
    const method=values.get('method');
    if(method==='ai'&&!values.get('cost'))throw Error('Confirm the two AI reviews before continuing.');
    record.started=true;
    status.textContent='Checking the selected documents…';
    await reviewPair(api,plan,method,guard,message=>{status.textContent=message;});
    guard();
    await moveToCase(data.id);
    const pair=latestPair(current());
    if(pair.length!==2||pair.some((a,i)=>a.request_key!==key+'-'+i))throw Error('Check the saved reviews. The full pair is unavailable.');
    report('pack');
  }
  async function goToReview(view,analysisId) {
    const id=page.data.id;
    dialog.close();
    if(state.tab!==view)await openCase(id,view);
    if(analysisId && current()?.id===id && state.tab===view)openReview('review-'+analysisId);
  }
  async function refreshDraft(button) {
    const id=page.data.id, epoch=state.openEpoch;
    const message=dialog.querySelector('[data-error]');
    const valid=()=>dialog.open && dialog.isConnected && current()?.id===id &&
      state.openEpoch===epoch && state.session?.authenticated;
    if(!valid() || state.busy)return;
    if(state.dirty){message.innerHTML=err('Save your other edits before refreshing the remaining draft.');return;}
    lock(true);
    try {
      const fresh=await api.getCase(id);
      if(!valid()||fresh.context_fingerprint!==page.data.context_fingerprint)throw Error('Case changed. Reopen the pack.');
      const pair=latestPair(fresh);
      const target=refreshTarget(fresh,pair);
      if(!target || target.id!==button.dataset.refreshDraft)throw Error('Check the latest draft before refreshing.');
      const docs=pair.map(a=>savedDocuments(fresh).find(d=>d.id===a.document_id && d.supplier_id===a.supplier_id));
      if(!docs.every(Boolean))throw Error('Check the selected documents.');
      checkPair(fresh,docs);
      message.textContent='Reviewing the remaining document with local table rules…';
      const draft=await api.analyseAgent(id,'comparison',{supplier_id:target.supplier_id,document_id:target.document_id,
        instruction:'Check this remaining quotation against the current case.',method:'deterministic',request_key:'review-'+crypto.randomUUID()});
      if(!valid())return;
      dialog.close();
      await openCase(id,'agent-comparison',false);
      if(current()?.id===id && state.tab==='agent-comparison')openReview('review-'+draft.id);
    } catch(error) {
      if(message?.isConnected){message.innerHTML=err(error.message+' Check saved work before retrying.');button.hidden=true;}
      else showError(error);
    } finally {lock(false);}
  }
  dialog.addEventListener('change',event=>{
    const field=event.target;
    if(field.hasAttribute('data-owner')){
      const name=field.closest('fieldset').querySelector('input');
      name.required=!field.value;name.closest('label').hidden=Boolean(field.value);
    }
    if(field.name==='method'){
      const label=dialog.querySelector('[data-cost]');
      label.hidden=field.value!=='ai';label.querySelector('input').checked=false;
    }
  });
  dialog.addEventListener('submit',async event=>{
    event.preventDefault();
    if(busy || state.busy)return;
    const form=event.target,values=new FormData(form),status=form.querySelector('[data-error]');
    lock(true);
    if(form.dataset.pairStep==='confirm-rates'){
      const review=rateCheck;
      const valid=()=>{
        if(!review||review!==rateCheck||!values.has('reviewed')||!dialog.open||!form.isConnected||
          !state.session?.authenticated||current()?.id!==review.id||state.openEpoch!==review.epoch)throw Error('The reviewed case changed.');
      };
      try {
        await confirmRates(api,review,valid,text=>{status.textContent=text;});
        valid();
        await openCase(review.id,'agent-comparison',false);
        if(current()?.id===review.id && dialog.open)openReport('comparison','pack');
      }catch(error){
        if(form.isConnected){
          form.querySelector('button').hidden=true;
          status.innerHTML=err(error.message+' Check saved work before continuing. No request was retried.');
        }else showError(error);
      }finally{lock(false);}
      return;
    }
    try {
      guard();
      if(form.dataset.pairStep==='upload')await upload(values,status);
      else await compare(values,status);
    }catch(error) {
      if(!dialog.isConnected || !dialog.open)return;
      if(!record.savedId && !record.started){status.innerHTML=err(error.message);return;}
      const id=record.savedId||record.caseId;
      try {guard();await moveToCase(id);}catch{ /* Never retry a write or redirect after navigation. */ }
      if(dialog.isConnected && dialog.open)display('Review interrupted',err(error.message)+
        '<p>Check the documents and reviews saved in the case. No automatic retry was made. Close this window to finish a pending selection or review the case limits.</p>');
    }finally{lock(false);}
  });
  dialog.addEventListener('cancel',event=>{if(busy)event.preventDefault();});
  dialog.addEventListener('close',()=>{dialog.replaceChildren();page=record=plan=rateCheck=null;readVersion++;});
  dialog.addEventListener('click',event=>{
    const button=event.target.closest('button');
    if(!button||busy)return;
    if(button.hasAttribute('data-close-results'))dialog.close();
    else if(button.hasAttribute('data-open-packs'))openPacks();
    else if(button.hasAttribute('data-reveal'))reveal(button);
    else if(button.hasAttribute('data-condition-review'))openEvaluation(button);
    else if(button.dataset.refreshDraft)refreshDraft(button);
    else if(button.dataset.packView)goToReview(button.dataset.packView,button.dataset.reviewId).catch(showError);
    else if(button.dataset.openRun){
      const run=selectedRun(page.data,page.stage,button.dataset.openRun);
      if(!run)return;
      page.runId=run.id;
      report(page.returnTab==='dashboard'?'dashboard':page.stage==='research'?'current':run.paired?'pack':'language');
      dialog.querySelector('nav [aria-pressed="true"]')?.focus();
    }else if(button.dataset.report){
      report(button.dataset.report);
      if(!dialog.querySelector('.nlp-result')?.inert)
        (dialog.querySelector('nav [aria-pressed="true"]')||dialog.querySelector('[data-close-results]'))?.focus();
    }
  });
  document.addEventListener('click',event=>{
    const button=event.target.closest('[data-open-packs],[data-nlp-results],[data-quote-compare],[data-quote-open],[data-quote-saved],[data-quote-clear],[data-decision-rows]');
    if(!button || dialog.open)return;
    event.stopPropagation();
    if(button.hasAttribute('data-open-packs'))return openPacks();
    if(button.hasAttribute('data-decision-rows'))return reveal(button);
    if(button.hasAttribute('data-quote-clear')){
      const input=button.form.elements.files;
      input.value='';input.dispatchEvent(new Event('change',{bubbles:true}));return;
    }
    if(button.dataset.nlpResults)openReport(button.dataset.nlpResults,'dashboard');
    else if(button.hasAttribute('data-quote-open'))openReport('comparison',button.dataset.quoteOpen||'pack');
    else start(button.form,button.hasAttribute('data-quote-saved'));
  },true);
  // Keep attached documents out of both generic chat transports, including Enter.
  document.addEventListener('submit',event=>{
    const form=event.target;
    const field=form.querySelector('[data-quote-files]');
    if(!field?.files.length)return;
    if(field.hasAttribute('data-task-files') && field.files.length!==2 && event.submitter?.value==='case')return;
    event.preventDefault();event.stopPropagation();start(form);
  },true);
  document.addEventListener('change',event=>{
    const field=event.target;
    if(!field.matches('[data-quote-files]'))return;
    if(field.files.length===1 && field.firstQuote) {
      const transfer=new DataTransfer();
      transfer.items.add(field.firstQuote);transfer.items.add(field.files[0]);field.files=transfer.files;
    }
    field.firstQuote=field.files.length===1?field.files[0]:null;
    syncQuoteFiles(field);
  },true);
  const refresh=(fresh=current())=>{
    if(!dialog.open || !page || busy)return;
    if(page.data?.id!==fresh?.id){dialog.close();return;}
    if(page.tab==='evaluation' && page.data.context_fingerprint!==fresh.context_fingerprint){
      dialog.close();return;
    }
    if(page.data===fresh)return;
    if(page.tab==='library')return openPacks();
    page.data=fresh;
    const head=dialog.querySelector('.pack-head');
    if(head)head.outerHTML=resultHeader(page);
    if(page.tab==='current' || (page.tab==='dashboard' && page.stage==='research')){
      readVersion++;
      const html=supplierResults(fresh,page.runId,page.tab==='dashboard');
      if(html!==page.searchHtml)dialog.querySelector('.nlp-result').innerHTML=html;
      page.searchHtml=html;
    }
    else if(page.tab==='history')showHistory(fresh,page.stage,dialog.querySelector('.nlp-result'));
    else if(packTabs.includes(page.tab))showPair(page.data,dialog.querySelector('.nlp-result'),page.tab);
  };
  return Object.assign(refresh,{openPackLocation});
}

export function syncQuoteFiles(input) {
  const form=input.form;
  const files=[...input.files];
  form.querySelector('[data-agent-files]').textContent=(files.length===1?'Attach the second quote · ':files.length>2?'Choose only two files · ':'')+files.map(f=>f.name).join(' · ');
  form.querySelector('[data-quote-clear]').hidden=!files.length;
  form.querySelector('[data-quote-compare]').hidden=files.length!==2;
  const saved=form.querySelector('[data-quote-saved]');
  if(saved)saved.hidden=files.length>0;
  const task=form.querySelector('button[value="case"]');
  if(task)task.hidden=files.length===2 || (files.length>0&&!input.hasAttribute('data-task-files'));
  const note=form.querySelector('[data-chat-note]');
  if(note)note.hidden=files.length>0;
  const send=form.querySelector('.chat-send');
  if(send){
    if(!send.dataset.originalLabel){
      send.dataset.originalLabel=send.getAttribute('aria-label');
      send.dataset.originalDisabled=String(send.disabled);
      send.dataset.originalTitle=send.title;
    }
    const ready=files.length===2 && !form.querySelector('textarea').disabled;
    send.disabled=!ready && send.dataset.originalDisabled==='true';
    send.setAttribute('aria-label',files.length?'Review attached quotes':send.dataset.originalLabel);
    send.title=files.length?send.getAttribute('aria-label'):send.dataset.originalTitle;
  }
}
