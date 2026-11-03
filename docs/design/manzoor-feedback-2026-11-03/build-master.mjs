// Usage: node build-master.mjs /absolute/path/to/marked/lib/marked.esm.js
// Uses the desktop's bundled Markdown renderer; does not install dependencies or export PDFs.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath, pathToFileURL} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url));
const root=path.resolve(here,'../../..');
const {marked}=await import(process.argv[2] ? pathToFileURL(process.argv[2]).href : 'marked');
const source='docs/reference/SAQR_MASTER_PROPOSAL_V3_1_2026-11-03.md';
const markdown=fs.readFileSync(path.join(root,source),'utf8');
let body=marked.parse(markdown);
body=body.replaceAll('src="/src/','src="../../../web/src/').replaceAll('href="/docs/','href="../../../docs/').replaceAll('href="/course-map.html','href="../../../course-map.html').replaceAll('href="/src/','href="../../../web/src/');
const headings=[...body.matchAll(/<h2>(.*?)<\/h2>/gs)].map((m,i)=>({title:m[1],id:`master-${i+1}`}));
let counter=0;
body=body.replace(/<h2>(.*?)<\/h2>/gs,(_,title)=>`</div></article><article class="sheet" id="master-${++counter}"><div class="running">SAQR / FULL TECHNICAL SOURCE</div><div class="page-body"><h2>${title}</h2>`);
body='<article class="sheet" id="master-cover"><div class="page-body">'+body+'</div></article>';
let editable=0;
body=body.replace(/<(p|h1|h2|h3|h4|li|td|th)(\s[^>]*|)>/g,(_,tag,attrs)=>`<${tag}${attrs} data-editable="${++editable}">`);
const revision=crypto.createHash('sha256').update(body).digest('hex').slice(0,12);
const html=`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Full Master successor source</title><link rel="icon" href="data:,"><link rel="stylesheet" href="review.css"><link rel="stylesheet" href="publication.css"></head><body class="master-full" data-document="master" data-draft-revision="${revision}"><header class="toolbar"><span class="brand">Saqr</span><nav><a class="button" href="index.html">Review &amp; scope</a><a class="button" href="proposal.html">Short proposal</a><a class="button" href="assignment.html">Assignment #2</a></nav><button data-edit aria-pressed="false">Edit text</button><button data-save>Save edits</button><button data-reset>Restore draft</button><button data-download>Download HTML</button><span class="edit-status" role="status" data-edit-status>Successor source · author review</span></header><p class="edit-instructions">Full successor source v3.1. The locked v3.0 source is preserved. This branch prepares the revision; active app projections remain v3.0 until coordinated adoption. Browser edits are local; download them for reconciliation. No PDF generated.</p><div class="document-layout"><main class="pages">${body}</main><aside class="contents"><h2>Source contents</h2>${headings.map(h=>`<a href="#${h.id}">${h.title}</a>`).join('')}<div class="meta">Exact source</div><a href="../../reference/SAQR_MASTER_PROPOSAL_V3_1_2026-11-03.md">Markdown</a><a href="master-source.diff">Before / after diff</a><a href="SOURCE.json">Source custody</a></aside></div><script src="edit.js"></script></body></html>`;
fs.writeFileSync(path.join(here,'master.html'),html);
fs.writeFileSync(path.join(here,'master-source.json'),JSON.stringify({status:'prepared successor; not an active app projection',version:'3.1',source,sha256:crypto.createHash('sha256').update(markdown).digest('hex'),sourceMarkdown:markdown},null,2)+'\n');
console.log(JSON.stringify({source,sections:headings.length,editable_blocks:editable,PDFs_generated:0}));
