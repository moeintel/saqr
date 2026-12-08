// Document selections stay in the Fall hash. Legacy root review URLs remain valid.
const documents=Object.freeze({'anlp-final-report':{key:'section',fallback:'report'},'software-review':{key:'topic',fallback:'overview'},'professor-handoff':{key:'section',fallback:'status'},'refactor-journey':{key:'section',fallback:'journey'}});
export function projectDocumentHash(project, value='') {
  const key=documents[project]?.key;
  if(!key)throw new Error('Unknown Fall document destination.');
  const params=new URLSearchParams({view:'projects',project});
  if(value)params.set(key,value);
  return '#'+params;
}
export function projectDocumentSelection(project,params) {
  const {key,fallback}=documents[project]||{key:'section',fallback:'status'};
  if(params.get('project')!==project)return fallback;
  return params.get(key)||fallback;
}
