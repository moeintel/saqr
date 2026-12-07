import {readFile, mkdir, writeFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {createHash} from 'node:crypto';

const repository=resolve(import.meta.dirname,'../..');
const hash=value=>createHash('sha256').update(value).digest('hex');
const escape=value=>value.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#x27;');

function marked(source,start,end) {
  const first=source.indexOf(start),last=source.indexOf(end,first+start.length);
  if(first<0||last<0||source.indexOf(start,first+start.length)>=0)throw new Error('The handoff source is missing a unique semantic section.');
  return source.slice(first+start.length,last);
}

function sourceBlocks(text,declarations) {
  if(!Array.isArray(declarations)||!declarations.length||declarations.some(item=>!['prose','command'].includes(item.type)||typeof item.starts_with!=='string'||!item.starts_with))throw new Error('Every handoff block needs an explicit source boundary and type.');
  const lines=text.match(/[^\n]*\n|[^\n]+$/g)||[];
  const starts=declarations.map(item=>{
    const matches=lines.flatMap((line,index)=>line.replace(/\n$/,'')===item.starts_with?[index]:[]);
    if(matches.length!==1)throw new Error('A declared handoff block boundary is missing or repeated.');
    return matches[0];
  });
  if(starts[0]!==1||starts.some((value,index)=>index&&value<=starts[index-1]))throw new Error('Handoff blocks must cover the complete source after its heading, in order.');
  const blocks=declarations.map((item,index)=>({type:item.type,text:lines.slice(starts[index],starts[index+1]??lines.length).join('')}));
  if(lines[0]+blocks.map(item=>item.text).join('')!==text)throw new Error('Handoff block coverage is incomplete.');
  return blocks;
}

// Declared headings and block boundaries preserve every original line; no prose interpretation.
export function handoffProjection(html,guide,manifest) {
  if(manifest?.schema_version!=='handoff-sections-v2'||!Array.isArray(manifest.sections)||!manifest.sections.length)throw new Error('The handoff section schema is unavailable.');
  const ids=manifest.sections.map(item=>item.id),headings=manifest.sections.map(item=>item.heading);
  if(new Set(ids).size!==ids.length||new Set(headings).size!==headings.length||manifest.sections.some(item=>typeof item.id!=='string'||!/^[-a-z0-9]+$/.test(item.id)||typeof item.label!=='string'||!item.label.trim()||typeof item.heading!=='string'||!item.heading.trim()))throw new Error('Handoff sections need unique identities and exact headings.');
  const encoded=marked(html,'<pre data-handoff-guide>','</pre>');
  if(encoded!==escape(guide))throw new Error('The HTML and plain handoff guides disagree; synchronize their maintained source.');
  const lines=guide.split('\n'),starts=headings.map(heading=>{
    const matches=lines.flatMap((line,index)=>line===heading?[index]:[]);
    if(matches.length!==1)throw new Error('A declared handoff heading is missing or repeated.');
    return matches[0];
  });
  if(starts.some((value,index)=>index&&value<=starts[index-1])||lines.filter(line=>/^\d+\. [A-Z]/.test(line)).some(line=>!headings.includes(line)))throw new Error('The complete handoff section order must be declared.');
  const preface=starts[0]?lines.slice(0,starts[0]).join('\n')+'\n':'';
  const sections=manifest.sections.map((item,index)=>{
    const text=lines.slice(starts[index],starts[index+1]??lines.length).join('\n')+(index===starts.length-1?'':'\n');
    return {...item,text,blocks:sourceBlocks(text,item.blocks)};
  });
  if(preface+sections.map(section=>section.text).join('')!==guide)throw new Error('The complete handoff guide could not be retained.');
  return {schema_version:'handoff-reader-v2',source_path:'docs/handoff/index.html',source_sha256:hash(html),guide_sha256:hash(guide),
    introduction_html:marked(html,'<section data-handoff-introduction>','</section>'),
    resources_html:marked(html,'<section data-handoff-resources>','</section>'),preface,sections};
}

export async function publishHandoff(destination,{root=repository}={}) {
  const [html,guide,manifest]=await Promise.all(['index.html','README.txt','reader-sections.json'].map(name=>readFile(resolve(root,'docs/handoff',name),'utf8')));
  const payload=handoffProjection(html,guide,JSON.parse(manifest));
  const selectorRaw=await readFile(resolve(root,'docs/software-review/content.json'),'utf8');
  const statusPath=JSON.parse(selectorRaw).payload?.current_status_path;
  if(typeof statusPath!=='string'||!/^docs\/reference\/[a-z0-9-]+\/status\.json$/.test(statusPath))throw new Error('The selected current status source is invalid.');
  const [statusRaw,adoptionRaw]=await Promise.all([statusPath,statusPath.replace(/status\.json$/,'ADOPTION.json')].map(path=>readFile(resolve(root,path),'utf8')));
  const current=handoffStatusProjection(JSON.parse(statusRaw),JSON.parse(adoptionRaw),{source_path:statusPath,source_sha256:hash(statusRaw),selector_sha256:hash(selectorRaw)},JSON.parse(manifest).status_presentation);
  await mkdir(destination,{recursive:true});
  await writeFile(resolve(destination,'content.json'),JSON.stringify(payload)+'\n');
  await writeFile(resolve(destination,'current-status.json'),JSON.stringify(current)+'\n');
}

// Software Review selects the adopted status. Handoff copies its facts, never a second checklist.
export function handoffStatusProjection(status,adoption,source,presentation=null) {
  const sprint=status?.current_sprint,checklist=sprint?.full_checklist;
  if(!adoption?.status?.startsWith('APPROVED')||adoption.source_sha256!==source.source_sha256
    ||checklist?.schema_version!=='software-review-current-checklist-v1'
    ||!Array.isArray(checklist.done)||!Array.isArray(checklist.remaining)
    ||!Array.isArray(status.remaining_groups)||!Array.isArray(status.delivery_areas)
    ||!/^[a-f0-9]{64}$/.test(sprint.canonical_ledger_sha256))throw new Error('The current handoff status is not bound to its adopted source.');
  return {schema_version:'handoff-status-v1',...source,selected_by:'docs/software-review/content.json',
    date_label:status.date_label,status:sprint.status,canonical_ledger_sha256:sprint.canonical_ledger_sha256,
    verification:status.verification,comparison_summary:sprint.current_comparison_summary,
    done:checklist.done,remaining:checklist.remaining,groups:status.remaining_groups,areas:status.delivery_areas,
    quality_boundary:status.quality_boundary,receiving_machine:status.receiving_machine,deployment_boundary:status.deployment_boundary,
    presentation:presentation?.source_sha256===source.source_sha256?presentation:null};
}
