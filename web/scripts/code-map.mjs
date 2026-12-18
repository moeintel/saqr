// Regenerate deliberately from one local, reviewed MoeView snapshot. Never copy the source archive.
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {readFile, writeFile} from 'node:fs/promises';
import {basename, resolve} from 'node:path';

const root=resolve(import.meta.dirname,'../..');
const git=(...args)=>execFileSync('git',args,{cwd:root,encoding:'utf8',maxBuffer:10*1024*1024});
const dir=resolve(process.argv[2] || '');
const read=name=>readFile(resolve(dir,name),'utf8');
const html=await read('index.html');
const map=JSON.parse(html.match(/<script id="metadata" type="application\/json">(.+?)<\/script>/s)?.[1] || 'null');
const digest=text=>createHash('sha256').update(text).digest('hex');
const manifest=await read('code-reference/repository.json');
const repo=JSON.parse(manifest);
const audit=JSON.parse(await read('coverage.json'));
const {items,links}=JSON.parse(await read('catalog.json'));
const revision=git('rev-parse','HEAD').trim(), snapshot=basename(dir);
if(map?.mode!=='reviewed'||map.project.name!=='Saqr'||repo.revision!==revision||map.revision!==revision||
   !new RegExp('^'+revision+'-[a-f0-9]{12}$').test(snapshot))throw Error('Select the reviewed Saqr snapshot for the checkout’s HEAD.');
if(audit.revision!==revision||digest(manifest)!==map.referenceDigest||!audit.reviewedImports)throw Error('Run code-map-references.py on the raw snapshot first.');
if(audit.unresolvedImports.length)throw Error('Review new unresolved imports before replacing the saved map.');

// Parse the two data literals from the reviewed walkthrough without executing snapshot code.
const guide=JSON.parse((await read('saqr-workflow-guide.js')).split('const saqrWorkflowGuide = ')[1]
  .trim().replace(/;$/,'').replace(/^(\s*)(style|groups|copy):/gm,'$1"$2":').replace(/,(\s*[\]}])/g,'$1'));
const groups=JSON.parse((await read('saqr-workflows.js')).match(/const grouping = (\[[\s\S]*?\n  \]);/)[1]
  .replaceAll("'",'"').replace(/,\s*]$/,']'));
const {stages,optional,blocked,example}=map.handoffMap;
const files=[], byPath=new Map();
for(const item of Object.values(items)) {
  if(item.kind!=='file')continue;
  const path=item.path;
  if(!path||path.startsWith('/')||path.split('/').includes('..')||/(^|\/)\.env$|\.sqlite3?$|\.db$/i.test(path))throw Error('Unexpected path in map');
  byPath.set(path,files.length);
  const info=repo.files[path];
  const file={path,area:items[item.owner].name,readable:Boolean(info),imports:[],routes:[],symbols:[]};
  if(info){
    if(!/^data\/[a-f0-9]+\.json$/.test(info.source))throw Error('Unexpected source location');
    const payload=await read('code-reference/'+info.source);
    if(info.source!=='data/'+digest(payload).slice(0,32)+'.json')throw Error('Changed source for '+path);
    const lines=JSON.parse(payload);
    file.lang=info.lang;
    file.lines=lines.length;
    if(info.note)file.note=info.note;
    if(info.preview){
      if(!/\.(docx|xlsx)$|^web\/src\/branding\/selected-concept\.html$/.test(path))throw Error('Unexpected preview path');
      file.preview=lines;
      file.headings=info.headings;
    }
    if(info.referenceOnly){
      file.referenceOnly=true;
      file.symbols=info.symbols.map(({label,line})=>[label,line]);
    }
    if(path==='README.md'){
      file.intro=lines.find(line=>line.startsWith('**'));
      file.headings=lines.flatMap((line,i)=>/^#{2,3} /.test(line)?[[line.replace(/^#+ /,''),i+1]]:[]);
    }
  }
  files.push(file);
}
for(const item of Object.values(items)) {
  if(!['route','function','method','class','const','export'].includes(item.kind))continue;
  const file=files[byPath.get(item.path)];
  if(file?.readable)file[item.kind==='route'?'routes':'symbols'].push([item.name,item.line]);
}
for(const link of links) {
  if(link.kind!=='import')continue;
  const file=files[byPath.get(items[link.from].path)];
  const target=byPath.get(items[link.to].path);
  if(!file||target===undefined)throw Error('Missing dependency');
  if(!file.imports.includes(target))file.imports.push(target);
}
for(const {path,line,target} of audit.reviewedImports){
  const file=files[byPath.get(path)],id=byPath.get(target);
  if(!file.imports.includes(id)||!files[id].referenceOnly)throw Error('Missing reviewed link from '+path);
  (file.importLines??=[]).push([id,line]);
}
const sources=new Map();
const flows=map.flows.map(({id,title,description,steps})=>{
  const definition=guide[id];
  const locate=address=>{
    const index=steps.findIndex(s=>typeof address==='string'?s.id===address:
      s.referencePath===address[0]&&s.title===address[1]);
    if(index<0)throw Error('Missing walkthrough step '+address);
    return index;
  };
  const rows=definition.groups.map(([title,caption,addresses,tone])=>({title,caption,tone,steps:addresses.map(locate)}));
  const copy=new Map((definition.copy||[]).map(([address,words])=>[locate(address),words]));
  const assigned=rows.flatMap(row=>row.steps);
  if(new Set(assigned).size!==assigned.length||steps.some((s,i)=>!assigned.includes(i)&&
    !(id==='case-decision'&&s.id==='outreach-draft-only'&&optional)))throw Error('Check step coverage for '+id);
  return {id,title,description,style:definition.style,rows,steps:steps.map((step,index)=>{
    const {id,title,note,why,handoffs,transition,outcomes,referencePath:path,referenceLine:line,sourceLine}=step;
    const file=byPath.get(path);
    if(!files[file]?.readable||line!==sourceLine)throw Error('Unresolved step '+title);
    if(!sources.has(path))sources.set(path,git('show',revision+':'+path).split(/\r?\n/));
    const lines=sources.get(path),code=lines[line-1]?.trim();
    if(!code)throw Error('Missing source line for '+title);
    return {id,title,note,why,...copy.get(index),file,line,code,before:lines[line-2],after:lines[line],handoffs,transition,outcomes};
  })};
});
const ids=groups.flatMap(([,ids])=>ids);
if(new Set(ids).size!==flows.length||flows.some(f=>!ids.includes(f.id)))throw Error('Workflow grouping changed');
const date=git('show','-s','--format=%cs',revision).trim();
const output=JSON.stringify({revision,date,snapshot,groups,flows,handoffs:{stages,optional,blocked,example},files});
if(files.length!==map.counts.files||files.flatMap(f=>f.routes).length!==map.counts.routes||output.includes('/Users/'))throw Error('Map coverage or privacy check failed');
if(git('rev-parse','HEAD').trim()!==revision)throw Error('HEAD changed during generation');
await writeFile(resolve(root,'web/src/ai-project/assets/code-map.json'),output+'\n');
console.log(revision,flows.length,'workflows,',files.length,'files,',map.counts.routes,'routes');
