// Document selections stay in the Fall hash. Legacy root review URLs remain valid.
export function projectDocumentHash(project, value='') {
  const key=project==='software-review'?'topic':project==='professor-handoff'?'section':null;
  if(!key)throw new Error('Unknown Fall document destination.');
  const params=new URLSearchParams({view:'projects',project});
  if(value)params.set(key,value);
  return '#'+params;
}
export function projectDocumentSelection(project,params) {
  const fallback=project==='software-review'?'overview':'install';
  if(params.get('project')!==project)return fallback;
  return params.get(project==='software-review'?'topic':'section')||fallback;
}
