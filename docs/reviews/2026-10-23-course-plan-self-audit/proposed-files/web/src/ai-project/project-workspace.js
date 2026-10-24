(() => {
  const P = window.MAAI_PROJECTS;
  const tracks = ['nlp', 'production', 'capstone'];
  const tabs = [['implementation','01','Master Proposal · AI in Production'],['nlp-proposal','02','Applied NLP'],['appendix','03','Supporting']];
  const sections = ['appendix', 'proposal', 'academic', 'presentation', 'implementation', 'blueprint', 'production-proposal', 'nlp-proposal', 'versions', 'requirements', 'overview', ...tracks];
  const sectionId = section => section === 'overview' ? 'proposal' : sections.includes(section) ? section : 'implementation';
  const panelId = section => ['blueprint','proposal','overview'].includes(section) ? 'implementation' : ['appendix','presentation','implementation','production-proposal','nlp-proposal'].includes(section) ? section : tracks.includes(section) || ['academic','versions','requirements'].includes(section) ? 'academic' : 'implementation';
  const esc = value => String(value ?? '').replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;').replaceAll("'", '&#39;');
  const primaryPanel = panel => ['academic','production-proposal'].includes(panel) ? 'appendix' : panel;
  function documentStatus(panel, fallback) {
    if(panel==='implementation')return 'AI in Production · Master v2.6 · Not submitted';
    if(panel==='nlp-proposal')return 'Applied NLP · NLP study within Saqr · Not submitted';
    if(panel==='production-proposal')return 'AI in Production course companion · v2.6 alignment';
    if(panel==='academic')return 'Academic plan · Supporting material';
    if(panel==='appendix')return 'Supporting · Appendix and planning material';
    return fallback;
  }
  function supportingNavigation(panel) {
    const documents=[['appendix','Supporting Appendix'],['academic','Academic plan'],['production-proposal','AI in Production course companion · v2.6 alignment']];
    const links=documents.map(([id,label])=>`<a href="#view=projects&project=${id}" data-supporting-document="${id}"${panel===id?' aria-current="page"':''}>${label}</a>`).join(' · ');
    const archive=panel==='production-proposal'?'<p class="small-note" data-production-archive-note><strong>Course companion aligned to Master v2.6.</strong> Master v2.6 remains the intended main AI in Production submission. <a href="/docs/assessments/ai_in_production/archive/2026-10-19-course-draft/proposal-draft.md" target="_blank" rel="noopener">Read the preserved earlier course draft</a>. <a href="#view=projects&project=implementation" data-supporting-document="implementation">Open Master Proposal →</a></p>':'';
    return `<div class="sourcing-study" data-supporting-documents><p class="small-note"><strong>Supporting documents:</strong> ${links}</p>${archive}</div>`;
  }
  const assetUrl = path => {
    const scriptSource=globalThis.document?.currentScript?.src;
    const appRoot=scriptSource?new URL('.',scriptSource):new URL('/',globalThis.location?.href||'http://localhost/');
    return new URL(String(path).replace(/^\/+/,''),appRoot).href;
  };
  // Shared by browser downloads and the generated named PDF copies.
  const pdfDownloadNames=Object.freeze({
    "/src/ai-project/proposal-pdfs/autonomous-sourcing-academic-plan.pdf": "autonomous_sourcing_academic_plan_mohammad_abujafar.pdf",
    "/src/ai-project/proposal-pdfs/harness-executive-control-nlp.pdf": "autonomous_sourcing_applied_nlp_proposal_mohammad_abujafar.pdf",
    "/src/ai-project/supporting-appendix-business-methods-and-nlp-foundations.pdf": "autonomous_sourcing_supporting_appendix_mohammad_abujafar.pdf",
    "/src/ai-project/proposal-pdfs/autonomous-sourcing-implementation-baseline.pdf": "autonomous_sourcing_implementation_baseline_mohammad_abujafar.pdf",
    "/src/ai-project/proposal-pdfs/autonomous-market-research-and-supplier-sourcing-full.pdf": "autonomous_sourcing_master_proposal_mohammad_abujafar.pdf",
    "/src/ai-project/proposal-pdfs/autonomous-sourcing-ai-it-blueprint.pdf": "autonomous_sourcing_ai_it_blueprint_mohammad_abujafar.pdf",
    "/src/ai-project/proposal-pdfs/harness-executive-control-production.pdf": "autonomous_sourcing_ai_in_production_assessment_summary_mohammad_abujafar.pdf",
    "/src/ai-project/proposal-pdfs/autonomous-sourcing-ai-in-production-proposal.pdf": "autonomous_sourcing_ai_in_production_proposal_mohammad_abujafar.pdf",
    "/src/ai-project/proposal-pdfs/autonomous-sourcing-project-and-blueprint.pdf": "autonomous_sourcing_project_and_ai_it_blueprint_mohammad_abujafar.pdf",
    "/src/ai-project/proposal-pdfs/harness-executive-control-capstone.pdf": "autonomous_sourcing_individual_capstone_proposal_mohammad_abujafar.pdf"
});
  const pdfFilename=file=>pdfDownloadNames[file.href]||file.filename;
  const implementationPdf={href:'/src/ai-project/proposal-pdfs/autonomous-market-research-and-supplier-sourcing-full.pdf',filename:'autonomous-market-research-and-supplier-sourcing-full.pdf'};
  const academicPdf={href:'/src/ai-project/proposal-pdfs/autonomous-sourcing-academic-plan.pdf',filename:'autonomous-sourcing-academic-plan.pdf'};
  const productionPdf={href:'/src/ai-project/proposal-pdfs/autonomous-sourcing-ai-in-production-proposal.pdf',filename:'autonomous-sourcing-ai-in-production-proposal.pdf'};
  const nlpProposalHeadings=['Motivation and objectives','Expected impact','Proposed approach and data','Evaluation','Expected deliverables'];
  const implementationInline = value => String(value ?? '').split(/(\[[^\]]+\]\([^)]+\)|\*\*[^*]+\*\*|`[^`]+`)/g).map(part=>{
    const link=part.match(/^\[([^\]]+)\]\(([^)]+)\)$/);
    if(link)return `<a href="${esc(link[2])}">${esc(link[1])}</a>`;
    if(part.startsWith('**')&&part.endsWith('**'))return `<strong>${esc(part.slice(2,-2))}</strong>`;
    if(part.startsWith('`')&&part.endsWith('`'))return `<code>${esc(part.slice(1,-1))}</code>`;
    return esc(part);
  }).join('');
  const project = () => P.ideas.find(i => i.slug === P.projectFocus.id && i.collection === 'current');
  const names = {nlp: 'Applied NLP', production: 'AI in Production', capstone: 'Individual capstone'};
  const supportingAppendixPdf={href:'/src/ai-project/supporting-appendix-business-methods-and-nlp-foundations.pdf',filename:'supporting-appendix-business-methods-and-nlp-foundations.pdf'};
  function download(i, track, label) {
    const file = track === 'appendix' ? supportingAppendixPdf : track === 'academic' ? academicPdf : track === 'implementation' ? implementationPdf : track === 'production' ? productionPdf : i.proposalDownloads.find(f => f.track === track);
    return `<div class="sourcing-download" data-download-group><button type="button" class="sourcing-button ${['full','implementation'].includes(track) ? 'is-primary' : ''}" data-project-pdf="${esc(file.href)}" data-pdf-filename="${esc(pdfFilename(file))}" data-pdf-track="${track}"><span data-pdf-label${label==='Full business proposal PDF'?' style="white-space:normal;min-width:0;max-width:84px"':''}>${esc(label)}</span> <span data-pdf-icon aria-hidden="true">↓</span></button><p class="sourcing-download-status" role="status" aria-live="polite" data-pdf-status></p></div>`;
  }
  function academicPlan(i) {
    const blocks=[], e=i.proposal.editorial;
    const heading=(level,text,academicRole='')=>blocks.push({kind:'heading',level,text,...(academicRole?{academicRole}:{})});
    const paragraph=(text,academicRole='')=>blocks.push({kind:'paragraph',text,...(academicRole?{academicRole}:{})});
    const leads={
      nlp:'This contribution studies the language-understanding component of the sourcing service. It tests whether requests, supplier evidence and quotations can be interpreted without losing important conditions or making conclusions that the documents do not support.',
      production:'This contribution studies deployment and operation of the five-agent sourcing service for full-case delegation, direct specialist work and inspectable outcomes. It tests reliability under increasing workload, delayed replies, changing requirements and process failures while preserving buyer authority and declared quality, latency, throughput and total-cost limits.',
      capstone:'The later individual capstone is the complete sourcing project, including the model. It integrates market research, autonomous routine supplier communication, offer comparison, accumulated supplier and pricing knowledge, and the inference-time Adaptive Context Controller. A separate SFT and DPO study tests model specialization while holding the ACC fixed.'
    };
    const journey={
      project:{title:i.appliedFraming.label,text:'One applied sourcing project supports three distinct academic contributions.'},
      start:{title:'Confirm one credible case and the access needed to run it',text:i.appliedFraming.firstMilestone},
      nlp:{title:'Applied NLP',text:'Studies whether requests, supplier evidence and quotations can be interpreted without losing conditions or making unsupported conclusions.',points:['Build: labelled corpus and grounded extraction/retrieval pipeline','Evaluate: fixed documents and replayed messages','Boundary: does not require live mailbox deployment']},
      production:{title:'AI in Production',text:'Studies reliable deployment and operation of the five-agent sourcing service under workload, changed requirements, delayed replies and failures.',points:['Build: shared five-role workflow, buyer controls and Model Service','Evaluate: controlled runtime replay plus real-model quality, latency and cost','Boundary: independent of NLP results; buyer retains commercial authority']},
      capstone:{title:'Full project integration and model specialization',text:'Integrates the complete system, adds new individual work and tests SFT/DPO model specialization on fresh cases while keeping the ACC fixed.'},
      technical:['NLP + retrieval construct state','Assessment finds missing, stale or conflicting context','ACC selects an inference-time response','Workflow validates and executes']
    };
    const learningSource=i.academicReference?.learningMap||i.completeProposal.blocks.find(block=>block.kind==='table'&&block.headers?.join('|')==='Phase / component|AI knowledge applied|Evidence produced');
    if(!learningSource||learningSource.rows.length!==14)throw new Error('Academic learning map requires the 14 approved Master Proposal rows');
    const academicHomes=['Applied NLP','Applied NLP',...Array(5).fill('AI in Production'),...Array(3).fill('Shared foundation'),...Array(4).fill('Later capstone')];
    const phaseStarts=new Map([[0,'Phase 1 · Build and evaluate the sourcing system'],[7,'Phase 2 · Build reusable knowledge and reviewed experience'],[11,'Phase 3 · Later post-training model specialization and evaluation']]);
    const learningMap={
      headers:['Main academic home','Project component','AI knowledge I will learn or apply','Evidence I will produce'],
      phases:[]
    };
    learningSource.rows.forEach((row,index)=>{
      if(phaseStarts.has(index))learningMap.phases.push({label:phaseStarts.get(index),rows:[]});
      learningMap.phases.at(-1).rows.push({home:academicHomes[index],component:row[0],knowledge:row[1],evidence:row[2]});
    });
    heading(2,'1. How the academic work fits together');
    paragraph('ACADEMIC_JOURNEY_MAP');
    heading(3,'1.1 One project, three academic contributions');
    paragraph('The Academic Plan separates one complete sourcing project into three assessed contributions. Applied NLP studies whether requests, quotations and supplier evidence can be interpreted without losing conditions or making unsupported conclusions. AI in Production studies whether the five-agent sourcing service can be deployed and operated reliably under workload, delayed replies, changed requirements and failures while preserving buyer authority and operating limits. The later individual capstone integrates the complete system, adds model specialization and evaluates new individual work on fresh cases.');
    paragraph('The two Fall projects run concurrently and remain independently evaluable. Applied NLP uses fixed documents and replayed messages. AI in Production isolates runtime faults with structured updates and a fixed language component, and uses real model calls to measure serving quality, latency and cost. Neither assessment depends on successful results from the other.');
    paragraph('Any Fall work reused in the capstone must be attributed and permitted by applicable faculty rules. The capstone must add new individual integration and fresh system and model evaluation. Faculty approval, supervision, data access and compute remain unconfirmed.');
    heading(3,'1.2 How context control fits inside the project');
    paragraph('As requests, quotations and conversations change over time, the system must keep the current decision state accurate. NLP and retrieval interpret the evidence and construct that state. Context assessment flags missing, conflicting, stale, ambiguous or unsupported information. The Adaptive Context Controller then chooses a bounded response before the workflow validates and executes it. The ACC remains separate from NLP, the inference engine and the agent runtime. Later SFT and DPO work tests model specialization while the ACC stays fixed.');
    paragraph(`**Working ACC/controller study title:** ${i.research.title}`);
    paragraph(`**Working research question:** ${i.question}`);
    const requirements=(n,track)=>{
      const workstream=P.workstreams.find(w=>w.id===track);
      heading(3,`${n}.5 Course requirements and sources`,'requirements');paragraph(`${workstream.course} · ${workstream.owner}`,'requirements');
      blocks.push({kind:'table',headers:['Item','Recorded requirement'],rows:[['Timing',workstream.deadline],[track==='capstone'?'Suggested preparation':'Submission',workstream.deliverable],['Ownership',workstream.ownership]]});
      paragraph(`[${track==='capstone'?'Supervision message':'Official brief'}](${workstream.official}) · [${track==='capstone'?'Programme rules':'Syllabus'}](${workstream.requirementsSource}) · [Course plan](${workstream.href})`,'sources');
      paragraph(`ACADEMIC_DOWNLOAD_${track}`,'download');
    };
    const nlp=i.courses.nlp;
    heading(2,'2. Applied NLP');
    heading(3,'2.1 Academic purpose and research question');paragraph(leads.nlp);
    paragraph(`**Proposed course title:** ${e.assessmentTitles.nlp}`);
    paragraph(`**Research question:** ${nlp.question}`);
    heading(3,'2.2 Proposed artifact and role in the system');
    paragraph('The project will deliver a permitted, labelled set of requests, supplier records, quotations and linked correspondence, together with an evidence-grounded extraction and matching pipeline. Within the complete sourcing system, this pipeline supplies language understanding to five specialist roles: sourcing-brief development, market research, supplier qualification, supplier outreach and bounded negotiation, and commercial comparison. This assessment evaluates retrieval, extraction and evidence support; workflow reliability and procurement scoring remain separate.');
    heading(3,'2.3 Method and evidence');
    paragraph('Development data will be used for prompt and schema adaptation before evidence-grounded extraction is tested. Lexical search will be compared with semantic or hybrid retrieval. A small relation classifier or reranker will be trained only if the available labels are sufficient. Arithmetic, unit normalization and explicit mandatory-condition checks remain deterministic.');
    paragraph('The evidence base will use permitted authentic requests, quotations and correspondence, together with public supplier and catalog material and relevant official sources. Labels will identify requirements, commercial conditions, supporting passages and the final case state. Replayed messages and sandbox mailboxes will represent delays, revisions and interruptions. Simulation can test the method but cannot establish live sourcing value.');
    heading(3,'2.4 Evaluation design');
    paragraph('The study will compare lexical with semantic or hybrid retrieval, direct with evidence-constrained extraction, and prompted relation labels with a small supervised classifier or reranker where feasible. It will measure critical-condition precision and recall, quotation-field accuracy, retrieval quality, source support and unsupported suitability conclusions.');
    paragraph('Source-span constraints and relation or condition features will be removed separately to test their contribution. Documents, model access and development budgets will be matched across comparisons. The simpler baseline will be retained unless added grounding or adaptation improves held-out condition accuracy and source support enough to justify its cost. Fixed documents and replayed messages keep this evaluation independent of mailbox deployment. Preliminary results are not required for the proposal.');
    requirements(2,'nlp');

    const production=i.courses.production;
    heading(2,'3. AI in Production');
    heading(3,'3.1 Academic purpose and research question');paragraph(leads.production);
    paragraph(`**Proposed course title:** ${e.assessmentTitles.production}`);
    paragraph(`**Research question:** ${production.question}`);
    heading(3,'3.2 Proposed system artifact');
    paragraph('Deploy and operate the five-agent sourcing service for full-case delegation, direct specialist work and inspectable outcomes. Use one durable case, buyer mandate, shared Model Service, explicit role handoffs and deterministic action/commercial gates. NLP/retrieval construct state; assessment emits signals; ACC selects a bounded response before workflow validation. Controlled structured-event replays with a fixed language component isolate runtime faults; real model calls measure model-facing quality, latency, structured-output failures and full cost. Evaluate ACC separately under matched conditions.');
    heading(3,'3.3 Method and evidence');
    paragraph('Five bounded specialist agents cover the brief, market research, qualification, outreach and negotiation, and commercial intelligence. Buyers can delegate a case or enter through a specialist while retaining shared requirements, evidence and authority. Routine supplier exchanges are autonomous inside a confirmed mandate. Buyers control material requirement changes, exceptions and commercial decisions. Outlook/Microsoft 365 and the complete live communications workspace remain planned integration work; buyer-approved award/rejection notices remain a separate planned extension beyond quotation readiness.');
    paragraph('BPMN will describe process steps, messages, waits and exceptions; DMN will define eligibility and escalation rules; W3C PROV will record evidence lineage; MCDA and rated-criteria guidance will support offer comparison; and NIST AI RMF will guide risk identification, testing and monitoring. The current authoritative links remain attached to these methods.');
    if(i.proposal.specialists)paragraph(i.proposal.specialists.references.map(([label,href])=>`[${label}](${href})`).join(' · '),'sources');
    paragraph('A proposed same-image API and case worker share persistent case records, source files, outbox and accounting receipts on one host. A separate finite public-collection worker remains isolated from private cases and mailbox access. One validated runtime model is accessed through Model Service; K2 is the preferred candidate family, not a validated endpoint. Buyer, operator, data/model owner and release-owner responsibilities govern access, incidents and release. Record outbound intents, reconcile uncertain sends and recheck current authority before execution. Evaluate workload, failures, monitoring and backup/rollback in separate development, replay and permitted pilot environments; simulation alone cannot establish live sourcing value.');
    heading(3,'3.4 Evaluation design');
    paragraph('The study will measure usable packages, mandatory-condition coverage, buyer work and corrections where observed, direct-task continuation, duplicate or unauthorized effects, recovery, stale actions, serving quality, latency, throughput and full cost including failed/incomplete work. The unchanged controller study compares four systems: a fixed sourcing workflow; a general agent with case isolation, versioning and retrieval; full context refresh; and the same agent with ACC. Match model, tools, evidence and total operating budget. Preserve 40 episodes: 12 development, 8 validation and 20 held-out cases; 20 cases × 4 variants × 3 repeats gives 240 main runs.');
    paragraph('Compare adaptive and fixed interventions and full refresh using the same agent and evidence store. Count missed errors, unnecessary interventions and all recovery cost; budget ablations separately from the 240 main runs. Retain the stronger simpler baseline unless adaptation justifies its quality and full cost. Structured-event tests isolate runtime behavior independently of NLP progress; real-model calls establish model-facing serving measurements. Freeze acceptance limits, labels and resources before held-out execution. Reduced buyer effort and any advantage over SAP remain hypotheses, not reported results.');
    requirements(3,'production');

    const capstone=i.courses.capstone;
    heading(2,'4. Full individual capstone');
    heading(3,'4.1 Academic purpose and individual contribution');paragraph(leads.capstone);
    paragraph('The capstone will deliver the integrated system and a reviewed sourcing-decision dataset. Any inherited Fall work must be attributed and reused only under applicable faculty conditions. New individual integration and fresh system and model evaluation across the five specialist roles must demonstrate the capstone contribution.');
    heading(3,'4.2 Model-specialization question');
    paragraph(`**Working model-specialization study title:** ${capstone.workingStudyTitle}`);
    paragraph(`**Focused model-training question:** ${capstone.question}`);
    paragraph(`**Hypothesis:** ${capstone.hypothesis}`);
    heading(3,'4.3 Method and evidence');
    paragraph('Select one feasible K2 starting checkpoint after checking its licence, sourcing-task quality, response and tool format, training resources and serving requirements. Base K2 means that selected version before this project’s sourcing-specific training; it may already include general instruction or reasoning training. Use a strong prompt, then create one SFT checkpoint from reviewed sourcing demonstrations. From that same SFT checkpoint, create two alternatives: SFT plus DPO, and further SFT on the preferred answers without DPO. Keep the ACC policy, tools, response format, assessment thresholds and any model used for assessment fixed. Evaluation will use fresh cases, with a separately budgeted transfer test where feasible. If no K2 candidate passes the gate, revise the model-family decision explicitly.');
    paragraph('The dataset will use permitted sourcing cases, correct demonstrations and preferred and rejected alternatives with decision-time evidence and reviewer judgments. Fresh capstone cases will remain separate from both Fall studies, and related requests, suppliers and revision chains will be grouped to prevent leakage. The author will lead domain review; a second reviewer, data permissions, review capacity and compute remain unconfirmed.');
    heading(3,'4.4 Evaluation design');
    paragraph('The complete system will be evaluated on usable sourcing packages, mandatory-condition coverage, buyer intervention, recovery and full operating cost using fresh cases. Individual decision tests give every model the same request, decision-time evidence and permitted actions. Complete workflow tests share starting records, permitted sources, replayed event schedules, communication opportunities and operating limits; later evidence may differ because model choices can lead to different searches or follow-ups.');
    paragraph('Compare four versions built from one selected K2 starting checkpoint: strong-prompt base; the same base after SFT; the same SFT checkpoint plus DPO; and the same SFT checkpoint trained further on the preferred answers without DPO. Score unsupported conclusions, mandatory-condition errors, appropriate, missed and unnecessary clarification or escalation, ordinary-case regressions, sourcing-package quality and full cost. The fourth alternative tests benefit beyond more preferred-answer SFT, but DPO also uses rejected answers and preference relationships, so it cannot isolate every training-information difference. Accumulated knowledge will be evaluated separately so it cannot be mistaken for a training benefit.');
    paragraph('The prompted or supervised baseline will be retained if DPO fails to improve held-out decision quality enough to justify its full cost, causes unacceptable regressions or lacks credible independent evaluation. Negative and inconclusive outcomes will be reported. Final scope and supervision remain unconfirmed.');
    requirements(4,'capstone');
    heading(2,'5. What I will learn and apply');
    heading(3,'Master project-to-knowledge map');
    paragraph('This master map connects the project work to the AI knowledge you will learn or apply and the evidence that will show it. The academic-home labels organize the map inside this plan; they do not replace the official syllabi or promise that every item is taught only in one course.');
    paragraph('ACADEMIC_LEARNING_MAP');
    paragraph('Sources retained with the table: Applied NLP syllabus, AI in Production syllabus and the AI Brain concept map. Conditional items still depend on data, compute and separately funded evaluation.');
    heading(2,'6. First implementation and access');heading(3,'The starting scope');paragraph(i.appliedFraming.access);
    heading(3,'First milestone');paragraph(i.appliedFraming.firstMilestone);
    const typography={};
    blocks.forEach((b,index)=>{
      if(b.kind==='heading'&&b.level===3)typography[index]={tone:/Academic purpose|One project/.test(b.text)?'purpose':'heading',variant:'subheading'};
      if(b.kind==='paragraph'&&/^\*\*(Research question|Working research question|Focused model-training question):/.test(b.text))typography[index]={tone:'heading',variant:'question'};
      if(b.kind==='paragraph'&&/^\*\*Hypothesis:/.test(b.text))typography[index]={tone:'purpose',variant:'labelled'};
    });
    return {source:i.academicReference?.source||i.completeProposal.source,sourceHash:i.academicReference?.sourceHash||i.completeProposal.sourceHash,blocks,visuals:{example:[],evaluation:{},typography},journey,learningMap};
  }
  function academicJourney(journey,blockIndex) {
    const action=(number,label)=>`<a href="#academic-section-${number}" data-academic-map-jump="${number}">${esc(label)}</a>`;
    const artwork={
      project:['/src/ai-project/assets/proposal-artwork/academic-plan-project-system-v1-2026-10-05.png','Global market, supplier nodes and an evidence-backed sourcing record'],
      start:['/src/ai-project/assets/proposal-artwork/academic-plan-access-gate-v1-2026-10-05.png','A verified sourcing case passing through an access gate'],
      nlp:['/src/ai-project/assets/proposal-artwork/academic-plan-applied-nlp-personal-v1-2026-10-05.png','The student studies sourcing requests, supplier evidence and quotations through an evidence-grounded Applied NLP workflow'],
      production:['/src/ai-project/assets/proposal-artwork/academic-plan-ai-production-personal-v1-2026-10-05.png','The student builds and monitors a durable sourcing workflow with persistent state and recovery controls'],
      capstone:['/src/ai-project/assets/proposal-artwork/academic-plan-capstone-kc-personal-v1-2026-10-05.png','The student walks toward the MBZUAI Knowledge Center for the later individual capstone'],
      technical:['/src/ai-project/assets/proposal-artwork/academic-plan-acc-thread-v1-2026-10-05.png','Context-quality checks feeding the Adaptive Context Controller and workflow validation']
    };
    const visual=key=>`<figure class="academic-journey-visual"><img src="${assetUrl(artwork[key][0])}" alt="${esc(artwork[key][1])}" decoding="async"></figure>`;
    const lane=(kind,number,label,item)=>`<article class="academic-journey-lane academic-journey-${kind}">${visual(kind)}<small>${esc(label)}</small><h4>${esc(item.title)}</h4><p>${esc(item.text)}</p><ul>${item.points.map(point=>`<li>${esc(point)}</li>`).join('')}</ul>${action(number,`Read full Section ${number}`)}</article>`;
    return `<section class="academic-journey academic-journey-executive" data-academic-journey data-proposal-block="${blockIndex}" aria-labelledby="academic-journey-title">
      <header class="academic-journey-heading"><div><small>Academic Plan at a glance</small><h3 id="academic-journey-title">One project, two Fall studies, one later capstone</h3></div><span>Internal journey only</span></header>
      <div class="academic-journey-map">
        <span class="academic-journey-axis" aria-hidden="true"></span>
        <article class="academic-journey-anchor"><div><small>Academic anchor · one complete project</small><strong>${esc(journey.project.title)}</strong><p>${esc(journey.project.text)}</p></div>${visual('project')}</article>
        <article class="academic-journey-start">${visual('start')}<div><small>Starting gate · before evaluation</small><strong>${esc(journey.start.title)}</strong><p>${esc(journey.start.text)}</p>${action(6,'Read full Section 6')}</div></article>
        <p class="academic-journey-parallel">Fall 2026 · concurrent and independently evaluable</p>
        <div class="academic-journey-lanes">${lane('nlp',2,'Section 2 · language and evidence',journey.nlp)}${lane('production',3,'Section 3 · runtime and reliability',journey.production)}</div>
        <span class="academic-journey-merge" aria-hidden="true"></span>
        <article class="academic-journey-capstone">${visual('capstone')}<div><small>Section 4 · later final semester · individual</small><strong>${esc(journey.capstone.title)}</strong><p>${esc(journey.capstone.text)}</p>${action(4,'Read full Section 4')}</div></article>
        <article class="academic-journey-thread">${visual('technical')}<div><small>Technical thread inside the complete sourcing project</small><strong>Keep the contribution boundaries visible</strong><ol>${journey.technical.map(step=>`<li>${esc(step)}</li>`).join('')}</ol></div></article>
      </div>
    </section>`;
  }
  function academicLearningTable(learningMap,blockIndex) {
    return `<table class="academic-learning-map" data-academic-learning-map data-proposal-block="${blockIndex}" role="table"><thead role="rowgroup"><tr role="row">${learningMap.headers.map(header=>`<th scope="col" role="columnheader">${esc(header)}</th>`).join('')}</tr></thead>${learningMap.phases.map(phase=>`<tbody role="rowgroup"${phase.label.startsWith('Phase 3')?' data-project-a4-keep-together':''}><tr class="academic-learning-phase" data-project-a4-keep-with-next role="row"><th colspan="4" scope="rowgroup">${esc(phase.label)}</th></tr>${phase.rows.map(row=>`<tr class="academic-learning-component" role="row"><td data-label="${esc(learningMap.headers[0])}">${esc(row.home)}</td><td data-label="${esc(learningMap.headers[1])}">${implementationInline(row.component)}</td><td data-label="${esc(learningMap.headers[2])}">${implementationInline(row.knowledge)}</td><td data-label="${esc(learningMap.headers[3])}">${implementationInline(row.evidence)}</td></tr>`).join('')}</tbody>`).join('')}</table>`;
  }
  function academicDocument(i,standalone) {
    const full=academicPlan(i),blockTracks=[],blockSections=[];let track='',section='';
    full.blocks.forEach((b,n)=>{
      if(b.kind==='heading'&&b.level===2){section=b.text.match(/^(\d+)\./)?.[1]||section;track=tracks[Number(section)-2]||'';}
      blockTracks[n]=track;blockSections[n]=section;
    });
    let html=window.MAAI_PROJECT_PRESENTATION.completeProposal({...i,completeProposal:full},{inlineDocument:true})
      .replaceAll('proposal-section-','academic-section-').replaceAll('proposal-subsection-','academic-subsection-')
      .replace('data-complete-proposal','data-academic-document').replace(/ data-source-hash="[^"]*"/,'')
      .replace(/data-proposal-block="(\d+)"/g,(attribute,n)=>{
        const track=blockTracks[n],section=blockSections[n],b=full.blocks[n];
        return attribute+(section?` data-academic-section="${section}"`:'')+(b.academicRole?` data-academic-role="${esc(b.academicRole)}"`:'')+(track?` data-academic-track="${track}"`:'')+(track&&b.kind==='heading'&&b.level===2?` data-assessment="${track}"`:'')+(b.kind==='table'?` data-obligation="${track}"`:'')+(b.kind==='paragraph'&&/^\*\*(Research question|Focused model-training question):/.test(b.text)?` data-assessment-question="${track}"`:'');
      });
    const journeyIndex=full.blocks.findIndex(block=>block.kind==='paragraph'&&block.text==='ACADEMIC_JOURNEY_MAP');
    const learningIndex=full.blocks.findIndex(block=>block.kind==='paragraph'&&block.text==='ACADEMIC_LEARNING_MAP');
    html=html.replace(new RegExp(`<p[^>]*data-proposal-block="${journeyIndex}"[^>]*>ACADEMIC_JOURNEY_MAP</p>`),academicJourney(full.journey,journeyIndex));
    html=html.replace(new RegExp(`<p[^>]*data-proposal-block="${learningIndex}"[^>]*>ACADEMIC_LEARNING_MAP</p>`),academicLearningTable(full.learningMap,learningIndex));
    for(const track of tracks)html=html.replace(new RegExp(`<p[^>]*>ACADEMIC_DOWNLOAD_${track}</p>`),'');
    return '<p class="small-note" data-course-revision-note>Academic plan updated 19 October 2026 to match the revised Production draft. Applied NLP and capstone contributions remain distinct. PDF/PPT downloads retain their previous approved versions.</p>'+html;
  }
  function editorialA4Folio(sheet,page,total) {
    const number=String(page).padStart(2,'0'),totalLabel=String(total).padStart(2,'0');
    const footer=sheet.querySelector('.project-a4-sheet-folio');
    if(!footer)return;
    footer.setAttribute('aria-label',`Reading page ${number} of ${totalLabel}`);
    footer.querySelector('[data-project-a4-page]').textContent=number;
    footer.querySelector('[data-project-a4-total]').textContent=totalLabel;
  }
  function restoreEditorialDocument(documentNode) {
    if(!documentNode?._a4SourceMarkup)return;
    documentNode.innerHTML=documentNode._a4SourceMarkup;
    delete documentNode.dataset.a4PagesReady;
    delete documentNode.dataset.a4PageCount;
  }
  function paginateEditorialDocument(root,panel) {
    if(root.dataset.semanticBody==='true')return;
    if(!['academic','implementation'].includes(panel))return;
    const documentNode=root.querySelector(panel==='academic'?'[data-academic-document]':'[data-complete-proposal]');
    if(!documentNode)return;
    documentNode._a4SourceMarkup ||= documentNode.innerHTML;
    if(window.innerWidth<=960){restoreEditorialDocument(documentNode);return;}
    if(documentNode.dataset.a4PagesReady==='true')return;
    restoreEditorialDocument(documentNode);
    const source=[...documentNode.children];
    const sectionName=panel==='academic'?'Academic plan':'Master Proposal';
    let current=null,currentSection='';
    const pages=[];
    const newPage=()=>{
      const sheet=document.createElement('section');
      sheet.className='project-a4-sheet';
      sheet.dataset.projectA4Sheet=panel;
      sheet.innerHTML=`<div class="project-a4-sheet-body"></div><footer class="project-a4-sheet-folio"><span>${sectionName}</span><span>Page <strong data-project-a4-page></strong> / <span data-project-a4-total></span></span></footer>`;
      sheet.dataset.section=currentSection;
      pages.push(sheet);documentNode.append(sheet);current=sheet.querySelector('.project-a4-sheet-body');
      return current;
    };
    const fits=()=>current.scrollHeight<=current.clientHeight+1;
    const continuation=label=>{
      const marker=document.createElement('div');marker.className='project-a4-continuation';marker.dataset.continuationLabel=label;marker.setAttribute('aria-hidden','true');return marker;
    };
    const freshContinuation=label=>{newPage();current.append(continuation(label));};
    const splitTable=(table,hostFactory,label,nextFactory=()=>{freshContinuation(label);return current;})=>{
      const rowEntries=[...table.tBodies].flatMap((body,group)=>[...body.rows].map(row=>({row,body,group})));
      let firstFragment=true;
      const shell=host=>{
        const clone=table.cloneNode(false);
        if(!firstFragment)clone.removeAttribute('data-proposal-block');
        if(table.caption)clone.append(table.caption.cloneNode(true));
        if(table.tHead)clone.append(table.tHead.cloneNode(true));
        host.append(clone);firstFragment=false;return {table:clone};
      };
      const appendRow=(fragment,entry)=>{
        let body=[...fragment.table.tBodies].find(candidate=>candidate.dataset.projectA4TableGroup===String(entry.group));
        if(!body){body=entry.body.cloneNode(false);body.dataset.projectA4TableGroup=String(entry.group);fragment.table.append(body);}
        body.append(entry.row);return body;
      };
      let fragment=shell(hostFactory());
      for(let index=0;index<rowEntries.length;index++){
        const entry=rowEntries[index];
        const group=entry.body.hasAttribute('data-project-a4-keep-together')&&rowEntries[index-1]?.body!==entry.body?rowEntries.filter(candidate=>candidate.body===entry.body):null;
        if(group){
          let body;for(const member of group)body=appendRow(fragment,member);
          if(fits()){index+=group.length-1;continue;}
          group.forEach(member=>member.row.remove());
          if(body?.rows.length===0)body.remove();
          if(fragment.table.tBodies.length===0)fragment.table.remove();
          fragment=shell(nextFactory());for(const member of group)appendRow(fragment,member);
          if(!fits())fragment.table.classList.add('project-a4-oversize');
          index+=group.length-1;continue;
        }
        const paired=entry.row.hasAttribute('data-project-a4-keep-with-next')&&rowEntries[index+1]?.body===entry.body?rowEntries[index+1]:null;
        if(paired){
          let body=appendRow(fragment,entry);appendRow(fragment,paired);
          if(fits()){index++;continue;}
          paired.row.remove();entry.row.remove();
          if(body.rows.length===0)body.remove();
          if(fragment.table.tBodies.length===0)fragment.table.remove();
          fragment=shell(nextFactory());appendRow(fragment,entry);appendRow(fragment,paired);
          if(!fits())fragment.table.classList.add('project-a4-oversize');
          index++;continue;
        }
        let body=appendRow(fragment,entry);
        if(fits())continue;
        entry.row.remove();
        if(body.rows.length===0)body.remove();
        if(fragment.table.tBodies.length===0)fragment.table.remove();
        fragment=shell(nextFactory());body=appendRow(fragment,entry);
        if(!fits())fragment.table.classList.add('project-a4-oversize');
      }
    };
    const splitList=(list,hostFactory,label,nextFactory=()=>{freshContinuation(label);return current;})=>{
      const items=[...list.children];let clone,firstFragment=true;
      const open=host=>{clone=list.cloneNode(false);if(!firstFragment)clone.removeAttribute('data-proposal-block');host.append(clone);firstFragment=false;return clone;};
      open(hostFactory());
      for(const item of items){
        clone.append(item);
        if(fits())continue;
        item.remove();
        if(!clone.children.length)clone.remove();
        open(nextFactory()).append(item);
        if(!fits())clone.classList.add('project-a4-oversize');
      }
    };
    const splitContainer=(container,hostFactory,label,nextFactory=()=>{freshContinuation(label);return current;})=>{
      const items=[...container.children];let clone,firstFragment=true;
      const open=host=>{clone=container.cloneNode(false);if(!firstFragment)clone.removeAttribute('data-proposal-block');clone.classList.add('project-a4-container-fragment');host.append(clone);firstFragment=false;return clone;};
      open(hostFactory());
      for(const item of items){
        clone.append(item);
        if(fits())continue;
        item.remove();
        if(!clone.children.length)clone.remove();
        open(nextFactory()).append(item);
        if(!fits())item.classList.add('project-a4-oversize');
      }
    };
    const startFragment=node=>{
      if(node.matches('table')){
        const clone=node.cloneNode(false);
        if(node.caption)clone.append(node.caption.cloneNode(true));
        if(node.tHead)clone.append(node.tHead.cloneNode(true));
        const sourceBody=[...node.tBodies].find(body=>body.rows.length);
        if(sourceBody){const body=sourceBody.cloneNode(false);body.append(sourceBody.rows[0].cloneNode(true));clone.append(body);}
        return clone;
      }
      if(node.matches('ol,ul')){
        const clone=node.cloneNode(false);
        if(node.firstElementChild)clone.append(node.firstElementChild.cloneNode(true));
        return clone;
      }
      return node.cloneNode(true);
    };
    const startFits=(host,node)=>{
      const probe=startFragment(node);host.append(probe);
      const result=fits();probe.remove();return result;
    };
    const flowStartFits=node=>{
      const heading=node.querySelector(':scope > h3');
      const body=node.querySelector(':scope > .proposal-flow-body');
      if(!body?.firstElementChild)return true;
      const probe=node.cloneNode(false);
      if(heading)probe.append(heading.cloneNode(true));
      const probeBody=body.cloneNode(false);probeBody.append(startFragment(body.firstElementChild));probe.append(probeBody);
      current.append(probe);const result=fits();probe.remove();return result;
    };
    const splitFlowSection=node=>{
      const heading=node.querySelector(':scope > h3');
      const body=node.querySelector(':scope > .proposal-flow-body');
      if(!body)return false;
      const items=[...body.children],label=heading?.textContent.trim()||currentSection;
      let flow,flowBody,first=true;
      const open=()=>{
        flow=node.cloneNode(false);flow.classList.add('project-a4-flow-fragment');
        if(first&&heading)flow.append(heading);
        else flow.append(continuation(label));
        flowBody=body.cloneNode(false);flow.append(flowBody);current.append(flow);first=false;
        return flowBody;
      };
      open();
      for(const item of items){
        flowBody.append(item);
        if(fits())continue;
        item.remove();
        if(flowBody.children.length===0&&flow.querySelector('h3')==null)flow.remove();
        const canUseRemainingPage=panel==='implementation'||(panel==='academic'&&item.matches('[data-academic-learning-map]'));
        if(flowBody.children.length&&(!canUseRemainingPage||!startFits(flowBody,item))){newPage();open();}
        const nextFlowHost=()=>{newPage();open();return flowBody;};
        if(item.matches('table')&&item.tBodies.length){splitTable(item,()=>flowBody,label,nextFlowHost);continue;}
        if(item.matches('ol,ul')&&item.children.length){splitList(item,()=>flowBody,label,nextFlowHost);continue;}
        if(item.matches('figure')&&item.children.length){splitContainer(item,()=>flowBody,label,nextFlowHost);continue;}
        flowBody.append(item);
        if(!fits()){
          item.remove();newPage();open();flowBody.append(item);
          if(!fits())item.classList.add('project-a4-oversize');
        }
      }
      return true;
    };
    const place=node=>{
      current ||= newPage();current.append(node);
      if(fits())return;
      node.remove();
      if(panel!=='implementation'){
        const onlyHeading=current.children.length===1&&current.firstElementChild?.matches('h2');
        if(!onlyHeading&&current.children.length)newPage();
        if(node.matches('.proposal-flow-section')&&splitFlowSection(node))return;
        if(node.matches('table')&&node.tBodies.length){splitTable(node,()=>current,currentSection);return;}
        if(node.matches('ol,ul')&&node.children.length){splitList(node,()=>current,currentSection);return;}
        if(node.matches('figure')&&node.children.length){splitContainer(node,()=>current,currentSection);return;}
        current.append(node);if(!fits())node.classList.add('project-a4-oversize');return;
      }
      const trailingHeading=current.lastElementChild?.matches('h2')?current.lastElementChild:null;
      const moveToFreshPage=()=>{
        if(!current.children.length)return;
        if(trailingHeading){trailingHeading.remove();newPage();current.append(trailingHeading);}
        else newPage();
      };
      if(node.matches('.proposal-flow-section')){if(!flowStartFits(node))moveToFreshPage();splitFlowSection(node);return;}
      if(node.matches('table')&&node.tBodies.length){if(!startFits(current,node))moveToFreshPage();splitTable(node,()=>current,currentSection);return;}
      if(node.matches('ol,ul')&&node.children.length){if(!startFits(current,node))moveToFreshPage();splitList(node,()=>current,currentSection);return;}
      if(node.matches('figure')&&node.children.length){if(!startFits(current,node))moveToFreshPage();splitContainer(node,()=>current,currentSection);return;}
      moveToFreshPage();
      current.append(node);
      if(!fits())node.classList.add('project-a4-oversize');
    };
    documentNode.replaceChildren();
    for(const node of source){
      if(panel==='implementation'&&node.matches('.proposal-back-top')){
        current ||=newPage();
        const footer=pages.at(-1).querySelector('.project-a4-sheet-folio');
        node.classList.add('project-a4-back-top');
        footer.firstElementChild.replaceWith(node);
        continue;
      }
      if(node.matches('h2[id]')){
        currentSection=node.textContent.trim();
        if(panel!=='implementation'){
          if(current?.children.length)newPage();else current ||=newPage();
          current.append(node);continue;
        }
        if(current?.children.length)newPage();else current ||=newPage();
        current.append(node);
        continue;
      }
      place(node);
    }
    if(panel==='implementation'){
      /* Approved Master Proposal reflow: remove only a very short carry-over
         page when its fragment fits before the next page in the same section. */
      for(let index=0;index<pages.length-1;index++){
        const sheet=pages[index],nextSheet=pages[index+1];
        if(sheet.dataset.section!==nextSheet.dataset.section)continue;
        const body=sheet.querySelector('.project-a4-sheet-body');
        const nextBody=nextSheet.querySelector('.project-a4-sheet-body');
        if(body.children.length!==1||body.querySelector('h2,table'))continue;
        const rect=body.getBoundingClientRect();
        const child=body.firstElementChild;
        const childRect=child.getBoundingClientRect();
        if((childRect.bottom-rect.top)/rect.height>.25)continue;
        nextBody.prepend(child);
        if(nextBody.scrollHeight<=nextBody.clientHeight+1){
          sheet.remove();pages.splice(index,1);index--;
        }else body.append(child);
      }
    }
    pages.forEach((sheet,index)=>editorialA4Folio(sheet,index+1,pages.length));
    documentNode.dataset.a4PageCount=String(pages.length);
    documentNode.dataset.a4PagesReady='true';
  }
  function syncEditorialPagination(root,panel) {
    if(root.dataset.semanticBody==='true')return;
    if(window.innerWidth<=960){
      root.querySelectorAll('[data-academic-document],[data-complete-proposal]').forEach(restoreEditorialDocument);
      return;
    }
    paginateEditorialDocument(root,panel);
    const documentNode=root.querySelector(panel==='academic'?'[data-academic-document]':'[data-complete-proposal]');
    const overflow=[...(documentNode?.querySelectorAll('.project-a4-sheet-body')||[])].some(body=>body.scrollHeight>body.clientHeight+1);
    if(overflow){
      restoreEditorialDocument(documentNode);
      requestAnimationFrame(()=>{
        if(!root.isConnected)return;
        paginateEditorialDocument(root,panel);
        root._proposalReader?.refresh();
      });
    }
  }
  function productionBlock(block) {
    if(block.kind==='paragraph')return `<p>${esc(block.text).replaceAll('\n','<br>')}</p>`;
    if(block.kind==='subheading')return `<h3>${esc(block.text)}</h3>`;
    if(block.kind==='link')return `<p><a href="${esc(block.href)}">${esc(block.text)}</a></p>`;
    if(block.kind==='list')return `<ol>${block.items.map(text=>`<li>${esc(text)}</li>`).join('')}</ol>`;
    if(block.kind==='table')return `<div class="production-table-wrap"><table>${block.headers?`<thead><tr>${block.headers.map(text=>`<th scope="col">${esc(text)}</th>`).join('')}</tr></thead>`:''}<tbody>${block.rows.map(row=>`<tr>${row.map(text=>`<td>${esc(text)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
    if(block.kind==='runtime')return `${productionVisual('architecture')}<p class="production-runtime-label">${esc(block.title)}. ${esc(block.heading)}: ${block.nodes.map(([title,role])=>`${esc(title)} (${esc(role)})`).join(' → ')}.</p><p class="production-runtime-label">${esc(block.evaluation)}</p>${productionVisual('contract')}`;
    throw new Error('Unsupported Production block: '+block.kind);
  }
  function productionVisual(key) {
    const visual=window.MAAI_PRODUCTION_PROPOSAL.visuals[key];
    return `<figure class="production-visual" data-production-visual="${key}"><figcaption>${esc(visual.title)}</figcaption>${visual.svg}<p class="production-visual-note">${esc(visual.note)}</p></figure>`;
  }
  function productionSectionBody(section,index) {
    if(index!==0)return section.html;
    const template=document.createElement('template');template.innerHTML=section.html;
    template.content.querySelectorAll('.identity-line > div').forEach(row=>{
      if(['Student','Professor and course'].includes(row.querySelector('dt')?.textContent.trim()))row.remove();
    });
    const status=[...template.content.children].find(node=>node.tagName==='P'&&node.textContent.trim().startsWith('Status:'));
    status?.remove();
    const grid=document.createElement('div');grid.className='production-opening-grid';
    grid.append(...[...template.content.children]);template.content.append(grid);
    const overview=grid.querySelector('.scan-overview');
    const ownership=grid.querySelector('.component-caption');
    const team=grid.querySelector('.identity-line');
    if(overview&&ownership&&team){
      const ownershipStrip=document.createElement('aside');ownershipStrip.className='production-opening-ownership';
      ownershipStrip.append(ownership,team);template.content.append(ownershipStrip);
    }
    if(status){status.classList.add('production-source-status');template.content.append(status);}
    return template.innerHTML;
  }

  function productionDocument() {
    const data=window.MAAI_PRODUCTION_PROPOSAL;
    if(!data)return '<p>The AI in Production proposal could not be loaded. Reload the page to try again.</p>';
    if(data.format==='full-revised-draft'){
      const sections=data.sections.map(section=>`<section class="proposal-section" data-production-section="${section.number}" aria-labelledby="production-proposal-section-${section.number}"><div class="section-title"><span class="number">${String(section.number).padStart(2,'0')}</span><h2 id="production-proposal-section-${section.number}" tabindex="-1">${esc(section.title)}</h2></div>${section.html}</section>`).join('');
      return `<article class="production-revised-draft" data-production-proposal-document data-production-revised-draft data-source-hash="${esc(data.sourceHash)}"><header class="opening"><p class="kicker">AI in Production · course companion · 23 October 2026</p><h1>${esc(data.assessmentTitle)}</h1><p>${esc(data.title)}</p><p class="small">${esc(data.status)} ${esc(data.exportStatus)}</p></header>${sections}<section class="references" aria-labelledby="production-proposal-section-12"><h2 id="production-proposal-section-12" tabindex="-1">References and requirement provenance</h2>${data.referencesHtml}</section></article>`;
    }
    const i=project();
    const subtitle=i.completeProposal.sourceMarkdown.match(/^\*\*Subtitle:\*\*\s*(.+)$/m)?.[1]?.trim()||'';
    const identitySource=document.createElement('template');identitySource.innerHTML=data.sections[0].html;
    const identityField=label=>[...identitySource.content.querySelectorAll('.identity-line > div')].find(row=>row.querySelector('dt')?.textContent.trim()===label)?.querySelector('dd')?.textContent.trim()||'';
    const author=identityField('Student'),professorAndCourse=identityField('Professor and course');
    const status=[...identitySource.content.children].find(node=>node.tagName==='P'&&node.textContent.trim().startsWith('Status:'))?.textContent.trim()||'';
    const total=data.sections.length+2;
    const folio=number=>`<footer class="production-sheet-folio" aria-label="Production reading page ${number} of ${total}"><span>AI in Production</span><span>Page <strong>${String(number).padStart(2,'0')}</strong> / ${String(total).padStart(2,'0')}</span></footer>`;
    const identity=`<header class="production-document-header" data-production-document-header><p class="production-document-kicker">AI in Production</p><h1 id="production-document-title">${esc(data.title)}</h1><p class="production-document-subtitle">${esc(subtitle)}</p><div class="production-document-art" aria-hidden="true"><img src="${assetUrl('/src/ai-project/assets/proposal-artwork/sourcing-header-ai-convergence-2026-09-29.png')}" alt=""></div><div class="production-document-edition"><div><small>Student</small><strong>${esc(author)}</strong><span>Semester: Fall 2026 &amp; Capstone</span></div><div><small>Professor and course</small><strong>${esc(professorAndCourse)}</strong><span>${esc(status)}</span></div></div></header>`;
    const cover=`<section class="production-proposal-sheet production-cover-sheet" data-production-cover="true" data-production-sheet="1" aria-labelledby="production-document-title"><div class="production-sheet-body production-cover-body">${identity}</div><footer class="production-sheet-folio" aria-label="AI in Production cover"><span>AI in Production</span><span>Cover</span></footer></section>`;
    const sheets=data.sections.map((section,index)=>`<section class="production-proposal-sheet" data-production-sheet="${index+2}" data-production-section="${index+1}" aria-labelledby="production-proposal-section-${index+1}"><h2 id="production-proposal-section-${index+1}" tabindex="-1"><span>${String(index+1).padStart(2,'0')}</span><span>${esc(section.title)}</span></h2><div class="production-sheet-body ia-section">${productionSectionBody(section,index)}</div>${folio(index+2)}</section>`).join('');
    return `<article class="production-proposal-document proposal-content-flow production-editorial" data-production-proposal-document data-source-hash="${esc(data.sourceHash)}">${cover}${sheets}<section class="production-proposal-sheet production-references" data-production-sheet="${total}" aria-labelledby="production-proposal-section-12"><h2 id="production-proposal-section-12" tabindex="-1">References and requirement provenance</h2><div class="production-sheet-body ia-section">${data.references.filter(block=>!['Sources','References and requirement provenance'].includes(block.text)).map(productionBlock).join('')}</div>${folio(total)}</section></article>`;
  }
  function productionRebalanceNode(markup) {
    const template=document.createElement('template');template.innerHTML=markup.trim();return template.content.firstElementChild;
  }
  function productionArtwork(path,alt,className='') {
    return `<figure class="production-story-art ${className}"><img src="${assetUrl(path)}" alt="${esc(alt)}" decoding="async"></figure>`;
  }
  function productionCourseJourneyRebalance() {
    return productionRebalanceNode(`<section class="production-course-story" aria-label="Three independently assessable project contributions">
      ${productionArtwork('/src/ai-project/assets/proposal-artwork/production-course-progression-mbzuai-v4-2026-10-04.png','Illustrated academic journey from evidence-grounded Applied NLP through AI in Production to a student walking toward the distinctive arched MBZUAI Knowledge Center for the later individual capstone','production-course-art')}
      <div class="production-course-stages"><article><small>01 · This project</small><strong>Applied NLP</strong><span>Evidence-grounded extraction, condition tracking and explicit uncertainty handling.</span></article><article><small>02 · Concurrent</small><strong>AI in Production + ACC</strong><span>Durable sourcing workflow, agent state, context management, ACC, evaluation and monitoring.</span></article><article><small>03 · Later</small><strong>Individual capstone</strong><span>Full-system integration, accumulated knowledge and later SFT/DPO on fresh cases.</span></article></div>
    </section>`);
  }
  function productionObjectivesUseCaseRebalance(takeaway,pair,methodSource) {
    const wrapper=productionRebalanceNode('<section class="production-objectives-usecase" aria-label="Objectives, course boundary and sourcing use case"></section>');
    const questionPair=pair.cloneNode(true);questionPair.classList.add('production-question-pair');questionPair.children[0]?.classList.add('is-production-question');questionPair.children[1]?.classList.add('is-research-question');
    const course=productionCourseJourneyRebalance();course.classList.add('is-combined');
    const sectionFourGroup=document.createElement('section');sectionFourGroup.className='production-section-four-inline';
    const sectionFour=document.createElement('h2');sectionFour.id='production-proposal-section-4';sectionFour.tabIndex=-1;sectionFour.innerHTML='<span>04</span><span>Target Users and Use Case</span>';
    const sectionFourTakeaway=document.createElement('h3');sectionFourTakeaway.className='takeaway';sectionFourTakeaway.textContent='Routine supplier exchanges are autonomous; commercial commitments stay with the buyer';
    const workflow=productionWorkflowRebalance();workflow.classList.add('is-combined');
    const methodPanel=document.createElement('section');methodPanel.className='production-method-panel';
    const caption=document.createElement('p');caption.className='component-caption';caption.textContent='Responsibility · Proposed method';
    const method=methodSource?.cloneNode(true);method?.classList.add('production-method-flow','is-combined');
    method?.querySelectorAll('.open-item').forEach((item,index)=>item.insertAdjacentHTML('afterbegin',`<small>${String(index+1).padStart(2,'0')}</small>`));
    methodPanel.append(caption,...(method?[method]:[]));workflow.append(methodPanel);
    sectionFourGroup.append(sectionFour,sectionFourTakeaway,workflow);
    wrapper.append(takeaway.cloneNode(true),questionPair,course,sectionFourGroup);
    return wrapper;
  }
  function productionWorkflowRebalance() {
    return productionRebalanceNode(`<section class="production-workflow-rebalance production-story-panel" aria-label="Five-stage sourcing journey">
      <div class="production-workflow-visual"><figure><img src="${assetUrl('/src/ai-project/assets/proposal-artwork/production-workflow-journey-2026-10-04.png')}" alt="Illustrated sourcing journey from a versioned request through evidence, supplier conversation, recheck and a decision-ready package"></figure>
      <ol><li><small>01</small><strong>Define</strong><span>Versioned requirements</span></li><li><small>02</small><strong>Discover</strong><span>Evidence-backed candidates</span></li><li><small>03</small><strong>Converse</strong><span>RFQs, replies and bounded negotiation</span></li><li><small>04</small><strong>Recheck</strong><span>Current supported terms</span></li><li><small>05</small><strong>Return + retain</strong><span>Buyer decision; permitted fresh reuse</span></li></ol></div>
    </section>`);
  }
  function productionAiMethodRebalance(takeaway,intro,methodSource,boundaryHeading,boundaryText) {
    const artwork=[
      ['/src/ai-project/assets/proposal-artwork/production-ai-interpret-compact-v2-2026-10-04.png','Supplier messages and documents passing through an evidence lens into structured records, with one unresolved condition held for review'],
      ['/src/ai-project/assets/proposal-artwork/production-ai-enforce-compact-v2-2026-10-04.png','Structured records passing through deterministic arithmetic, schema, version, permission and budget checks'],
      ['/src/ai-project/assets/proposal-artwork/production-ai-coordinate-compact-v2-2026-10-04.png','Supplier threads and changed evidence converging on a durable case ledger before buyer review']
    ];
    const methods=[...methodSource.querySelectorAll('.open-item')].map((item,index)=>`<article class="production-ai-story-stage stage-${index+1}"><figure><img src="${assetUrl(artwork[index][0])}" alt="${esc(artwork[index][1])}" decoding="async"></figure><div class="production-ai-story-copy"><small>${String(index+1).padStart(2,'0')}</small><strong>${esc(item.querySelector('h4')?.textContent.trim()||'')}</strong><span>${esc(item.querySelector('p')?.textContent.trim()||'')}</span></div></article>`).join('');
    return productionRebalanceNode(`<section class="production-ai-method-story" aria-label="AI, deterministic control and durable coordination">
      ${takeaway.outerHTML}
      <div class="production-ai-story-shell">
        <p class="production-ai-method-intro">${esc(intro.textContent.trim())}</p>
        <div class="production-ai-story-stages">${methods}</div>
        <aside class="production-ai-boundary"><h3>${esc(boundaryHeading.textContent.trim())}</h3><p>${esc(boundaryText.textContent.trim())}</p></aside>
      </div>
    </section>`);
  }
  function productionDeploymentRebalance() {
    const stages=[
      ['/src/ai-project/assets/proposal-artwork/production-deployment-development-compact-v4-2026-10-04.png','Versioned components assembled on a calibrated development bench before exposure','Development','API, durable worker and fixed language component'],
      ['/src/ai-project/assets/proposal-artwork/production-deployment-replay-compact-v4-2026-10-04.png','A sourcing case replaying inside a sealed simulator while its outbound gate remains locked','Replay','Sandbox cases; no external effects'],
      ['/src/ai-project/assets/proposal-artwork/production-deployment-shadow-compact-v4-2026-10-04.png','A measured shadow copy following permitted live input while its outbound send path stays locked','Shadow','Observe permitted inputs; no sends'],
      ['/src/ai-project/assets/proposal-artwork/production-deployment-pilot-compact-v4-2026-10-04.png','One approved package passing authorization, permitted-action and budget controls while alternate routes remain closed','Bounded pilot','Authorized users, actions and budget']
    ];
    const journey=stages.map(([path,alt,title,text],index)=>`<article class="production-ai-story-stage production-deployment-stage stage-${index+1}"><figure><img src="${assetUrl(path)}" alt="${esc(alt)}" decoding="async"></figure><div class="production-ai-story-copy"><small>${String(index+1).padStart(2,'0')}</small><strong>${esc(title)}</strong><span>${esc(text)}</span></div></article>`).join('');
    return productionRebalanceNode(`<section class="production-deployment-story" aria-label="Four-stage deployment and authority story">
      <div class="production-ai-story-stages production-deployment-stage-list">${journey}</div>
      <p class="production-recovery-rule"><strong>Recovery rule</strong><span>Stop uncertain actions → reconcile the external effect before retrying → revalidate current evidence → resume or return an explicit incomplete result.</span></p>
      <div class="production-authority-roles">
        <article><div class="production-authority-pair"><img src="${assetUrl('/src/ai-project/assets/proposal-artwork/production-persona-buyer-student-v3-2026-10-04.png')}" alt="Human buyer persona: tall graduate student in full white high-top sneakers comparing two supplier quotations"><img src="${assetUrl('/src/ai-project/assets/proposal-artwork/production-persona-buyer-east-african-v5-2026-10-04.png')}" alt=""></div><div><strong>Buyer</strong><span>Mandate, commitments and exceptions</span></div></article>
        <article><div class="production-authority-pair"><img src="${assetUrl('/src/ai-project/assets/proposal-artwork/production-persona-release-owner-diverse-v2-2026-10-04.png')}" alt="Human operator team: a long-haired South Asian incident operator and an East Asian colleague handling an uncertain action"><img src="${assetUrl('/src/ai-project/assets/proposal-artwork/production-persona-operator-south-asian-v4-2026-10-04.png')}" alt=""></div><div><strong>Operator</strong><span>Incidents, uncertain sends and recovery</span></div></article>
        <article><div class="production-authority-pair"><img src="${assetUrl('/src/ai-project/assets/proposal-artwork/production-persona-release-owner-canary-v3-2026-10-04.png')}" alt="Human release owner persona: engineer choosing between a tested canary release and rollback"><img src="${assetUrl('/src/ai-project/assets/proposal-artwork/production-persona-data-owner-diverse-v2-2026-10-04.png')}" alt=""></div><div><strong>Release owner</strong><span>Tested canary and rollback</span></div></article>
        <article><div class="production-authority-pair"><img src="${assetUrl('/src/ai-project/assets/proposal-artwork/production-persona-data-owner-filipina-v5-2026-10-04.png')}" alt="Human data owner team: a Filipina data specialist and an Emirati custodian managing governed access and retention"><img src="${assetUrl('/src/ai-project/assets/proposal-artwork/production-persona-data-owner-emirati-v3-2026-10-04.png')}" alt=""></div><div><strong>Data owner</strong><span>Access, retention and training use</span></div></article>
      </div>
    </section>`);
  }
  function productionArchitectureRebalance() {
    return productionRebalanceNode(`<section class="production-architecture-rebalance production-story-panel production-architecture-full-story" aria-label="Proposed logical component architecture">
      <figure class="production-architecture-full-art"><img src="${assetUrl('/src/ai-project/assets/proposal-artwork/production-architecture-full-v3-k2-loop-2026-10-06.png')}" alt="AI in Production architecture showing five logical sourcing roles, a replaceable Model Service, and the full loop from current case state through assessment, ACC, workflow validation and tools back to case state" decoding="async"><figcaption class="production-acc-accessible-copy">Five logical roles share one durable workflow. Current case state → NLP and retrieval → specialist proposes action → context and state assessment → Adaptive Context Controller → workflow validation → tools execute → observations return to case state. The Model Service is replaceable and K2 is a candidate. The workflow owns execution; the buyer owns commitments and retains purchase, award and payment authority.</figcaption></figure>
    </section>`);
  }
  function productionAccRebalance() {
    const q=window.MAAI_PRODUCTION_PROPOSAL.accReference;
    const phases=[['01','Position','Inside the AI/context core, after assessment and before workflow validation.'],['02','Observe','Reassess at relevant events and before actions.'],['03','Compare','Reconcile current case, requirement and evidence versions.'],['04','Intervene','Continue or trigger the minimum justified recovery.'],['05','Measure','Report errors, interventions, latency, tokens and full cost.']];
    const hero=productionRebalanceNode(`<section class="production-acc-page production-acc-hero" data-production-page-break-before="true">
      <header><span>07</span><h2>Adaptive Context Controller</h2></header><h3>Assess state quality, intervene selectively, validate the action and measure the cost</h3>
      <div class="production-acc-integrated-story">
        <figure class="production-acc-full-art"><img src="${assetUrl('/src/ai-project/assets/proposal-artwork/production-acc-full-transparent-v2-2026-10-05.png')}" alt="Transparent Adaptive Context Controller assessing five state-quality signals, selecting the minimum justified response, returning the action to workflow validation and measuring reliability and operating cost" decoding="async"><figcaption class="production-acc-accessible-copy">${phases.map(([n,title,text])=>`${n} ${title}: ${text}`).join(' ')} Five assessment checks: ${q.checks.map(check=>check.name).join('; ')}.</figcaption></figure>
        <div class="production-acc-live"><p class="production-acc-purpose"><strong>${esc(q.status)}</strong> ${esc(q.purpose)}</p><div class="production-acc-framing"><blockquote><b>Technical position</b>“${esc(q.framing.policyQuote)}”</blockquote><blockquote><b>Research question</b>“${esc(q.framing.questionQuote)}”</blockquote></div></div>
      </div>
      <p class="production-acc-boundary"><strong>Research boundary</strong> · ACC is evaluated as an inference-time control policy. NLP and retrieval construct state; the workflow validates execution; SFT/DPO remain later model-specialization work with ACC fixed.</p>
    </section>`);
    const before=q.invariants.slice(0,3),evaluation=q.invariants.slice(3);
    const recovery=productionRebalanceNode(`<section class="production-acc-page production-acc-guardrails production-acc-control-board" data-production-page-break-before="true">
      <p class="production-acc-kicker">07 · Production Architecture · recovery, authority and build boundary</p><h2>Repair the state, then validate the action</h2><h3>The controller selects a bounded recovery; it never creates evidence or bypasses execution authority</h3>
      <figure class="production-recovery-full-art"><img src="${assetUrl('/src/ai-project/assets/proposal-artwork/production-recovery-full-transparent-v2-2026-10-05.png')}" alt="Transparent bounded recovery system from a detected gap through seven responses, reassessment, workflow validation, an audited result and locked evaluation rules" decoding="async"><figcaption class="production-acc-accessible-copy">Bounded recovery choices: ${q.policy.map(row=>row.map(esc).join(': ')).join(' ')} Evidence and authority contract: ${q.contract.map(([title,text])=>`${esc(title)}: ${esc(text)}`).join(' ')} Before execution: ${before.map(([title,text])=>`${esc(title)}: ${esc(text)}`).join(' ')} For evaluation: ${evaluation.map(([title,text])=>`${esc(title)}: ${esc(text)}`).join(' ')} Match the comparison: Hold starting evidence, model, tools and budget constant across variants. Lock before held-out testing: ${q.openDecisions.map(esc).join(' ')}</figcaption></figure>
    </section>`);
    return [hero,recovery];
  }
  function productionOperateMonitorRebalance() {
    return productionRebalanceNode(`<section class="production-operate-monitor" aria-label="Lifecycle management and monitoring">
      <h2 id="production-proposal-section-9" tabindex="-1"><span>09</span><span>Monitoring and Evaluation</span></h2><h3>Judge the service by usable outcomes, safe recovery and full operating cost</h3>
      <figure class="production-lifecycle-monitoring-full-art"><img src="${assetUrl('/src/ai-project/assets/proposal-artwork/production-lifecycle-monitoring-full-transparent-v2-2026-10-05.png')}" alt="Transparent integrated lifecycle and evaluation observatory showing versioned release gates, rollback, usable outcomes, four measurement lenses and three evidence stages" decoding="async"><figcaption class="production-acc-accessible-copy">Lifecycle: Versioned candidate — Code, data, prompt/model and configuration. Baseline and fault tests — quality, safety, latency and cost gates. Staged release — limited canary, monitored operation and reversible rollback. Gate failure stops affected actions and restores the evaluated baseline. Monitoring: Primary outcome — usable decision-ready packages, condition coverage, buyer minutes and cost per successful package. Evidence — accuracy, unsupported conclusions and provenance. Runtime — latency, throughput, availability and errors. State and fairness — stale evidence, uncertain sends and reviewed errors. Evaluation path: Authentic cases — permitted requests, quotations and correspondence; annotate support and final state. Replay — delayed replies, revisions and failures in a sandbox. Conditional pilot — only authorized live evidence can support realized-benefit claims.</figcaption></figure>
    </section>`);
  }
  function productionSecurityRebalance() {
    return productionRebalanceNode(`<section class="production-security-story" aria-label="Security, privacy and responsible AI assurance">
      <p class="production-security-caption">A decision package advances only after evidence, authority, confidentiality and operating limits are checked.</p>
      <figure class="production-security-full-art"><img src="${assetUrl('/src/ai-project/assets/proposal-artwork/production-security-full-transparent-v2-2026-10-05.png')}" alt="Transparent assurance diagram with three gates for protected data, supportable comparison and bounded external action leading to human authority" decoding="async"><figcaption class="production-acc-accessible-copy">Protect access and data: Case authorization, scoped credentials, untrusted-source isolation, confidential-data protection and governed retention. Make comparisons supportable: Mandatory qualification, cited evidence, buyer-defined criteria and documented cost categories; unknown costs stay unknown. Bound external actions: Recipient and follow-up limits; the buyer retains commitments and exceptions; operators retain incident control.</figcaption></figure>
      <blockquote><b>Technical success does not authorize live use</b>Live use still requires the relevant permissions and governance decisions. The controller may cost as much as rebuilding, and some cases may contain little interference.</blockquote>
    </section>`);
  }
  function productionResourceRebalance() {
    return productionRebalanceNode(`<section class="production-resource-rebalance" aria-label="Provisional cost and resource envelope">
      <div class="resource-numbers"><article><strong>110–155</strong><span>initial technical hours</span></article><article><strong>USD 400</strong><span>provisional initial ceiling</span></article><article><strong>12</strong><span>screening episodes · at most 240 calls</span></article><article><strong>240</strong><span>main evaluation runs · different unit</span></article></div>
      <p><strong>Screening sensitivity:</strong> 4,000 input + 500 output tokens per illustrative call gives 960,000 input and 120,000 output tokens at 240 calls. Hypothetical USD 1 / USD 4 per million gives USD 1.44; triple rates give USD 4.32. These are not vendor prices or total operating cost.</p>
      <div class="resource-categories"><span><b>Models + tools</b> Tokens, search, mailbox and APIs</span><span><b>Hosting</b> CPU environment, workers and optional GPU</span><span><b>People + data</b> Review, annotation, permissions and retention</span><span><b>Later studies</b> Separate compute, tuning and evaluation</span></div>
      <p class="resource-next"><strong>Next milestone</strong> Inspect one authentic, shareable request and its quotations or correspondence; confirm the category and source/mailbox access before reproducing the sandbox workflow.</p>
    </section>`);
  }
  function paginateProduction(root,{expanded=false}={}) {
    const documentNode=root.querySelector('[data-production-proposal-document]');
    if(!documentNode||root.dataset.documentContext!=='production-proposal')return;
    if(documentNode.hasAttribute('data-production-revised-draft')){documentNode.dataset.productionPagesReady='true';return;}
    const pdfLayout=root.dataset.productionPdf==='true';
    const exportLayout=root.dataset.productionExport==='true';
    const mobileFlow=!exportLayout&&window.matchMedia('(max-width:720px)').matches;
    root.dataset.productionPdf='true';
    try {
    if(!documentNode._sourceSections)documentNode._sourceSections=[...documentNode.children].map(sheet=>sheet.dataset.productionCover?{section:'cover',cover:sheet.outerHTML}:{section:sheet.dataset.productionSection||'12',heading:sheet.querySelector(':scope > h2').outerHTML,body:[...sheet.querySelector('.production-sheet-body').children].map(child=>child.cloneNode(true))});
    const source=documentNode._sourceSections;
    const compact=!new URLSearchParams(location.search).has('productionFull');
    const supportingSelection={
      '2':[2,3,4,5],
      '3':[1,3,4,7,8],
      '4':[1,2,3,4,5,6,7,8],
      '5':[1,2,3,4,5,6,7,10],
      '6':[1,2,3,4,5,6,7,8],
      '7':[1,2,3,4,5,6,7,8],
      '8':[2,3,4,5],
      '9':[1,2,3,4,5,6,7,8,9,10,11,12,13,14],
      '10':[2,3,4],
      '11':[1,2,3,4,5,6,7,8,9,10,11,12],
      '12':[21,22,23,24,25]
    };
    documentNode.replaceChildren();
    const identity=new WeakMap(),usedIds=new Set();let serial=0,current=null,pages=[],openingOwnership=null;
    const key=node=>{if(!identity.has(node))identity.set(node,++serial);return identity.get(node);};
    const cloneShell=node=>{const shell=node.cloneNode(false);if(shell.id){if(usedIds.has(shell.id))shell.removeAttribute('id');else usedIds.add(shell.id);}shell.dataset.pageGroup=String(key(node));return shell;};
    const newPage=(entry,continuation=false)=>{
      const sheet=document.createElement('section');sheet.className='production-proposal-sheet'+(entry.section==='12'?' production-references':'');sheet.dataset.productionSection=entry.section;sheet.dataset.productionSheet=String(pages.length+1);if(continuation)sheet.dataset.productionContinuation='true';
      if(continuation){const heading=document.createElement('div');heading.innerHTML=entry.heading;const original=heading.querySelector('h2');const label=document.createElement('p');label.className='production-sheet-continuation';label.textContent=(entry.section==='12'?'References':String(entry.section).padStart(2,'0')+' · '+original.textContent.replace(/^\s*\d+\s*/,''))+' · continued';sheet.append(label);}
      const body=document.createElement('div');body.className='production-sheet-body ia-section';sheet.append(body);
      const footer=document.createElement('footer');footer.className='production-sheet-folio';footer.innerHTML='<span>AI in Production</span><span>Page <strong></strong> / <span class="production-sheet-total"></span></span>';sheet.append(footer);
      documentNode.append(sheet);pages.push(sheet);current={sheet,body,footer,entry,continuation};return current;
    };
    const coverEntry=source.find(entry=>entry.section==='cover');
    if(exportLayout&&coverEntry){
      const template=document.createElement('template');template.innerHTML=coverEntry.cover;
      const sheet=template.content.firstElementChild;sheet.dataset.productionSheet='1';documentNode.append(sheet);pages.push(sheet);
    }
    const fits=()=>{
      const children=[...current.body.children];if(!children.length)return true;
      if(mobileFlow)return true;
      const end=children.at(-1).getBoundingClientRect().bottom;
      return end<=current.footer.getBoundingClientRect().top-5&&current.body.scrollWidth<=current.body.clientWidth+1;
    };
    const containerFor=wrappers=>{
      let parent=current.body;
      for(const wrapper of wrappers){let child=[...parent.children].at(-1);if(child?.dataset.pageGroup!==String(key(wrapper))){child=cloneShell(wrapper);parent.append(child);}parent=child;}
      return parent;
    };
    const keepStartTogether=node=>{
      if(!node.matches?.('.risk-layer,.decision-map'))return null;
      const lead=node.firstElementChild,group=lead?.nextElementSibling,first=group?.firstElementChild;
      if(!lead||!group||!first)return null;
      const sample=node.cloneNode(false),sampleGroup=group.cloneNode(false);
      sampleGroup.append(first.cloneNode(true));sample.append(lead.cloneNode(true),sampleGroup);
      return sample;
    };
    const place=(node,wrappers=[])=>{
      if(node.matches?.('ol.objectives')&&node.children.length===5)node.lastElementChild.classList.add('objective-final');
      const opening=wrappers.length===0&&keepStartTogether(node);
      if(opening){current.body.append(opening);const opensHere=fits();opening.remove();if(!opensHere&&current.body.children.length)newPage(current.entry,true);}
      if(wrappers.some(wrapper=>wrapper.matches?.('.acc-reference'))&&node.matches?.('h3,h4')&&node.nextElementSibling){
        const next=node.nextElementSibling;
        const splitOpening=next.matches('.acc-policy-grid,.acc-assessment-layout');
        const follow=splitOpening?next.cloneNode(false):next.cloneNode(true);
        if(splitOpening&&next.firstElementChild)follow.append(next.firstElementChild.cloneNode(true));
        const parent=containerFor(wrappers),trial=[node.cloneNode(true),follow];
        parent.append(...trial);const fitsOpening=fits();trial.forEach(element=>element.remove());
        if(!fitsOpening&&current.body.textContent.trim())newPage(current.entry,true);
      }
      const parent=containerFor(wrappers),copy=node.cloneNode(true);parent.append(copy);
      if(fits())return;
      copy.remove();let empty=parent;
      while(empty!==current.body&&!empty.textContent.trim()){const above=empty.parentElement;empty.remove();empty=above;}
      if(!compact&&current.entry.section==='3'&&!current.continuation&&node.matches?.('ol.objectives')&&node.children.length===5){
        const first=node.cloneNode(false),rest=node.cloneNode(false);
        [...node.children].forEach((child,index)=>(index<2?first:rest).append(child.cloneNode(true)));
        const sample=first.cloneNode(true);current.body.append(sample);const firstRowFits=fits();sample.remove();
        if(firstRowFits){place(first,wrappers);newPage(current.entry,true);place(rest,wrappers);}
        else {newPage(current.entry,true);place(node,wrappers);}
        return;
      }
      if(node.matches?.('ol,div.production-opening-grid,div.three-columns,div.two-columns,div.parallel-tracks,div.audience-roles,div.specialist-network,div.runtime-pair,div.release-evidence,div.policy-comparison,div.risk-items,div.cost-branches,div.responsibility-layers,div.authority-lanes,div.resource-tree,div.risk-layer,div.initial-envelope,div.screen-sizing,div.contribution-timeline,div.inference-bridge,div.decision-map,div.decision-branches,div.monitoring-lenses,div.acc-policy-grid,div.acc-assessment-layout,div.acc-reference,section.acc-at-glance,section#acc-loop,section#acc-assessor,section#acc-contract,section#acc-policy,section#acc-build')){
        for(const child of node.children)place(child,[...wrappers,node]);
        return;
      }
      if(current.body.children.length||!current.continuation){newPage(current.entry,true);place(node,wrappers);return;}
      if(node.children.length>0&&!(node instanceof SVGElement)){
        for(const child of node.children)place(child,[...wrappers,node]);
        return;
      }
      const label=node.tagName.toLowerCase()+(node.className?.baseVal||node.className||'');
      throw new Error('Production A4 page cannot fit '+label);
    };
    const supporting=[];
    for(const entry of source.filter(entry=>entry.section!=='cover')){
      const sectionDetail=[];
      const selected=new Set(compact?(supportingSelection[entry.section]||[]):[]);
      let mainNodes=entry.body.filter((node,index)=>{if(!selected.has(index))return true;sectionDetail.push(node);return false;});
      const useCompactStory=(kept,story)=>{
        sectionDetail.splice(0,sectionDetail.length,...entry.body.filter(node=>!kept.includes(node)));
        mainNodes=[...kept,...story];
      };
      if(compact&&entry.section==='1'){
        const ownershipIndex=mainNodes.findIndex(node=>node.matches?.('.production-opening-ownership'));
        if(ownershipIndex>=0)openingOwnership=mainNodes.splice(ownershipIndex,1)[0];
      }
      if(compact&&entry.section==='2'){
        const map=document.createElement('div');map.className='production-problem-summary';map.innerHTML='<div><strong><span>01</span>Discovery gaps</strong><span>Familiar lists may miss alternatives; fragmented evidence adds repeated research and follow-up.</span></div><div><strong><span>02</span>Moving requirements</strong><span>A request revision or qualified supplier promise can invalidate an earlier comparison.</span></div><div><strong><span>03</span>Non-equivalent offers</strong><span>Quantities, delivery charges, substitutions and expired prices can make headline prices misleading.</span></div>';
        mainNodes.splice(2,0,map);
      }
      if(compact&&entry.section==='3'){
        const takeaway=entry.body.find(node=>node.matches?.('.takeaway'));
        const pair=entry.body.find(node=>node.matches?.('.question-pair'));
        const methodSource=source.find(item=>item.section==='5')?.body.find(node=>node.matches?.('.method-framework'));
        useCompactStory([],[productionObjectivesUseCaseRebalance(takeaway,pair,methodSource)]);
      }
      if(compact&&entry.section==='4'){
        supporting.push({entry,nodes:entry.body});
        continue;
      }
      if(compact&&entry.section==='5'){
        const takeaway=entry.body[0],intro=entry.body[1],methodSource=entry.body.find(node=>node.matches?.('.method-framework'));
        const boundaryHeading=entry.body.find(node=>node.matches?.('h3')&&node.textContent.includes('ACC must demonstrate'));
        const boundaryText=boundaryHeading?.nextElementSibling||entry.body[9];
        useCompactStory([],[productionAiMethodRebalance(takeaway,intro,methodSource,boundaryHeading,boundaryText)]);
      }
      if(compact&&entry.section==='6'){
        const takeaway=entry.body.find(node=>node.matches?.('.takeaway'));
        useCompactStory([takeaway].filter(Boolean),[productionDeploymentRebalance()]);
      }
      if(compact&&entry.section==='7'){
        useCompactStory([],[productionArchitectureRebalance(),...productionAccRebalance()]);
      }
      if(compact&&entry.section==='8'){
        const takeaway=entry.body.find(node=>node.matches?.('.takeaway'));
        useCompactStory([takeaway].filter(Boolean),[productionOperateMonitorRebalance()]);
      }
      if(compact&&entry.section==='9'){
        supporting.push({entry,nodes:entry.body});
        continue;
      }
      if(compact&&entry.section==='10'){
        const takeaway=entry.body.find(node=>node.matches?.('.takeaway'));
        useCompactStory([takeaway].filter(Boolean),[productionSecurityRebalance()]);
      }
      if(compact&&entry.section==='11')mainNodes.splice(0,mainNodes.length,mainNodes[0],productionResourceRebalance());
      if(entry.section==='12'){
        for(let index=0;index<mainNodes.length;index++){
          const node=mainNodes[index].cloneNode(true);
          if(!node.matches?.('p')||!/^\[\d+\]/.test(node.textContent.trim()))continue;
          mainNodes[index]=node;
          const existing=node.querySelector('a[href]');
          const next=mainNodes[index+1],rawUrl=next?.matches?.('p')&&/^https?:\/\//.test(next.textContent.trim())?next.textContent.trim():'';
          const href=existing?.href||rawUrl;
          if(!href)continue;
          const citation=node.textContent.replace(existing?.textContent||'','').trim();
          const link=document.createElement('a');link.href=href;link.textContent=citation;
          link.setAttribute('aria-label',citation+' · '+href);
          node.replaceChildren(link);node.classList.add('production-citation');
          if(rawUrl)mainNodes.splice(index+1,1);
        }
        const sourceIndex=mainNodes.findIndex(node=>node.matches?.('h3')&&node.textContent.trim()==='Requirement source');
        if(sourceIndex>=0){
          const compactSource=document.createElement('p');compactSource.className='production-requirement-source';
          compactSource.innerHTML='<strong>Requirement source</strong><span>'+esc(mainNodes[sourceIndex+1]?.textContent.trim()||'')+' · '+esc(mainNodes[sourceIndex+2]?.textContent.trim()||'')+'</span>';
          mainNodes.splice(sourceIndex,3,compactSource);
        }
        if(compact){
          const citations=mainNodes.filter(node=>node.matches?.('.production-citation'));
          const source=mainNodes.find(node=>node.matches?.('.production-requirement-source'));
          const compactReferences=document.createElement('section');compactReferences.className='production-reference-compact';
          const intro=document.createElement('p');intro.textContent='Research boundaries use the cited primary methods and the saved faculty brief. Dataset and code reuse still require licence review.';
          const list=document.createElement('div');list.append(...citations.map(node=>node.cloneNode(true)));
          compactReferences.append(intro,list,...(source?[source.cloneNode(true)]:[]));
          mainNodes.splice(0,mainNodes.length,compactReferences);
        }
      }
      if(sectionDetail.length)supporting.push({entry,nodes:sectionDetail});
      if(compact&&current&&['3','5','7','8','10','11'].includes(entry.section))newPage(entry);
      if(!current)newPage(entry);
      const heading=document.createElement('div');heading.innerHTML=entry.heading;
      const title=heading.firstElementChild;
      const lead=mainNodes.filter(node=>!node.matches?.('details.acc-supplement'));
      const leadNeedsEvidence=lead[0]?.matches?.('.takeaway')&&lead[1]?.matches?.('p:not([class])')&&lead[2]?.matches?.('.problem-map,.production-problem-summary,.method-framework,.ia-visual');
      const openingCount=entry.section==='2'?1:entry.section==='10'||entry.section==='11'||leadNeedsEvidence?3:2;
      const opening=lead.slice(0,openingCount);
      const priorEntry=current.entry;
      const combinesFiveSix=compact&&entry.section==='6'&&priorEntry?.section==='5';
      if(combinesFiveSix)current.sheet.classList.add('production-combined-five-six');
      current.body.append(title);
      let fitsOpening=true;
      if(opening.length){const trial=opening.map(node=>node.cloneNode(true));current.body.append(...trial);fitsOpening=fits();trial.forEach(node=>node.remove());if(!fitsOpening){if(combinesFiveSix)current.sheet.classList.remove('production-combined-five-six');title.remove();if(!current.body.children.length&&current.sheet===pages.at(-1)){current.sheet.remove();pages.pop();}newPage(entry);current.body.append(title);}}
      const sharesOpeningPage=compact&&entry.section==='2'&&priorEntry?.section==='1'&&fitsOpening;
      if(sharesOpeningPage)current.sheet.classList.add('production-combined-opening');
      current.entry=entry;
      if(sharesOpeningPage)place(mainNodes[0]);
      for(let index=sharesOpeningPage?1:0;index<mainNodes.length;index++){
      const node=mainNodes[index],next=mainNodes[index+1];
      if(compact&&node.dataset?.productionPageBreakBefore==='true'&&current.body.children.length){newPage(entry,true);current.sheet.querySelector(':scope > .production-sheet-continuation')?.remove();}
      if(next&&node.matches?.('h3,.time-label,.decision-root,.component-caption')){
        const following=next.cloneNode(false);
        if(next.firstElementChild)following.append(next.firstElementChild.cloneNode(true));
        const pair=[node.cloneNode(true),next.matches?.('p')?next.cloneNode(true):following];
        current.body.append(...pair);
        const fitsPair=fits();pair.forEach(item=>item.remove());
        if(!fitsPair&&current.body.children.length)newPage(entry,true);
      }
      if(node.matches('details.acc-supplement')){
        const reference=node.querySelector('.acc-reference').cloneNode(true);reference.classList.add('acc-architecture-reference');reference.dataset.accReferenceInline='true';
        const referenceLead=reference.querySelector('.acc-reference-lead');referenceLead.id='acc-technical-reference';referenceLead.tabIndex=-1;
        place(reference);
      }else place(node);
      }
      if(sharesOpeningPage&&openingOwnership){place(openingOwnership);openingOwnership=null;}
    }
    documentNode.nextElementSibling?.matches('.production-extended-detail')&&documentNode.nextElementSibling.remove();
    if(supporting.length){
      const wrapper=document.createElement('aside');wrapper.className='production-extended-detail production-editorial';
      wrapper.innerHTML='<details><summary><span>Supplementary operating detail</span><strong>Open complete methods, controls and evidence notes</strong></summary><div class="production-extended-body ia-section"><p>These are the original approved detail blocks from the eleven-section proposal. The main A4 report retains the decision argument and required headings.</p><p><a href="?productionFull=1#view=projects&project=production-proposal">Open the complete detailed edition as A4 pages</a></p><p><a href="/src/ai-project/proposal-pdfs/autonomous-sourcing-ai-in-production-full-detail.pdf" download="autonomous_sourcing_ai_in_production_full_detail_mohammad_abujafar.pdf">Download the same complete detailed edition (PDF)</a></p></div></details>';
      const body=wrapper.querySelector('.production-extended-body');
      for(const {entry,nodes} of supporting){const section=document.createElement('section');const title=document.createElement('h3');title.textContent=entry.section+' · '+entry.heading.replace(/<[^>]*>/g,' ').replace(/^\s*\d+\s*/, '').trim();section.append(title,...nodes.map(node=>node.cloneNode(true)));body.append(section);}
      documentNode.after(wrapper);
    }
    const bodyPages=pages.filter(sheet=>!sheet.matches('[data-production-cover]'));
    pages.forEach(sheet=>{
      const footer=sheet.querySelector('.production-sheet-folio');
      if(sheet.matches('[data-production-cover]')){footer.setAttribute('aria-label','AI in Production cover');footer.innerHTML='<span>AI in Production</span><span>Cover</span>';return;}
      const index=bodyPages.indexOf(sheet);footer.setAttribute('aria-label',`Production reading page ${index+1} of ${bodyPages.length}`);footer.querySelector('strong').textContent=String(index+1).padStart(2,'0');footer.querySelector('.production-sheet-total').textContent=String(bodyPages.length).padStart(2,'0');
    });
    documentNode.dataset.productionPageCount=String(pages.length);documentNode.dataset.productionPagesReady='true';documentNode.dataset.accExpanded='true';
    } finally { root.dataset.productionPdf=pdfLayout?'true':'false'; }
  }
  function nlpProposalSection(number,paragraphs,{heading=true}={}) {
    return `<section class="nlp-proposal-section"${heading?` aria-labelledby="nlp-proposal-section-${number}"`:' aria-label="Proposed approach and data, continued"'}>${heading?`<h3 id="nlp-proposal-section-${number}" tabindex="-1">${number}. ${esc(nlpProposalHeadings[number-1])}</h3>`:''}${paragraphs.map(text=>`<p>${implementationInline(text)}</p>`).join('')}</section>`;
  }
  function nlpProposalDocument(i) {
    const submission=i.proposal.editorial.nlpSubmission;
    const pages=['',''];let page=0;
    submission.sections.forEach((section,index)=>{
      const number=index+1,split=submission.pageBreakBefore;
      if(number===split.section){
        if(split.paragraph>0)pages[page]+=nlpProposalSection(number,section.paragraphs.slice(0,split.paragraph));
        page=1;
        pages[page]+=nlpProposalSection(number,section.paragraphs.slice(split.paragraph),{heading:split.paragraph===0});
      }else pages[page]+=nlpProposalSection(number,section.paragraphs);
    });
    const sheet=(number,body)=>`<section class="nlp-proposal-sheet" data-nlp-proposal-sheet="${number}" aria-label="Applied NLP proposal page ${number} of 2">${number===1?`<div class="nlp-proposal-identity"><p>${esc(submission.label)}</p><h2>${esc(submission.title)}</h2><p class="nlp-proposal-author">Student: ${esc(submission.author)}</p><p class="nlp-proposal-author nlp-proposal-professor">Professor: ${esc(submission.professor)}</p></div>`:''}<div class="nlp-proposal-sheet-body">${body}${number===2?'<p class="nlp-proposal-end">End</p>':''}</div><footer class="nlp-proposal-folio">${number}</footer></section>`;
    return `<article class="nlp-proposal-document" data-nlp-proposal-document data-main-pages="2">${pages.map((body,index)=>sheet(index+1,body)).join('')}</article>`;
  }
  function contents(i,panel) {
    return panel==='appendix'?window.MAAI_SOURCING_APPENDIX.contents():sectionContents(i,panel);
  }
  function sectionContents(i,panel) {
    if(panel==='implementation')return window.MAAI_PROJECT_PRESENTATION.proposalContents(i);
    if(panel==='production-proposal')return `<aside class="proposal-contents production-contents"><p class="proposal-index-heading">Explore the previous course draft</p><nav aria-label="AI in Production proposal sections">${[...window.MAAI_PRODUCTION_PROPOSAL.sections.map(section=>section.title),'References and requirement provenance'].map((title,n)=>`<a href="#production-proposal-section-${n+1}" data-production-proposal-jump="${n+1}"><span>${n<11?String(n+1).padStart(2,'0'):'R'}</span><span>${esc(title)}</span></a>`).join('')}</nav></aside>`;
    if(panel==='proposal')return window.MAAI_PROJECT_PRESENTATION.proposalContents(i);
    if(panel==='blueprint')return `<aside class="proposal-contents blueprint-contents"><p class="proposal-index-heading">Explore the blueprint</p><nav aria-label="AI and IT blueprint pages">${['Product operating model','Runtime architecture and action flow','Information model and interface contracts','Trust, security and production control','Evidence plan and staged delivery'].map((title,n)=>`<a href="#blueprint-section-${n+1}" data-blueprint-jump="${n+1}"><span>${String(n+1).padStart(2,'0')}</span><span>${title}</span></a>`).join('')}</nav></aside>`;
    if(panel==='nlp-proposal')return `<aside class="proposal-contents nlp-proposal-contents"><p class="proposal-index-heading">Explore the Applied NLP proposal</p><nav aria-label="Applied NLP proposal sections">${nlpProposalHeadings.map((title,n)=>`<a href="#nlp-proposal-section-${n+1}" data-nlp-proposal-jump="${n+1}"><span>${String(n+1).padStart(2,'0')}</span><span>${esc(title)}</span></a>`).join('')}</nav></aside>`;
    if(panel==='presentation')return `<aside class="proposal-contents"><p class="proposal-index-heading">In this presentation</p><nav aria-label="Presentation slides">${['The project','The complete workflow','The operating system','The research contribution','Evidence and evaluation','Delivery and feasibility','Specialist experience','Bounded market research'].map((title,n)=>`<a href="#presentation-slide-${n+1}" data-slide-jump="${n+1}"><span>${String(n+1).padStart(2,'0')}</span><span>${title}</span></a>`).join('')}</nav></aside>`;
    const headings=academicPlan(i).blocks.filter(b=>b.kind==='heading'&&b.level===2);
    return `<aside class="proposal-contents"><p class="proposal-index-heading">Explore the academic plan</p><nav aria-label="Academic plan sections">${headings.map((b,n)=>`<a href="#academic-section-${n+1}" data-academic-jump="${n+1}"><span>${String(n+1).padStart(2,'0')}</span><span>${esc(b.text.replace(/^\d+\.\s*/,''))}</span></a>`).join('')}</nav></aside>`;
  }
  function implementationNavigation(i) {
    const navigation=contents(i,'implementation').replace('class="proposal-contents"','class="proposal-contents" data-master-navigation');
    return `<details class="implementation-body-index"><summary>Explore the project <span aria-hidden="true">+</span></summary>${navigation}</details>`;
  }
  function productionNavigationMarkup(i) {
    return `<details class="project-body-index production-body-index"${window.matchMedia('(min-width:961px)').matches?' open':''}><summary>Explore the previous course draft <span aria-hidden="true">+</span></summary>${contents(i,'production-proposal')}</details>`;
  }
  function syncImplementationNavigation(root) {
    const index=root.querySelector('.implementation-body-index');
    if(index)index.open=window.matchMedia('(min-width:961px)').matches;
  }
  function placeSharedNavigation(root,panel) {
    const navigation=root.querySelector('[data-shared-navigation]');
    if(!navigation)return;
    const dedicated=['implementation','production-proposal'].includes(panel);
    navigation.hidden=dedicated;
    if(window.matchMedia('(min-width:961px)').matches&&!dedicated)root.querySelector('.sourcing-panels').prepend(navigation);
    else root.querySelector('.sourcing-header').after(navigation);
  }
  function updateNavigation(root,i,panel) {
    const implementation=panel==='implementation',production=panel==='production-proposal';
    // One navigation serves the continuous phone flow and the desktop A4 rail.
    const sharedNavigation=root.querySelector('[data-shared-navigation]');
    sharedNavigation.innerHTML=implementation||production?'':contents(i,panel);
    placeSharedNavigation(root,panel);
    let productionNavigation=root.querySelector('[data-production-navigation]');
    if(production){
      if(!productionNavigation){root.querySelector('.sourcing-panels').insertAdjacentHTML('afterbegin','<div class="production-navigation" data-production-navigation></div>');productionNavigation=root.querySelector('[data-production-navigation]');}
      productionNavigation.innerHTML=productionNavigationMarkup(i);
    }else productionNavigation?.remove();
    let bodyNavigation=root.querySelector('[data-implementation-navigation]');
    if(!implementation)bodyNavigation?.remove();
    else {
      if(!bodyNavigation){root.querySelector('.sourcing-panels').insertAdjacentHTML('afterbegin','<div class="implementation-navigation" data-implementation-navigation></div>');bodyNavigation=root.querySelector('[data-implementation-navigation]');}
      bodyNavigation.innerHTML=implementationNavigation(i);
      syncImplementationNavigation(root);
    }
  }
  function render({standalone = false, section = 'implementation'} = {}) {
    const i = project(); if (!i) return '<section class="tool-view"><h1>Project unavailable</h1><p>The sourcing record could not be loaded. Reload the page to try again.</p></section>';
    const f = i.appliedFraming;
    const active = panelId(sectionId(section));
    const metadata = i.projectHeaderMetadata||Object.fromEntries([...i.completeProposal.sourceMarkdown.matchAll(/^\*\*(Subtitle|Author|Date|Status):\*\*\s*(.+)$/gm)].map(([,key,value])=>[key,value.trim()]));
    const implementationActive=active==='implementation',productionActive=active==='production-proposal',nlpProposalActive=active==='nlp-proposal';
    const titleMarkup=esc(f.productName||f.label);
    const exportLabel=['implementation','academic','production-proposal'].includes(active)?'PREVIOUS PDF':'DOWNLOAD PDF';
    const headerDownload=download(i,implementationActive?'full':productionActive?'production':nlpProposalActive?'nlp':active==='appendix'?'appendix':active==='academic'?'academic':'full',exportLabel).replace('</button>','</button><button type="button" class="sourcing-button" data-project-ppt="/src/ai-project/autonomous-sourcing-presentation.pptx" data-pdf-filename="autonomous-sourcing-presentation.pptx"><span data-pdf-label>'+(implementationActive?'PREVIOUS PPT':'DOWNLOAD PPT')+'</span><span data-pdf-icon aria-hidden="true">↓</span></button>');
    return `<section class="tool-view sourcing-workspace" data-sourcing-workspace data-reading-layout="single-column" data-header-design="proposal-locked" data-project-square-shell="a4" data-active-panel="${active}" data-document-context="${implementationActive?'full':productionActive?'production-proposal':nlpProposalActive?'nlp-proposal':'full'}" data-production-export="${new URLSearchParams(location.search).has('productionPdf')}" data-production-pdf="${productionActive||new URLSearchParams(location.search).has('productionPdf')}" data-project-id="${i.slug}" aria-labelledby="projects-title">
      <header class="sourcing-header"><div class="sourcing-hero"><div class="sourcing-title-block"><h1 id="projects-title" tabindex="-1">${titleMarkup}</h1><div class="sourcing-header-abstract" aria-hidden="true"><img src="${assetUrl('/src/ai-project/assets/proposal-artwork/sourcing-header-ai-convergence-2026-09-29.png')}" alt="" decoding="async"></div><div class="sourcing-header-details"><p class="sourcing-subtitle" data-product-identity><strong>${esc(f.productDescriptor)}</strong><br><strong>Formal research title:</strong> ${esc(f.label)}</p><p class="sourcing-subtitle" data-proposal-subtitle>${esc(metadata.Subtitle)}</p><div class="sourcing-header-meta"><div class="sourcing-header-byline"><div class="sourcing-header-author"><p data-proposal-author><strong>Student<span class="sourcing-meta-colon">:</span></strong> ${esc(metadata.Author)}</p><p data-proposal-semester><strong>Semester<span class="sourcing-meta-colon">:</span></strong> Fall 2026 &amp; Capstone</p><p data-proposal-final-semester><strong>Final project:</strong> Next semester</p></div>${P.workstreams.filter(w=>['nlp','production'].includes(w.id)).map(w=>`<div class="sourcing-header-course" data-header-course="${w.id}"><a href="${esc(w.requirementsSource)}" aria-label="${esc(w.code+' '+w.course+' syllabus')}" data-header-course-code>${w.id==='nlp'?'Applied NLP':'AI in Production'}<span class="sourcing-meta-colon">:</span></a><p class="sourcing-header-course-name">${esc(w.course)}</p><p class="sourcing-header-instructor" data-header-instructor>${esc(w.owner)}</p></div>`).join('')}${headerDownload}</div><p class="sourcing-header-status" data-proposal-status data-default-status="${esc(metadata.Status)}"><strong>Status:</strong> ${esc(documentStatus(active,metadata.Status))}</p></div><div class="sourcing-header-actions" aria-label="Project controls"><div class="sourcing-tabs" role="tablist" aria-label="Project sections">${tabs.map(([id,n,label])=>`<button type="button" role="tab" id="sourcing-tab-${id}" aria-controls="sourcing-panel-${id==='appendix'&&primaryPanel(active)==='appendix'?active:id}" aria-selected="${primaryPanel(active)===id}" tabindex="${primaryPanel(active)===id?'0':'-1'}" data-sourcing-tab="${id}"${id==='presentation'?' data-sourcing-slides aria-label="Open six-slide full project presentation"':''}><span>${n}</span> <strong>${label}</strong></button>`).join('')}</div></div></div>
      </div></div>
      </header><div class="sourcing-navigation" data-shared-navigation${implementationActive||productionActive?' hidden':''}>${implementationActive||productionActive?'':contents(i,active)}</div>
      <p class="small-note" data-core-version-note>Active Master v2.6 · v2.5, v2.4, v2.3, v2.2, v2.1, v2.0 and v1.10 archived · Hybrid/TinyBERT are enabled for the approved local trial; independent quality promotion remains pending. Live communication retains separate release gates. Existing PDFs and PPT retain their prior approved versions.</p><div class="sourcing-panels">${productionActive?`<div class="production-navigation" data-production-navigation>${productionNavigationMarkup(i)}</div>`:''}<section class="sourcing-panel appendix-panel" role="tabpanel" id="sourcing-panel-appendix" aria-labelledby="sourcing-tab-appendix" tabindex="0" data-sourcing-panel="appendix" ${active==='appendix'?'':'hidden'}>${supportingNavigation('appendix')}${window.MAAI_SOURCING_APPENDIX.render()}</section>${implementationActive?`\n      <div class="implementation-navigation" data-implementation-navigation>${implementationNavigation(i)}</div>`:''}
      <section class="sourcing-panel" role="tabpanel" id="sourcing-panel-academic" aria-labelledby="sourcing-tab-appendix" tabindex="0" data-sourcing-panel="academic" ${active==='academic'?'':'hidden'}>
        ${supportingNavigation('academic')}${academicDocument(i,standalone)}
      </section>
      <section class="sourcing-panel sourcing-presentation-panel" role="tabpanel" id="sourcing-panel-presentation" aria-label="Sourcing presentation" tabindex="0" data-sourcing-panel="presentation" ${active==='presentation'?'':'hidden'}><div data-sourcing-deck></div></section>
      <section class="sourcing-panel" role="tabpanel" id="sourcing-panel-implementation" aria-labelledby="sourcing-tab-implementation" tabindex="0" data-sourcing-panel="implementation" ${active==='implementation'?'':'hidden'}>${window.MAAI_PROJECT_PRESENTATION.completeProposal(i,{inlineDocument:true})}${i.completeProposal.format==='approved-master-v2'?'':`<details class="sourcing-study sourcing-references"><summary>Supporting research references <span aria-hidden="true">+</span></summary><p>These sources inform the supporting study. They do not establish novelty or measured advantage.</p><ul>${i.sources.map(s=>`<li><a href="${esc(s.href)}">${esc(s.label)}</a></li>`).join('')}</ul></details>`}</section>
      <section class="sourcing-panel production-proposal-panel" role="tabpanel" id="sourcing-panel-production-proposal" aria-labelledby="sourcing-tab-appendix" tabindex="0" data-sourcing-panel="production-proposal" ${active==='production-proposal'?'':'hidden'}>${supportingNavigation('production-proposal')}${productionDocument()}</section>
      <section class="sourcing-panel nlp-proposal-panel" role="tabpanel" id="sourcing-panel-nlp-proposal" aria-labelledby="sourcing-tab-nlp-proposal" tabindex="0" data-sourcing-panel="nlp-proposal" ${active==='nlp-proposal'?'':'hidden'}>${nlpProposalDocument(i)}</section>
      </div>
    </section>`;
  }
  function updateDocumentContext(root,panel) {
    const baseline=panel==='implementation',production=panel==='production-proposal',nlpProposal=panel==='nlp-proposal',i=project();
    root.dataset.activePanel=panel;
    root.dataset.documentContext=baseline?'full':production?'production-proposal':nlpProposal?'nlp-proposal':'full';
    root.dataset.productionPdf=production||new URLSearchParams(location.search).has('productionPdf')?'true':'false';
    root.setAttribute('aria-labelledby','projects-title');
    const headerStatus=root.querySelector('[data-proposal-status]');
    if(headerStatus)headerStatus.innerHTML=`<strong>Status:</strong> ${esc(documentStatus(panel,headerStatus.dataset.defaultStatus))}`;
    const downloadGroup=root.querySelector('[data-download-group]');
    const downloadTarget=root.querySelector('.sourcing-header-byline');
    if(downloadGroup&&downloadTarget&&downloadGroup.parentElement!==downloadTarget)downloadTarget.append(downloadGroup);
    if(downloadGroup)downloadGroup.hidden=false;
    const button=root.querySelector('[data-project-pdf]');
    if(!button||!i)return;
    const file=panel==='appendix'?supportingAppendixPdf:panel==='academic'?academicPdf:baseline?implementationPdf:production?productionPdf:i.proposalDownloads.find(item=>item.track=== (nlpProposal?'nlp':'full'));
    const label='DOWNLOAD PDF';
    button.dataset.projectPdf=file.href;button.dataset.pdfFilename=pdfFilename(file);button.dataset.pdfTrack=panel==='appendix'?'appendix':panel==='academic'?'academic':baseline?'full':production?'production':nlpProposal?'nlp':'full';button.dataset.originalLabel=label;
    button.querySelector('[data-pdf-label]').textContent=label;button.querySelector('[data-pdf-icon]').textContent='↓';button.disabled=false;button.removeAttribute('title');delete button.dataset.downloadState;
    if(['implementation','academic','production-proposal'].includes(panel)){button.querySelector('[data-pdf-label]').textContent='PREVIOUS PDF';button.dataset.originalLabel='PREVIOUS PDF';button.title=baseline?'Previous approved export; Master v2.6 is the active on-screen source.':production?'Previous approved export of the archived course draft; use Master v2.6 for the intended main submission.':'Previous approved export of the supporting Academic plan.';}
    const ppt=root.querySelector('[data-project-ppt] [data-pdf-label]');
    if(ppt)ppt.textContent=baseline?'PREVIOUS PPT':'DOWNLOAD PPT';
    const pdfLabel=button.querySelector('[data-pdf-label]');pdfLabel.style.whiteSpace='';pdfLabel.style.minWidth='';pdfLabel.style.maxWidth='';
    const feedback=button.closest('[data-download-group]')?.querySelector('[data-pdf-status]');if(feedback)feedback.textContent='';
  }
  function navigate(root, section, {focus = true, scroll = true} = {}) {
    if (!root) return;
    const selected = sectionId(section), panel = panelId(selected);
    root.querySelectorAll('[data-sourcing-panel]').forEach(el=>el.hidden=el.dataset.sourcingPanel!==panel);
    root.querySelectorAll('[data-sourcing-tab]').forEach(el=>{const active=el.dataset.sourcingTab===primaryPanel(panel);el.setAttribute('aria-selected',String(active));el.tabIndex=active?0:-1;if(el.dataset.sourcingTab==='appendix')el.setAttribute('aria-controls','sourcing-panel-'+(active?panel:'appendix'));});
    const tab=root.querySelector('[data-sourcing-tab="'+primaryPanel(panel)+'"]');
    updateNavigation(root,project(),panel);
    updateDocumentContext(root,panel);
    if(panel==='production-proposal')document.fonts.ready.then(()=>{if(root.isConnected)paginateProduction(root,{expanded:root.querySelector('[data-production-proposal-document]')?.dataset.accExpanded==='true'});});
    if(['academic','implementation'].includes(panel))document.fonts.ready.then(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>{
      if(root.isConnected){syncEditorialPagination(root,panel);root._proposalReader?.refresh();}
    })));
    if(panel==='presentation')root._slidesDeck?.show(root._slidesDeck.index());
    root._proposalReader?.activate(panel);
    if(scroll)window.scrollTo({top:0,left:0,behavior:'instant'});
    if(focus)tab?.focus({preventScroll:true});
    if(selected==='blueprint'&&scroll)requestAnimationFrame(()=>{const heading=root.querySelector('#blueprint-section-1');heading?.focus({preventScroll:true});heading?.scrollIntoView({block:'start',behavior:'instant'});root._proposalReader?.refresh();});
  }
  function createReadingNavigation(root) {
    const header=root.querySelector('.sourcing-header');
    const appHeader=document.querySelector('.atlas-header,#workspace-header');
    const appDock=document.querySelector('.atlas-dock');
    let active=['academic','production-proposal'].includes(root.dataset.activePanel)?root.dataset.activePanel:'implementation',pending=0;
    const update=()=>{
      if(!root.isConnected)return;
      const headerHeight=header.getBoundingClientRect().height;
      const appTop=appHeader?.getBoundingClientRect().bottom||0;
      const dockHeight=appDock?.getBoundingClientRect().height||0;
      // Match the same complete-header reading rule in every project view.
      const freeze=window.innerWidth>960;
      root.dataset.freezeHeader=String(freeze);
      root.style.setProperty('--sourcing-frozen-header-h',(freeze?headerHeight:0)+'px');
      // Keep the active Explore rail aligned to the A4 body-grid column
      // without inheriting the document footer's sticky boundary.
      const index=root.querySelector('.implementation-navigation,.production-navigation,.sourcing-panels > .sourcing-navigation')||root.querySelector(':scope > .sourcing-navigation');
      if(index){
        const frame=root.querySelector('.sourcing-panels'),box=frame.getBoundingClientRect(),style=getComputedStyle(frame);
        const columns=style.gridTemplateColumns.split(' ').map(parseFloat);
        if(columns.length===2&&columns.every(Number.isFinite)){
          index.style.setProperty('--sourcing-index-left',(box.left+parseFloat(style.paddingLeft)+columns[0]+parseFloat(style.columnGap))+'px');
          index.style.setProperty('--sourcing-index-width',columns[1]+'px');
          index.style.setProperty('--sourcing-index-top',(header.getBoundingClientRect().bottom+10)+'px');
          index.style.setProperty('--sourcing-index-root-top',(header.getBoundingClientRect().bottom-root.getBoundingClientRect().top+10)+'px');
        }
      }
      // Keep the full stationary rail; reduce contrast only behind the reading index.
      const rail=root.querySelector('.sourcing-header-abstract');
      if(rail&&index&&window.innerWidth>960){
        const railTop=rail.getBoundingClientRect().top;
        const links=index.querySelector('.proposal-contents')||index;
        const bounds=links.getBoundingClientRect();
        const start=Math.max(0,bounds.top-railTop),end=Math.max(start,bounds.bottom-railTop);
        for(const [name,value] of [['fade-start',Math.max(0,start-28)],['nav-top',start],['nav-bottom',end],['fade-end',end+48]])rail.style.setProperty('--rail-'+name,value+'px');
      }
      const top=appTop+(freeze?headerHeight:0)+30;
      const headings=[...root.querySelectorAll(`[data-sourcing-panel="${active}"] ${active==='appendix'?'h3[id]':'h2'}`)];
      let current=headings[0];
      for(const heading of headings){if(heading.getBoundingClientRect().top<=top)current=heading;else break;}
      // The short final academic section can reach the page end before the heading reaches the top.
      const last=headings.at(-1),scrolling=document.scrollingElement;
      if(['appendix','academic','implementation','production-proposal','nlp-proposal'].includes(active)&&last&&scrolling&&window.scrollY>=scrolling.scrollHeight-window.innerHeight-2&&last.getBoundingClientRect().top<window.innerHeight-dockHeight)current=last;
      root.querySelectorAll('[data-proposal-jump],[data-academic-jump],[data-implementation-jump],[data-blueprint-jump],[data-production-proposal-jump],[data-nlp-proposal-jump],[data-appendix-jump]').forEach(link=>{
        if(current&&link.getAttribute('href')==='#'+current.id)link.setAttribute('aria-current','location');else link.removeAttribute('aria-current');
      });
    };
    const queue=()=>{cancelAnimationFrame(pending);pending=requestAnimationFrame(update);};
    const textChanges=new MutationObserver(queue);
    textChanges.observe(root,{childList:true,characterData:true,subtree:true});
    const implementationBreakpoint=window.matchMedia('(min-width:961px)');
    const syncImplementationBreakpoint=()=>{updateNavigation(root,project(),active);syncImplementationNavigation(root);syncEditorialPagination(root,active);};
    implementationBreakpoint.addEventListener('change',syncImplementationBreakpoint);
    syncImplementationBreakpoint();
    const resize=new ResizeObserver(queue);[header,appHeader,appDock].filter(Boolean).forEach(el=>resize.observe(el));
    window.addEventListener('scroll',queue,{passive:true});window.addEventListener('resize',queue);
    const destroy=()=>{resize.disconnect();textChanges.disconnect();cancelAnimationFrame(pending);implementationBreakpoint.removeEventListener('change',syncImplementationBreakpoint);window.removeEventListener('scroll',queue);window.removeEventListener('resize',queue);window.removeEventListener('maai:view-rendered',viewChanged);};
    const viewChanged=()=>{if(!root.isConnected)destroy();};window.addEventListener('maai:view-rendered',viewChanged);
    document.fonts.ready.then(queue);
    return {activate(panel){active=panel;update();},refresh:queue,destroy};
  }
  let disposeReadingNavigation=()=>{};
  function mount(root, {onNavigate,onProductionAnchor} = {}) {
    if(root)root._onProductionAnchor=onProductionAnchor;
    if (!root) return;
    disposeReadingNavigation();
    if(root.dataset.activePanel==='production-proposal')updateDocumentContext(root,'production-proposal');
    root._proposalReader=createReadingNavigation(root);
    root._proposalReader.activate(root.querySelector('[data-sourcing-panel]:not([hidden])')?.dataset.sourcingPanel||'implementation');
    disposeReadingNavigation=()=>root._proposalReader.destroy();
    const select = section => {
      onNavigate?.(section);navigate(root,section);
    };
    root._slidesDeck=window.MAAI_SOURCING_SLIDES.mount(root.querySelector('[data-sourcing-deck]'),{
      onProposal:()=>select('proposal'),
      onChange:number=>root.querySelectorAll('[data-slide-jump]').forEach(link=>{if(Number(link.dataset.slideJump)===number)link.setAttribute('aria-current','step');else link.removeAttribute('aria-current');})
    });
    const productionPages=root.querySelector('[data-production-proposal-document]');
    productionPages?.addEventListener('click',event=>{
      if(!event.target.closest('[data-acc-reference-open]'))return;
      event.preventDefault();
      const supplement=root.querySelector('[data-acc-reference-supplement]');
      if(supplement){supplement.querySelector('.acc-reference-heading')?.focus({preventScroll:true});supplement.scrollIntoView({block:'start',behavior:'instant'});}
      root._proposalReader.refresh();
    });
    if(root.dataset.activePanel==='production-proposal')document.fonts.ready.then(()=>{if(root.isConnected)paginateProduction(root);});
    if(['academic','implementation'].includes(root.dataset.activePanel))document.fonts.ready.then(()=>{if(root.isConnected){syncEditorialPagination(root,root.dataset.activePanel);root._proposalReader.refresh();}});
    root.addEventListener('keydown',event=>{
      const tab=event.target.closest('[data-sourcing-tab]');if(!tab)return;
      const keys=['ArrowLeft','ArrowRight','Home','End'];if(!keys.includes(event.key))return;
      event.preventDefault();const current=tabs.findIndex(([id])=>id===tab.dataset.sourcingTab);
      const next=event.key==='Home'?0:event.key==='End'?tabs.length-1:(current+(event.key==='ArrowRight'?1:-1)+tabs.length)%tabs.length;
      select(tabs[next][0]);
    });
    root.addEventListener('click', async event => {
      const supporting=event.target.closest('[data-supporting-document]');
      if(supporting){event.preventDefault();select(supporting.dataset.supportingDocument);return;}
      const accJump=event.target.closest('.production-editorial .acc-reference-index a,.implementation-acc-reference .acc-reference-index a');
      if(accJump){
        event.preventDefault();event.stopPropagation();
        const target=root.querySelector(accJump.getAttribute('href'));
        if(target){
          target.tabIndex=-1;target.focus({preventScroll:true});
          const offset=(document.querySelector('.atlas-header,#workspace-header')?.getBoundingClientRect().height||0)+(root.dataset.freezeHeader==='true'?(root.querySelector('.sourcing-header')?.getBoundingClientRect().height||0):0)+24;
          const top=Math.max(0,target.getBoundingClientRect().top+window.scrollY-offset);
          requestAnimationFrame(()=>window.scrollTo({top,behavior:'instant'}));
        }
        root._proposalReader.refresh();return;
      }
      const slideJump=event.target.closest('[data-slide-jump]');
      if(slideJump){event.preventDefault();event.stopPropagation();root._slidesDeck.go(Number(slideJump.dataset.slideJump)-1);return;}
      const jump=event.target.closest('[data-proposal-jump],[data-academic-jump],[data-academic-map-jump],[data-implementation-jump],[data-blueprint-jump],[data-production-proposal-jump],[data-nlp-proposal-jump],[data-appendix-jump],[data-proposal-top]');
      if(jump){
        event.preventDefault();event.stopPropagation();
        const panel=jump.hasAttribute('data-appendix-jump')?'appendix':jump.hasAttribute('data-implementation-jump')?'implementation':jump.hasAttribute('data-academic-jump')||jump.hasAttribute('data-academic-map-jump')?'academic':jump.hasAttribute('data-blueprint-jump')?'implementation':jump.hasAttribute('data-production-proposal-jump')?'production-proposal':jump.hasAttribute('data-nlp-proposal-jump')?'nlp-proposal':'implementation';
        if(!jump.hasAttribute('data-proposal-top')&&root.querySelector(`[data-sourcing-panel="${panel}"]`).hidden){
          onNavigate?.(panel);navigate(root,panel,{focus:false,scroll:false});
        }
        if(jump.hasAttribute('data-proposal-top')){window.scrollTo({top:0,behavior:'instant'});root.querySelector('#projects-title').focus({preventScroll:true});}
        else {
          const target=root.querySelector('#'+(jump.hasAttribute('data-blueprint-jump')?'blueprint':jump.hasAttribute('data-proposal-jump')?'proposal':panel)+'-section-'+Number(jump.dataset.productionProposalJump||jump.dataset.implementationJump||jump.dataset.academicJump||jump.dataset.academicMapJump||jump.dataset.blueprintJump||jump.dataset.nlpProposalJump||jump.dataset.appendixJump||jump.dataset.proposalJump));
          if(target){
            target.focus({preventScroll:true});
            const offset=(document.querySelector('.atlas-header,#workspace-header')?.getBoundingClientRect().height||0)+(root.dataset.freezeHeader==='true'?(root.querySelector('.sourcing-header')?.getBoundingClientRect().height||0):0)+24;
            const top=Math.max(0,target.getBoundingClientRect().top+window.scrollY-offset);
            requestAnimationFrame(()=>window.scrollTo({top,behavior:'instant'}));
          }
        }
        root._proposalReader.refresh();return;
      }
      const tab = event.target.closest('[data-sourcing-tab]');
      if (tab) {select(tab.dataset.sourcingTab);return;}
      const citation=event.target.closest('[data-appendix-citation]');
      if(citation){event.preventDefault();const target=root.querySelector(citation.getAttribute('href'));target?.focus({preventScroll:true});target?.scrollIntoView({block:'start',behavior:'instant'});return;}
      const button = event.target.closest('[data-project-pdf],[data-project-ppt]'); if (!button) return;
      const format=button.hasAttribute('data-project-ppt')?'PPT':'PDF';
      const group=button.closest('[data-download-group]'),status=group.querySelector('[data-pdf-status]');
      if (button.disabled) return;
      const label=button.querySelector('[data-pdf-label]'),icon=button.querySelector('[data-pdf-icon]');button.dataset.originalLabel ||= label.textContent;label.textContent='Preparing '+format+'…';icon.textContent='…';delete button.dataset.downloadState;button.disabled=true;status.textContent='Preparing your '+format+'…';button.title=status.textContent;
      const abort=new AbortController(),timeout=setTimeout(()=>abort.abort(),20000);
      try {
        const response=await fetch(button.dataset.projectPdf||button.dataset.projectPpt,{signal:abort.signal,cache:'no-cache'});
        if (!response.ok) throw new Error('Unavailable');
        const bytes=await response.arrayBuffer();
        const signature=new TextDecoder().decode(bytes.slice(0,5));
        if(format==='PDF'?signature!=='%PDF-':!signature.startsWith('PK'))throw new Error('Invalid '+format);
        const url=URL.createObjectURL(new Blob([bytes],{type:format==='PDF'?'application/pdf':'application/vnd.openxmlformats-officedocument.presentationml.presentation'}));
        const anchor=document.createElement('a');anchor.href=url;anchor.download=button.dataset.pdfFilename;document.body.append(anchor);anchor.click();anchor.remove();setTimeout(()=>URL.revokeObjectURL(url),10000);
        status.textContent=format+' download started.';label.textContent=button.dataset.originalLabel;icon.textContent='✓';button.title=status.textContent;
      } catch { status.textContent='Could not download this '+format+'. Check your connection and try again.';button.dataset.downloadState='error';label.textContent='Download failed · Retry';icon.textContent='↻';button.title=status.textContent; }
      finally {clearTimeout(timeout);button.disabled=false;}
    });
  }
  window.MAAI_PROJECT_WORKSPACE={render,mount,navigate,sections,sectionId,academicPlan,pdfDownloadNames};
})();
