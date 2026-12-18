import {escapeHtml as e} from '../comparisons/table.js';
import {capabilityOf} from './roles.js';
import {resultTable} from './nlp-results.js';

export const when=value=>{
  if(!value)return 'Date unavailable';
  const d=new Date(value);
  return Number.isNaN(+d)?'Date unavailable':new Intl.DateTimeFormat('en-GB',{
    day:'numeric',month:'short',year:'numeric',hour:'2-digit',minute:'2-digit',second:'2-digit',timeZone:'Asia/Dubai'
  }).format(d)+' UAE';
};

// Native analysis order is newest first. Never match two unrelated reviews by date.
export function quoteRuns(data) {
  const byKey=new Map();
  for(const a of data?.agent_analyses||[]){
    if(capabilityOf(a)!=='comparison')continue;
    const match=/^(pair-[a-f0-9-]{36})-([01])$/.exec(a.request_key);
    const id=match?.[1]||a.id;
    if(!byKey.has(id))byKey.set(id,{id,paired:!!match,stamp:a.created_at,rows:[]});
    byKey.get(id).rows[Number(match?.[2]||0)]=a;
  }
  return Array.from(byKey.values(),(run,i)=>{
    const rows=run.rows.filter(Boolean);
    const saved=rows.every(a=>a.nlp_run?.version===1) &&
      (rows.length===1 || rows[1].nlp_run.first_id===rows[0].id);
    return {...run,rows,saved,number:byKey.size-i,stale:rows.some(a=>a.is_stale!==false),
      names:rows.map(a=>data.suppliers?.find(s=>s.id===a.supplier_id)?.name||'Supplier')};
  });
}

export function searchRuns(data){
  const run=data?.research;
  return (run?.actions||[]).filter(a=>a.kind==='search' && (a.result?.retrieval || a.result?.retrieval_withheld ||
    a.status==='failed')).reverse().map(a=>({
      id:a.id,stamp:a.finished_at||a.started_at,status:a.status,
      withheld:!!a.result?.retrieval_withheld,current:a.id===run.state?.order?.retrieval_action_id,
    }));
}

export function selectedRun(data,stage,id) {
  const search=stage==='research';
  const runs=search?searchRuns(data):quoteRuns(data);
  if(id)return runs.find(r=>r.id===id);
  return runs.find(r=>search?r.current:r.paired)||(!search?runs[0]:null);
}

const labels={pack:'Decision',review:'Offers',dashboard:'NLP Evaluation',language:'Case details',evidence:'Evidence',
  quotes:'Quote tests',search:'Search tests',current:'Search results'};
const navButton=(id,tab,pack)=>'<button type="button" data-report="'+id+'" aria-pressed="'+
  (tab===id || (tab==='language' && id==='dashboard'))+'">'+(id==='dashboard' && !pack?'Overview':labels[id])+'</button>';
export function resultHeader(page) {
  const {stage,tab,data,runId}=page;
  const study=['quotes','search'].includes(tab),history=tab==='history',research=stage==='research';
  const run=selectedRun(data,stage,runId);
  const pack=!study && !history && !research && !!(run || data?.latest_decision_package);
  const name=history?'Saved runs':pack?'Recommendation pack':'NLP Evaluation';
  const title=data?.title||data?.goal_first?.original_goal||'No case selected';
  const goal=data?.goal_first?.original_goal;
  const context=run?.paired && goal?.startsWith(title) && goal.length>title.length?
    goal.split(/[.!?](?:\s|$)/,1)[0]:title;
  const tabs=history?[]:!pack?['dashboard',...(research && data?['current']:[]),'quotes','search']:
    run?.paired?['pack','review','dashboard','evidence']:run?['review','dashboard','evidence']:['pack','dashboard'];
  const info=study?'Applied Natural Language Processing · Study data only':
    history?'Case history · Local records':!run?'':(run.number?'Run '+run.number+'  ·  ':'')+when(run.stamp)+'  ·  '+
    (research?run.withheld?'Ranking withheld':run.current?'Saved search':'Earlier search':
      run.stale?'Earlier review · Case changed':run.saved?'Saved in case':'Earlier review · No saved metrics');
  const back=history||study?'<button type="button" data-report="'+(page.returnTab||'dashboard')+'">← Back to results</button>':'';
  return '<header class="pack-head"'+(pack?' data-pack-tab="'+e(tab)+'"':'')+'><div class="pack-line"><div><div class="nlp-label">'+
    (research?'Supplier':'Commercial')+' Intelligence</div><h2 id="specialist-results-title">'+name+'</h2></div>'+
    '<div class="pack-tools">'+back+
    (research?'':'<button type="button" data-open-packs>All packs</button>')+
    (history?'':'<button type="button" data-report="history">Saved runs</button>')+
    '<button type="button" data-close-results aria-label="Close results">Close ×</button></div></div>'+
    '<div class="pack-context"><span title="'+e(context)+'">'+e(study?'Submitted results and follow-up checks':context)+'</span><span>'+e(info)+'</span></div>'+
    (tabs.length?'<nav aria-label="Result tables">'+tabs.map(id=>navButton(id,tab,pack)).join('')+'</nav>':'')+'</header>';
}

export function historyTable(data,stage,selected) {
  const research=stage==='research';
  const runs=research?searchRuns(data):quoteRuns(data);
  if(!runs.length)return '<p class="nlp-note">No saved runs in this case yet.</p>';
  return '<h3>This case</h3>'+resultTable('Saved runs',['Run · UAE time',research?'Search':'Suppliers','Record','View'],runs.map((r,i)=>{
    const kind=research?(r.current?'Current search':'Earlier search'):r.names.map(e).join(' · ');
    const note=research?(r.withheld?'Access changed':e(r.status)):
      r.stale?'Case changed':r.paired && r.rows.length!==2?'Incomplete pair':r.saved?'Saved results':'Original review';
    return ['<strong>#'+(runs.length-i)+'</strong> · '+e(when(r.stamp).replace(/ UAE$/,'')),kind,note,
      r.withheld||r.status==='failed'?'Unavailable':'<button type="button" data-open-run="'+e(r.id)+'">'+(selected===r.id?'Viewing':'Open')+'</button>'];
  }))+(research||runs.every(r=>r.saved)?'':'<p class="nlp-note">Original reviews predate automatic saving. Any available comparison is reconstructed from the verified documents. Opening a run does not change it.</p>');
}

export function otherCases(cases,data,stage) {
  const rows=cases.filter(c=>c.id!==data?.id).flatMap(c=>{
    const jobs=(c.agent_jobs||[]).filter(j=>capabilityOf(j)===stage && (stage==='research'||j.id?.startsWith('analysis_')));
    if(!jobs.length)return [];
    return [[e(c.title||c.id),e(when(jobs[0].updated_at)), '<a target="_blank" rel="noopener" href="/?case='+
      encodeURIComponent(c.id)+'&amp;view=agent-'+stage+'&amp;nlp=1">Open case ↗</a>']];
  });
  return rows.length?'<h3>Other cases</h3>'+resultTable('Other saved cases',['Case','Last review','Workspace'],rows):'';
}
