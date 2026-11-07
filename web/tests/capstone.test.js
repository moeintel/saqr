import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {createHash} from 'node:crypto';
import {renderCapstoneDiagram,capstonePalette} from '../src/ai-project/capstone-diagram.js';
import {capstoneArchitecture,renderCapstone,renderCapstoneHeader} from '../src/ai-project/capstone-legacy.js';
import {renderAixoraCover} from '../src/ai-project/assets/aixora/cover-preview.js';
import {aixoraDocument} from '../src/ai-project/assets/aixora/document.js';
import {strataSymbol,strataLockup} from '../src/ai-project/assets/aixora/strata-brand.js';
import {projectEntryPath} from '../src/ai-project/navigation.js';
import {workspaceLinks,renderWorkspaceNavigation,workspaceHeading} from '../src/components/workspace-shell.js';

const read = name => readFileSync(new URL('../src/'+name,import.meta.url),'utf8');
test('Capstone is a separate sidebar destination after Fall 2026 Project, with no seventh tile',()=>{
  const index=workspaceLinks.findIndex(([id])=>id==='ai-project-nav');
  assert.equal(workspaceLinks[index][1],'Fall 2026 Project');
  assert.equal(workspaceLinks[index+1][0],'capstone-nav');
  for(const project of [false,true]){
    const nav=renderWorkspaceNavigation({project});
    assert.match(nav,/aria-label="Fall 2026 Project"/);
    assert.match(nav,/aria-label="Capstone"/);
    assert.ok(nav.indexOf('id="ai-project-nav"')<nav.indexOf('id="capstone-nav"'));
  }
  const context=vm.createContext({window:{},URL,URLSearchParams,location:new URL('http://saqr.local/')});
  for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js'])vm.runInContext(read('ai-project/'+name),context);
  const workspace=context.window.MAAI_PROJECT_WORKSPACE;
  const html=workspace.render({section:'inference-autopilot'});
  assert.equal(workspace.sectionId('inference-autopilot'),'inference-autopilot');
  assert.match(html,/data-active-panel="inference-autopilot"/);
  assert.match(html,/data-capstone-document/);
  assert.match(html,/data-shared-navigation>/);
  assert.match(html,/data-capstone-contents/);
  assert.match(html,/Proposal contents/);
  const header=html.slice(0,html.indexOf('</header>'));
  assert.deepEqual([...header.matchAll(/data-project-pdf="([^"]+)"/g)].map(match=>match[1]),[
    '/src/ai-project/assets/aixora/AIXORA_Capstone_Proposal.pdf'
  ]);
  assert.match(header,/data-pdf-filename="AIXORA_Capstone_Proposal\.pdf"/);
  assert.match(header,/<span data-pdf-label>Download PDF<\/span>/);
  assert.match(header,/Cover \+ 6 A4 pages/);
  assert.doesNotMatch(header,/data-download-group hidden/);
  assert.match(html,/id="sourcing-panel-inference-autopilot" aria-labelledby="projects-title"/);
  assert.match(html,/id="sourcing-panel-inference-autopilot"[^>]*data-sourcing-panel="inference-autopilot" >/);
  assert.equal((html.match(/role="tab"/g)||[]).length,6);
  assert.doesNotMatch(html,/data-sourcing-tab="inference-autopilot"/);
  assert.match(workspace.render({section:'capstone'}),/data-active-panel="academic"/,'Preserve the earlier academic capstone route');
  assert.equal(workspaceHeading({page:'capstone'}).title,'Capstone');
  assert.equal(workspaceHeading({page:'project'}).title,'Fall 2026 Project');
});
test('the AIXORA download asset is the exact approved Strata cover and six-page proposal',()=>{
  const pdf=readFileSync(new URL('../src/ai-project/assets/aixora/AIXORA_Capstone_Proposal.pdf',import.meta.url));
  assert.equal(createHash('sha256').update(pdf).digest('hex'),'7e439546b951f6f4e73ca3bdc5371fad64be17f1176152b596103d356bbc1426');
});
test('AIXORA cover and both sidebar layouts use their approved Strata artwork',()=>{
  const fills = svg => [...svg.matchAll(/fill="([^"]+)"/g)].map(match=>match[1]);
  const colors = ['#742D3E','#173B57','#607784','#96523C'];
  assert.deepEqual(fills(strataSymbol),colors);
  assert.deepEqual(fills(strataLockup),[...colors,colors[0]]);
  const cover=renderAixoraCover(aixoraDocument);
  const title=cover.split('<h2 id="aixora-cover-title" aria-label="AIXORA">')[1].split('</h2>')[0];
  assert.match(title,/class="aixora-strata-symbol"/);
  assert.match(title,/class="cover-strata-letters" viewBox="0 0 226 64"/);
  assert.deepEqual(fills(title),['#742D3E','#742D3E','#607784','#96523C','#173B57']);
  const introduction=cover.split('<div class="cover-introduction"><p>')[1].split('</p></div>')[0];
  assert.equal(introduction.split('</p><p>').length,2);
  assert.equal(introduction.replace('</p><p>',' '),aixoraDocument.headerHtml);
  for(const project of [false,true]){
    const capstone = renderWorkspaceNavigation({project}).split('id="capstone-nav"')[1];
    assert.ok(capstone.includes(strataSymbol));
  }
});
test('Capstone retains safe return navigation and the existing unsaved-work guard',()=>{
  const path=projectEntryPath('/?case=case_saved&view=desk').replace(/#.*$/,'#view=projects&project=inference-autopilot');
  const url=new URL(path,'http://saqr.local');
  assert.equal(url.searchParams.get('return'),'/?case=case_saved&view=desk');
  assert.equal(new URLSearchParams(url.hash.slice(1)).get('project'),'inference-autopilot');
  assert.equal(new URL(projectEntryPath('https://outside.example'),'http://saqr.local').searchParams.get('return'),'/?view=desk');
  assert.match(read('app.js'),/\$\("capstone-nav"\)\.addEventListener\("click", \(\) => \{\s*if \(!canNavigate\(\)\) return;/);
});
test('one connected diagram preserves all supplied content, serving alternatives, holds and both return paths',()=>{
  assert.equal(createHash('sha256').update(JSON.stringify(capstoneArchitecture)).digest('hex'),'0ebea36101b0facdf0e77ae99dfe2140a00bd0b0bfc1349b962efce0a1b249cc','Exact pre-redesign architecture content');
  const html=renderCapstone(),svg=renderCapstoneDiagram(capstoneArchitecture);
  assert.equal((html.match(/<svg\b/g)||[]).length,1);
  assert.equal((html.match(/data-capstone-stage=/g)||[]).length,8);
  assert.equal((html.match(/data-capstone-node=/g)||[]).length,27);
  assert.equal((html.match(/class="gpu-label"/g)||[]).length,8);
  assert.doesNotMatch(html,/<table|class="sheet"|class="folio"/);
  const accessible=html.replaceAll(/<[^>]+>/g,' ').replaceAll('&amp;','&').replaceAll(/\s+/g,' ');
  for(const stage of capstoneArchitecture.stages)for(const card of stage.cards)for(const part of card)assert.ok(accessible.includes(part),part);
  for(const stage of capstoneArchitecture.stages)if(stage.result)assert.ok(accessible.includes(stage.result),stage.result);
  assert.match(svg,/data-capstone-hold/);
  assert.match(svg,/class="feedback-edge"/);
  assert.match(svg,/class="response-edge"/);
  assert.doesNotMatch(svg,/data-capstone-(?:diagram|heading|hold|gpus)(?=[\s>])/,'Standalone SVG requires XML attribute values');
  assert.match(svg,/Selected serving layout/);
  assert.match(svg,/width="210mm" height="297mm"/);
  assert.equal((html.match(/class="capstone-sheet"/g)||[]).length,1);
  assert.match(html,/id="capstone-node-detail" role="tooltip" hidden/);
  assert.match(html,/Design specification · Integrations and gpu-02 availability remain unverified/);
  assert.equal(read('ai-project/assets/capstone-v3.1/architecture.svg'),svg+'\n','Standalone vector and native diagram agree');
});
test('Capstone preserves the shared editorial frame without a PDF or execution control',()=>{
  const source=read('ai-project/capstone-legacy.js');
  assert.match(source,/assets\/publication-v3\.1-r3\/publication\.css/);
  assert.doesNotMatch(source,/fetch\(|\/api\/|\.pdf|terraform apply|kubectl/);
  assert.doesNotMatch(renderCapstone(),/data-project-pdf|<script|<iframe/);
  assert.match(read('ai-project/boot.js'),/mountCapstoneView/);
});
test('header owns the visible title context and description while the A4 starts with a compact reading key',()=>{
  const header=renderCapstoneHeader(),svg=renderCapstoneDiagram(capstoneArchitecture);
  assert.ok(header.includes(capstoneArchitecture.edition));
  assert.ok(header.includes(capstoneArchitecture.introduction));
  const visibleText=[...svg.matchAll(/<text\b[^>]*>([^<]*)<\/text>/g)].map(m=>m[1]);
  assert.ok(!visibleText.includes(capstoneArchitecture.title));
  assert.match(svg,/READ 01–08/);
  assert.doesNotMatch(svg,/data-colour-legend|class="stage-chip"|class="node-accent"/);
  assert.match(read('ai-project/project-workspace.js'),/data-inference-introduction/);
});
test('arrows distinguish approved control, held changes, mutually exclusive serving layouts and token/learning returns',()=>{
  const svg=renderCapstoneDiagram(capstoneArchitecture);
  const edges=[...svg.matchAll(/<path\b[^>]*data-(?:source|connector)[^>]*\/>/g)].map(m=>Object.fromEntries([...m[0].matchAll(/([\w-]+)="([^"]*)"/g)].map(([,k,v])=>[k,v])));
  const connector=name=>edges.find(e=>e['data-connector']===name);
  assert.equal(connector('optimization-to-evaluation')['data-source'],'3-2 3-3');
  assert.equal(connector('optimization-to-evaluation')['data-target'],'4-0');
  assert.equal(connector('approved-configuration')['data-source'],'5-2');
  assert.equal(connector('approved-configuration')['data-target'],'6-3');
  assert.equal(connector('approved-configuration')['data-condition'],'approved');
  assert.equal(connector('approval-hold')['data-condition'],'pending-or-rejected');
  assert.equal(connector('approval-hold')['data-target'],'approval-hold');
  assert.equal(connector('engine-token-return')['data-source'],'6-3');
  assert.equal(connector('engine-token-return')['data-target'],'6-0');
  for(const [name,target] of [['evaluation-to-profiler','3-0'],['evaluation-to-orchestrator','2-0']]){
    assert.equal(connector(name)['data-source'],'8-3');assert.equal(connector(name)['data-target'],target);
  }
  const alternatives=edges.filter(e=>e['data-connector']==='serving-alternative');
  assert.deepEqual(alternatives.map(e=>e['data-condition']),['aggregated','disaggregated']);
  assert.match(svg,/data-serving-choice=""/);
  const known=new Set(['approval-hold',...Array.from({length:8},(_,i)=>'stage-'+(i+1)),...capstoneArchitecture.stages.flatMap((stage,i)=>stage.cards.map((_,j)=>`${i+1}-${j}`))]);
  for(const edge of edges)for(const key of ['data-source','data-target'])for(const ref of (edge[key]||'').split(' ').filter(Boolean))assert.ok(known.has(ref),ref);
});
test('restrained accents retain readable contrast on tinted layers and white cards',()=>{
  const luminance=hex=>{
    const values=hex.slice(1).match(/../g).map(v=>parseInt(v,16)/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4);
    return .2126*values[0]+.7152*values[1]+.0722*values[2];
  };
  const contrast=(a,b)=>{const values=[luminance(a),luminance(b)].sort((x,y)=>y-x);return (values[0]+.05)/(values[1]+.05);};
  for(const p of capstonePalette){assert.ok(contrast(p.ink,p.tint)>=4.5,p.id+' heading');assert.ok(contrast('#ffffff',p.ink)>=4.5,p.id+' badge');}
  assert.ok(contrast('#434a4d','#ffffff')>=7);
  assert.ok(contrast('#173b57','#ffffff')>=7);
});
test('project identity updates on same-document sidebar navigation and browser history',()=>{
  const source=read('ai-project/boot.js');
  const start=source.indexOf('function syncProjectIdentity('),end=source.indexOf('\nsyncProjectIdentity(',start);
  const document={title:''},headers=[];
  const context=vm.createContext({document,workspaceHeading,syncWorkspaceHeader:(_,heading)=>headers.push(heading)});
  vm.runInContext(source.slice(start,end)+'\nthis.sync=syncProjectIdentity;',context);
  for(const section of ['inference-autopilot','assignment-2','inference-autopilot']){
    context.sync(section);
    assert.equal(headers.at(-1).title,section==='inference-autopilot'?'Capstone':'Fall 2026 Project');
    assert.match(document.title,section==='inference-autopilot'?/^Capstone/:/^Fall 2026 Project/);
  }
  for(const event of ['popstate','hashchange'])assert.match(source,new RegExp("addEventListener\\('"+event+"'[\\s\\S]*?syncProjectIdentity\\(currentSection\\(\\)\\)"));
});
