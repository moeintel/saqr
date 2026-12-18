import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {fileTree,mapResults,previewMarkup,sourceUrl,stagePaths} from '../src/ai-project/code-map-view.js';
import {mountProjectDocuments} from '../src/ai-project/project-document-views.js';
import {projectDocumentHash,projectDocumentSelection} from '../src/ai-project/project-document-navigation.js';
import {normalizeTileOrder} from '../src/ai-project/tile-order.js';

const data=JSON.parse(readFileSync(new URL('../src/ai-project/assets/code-map.json',import.meta.url)));
const {snapshot,revision,flows,files}=data;

test('all mapped files open and the four text previews never execute markup or include embedded data',()=>{
  assert.ok(files.every(file=>file.readable&&file.lines>=0));
  const previews=files.filter(f=>f.preview);
  assert.deepEqual(previews.map(f=>f.lang).sort(),['Compact HTML','Document text','Document text','Worksheet']);
  for(const f of previews){
    assert.equal(f.preview.length,f.lines);
    assert.ok(f.headings.every(([text,n])=>f.preview[n-1]===text));
    const html=previewMarkup(f,1);
    assert.match(html,/cm-hit/);
    assert.doesNotMatch(html,/<(?:html|iframe|style|img|script)\b|base64,/i);
  }
  assert.match(previewMarkup(previews.find(f=>f.lang==='Worksheet')),/<small>B3<\/small>/);
  assert.match(previewMarkup(previews.find(f=>f.lang==='Compact HTML')),/&lt;!doctype html&gt;/);
  assert.match(previewMarkup({preview:['<script>alert(1)</script>'],headings:[]}),/&lt;script&gt;/);
});

test('the ten recovered edges reach the six reviewed targets and retain historical test boundaries',()=>{
  const links=files.flatMap(file=>(file.importLines||[]).map(([id,line])=>{
    const target=files[id];
    assert.ok(file.imports.includes(id)&&line>0&&line<=file.lines);
    assert.ok(target.referenceOnly&&target.symbols.length);
    if(target.path.startsWith('docs/history/')){
      assert.ok(file.path.startsWith('web/tests/'));
      assert.match(target.note,/Historical test reference/);
    }else assert.ok(target.path.startsWith('web/src/ai-project/assets/'));
    return [file.path.split('/').at(-1),target.path.split('/').at(-1)].join(' → ');
  }));
  assert.equal(new Set(links).size,10);
  assert.equal(files.filter(f=>f.referenceOnly).length,6);
  assert.deepEqual(links.sort(),[
    'regression.js → paginate.js','research-methods.test.js → concepts.js','settings-experience.test.js → guide.js',
    ...['introduction','workspace-controls','workspace-shell'].map(name=>name+'.test.js → introduction.js'),
    ...['capstone-full-slides','capstone-slides','capstone'].map(name=>name+'.js → cover-preview.js'),
    'capstone.js → layout.js'
  ].sort());
});

test('the four MoeView groups and the reviewed stage layouts preserve all steps in order',()=>{
  assert.deepEqual(data.groups.map(([title,ids])=>[title,ids.length]),[
    ['Run a case',4],['Find and reuse records',3],['Operate and audit',5],['Read the research',1]
  ]);
  assert.deepEqual(data.groups.flatMap(([,ids])=>ids).sort(),flows.map(f=>f.id).sort());
  assert.deepEqual(flows[0].rows.map(r=>r.title),['Request','Brief','Research','Qualification','Offer comparison','Buyer decision']);
  assert.deepEqual(flows.filter(f=>f.style==='parallel').map(f=>f.id),['engagement','academic']);
  for(const f of flows){
    const displayed=f.rows.flatMap(row=>row.steps.map(i=>f.steps[i]));
    assert.deepEqual(displayed,f.steps.filter(step=>step.id!=='outreach-draft-only'));
    for(const row of f.rows)assert.ok(row.caption&&row.steps.length);
    for(const step of f.steps){
      assert.ok(step.line<=files[step.file].lines);
      if(step.line>1)assert.equal(typeof step.before,'string');
      if(step.line<files[step.file].lines)assert.equal(typeof step.after,'string');
      for(const a of step.transition?.anchors||[])assert.ok(files.some(file=>file.path===a.path&&file.lines>=a.line));
    }
  }
});

test('alternate paths, stage handoffs, rechecks, outcomes and the quote example have destinations',()=>{
  const {handoffs}=data;
  const entries=flows.map(f=>f.rows.map((row,i)=>stagePaths(f,row,i,handoffs)));
  assert.deepEqual(entries[0].map(s=>s.paths.length),[0,0,2,2,1,0]);
  assert.deepEqual(entries[1].map(s=>s.paths.length),[0,0,2,0,2]);
  assert.deepEqual(entries[3][2].paths.map(p=>p.kind),['blocked','clear']);
  assert.equal(entries[0].filter(row=>row.next).length,5);
  const links=[...handoffs.optional.links,...handoffs.example.steps];
  for(const row of entries.flat()){
    if(row.next)links.push(row.next);
    for(const path of row.paths){
      links.push(path);
      if(path.kind==='blocked'){
        const {recovery}=path;
        links.push(recovery,recovery.recheck,...recovery.outcomes);
      }
    }
  }
  for(const link of links)assert.ok(flows.find(f=>f.id===link.flowId)?.steps.some(s=>s.id===link.stepId),link.label);
});

