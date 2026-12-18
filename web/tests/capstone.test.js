import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import {normalizeAnlpHash,normalizeJourneyHash,normalizeHandoffHash} from '../src/ai-project/project-document-navigation.js';
import {createHash} from 'node:crypto';
import {gunzipSync} from 'node:zlib';
import {renderCapstoneDiagram,capstonePalette} from '../src/ai-project/capstone-diagram.js';
import {capstoneArchitecture,renderCapstone,renderCapstoneHeader} from '../src/ai-project/capstone-legacy.js';
import {aixoraSummary} from '../src/ai-project/assets/aixora/approved-summary-r2.js';
import {renderAixoraCover} from '../src/ai-project/assets/aixora/cover-preview.js';
import {renderCapstoneSlides} from '../src/ai-project/capstone-slides.js';
import {aixoraInvestment} from '../src/ai-project/assets/aixora/demand-capacity/investment-note.js';
import {aixoraDocument} from '../src/ai-project/assets/aixora/document.js';
import {strataSymbol,strataLockup} from '../src/ai-project/assets/aixora/strata-brand.js';
import {projectEntryPath} from '../src/ai-project/navigation.js';
import {workspaceLinks,renderWorkspaceNavigation,workspaceHeading} from '../src/components/workspace-shell.js';

const read = name => readFileSync(new URL('../src/'+name,import.meta.url),'utf8');
test('Fall contains the review peers while Capstone keeps its separate destination',()=>{
  const index=workspaceLinks.findIndex(([id])=>id==='ai-project-nav');
  assert.equal(workspaceLinks[index][1],'Fall 2026 Project');
  assert.equal(workspaceLinks[index+1][0],'capstone-nav');
  assert.equal(workspaceLinks.some(([id])=>id==='software-review-nav'),false);
  for(const project of [false,true]){
    const nav=renderWorkspaceNavigation({project});
    assert.match(nav,/aria-label="Fall 2026 Project"/);
    assert.match(nav,/aria-label="Capstone"/);
    assert.doesNotMatch(nav,/capstone-slides-nav/);
    assert.ok(nav.indexOf('id="ai-project-nav"')<nav.indexOf('id="capstone-nav"'));
    assert.doesNotMatch(nav,/software-review-nav/);
  }
  const context=vm.createContext({window:{},URL,URLSearchParams,location:new URL('http://saqr.local/')});
  for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js'])vm.runInContext(read('ai-project/'+name),context);
  const workspace=context.window.MAAI_PROJECT_WORKSPACE;
  const html=workspace.render({section:'inference-autopilot'});
  assert.equal(workspace.sectionId('inference-autopilot'),'inference-autopilot');
  assert.match(html,/data-active-panel="inference-autopilot"/);
  assert.match(html,/data-capstone-document/);
  assert.match(html,/<header class="sourcing-header" hidden>/);
  assert.match(html,/data-shared-navigation hidden><\/div>/);
  assert.doesNotMatch(html,/data-capstone-contents|Proposal contents/);
  assert.match(html,/id="sourcing-panel-inference-autopilot" aria-labelledby="capstone-proposal-tab"/);
  assert.match(html,/data-sourcing-panel="inference-autopilot" ><div data-capstone-document><\/div><footer class="capstone-download">/);
  assert.match(html,/<a href="\/src\/ai-project\/assets\/aixora\/demand-capacity\/AIXORA_Capstone_Proposal\.pdf\?v=20261108-cover-16" download="AIXORA_Capstone_Proposal\.pdf"[^>]+>Download PDF<\/a>/);
  assert.doesNotMatch(workspace.render({section:'implementation'}),/<header class="sourcing-header" hidden>/);
  assert.equal((html.match(/role="tab"/g)||[]).length,10);
  assert.doesNotMatch(html,/data-sourcing-tab="inference-autopilot"/);
  assert.match(workspace.render({section:'capstone'}),/data-active-panel="academic"/,'Preserve the earlier academic capstone route');
  assert.equal(workspaceHeading({page:'capstone'}).title,'Capstone');
  assert.equal(workspaceHeading({page:'project'}).title,'Fall 2026 Project');
  const final=workspace.render({section:'capstone-final-slides'});
  assert.match(final,/data-active-panel="capstone-final-slides"/);
  assert.match(final,/id="sourcing-panel-capstone-final-slides" aria-labelledby="capstone-final-slides-tab"/);
  assert.match(final,/data-sourcing-panel="capstone-final-slides" ><div data-capstone-final-slides>/);
  assert.doesNotMatch(final,/data-sourcing-panel="capstone-(slides|full-slides|compare)"/);
  assert.ok(!workspaceLinks.some(([id])=>id==='capstone-slides-nav'));
});
test('the widescreen capstone keeps the full architecture inventory and evaluation controls',()=>{
  const deck=renderCapstoneSlides();
  assert.equal((deck.match(/<article class="aixora-slide/g)||[]).length,7);
  const ids=[...deck.matchAll(/data-component="([^"]+)"/g)].map(match=>match[1]);
  assert.equal(new Set(ids).size,51);
  assert.deepEqual(ids,aixoraInvestment.architecture.map(record=>record.id));
  const visibleDeck=deck.slice(0,deck.indexOf('    <div class="aixora-deck-controls"'));
  for(const text of ['AIXORA without agents','AIXORA with agents','Settings-only tuning','Allocation-only tuning','Sequential tuning','Qiao et al. (2021)','OSDI 21','Dynamo Profiler / AIConfigurator','Dynamo Planner','PyTorch FSDP','llm-tuna'])assert.ok(visibleDeck.includes(text),text);
  assert.match(visibleDeck,/<a href="https:\/\/www\.usenix\.org\/conference\/osdi21\/presentation\/qiao"[^>]*>Pollux · Qiao et al\. \(2021\), OSDI 21<\/a>/);
  const sections=[...visibleDeck.matchAll(/class="aixora-slide-section">([^<]+)<\/p>/g)].map(match=>match[1]);
  assert.deepEqual(sections,['Capstone research proposal','Background and problem','Motivation, hypotheses and research question','Architecture','Worked example','Evaluation','Delivery plan']);
  assert.match(visibleDeck,/Learned forecasts require sufficient measured history and validation/);


});
test('the AIXORA download asset is the exact approved Strata cover and six-page proposal',()=>{
  const pdf=readFileSync(new URL('../src/ai-project/assets/aixora/AIXORA_Capstone_Proposal.pdf',import.meta.url));
  assert.equal(createHash('sha256').update(pdf).digest('hex'),'0c5692ca0ea93c4f070e1d8cdbeed6ed9d959429fac47af9eae2d131e5a9d927');
  const current=readFileSync(new URL('../src/ai-project/assets/aixora/demand-capacity/AIXORA_Capstone_Proposal.pdf',import.meta.url));
  assert.equal(createHash('sha256').update(current).digest('hex'),'0be9cf6a3354a06f7e9604b25b5476c14bdd68f175b09257bfd3d2563b7b9812');
  const approved=readFileSync(new URL('../src/ai-project/assets/aixora/demand-capacity/AIXORA_Capstone_Proposal_AI_Compute_Economics.pdf',import.meta.url));
  assert.equal(createHash('sha256').update(approved).digest('hex'),'2168489872693a0002b3b608d6bca8d8da28dfaf2e76de58e7b5e9bf990ff672');
  const latest=readFileSync(new URL('../src/ai-project/assets/aixora/demand-capacity/AIXORA_Capstone_Proposal_AI_Compute_Economics_r2.pdf',import.meta.url));
  assert.equal(createHash('sha256').update(latest).digest('hex'),'52cba128f63068df4e166c8a086170dd49ff89e7b2129919878885849af2ee3d');
});
test('the preserved AI Compute Economics cover retains its exact approved summary',async()=>{
  const source = read('ai-project/assets/aixora/approved-summary.js');
  assert.equal(createHash('sha256').update(source).digest('hex'),'7cdbabeb630fda758347b4a3dcd0a710d5e1ad0e903522101c61e134083f5e47');
  const latest = read('ai-project/assets/aixora/approved-summary-r2.js');
  assert.equal(createHash('sha256').update(latest).digest('hex'),'8d968034fc43136bfde598b669194105aa1a71b08fdd5344fb2de11e0f0b7681');
  const pack = JSON.parse(gunzipSync(readFileSync(new URL('../../docs/history/governance/confirmed-workspace-recovery-2026-11-20/PREDECESSORS.json.gz',import.meta.url))));
  const prior = pack.files['web/src/ai-project/assets/aixora/cover-preview.js'];
  const bytes = Buffer.from(prior.base64,'base64');
  assert.equal(createHash('sha256').update(bytes).digest('hex'),prior.sha256);
  // Historical approval remains tested against its preserved source, not a different selected edition.
  const priorSource = bytes.toString()
    .replace("'../../../comparisons/table.js'",JSON.stringify(new URL('../src/comparisons/table.js',import.meta.url).href))
    .replace('import.meta.url',JSON.stringify(new URL('../src/ai-project/assets/aixora/cover-preview.js',import.meta.url).href));
  const {renderAixoraCover: renderPriorCover} = await import('data:text/javascript;base64,'+Buffer.from(priorSource).toString('base64'));
  const cover = renderPriorCover(aixoraDocument,aixoraSummary);
  assert.ok(cover.includes('aria-label="'+aixoraSummary.title+'"'));
  assert.ok(cover.includes('<p class="cover-subtitle" aria-hidden="true">AI Compute Economics</p>'));
  for (const paragraph of aixoraSummary.paragraphs) assert.ok(cover.includes('<p>'+paragraph+'</p>'));
});
test('AIXORA cover and both sidebar layouts use their approved Strata artwork',()=>{
  const fills = svg => [...svg.matchAll(/fill="([^"]+)"/g)].map(match=>match[1]);
  const colors = ['#742D3E','#173B57','#607784','#96523C'];
  assert.deepEqual(fills(strataSymbol),colors);
  assert.deepEqual(fills(strataLockup),[...colors,colors[0]]);
  const cover=renderAixoraCover(aixoraDocument);
  assert.match(cover,/cover-engraved-relief\.png" width="793" height="1983"/);
  const title=cover.split('<h2 id="aixora-cover-title" aria-label="AIXORA">')[1].split('</h2>')[0];
  assert.match(title,/class="aixora-strata-symbol"/);
  assert.match(title,/class="cover-strata-letters" viewBox="0 0 218 64"/);
  assert.deepEqual(fills(title),['#173B57','#742D3E','#607784','#96523C','#173B57']);
  const introduction=cover.split('<div class="cover-introduction"><p>')[1].split('</p></div>')[0];
  assert.equal(introduction.split('</p><p>').length,2);
  assert.equal(introduction.replace('</p><p>',' '),aixoraDocument.headerHtml.replace('decision-making, predictive intelligence, and','decision-making and'));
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
  const context=vm.createContext({document,workspaceHeading,isCapstoneSection:section=>['inference-autopilot','capstone-final-slides'].includes(section),syncWorkspaceHeader:(_,heading)=>headers.push(heading)});
  vm.runInContext(source.slice(start,end)+'\nthis.sync=syncProjectIdentity;',context);
  for(const [section,title] of [['inference-autopilot','Capstone'],['assignment-2','Fall 2026 Project'],['capstone-final-slides','Capstone']]){
    context.sync(section);
    assert.equal(headers.at(-1).title,title);
    assert.ok(document.title.startsWith(title+' · '));
  }
  assert.match(source,/function activateSection\(section\) \{\s*syncProjectIdentity\(section\)/);
  assert.match(source,/function restoreSection\(\) \{[\s\S]*?activateSection\(section\)/);
  assert.match(source,/addEventListener\('popstate',restoreSection\)/);
  assert.match(source,/addEventListener\('hashchange'[\s\S]*?restoreSection\(\)/);
});

test('Capstone slide tabs round-trip through the Capstone route and accept the original link',()=>{
  const source=read('ai-project/boot.js');
  const start=source.indexOf('function currentSection()'),end=source.indexOf('function recordSection(',start);
  const location={hash:''};
  const workspace={sectionId:section=>section};
  const context=vm.createContext({URLSearchParams,location,normalizeAnlpHash,normalizeJourneyHash,normalizeHandoffHash,history:{replaceState:(_state,_title,hash)=>{location.hash=hash;}},workspace,isCapstoneSection:section=>['inference-autopilot','capstone-final-slides'].includes(section)});
  vm.runInContext(source.slice(start,end)+'\nthis.readTab=currentSection;this.writeTab=sectionHash;this.normalizeTab=normalizeFinalDeckHash;',context);
  const finalHash='#view=projects&project=inference-autopilot&tab=final-slides';
  const oldTabs=['slides','full-slides','compare'].map(tab=>'#view=projects&project=inference-autopilot&tab='+tab);
  for (const hash of ['#view=projects&project=capstone-slides',...oldTabs,finalHash]) {
    location.hash=hash;
    assert.equal(context.readTab(),'capstone-final-slides');
    context.normalizeTab(context.readTab());
    assert.equal(location.hash,finalHash);
  }
  assert.equal(context.writeTab('capstone-final-slides'),finalHash);
  location.hash=context.writeTab('inference-autopilot');
  assert.equal(context.readTab(),'inference-autopilot');
  assert.match(source,/role="tablist" aria-label="Capstone views"/);
  assert.deepEqual([...source.matchAll(/data-capstone-tab="([^"]+)"/g)].map(match=>match[1]),['inference-autopilot','capstone-final-slides']);
});
