// Project catalogue and exact full-source projection; no runtime settings are modified.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath,pathToFileURL} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../../..');
const {marked}=await import(pathToFileURL(process.argv[2]).href);
const source='docs/reference/SAQR_MASTER_PROPOSAL_V3_1_2026-11-03.md';
const markdown=fs.readFileSync(path.join(root,source),'utf8');
const hash=crypto.createHash('sha256').update(markdown).digest('hex');
const chunks=markdown.split(/^## /m);const preamble=chunks.shift();
const sections=[],technicalNotes=[];let referencesHtml='';
for(const chunk of chunks){const end=chunk.indexOf('\n');const title=chunk.slice(0,end),body=chunk.slice(end+1);
 if(/^\d+\./.test(title)){const n=Number(title.match(/^\d+/)[0]);sections.push({number:n,title:title.replace(/^\d+\.\s*/,''),html:marked.parse((n===1?preamble:'')+body)});}
 else if(/^[A-J]\./.test(title))technicalNotes.push({letter:title[0],title,html:marked.parse(body)});
 else if(title==='References')referencesHtml=marked.parse(body);
}
const projection={version:'3.1',sourceHash:hash,sections,technicalNotes,referencesHtml};
let reference=marked.parse(markdown).replaceAll('href="/docs/','href="/api/documentation/docs/');
let h=0;const toc=[];reference=reference.replace(/<h2>(.*?)<\/h2>/gs,(_,title)=>{const id='reference-'+(++h);toc.push(`<a href="#${id}">${title}</a>`);return `<h2 id="${id}">${title}</h2>`;});
const referenceHTML=`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Full Master v3.1 technical reference</title><link rel="icon" href="data:,"><link rel="stylesheet" href="publication.css"><style>.reference{max-width:900px;margin:30px auto;padding:35px 64px;background:var(--paper)}.reference img{max-height:650px}.reference nav{display:grid;gap:7px;border-block:1px solid var(--rule);padding:18px 0;margin:20px 0}.reference h2{margin-top:35px}.reference table{margin:16px 0 18px}</style></head><body><header class="toolbar"><strong>Full Master v3.1 · source and technical notes</strong><a href="proposal.html">Short proposal</a><a href="/api/documentation/${source}">Exact Markdown source</a></header><main class="reference"><nav aria-label="Full Master contents">${toc.join('')}</nav>${reference}</main></body></html>`;
// Move reference-only styling to a same-origin stylesheet; native CSP forbids inline styles.
const style=referenceHTML.match(/<style>(.*?)<\/style>/s)[1];
fs.writeFileSync(path.join(root,'web/src/ai-project/assets/publication-v3.1/reference.css'),style+'\n');
fs.writeFileSync(path.join(root,'web/src/ai-project/assets/publication-v3.1/technical-reference.html'),referenceHTML.replace(/<style>.*?<\/style>/s,'<link rel="stylesheet" href="reference.css">'));
const projectionPath='web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V3_1_2026-11-03.json';
fs.writeFileSync(path.join(root,projectionPath),JSON.stringify(projection,null,2)+'\n');
fs.copyFileSync(path.join(root,source),path.join(root,'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V3_1_2026-11-03.md'));
const projectPath='web/src/ai-project/PROJECTS/IDEAS/harness-executive-control/project.json';
const project=JSON.parse(fs.readFileSync(path.join(root,projectPath),'utf8'));
const full=project.completeProposal;
project.accStudy??={title:project.research.title,question:project.question};
project.name='Saqr';project.title='Autonomous Supply Market Research and Commercial Sourcing';
project.question=markdown.match(/\*\*AI in Production question:\*\* ([^\n]+)/)[1];
project.thesis='Evaluate a durable buyer-controlled sourcing service under changing evidence, delayed replies, workload and failures. Test bounded ACC repair as a secondary matched experiment.';
project.research.title=project.title;
Object.assign(full,{title:'Saqr · AI in Production · Master v3.1',filename:'SAQR_MASTER_PROPOSAL_V3_1_2026-11-03.md',referenceVersion:'3.1',source:'/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V3_1_2026-11-03.md',sourceHash:hash,sourceMarkdown:markdown,sections,technicalNotes,referencesHtml,technicalNotesHtml:technicalNotes.map(n=>`<section id="master-v31-note-${n.letter}"><h3>${n.title}</h3>${n.html}</section>`).join(''),approvalRecord:'docs/governance/reference-v3.1/APPROVAL.json',exportStatus:'Approved v3.1 proposal and Assignment editions; submission and faculty acceptance unconfirmed.',submission:{source:'docs/design/manzoor-feedback-2026-11-03/proposal-content.html',url:'/src/ai-project/assets/publication-v3.1/proposal.html',version:'3.1'}});
Object.assign(project.academicReference,{source:full.source,sourceHash:hash,status:'Master v3.1 adopted by the user on 3 November 2026; submission and faculty acceptance unconfirmed.'});
fs.writeFileSync(path.join(root,projectPath),JSON.stringify(project,null,2)+'\n');
const catalogPath=path.join(root,'web/src/ai-project/project-data.js');const old=fs.readFileSync(catalogPath,'utf8');const data=JSON.parse(old.slice(old.indexOf('{'),old.lastIndexOf('}')+1));
const index=data.ideas.findIndex(i=>i.slug===project.slug&&i.collection==='current');if(index<0)throw new Error('Current project missing');data.ideas[index]=project;data.updated='3 November 2026';
fs.writeFileSync(catalogPath,'// Controlled local project catalogue; active Master v3.1, historical decisions preserved.\nwindow.MAAI_PROJECTS = '+JSON.stringify(data,null,2)+';\n');
const ctxPath=path.join(root,'web/src/ai-project/PROJECTS/REQUIREMENTS/project-context.json');let ctx=fs.readFileSync(ctxPath,'utf8').replaceAll('Master v3.0','Master v3.1').replaceAll('reference-v3.0','reference-v3.1').replaceAll('SAQR_MASTER_PROPOSAL_V3_0_2026-10-31','SAQR_MASTER_PROPOSAL_V3_1_2026-11-03');fs.writeFileSync(ctxPath,ctx);
console.log(JSON.stringify({canonical:source,sha256:hash,readerProjection:projectionPath,sections:sections.length,technicalNotes:technicalNotes.length}));
