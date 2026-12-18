import {escapeHtml as e} from '../comparisons/table.js';
import {resultTable} from './nlp-results.js';
import {source,quoteMetrics} from './recommendation-pack.js';

const percent=v=>v==null?'N/A':(v*100).toFixed(1)+'%';
const stages={new:'Awaiting two independent reviews',labels:'Resolve the proposed conditions',
  reference:'Reference locked',matching:'Matching in progress',scored:'Human review complete'};
const guide='<p class="nlp-note">Retrospective condition review · Reviewers attest to independence. The reference labels measure condition extraction independently of supplier ranking.</p>';
const clause=c=>`<strong>${e(c.kind)}</strong> · ${e(c.text)}${c.percent!=null?' · '+e(c.percent)+'%':''}${c.trigger?' · '+e(c.trigger):''} ${source(c.source)}`;
const row=(title,s)=>[e(title),s.tp,s.fp,s.fn,percent(s.precision),percent(s.recall),'<strong>'+percent(s.f1)+'</strong>'];
const columns=['Supplier','Correct (TP)','Extra (FP)','Missed (FN)','Precision','Recall','F1'];

function accuracy(scores,names){
  const {suppliers,combined,errors,critical_false,citation_errors,empty_reference_claims}=scores;
  return resultTable('Condition accuracy',columns,[...suppliers.map((s,i)=>row(names[i],s)),row('Both quotes',combined)])+
    '<p class="nlp-note">Both quotes use pooled counts. Precision measures the share of predictions that matched. Recall measures the share of reference conditions found. F1 balances both. N/A means no denominator or no reference positives for F1.</p>'+
    `<p>Incorrect citations · ${citation_errors} &nbsp; False critical claims · ${critical_false}</p>`+
    (empty_reference_claims?`<p class="nlp-warn">Safety check failed · ${empty_reference_claims} claims on quotes with no reference conditions.</p>`:'')+
    (errors.length?`<button data-reveal aria-expanded="false" type="button">Review differences · ${errors.length}</button><div hidden>${resultTable('Condition differences',['Finding','Supplier','Condition and source'],
       errors.map(r=>[e(r.kind),e(names[r.side]),clause(r.condition)]))}</div>`:'');
}

export function quoteOverview(pair,originals,result){
  const details='<button type="button" data-report="language">Case details →</button>';
  if(pair.length!==2 || originals.length!==2)
    return '<div class="nlp-accuracy"><span>Two verified quotes are needed for combined metrics.</span>'+details+'</div>';
  const {strip,saved}=quoteMetrics(pair,originals);
  const {scores,stage='new'}=result?.condition_review||{};
  const status=result?.pair?stages[stage]:'No paired condition review available';
  const s=stage==='scored' && scores?.combined;
  const metrics=s?'<strong>Condition accuracy</strong> Precision '+percent(s.precision)+' · Recall '+percent(s.recall)+' · F1 '+percent(s.f1):
    '<strong>Precision · Recall · F1</strong> Unscored · '+e(status);
  return '<h4>Extraction coverage</h4>'+strip+'<div class="nlp-accuracy"><span>'+metrics+'</span>'+details+'</div>'+
    (saved?'':'<p class="nlp-note">Coverage reconstructed from verified records.</p>');
}

export function reviewSummary(review,names,canControl){
  const {stage='new',scores,version}=review||{};
  const start=stage==='new'?'Set up review':scores?'Review decisions':'Continue review';
  return `<section class="condition-accuracy"><div class="accuracy-title"><h3>Condition accuracy</h3>
    <span class="nlp-label">${e(stages[stage])}${version?' · v'+version:''}</span></div>
    ${scores?accuracy(scores,names):'<p>Precision, recall and F1 remain unscored. '+(stage==='new'?'Two reviewers must independently label both PDFs.':stage==='labels'?'Agree the reference for both quotes before matching.':'Finish reviewing every prediction.')+'</p>'}
    ${guide}${canControl?`<button type="button" class="nlp-primary" data-condition-review>${start}</button>`:''}
    </section>`;
}

const check=(name,label)=>`<label><input name="${name}" type="checkbox" required> ${label}</label>`;
const person=(label,value='')=>`<label>${label}<input name="person" required minlength="2" maxlength="120" value="${e(value)}"></label>`;
const save=(label,action)=>`<div data-error role="status"></div><button class="nlp-primary" type="submit" value="${action}">${label}</button>`;

