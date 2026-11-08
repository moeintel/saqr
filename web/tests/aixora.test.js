import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {compileAixora,inline,buildAixora} from '../scripts/aixora.mjs';
import {aixoraDocument as demandCapacityDocument,aixoraLayout,aixoraBodySections,aixoraNote,renderCapstoneNotePage} from '../src/ai-project/capstone.js';
import {aixoraDocument} from '../src/ai-project/assets/aixora/document.js';
import {aixoraInvestment as submissionNote} from '../src/ai-project/assets/aixora/investment-note.js';
import {strataInitial,strataLetters} from '../src/ai-project/assets/aixora/cover-preview.js';
import {buildAixoraNote} from '../scripts/aixora-note.mjs';
import {buildAixoraInvestment} from '../scripts/aixora-investment.mjs';
import {editions as selectedEditions} from '../../docs/design/aixora-five-editions-2026-11-07/content.js';
import {aixoraAnnotatedNote as annotated} from '../src/ai-project/assets/aixora/annotated-note.js';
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
  assert.equal(aixoraDocument.headerHtml,'<strong>AIXORA</strong>'+expected.slice(10));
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
test('the seven-page base and annotated predecessors stay preserved',async()=>{
  await buildAixoraNote({check:true});
  assert.deepEqual(baseNote.pages,editions.systems.pages);
  assert.equal(annotated.pages.length,7);
  assert.equal(annotated.sourceSha256,aixoraDocument.sourceSha256);
  assert.equal(digest(JSON.stringify(baseNote.pages)),baseNote.contentSha256);
  for(const index of [0,1,4,5])assert.deepEqual(annotated.pages[index],baseNote.pages[index]);


});
test('the preserved annotated note retains question, core topics, references and authority boundaries',()=>{
  const html=annotated.pages.map(page=>page.html).join('');
  const covered=new Set([...html.matchAll(/data-core="([^"]+)"/g)].flatMap(match=>match[1].split(' ')));
  for(const item of coreMap)assert.ok(covered.has(item.id),item.label);
  assert.ok(html.includes(aixoraDocument.blocks[25].html.replace(/<[^>]+>/g,'')));
  for(const block of aixoraDocument.blocks.slice(199,205))assert.equal(html.split(block.html).length-1,1);
  for(const boundary of ['recommendation mode','High-impact changes require human approval','same underlying optimization methods wherever possible','subject to approved access and resource availability','may be explored through controlled workload changes','not promised capstone outcomes'])assert.ok(html.includes(boundary),boundary);
  for(const arm of ['Existing / default configuration','Native / conventional optimization','AIXORA without agents','AIXORA with agents'])assert.ok(html.includes(arm));
});
test('the source retains the full institutional and author names',()=>{
  assert.match(aixoraDocument.blocks[3].raw,/Mohammad Adnan Abu Jafar/);
  assert.match(aixoraDocument.blocks[2].raw,/Mohamed bin Zayed University/);
  assert.doesNotMatch(renderCapstoneNotePage(aixoraNote.pages[0],0),/Investment Memorandum \/ A4 portrait/);
});
test('the journey distinguishes agents, services, governed plans, native workloads and the study protocol',()=>{
  const control=annotated.pages[2].html,execution=annotated.pages[3].html;
  assert.equal((control.match(/class="journey-stage /g)||[]).length,2);
  for(const role of ['Master AI Orchestrator','Compute Agent','Reliability Agent','Cost Agent'])assert.ok(control.includes(role));
  assert.ok(control.includes('Shared optimization services'));
  assert.ok(control.indexOf('Independent validation')<control.indexOf('Approved configuration + resource plan'));
  assert.ok(control.includes('four-arm study is an evaluation protocol, separate from each live request'));
  for(const boundary of ['Optional model selection: Switchyard','Optional worker selection: Dynamo','Subject to approved access and availability','Stacks shown are illustrative compatible options','Feedback → workload profile','demand, resource, execution-time and candidate-performance estimates'])assert.ok(execution.includes(boundary),boundary);
  assert.doesNotMatch(execution,/Tested on the existing GPU fleet|best-in-class|Multiple servers and clouds/);
  const oldTechnology=baseNote.pages[3].html.slice(baseNote.pages[3].html.indexOf('<h3>Technology compatibility remains explicit</h3>'));
  assert.ok(annotated.pages[6].html.includes(oldTechnology),'All existing technology detail is relocated intact');
});
test('the demand and capacity edition retains six native A4 destinations and the original submission is reproducible',async()=>{
  await buildAixoraInvestment({check:true});
  assert.equal(submissionNote.approvedReview,'dac40310');
  assert.deepEqual(submissionNote.pages.slice(0,3),selectedEditions.investment.pages.slice(0,3));
  assert.deepEqual(compileAixora(read('demand-capacity/proposal.md'),read('demand-capacity/header.md')),demandCapacityDocument);
  assert.equal(aixoraNote.sourceSha256,demandCapacityDocument.sourceSha256);
  assert.equal(digest(JSON.stringify(aixoraNote.pages)),aixoraNote.contentSha256);
  assert.equal(aixoraNote.pages.length,6);
  assert.equal(aixoraBodySections.length,6);
  assert.ok(aixoraNote.pages.every(p=>p.format==='a4'));
  for(const [index,page] of aixoraNote.pages.entries()){
    const section=aixoraBodySections[index],html=renderCapstoneNotePage(page,index);
    assert.ok(section.number && section.title && section.description);
    assert.ok(html.startsWith('<header class="run-head">'));
    assert.ok(html.includes('<span class="aixora-running-mark" role="img" aria-label="AIXORA">'+strataInitial+strataLetters+'</span>'));
    assert.ok(html.includes('<span data-capstone-section-label>'+section.number+' / '+section.title+'</span>'));
    assert.equal(html.split('id="'+section.id+'"').length-1,1);
    assert.match(html,/data-capstone-heading tabindex="-1"/);
    assert.ok(html.includes(String(index+1).padStart(2,'0')+' / 6'));
    if(index!==0&&!page.architecture){
      const body=html.split('<div class="page-content">')[1].split('</div></div><footer')[0];
      const paragraphs=value=>[...value.matchAll(/<p\b[^>]*>[\s\S]*?<\/p>/g)].map(match=>match[0]);
      assert.deepEqual(paragraphs(body),paragraphs(page.html),'Every paragraph of the current edition remains exact');
    }
    assert.doesNotMatch(html,/<script\b|on(?:click|load|error)=/i);
  }
  const html=aixoraNote.pages.map(p=>p.html).join('');
  const covered=new Set([...html.matchAll(/data-core="([^"]+)"/g)].flatMap(m=>m[1].split(' ')));
  for(const item of coreMap)assert.ok(covered.has(item.id),item.id);
  assert.ok(html.includes(aixoraDocument.blocks[25].html.replace(/<[^>]+>/g,'')));
  for(const block of aixoraDocument.blocks.slice(199,205))assert.equal(html.split(block.html).length-1,1);
  const [evaluation,delivery,relatedWork]=aixoraNote.pages.slice(3).map(page=>page.html);
  for(const phrase of ['settings-only tuning','allocation-only tuning','sequential tuning','joint search','benchmark GPU-hour budget','Compare C and D with the same optimizer'])assert.ok(evaluation.includes(phrase),phrase);
  for(const phrase of ['held-out loss target','fixed request replay','95th-percentile latency target','GPU-hours for both','are provisional'])assert.ok(delivery.includes(phrase),phrase);
  assert.equal(relatedWork.split('https://www.usenix.org/conference/osdi21/presentation/qiao').length-1,2);
});
test('the adopted Control Tower Classic retains all 51 mapped details and native internal links',()=>{
  const page=aixoraNote.pages[2],html=renderCapstoneNotePage(page,2);
  assert.equal(page.architecture,true);
  assert.equal(aixoraNote.architecture.length,51);
  for(const entry of aixoraNote.architecture)assert.equal(html.split('data-arch="'+entry.id+'"').length-1,1,entry.id);
  assert.match(html,/class="architecture tower tower-classic"/);
  assert.match(html,/<h2 class="page-title classic-page-title" id="aixora-note-3" data-capstone-heading tabindex="-1">From workload requirements to a validated execution plan<\/h2>/);
  assert.equal((html.match(/class="stage /g)||[]).length,4);
  assert.equal((html.match(/aria-controls="classic-architecture-detail" aria-haspopup="dialog"/g)||[]).length,51);
  assert.ok(html.indexOf('data-arch="master"')<html.indexOf('class="agents"'));
  for(const phrase of ['High-impact changes require approval','RECOMMENDATION MODE','access pending','Placement ≠ request routing','Research comparisons','Product horizon','Joint optimization and additional agent value remain unproven.'])assert.ok(html.includes(phrase),phrase);
  assert.match(html, /<strong>Joint optimizer<\/strong><span class="caption">Pairs feasible setups with GPUs/);
  assert.match(html, /4-GPU FSDP against 8-GPU tensor parallelism/);
  for(const example of ['TP=1, 2 replicas','TP=2, 1 replica','TP=4, 1 replica'])assert.ok(html.includes(example));
  const inference=aixoraNote.architecture.find(record=>record.id==='example-inference');
  assert.match(inference.reviewText,/Illustrative candidates, subject to compatibility checks and benchmarking/);
  assert.match(inference.originalText,/TP=1 × 2 replicas/);
  assert.match(html, /<strong>C Optimizer only<\/strong>/);
  assert.match(html, /<strong>D Optimizer \+ agents<\/strong>/);
  assert.match(html, /Same optimizer for C vs D/);
  for(const target of ['map-requirements','map-gpus'])assert.equal(html.split('id="'+target+'"').length-1,1);
  assert.equal((html.match(/href="#map-gpus"/g)||[]).length,2);
  assert.equal((html.match(/href="#map-requirements"/g)||[]).length,1);
});

test('proposal contents expose the academic sections and unique direct topic targets',()=>{
  assert.deepEqual(aixoraBodySections.map(s=>s.title),['Problem','Proposed solution','Architecture','Evaluation','Delivery plan','Related work and next steps']);
  const opening=renderCapstoneNotePage(aixoraNote.pages[0],0);
  for(const id of ['aixora-problem','aixora-motivation','aixora-research-question'])assert.equal(opening.split('id="'+id+'"').length-1,1,id);
  assert.match(opening,/>Optimize AI infrastructure around workload requirements\.<\/h1>/);
  assert.match(opening,/<p class="problem-paragraph central-problem">Organizations need a reliable way/);
  assert.deepEqual([...opening.matchAll(/<(?:h2|p) [^>]*class="(?:page-kicker )?brief-step"[^>]*>([^<]+)</g)].map(match=>match[1].trim()),
    ['01 / Background','02 / Problem','03 / Motivation','04 / Hypotheses','05 / Research question']);
  assert.deepEqual([...opening.matchAll(/class="hypothesis-number">([^<]+)</g)].map(match=>match[1]),
    ['Hypothesis 1','Hypothesis 2']);
  assert.equal((opening.match(/<img\b/g)||[]).length,3);
  const question=opening.match(/<blockquote[^>]*><p>([^<]+)<\/p><\/blockquote>/)?.[1];
  assert.equal(question,aixoraDocument.blocks[25].html.replace(/<[^>]+>/g,''));
  assert.match(opening,/<p class="motivation-method">[^<]*With enough workload history/);
  assert.match(opening,/<strong>Optional forecast evaluation\.<\/strong> If sufficient data exists/);
  assert.match(renderCapstoneNotePage(aixoraNote.pages[2],2),/Prediction · conditional<\/strong><span class="caption">Sufficient history \+ validation/);
  assert.match(aixoraNote.pages[3].html,/Prediction · if implemented/);
  assert.match(aixoraNote.pages[4].html,/If sufficient history and time exist/);
  assert.match(aixoraNote.pages[5].html,/if sufficient history exists/);
});

test('each reader-facing contents entry matches its visible page section label',()=>{
  for(const [index,section] of aixoraBodySections.entries()){
    const html=renderCapstoneNotePage(aixoraNote.pages[index],index);
    const label=html.match(/<[^>]*data-capstone-section-label[^>]*>([^<]+)</)?.[1];
    assert.ok(label,'Visible section label on page '+(index+1));
    assert.equal(label,section.number+' / '+section.title);
  }
  assert.doesNotMatch(renderCapstoneNotePage(aixoraNote.pages[0],0),/FORMAL RESEARCH QUESTION · SOURCE WORDING/);
});
