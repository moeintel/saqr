(() => {
  const P = window.MAAI_PROJECTS;
  const tracks = ['nlp', 'production', 'capstone'];
  const facultyNames = {nlp:'Professor Artem Shelmanov',production:'Professor Manzoor Khan'};
  const tabs = [['implementation','01','Project Proposal'],['nlp-proposal','02','ANLP Proposal'],['anlp-final-report','11','ANLP Submission'],['appendix','03','Supporting'],['agents','04',"SAQR's Agents"],['course-map','05','Course map'],['software-review','08','Software Review'],['anlp-presentation','12','ANLP Presentation'],['assignment-2','06','AIP Assignment #2'],['assignment-3','07','AIP Assignment #3']];
  const assignment3Index = '/api/documentation/docs/assessments/ai_in_production/assignment-3/index.html';
  const railOrder = ['implementation','agents','course-map','software-review','anlp-presentation','nlp-proposal','anlp-final-report','assignment-2','assignment-3'];
  const assignmentTabs = new Set(['nlp-proposal','anlp-final-report','assignment-2','assignment-3']);
  const sections = ['software-review', 'refactor-journey', 'professor-handoff', 'inference-autopilot', 'capstone-final-slides', 'assignment-3', 'assignment-2', 'agents', 'course-map', 'appendix', 'proposal', 'academic', 'presentation', 'implementation', 'blueprint', 'production-proposal', 'nlp-proposal', 'anlp-final-report', 'anlp-presentation', 'versions', 'requirements', 'overview', ...tracks];
  const sectionId = section => ['refactor-journey','professor-handoff'].includes(section) ? 'software-review' : section === 'overview' ? 'proposal' : sections.includes(section) ? section : 'implementation';
  const panelId = section => ['blueprint','proposal','overview'].includes(section) ? 'implementation' : ['inference-autopilot','capstone-final-slides','assignment-3','assignment-2','agents','course-map','software-review','refactor-journey','professor-handoff','appendix','presentation','implementation','production-proposal','nlp-proposal', 'anlp-final-report', 'anlp-presentation'].includes(section) ? section : tracks.includes(section) || ['academic','versions','requirements'].includes(section) ? 'academic' : 'implementation';
  const isAixora = panel => ['inference-autopilot','capstone-final-slides'].includes(panel);
  const esc = value => String(value ?? '').replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;').replaceAll("'", '&#39;');
  const primaryPanel = panel => ['academic','production-proposal'].includes(panel) ? 'appendix' : panel;
  function documentStatus(panel, fallback) {
    if(panel==='inference-autopilot')return 'Investment Memorandum';
    if(panel==='assignment-3')return 'AIP Assignment #3 · Historical 12 November 2026 engineering pack';
    if(panel==='assignment-2')return 'AIP Assignment #2 · Project Proposal and Architecture Deliverable Annex · Submission unconfirmed';
    if(panel==='agents')return "SAQR's Agents · Shared case, evidence and buyer authority";
    if(panel==='course-map')return 'Course map · Dated 24 October 2026 component record';
    if(panel==='software-review')return 'Software Review · Locked choices, dated evidence and remaining work';
    if(panel==='refactor-journey')return 'Refactor Journey · Locked architecture, sprints, ledgers and saved evidence';
    if(panel==='professor-handoff')return 'Professor Handoff · Source package, installation and demonstration';
    if(panel==='implementation')return 'AI in Production · Fall 2026 Final Proposal · Submission unconfirmed';
    if(panel==='anlp-presentation')return 'ANLP Presentation · Applied Natural Language Processing';
    if(panel==='anlp-final-report')return 'ANLP Submission · 4-page main report, references and appendix · Submission unconfirmed';
    if(panel==='nlp-proposal')return 'ANLP Proposal · Assignment #1 · NLP study within Saqr · Submission unconfirmed';
    if(panel==='production-proposal')return 'Historical AI in Production course companion';
    if(panel==='academic')return 'Academic plan · Earlier supporting material';
    if(panel==='appendix')return 'Supporting · Earlier appendix and planning material';
    return fallback;
  }
  function supportingNavigation(panel) {
    const documents=[['appendix','Earlier supporting appendix'],['academic','Earlier academic plan'],['production-proposal','Historical AI in Production course companion']];
    const links=documents.map(([id,label])=>`<a href="#view=projects&project=${id}" data-supporting-document="${id}"${panel===id?' aria-current="page"':''}>${label}</a>`).join(' · ');
    const archive=panel==='production-proposal'?'<p class="small-note" data-production-archive-note><strong>Historical course companion · frozen 24 October 2026; its approved study design is preserved.</strong> The Fall 2026 Final Proposal is the intended main AI in Production submission. <a href="/docs/history/course-proposals/ai-in-production/2026-10-24/proposal-draft.md" target="_blank" rel="noopener">Read the frozen course draft</a>. <a href="#view=projects&project=implementation" data-supporting-document="implementation">Open Project Proposal →</a></p>':'';
    return `<div class="sourcing-study" data-supporting-documents><p class="small-note"><strong>Supporting documents:</strong> ${links}</p><p class="small-note">Earlier planning text and illustrations are preserved here. Project Proposal and SAQR’s Agents describe the current one-case, four-role, five-capability product. Each assessed study keeps its own adopted proposal and frozen protocol; this supporting material does not revise them. SFT/DPO references here remain later planning, not execution or results.</p>${archive}</div>`;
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
  const implementationPdf={href:'/api/documentation/docs/reference/fall-2026-successor-v0.10/saqr-fall-2026-v0.10-architecture-r1.pdf',filename:'saqr-fall-2026-v0.10-architecture-r1.pdf',title:'Previous approved PDF · v0.10 / Architecture r1; the current v0.12 / Cover r1 reader is in Project Proposal'};
  const assignmentPdf={...implementationPdf,filename:'saqr-aip-assignment-2-v0.10-architecture-r1.pdf',title:'Previous approved AIP Assignment #2 PDF · v0.10 / Architecture r1'};
  const proposalPdf={href:'/src/ai-project/assets/fall-2026-v0.12-cover-r3-pdf/Saqr_Project_Proposal_Mohammad_Abu_Jafar_v0.12_Cover_r3.pdf',filename:'Saqr_Project_Proposal_Mohammad_Abu_Jafar_v0.12_Cover_r3.pdf',visibleLabel:'Download proposal PDF',label:'Download current Project Proposal PDF',title:'Current Project Proposal · v0.12 / Cover r3 · 19 A4 pages; the dated checklist remains in Professor Handoff'};
  const aixoraPdf={href:'/src/ai-project/assets/aixora/demand-capacity/AIXORA_Capstone_Proposal.pdf?v=20261108-cover-16',filename:'AIXORA_Capstone_Proposal.pdf',title:'Download AIXORA proposal PDF · Cover + 6 A4 pages'};
  const pendingDownloads=new WeakMap();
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
  function assignmentDownload(section) {
    if(section==='implementation'||section==='assignment-2')return {...proposalPdf};
    if(['assignment-3','software-review','refactor-journey','professor-handoff','anlp-final-report','anlp-presentation'].includes(section))return null;
    if (section !== 'nlp-proposal' && !assignmentTabs.has(section)) return null;
    const file = section === 'assignment-2'
      ? assignmentPdf
      : project()?.proposalDownloads.find(item => item.track === 'nlp');
    if (!file) return null;
    const [, , label] = tabs.find(([id]) => id === section);
    return {href:file.href, filename:pdfFilename(file), ...(section==='nlp-proposal' ? {visibleLabel:'Historical October PDF',label:'Download historical October Applied NLP PDF',title:'Historical October photography proposal PDF; the current R6 proposal is in the reader. No approved current R6 PDF exists.'} : {label:`Download ${label} PDF`,title:file.title})};
  }
  function currentEditionLabel() {
    return 'Fall 2026 Project Proposal v0.12 · Cover r3 · 19 A4 pages · Submission and faculty acceptance unconfirmed';
  }
  const names = {nlp: 'Applied NLP', production: 'AI in Production', capstone: 'Individual capstone'};
  const supportingAppendixPdf={href:'/src/ai-project/supporting-appendix-business-methods-and-nlp-foundations.pdf',filename:'supporting-appendix-business-methods-and-nlp-foundations.pdf'};
  function download(i, track, label) {
    const file = track === 'assignment-2' ? assignmentPdf : track === 'appendix' ? supportingAppendixPdf : track === 'academic' ? academicPdf : ['full','implementation'].includes(track) ? implementationPdf : track === 'production' ? productionPdf : i.proposalDownloads.find(f => f.track === track);
    return `<div class="sourcing-download" data-download-group><button type="button" class="sourcing-button ${['full','implementation'].includes(track) ? 'is-primary' : ''}" title="${file.title || (file===assignmentPdf?'Download AIP Assignment #2 PDF · 19 A4 pages':file===implementationPdf?'Download Fall 2026 Final Proposal · 19 A4 pages':label==='DOWNLOAD PDF'?'Download PDF':esc(label))}" data-project-pdf="${esc(file.href)}" data-pdf-filename="${esc(pdfFilename(file))}" data-pdf-track="${track}"><span data-pdf-label${label==='Full business proposal PDF'?' style="white-space:normal;min-width:0;max-width:84px"':''}>${esc(file===implementationPdf?'Previous PDF':label)}</span> <span data-pdf-icon aria-hidden="true">↓</span></button><p class="sourcing-download-status" role="status" aria-live="polite" data-pdf-status></p></div>`;
  }
  function academicPlan(i) {
    const blocks=[], e=i.proposal.editorial;
    const heading=(level,text,academicRole='')=>blocks.push({kind:'heading',level,text,...(academicRole?{academicRole}:{})});
    const paragraph=(text,academicRole='')=>blocks.push({kind:'paragraph',text,...(academicRole?{academicRole}:{})});
    const leads={
      nlp:'This contribution studies the language-understanding component of the sourcing service. It tests whether requests, supplier evidence and quotations can be interpreted without losing important conditions or making conclusions that the documents do not support.',
      production:'This contribution studies deployment and operation of the four-role sourcing service for full-case delegation, direct specialist work and inspectable outcomes. It tests reliability under increasing workload, delayed replies, changing requirements and process failures while preserving buyer authority and declared quality, latency, throughput and total-cost limits.',
      capstone:'The later individual capstone is the complete sourcing project, including the model. It integrates market research, autonomous routine supplier communication, offer comparison, accumulated supplier and pricing knowledge, and the inference-time Adaptive Context Controller. A separate SFT and DPO study tests model specialization while holding the ACC fixed.'
    };
    const journey={
      project:{title:i.appliedFraming.label,text:'One applied sourcing project supports three distinct academic contributions.'},
      start:{title:'Confirm one credible case and the access needed to run it',text:i.appliedFraming.firstMilestone},
      nlp:{title:'Applied NLP',text:'Studies whether requests, supplier evidence and quotations can be interpreted without losing conditions or making unsupported conclusions.',points:['Build: labelled corpus and grounded extraction/retrieval pipeline','Evaluate: fixed documents and replayed messages','Boundary: does not require live mailbox deployment']},
      production:{title:'AI in Production',text:'Studies reliable deployment and operation of the four-role sourcing service under workload, changed requirements, delayed replies and failures.',points:['Build: shared four-role workflow with five independent capabilities, buyer controls and Model Service','Evaluate: controlled runtime replay plus real-model quality, latency and cost','Boundary: independent of NLP results; buyer retains commercial authority']},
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
    paragraph('The Academic Plan separates one complete sourcing project into three assessed contributions. Applied NLP studies whether requests, quotations and supplier evidence can be interpreted without losing conditions or making unsupported conclusions. AI in Production studies whether the four-role sourcing service can be deployed and operated reliably under workload, delayed replies, changed requirements and failures while preserving buyer authority and operating limits. The later individual capstone integrates the complete system, adds model specialization and evaluates new individual work on fresh cases.');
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
    paragraph('The project will deliver a permitted, labelled set of requests, supplier records, quotations and linked correspondence, together with an evidence-grounded extraction and matching pipeline. Within the complete sourcing system, this pipeline supplies language understanding to four specialist roles: Sourcing Lead (brief and coordination), Supplier Intelligence (research and qualification), Commercial Intelligence, and Supplier Engagement & Negotiation. This assessment evaluates retrieval, extraction and evidence support; workflow reliability and procurement scoring remain separate.');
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
    paragraph('Deploy and operate the four-role sourcing service for full-case delegation, direct specialist work and inspectable outcomes. Use one durable case, buyer mandate, shared Model Service, explicit role handoffs and deterministic action/commercial gates. NLP/retrieval construct state; assessment emits signals; ACC selects a bounded response before workflow validation. Controlled structured-event replays with a fixed language component isolate runtime faults; real model calls measure model-facing quality, latency, structured-output failures and full cost. Evaluate ACC separately under matched conditions.');
    heading(3,'3.3 Method and evidence');
    paragraph('Four specialist roles cover brief and coordination, supplier research and qualification, commercial intelligence, and supplier engagement and bounded negotiation. Buyers can delegate a case or enter through a specialist while retaining shared requirements, evidence and authority. Routine supplier exchanges are autonomous inside a confirmed mandate. Buyers control material requirement changes, exceptions and commercial decisions. Outlook/Microsoft 365 and the complete live communications workspace remain planned integration work; buyer-approved award/rejection notices remain a separate planned extension beyond quotation readiness.');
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
    paragraph('The capstone will deliver the integrated system and a reviewed sourcing-decision dataset. Any inherited Fall work must be attributed and reused only under applicable faculty conditions. New individual integration and fresh system and model evaluation across the four specialist roles must demonstrate the capstone contribution.');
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
    return '<p class="small-note" data-course-revision-note>Earlier supporting academic overview · based on the preserved Master v3.1 learning map. The 19 October plan, this view’s prior edition and the 5 October illustrations remain preserved. Project Proposal and SAQR’s Agents govern the current four-role, five-capability product. Applied NLP and Production retain their separate adopted study sources; AIXORA has its own capstone proposal. SFT/DPO here remains later planning, not execution or results. PDF/PPT downloads retain their previous approved versions.</p>'+html;
  }
  function projectProposalCover(i) {
    const framing=i.appliedFraming,full=i.completeProposal;
    const edition=full.sourceMarkdown.match(/^\*\*Reference version:\*\*\s*(.+)\.\s*$/m)?.[1]||full.referenceVersion;
    const alt=`SAQR. ${i.projectHeaderMetadata.Subtitle} ${i.projectHeaderMetadata.Author}. Fall 2026. Applied NLP: Prof. Artem. AI in Production: Prof. Manzoor.`;
    return `<div class="project-proposal-cover" data-presentation-only="true"><h2 id="proposal-section-0" tabindex="-1">Project Proposal</h2><img class="proposal-cover-artwork" src="${assetUrl('/src/ai-project/assets/proposal-artwork/project-proposal-cover-v2.8.svg')}" width="1086" height="1448" alt="${esc(alt)}"><p class="proposal-cover-record">Master v${esc(edition)} · Submission and faculty acceptance unconfirmed. Concept illustration; figures in the photograph are not measured results.</p></div>`;
  }
  const a4Documents={agents:['[data-project-agent-guide] .agent-guide-reading','Four roles'],academic:['[data-academic-document]','Academic plan'],'production-proposal':['[data-production-proposal-document]','AI in Production companion'],'nlp-proposal':['[data-nlp-proposal-document]','Applied NLP'],appendix:['[data-appendix-document]','Supporting Appendix']};
  const reportPanels=new Set(['nlp-proposal','appendix']);
  function editorialA4Folio(sheet,page,total) {
    const number=String(page).padStart(2,'0'),totalLabel=String(total).padStart(2,'0');
    const footer=sheet.querySelector('.project-a4-sheet-folio');
    if(!footer)return;
    footer.setAttribute('aria-label',`Reading page ${number} of ${totalLabel}`);
    footer.querySelector('[data-project-a4-page]').textContent=number;
    footer.querySelector('[data-project-a4-total]').textContent=totalLabel;
  }
  const editorialPageFits=body=>body.scrollHeight<=body.clientHeight+1&&body.scrollWidth<=body.clientWidth+1;
  function restoreEditorialDocument(documentNode) {
    if(!documentNode?._a4SourceMarkup)return;
    documentNode.innerHTML=documentNode._a4SourceMarkup;
    delete documentNode.dataset.a4PagesReady;
    delete documentNode.dataset.a4PageCount;
  }
  // Read only an existing leading label; never infer a role from prose farther into the paragraph.
  const paragraphRole=label=>{
    if(!label.endsWith(':'))return '';
    if(/(?:^|\s)question:$/i.test(label))return 'question';
    if(/^(?:hypothetical|worked|illustrative) example:$/i.test(label))return 'example';
    if(/^(?:concise )?problem statement:$/i.test(label))return 'statement';
    if(/^author(?: and proposed project lead)?:$/i.test(label))return 'attribution';
    return 'labelled';
  };
  function paginateEditorialDocument(root,panel) {
    if(!a4Documents[panel])return;
    const documentNode=root.querySelector(a4Documents[panel][0]);
    if(!documentNode)return;
    documentNode._a4SourceMarkup ||= documentNode.innerHTML;
    if(documentNode.dataset.a4PagesReady==='true')return;
    restoreEditorialDocument(documentNode);
    for(const paragraph of documentNode.querySelectorAll('.body-chapter p')){
      if(paragraph.textContent.trim().startsWith('Course map:')&&paragraph.querySelector('a[href*="project=course-map"]'))paragraph.dataset.courseLinks='true';
      const label=paragraph.firstChild;
      if(label?.nodeType!==1||label.tagName!=='STRONG'||paragraph.closest('td,th,li'))continue;
      const role=paragraphRole(label.textContent.replace(/\s+/g,' ').trim());
      if(role)paragraph.dataset.readingRole=role;
      if(role&&paragraph.textContent.trim()===label.textContent.trim())paragraph.dataset.keepWithNext='true';
    }
    for(const table of documentNode.querySelectorAll('table')){
      const cells=[...(table.tHead?.rows[0]?.cells||[])],labels=cells.map(cell=>cell.textContent.trim());
      if(labels[1]==='USD ceiling')table.dataset.financialTable='true';
      if(panel!=='implementation')continue;
      // Column widths follow the content's role; retain generous horizontal padding.
      const reportColumns={
        'Trigger':[45,55], 'Proposed retention':[45,55], 'Course area':[60,40],
        'Mock evidence / output':[36,36,28], 'Component':[25,30,45]
      };
      const widths=table.hasAttribute('data-financial-table')?[75,25]:
        reportColumns[labels[0]]||(cells.length===2?[32,68]:cells.length===3?[25,40,35]:null);
      if(widths?.length===cells.length)cells.forEach((cell,index)=>cell.style.setProperty('width',widths[index]+'%','important'));
    }
    const source=[...documentNode.children].flatMap(node=>node.matches('.body-chapter,.opening,.nlp-proposal-identity')?[...node.children]:[node]);
    // Old appendix page cuts split a single table into adjacent fragments.
    // Rejoin only matching columns; the paginator repeats their header at real page breaks.
    if(panel==='appendix')for(let index=1;index<source.length;index++){
      const previous=source[index-1],node=source[index];
      if(!previous.matches('table')||!node.matches('table')||!previous.tHead||!node.tHead||previous.caption||node.caption||previous.tFoot||node.tFoot)continue;
      const columns=table=>[...table.tHead.rows].map(row=>[...row.cells].map(cell=>cell.textContent.replace(/\s+/g,' ').trim()));
      if(JSON.stringify(columns(previous))!==JSON.stringify(columns(node)))continue;
      previous.append(...node.tBodies);source.splice(index--,1);
    }
    const sectionName=panel==='agents'?root.querySelector('#agent-guide-title')?.textContent||a4Documents[panel][1]:a4Documents[panel][1];
    let current=null,currentSection=panel==='agents'?sectionName:'';
    const pages=[];
    let contentsBody=null;
    const newPage=()=>{
      const sheet=document.createElement('section');
      sheet.className='project-a4-sheet'+(root.dataset.semanticBody==='true'&&panel!=='agents'?' body-chapter':'');
      sheet.dataset.projectA4Sheet=panel;
      sheet.innerHTML=`${reportPanels.has(panel)?`<header class="project-a4-sheet-head"><span><img src="${assetUrl('/src/assets/saqr-detailed-relief-ring-free.png')}" alt="">Saqr</span><span>${esc(sectionName)}</span></header>`:''}<div class="project-a4-sheet-body"></div><footer class="project-a4-sheet-folio"><span>${sectionName}</span><span>Page <strong data-project-a4-page></strong> / <span data-project-a4-total></span></span></footer>`;
      sheet.dataset.section=currentSection;
      pages.push(sheet);documentNode.append(sheet);current=sheet.querySelector('.project-a4-sheet-body');
      return current;
    };
    const fits=()=>editorialPageFits(current);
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
        if(table.caption){const caption=table.caption.cloneNode(true);if(!firstFragment)caption.dataset.a4Repeated='true';clone.append(caption);}
        if(table.tHead){const head=table.tHead.cloneNode(true);if(!firstFragment)head.dataset.a4Repeated='true';clone.append(head);}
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
      const items=[...container.children].flatMap(item=>item.matches('.academic-journey-map')?[...item.children]:[item]);let clone,firstFragment=true;
      const open=host=>{clone=container.cloneNode(false);if(!firstFragment)clone.removeAttribute('data-proposal-block');clone.classList.add('project-a4-container-fragment');host.append(clone);firstFragment=false;return clone;};
      open(hostFactory());
      for(const item of items){
        clone.append(item);
        if(fits())continue;
        item.remove();
        if(panel==='agents'&&item.matches('.agent-guide-stages')){
          splitList(item,()=>clone,label,()=>open(nextFactory()));
          continue;
        }
        if(!clone.children.length)clone.remove();
        open(nextFactory()).append(item);
        if(!fits())item.classList.add('project-a4-oversize');
      }
    };
    const splitAgentStatus=paragraph=>{
      const label=paragraph.firstElementChild;
      const copy=paragraph.textContent.slice(label.textContent.length);
      const sentences=new Intl.Segmenter('en',{granularity:'sentence'});
      paragraph.replaceChildren(label);
      let part=paragraph;
      for(const {segment} of sentences.segment(copy)){
        const text=document.createTextNode(segment);
        part.append(text);
        if(!fits()){
          text.remove();
          freshContinuation(documentNode.querySelector('#agent-guide-status').textContent);
          part=paragraph.cloneNode(false);
          part.append(text);
          current.append(part);
        }
      }
    };
    const startFragment=node=>{
      if(panel==='agents'&&node.matches('.agent-guide-map')){
        const clone=node.cloneNode(false);
        if(node.firstElementChild)clone.append(node.firstElementChild.cloneNode(true));
        return clone;
      }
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
      if(node.matches('.table-wrap')&&node.children.length===1&&node.firstElementChild.matches('table')){place(node.firstElementChild);return;}
      current ||= newPage();
      const previous=current.lastElementChild;
      current.append(node);
      if(fits())return;
      // Keep a short course-map note with the paragraph it belongs to.
      const keepCourseNote=panel==='implementation'&&node.hasAttribute('data-course-links')&&previous?.matches('p')&&
        node.getBoundingClientRect().bottom-previous.getBoundingClientRect().top<current.getBoundingClientRect().height*.5;
      node.remove();
      if(keepCourseNote){previous.remove();newPage();current.append(previous,node);return;}

      // If two columns do not fit, retain both views in the normal reading flow.
      if(panel==='agents'&&node.matches('.project-agent-overview')){
        for(const column of [...node.children])for(const item of [...column.children])place(item);
        return;
      }

      if(panel!=='implementation'&&panel!=='agents'&&!reportPanels.has(panel)){
        const onlyHeading=current.children.length===1&&current.firstElementChild?.matches('h2');
        if(!onlyHeading&&current.children.length)newPage();
        if(node.matches('.proposal-flow-section')&&splitFlowSection(node))return;
        if(node.matches('table')&&node.tBodies.length){splitTable(node,()=>current,currentSection);return;}
        if(node.matches('ol,ul')&&node.children.length){splitList(node,()=>current,currentSection);return;}
        if(node.matches('figure')&&node.children.length){splitContainer(node,()=>current,currentSection);return;}
        if(node.matches('.academic-journey,[data-record-section]')&&node.children.length){splitContainer(node,()=>current,currentSection);return;}
        current.append(node);if(!fits())node.classList.add('project-a4-oversize');return;
      }
      const trailingHeading=current.lastElementChild?.matches('h2,h3,h4,.section-title,[data-keep-with-next]')?current.lastElementChild:null;
      const moveToFreshPage=()=>{
        if(!current.children.length)return;
        if(trailingHeading){trailingHeading.remove();newPage();current.append(trailingHeading);}
        else newPage();
      };
      if(node.matches('.proposal-flow-section')){if(!flowStartFits(node))moveToFreshPage();splitFlowSection(node);return;}
      if(node.matches('table')&&node.tBodies.length){if(!startFits(current,node))moveToFreshPage();splitTable(node,()=>current,currentSection);return;}
      if(node.matches('ol,ul')&&node.children.length){if(!startFits(current,node))moveToFreshPage();splitList(node,()=>current,currentSection);return;}
      if(panel==='agents'&&node.matches('.agent-guide-map')){
        if(!startFits(current,node))moveToFreshPage();splitContainer(node,()=>current,currentSection);return;
      }
      if(panel==='agents'&&node.matches('dl')){
        moveToFreshPage();splitContainer(node,()=>current,currentSection);return;
      }
      if(reportPanels.has(panel)&&node.matches('figure')){
        moveToFreshPage();current.append(node);
        if(!fits())node.classList.add('project-a4-oversize');
        return;
      }
      if(node.matches('figure')&&node.children.length){if(!startFits(current,node))moveToFreshPage();splitContainer(node,()=>current,currentSection);return;}
      moveToFreshPage();
      current.append(node);
      if(fits())return;
      if(panel==='agents'&&node.hasAttribute('data-agent-status-copy'))splitAgentStatus(node);
      else node.classList.add('project-a4-oversize');
    };
    documentNode.replaceChildren();
    if(panel==='implementation'){
      currentSection='Project Proposal';newPage();
      pages[0].classList.remove('body-chapter');pages[0].classList.add('project-a4-cover');
      current.innerHTML=projectProposalCover(project());
      const coverRecord=current.querySelector('.proposal-cover-record');
      pages[0].querySelector('.project-a4-sheet-folio').firstElementChild.replaceWith(coverRecord);
      currentSection='Contents';contentsBody=newPage();
      pages.at(-1).classList.add('project-a4-contents');
      contentsBody.dataset.presentationOnly='true';current=null;
    }
    for(const [sourceIndex,node] of source.entries()){
      // Fixed two-page specialist reading: role/workflow first, evidence and limits second.
      if(panel==='agents'&&node.dataset.agentReadingPage){
        if(node.dataset.agentReadingPage==='2'&&current?.children.length)newPage();
        current ||=newPage();
        pages.at(-1).dataset.agentReadingPage=node.dataset.agentReadingPage;
      }
      if(panel==='implementation'&&node.matches('.proposal-back-top')){
        current ||=newPage();
        const footer=pages.at(-1).querySelector('.project-a4-sheet-folio');
        node.classList.add('project-a4-back-top');
        footer.firstElementChild.replaceWith(node);
        continue;
      }
      if(node.matches('h2[id],.section-title')||(panel==='appendix'&&node.matches('h3[id]'))){
        currentSection=node.textContent.trim();
        if(panel!=='implementation'){
          if(current?.children.length)newPage();else current ||=newPage();
          current.append(node);continue;
        }
        // A short continuation may share the next section, provided its heading
        // and opening block fit together. Substantial chapters still start fresh.
        let shareContinuation=false;
        const next=source[sourceIndex+1];
        if(current?.children.length&&!current.querySelector('h2')&&next){
          const bodyRect=current.getBoundingClientRect(),last=current.lastElementChild.getBoundingClientRect();
          if((last.bottom-bodyRect.top)/bodyRect.height<.45){
            const probe=node.cloneNode(true);current.append(probe);
            shareContinuation=startFits(current,next);probe.remove();
          }
        }
        if(current?.children.length&&!shareContinuation)newPage();else current ||=newPage();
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
        if(editorialPageFits(nextBody)){
          sheet.remove();pages.splice(index,1);index--;
        }else body.append(child);
      }
    }
    if(contentsBody){
      const entries=[...documentNode.querySelectorAll('h2[id^="proposal-section-"]')].filter(heading=>heading.id!=='proposal-section-0');
      contentsBody.innerHTML='<h2>Contents</h2><p class="publication-contents-note">Historical Master v3.1</p><nav aria-label="Proposal contents">'+entries.map(heading=>{
        const number=heading.id.slice('proposal-section-'.length),page=pages.indexOf(heading.closest('.project-a4-sheet'))+1;
        const sectionNumber=heading.querySelector('.proposal-section-number')?.textContent.trim()||'';
        const sectionTitle=heading.querySelector('.proposal-section-title')?.textContent.trim()||heading.textContent.trim();
        return `<a href="#${heading.id}" data-proposal-jump="${number}" aria-label="${esc(heading.textContent.trim())}, reading page ${page}"><span class="publication-contents-label"><span class="publication-contents-number">${esc(sectionNumber)}</span> <span>${esc(sectionTitle)}</span></span><span class="publication-contents-page" aria-hidden="true">${String(page).padStart(2,'0')}</span></a>`;
      }).join('')+'</nav><p class="publication-contents-note">Page references follow this A4 edition.</p>';
    }
    pages.forEach((sheet,index)=>editorialA4Folio(sheet,index+1,pages.length));
    documentNode.dataset.a4PageCount=String(pages.length);
    documentNode.dataset.a4PagesReady='true';
    documentNode.dataset.proposalFontsReady=String(proposalFontsLoaded);
    documentNode.dataset.a4LayoutWidth=String(documentNode.clientWidth);
    documentNode.dataset.a4Overflow=String(pages.some(sheet=>!editorialPageFits(sheet.querySelector('.project-a4-sheet-body'))));
  }
  let proposalFontsReady;
  let proposalFontsLoaded=false;
  function loadProposalFonts() {
    return proposalFontsReady ||= Promise.all([
      document.fonts.load('400 13px ProposalSans'),
      document.fonts.load('600 12px ProposalSans'),
      document.fonts.load('500 26px ProposalTitle'),
      document.fonts.load('600 13px ProposalTitle'),
      document.fonts.load('400 italic 13px ProposalItalic'),
      document.fonts.load('400 14.667px PublicationInter'),
      document.fonts.load('600 23px PublicationCinzel')
    ]).then(()=>document.fonts.ready).then(()=>{proposalFontsLoaded=true;});
  }
  function syncEditorialPagination(root,panel) {
    if(!a4Documents[panel])return;
    // Approved page cuts are fixed; viewport changes must not rewrite the publication.
    if(panel==='implementation'&&root.querySelector('[data-fixed-publication]'))return;
    if((panel==='implementation'||reportPanels.has(panel))&&!proposalFontsLoaded){
      if(!root._proposalFontWait){root._proposalFontWait=true;loadProposalFonts().then(()=>{
        if(!root.isConnected)return;
        const documentNode=root.querySelector(a4Documents[panel][0]);
        if(documentNode)restoreEditorialDocument(documentNode);
        syncEditorialPagination(root,panel);
        root._proposalReader?.refresh();
      });}
      return;
    }
    const documentNode=root.querySelector(a4Documents[panel][0]);
    if(!documentNode||!documentNode.clientWidth)return;
    const width=String(documentNode.clientWidth);
    if(documentNode.dataset.a4LayoutWidth&&documentNode.dataset.a4LayoutWidth!==width)restoreEditorialDocument(documentNode);
    paginateEditorialDocument(root,panel);
    const overflow=[...(documentNode?.querySelectorAll('.project-a4-sheet-body')||[])].some(body=>!editorialPageFits(body));
    if(overflow&&documentNode.dataset.a4Overflow!=='true'){
      restoreEditorialDocument(documentNode);
      requestAnimationFrame(()=>{
        if(!root.isConnected)return;
        paginateEditorialDocument(root,panel);
        root._proposalReader?.refresh();
      });
    }
  }
  function productionDocument() {
    const data=window.MAAI_PRODUCTION_PROPOSAL;
    if(!data)return '<p>The AI in Production proposal could not be loaded. Reload the page to try again.</p>';
    if(data.format==='full-revised-draft'){
      // Keep the frozen source exact; its native reading projection exposes every note.
      const visibleNotes=html=>html.replace(/<(\/?)(details|summary)(?=[\s>])/g,(_,closing,tag)=>closing?`</${tag==='details'?'section':'h3'}`:tag==='details'?'<section data-record-section':'<h3 class="record-section-heading"');
      const sections=data.sections.map(section=>`<section class="proposal-section" data-production-section="${section.number}" aria-labelledby="production-proposal-section-${section.number}"><div class="section-title"><span class="number">${String(section.number).padStart(2,'0')}</span><h2 id="production-proposal-section-${section.number}" tabindex="-1">${esc(section.title)}</h2></div>${visibleNotes(section.html)}</section>`).join('');
      return `<article class="production-revised-draft" data-production-proposal-document data-production-revised-draft data-source-hash="${esc(data.sourceHash)}"><header class="opening"><p class="kicker">AI in Production · historical companion · frozen 24 October 2026</p><h1>${esc(data.assessmentTitle)}</h1><p>${esc(data.title)}</p><p class="small">${esc(data.status)} ${esc(data.exportStatus)}</p></header>${sections}<section class="references" aria-labelledby="production-proposal-section-12"><h2 id="production-proposal-section-12" tabindex="-1">References and requirement provenance</h2>${data.referencesHtml}</section></article>`;
    }
    return '<p>The AI in Production proposal format is unavailable. Use the active Project Proposal.</p>';
  }
  function paginateProduction(root) {
    const documentNode=root.querySelector('[data-production-proposal-document]');
    if(documentNode&&root.dataset.documentContext==='production-proposal'){syncEditorialPagination(root,'production-proposal');documentNode.dataset.productionPagesReady='true';}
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
    if(panel==='production-proposal')return `<aside class="proposal-contents production-contents"><p class="proposal-index-heading">Explore the historical companion</p><nav aria-label="AI in Production proposal sections">${[...window.MAAI_PRODUCTION_PROPOSAL.sections.map(section=>section.title),'References and requirement provenance'].map((title,n)=>`<a href="#production-proposal-section-${n+1}" data-production-proposal-jump="${n+1}"><span>${n<11?String(n+1).padStart(2,'0'):'R'}</span><span>${esc(title)}</span></a>`).join('')}</nav></aside>`;
    if(panel==='proposal')return window.MAAI_PROJECT_PRESENTATION.proposalContents(i);
    if(panel==='blueprint')return `<aside class="proposal-contents blueprint-contents"><p class="proposal-index-heading">Explore the blueprint</p><nav aria-label="AI and IT blueprint pages">${['Product operating model','Runtime architecture and action flow','Information model and interface contracts','Trust, security and production control','Evidence plan and staged delivery'].map((title,n)=>`<a href="#blueprint-section-${n+1}" data-blueprint-jump="${n+1}"><span>${String(n+1).padStart(2,'0')}</span><span>${title}</span></a>`).join('')}</nav></aside>`;
    if(panel==='assignment-2')return assignmentNavigation();
    if(panel==='nlp-proposal')return `<aside class="proposal-contents nlp-proposal-contents"><p class="proposal-index-heading">Explore the Applied NLP proposal</p><nav aria-label="Applied NLP proposal sections">${nlpProposalHeadings.map((title,n)=>`<a href="#nlp-proposal-section-${n+1}" data-nlp-proposal-jump="${n+1}"><span>${String(n+1).padStart(2,'0')}</span><span>${esc(title)}</span></a>`).join('')}</nav></aside>`;
    if(panel==='presentation')return `<aside class="proposal-contents"><p class="proposal-index-heading">In this presentation</p><nav aria-label="Presentation slides">${['The project','The complete workflow','The operating system','The research contribution','Evidence and evaluation','Delivery and feasibility','Specialist experience','Bounded market research'].map((title,n)=>`<a href="#presentation-slide-${n+1}" data-slide-jump="${n+1}"><span>${String(n+1).padStart(2,'0')}</span><span>${title}</span></a>`).join('')}</nav></aside>`;
    const headings=academicPlan(i).blocks.filter(b=>b.kind==='heading'&&b.level===2);
    return `<aside class="proposal-contents"><p class="proposal-index-heading">Explore the academic plan</p><nav aria-label="Academic plan sections">${headings.map((b,n)=>`<a href="#academic-section-${n+1}" data-academic-jump="${n+1}"><span>${String(n+1).padStart(2,'0')}</span><span>${esc(b.text.replace(/^\d+\.\s*/,''))}</span></a>`).join('')}</nav></aside>`;
  }
  function implementationDocument() {
    const url=esc(implementationPdf.href);
    return `<article class="fall-proposal-reader"><h2>Saqr Fall 2026 Final Proposal</h2><p>19 pages · Architecture Deliverable Annex A–1 through A–7</p><p>AI in Production studies two fictional R6 Scholar robot arms for commissioning in Abu Dhabi.</p><nav aria-label="Proposal PDF links"><a class="sourcing-button is-primary" href="${url}" target="_blank" rel="noopener">Open proposal PDF ↗</a><a href="${url}#page=2" target="_blank" rel="noopener">Contents</a><a href="${url}#page=13" target="_blank" rel="noopener">Architecture annex</a></nav></article>`;
  }
  function implementationNavigation(i) {
    const navigation=contents(i,'implementation').replace('class="proposal-contents"','class="proposal-contents" data-master-navigation').replace(/(<nav[^>]*>)/,'$1<a href="#proposal-section-0" data-proposal-jump="0"><span>—</span><span>Cover</span></a>');
    return `<div class="implementation-body-index">${navigation}</div>`;
  }
  function productionNavigationMarkup(i) {
    return `<div class="project-body-index production-body-index">${contents(i,'production-proposal')}</div>`;
  }
  function placeSharedNavigation(root,panel) {
    const navigation=root.querySelector('[data-shared-navigation]');
    if(!navigation)return;
    const dedicated=isAixora(panel)||['implementation','production-proposal','agents','course-map','assignment-3','software-review','refactor-journey','professor-handoff','anlp-final-report','anlp-presentation'].includes(panel);
    navigation.hidden=dedicated;
    if(!dedicated)root.querySelector('.sourcing-panels').prepend(navigation);
    else root.querySelector('.sourcing-header').after(navigation);
  }
  function updateNavigation(root,i,panel) {
    if(root.hasAttribute('data-project-tile-rail'))return;
    const implementation=panel==='implementation',production=panel==='production-proposal';
    // Keep the selected document’s navigation in its reader rail.
    const sharedNavigation=root.querySelector('[data-shared-navigation]');
    sharedNavigation.innerHTML=implementation||production||isAixora(panel)||['agents','course-map','assignment-3','software-review','refactor-journey','professor-handoff','anlp-final-report','anlp-presentation'].includes(panel)?'':contents(i,panel);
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
    }
    if(panel==='assignment-2')root.dispatchEvent(new CustomEvent('assignment-navigation-updated'));
  }
  // Muted Adobe red and PowerPoint copper are applied in CSS; original paths retained.
  // Sources: https://commons.wikimedia.org/wiki/File:Adobe_Acrobat_DC_logo_2020.svg
  // https://commons.wikimedia.org/wiki/File:Microsoft_Office_PowerPoint_(2019%E2%80%932025).svg
  const downloadArtwork={"pdf":"<svg class=\"project-download-artwork\" viewBox=\"0 0 256 256\" width=\"26\" height=\"26\" aria-hidden=\"true\" focusable=\"false\"><path fill=\"currentColor\" d=\"M45.257 0h165.485C235.886 0 256 20.114 256 45.257v165.486C256 235.886 235.886 256 210.742 256H45.257C20.114 256 0 235.886 0 210.743V45.257C0 20.114 20.114 0 45.257 0z\" /><path fill=\"#fbf9f4\" d=\"M204.144 147.657c-11.887-12.343-44.344-7.314-52.115-6.4-11.428-10.972-19.199-24.229-21.942-28.8 4.114-12.343 6.856-24.686 7.314-37.942 0-11.429-4.571-23.771-17.372-23.771-4.571 0-8.686 2.742-10.972 6.399-5.485 9.601-3.2 28.801 5.486 48.458-5.028 14.171-9.6 27.885-22.4 52.114-13.257 5.484-41.143 18.285-43.429 32-.914 4.113.457 8.229 3.657 11.428 3.2 2.743 7.314 4.114 11.429 4.114 16.914 0 33.371-23.313 44.8-42.972 9.6-3.199 24.686-7.771 39.772-10.514 17.828 15.543 33.371 17.828 41.6 17.828 10.971 0 15.086-4.571 16.457-8.686 2.285-4.57.914-9.599-2.285-13.256zm-11.43 7.772c-.457 3.2-4.57 6.399-11.885 4.571-8.686-2.285-16.457-6.4-23.314-11.886 5.943-.915 19.199-2.286 28.8-.457 3.657.914 7.314 3.2 6.399 7.772zm-76.342-94.172c.914-1.371 2.286-2.285 3.657-2.285 4.114 0 5.028 5.028 5.028 9.143-.457 9.601-2.286 19.2-5.485 28.343-6.858-18.286-5.486-31.087-3.2-35.201zm-.914 88.686c3.657-7.314 8.686-20.115 10.514-25.601 4.114 6.856 10.971 15.086 14.629 18.743 0 .458-14.172 3.2-25.143 6.858zm-26.972 18.286C77.972 185.6 67 196.571 61.057 196.571c-.914 0-1.829-.457-2.743-.914-1.372-.915-1.829-2.286-1.372-4.114 1.372-6.4 13.258-15.086 31.544-23.314z\" /></svg>","ppt":"<svg class=\"project-download-artwork\" viewBox=\"0 0 1919.95 1786\" width=\"26\" height=\"26\" aria-hidden=\"true\" focusable=\"false\"><path fill=\"currentColor\" d=\"M1160.9,982.3L1026.95,0h-10.002C529.872,1.422,135.372,395.922,133.95,882.998V893L1160.9,982.3z\" opacity=\".45\" /> <path fill=\"currentColor\" d=\"M1036.952,0h-10.002v893l446.5,178.6l446.5-178.6v-10.002C1918.528,395.922,1524.028,1.422,1036.952,0z\" opacity=\".7\" /> <path fill=\"currentColor\" d=\"M1919.95,893v9.823c-1.398,487.185-395.992,881.779-883.177,883.177h-19.646 c-487.185-1.398-881.779-395.992-883.177-883.177V893H1919.95z\" /> <path fill=\"currentColor\" d=\"M81.843,401.85h818.613c45.201,0,81.843,36.643,81.843,81.843v818.613 c0,45.201-36.643,81.844-81.843,81.844H81.843C36.643,1384.15,0,1347.507,0,1302.307V483.693C0,438.493,36.643,401.85,81.843,401.85 z\" /> <path fill=\"#fbf9f4\" d=\"M500.08,620.144c53.289-3.596,106.119,11.883,149.042,43.668c35.8,31.961,54.929,78.599,51.883,126.493 c0.585,33.294-8.287,66.071-25.584,94.524c-17.512,27.964-42.742,50.263-72.646,64.207c-34.187,15.9-71.564,23.751-109.259,22.95 H389.973v192.441H283.929V620.144H500.08z M389.884,888.848h91.265c28.933,2.125,57.641-6.438,80.683-24.066 c19.058-18.282,29.047-44.063,27.281-70.413c0-59.98-34.857-89.97-104.57-89.97h-94.658V888.848z\" /> </svg>"};
  function assignmentNavigation() {
    return `<aside class="proposal-contents assignment-contents" aria-label="Assignment 2 contents"><p class="proposal-index-heading">Explore AIP Assignment #2</p><nav data-assignment-contents></nav><div class="assignment-links"><span data-assignment-pages role="status">Loading pages…</span><a href="/src/ai-project/assets/fall-2026-v0.12-cover-r3-reader/proposal.html" target="_blank" rel="noopener"><span aria-hidden="true">↗</span><span>Open full document</span></a><a href="/api/documentation/docs/reference/fall-2026-successor-v0.10/saqr-fall-2026-v0.10.pdf" target="_blank" rel="noopener">Previous approved v0.10 PDF</a><a href="/src/ai-project/assets/publication-v3.1-r3/saqr-submission-v3.1-r3.zip" download="saqr-submission-v3.1-r3.zip"><span aria-hidden="true">↓</span><span>Archived v3.1 evidence bundle</span></a></div></aside>`;
  }
  function assignmentDocument() {
    return `<div class="assignment-document" data-assignment-document aria-label="Assignment 2 project proposal and architecture annex"><p role="status">Open Assignment 2 to load the document.</p></div>`;
  }
  function render({standalone = false, section = 'implementation', tileRail = false} = {}) {
    const i = project(); if (!i) return '<section class="tool-view"><h1>Project unavailable</h1><p>The sourcing record could not be loaded. Reload the page to try again.</p></section>';
    const f = i.appliedFraming;
    const active = panelId(sectionId(section));
    const metadata = i.projectHeaderMetadata||Object.fromEntries([...i.completeProposal.sourceMarkdown.matchAll(/^\*\*(Subtitle|Author|Date|Status):\*\*\s*(.+)$/gm)].map(([,key,value])=>[key,value.trim()]));
    const implementationActive=active==='implementation',productionActive=active==='production-proposal',nlpProposalActive=active==='nlp-proposal';
    const capstoneActive=isAixora(active);
    const referenceActive=capstoneActive||['agents','course-map','assignment-3','software-review','refactor-journey','professor-handoff','anlp-final-report','anlp-presentation'].includes(active);
    const titleMarkup=esc(capstoneActive?'AIXORA':f.productName||f.label);
    const visibleTabs=tileRail?railOrder.map((id,index)=>[id,'0'+(index+1),tabs.find(([tab])=>tab===id)[2]]):tabs;
    const activeTab=primaryPanel(active);
    const mainTabs = tileRail ? visibleTabs.filter(([id]) => !assignmentTabs.has(id)) : visibleTabs;
    const focusTab = mainTabs.some(([id]) => id === activeTab) ? activeTab : mainTabs[0][0];
    const projectTabs=`<div class="sourcing-tabs" role="tablist" aria-label="Project sections"${tileRail?' aria-orientation="horizontal"':''}>${mainTabs.map(([id,n,label])=>`<button type="button" role="tab" id="sourcing-tab-${id}" aria-controls="sourcing-panel-${id==='appendix'&&activeTab==='appendix'?active:id}" aria-selected="${activeTab===id}" tabindex="${focusTab===id?'0':'-1'}" data-sourcing-tab="${id}"><span>${n}</span> <strong>${label}</strong></button>`).join('')}</div>`;
    const assignments = tileRail ? visibleTabs.filter(([id]) => assignmentTabs.has(id)) : [];
    const currentAssignment = assignments.find(([id]) => id === activeTab);
    const assignmentDropdown = tileRail ? `<details class="project-assignments"${currentAssignment ? ' data-assignment-active' : ''}>
      <summary><span data-assignment-label>${currentAssignment ? esc(currentAssignment[2]) : 'Assignments'}</span></summary>
      <div class="project-assignment-options">
        ${assignments.map(([id,,label]) => `<button type="button" id="sourcing-tab-${id}" aria-controls="sourcing-panel-${id}" data-sourcing-tab="${id}" data-assignment-tile${activeTab === id ? ' aria-current="page"' : ''}><strong>${esc(label)}</strong></button>`).join('')}
      </div>
    </details>` : '';
    const supportingLabel=label=>tileRail?`aria-label="${label}"`:'aria-labelledby="sourcing-tab-appendix"';
    const courseIntroduction=`<div data-course-introduction${active==='course-map'?'':' hidden'}><h2 class="project-course-title">How I apply your course to my project</h2><p class="small-note">Dated course record: 98 topics and saved choices are preserved. Component coverage was audited 24 October 2026; the earlier percentage baseline remains in History. This record does not establish current software, deployment or independent study results. Use SAQR’s Agents and Software Review for current source and limits.</p><nav class="project-course-switcher" aria-label="Choose a course"><a href="#view=projects&amp;project=course-map&amp;course=nlp" data-course-choice="nlp"><strong>Applied NLP</strong><span>${esc(facultyNames.nlp)}</span></a><a href="#view=projects&amp;project=course-map&amp;course=production" data-course-choice="production"><strong>AI in Production</strong><span>${esc(facultyNames.production)}</span></a></nav></div>`;
    const headerDownload=tileRail||['assignment-3','software-review','refactor-journey','professor-handoff','anlp-final-report','anlp-presentation'].includes(active)?'':download(i,active==='assignment-2'?'assignment-2':implementationActive?'full':productionActive?'production':nlpProposalActive?'nlp':active==='appendix'?'appendix':active==='academic'?'academic':'full',nlpProposalActive?'OCTOBER PDF':'DOWNLOAD PDF').replace('</button>',downloadArtwork.pdf+'</button><button type="button" class="sourcing-button" title="Download the archived presentation (PPT)" aria-label="Download archived presentation (PPT)" data-project-ppt="/src/ai-project/autonomous-sourcing-presentation.pptx" data-pdf-filename="autonomous-sourcing-presentation.pptx">'+downloadArtwork.ppt+'<span data-pdf-label>'+'EARLIER PPT'+'</span><span data-pdf-icon aria-hidden="true">↓</span></button>');
    return `<section class="tool-view sourcing-workspace" data-sourcing-workspace data-reading-layout="single-column" data-header-design="proposal-locked" data-project-square-shell="a4" data-active-panel="${active}" data-document-context="${implementationActive?'full':productionActive?'production-proposal':nlpProposalActive?'nlp-proposal':'full'}" data-production-export="${new URLSearchParams(location.search).has('productionPdf')}" data-production-pdf="${productionActive||new URLSearchParams(location.search).has('productionPdf')}" data-project-id="${i.slug}" aria-labelledby="${tileRail?'workspace-title':'projects-title'}"${tileRail?' data-project-tile-rail':''}>
      ${tileRail?'':`<header class="sourcing-header"${capstoneActive?' hidden':''}><div class="sourcing-hero"><div class="sourcing-title-block"><h1 id="projects-title" tabindex="-1">${titleMarkup}</h1><div class="sourcing-header-abstract" aria-hidden="true"><img src="${assetUrl('/src/ai-project/assets/proposal-artwork/sourcing-header-ai-convergence-2026-09-29.png')}" alt="" decoding="async"></div><div class="sourcing-header-details"><p class="sourcing-subtitle" data-proposal-subtitle${['agents','course-map','assignment-2','assignment-3','software-review','refactor-journey','professor-handoff','inference-autopilot','anlp-final-report','anlp-presentation'].includes(active)?' hidden':''}>AI that researches markets, engages suppliers autonomously within the buyer’s mandate, and compares commercial offers. It builds reusable supplier and pricing knowledge to help reduce costs, shorten purchasing cycles and strengthen commercial decisions.</p><div data-project-agent-navigation${active==='agents'?'':' hidden'}></div>${courseIntroduction}<div class="sourcing-header-meta"><p class="sourcing-header-status" data-proposal-status data-default-status="${esc(metadata.Status)}"><strong>Status:</strong> ${esc(documentStatus(active,metadata.Status))}</p><div class="sourcing-header-byline"><div class="sourcing-header-author"><p data-proposal-author><strong>Student<span class="sourcing-meta-colon">:</span></strong> ${esc(metadata.Author)}</p><p data-proposal-semester><strong>Semester<span class="sourcing-meta-colon">:</span></strong> Fall 2026</p><p data-proposal-final-semester><strong>Final project:</strong> Next semester</p></div>${P.workstreams.filter(w=>['nlp','production'].includes(w.id)).map(w=>`<div class="sourcing-header-course" data-header-course="${w.id}"><a href="${esc(w.requirementsSource)}" aria-label="${esc(w.code+' '+w.course+' syllabus')}" data-header-course-code>${w.id==='nlp'?'Applied NLP':'AI in Production'}<span class="sourcing-meta-colon">:</span></a><p class="sourcing-header-course-name">${esc(w.course)}</p><p class="sourcing-header-instructor" data-header-instructor>${esc(facultyNames[w.id])}</p></div>`).join('')}</div></div><div class="sourcing-header-actions" aria-label="Project controls">${projectTabs}${headerDownload}</div></div>
      </div></div>
      </header><div class="sourcing-navigation" data-shared-navigation${implementationActive||productionActive||referenceActive?' hidden':''}>${implementationActive||productionActive||referenceActive?'':contents(i,active)}</div>
      `}
      ${tileRail?`<aside class="project-tile-rail"${capstoneActive?' hidden':''}><div class="project-section-navigation">${projectTabs}${assignmentDropdown}</div></aside>`:''}
      <div class="sourcing-panels">${!tileRail&&productionActive?`<div class="production-navigation" data-production-navigation>${productionNavigationMarkup(i)}</div>`:''}<section class="sourcing-panel appendix-panel" role="tabpanel" id="sourcing-panel-appendix" ${supportingLabel('Supporting Appendix')} tabindex="0" data-sourcing-panel="appendix" ${active==='appendix'?'':'hidden'}>${supportingNavigation('appendix')}${window.MAAI_SOURCING_APPENDIX.render()}</section>${!tileRail&&implementationActive?`\n      <div class="implementation-navigation" data-implementation-navigation>${implementationNavigation(i)}</div>`:''}
      <section class="sourcing-panel" role="tabpanel" id="sourcing-panel-academic" ${supportingLabel('Academic plan')} tabindex="0" data-sourcing-panel="academic" ${active==='academic'?'':'hidden'}>
        ${supportingNavigation('academic')}${academicDocument(i,standalone)}
      </section>
      <section class="sourcing-panel sourcing-presentation-panel" role="tabpanel" id="sourcing-panel-presentation" aria-label="Sourcing presentation" tabindex="0" data-sourcing-panel="presentation" ${active==='presentation'?'':'hidden'}><div data-sourcing-deck></div></section>
      <section class="sourcing-panel" role="tabpanel" id="sourcing-panel-implementation" aria-labelledby="sourcing-tab-implementation" tabindex="0" data-sourcing-panel="implementation" ${active==='implementation'?'':'hidden'}>
        <div class="project-implementation-note">
          <button type="button" class="text-button" aria-expanded="false" aria-controls="implementation-practice" data-implementation-practice>Current implementation <span aria-hidden="true">⌄</span></button>
          <div id="implementation-practice" hidden><p>Research finds suppliers and saves their evidence. Qualification checks the shortlist against this order. You can also check a known supplier directly.</p>
          <a class="sourcing-button" href="/src/ai-project/assets/supplier-intelligence/Saqr_Fall_2026.pptx" download="Saqr_Fall_2026.pptx">Project PowerPoint</a></div>
        </div>${window.MAAI_PROJECT_PRESENTATION.completeProposal(i,{inlineDocument:true})}${i.completeProposal.format==='approved-master-v2'?'':`<section data-record-section class="sourcing-study sourcing-references"><h3 class="record-section-heading">Supporting research references </h3><p>These sources inform the supporting study. They do not establish novelty or measured advantage.</p><ul>${i.sources.map(s=>`<li><a href="${esc(s.href)}">${esc(s.label)}</a></li>`).join('')}</ul></section>`}</section>
      <section class="sourcing-panel production-proposal-panel" role="tabpanel" id="sourcing-panel-production-proposal" ${supportingLabel('Historical AI in Production course companion')} tabindex="0" data-sourcing-panel="production-proposal" ${active==='production-proposal'?'':'hidden'}>${supportingNavigation('production-proposal')}${productionDocument()}</section>
      <section class="sourcing-panel nlp-proposal-panel" role="${tileRail ? 'region' : 'tabpanel'}" id="sourcing-panel-nlp-proposal" aria-labelledby="sourcing-tab-nlp-proposal" tabindex="0" data-sourcing-panel="nlp-proposal" ${active==='nlp-proposal'?'':'hidden'}>${nlpProposalDocument(i)}</section>
      <section class="sourcing-panel project-document-panel" role="${tileRail?'region':'tabpanel'}" id="sourcing-panel-anlp-final-report" aria-labelledby="sourcing-tab-anlp-final-report" tabindex="0" data-sourcing-panel="anlp-final-report" ${active==='anlp-final-report'?'':'hidden'}><div data-project-anlp-final-report></div></section>
      <section class="sourcing-panel project-document-panel" role="tabpanel" id="sourcing-panel-software-review" aria-labelledby="sourcing-tab-software-review" tabindex="0" data-sourcing-panel="software-review" ${active==='software-review'?'':'hidden'}><div data-project-software-review></div></section>
      <section class="sourcing-panel project-document-panel" role="tabpanel" id="sourcing-panel-anlp-presentation" aria-labelledby="sourcing-tab-anlp-presentation" tabindex="0" data-sourcing-panel="anlp-presentation" ${active==='anlp-presentation'?'':'hidden'}><div data-project-anlp-presentation></div></section>
      <section class="sourcing-panel project-reference-view" role="tabpanel" id="sourcing-panel-agents" aria-labelledby="sourcing-tab-agents" tabindex="0" data-sourcing-panel="agents" ${active==='agents'?'':'hidden'}><div data-project-agent-guide></div></section>
      <section class="sourcing-panel assignment-panel" role="${tileRail ? 'region' : 'tabpanel'}" id="sourcing-panel-assignment-2" aria-labelledby="sourcing-tab-assignment-2" tabindex="0" data-sourcing-panel="assignment-2" ${active==='assignment-2'?'':'hidden'}>${assignmentDocument()}</section>
      <section class="sourcing-panel" role="${tileRail ? 'region' : 'tabpanel'}" id="sourcing-panel-assignment-3" aria-labelledby="sourcing-tab-assignment-3" tabindex="0" data-sourcing-panel="assignment-3" ${active==='assignment-3'?'':'hidden'}><article class="fall-proposal-reader"><h2>AIP Assignment #3</h2><p>Historical Assignment 3 engineering pack · 12 November 2026 source tag · photography fixture · Eight deliverables · Release 496d1691. It accompanies that release’s 19-page proposal, not current R6 Scholar study results. Submission and faculty acceptance remain unconfirmed.</p><a class="sourcing-button is-primary" href="${assignment3Index}" target="_blank" rel="noopener">Open historical engineering pack ↗</a></article></section>
      <section class="sourcing-panel" role="tabpanel" id="sourcing-panel-inference-autopilot" aria-labelledby="capstone-proposal-tab" tabindex="0" data-sourcing-panel="inference-autopilot" ${active==='inference-autopilot'?'':'hidden'}><div data-capstone-document></div><footer class="capstone-download"><a href="${aixoraPdf.href}" download="${aixoraPdf.filename}" title="${aixoraPdf.title}">Download PDF</a></footer></section>
      <section class="sourcing-panel" role="tabpanel" id="sourcing-panel-capstone-final-slides" aria-labelledby="capstone-final-slides-tab" tabindex="0" data-sourcing-panel="capstone-final-slides" ${active==='capstone-final-slides'?'':'hidden'}><div data-capstone-final-slides></div></section>
      <section class="sourcing-panel project-reference-view" role="tabpanel" id="sourcing-panel-course-map" aria-labelledby="sourcing-tab-course-map" tabindex="0" data-sourcing-panel="course-map" ${active==='course-map'?'':'hidden'}>${tileRail?courseIntroduction:''}<div data-project-course-map${tileRail?' data-course-paper':''}></div></section>
      </div>
      <section class="project-record" aria-labelledby="project-record-title"><h2 id="project-record-title">Source and previous editions</h2><p class="small-note">Project Proposal v0.12 is the current manuscript; Cover r1 restores its sourcing mission and full faculty names. The approved Architecture r1 diagram is unchanged. The original locked proposal, v0.10 reader/PDF, earlier Masters and study methods remain preserved. <a href="/api/documentation/docs/governance/fall-2026-successor-v0.12/SOURCE_LOCK.json">Current manuscript source record</a> · <a href="/src/ai-project/assets/fall-2026-v0.12-cover-r3-reader/cover-source.json">Cover r3 design record</a> · <a href="/src/ai-project/assets/fall-2026-v0.10-architecture-r1-reader/proposal.html">Previous approved reader</a> · <a href="/api/documentation/docs/history/README.md">History</a>. Submission and faculty acceptance remain unconfirmed.</p></section>
    </section>`;
  }
  function updateDocumentContext(root,panel) {
    const baseline=panel==='implementation',production=panel==='production-proposal',nlpProposal=panel==='nlp-proposal',i=project();
    root.dataset.activePanel=panel;
    const title=root.querySelector('#projects-title');
    if(title&&i)title.textContent=isAixora(panel)?'AIXORA':i.appliedFraming.productName||i.appliedFraming.label;
    const nav=isAixora(panel)?'capstone-nav':'ai-project-nav';
    for(const id of ['ai-project-nav','capstone-nav']){
      const link=root.ownerDocument?.getElementById(id);
      if(link){if(id===nav)link.setAttribute('aria-current','page');else link.removeAttribute('aria-current');}
    }
    root.dataset.documentContext=baseline?'full':production?'production-proposal':nlpProposal?'nlp-proposal':'full';
    root.dataset.productionPdf=production||new URLSearchParams(location.search).has('productionPdf')?'true':'false';
    const rail=root._projectTabHost || root.querySelector('.project-tile-rail');
    if(rail)rail.hidden=isAixora(panel);
    const introduction=root.querySelector('[data-proposal-subtitle]');
    const courseIntroduction=root.querySelector('[data-course-introduction]');
    const header=root.querySelector('.sourcing-header');
    if(header)header.hidden=isAixora(panel);
    if(introduction)introduction.hidden=isAixora(panel)||['agents','course-map','assignment-2','assignment-3','software-review','refactor-journey','professor-handoff','anlp-final-report','anlp-presentation'].includes(panel);
    const agentNavigation=root.querySelector('[data-project-agent-navigation]');
    if(agentNavigation)agentNavigation.hidden=panel!=='agents';
    if(courseIntroduction)courseIntroduction.hidden=panel!=='course-map';
    const headerStatus=root.querySelector('[data-proposal-status]');
    if(headerStatus)headerStatus.innerHTML=`<strong>Status:</strong> ${esc(documentStatus(panel,headerStatus.dataset.defaultStatus))}`;
    const downloadGroup=root.querySelector('[data-download-group]');
    const downloadTarget=root.querySelector('.sourcing-header-actions');
    if(downloadGroup&&downloadTarget&&downloadGroup.parentElement!==downloadTarget)downloadTarget.append(downloadGroup);
    const button=root.querySelector('[data-project-pdf]');
    if(downloadGroup)downloadGroup.hidden=['assignment-3','software-review','refactor-journey','professor-handoff','anlp-final-report','anlp-presentation'].includes(panel);
    if(!button||!i)return;
    const file=panel==='assignment-2'?assignmentPdf:panel==='appendix'?supportingAppendixPdf:panel==='academic'?academicPdf:baseline?implementationPdf:production?productionPdf:nlpProposal?i.proposalDownloads.find(item=>item.track==='nlp'):implementationPdf;
    const label=file===implementationPdf?'Previous PDF':nlpProposal?'OCTOBER PDF':'DOWNLOAD PDF';
    pendingDownloads.delete(button);
    button.dataset.projectPdf=file.href;button.dataset.pdfFilename=pdfFilename(file);button.dataset.pdfTrack=panel==='assignment-2'?'assignment-2':panel==='appendix'?'appendix':panel==='academic'?'academic':baseline?'full':production?'production':nlpProposal?'nlp':'full';button.dataset.originalLabel=label;
    button.querySelector('[data-pdf-label]').textContent=label;button.querySelector('[data-pdf-icon]').textContent='↓';button.disabled=false;button.title=file.title || (file===assignmentPdf?'Download AIP Assignment #2 PDF · 19 A4 pages':file===implementationPdf?'Download Fall 2026 Final Proposal · 19 A4 pages':'Download PDF');delete button.dataset.downloadState;
    if(['academic','production-proposal'].includes(panel)){button.title=production?'Previous approved export of the archived course draft; open the Fall 2026 Final Proposal for the intended main submission.':'Previous approved export of the supporting Academic plan.';}
    if(nlpProposal)button.title='Download the October Applied NLP proposal edition';
    const ppt=root.querySelector('[data-project-ppt] [data-pdf-label]');
    if(ppt)ppt.textContent='EARLIER PPT';
    const pdfLabel=button.querySelector('[data-pdf-label]');pdfLabel.style.whiteSpace='';pdfLabel.style.minWidth='';pdfLabel.style.maxWidth='';
    const feedback=button.closest('[data-download-group]')?.querySelector('[data-pdf-status]');if(feedback)feedback.textContent='';
  }
  function navigate(root, section, {focus = true, scroll = true} = {}) {
    if (!root) return;
    const edition=root.ownerDocument?.querySelector('.ai-project-edition');
    if(edition)edition.textContent=currentEditionLabel();
    const selected = sectionId(section), panel = panelId(selected);
    root.querySelectorAll('[data-sourcing-panel]').forEach(el=>el.hidden=el.dataset.sourcingPanel!==panel);
    const tiles=[...(root._projectTabHost || root).querySelectorAll('[data-sourcing-tab]')];
    const tab=tiles.find(tile=>tile.dataset.sourcingTab===primaryPanel(panel));
    const assignment = tab?.hasAttribute('data-assignment-tile') ? tab : null;
    const focusedTab = assignment ? tiles[0] : tab || tiles[0];
    for(const tile of tiles){
      if (tile.hasAttribute('data-assignment-tile')) {
        if (tile === assignment) tile.setAttribute('aria-current', 'page');
        else tile.removeAttribute('aria-current');
        continue;
      }
      tile.setAttribute('aria-selected',String(tile===tab));
      tile.tabIndex=tile===focusedTab?0:-1;
      if(tile.dataset.sourcingTab==='appendix')tile.setAttribute('aria-controls','sourcing-panel-'+(tile===tab?panel:'appendix'));
    }
    const assignments = root._projectTabHost?.querySelector('.project-assignments');
    if (assignments) {
      const focusInside = assignments.open && assignments.contains(root.ownerDocument.activeElement);
      assignments.toggleAttribute('data-assignment-active', Boolean(assignment));
      assignments.querySelector('[data-assignment-label]').textContent = assignment ? assignment.querySelector('strong').textContent : 'Assignments';
      assignments.open = false;
      if (focusInside && !focus) assignments.querySelector('summary').focus({preventScroll:true});
    }
    updateNavigation(root,project(),panel);
    updateDocumentContext(root,panel);
    if(panel==='production-proposal')document.fonts.ready.then(()=>{if(root.isConnected)paginateProduction(root,{expanded:root.querySelector('[data-production-proposal-document]')?.dataset.accExpanded==='true'});});
    if(a4Documents[panel])document.fonts.ready.then(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>{
      if(root.isConnected){syncEditorialPagination(root,panel);root._proposalReader?.refresh();}
    })));
    if(panel==='presentation')root._slidesDeck?.show(root._slidesDeck.index());
    root._proposalReader?.activate(panel);
    if(scroll)window.scrollTo({top:0,left:0,behavior:'instant'});
    if(focus)(assignment ? assignments?.querySelector('summary') : tab)?.focus({preventScroll:true});
    if(selected==='blueprint'&&scroll)requestAnimationFrame(()=>{const heading=root.querySelector('#blueprint-section-1');heading?.focus({preventScroll:true});heading?.scrollIntoView({block:'start',behavior:'instant'});root._proposalReader?.refresh();});
  }
  function createReadingNavigation(root) {
    const header=root.querySelector('.sourcing-header');
    const appHeader=document.querySelector('.atlas-header,#workspace-header');
    const appDock=document.querySelector('.atlas-dock');
    let active=panelId(root.dataset.activePanel),pending=0;
    const update=()=>{
      if(!root.isConnected)return;
      const fit=root.currentCSSZoom||1;
      const headerHeight=header?.getBoundingClientRect().height||0;
      const appTop=appHeader?.getBoundingClientRect().bottom||0;
      const dockHeight=appDock?.getBoundingClientRect().height||0;
      const freeze=Boolean(header)&&!isAixora(active);
      root.dataset.freezeHeader=String(freeze);
      root.style.setProperty('--sourcing-frozen-header-h',(freeze?headerHeight/fit:0)+'px');
      // Align the artwork to the same grid track as Explore.
      const index=root.querySelector('.implementation-navigation,.production-navigation,.sourcing-panels > .sourcing-navigation')||root.querySelector(':scope > .sourcing-navigation');
      if(header&&index){
        const frame=root.querySelector('.sourcing-panels'),box=frame.getBoundingClientRect(),style=getComputedStyle(frame);
        const columns=style.gridTemplateColumns.split(' ').map(parseFloat);
        if(columns.length===2&&columns.every(Number.isFinite)){
          root.style.setProperty('--sourcing-index-left',(box.left/fit+parseFloat(style.paddingLeft)+columns[0]+parseFloat(style.columnGap))+'px');
          root.style.setProperty('--sourcing-index-width',columns[1]+'px');
          index.style.setProperty('--sourcing-index-root-top',((header.getBoundingClientRect().bottom-root.getBoundingClientRect().top)/fit+10)+'px');
        }
      }
      // Keep the full stationary rail; reduce contrast only behind the reading index.
      const rail=root.querySelector('.sourcing-header-abstract');
      if(rail&&index){
        const railTop=rail.getBoundingClientRect().top;
        const links=index.querySelector('.proposal-contents')||index;
        const bounds=links.getBoundingClientRect();
        const start=Math.max(0,(bounds.top-railTop)/fit),end=Math.max(start,(bounds.bottom-railTop)/fit);
        for(const [name,value] of [['fade-start',Math.max(0,start-28)],['nav-top',start],['nav-bottom',end],['fade-end',end+48]])rail.style.setProperty('--rail-'+name,value+'px');
      }
      const top=appTop+(freeze?headerHeight:0)+30;
      const headings=active==='assignment-2'?[...(root.querySelector('[data-assignment-document]')?.shadowRoot?.querySelectorAll('.sheets > .sheet[id], .proposal-source-notes[id]')||[])]:[...root.querySelectorAll(`[data-sourcing-panel="${active}"] ${active==='appendix'?'h3[id]':'h2'}`)];
      let current=headings[0];
      for(const heading of headings){if(heading.getBoundingClientRect().top<=top)current=heading;else break;}
      // The short final academic section can reach the page end before the heading reaches the top.
      const last=headings.at(-1),scrolling=document.scrollingElement;
      if(['appendix','academic','implementation','production-proposal','nlp-proposal','assignment-2','assignment-3'].includes(active)&&last&&scrolling&&window.scrollY>=scrolling.scrollHeight-window.innerHeight-2&&last.getBoundingClientRect().top<window.innerHeight-dockHeight)current=last;
      root.querySelectorAll('[data-proposal-jump],[data-academic-jump],[data-implementation-jump],[data-blueprint-jump],[data-production-proposal-jump],[data-nlp-proposal-jump],[data-appendix-jump],[data-assignment-jump]').forEach(link=>{
        if(current&&link.getAttribute('href')==='#'+current.id)link.setAttribute('aria-current','location');else link.removeAttribute('aria-current');
      });
    };
    const queue=()=>{cancelAnimationFrame(pending);pending=requestAnimationFrame(()=>{syncEditorialPagination(root,active);update();});};
    const textChanges=new MutationObserver(queue);
    textChanges.observe(root,{childList:true,characterData:true,subtree:true});
    updateNavigation(root,project(),active);
    syncEditorialPagination(root,active);
    const resize=new ResizeObserver(queue);
    [root,header,appHeader,appDock].filter(Boolean).forEach(el=>resize.observe(el));
    window.addEventListener('scroll',queue,{passive:true});window.addEventListener('resize',queue);
    const destroy=()=>{resize.disconnect();textChanges.disconnect();cancelAnimationFrame(pending);window.removeEventListener('scroll',queue);window.removeEventListener('resize',queue);window.removeEventListener('maai:view-rendered',viewChanged);};
    const viewChanged=()=>{if(!root.isConnected)destroy();};window.addEventListener('maai:view-rendered',viewChanged);
    document.fonts.ready.then(queue);
    return {activate(panel){active=panel;update();},refresh:queue,destroy};
  }
  let disposeReadingNavigation=()=>{};
  function mount(root, {onNavigate,onProductionAnchor,tabHost} = {}) {
    if (!root) return;
    root._onProductionAnchor=onProductionAnchor;
    root._projectTabHost=tabHost;
    const tabEvents=tabHost || root;
    disposeReadingNavigation();
    if(root.dataset.activePanel==='production-proposal'||isAixora(root.dataset.activePanel))updateDocumentContext(root,root.dataset.activePanel);
    root._proposalReader=createReadingNavigation(root);
    root._proposalReader.activate(root.querySelector('[data-sourcing-panel]:not([hidden])')?.dataset.sourcingPanel||'implementation');
    disposeReadingNavigation=()=>root._proposalReader.destroy();
    const select = section => {
      navigate(root,section);onNavigate?.(section);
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
    if(a4Documents[root.dataset.activePanel])document.fonts.ready.then(()=>{if(root.isConnected){syncEditorialPagination(root,root.dataset.activePanel);root._proposalReader.refresh();}});
    tabEvents.addEventListener('keydown',event=>{
      const tab=event.target.closest('[data-sourcing-tab]');
      const list=tab?.closest('[role="tablist"]');
      if(!list)return;
      const vertical=list.getAttribute('aria-orientation')==='vertical';
      const [previous,forward]=vertical?['ArrowUp','ArrowDown']:['ArrowLeft','ArrowRight'];
      if(![previous,forward,'Home','End'].includes(event.key))return;
      event.preventDefault();const ordered=[...list.querySelectorAll('[data-sourcing-tab]')].map(tile=>tile.dataset.sourcingTab);
      const current=ordered.indexOf(tab.dataset.sourcingTab);
      const next=event.key==='Home'?0:event.key==='End'?ordered.length-1:(current+(event.key===forward?1:-1)+ordered.length)%ordered.length;
      select(ordered[next]);
    });
    tabEvents.addEventListener('click', event => {
      const tab=event.target.closest('[data-sourcing-tab]');
      if(tab)select(tab.dataset.sourcingTab);
    });
    root.addEventListener('click', async event => {
      const practice=event.target.closest('[data-implementation-practice]');
      if(practice){
        const current=root.querySelector('#implementation-practice');
        current.hidden=!current.hidden;
        practice.setAttribute('aria-expanded',String(!current.hidden));
        return;
      }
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
          requestAnimationFrame(()=>window.scrollTo({top,left:0,behavior:'instant'}));
        }
        root._proposalReader.refresh();return;
      }
      const slideJump=event.target.closest('[data-slide-jump]');
      if(slideJump){event.preventDefault();event.stopPropagation();root._slidesDeck.go(Number(slideJump.dataset.slideJump)-1);return;}
      const jump=event.target.closest('[data-publication-anchor],[data-proposal-jump],[data-academic-jump],[data-academic-map-jump],[data-implementation-jump],[data-blueprint-jump],[data-production-proposal-jump],[data-nlp-proposal-jump],[data-appendix-jump],[data-proposal-top]');
      if(jump){
        event.preventDefault();event.stopPropagation();
        const panel=jump.hasAttribute('data-appendix-jump')?'appendix':jump.hasAttribute('data-implementation-jump')?'implementation':jump.hasAttribute('data-academic-jump')||jump.hasAttribute('data-academic-map-jump')?'academic':jump.hasAttribute('data-blueprint-jump')?'implementation':jump.hasAttribute('data-production-proposal-jump')?'production-proposal':jump.hasAttribute('data-nlp-proposal-jump')?'nlp-proposal':'implementation';
        if(!jump.hasAttribute('data-proposal-top')&&root.querySelector(`[data-sourcing-panel="${panel}"]`).hidden){
          onNavigate?.(panel);navigate(root,panel,{focus:false,scroll:false});
        }
        if(jump.hasAttribute('data-proposal-top')||jump.dataset.proposalJump==='0'){window.scrollTo({top:0,behavior:'instant'});(jump.dataset.proposalJump==='0'?root.querySelector('#proposal-section-0'):document.getElementById(root.getAttribute('aria-labelledby')))?.focus({preventScroll:true});}
        else {
          const target=jump.dataset.publicationAnchor?document.getElementById(jump.dataset.publicationAnchor):root.querySelector('#'+(jump.hasAttribute('data-blueprint-jump')?'blueprint':jump.hasAttribute('data-proposal-jump')?'proposal':panel)+'-section-'+Number(jump.dataset.productionProposalJump||jump.dataset.implementationJump||jump.dataset.academicJump||jump.dataset.academicMapJump||jump.dataset.blueprintJump||jump.dataset.nlpProposalJump||jump.dataset.appendixJump||jump.dataset.proposalJump));
          if(target){
            if(jump.dataset.publicationAnchor)target.tabIndex=-1;
            target.focus({preventScroll:true});
            const offset=(document.querySelector('.atlas-header,#workspace-header')?.getBoundingClientRect().height||0)+(root.dataset.freezeHeader==='true'?(root.querySelector('.sourcing-header')?.getBoundingClientRect().height||0):0)+24;
            const top=Math.max(0,target.getBoundingClientRect().top+window.scrollY-offset);
            requestAnimationFrame(()=>window.scrollTo({top,left:0,behavior:'instant'}));
          }
        }
        root._proposalReader.refresh();return;
      }
      const citation=event.target.closest('[data-appendix-citation]');
      if(citation){event.preventDefault();const target=root.querySelector(citation.getAttribute('href'));target?.focus({preventScroll:true});target?.scrollIntoView({block:'start',behavior:'instant'});return;}
      const button = event.target.closest('[data-project-pdf],[data-project-ppt]'); if (!button) return;
      if (button.disabled) return;
      const source=button.dataset.projectPdf||button.dataset.projectPpt,filename=button.dataset.pdfFilename;
      const request=Symbol();pendingDownloads.set(button,request);
      const current=()=>pendingDownloads.get(button)===request;
      const format=button.hasAttribute('data-project-ppt')?'PPT':'PDF';
      const group=button.closest('[data-download-group]'),status=group.querySelector('[data-pdf-status]');
      const label=button.querySelector('[data-pdf-label]'),icon=button.querySelector('[data-pdf-icon]');button.dataset.originalLabel ||= label.textContent;label.textContent='Preparing '+format+'…';icon.textContent='…';delete button.dataset.downloadState;button.disabled=true;status.textContent='Preparing your '+format+'…';button.title=status.textContent;
      const abort=new AbortController(),timeout=setTimeout(()=>abort.abort(),20000);
      try {
        const response=await fetch(source,{signal:abort.signal,cache:'no-cache'});
        if (!response.ok) throw new Error('Unavailable');
        const bytes=await response.arrayBuffer();
        const signature=new TextDecoder().decode(bytes.slice(0,5));
        if(format==='PDF'?signature!=='%PDF-':!signature.startsWith('PK'))throw new Error('Invalid '+format);
        const url=URL.createObjectURL(new Blob([bytes],{type:format==='PDF'?'application/pdf':'application/vnd.openxmlformats-officedocument.presentationml.presentation'}));
        const anchor=document.createElement('a');anchor.href=url;anchor.download=filename;document.body.append(anchor);anchor.click();anchor.remove();setTimeout(()=>URL.revokeObjectURL(url),10000);
        if(!current())return;
        status.textContent=format+' download started.';label.textContent=button.dataset.originalLabel;icon.textContent='✓';button.title=status.textContent;
      } catch { if(!current())return;status.textContent='Could not download this '+format+'. Check your connection and try again.';button.dataset.downloadState='error';label.textContent='Download failed · Retry';icon.textContent='↻';button.title=status.textContent; }
      finally {clearTimeout(timeout);if(current()){button.disabled=false;pendingDownloads.delete(button);}}
    });
  }
  window.MAAI_PROJECT_WORKSPACE={render,mount,navigate,sections,sectionId,academicPlan,pdfDownloadNames,currentEditionLabel,assignmentDownload};
})();
