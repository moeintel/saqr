import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {compileAixora,inline,buildAixora} from '../scripts/aixora.mjs';
import {aixoraDocument,aixoraLayout,aixoraBodySections,renderCapstoneHeader} from '../src/ai-project/capstone.js';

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
test('the 14-page edition moves only the preamble to the header and begins with Executive Summary',()=>{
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
  assert.equal(aixoraBodySections.length,16);
  assert.equal(aixoraBodySections[0].title,'1. Executive Summary');
});
test('the header includes the exact source slogan and author plus the requested supervisor',()=>{
  const html=renderCapstoneHeader();
  assert.ok(html.includes(aixoraDocument.blocks[1].raw.slice(3)));
  assert.match(html,/Mohammad Adnan Abu Jafar/);
  assert.match(html,/Capstone Research Proposal/);
  assert.match(html,/Supervisor/);
  assert.match(html,/Prof\. Manzoor Khan/);
  for(const n of [2,3,4,5])assert.ok(html.includes('data-source-block="aixora-block-'+n+'"'));
});
