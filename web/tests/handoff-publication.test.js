import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile,mkdtemp,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {handoffProjection,publishHandoff} from '../scripts/handoff.mjs';
const root=new URL('../../',import.meta.url),read=name=>readFile(new URL(name,root),'utf8');
const escape=value=>value.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#x27;');
const fixture=(guide,sections)=>({html:'<section data-handoff-introduction><h1>Guide</h1></section><pre data-handoff-guide>'+escape(guide)+'</pre><section data-handoff-resources><p>Source links</p></section>',guide,manifest:{schema_version:'handoff-sections-v2',sections:sections.map(item=>({...item,blocks:item.blocks??[{type:'prose',starts_with:guide.split('\n')[guide.split('\n').indexOf(item.heading)+1]}]}))}});

test('the maintained source projects every original guide line, intro and resource link exactly once',async()=>{
  const [html,guide,manifest]=await Promise.all(['index.html','README.txt','reader-sections.json'].map(name=>read('docs/handoff/'+name)));
  const payload=handoffProjection(html,guide,JSON.parse(manifest));
  assert.equal(payload.preface+payload.sections.map(item=>item.text).join(''),guide);
  assert.equal(payload.sections.length,5);
  const demo=payload.sections.find(item=>item.id==='demonstrate');
  const rehearsal=demo.blocks[0];
  assert.equal(rehearsal.type,'prose');
  assert.match(rehearsal.text,/^Supplier Intelligence on Desktop.*fictional case/s);
  assert.match(rehearsal.text,/In Research.*Select “Check all”.*500 chairs.*200 unknown.*Qualification directly/s);
  assert.doesNotMatch(payload.introduction_html,/fictional rehearsal|Supplier Intelligence on Desktop/);
  assert.deepEqual(demo.blocks.slice(1,6).map(block=>block.text.slice(0,2)),['A.','B.','C.','D.','E.']);
  const blocks=payload.sections.flatMap(item=>item.blocks);
  assert.equal(blocks.filter(block=>block!==rehearsal).length,22);
  assert.equal(blocks.filter(block=>block.text.includes('Supplier Intelligence on Desktop')).length,1);
  assert.equal(payload.sections.flatMap(item=>item.blocks).filter(item=>item.type==='command').length,2);
  for(const section of payload.sections)assert.equal(section.heading+'\n'+section.blocks.map(item=>item.text).join(''),section.text);
  assert.match(payload.introduction_html,/Run the checked macOS demonstration/);
  assert.match(payload.resources_html,/Tesseract and language data/);
  assert.match(payload.resources_html,/Reading-package identity/);
  assert.equal(payload.source_sha256.length,64);assert.equal(payload.guide_sha256.length,64);
});

test('missing, duplicate, reordered and undeclared guide sections fail instead of dropping source',()=>{
  const sections=[{id:'install',label:'Install',heading:'1. INSTALL'},{id:'demo',label:'Demo',heading:'2. DEMO'}];
  const guide='Exact preface\n\n1. INSTALL\nExact instructions\n\n2. DEMO\nExact limitations\n';
  const good=fixture(guide,sections);assert.equal(handoffProjection(good.html,good.guide,good.manifest).sections.length,2);
  const cases=[fixture(guide,[sections[0]]),fixture(guide,[sections[1],sections[0]]),fixture(guide,[sections[0],{...sections[1],id:'install'}]),fixture(guide,[sections[0],{...sections[1],id:null}]),fixture(guide+'\n1. INSTALL\nRepeated',sections),fixture(guide,sections.map(item=>({...item,heading:item.heading+' changed'})))];
  for(const candidate of cases)assert.throws(()=>handoffProjection(candidate.html,candidate.guide,candidate.manifest));
});

test('HTML/plain-guide disagreement and missing semantic hooks withhold the complete projection',()=>{
  const source=fixture('1. INSTALL\nExact original\n',[{id:'install',label:'Install',heading:'1. INSTALL'}]);
  assert.equal(handoffProjection(source.html,source.guide,source.manifest).preface,'');
  assert.throws(()=>handoffProjection(source.html,source.guide+'Extra changed source\n',source.manifest),/disagree/);
  assert.throws(()=>handoffProjection(source.html.replace(' data-handoff-resources',''),source.guide,source.manifest),/semantic section/);
});

test('build publication writes only the complete static handoff payload to the chosen output',async()=>{
  const destination=await mkdtemp(join(tmpdir(),'saqr-handoff-projection-'));
  try {
    await publishHandoff(destination,{root:fileURLToPath(new URL('../../',import.meta.url))});
    const payload=JSON.parse(await readFile(join(destination,'content.json'),'utf8'));
    const guide=await read('docs/handoff/README.txt');
    assert.equal(payload.preface+payload.sections.map(item=>item.text).join(''),guide);
    assert.equal(payload.source_path,'docs/handoff/index.html');
  } finally {await rm(destination,{recursive:true,force:true});}
});


test('declared prose and command blocks retain every source line without guessing command syntax',()=>{
  const guide='1. INSTALL\nWords wrap\nonto another line.\n\nnot-a-shell-parser --literal <value>\nsecond exact command\n\nMore exact prose.\n';
  const blocks=[{type:'prose',starts_with:'Words wrap'},{type:'command',starts_with:'not-a-shell-parser --literal <value>'},{type:'prose',starts_with:'More exact prose.'}];
  const source=fixture(guide,[{id:'install',label:'Install',heading:'1. INSTALL',blocks}]);
  const section=handoffProjection(source.html,source.guide,source.manifest).sections[0];
  assert.equal(section.blocks[0].text,'Words wrap\nonto another line.\n\n');
  assert.equal(section.blocks[1].text,'not-a-shell-parser --literal <value>\nsecond exact command\n\n');
  assert.equal(section.heading+'\n'+section.blocks.map(item=>item.text).join(''),guide);
  for(const changed of [blocks.slice(1),[blocks[1],blocks[0],blocks[2]],[...blocks,blocks[2]],[{type:'html',starts_with:'Words wrap'}],[{type:'prose',starts_with:'Missing source'}]]){
    const bad=fixture(guide,[{id:'install',label:'Install',heading:'1. INSTALL',blocks:changed}]);
    assert.throws(()=>handoffProjection(bad.html,bad.guide,bad.manifest));
  }
});