function loadSheets(replace){
  return `<form data-evaluation="labels">
    <h3>1 &nbsp; Collect four worksheets</h3>
    <p>Give two authorized reviewers separate access to the exact originals. Each person uses a fresh blank form for each PDF before seeing Saqr’s answers or anyone else’s labels. Keep the pack away from both reviewers.</p>
    <a href="/src/agents/condition-worksheet.html" download="Saqr-condition-worksheet.html">Download blank worksheet ↓</a>
    <p class="nlp-note">Open the downloaded form locally. It checks the PDF fingerprint and saves a private JSON file. The blank form contains no supplier data. Use the same spelling of each reviewer’s name on both files.</p>
    <label>Four completed JSON files<input name="sheets" type="file" required accept=".json,application/json" multiple></label>
    ${check('allowed','I verified permission for both reviewers to access these sources and store the reviews locally.')}
    ${replace?check('replace','Start a new review with fresh independent labels. Earlier versions stay saved.'):''}
    ${save('Import four worksheets','labels')}</form>`;
}

function adjudicate(data,names){
  return `<form data-evaluation="reference"><h3>2 &nbsp; Agree on the reference</h3>
    <p>Compare both reviewers’ entries with the originals. Keep one complete entry per distinct condition. Resolve scope, numbers, triggers, negation and exclusions before viewing predictions. If neither wording is correct, collect corrected worksheets first.</p>
    ${[0,1].map(side=>{
      const rows=data.proposals.filter(u=>u.side===side).map((u,i)=>[e(u.reviewers.join(' · ')),e(u.affected_term),clause(u.condition),
        `<select required name="${u.unit}" aria-label="Decision for quote ${side+1}, condition ${i+1}"><option value="">Decide</option><option value="keep">Keep</option><option value="drop">Exclude</option></select>`]);
      return `<h4>${e(names[side])}</h4>${rows.length?resultTable('Proposed conditions',['Proposed by','Applies to','Condition','Decision'],rows):'<p>Both reviewers reported no conditions.</p>'}`;
    }).join('')}
    ${person('Adjudicator')}
    <label>How did you resolve differences and verify completeness?<textarea name="reason" required minlength="3" maxlength="1200"></textarea></label>
    ${check('complete','I checked both complete originals, including any empty references, and resolved every difference before matching.')}
    ${save('Lock reference and review predictions','reference')}</form>`;
}

function options(title,choices,value){
  return `<option value="">${e(title)}</option>`+choices.map(([k,label])=>`<option value="${e(k)}"${k===value?' selected':''}>${e(label)}</option>`).join('');
}
const bool=b=>b==null?'':b?'yes':'no';

function matching(data,names){
  const fixed=data.stage==='scored';
  const sides=names.map((name,side)=>{
    const units=data.reference.filter(u=>u.side===side);
    const reference=units.length?resultTable('Reference conditions',['Reference','Applies to','Condition and qualifiers'],
      units.map((u,i)=>['R'+(i+1),e(u.affected_term),clause(u.condition)])):'<p>Confirmed empty reference. Any predictions here count as extra.</p>';
    const items=data.predictions.filter(p=>p.side===side);
    const matches=items.map((p,i)=>{
      const saved=data.matching?.judgments.find(j=>j.prediction===p.prediction);
      const key=p.prediction;
      const choices=[['none','No match'],...units.map((u,n)=>[u.unit,'R'+(n+1)+' · '+u.affected_term+' · '+u.condition.text])];
      if(fixed){
        const label=choices.find(([id])=>id===(saved.match??'none'))[1];
        return `<fieldset><legend>Prediction ${i+1} · ${e(label)}</legend>${clause(p.condition)}
          <p>${e(saved.reason)} · Citation ${saved.citation_correct?'correct':'incorrect'}${saved.false_critical_claim?' · False critical claim':''}</p></fieldset>`;
      }
      return `<fieldset data-judgment="${key}">
        <legend>Prediction ${i+1}</legend><div>${clause(p.condition)}</div>
        <div class="judgment-fields">
          <label>Same condition<select required name="match${key}">${options('Choose reference',choices,saved?saved.match??'none':'')}</select></label>
          <label>Citation supports claim<select required name="citation${key}">${options('Choose',[['yes','Yes'],['no','No']],bool(saved?.citation_correct))}</select></label>
          <label>False critical claim<select required name="critical${key}">${options('Choose',[['yes','Yes'],['no','No']],bool(saved?.false_critical_claim))}</select></label>
        </div><label>Reason<input name="reason${key}" required minlength="3" maxlength="1200" value="${e(saved?.reason||'')}"></label>
      </fieldset>`;
    }).join('');
    return `<h4>${e(name)} · ${units.length} reference / ${items.length} predicted</h4>${reference}
      ${matches||'<p>No conditions predicted. Every reference condition on this quote counts as missed.</p>'}`;
  }).join('');
  const note=`<p>Reference locked by ${e(data.resolution.adjudicator)} · ${e(data.resolution.reason)}</p>`;
  if(fixed)return `<h3>Final decisions · ${e(data.matching.reviewer)}</h3>${note}${accuracy(data.scores,names)}${sides}`;
  return `<form data-evaluation="matching"><h3>3 &nbsp; Match predictions</h3>${note}
    <p>Match once on the same quote only if the affected item, value, timing, polarity and all qualifications agree. A wrong condition counts as extra and leaves its reference missed. Evaluate the citation separately. Flag false claims that could change cost, eligibility or a buyer’s decision.</p>
    ${sides}${person('Match reviewer',data.matching?.reviewer)}
    <button type="submit" value="progress" formnovalidate>Save completed rows</button>
    ${check('complete','I reviewed all predictions and checked the remaining missed conditions for both quotes.')}
    ${save('Score and save','score')}</form>`;
}

