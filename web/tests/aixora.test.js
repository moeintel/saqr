import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {compileAixora,inline,buildAixora} from '../scripts/aixora.mjs';
import {aixoraDocument,aixoraLayout,aixoraBodySections,aixoraNote,renderCapstoneHeader,renderCapstoneNotePage} from '../src/ai-project/capstone.js';
import {buildAixoraNote} from '../scripts/aixora-note.mjs';
import {editions,coreMap} from '../../docs/design/aixora-vc-options-2026-11-06/content.js';
import {aixoraNote as baseNote} from '../src/ai-project/assets/aixora/technical-note.js';

const read=name=>readFileSync(new URL('../src/ai-project/assets/aixora/'+name,import.meta.url),'utf8');
const digest=value=>createHash('sha256').update(value).digest('hex');
test('AIXORA retains the exact supplied proposal bytes and every nonblank source line',()=>{
  const source=read('proposal.md');
  assert.equal(digest(source),'375aa76d296ebb9fa5cb618c1ad957129751da55cc0d6fc44ec7bd93f2e21f52');
  assert.equal(aixoraDocument.sourceSha256,digest(source));
  const lines=value=>value.split('\n').filter(line=>line.trim()).map(line=>line.trimEnd());
  assert.deepEqual(aixoraDocument.blocks.flatMap(block=>lines(block.raw)),lines(source));
  assert.equal(new Set(aixoraDocument.blocks.map(b=>b.key)).size,206);
});
test('the generated projection is reproducible and the replacement header is exact',async()=>{
  assert.deepEqual(compileAixora(read('proposal.md'),read('header.md')),aixoraDocument);
  await buildAixora({check:true});
  const expected='**AIXORA** is an intelligent, requirements-aware AI infrastructure optimization platform that analyzes AI workloads, evaluates existing computing resources, and recommends optimal execution configurations, parallelism strategies, and GPU allocations. Through agent-assisted decision-making, predictive intelligence, and continuous performance evaluation, the platform aims to improve the efficiency, reliability, and cost-effectiveness of AI training, fine-tuning, inference, and other computing workloads.';
  assert.equal(aixoraDocument.header,expected);
  assert.ok(renderCapstoneHeader().includes('<strong>AIXORA</strong>'+expected.slice(10)));
});
test('all section destinations, tables and reference targets are preserved',()=>{
  assert.equal(aixoraDocument.sections.length,17);
  for(let i=1;i<=15;i++)assert.ok(aixoraDocument.sections[i].title.startsWith(i+'. '));
  assert.equal(aixoraDocument.sections.at(-1).title,'Selected References');
  const html=aixoraDocument.blocks.map(b=>b.html).join('');
  assert.equal((html.match(/<table /g)||[]).length,4);
  assert.equal((html.match(/<a href=/g)||[]).length,5);
  for(const match of read('proposal.md').matchAll(/\[[^\]]+\]\((https?:\/\/[^)]+)\)/g))assert.ok(html.includes('href="'+match[1]+'"'));
  for(const section of aixoraDocument.sections)assert.equal(html.split('id="'+section.id+'"').length-1,1);
});
test('rendered body wording matches the source, independently of Markdown styling',()=>{
  const sourceText=raw=>raw.split('\n').filter(line=>!/^\|[\s|:\-]+\|$/.test(line)&&line!=='---').map(line=>(/^#{1,3} /.test(line)?line.replace(/^#{1,3} /,''):line.replace(/^(?:\d+\. |- )/,'')).replaceAll('|',' ')).join(' ').replace(/\[([^\]]+)\]\([^)]+\)/g,'$1').replaceAll('*','');
  const normalized=s=>s.replace(/\s+/g,' ').trim();
  for(const block of aixoraDocument.blocks){
    const rendered=block.html.replace(/<[^>]+>/g,' ').replaceAll('&amp;','&').replaceAll('&lt;','<').replaceAll('&gt;','>').replaceAll('&quot;','"');
    // Inline tags introduce no word boundary into the source sentence.
    assert.equal(normalized(rendered).replace(/\s+([.,:])/g,'$1'),normalized(sourceText(block.raw)).replace(/\s+([.,:])/g,'$1'),block.key);
  }
});
test('source formatting cannot inject executable HTML',()=>{
  assert.equal(inline('<script>alert(1)</script>'),'&lt;script&gt;alert(1)&lt;/script&gt;');
  assert.doesNotMatch(inline('[x](javascript:alert(1))'),/<a /);
});
test('the preserved full-manuscript 14-page plan retains every original block',()=>{
  assert.equal(aixoraLayout.sourceSha256,aixoraDocument.sourceSha256);
  assert.equal(aixoraLayout.pages.length,14);
  assert.deepEqual(aixoraLayout.headerBlocks,[1,2,3,4,5]);
  const all=[...aixoraLayout.headerBlocks];
  for(const page of aixoraLayout.pages){
    for(let n=page.range[0];n<=page.range[1];n++)all.push(n);
    for(const [key,kind] of Object.entries(page.marks)){
      const n=Number(key);assert.ok(n>=page.range[0]&&n<=page.range[1]);
      if(kind==='aixora-list-grid')assert.ok(['ul','ol'].includes(aixoraDocument.blocks[n-1].tag),'Only real lists receive list layout');
    }
    for(const [from,to] of page.groups)assert.ok(from>=page.range[0]&&to<=page.range[1]&&from<=to);
  }
  assert.deepEqual(all,Array.from({length:206},(_,i)=>i+1),'Every source block retained exactly once in order');
  assert.equal(aixoraDocument.blocks[aixoraLayout.pages[0].range[0]-1].raw,'## 1. Executive Summary');
});
test('the base note remains exact and the annotated edition retains seven matching Explore destinations',async()=>{
  await buildAixoraNote({check:true});
  assert.deepEqual(baseNote.pages,editions.systems.pages);
  assert.equal(aixoraNote.pages.length,7);
  assert.equal(aixoraNote.sourceSha256,aixoraDocument.sourceSha256);
  assert.equal(digest(JSON.stringify(baseNote.pages)),baseNote.contentSha256);
  for(const index of [0,1,4,5])assert.deepEqual(aixoraNote.pages[index],baseNote.pages[index]);
  assert.equal(aixoraBodySections.length,7);
  for(const [index,page] of aixoraNote.pages.entries()){
    const section=aixoraBodySections[index],html=renderCapstoneNotePage(page,index);
    assert.equal(section.title,page.short);
    assert.equal(html.split('id="'+section.id+'"').length-1,1);
    assert.match(html,/data-capstone-heading tabindex="-1"/);
    assert.ok(html.includes(String(index+1).padStart(2,'0')+' / 7'));
    assert.doesNotMatch(html,/<script\b|on(?:click|load|error)=/i);
  }
});
test('the note retains the formal question, all core topics, original references and authority boundaries',()=>{
  const html=aixoraNote.pages.map(page=>renderCapstoneNotePage(page,0)).join('');
  const covered=new Set([...html.matchAll(/data-core="([^"]+)"/g)].flatMap(match=>match[1].split(' ')));
  for(const item of coreMap)assert.ok(covered.has(item.id),item.label);
  assert.ok(html.includes(aixoraDocument.blocks[25].html.replace(/<[^>]+>/g,'')));
  for(const block of aixoraDocument.blocks.slice(199,205))assert.equal(html.split(block.html).length-1,1);
  for(const boundary of ['recommendation mode','High-impact changes require human approval','same underlying optimization methods wherever possible','subject to approved access and resource availability','may be explored through controlled workload changes','not promised capstone outcomes'])assert.ok(html.includes(boundary),boundary);
  for(const arm of ['Existing / default configuration','Native / conventional optimization','AIXORA without agents','AIXORA with agents'])assert.ok(html.includes(arm));
});
test('the header shortens only the requested identity displays and keeps the source preamble exact',()=>{
  const html=renderCapstoneHeader();
  assert.ok(html.includes(aixoraDocument.blocks[1].raw.slice(3)));
  assert.match(html,/Mohammad Abu Jafar/);
  assert.match(html,/MBZUAI/);
  assert.doesNotMatch(html,/Mohammad Adnan|Mohamed bin Zayed University/);
  assert.match(aixoraDocument.blocks[3].raw,/Mohammad Adnan Abu Jafar/);
  assert.match(aixoraDocument.blocks[2].raw,/Mohamed bin Zayed University/);
  assert.match(html,/Capstone Research Proposal/);
  assert.match(html,/Supervisor/);
  assert.match(html,/Prof\. Manzoor Khan/);
  for(const n of [2,5])assert.ok(html.includes('data-source-block="aixora-block-'+n+'"'));
  assert.equal((html.match(/data-display-variant="short"/g)||[]).length,2);
});
test('the journey distinguishes agents, services, governed plans, native workloads and the study protocol',()=>{
  const control=aixoraNote.pages[2].html,execution=aixoraNote.pages[3].html;
  assert.equal((control.match(/class="journey-stage /g)||[]).length,2);
  for(const role of ['Master AI Orchestrator','Compute Agent','Reliability Agent','Cost Agent'])assert.ok(control.includes(role));
  assert.ok(control.includes('Shared optimization services'));
  assert.ok(control.indexOf('Independent validation')<control.indexOf('Approved configuration + resource plan'));
  assert.ok(control.includes('four-arm study is an evaluation protocol, separate from each live request'));
  for(const boundary of ['Optional model selection: Switchyard','Optional worker selection: Dynamo','Subject to approved access and availability','Stacks shown are illustrative compatible options','Feedback → workload profile','demand, resource, execution-time and candidate-performance estimates'])assert.ok(execution.includes(boundary),boundary);
  assert.doesNotMatch(execution,/Tested on the existing GPU fleet|best-in-class|Multiple servers and clouds/);
  const oldTechnology=baseNote.pages[3].html.slice(baseNote.pages[3].html.indexOf('<h3>Technology compatibility remains explicit</h3>'));
  assert.ok(aixoraNote.pages[6].html.includes(oldTechnology),'All existing technology detail is relocated intact');
});
