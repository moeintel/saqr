// Document selections stay in the Fall hash. Legacy root review URLs remain valid.
const documents=Object.freeze({'code-map':{key:'section',fallback:'workflow'},'anlp-presentation':{key:'section',fallback:'report'},'software-review':{key:'topic',fallback:'overview'},'professor-handoff':{key:'section',fallback:'status'},'refactor-journey':{key:'section',fallback:'journey'}});
export function projectDocumentHash(project, value='') {
  if(project==='anlp-final-report')return projectDocumentHash('anlp-presentation',value==='submission'?'guide':'report');
  if(project==='professor-handoff')return projectDocumentHash('software-review',handoffTopic(value||'install'));
  if(project==='refactor-journey')return projectDocumentHash('software-review',journeyTopic(value||'journey'));
  const key=documents[project]?.key;
  if(!key)throw new Error('Unknown Fall document destination.');
  const params=new URLSearchParams({view:'projects',project});
  if(value)params.set(key,value);
  return '#'+params;
}
export function projectDocumentSelection(project,params) {
  if(project==='anlp-presentation'){
    if(params.get('project')==='anlp-final-report')return params.get('section')==='submission'?'guide':'report';
    const section=params.get('project')===project?params.get('section'):null;
    return ['slides','questions','guide'].includes(section)?section:'report';
  }
  if(project==='software-review'&&params.get('project')==='professor-handoff')return handoffTopic(params.get('section')||'install');
  if(project==='software-review'&&params.get('project')==='refactor-journey')return journeyTopic(params.get('section')||'journey');
  const {key,fallback}=documents[project]||{key:'section',fallback:'status'};
  if(params.get('project')!==project)return fallback;
  if(project==='code-map')return params.get(key)==='map-reference'?'map-reference':fallback;
  return params.get(key)||fallback;
}

export function journeyTopic(section='journey') {
  return section==='journey'?'journey':'journey-'+section;
}
export function journeySection(topic) {
  return topic==='journey'?'journey':/^journey-(ledgers|evidence|gaps)$/.test(topic)?topic.slice(8):null;
}
export function normalizeJourneyHash(hash) {
  const params=new URLSearchParams(hash.replace(/^#/,''));
  return params.get('project')==='refactor-journey'?projectDocumentHash('refactor-journey',params.get('section')||'journey'):hash;
}

export function handoffTopic(section='install') {
  if(section==='status')return 'overview';
  if(section==='actions')return 'remaining';
  return ['install','guide'].includes(section)?'handoff':'handoff-'+section;
}
export function handoffSection(topic) {
  return topic==='handoff'?'install':/^handoff-(checklist|demonstrate|ai-setup|evidence|developer-checks)$/.test(topic)?topic.slice(8):null;
}
export function normalizeHandoffHash(hash) {
  const params=new URLSearchParams(hash.replace(/^#/,''));
  return params.get('project')==='professor-handoff'?projectDocumentHash('professor-handoff',params.get('section')||'install'):hash;
}

export function normalizeAnlpHash(hash) {
  const params=new URLSearchParams(hash.replace(/^#/,''));
  if(params.get('project')!=='anlp-final-report')return hash;
  params.set('section',projectDocumentSelection('anlp-presentation',params));
  params.set('project','anlp-presentation');
  return '#'+params;
}