export function reviewPanel(data,names,caseId){
  const replaced=data.stage!=='new';
  const original=d=>caseId?`<a target="_blank" rel="noopener" href="/api/cases/${encodeURIComponent(caseId)}/documents/${encodeURIComponent(d.id)}/original">${e(d.filename)} ↗</a>`:e(d.filename);
  return `<div class="eval-panel"><div class="accuracy-title"><button type="button" data-report="language">← Case details</button>
    <span class="nlp-label">${e(stages[data.stage])}${data.version?' · v'+data.version:''}</span></div>
    ${guide}${resultTable('Exact originals',['Supplier','Original PDF','SHA-256'],data.documents.map((d,i)=>[e(names[i]),original(d),`<code>${e(d.sha256)}</code>`]))}
    ${replaced?`<p>Source reviewers · ${e(data.reviewers.join(' and '))}</p>`:''}
    ${!replaced?loadSheets(false):data.stage==='labels'?adjudicate(data,names):matching(data,names)}
    ${data.history.length?`<button data-reveal aria-expanded="false" type="button">Earlier scores · ${data.history.length}</button><div hidden>${resultTable('Earlier scores',['Version',...columns.slice(1)],data.history.map(h=>row('v'+h.version+' · '+h.created_at.slice(0,10),h.counts)))}</div>`:''}
    ${replaced?`<button data-reveal aria-expanded="false" type="button">Start a new review version</button><div hidden>${loadSheets(true)}</div>`:''}</div>`;
}

export async function readStep(values,data,action){
  const complete=values.has('complete');
  if(action==='labels'){
    const files=values.getAll('sheets');
    if(files.length!==4 || files.some(f=>!f.name?.toLowerCase().endsWith('.json') || f.size>4*1024*1024))
      throw Error('Select four JSON worksheets, each up to 4 MB.');
    const sheets=await Promise.all(files.map(async f=>{
      try{return JSON.parse(await f.text());}catch{throw Error('One worksheet is not valid JSON. Save it again from the blank form.');}
    }));
    return {action,permission_confirmed:values.has('allowed'),replace:values.has('replace'),sheets};
  }
  const reviewer=values.get('person')?.trim();
  if(action==='reference'){
    const decisions=data.proposals.map(u=>({unit:u.unit,keep:values.get(u.unit)==='keep'}));
    return {action,complete,adjudicator:reviewer,reason:values.get('reason'),decisions};
  }
  const judgments=[];
  if(!reviewer)throw Error('Enter the match reviewer’s name first.');
  for(const {prediction:key} of data.predictions){
    const [match,citation,critical,reason]=['match','citation','critical','reason'].map(k=>values.get(k+key)?.trim());
    if(!match&&!citation&&!critical&&!reason&&action==='progress')continue;
    if(!match||!citation||!critical||!reason||reason.length<3)throw Error('Complete each started prediction row before saving.');
    judgments.push({prediction:key,match:match==='none'?null:match,citation_correct:citation==='yes',false_critical_claim:critical==='yes',reason});
  }
  return {action,reviewer,judgments,complete:action==='score'&&complete};
}
