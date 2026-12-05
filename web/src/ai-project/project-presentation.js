(() => {
  const PROJECTS = window.MAAI_PROJECTS;
  const esc = text => String(text).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;").replaceAll("'", "&#39;");
  function appliedPurpose(idea) {
    const f=idea.appliedFraming;
    return `<section class="project-practical-lead" data-applied-purpose><span class="project-kicker">The practical purpose</span><h3>${esc(f.label)}</h3><p class="project-practical-motive" data-practical-motive>${esc(f.practicalMotive)}</p><div class="project-personal-connection"><h4>Why this connects to my experience</h4><p>${esc(f.personalConnection)}</p></div><div class="project-one-sentence"><h4>What I would build</h4><p>${esc(idea.research.oneSentence)}</p></div><dl class="project-application-facts"><div><dt>Who it serves</dt><dd>${esc(f.user)}</dd></div><div><dt>What comes back</dt><dd>${esc(f.deliverable)}</dd></div></dl><p class="project-applied-scenario">${esc(f.scenario)}</p></section>`;
  }
  function proposalInline(text,source){
    return String(text).split(/(\[[^\]]+\]\([^)]+\)|\*\*[^*]+\*\*|`[^`]+`)/g).map(part=>{
      const link=part.match(/^\[([^\]]+)\]\(([^)]+)\)$/);
      if(link){const url=new URL(link[2],new URL(source,'https://project.local'));return /^(https?:)$/.test(url.protocol)?`<a href="${esc(url.host==='project.local'?url.pathname.replace(/^\/STUDYBOOK\/APP\//,'/')+url.hash:url.href)}">${esc(link[1])}</a>`:esc(link[1]);}
      if(part.startsWith('**')&&part.endsWith('**'))return `<strong>${esc(part.slice(2,-2))}</strong>`;
      if(part.startsWith('`')&&part.endsWith('`'))return `<code>${esc(part.slice(1,-1))}</code>`;
      return esc(part);
    }).join('');
  }
  function architectureFigure(a){
    const path=p=>p.points.map(([x,y],n)=>`${n?'L':'M'} ${x} ${y}`).join(' ');
    const nodeText=n=>`<text x="${n.x+n.width/2}" y="${n.y+n.height/2-(n.lines.length-1)*12+6}" text-anchor="middle">${n.lines.map((line,k)=>`<tspan x="${n.x+n.width/2}" dy="${k?24:0}">${esc(line)}</tspan>`).join('')}</text>`;
    const node=n=>`<g class="architecture-node ${n.kind||''}" data-architecture-node="${n.id}"><rect x="${n.x}" y="${n.y}" width="${n.width}" height="${n.height}" rx="3"/>${nodeText(n)}</g>`;
    const mobileNode=id=>{const n=a.nodes.find(n=>n.id===id);return `<div class="architecture-mobile-node ${n.kind||''}" data-architecture-node="${n.id}">${n.lines.map(esc).join(' ')}</div>`;};
    return `<figure class="proposal-architecture" data-architecture-figure>
      <figcaption><strong>${esc(a.title)}</strong><span>${esc(a.caption)}</span></figcaption>
      <svg class="architecture-desktop" viewBox="0 0 ${a.width} ${a.height}" role="img" aria-label="${esc(a.title+'. '+a.legend)}">
        <defs><marker id="architecture-arrow" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto-start-reverse"><path d="M0 0 L7 3.5 L0 7" fill="var(--sourcing-muted)"/></marker><marker id="architecture-control-arrow" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto-start-reverse"><path d="M0 0 L7 3.5 L0 7" fill="var(--sourcing-accent)"/></marker></defs>
        <rect class="architecture-boundary" x="${a.boundary.x}" y="${a.boundary.y}" width="${a.boundary.width}" height="${a.boundary.height}" rx="5"/>
        <text class="architecture-boundary-label" x="28" y="94">${esc(a.boundary.label)}</text>
        ${a.paths.map(p=>`<path class="architecture-connection ${p.kind||''}" d="${path(p)}"${p.arrow?` marker-end="url(#architecture-${p.kind==='contribution'?'control-':''}arrow)"`:''}${p.backArrow?' marker-start="url(#architecture-control-arrow)"':''}/>`).join('')}
        ${a.nodes.map(node).join('')}
        ${a.labels.map(l=>`<text class="architecture-edge-label" x="${l.x}" y="${l.y}" font-size="${l.size||17}">${esc(l.text)}</text>`).join('')}
      </svg>
      <div class="architecture-mobile" role="group" aria-label="${esc(a.title)}">${a.mobileGroups.map((group,n)=>`${n?`<div class="architecture-mobile-connection"><span aria-hidden="true">↓</span> ${esc(a.mobileConnections[n-1])}</div>`:''}<div class="architecture-mobile-group ${group.includes('controller')?'has-controller':''}">${group.map(mobileNode).join('')}${group.includes('controller')?'<p class="architecture-mobile-context">↔ Context review and intervention</p>':''}</div>`).join('')}</div>
      <div class="architecture-notes">${a.notes.map(t=>`<p>${esc(t)}</p>`).join('')}<p class="architecture-legend">${esc(a.legend)}</p></div>
    </figure>`;
  }
  function proposalContents(idea){
    if(idea.completeProposal?.submission)return '<aside class="proposal-contents" aria-label="Proposal contents"><p class="proposal-index-heading">Explore the project</p><nav data-proposal-publication-contents aria-label="Project sections index"></nav><p class="small-note" data-proposal-pages></p><div class="assignment-links"><a href="/api/documentation/docs/reference/fall-2026-software-status-2026-12-06-v2/index.html" target="_blank" rel="noopener">Current software status · 6 December v2</a><a href="/src/ai-project/assets/fall-2026-v0.10-architecture-r1-reader/proposal.html" target="_blank" rel="noopener">Open full document</a><a href="/api/documentation/docs/reference/fall-2026-successor-v0.10/saqr-fall-2026-v0.10.pdf" target="_blank" rel="noopener">Archived v0.10 PDF</a><a href="/src/ai-project/assets/publication-v3.1/technical-reference.html" target="_blank" rel="noopener">Full Master v3.1 source and technical notes</a><a href="/docs/reference/SAQR_MASTER_PROPOSAL_V3_1_2026-11-03.md" target="_blank" rel="noopener">Prior v3.1 Markdown source</a></div></aside>';
    if(idea.completeProposal?.contents){
      return `<aside class="proposal-contents"><p class="proposal-index-heading">Explore the project</p><nav aria-label="Project sections index">${idea.completeProposal.contents.map(item=>{const label=item.number<=10?String(item.number).padStart(2,'0'):item.number===11?'R':String.fromCharCode(65+item.number-12);const title=item.title.replace(/^(?:\d+\.|[A-J]\.)\s*/,'');return `<a href="#${esc(item.id)}" data-proposal-jump="${item.number}"${item.number>=11?' data-proposal-supplement':''}><span>${label}</span><span>${esc(title)}</span></a>`;}).join('')}</nav></aside>`;
    }
    const headings=idea.completeProposal?.blocks.filter(b=>b.kind==='heading'&&b.level===2)||[];
    return `<aside class="proposal-contents"><p class="proposal-index-heading">Explore the project</p><nav aria-label="Project sections index">${headings.map((b,n)=>{const title=b.text.replace(/^\d+\.\s*/,'');return `<a href="#proposal-section-${n+1}" data-proposal-jump="${n+1}"><span>${String(n+1).padStart(2,'0')}</span><span>${esc(title)}</span></a>`;}).join('')}</nav></aside>`;
  }
  // Presentation-only grouping: source blocks keep their exact text and order.
  function proposalFlow(blocks,fragments){
    const paired=[
      ['The main output is a ', 'The gathered data is also intended to '],
      ['**Supervised fine-tuning (SFT)**', '**Direct Preference Optimization (DPO)**'],
      ['**Knowledge accumulation:**', '**Learned behavior:**']
    ];
    const body=(start,end)=>{
      let html='';
      for(let n=start;n<end;n++){
        const pair=paired.find(([a,b])=>blocks[n].text?.startsWith(a)&&blocks[n+1]?.text?.startsWith(b));
        if(pair&&n+1<end){html+=`<div class="proposal-flow-pair">${fragments[n]}${fragments[++n]}</div>`;}
        else html+=fragments[n];
      }
      return html;
    };
    let html='';
    for(let n=0;n<blocks.length;n++){
      const block=blocks[n];
      if(block.kind!=='heading'||block.level!==3){html+=fragments[n];continue;}
      let end=n+1;
      while(end<blocks.length&&!(blocks[end].kind==='heading'&&blocks[end].level<=3))end++;
      const motive=['Business motive','Research motive'].includes(block.text);
      const wide=motive||['Project summary','System layers and model access','How this project develops my AI knowledge'].includes(block.text);
      const sectionBlocks=blocks.slice(n+1,end);
      const exhibit=sectionBlocks.some(item=>['table','code'].includes(item.kind))||fragments.slice(n+1,end).some(fragment=>fragment.includes('proposal-case-'));
      const assessmentIdentity=block.text.includes(' — Professor ')||block.text.startsWith('Later individual capstone —');
      const structuredList=sectionBlocks.some(item=>item.kind==='list')&&block.text!=='Project summary';
      const readingRole=exhibit?'exhibit':structuredList||assessmentIdentity?'stacked':'prose';
      html+=`<section class="proposal-flow-section${wide?' proposal-flow-wide':''}${motive?' proposal-flow-motive':''}" data-reading-role="${readingRole}" aria-labelledby="proposal-subsection-${n}">${fragments[n].replace(' data-proposal-block=',` id="proposal-subsection-${n}" data-proposal-block=`)}<div class="proposal-flow-body">${body(n+1,end)}</div></section>`;
      n=end-1;
    }
    return html;
  }
  function completeProposal(idea,{inlineDocument=false}={}){
    const full=idea.completeProposal;if(!full)return '';
    if(full.submission)return `<article class="project-full-document" data-complete-proposal data-fixed-publication><p class="small-note" data-current-software-status><a href="/api/documentation/docs/reference/fall-2026-software-status-2026-12-06-v2/index.html" target="_blank" rel="noopener">Current software status · 6 December v2</a> · Read with the preserved proposal.</p><div class="assignment-document" data-proposal-document aria-label="Approved project proposal"><p role="status">Loading approved proposal…</p></div></article>`;
    if(full.pages){
      // Editable UI refinements; the published page source and PDF stay immutable.
      const pages=full.referenceVersion==='2.9'?full.pages.map((page,index)=>{
        if(index===0)page=page.replace('/reference-v2.9/cover-v2.9.svg','/reference-v2.9/cover-v2.9-ui.svg');
        if(index===1)page=page.replace('<p class="publication-toc-note">AI in Production · Prof. Manzoor<br/>One product, two phases. Applied NLP retains its separate assessment.</p>','');
        return page.replace('<span>SAQR / Project proposal</span>','<span class="publication-running-brand"><img src="/src/assets/saqr-detailed-relief-ring-free.png" alt="" aria-hidden="true">Saqr</span>');
      }):full.pages;
      return `<div class="proposal-reading-layout"><article class="project-full-document master-publication" data-complete-proposal data-fixed-publication data-master-version="${esc(full.referenceVersion)}" data-source-hash="${esc(full.sourceHash)}" data-a4-pages-ready="true" data-a4-page-count="${pages.length}">${pages.join('')}</article></div>`;
    }
    if(full.format==='approved-master-v2'){
      // IDs are local to this document; the unchanged course draft shares its source fragments.
      const referenceBase='/docs/';
      const body=html=>html.replace(/\bid="([^"]+)"/g,'id="master-v2-$1"').replace(/href="#([^"]+)"/g,'href="#master-v2-$1"').replace(/href="\/docs\//g,`href="${esc(referenceBase)}`);
      const heading=(number,title)=>`<h2 id="proposal-section-${number}" tabindex="-1" data-proposal-level="2"><span class="proposal-section-number">${number<=full.sections.length?number+'.':''}</span> <span class="proposal-section-title">${esc(title)}</span></h2>`;
      const sections=full.sections.map(section=>`${heading(section.number,section.title)}${body(section.html)}`).join('');
      const document=`<div class="proposal-reading-layout"><article class="project-full-document proposal-content-flow production-revised-draft master-proposal-v2" data-complete-proposal data-master-version="${esc(full.referenceVersion)}" data-source-hash="${esc(full.sourceHash)}">${sections}${full.technicalNotesHtml?`${heading(full.sections.length+1,'Technical notes')}${body(full.technicalNotesHtml)}`:''}${heading(full.sections.length+(full.technicalNotesHtml?2:1),'References')}${body(full.referencesHtml)}<p class="small" data-master-source-links><a href="${esc(full.source)}">Preserved Master v${esc(full.referenceVersion)} source</a> · <a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_9_2026-10-26.md">Preserved v2.9 source</a> · <a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_7_2026-10-24.md">Preserved v2.7 source</a> · <a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_6_2026-10-23.md">Archived Master v2.6</a> · <a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_5_2026-10-20.md">Archived Master v2.5</a> · <a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_4_2026-10-20.md">Archived Master v2.4</a> · <a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_3_2026-10-20.md">Archived Master v2.3</a> · <a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_2_2026-10-20.md">Archived Master v2.2</a> · <a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_1_2026-10-19.md">Archived Master v2.1</a> · <a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_0_2026-10-19.md">Archived Master v2.0</a> · <a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V1_10_2026-10-18.md">Archived Master v1.10</a></p><a class="proposal-back-top" href="#projects-title" data-proposal-top>Back to project title ↑</a></article></div>`;
      return inlineDocument?document:`<section data-record-section class="project-complete-proposal"><h3 class="record-section-heading">Read the active Master Proposal · main sections and technical appendices</h3>${document}</section>`;
    }
    const inline=t=>proposalInline(t,full.source);
    const visuals=full.visuals;
    const styledInline=(text,type)=>{
      let cursor=0,result='';
      for(const phrase of type?.emphasis||[]){const pos=text.indexOf(phrase,cursor);if(pos<0)continue;result+=inline(text.slice(cursor,pos))+`<strong class="proposal-emphasis">${inline(phrase)}</strong>`;cursor=pos+phrase.length;}
      return result+inline(text.slice(cursor));
    };
    let sectionIndex=0, sourceSection=0, sourcePart='';
    const architectureParts={'System layers and model access':'stack','Components and responsibilities':'components','Specialist agents and established methods':'specialists','Choosing the next sourcing action':'actions','Adaptive Context Controller':'controller','Existing work and proposed contributions':'contribution'};
    const fragments=full.blocks.map((b,index)=>{
      // The inline workspace already presents this exact title as its shared h1.
      if(inlineDocument&&b.kind==='heading'&&b.level===1&&b.text===idea.appliedFraming.label)return '';

      if(inlineDocument&&b.kind==='paragraph'&&b.text.startsWith('**Subtitle:**'))return '';
      const example=visuals?.example.find(part=>part.blockIndex===index);
      if(example){
        const [intro,...parts]=example.fragments,items=parts.slice(0,3),outro=parts[3];
        return `<div class="proposal-case-${example.kind}" data-case-part="${example.kind}"><p data-source-fragment>${inline(intro)}</p><div class="proposal-case-columns">${items.map((text,n)=>`<div class="proposal-case-supplier"><span class="proposal-visual-label">${esc(visuals.supplierLabels[n])}</span><p data-source-fragment>${inline(text)}</p></div>`).join('')}</div>${outro?`<p data-source-fragment>${inline(outro)}</p>`:''}</div>`;
      }
      if(b.kind==='heading'){const level=Math.min(6,b.level+(inlineDocument?0:2));const anchor=inlineDocument&&b.level===2?` id="proposal-section-${++sectionIndex}" tabindex="-1"`:'';const heading=b.level===2?inline(b.text).replace(/^(\d+\.)(\s+)(.*)$/, '<span class="proposal-section-number">$1</span>$2<span class="proposal-section-title">$3</span>'):inline(b.text);return `<h${level}${anchor} data-proposal-level="${b.level}">${heading}</h${level}>`;}
      if(b.kind==='list'){
        const tag=b.ordered?'ol':'ul';
        const flow=b.items[0]?.startsWith('**Build and evaluate the complete sourcing system:**')?'phases':b.items[0]?.startsWith('**Establish the trainable-model baseline.**')?'method':b.items[0]?.startsWith('Update the affected facts and their scope;')?'actions':'';
        return `<${tag}${inlineDocument&&flow?` data-flow-list="${flow}"`:''}>${b.items.map(t=>{
          const lead=inlineDocument&&flow&&t.match(/^(\*\*[^*]+\*\*)([\s\S]*)$/);
          const content=lead?`${inline(lead[1])}<span class="proposal-flow-step-detail">${inline(lead[2])}</span>`:inline(t);
          return `<li>${inlineDocument&&flow==='method'?`<div class="proposal-flow-step">${content}</div>`:content}</li>`;
        }).join('')}</${tag}>`;
      }
      if(b.kind==='table'){
        if(b.headers.join('|')==='Project phase / component|What this does and produces|Knowledge I apply'){
          const groups=[];
          for(const row of b.rows){
            if(!row[1]&&!row[2])groups.push({phase:row[0],rows:[]});
            else groups.at(-1).rows.push(row);
          }
          return `<table class="proposal-learning-map" role="table"><thead role="rowgroup"><tr role="row">${b.headers.map(h=>`<th scope="col" role="columnheader">${inline(h)}</th>`).join('')}</tr></thead>${groups.map(group=>`<tbody role="rowgroup"><tr class="proposal-learning-phase" role="row"><th colspan="3" scope="rowgroup">${inline(group.phase)}</th></tr>${group.rows.map(row=>`<tr class="proposal-learning-component" role="row">${row.map((t,n)=>`<td role="cell" data-label="${esc(b.headers[n])}">${n===2?`<ul>${t.split('<br>').map(part=>`<li>${inline(part)}</li>`).join('\n')}</ul>`:n===1?t.split('<br>').map(part=>`<p>${inline(part)}</p>`).join('\n'):inline(t)}</td>`).join('')}</tr>`).join('')}</tbody>`).join('')}</table>`;
        }
        const visual=index===visuals?.workflowIndex?'workflow':index===visuals?.evaluation.comparisonIndex?'comparison':'';
        return `<table${visual?` class="proposal-${visual}" data-proposal-visual="${visual}" role="table"`:''}><thead role="rowgroup"><tr role="row">${b.headers.map(h=>`<th scope="col" role="columnheader">${inline(h)}</th>`).join('')}</tr></thead><tbody role="rowgroup">${b.rows.map(row=>`<tr role="row">${row.map((t,n)=>`<td role="cell" data-label="${esc(b.headers[n])}">${inline(t)}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
      }
      if(b.kind==='code')return full.architecture&&b.text.startsWith('Internal request / buyer workspace')?architectureFigure(full.architecture):`<pre>${esc(b.text)}</pre>`;
      if(b.kind==='paragraph'&&b.text.startsWith('**Subtitle:**'))return `<p class="project-full-metadata">${inline(b.text).replace(/ (?=<strong>(?:Author|Document|Reference version|Original proposal date|Reference control|Status):)/g,'<br>')}</p>`;
      const text=styledInline(b.text,visuals?.typography?.[index]);
      if(b.kind==='quote'&&inlineDocument){
        const sentences=b.text.match(/[^.!?]+[.!?]+(?:\s+|$)|[^.!?]+$/g)||[b.text];
        if(sentences.join('')!==b.text)throw new Error('Motive quotation segmentation changed its source words');
        return `<blockquote class="proposal-motive-map">${sentences.map((sentence,n)=>`<span class="proposal-motive-segment">${styledInline(sentence,n===0?visuals?.typography?.[index]:null)}</span>`).join('')}</blockquote>`;
      }
      return b.kind==='quote'?`<blockquote>${text}</blockquote>`:`<p${index===visuals?.evaluation.conditionsIndex?' class="proposal-evaluation-conditions"':''}>${text}</p>`;
    }).map((html,index)=>{
      const b=full.blocks[index];
      if(b.kind==='heading'&&b.level===2){sourceSection=Number(b.text.match(/^\d+/)?.[0]);sourcePart='';}
      if(sourceSection===5&&b.kind==='heading'&&b.level===3)sourcePart=architectureParts[b.text]||'';
      const part=sourceSection===5?` data-architecture-part="${sourcePart||'heading'}"`:'';
      const type=visuals?.typography?.[index];
      const typography=type?`${type.tone?` data-proposal-tone="${type.tone}"`:''}${type.variant?` data-proposal-type="${type.variant}"`:''}${type.alignment?` data-proposal-align="${type.alignment}"`:''}`:'';
      const flowRole=b.kind==='paragraph'&&/^\*\*(?:Supervised fine-tuning \(SFT\)|Direct Preference Optimization \(DPO\)|SFT|DPO|Knowledge accumulation:|Learned behavior:)\*\*/.test(b.text)?'definition':b.kind==='table'&&b.headers.join('|')==='Variant|Purpose'?'variants':b.kind==='paragraph'&&/^\*\*(?:Working research question|Proposed capstone research question|Concise problem statement|Question):\*\*/.test(b.text)?'question':b.kind==='paragraph'&&/^\*\*(?:Proposed course title|Working technical-study title|Working ACC\/controller study title|Working model-specialization study title|Applied contribution):\*\*/.test(b.text)?'labelled':'';
      const flow=inlineDocument&&flowRole?` data-flow-role="${flowRole}"`:'';
      const annotated=html.replace(/^<([a-z0-9]+)(?=[ >])/,`<$1 data-proposal-block="${index}"${part}${typography}${flow}`);
      if(index===visuals?.evaluation.comparisonIndex){const e=visuals.evaluation;return `<figure class="proposal-evaluation" data-evaluation-figure>${annotated}<figcaption><strong>${esc(e.measurementLabel)}</strong><ul class="proposal-shared-measurements">${e.measurements.map(m=>`<li>${esc(m)}</li>`).join('')}</ul><p class="proposal-run-plan">${esc(e.runPlan)}</p><p>${esc(e.ablation)}</p><p>${esc(e.pilot)}</p></figcaption></figure>`;}
      return annotated;
    });
    const blocks=inlineDocument?proposalFlow(full.blocks,fragments):fragments.join('');
    if(inlineDocument){
      return `<div class="proposal-reading-layout"><article class="project-full-document proposal-content-flow" data-complete-proposal data-source-hash="${esc(full.sourceHash)}">${blocks}<a class="proposal-back-top" href="#projects-title" data-proposal-top>Back to project title ↑</a></article></div>`;
    }
    return `<section data-record-section class="project-complete-proposal" data-complete-proposal><h3 class="record-section-heading">Read the complete development proposal · all 11 sections</h3><p>${esc(full.scope)}</p><p>${esc(full.technicalRole)}</p><article class="project-full-document" data-source-hash="${esc(full.sourceHash)}">${blocks}</article><p><a href="${esc(full.source)}">Original complete proposal source</a></p></section>`;
  }
  function appliedEvidence(idea) {
    const f=idea.appliedFraming;if(!f||idea.collection!=='current')return '';
    return `<section class="project-application-evidence" data-application-evidence><h3>Why this is a credible application</h3><p>These sources support the workflow or a route to evaluation. The proposed improvement still needs testing.</p><dl>${f.evidence.map(s=>`<div><dt><a href="${esc(s.href)}" rel="noreferrer">${esc(s.label)}</a><small>${esc(s.kind)}</small></dt><dd><p>${esc(s.claim)}</p><p class="project-source-limit">${esc(s.limitation)}</p></dd></div>`).join('')}</dl><h4>What already solves part of it</h4><p data-existing-solution>${esc(f.existingSolution)}</p><h4>Public data and the transfer gap</h4><p data-data-route>${esc(f.dataRoute)}</p><p><a href="${esc(f.source)}">Use-case evidence and motivation audit →</a></p></section>`;
  }
  function appliedWorkflow(idea) {
    const f=idea.appliedFraming;if(!f||idea.collection!=='current')return '';
    return `<section class="project-application-workflow" data-application-workflow><h3>The application from request to result</h3><p><b>Input.</b> ${esc(f.input)}</p><ol>${f.workflow.map(([label,description])=>`<li><strong>${esc(label)}</strong><p>${esc(description)}</p></li>`).join('')}</ol></section>`;
  }
  function identity(idea) {
    const r = idea.research;
    if(idea.collection==='current')return `${appliedPurpose(idea)}${appliedWorkflow(idea)}${proposalDownloads(idea)}${completeProposal(idea)}<header class="project-research-identity project-supporting-research"><span class="project-kicker">Supporting technical study</span><h3 class="project-technical-title">${esc(r.title)}</h3><p class="project-supporting-question">${esc(idea.question)}</p><h4>My technical motive</h4><p data-technical-motive>${esc(idea.appliedFraming.technicalMotive)}</p><div class="project-central-thesis"><h4>The claim to test</h4><p>${esc(r.thesis)}</p><small>A proposed improvement, still to be tested.</small></div><dl class="project-research-meta" data-applied-scope><div data-primary-topic><dt>Main topic · ${esc(idea.appliedScope.primaryTopic)}</dt><dd>${esc(idea.appliedScope.topicRationale)}</dd></div><div><dt>Place in the stack</dt><dd>${esc(idea.appliedScope.focus)}</dd></div></dl><div class="project-research-connection"><h4>Connection to your research</h4><p class="project-alignment" data-alignment="${esc(idea.alignment.tier)}"><b>${esc(idea.alignment.tier)}.</b> ${esc(idea.alignment.reason)}</p><p>${esc(idea.alignment.boundary)}</p></div>${r.terms?`<dl class="project-concept-terms" aria-label="Key terms explained">${r.terms.map(([term,meaning])=>`<div><dt>${esc(term)}</dt><dd>${esc(meaning)}</dd></div>`).join('')}</dl>`:''}</header>`;
    return `<header class="project-research-identity"><span class="project-kicker">Research framing</span><h3>${esc(r.title)}</h3>

      <div class="project-one-sentence"><h4>What I would build</h4><p>${esc(r.oneSentence)}</p></div>

      <div class="project-central-thesis"><h4>The claim to test</h4><p>${esc(r.thesis)}</p><small>A proposed improvement, still to be tested.</small></div>
      <dl class="project-research-meta"><div><dt>Research area</dt><dd>${esc(r.area)}</dd></div></dl>
      ${idea.collection==='current'?`<dl class="project-research-meta" data-applied-scope><div data-primary-topic><dt>Main topic · ${esc(idea.appliedScope.primaryTopic)}</dt><dd>${esc(idea.appliedScope.topicRationale)}</dd></div><div><dt>Place in the stack</dt><dd>${esc(idea.appliedScope.focus)}</dd></div></dl>`:''}
      <div class="project-research-connection"><h4>Connection to your research</h4><p class="project-alignment" data-alignment="${esc(idea.alignment.tier)}"><b>${esc(idea.alignment.tier)}.</b> ${esc(idea.alignment.reason)}</p><p>${esc(idea.alignment.boundary)}</p></div>
      ${r.terms ? `<dl class="project-concept-terms" aria-label="Key terms explained">${r.terms.map(([term,meaning])=>`<div><dt>${esc(term)}</dt><dd>${esc(meaning)}</dd></div>`).join('')}</dl>` : ''}</header>`;
  }
  function fitRubric(){
    const r=PROJECTS.comparison.fitRubric;
    return `<div class="project-fit-rubric"><p><b>${esc(r.title)}.</b> ${esc(r.authority)} Reviewed ${esc(r.reviewed)}.</p><p>${esc(r.basis)}</p><dl>${Object.values(r.criteria).map(c=>`<div><dt>${esc(c.label)}</dt><dd>${c.anchors.map((a,n)=>`<span><b>${n}:</b> ${esc(a)}</span>`).join('')}</dd></div>`).join('')}</dl><p>${esc(r.limitation)}</p></div>`;
  }
  function assessmentFits(idea){
    const r=PROJECTS.comparison.fitRubric;
    return `<section data-record-section class="project-fit-review"><h3 class="record-section-heading">Course fit: scores and context</h3><p>Reviewed ${esc(idea.assessmentReview.recorded)} using the same five-criterion rubric for every assessment. ${esc(idea.assessmentReview.basis)}</p><div class="project-fit-breakdown">${PROJECTS.workstreams.map(w=>{const f=idea.assessmentReview.fits[w.id],source=PROJECTS.facultySources[f.faculty.source];return `<section data-fit-review="${w.id}"><h4>${esc(w.course)} · ${f.score.toFixed(1)}/10</h4><dl>${Object.entries(r.criteria).map(([k,c])=>`<div><dt>${esc(c.label)}</dt><dd>${f.criteria[k]}/2</dd></div>`).join('')}</dl><p>${esc(f.rationale)}</p><p class="project-faculty-context" data-faculty-fit="${w.id}">${esc(f.faculty.rationale)} <a href="${esc(source.href)}" rel="noreferrer">${esc(source.label)}</a></p>${f.rawScore>f.cap?`<p class="project-fit-ceiling">Criteria sum: ${f.rawScore}/10. Requirement match limits this to ${f.cap}/10 (${esc(idea.courses[w.id].fit)}).</p>`:''}</section>`;}).join('')}</div><p>${idea.collection==='archive'&&!idea.archiveSource?'Historical Production/capstone fit ratings are preserved below; there was no historical numerical NLP rating.':idea.archiveSource?'Earlier planning review retained with the archived candidate; no assessment was selected.':'This is a new planning review. The three assessment fits are independent and do not select topics.'}</p></section>`;
  }
  function scorecard(idea) {
    const review=idea.provisionalReview;
    return `<section class="project-ranking-detail"><h3>${idea.collection==='archive'?'Earlier scores and priorities':'Planning estimates and priorities'}</h3><section data-record-section class="project-ranking-history"><h3 class="record-section-heading">${idea.collection==='archive'?'Earlier investigation order':'Why this assessment order'}</h3>${PROJECTS.workstreams.map(w=>`<section><h4>${esc(w.course)}</h4><p class="project-readiness-history">${idea.collection==='archive'?'Earlier readiness':'Assessment priority'}: #${idea.courses[w.id].readinessRank} of ${idea.collection==='archive'?(idea.archiveCohortSize||10):PROJECTS.collections.current.ids.length} (${esc(idea.courses[w.id].readinessRecorded)}). ${esc(idea.courses[w.id].readinessWhy)}</p></section>`).join('')}</section><h4>${idea.collection==='archive'?'Earlier':'Provisional'} estimates · out of 10</h4><p class="project-score-provenance">Recorded ${esc(review.recorded)}. ${esc(review.note)} <b>Higher risk is worse.</b> <a href="${esc(review.source)}">${idea.collection==='archive'?'Original assessment':'Dated planning basis'}</a></p><dl class="project-scorecard">${Object.entries(PROJECTS.comparison.scoreDimensions).map(([key,label])=>`<div data-score-dimension="${key}"><dt>${esc(label)}${idea.collection==='current'&&['production','capstone'].includes(key)?' · holistic estimate':''}</dt><dd>${review.scores[key].toFixed(1)}<small>/10</small></dd></div>`).join('')}</dl></section>`;
  }
  function researchChecks(idea,course){
    const study=idea.courses[course.id];
    return `<section data-record-section class="project-research" data-research-track="${course.id}"><h3 class="record-section-heading" aria-label="Study plan for ${esc(course.course)}"><span>Study plan</span></h3><div class="project-research-body"><p><b>${esc(study.effort)} effort.</b> ${esc(PROJECTS.comparison.effort[study.effort])}</p><p><b>Why consider it:</b> ${esc(idea.story.comparison[course.id][0])}</p><p><b>Main difficulty:</b> ${esc(idea.story.comparison[course.id][1])}</p><p><b>Next step: ${esc(study.gate)}.</b> ${esc(PROJECTS.comparison.gates[study.gate])}</p><dl class="project-comparison-fields">${Object.entries(PROJECTS.comparison.fields).map(([key,label])=>`<div data-comparison-field="${key}"><dt>${esc(label)}</dt><dd>${esc(study[key])}</dd></div>`).join('')}</dl></div></section>`;
  }

  function proposalDownloads(idea){
    if(!idea.proposalDownloads)return '';
    return `<section class="project-proposal-downloads" aria-label="Proposal PDFs for ${esc(idea.name)}"><h3>${idea.completeProposal?'Complete proposal and assessment extracts':'Assessment proposal PDFs'}</h3><p>${idea.completeProposal?'The complete development proposal preserves the full application. The three course extracts focus on distinct assessed contributions and follow their proposal rules.':'Separate drafts following each assessment’s proposal rules, with practical purpose, mechanism and evaluation preserved.'}${idea.proposalIdentityPending?' Author and team details still need confirmation.':''}</p><div class="project-pdf-actions">${idea.proposalDownloads.map(d=>`<button type="button" data-project-pdf="${esc(d.href)}" data-pdf-filename="${esc(d.filename)}" aria-label="Download ${esc(d.label)} PDF for ${esc(idea.name)}">${esc(d.label)} PDF</button>`).join('')}</div><p class="project-pdf-status" data-pdf-status role="status" aria-live="polite"></p></section>`;
  }
  function renderProjectStory(idea) {
    const story = idea.story;
    return `<div class="project-idea-detail">
      ${idea.collection==='archive'?'<p class="project-boundary"><b>Archived candidate.</b> Preserved from an earlier comparison. Its original framing and scores remain available; archiving is not an experiment result.</p>':''}${identity(idea)}
      ${idea.collection==='archive'?proposalDownloads(idea):''}
      <div class="project-story-intro">
        <div class="project-thesis"><h3>The problem</h3><p>${esc(story.problem)}</p></div>
        <div class="project-value"><h3>Why it matters</h3><p>${esc(story.value)}</p></div>
      </div>

      <section class="project-thesis-statement"><h3>${idea.collection==='current'?'How the supporting mechanism would work':'How it would work'}</h3><div class="project-mechanism"><p>${esc(story.architecture)}</p></div>${idea.research.mechanisms ? `<ol class="project-control-mechanisms">${idea.research.mechanisms.map(([label,text])=>`<li><strong>${esc(label)}</strong><p>${esc(text)}</p></li>`).join('')}</ol>` : ''}<p class="project-boundary"><b>Limits of this approach.</b> ${esc(idea.boundary)}</p></section>
      <section class="project-walkthrough" aria-label="Worked example"><h3>A worked example</h3><p class="project-example-label">Illustrative, not an experiment result.</p><ol>${story.walkthrough.map(([label, text]) => `<li><strong>${esc(label)}</strong><p>${esc(text)}</p></li>`).join('')}</ol></section>
      ${appliedEvidence(idea)}
      <section class="project-first-test"><h3>The first experiment</h3>${idea.appliedFraming&&idea.collection==='current'?`<p class="project-first-milestone"><b>First, establish the inputs.</b> ${esc(idea.appliedFraming.firstMilestone)}</p>`:''}<p>${esc(idea.research.firstExperiment)}</p>${idea.research.falsifier ? `<h4>What would disprove the proposed advantage?</h4><p>${esc(idea.research.falsifier)}</p>` : ''}</section>
      <section class="project-contributions" aria-label="Three distinct academic contributions"><h3>What each assessment could contribute</h3><p>Possible scopes, still to be selected. The Fall courses run together; the later individual capstone needs a distinct contribution.</p><div>${PROJECTS.workstreams.map(course => `<article data-contribution="${course.id}"><div><span>${course.id === 'capstone' ? 'Later semester' : 'Fall · 14 weeks'}</span><h4>${esc(course.course)}</h4></div><div><strong class="project-study-question">${esc(idea.courses[course.id].question)}</strong><p>${esc(story.contribution[course.id])}</p>${researchChecks(idea,course)}</div></article>`).join('')}</div>${assessmentFits(idea)}</section>
      <section class="project-thesis-status"><h3>Evidence and open questions</h3><p><b>${esc(idea.researchState.stage==='Scoping'?'Defining the study':idea.researchState.stage)}.</b> ${esc(idea.researchState.resultStatus)}.</p><p>${esc(idea.researchState.question)}</p><p>${esc(idea.gap)}</p><p>${esc(idea.researchState.literatureStatus)}. ${esc(idea.researchState.dataStatus)}.</p><div class="project-evidence-links">${idea.sources.map(source=>`<a href="${esc(source.href)}" rel="noreferrer">${esc(source.label)}</a>`).join(' · ')}</div><p><a href="${esc(idea.workspace)}">Evidence, data and experiment records →</a></p></section>
      ${scorecard(idea)}
      <footer class="project-story-footer"><a href="${esc(idea.href)}">Full research brief →</a></footer>
    </div>`;
  }

  function topicMap() {
    const map = PROJECTS.topicMap;
    return `<section data-project-topic-map aria-label="Supporting AI topics"><h3>Supporting AI topics</h3><p>${esc(map.summary)}</p><dl class="project-connection-key">${map.topics.map(t=>`<div><dt>${esc(t.label)}</dt><dd>${esc(t.meaning)}<br>${esc(t.coverage)}</dd></div>`).join('')}</dl><p data-topic-coverage-gap><b>Coverage and open gates.</b> ${esc(map.gap)}</p><p>${esc(map.crossCutting)}</p><a href="${esc(map.source)}">Topic map and research check</a></section>`;
  }

  function decisionContext() {
    const d = PROJECTS.direction, a = PROJECTS.selectionApproach;
    return `<section class="project-direction" aria-label="Research direction and academic context"><section data-record-section class="project-decision-context"><h3 class="record-section-heading"><b>Research area locked.</b> ${esc(d.title)}.</h3><div><p data-selection-objective>${esc(a.objective)}</p><p>${esc(a.strength)}</p><p data-overlap-rule>${esc(a.overlap.rule)}</p><p>${esc(d.question)}</p><p>${esc(d.meaning)}</p><p>${esc(d.lens)}</p>${topicMap()}<dl class="project-connection-key"><div><dt>Direct</dt><dd>Studies the locked state and control question.</dd></div><div><dt>Related</dt><dd>Studies a supporting part of that question.</dd></div><div><dt>Adjacent</dt><dd>Shares a reliability concern; the connection still needs testing.</dd></div><div><dt>Alternative</dt><dd>A different research direction, kept for comparison.</dd></div></dl><p>${esc(PROJECTS.decisionPolicy.resultStatus)}</p><a href="${esc(d.source)}">Research decision and sources</a></div></section></section>`;
  }

  window.MAAI_PROJECT_PRESENTATION = { story: renderProjectStory, identity, scorecard, decisionContext, fitRubric, completeProposal, proposalContents };
})();