test('the repository tree indexes each file once and preserves the README key lines',()=>{
  const root=fileTree(files);
  function paths(node,prefix=''){
    const names=node.files.map(id=>{
      const path=files[id].path;assert.equal(path,prefix+path.split('/').at(-1));return path;
    });
    return names.concat(...[...node.folders].map(([name,dir])=>paths(dir,prefix+name+'/')));
  }
  assert.deepEqual(paths(root).sort(),files.map(f=>f.path).sort());
  const readme=files.find(file=>file.path==='README.md');
  assert.ok(readme.intro&&readme.headings.length&&readme.headings.every(([name,line])=>name&&line<=readme.lines));
});

test('Code Map uses the existing document lifecycle and restores the selected subtab',async()=>{
  const params=new URLSearchParams('project=code-map&section=bad');
  assert.equal(projectDocumentSelection('code-map',params),'workflow');
  params.set('section','map-reference');
  const host={ownerDocument:{createElement:()=>({setAttribute(){}})},replaceChildren(){}};
  const root={querySelector:s=>s==='[data-project-code-map]'?host:null};
  let loads=0,view,active,settings,hash;
  const docs=mountProjectDocuments(root,{readParams:()=>params,onNavigate:h=>hash=h,mountMap:(target,options)=>{
    assert.equal(target,host);settings=options;loads++;
    return {select:v=>view=v,setActive:v=>active=v,focus(){},destroy(){active=false;}};
  }});
  await docs.activate('course-map');assert.equal(loads,0);
  await docs.activate('code-map');assert.equal(view,'map-reference');
  settings.onNavigate('workflow');assert.equal(hash,'#view=projects&project=code-map&section=workflow');
  params.set('project','agents');await docs.activate('agents');
  assert.equal(active,false);
  assert.equal(docs.route('code-map'),projectDocumentHash('code-map','workflow'));
  await docs.activate('code-map');assert.equal(view,'workflow');assert.equal(loads,1);
  docs.destroy();assert.equal(active,false);
});

test('a saved tile order keeps its custom positions and adds Code Map before assignments',()=>{
  const main=['implementation','agents','course-map','software-review','anlp-presentation'];
  const assignments=['nlp-proposal','assignment-2','assignment-3'];
  const saved=[...main].reverse();
  assert.deepEqual(normalizeTileOrder([...saved,...assignments],[...main,'code-map',...assignments],assignments),[...saved,'code-map',...assignments]);
});

test('reviewed steps, handoffs, source links and file dependencies resolve in the same snapshot',()=>{
  assert.equal(snapshot.split('-')[0],revision);
  assert.equal(flows.length,13);
  assert.equal(flows.flatMap(f=>f.steps).length,124);
  assert.equal(new Set(files.map(f=>f.path)).size,files.length);
  for(const step of flows.flatMap(f=>f.steps)){
    const file=files[step.file];assert.ok(file.readable&&step.code&&step.line>0);
    const url=new URL(sourceUrl(snapshot,file.path,step.line));
    assert.equal(url.origin,'http://127.0.0.1:4393');
    assert.equal(url.pathname,`/__moeview/snapshots/${snapshot}/code-reference/repository.html`);
    assert.equal(url.searchParams.get('path'),file.path);
    assert.equal(url.searchParams.get('line'),String(step.line));
    for(const link of step.handoffs||[])assert.ok(flows.find(f=>f.id===link.flowId)?.steps.some(s=>s.id===link.stepId));
  }
  for(const file of files){
    assert.ok(file.imports.every(id=>Number.isInteger(id)&&files[id]));
    assert.doesNotMatch(file.path,/^(?:\/|.*\/\.env$)|\.\.\/|\.sqlite3?$|\.db$/i);
    for(const [label,line] of [...file.routes,...file.symbols])assert.ok(label&&Number.isInteger(line)&&line>0);
  }
  assert.throws(()=>sourceUrl('../other','example.js',12));
  assert.equal(new URL(sourceUrl(snapshot,'a&line=2.js',1)).searchParams.get('path'),'a&line=2.js');
});

test('Map Reference resolves file, area, route and symbol queries and empty results',()=>{
  const path='backend/src/saqr/agents/qualification.py';
  const [result]=mapResults(files,'Supplier_Status');
  assert.equal(files[result.id].path,path);assert.equal(result.hit[0],'supplier_status');
  assert.deepEqual(mapResults(files,path,files[result.id].area),[{id:result.id}]);
  assert.deepEqual(mapResults(files,path,'No such area'),[]);
  const [route]=mapResults(files,'get  /api/search');
  assert.equal(route.hit[0],'GET /api/search');
  assert.equal(files[route.id].path,'backend/src/saqr/api/app.py');
  assert.equal(mapResults(files,'').length,files.length);
  assert.deepEqual(mapResults(files,'this_is_not_a_saqr_symbol'),[]);
});
