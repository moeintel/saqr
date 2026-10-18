// Generated from the approved Production draft; run npm run sync:projects.
window.MAAI_PRODUCTION_PROPOSAL = {
  "source": "PROJECTS/REVIEWS/SOURCING_PRODUCTION_AND_SIX_TILES_2026-10-01/PROPOSAL.json",
  "sourceHash": "580a6563aa1d5ae1a3c7e3889f90766d102d4b986249ccbf5c4622cd4884c6e7",
  "label": "AI in Production / MAAI7501",
  "title": "Autonomous Supply Market Research and Commercial Sourcing",
  "pdfPages": 10,
  "referencePages": 5,
  "visuals": {
    "usecase": {
      "section": 4,
      "title": "The sourcing cycle",
      "steps": [
        {
          "title": "01 Define",
          "detail": "Request, documents, mandatory conditions, preferences and authority.",
          "output": "Versioned requirements"
        },
        {
          "title": "02 Discover",
          "detail": "Clarify gaps, search beyond familiar suppliers and check suitability.",
          "output": "Evidence-backed candidates"
        },
        {
          "title": "03 Converse",
          "detail": "RFQs, replies, autonomous clarifications and bounded negotiation.",
          "output": "Wait and resume"
        },
        {
          "title": "04 Recheck",
          "detail": "Validate updates; recheck requirements and recompute comparisons.",
          "output": "Current supported terms"
        },
        {
          "title": "05 Return / retain",
          "detail": "Comparable offers or an explicit incomplete result; permitted fresh reuse.",
          "output": "Buyer retains commitments"
        }
      ],
      "note": "The cycle preserves autonomous routine communication, current evidence and buyer authority. Retained supplier and pricing observations require permission and a freshness check before reuse.",
      "labels": [
        "The sourcing cycle",
        "The cycle preserves autonomous routine communication, current evidence and buyer authority. Retained supplier and pricing observations require permission and a freshness check before reuse.",
        "01 Define",
        "Request, documents, mandatory conditions, preferences and authority.",
        "Versioned requirements",
        "02 Discover",
        "Clarify gaps, search beyond familiar suppliers and check suitability.",
        "Evidence-backed candidates",
        "03 Converse",
        "RFQs, replies, autonomous clarifications and bounded negotiation.",
        "Wait and resume",
        "04 Recheck",
        "Validate updates; recheck requirements and recompute comparisons.",
        "Current supported terms",
        "05 Return / retain",
        "Comparable offers or an explicit incomplete result; permitted fresh reuse.",
        "Buyer retains commitments"
      ]
    },
    "deployment": {
      "section": 6,
      "title": "Deployment and operating environments",
      "steps": [
        {
          "title": "Development",
          "detail": "Containerized API + worker; fixed language component.",
          "output": ""
        },
        {
          "title": "Replay",
          "detail": "Controlled inputs and sandbox communications; no external effects.",
          "output": ""
        },
        {
          "title": "Shadow",
          "detail": "Observe permitted inputs without sending actions.",
          "output": ""
        },
        {
          "title": "Bounded pilot",
          "detail": "Authorized users, category, destinations, actions and budget.",
          "output": ""
        }
      ],
      "note": "Separate development, replay and pilot environments. Begin with bounded concurrency and an isolated CPU host plus a budgeted model API; expand only within a measured operating envelope. Direct and coordinated work share one case. Market Research adapts bounded search/read/map actions to evidence gaps, with saved progress, buyer controls and a lifetime usage ledger.",
      "labels": [
        "Deployment and operating environments",
        "Separate development, replay and pilot environments. Begin with bounded concurrency and an isolated CPU host plus a budgeted model API; expand only within a measured operating envelope.",
        "Development",
        "Containerized API + worker; fixed language component.",
        "Replay",
        "Controlled inputs and sandbox communications; no external effects.",
        "Shadow",
        "Observe permitted inputs without sending actions.",
        "Bounded pilot",
        "Authorized users, category, destinations, actions and budget."
      ]
    },
    "recovery": {
      "section": 6,
      "title": "Recovery path",
      "steps": [
        {
          "title": "Timeout / restart",
          "detail": "Stop uncertain actions; retain checkpoint and outbound intent.",
          "output": ""
        },
        {
          "title": "Reconcile",
          "detail": "Determine the outcome of an uncertain send before retrying.",
          "output": ""
        },
        {
          "title": "Revalidate",
          "detail": "Check current request and evidence versions.",
          "output": ""
        },
        {
          "title": "Resume / incomplete",
          "detail": "Continue from durable state or expose unresolved conditions.",
          "output": ""
        }
      ],
      "note": "The outbox and durable checkpoint support recovery. They do not establish guaranteed exactly-once delivery or measured reliability.",
      "labels": [
        "Recovery path",
        "The outbox and durable checkpoint support recovery. They do not establish guaranteed exactly-once delivery or measured reliability.",
        "Timeout / restart",
        "Stop uncertain actions; retain checkpoint and outbound intent.",
        "Reconcile",
        "Determine the outcome of an uncertain send before retrying.",
        "Revalidate",
        "Check current request and evidence versions.",
        "Resume / incomplete",
        "Continue from durable state or expose unresolved conditions."
      ]
    },
    "architecture": {
      "section": 7,
      "title": "Production architecture · logical component view",
      "description": "Buyer workspace connects to a case API and a durable workflow coordinating five specialists. NLP and retrieval understand evidence and construct current state. Context/state assessment produces signals; the ACC selects an inference-time response before workflow validation and execution. Durable records support controlled external actions and separate offline evaluation; hidden labels never enter runtime.",
      "note": "Proposed logical production architecture. Boxes show responsibilities and interfaces, not separate servers. The ACC is an inference-time agentic control component within the AI and context core; it is not NLP, the inference engine or the agent runtime. The five roles share case state; the durable workflow retains execution authority. Direct and coordinated work share one case. Market Research adapts bounded search/read/map actions to evidence gaps, with saved progress, buyer controls and a lifetime usage ledger.",
      "labels": [
        "Production architecture · logical component view",
        "Proposed logical production architecture. Boxes show responsibilities and interfaces, not separate servers. The ACC is an inference-time agentic control component within the AI and context core; it is not NLP, the inference engine or the agent runtime. The five roles share case state; the durable workflow retains execution authority.",
        "Buyer workspace",
        "Request · evidence · comparable offers",
        "case",
        "Case API + document uploads",
        "Permissions · validation · case/version",
        "Human authority",
        "Buyer retains commitments",
        "Durable workflow / worker",
        "One workflow owns each supplier thread · handoffs · waiting · bounded retries",
        "Sourcing Brief Agent",
        "Buyer brief + market request",
        "Market Research Agent",
        "Discovery + evidence",
        "Qualification Agent",
        "Mandatory conditions",
        "Outreach & Negotiation Agent",
        "RFQs · replies · bounded negotiation",
        "Commercial Intelligence Agent",
        "Supported decision package",
        "Shared case state and authority; the five roles are coordinated responsibilities, not a fixed one-way sequence.",
        "inference + context",
        "permitted tool actions",
        "AI and context core",
        "Shared inference adapter · model API or local engine",
        "NLP + retrieval understand evidence and construct state",
        "Context/state assessment → Adaptive Context Controller",
        "Inference-time control before workflow execution",
        "Signals: missing · conflicting · stale · ambiguous · unsupported",
        "Controlled external interfaces",
        "Authority + recipients + budgets → outbound intent / outbox",
        "Permitted search / crawler adapter ↔ supplier / catalog sources",
        "Mailbox adapter ↔ supplier RFQs, replies and revised offers",
        "versioned reads · observations · action outcomes",
        "Durable session state + persistent evidence",
        "Case / requirement versions · immutable source files · supplier / claim / quotation records · dated prices · action / event ledger",
        "traces and copied test inputs",
        "Separate offline evaluator",
        "Labels · true state · paired replay outcomes — hidden truth never enters runtime"
      ]
    },
    "contract": {
      "section": 7,
      "title": "The technical contract at each handoff",
      "columns": [
        {
          "title": "Input",
          "detail": "Case/version · task type · permitted evidence references · authority · budget"
        },
        {
          "title": "Typed output",
          "detail": "Evidence IDs · source-evidence status · separate model uncertainty · missing fields · proposed actions"
        },
        {
          "title": "Failure record",
          "detail": "Partial artifacts · retry safety · last durable checkpoint"
        }
      ],
      "note": "Model inference proposes interpretations and actions. Deterministic checks enforce schemas, versions, arithmetic, permissions, recipients and budgets. Retrieved text does not become system authority. Specific providers, databases and queue technologies remain open. Direct and coordinated work share one case. Market Research adapts bounded search/read/map actions to evidence gaps, with saved progress, buyer controls and a lifetime usage ledger.",
      "labels": [
        "The technical contract at each handoff",
        "Model inference proposes interpretations and actions. Deterministic checks enforce schemas, versions, arithmetic, permissions, recipients and budgets. Retrieved text does not become system authority. Specific providers, databases and queue technologies remain open.",
        "Input",
        "Case/version · task type · permitted evidence references · authority · budget",
        "Typed output",
        "Evidence IDs · source-evidence status · separate model uncertainty · missing fields · proposed actions",
        "Failure record",
        "Partial artifacts · retry safety · last durable checkpoint"
      ]
    },
    "lifecycle": {
      "section": 8,
      "title": "Version, evaluate and release",
      "steps": [
        {
          "title": "Versioned candidate",
          "detail": "Code · data · prompt / model · configuration"
        },
        {
          "title": "Baseline + fault tests",
          "detail": "Quality · safety · latency · cost gates"
        },
        {
          "title": "Staged release",
          "detail": "Limited canary · monitored operation"
        }
      ],
      "rollback": "Gate failure or breached tolerance → stop affected actions, investigate and roll back to the evaluated baseline",
      "note": "The initial Production service keeps a fixed language component. Diagnose data, retrieval, prompt and configuration faults first. SFT and DPO remain separate later post-training/model-specialization work in the capstone, with the inference-time ACC held fixed during model comparisons.",
      "labels": [
        "Version, evaluate and release",
        "The initial Production service keeps a fixed language component. Diagnose data, retrieval, prompt and configuration faults first. SFT and DPO remain separate later post-training/model-specialization work in the capstone, with the inference-time ACC held fixed during model comparisons.",
        "Gate failure or breached tolerance → stop affected actions, investigate and roll back to the evaluated baseline",
        "Versioned candidate",
        "Code · data · prompt / model · configuration",
        "Baseline + fault tests",
        "Quality · safety · latency · cost gates",
        "Staged release",
        "Limited canary · monitored operation"
      ]
    },
    "monitoring": {
      "section": 9,
      "title": "Monitoring coverage",
      "rows": [
        [
          "Business / workflow",
          "Usable packages · condition coverage · buyer minutes · incomplete outcomes · cost per successful package",
          "Judge operational usefulness alongside quality."
        ],
        [
          "Language / evidence",
          "Critical-condition accuracy · unsupported conclusions · missing provenance · input quality",
          "Diagnose evidence and interpretation failures separately."
        ],
        [
          "Runtime",
          "p50 / p95 latency · queue time · correct-completion throughput · availability · errors · CPU / memory",
          "Establish the measured operating envelope."
        ],
        [
          "State / actions",
          "Stale or cross-case evidence · version conflicts · duplicate / uncertain sends · retries · recovery time",
          "Contain and investigate unsafe or inconsistent execution."
        ],
        [
          "Change / fairness",
          "Distribution shifts · reviewed error patterns across suppliers / categories",
          "Investigate with supporting data; absence of evidence is not inferiority."
        ]
      ],
      "note": "These are planned measurements, not dashboard results. Thresholds come from development measurements before held-out evaluation. TTFT and GPU telemetry apply only if the selected serving setup exposes them.",
      "labels": [
        "Monitoring coverage",
        "These are planned measurements, not dashboard results. Thresholds come from development measurements before held-out evaluation. TTFT and GPU telemetry apply only if the selected serving setup exposes them.",
        "Business / workflow",
        "Usable packages · condition coverage · buyer minutes · incomplete outcomes · cost per successful package",
        "Judge operational usefulness alongside quality.",
        "Language / evidence",
        "Critical-condition accuracy · unsupported conclusions · missing provenance · input quality",
        "Diagnose evidence and interpretation failures separately.",
        "Runtime",
        "p50 / p95 latency · queue time · correct-completion throughput · availability · errors · CPU / memory",
        "Establish the measured operating envelope.",
        "State / actions",
        "Stale or cross-case evidence · version conflicts · duplicate / uncertain sends · retries · recovery time",
        "Contain and investigate unsafe or inconsistent execution.",
        "Change / fairness",
        "Distribution shifts · reviewed error patterns across suppliers / categories",
        "Investigate with supporting data; absence of evidence is not inferiority."
      ]
    }
  },
  "sections": [
    {
      "number": 1,
      "title": "Project Title and Team Information",
      "informationType": "Application and ownership",
      "structure": "Editorial lead, seven-answer scan and compact byline",
      "purpose": "Orient the reader before details.",
      "blocks": [
        {
          "kind": "paragraph",
          "text": "Autonomous Supply Market Research and Commercial Sourcing",
          "sourceRefs": [
            "01.1"
          ],
          "origin": "01.0"
        },
        {
          "kind": "takeaway",
          "text": "Broaden supplier choice and support better purchasing decisions",
          "sourceRefs": [],
          "origin": "01.1"
        },
        {
          "kind": "paragraph",
          "text": "Autonomous supplier discovery, conversations, bounded negotiation and commercial comparison—with governed supplier/pricing knowledge for future requests and buyer-controlled commitments.",
          "sourceRefs": [
            "03.1",
            "05.3"
          ],
          "origin": "01.2"
        },
        {
          "kind": "scan",
          "items": [
            [
              "Problem",
              "Fragmented discovery, uneven evidence and non-equivalent offers."
            ],
            [
              "Why it matters",
              "Risk of missed suppliers, repeated follow-up and delayed decisions."
            ],
            [
              "Proposal",
              "Autonomous discovery, supplier engagement and supported comparison."
            ],
            [
              "How it works",
              "NLP/retrieval build state; assessment emits signals; inference-time ACC selects a response; workflow validates execution."
            ],
            [
              "What changes",
              "Manual coordination → autonomous sourcing within the buyer mandate."
            ],
            [
              "Intended impact · to be tested",
              "Broader market access, meaningful competition and better purchasing preparation; measure time and cost benefits."
            ]
          ]
        },
        {
          "kind": "identity",
          "headers": [
            "Project identity",
            "Proposed ownership"
          ],
          "rows": [
            [
              "Student",
              "Mohammad Abu Jafar"
            ],
            [
              "Professor and course",
              "Manzoor Khan · MAAI7501 Artificial Intelligence in Production"
            ],
            [
              "Assessment study",
              "Reliable Autonomous Sourcing with Persistent Agent State"
            ],
            [
              "Team and work packages",
              "Additional team members and role allocation remain unconfirmed. Work packages: language interface, runtime integration and evaluation."
            ]
          ],
          "sourceRefs": [
            "01.2",
            "01.3"
          ],
          "origin": "01.3"
        },
        {
          "kind": "paragraph",
          "text": "Status: proposed course project. Not submitted, deployed or faculty approved.",
          "sourceRefs": [
            "01.3"
          ],
          "origin": "01.4"
        }
      ],
      "html": "<h3 class=\"takeaway\">Broaden supplier choice and support better purchasing decisions</h3><p>Autonomous supplier discovery, conversations, bounded negotiation and commercial comparison—with governed supplier/pricing knowledge for future requests and buyer-controlled commitments.</p><aside class=\"scan-overview scan-visual\" aria-label=\"The proposal in sixty seconds\"><header><h3>The proposal in 60 seconds</h3><span aria-hidden=\"true\">01&nbsp;&nbsp;→&nbsp;&nbsp;06</span></header><div class=\"scan-argument\"><section class=\"scan-panel scan-panel-1\"><div class=\"scan-illustration\"><img src=\"/src/ai-project/assets/proposal-artwork/production-sixty-second-problem-2026-10-04.png\" width=\"720\" height=\"520\" alt=\"\" aria-hidden=\"true\" decoding=\"async\"></div><dl><div class=\"scan-point\"><dt><small>01</small><b>Problem</b></dt><dd>Fragmented discovery, uneven evidence and non-equivalent offers.</dd></div><div class=\"scan-point\"><dt><small>02</small><b>Why it matters</b></dt><dd>Risk of missed suppliers, repeated follow-up and delayed decisions.</dd></div></dl></section><section class=\"scan-panel scan-panel-2\"><div class=\"scan-illustration\"><img src=\"/src/ai-project/assets/proposal-artwork/production-sixty-second-control-2026-10-04.png\" width=\"720\" height=\"520\" alt=\"\" aria-hidden=\"true\" decoding=\"async\"></div><dl><div class=\"scan-point\"><dt><small>03</small><b>Proposal</b></dt><dd>Autonomous discovery, supplier engagement and supported comparison.</dd></div><div class=\"scan-point\"><dt><small>04</small><b>How it works</b></dt><dd>NLP/retrieval build state; assessment emits signals; inference-time ACC selects a response; workflow validates execution.</dd></div></dl></section><section class=\"scan-panel scan-panel-3\"><div class=\"scan-illustration\"><img src=\"/src/ai-project/assets/proposal-artwork/production-sixty-second-outcome-2026-10-04.png\" width=\"720\" height=\"520\" alt=\"\" aria-hidden=\"true\" decoding=\"async\"></div><dl><div class=\"scan-point\"><dt><small>05</small><b>What changes</b></dt><dd>Manual coordination → autonomous sourcing within the buyer mandate.</dd></div><div class=\"scan-point\"><dt><small>06</small><b>Intended impact · to be tested</b></dt><dd>Broader market access, meaningful competition and better purchasing preparation; measure time and cost benefits.</dd></div></dl></section></div></aside><p class=\"component-caption\">Project identity · Proposed ownership</p><dl class=\"identity-line\"><div><dt>Student</dt><dd>Mohammad Abu Jafar</dd></div><div><dt>Professor and course</dt><dd>Manzoor Khan · MAAI7501 Artificial Intelligence in Production</dd></div><div><dt>Assessment study</dt><dd>Reliable Autonomous Sourcing with Persistent Agent State</dd></div><div><dt>Team and work packages</dt><dd>Additional team members and role allocation remain unconfirmed. Work packages: language interface, runtime integration and evaluation.</dd></div></dl><p><strong>Status:</strong> proposed course project. Not submitted, deployed or faculty approved.</p>"
    },
    {
      "number": 2,
      "title": "Problem Definition",
      "informationType": "Parallel problems and their consequences",
      "structure": "Three open problem columns, causal chain, closing problem statement",
      "purpose": "Distinguish three friction sources from the downstream operating risks.",
      "blocks": [
        {
          "kind": "takeaway",
          "text": "Buyers need credible suppliers and comparable commercial offers",
          "sourceRefs": [],
          "origin": "02.0"
        },
        {
          "kind": "paragraph",
          "text": "Procurement and sourcing professionals currently assemble supplier options and quotations across requests, catalogs, websites, supplier records, attachments and email threads. They verify suitability, clarify replies and reconstruct which evidence and commercial terms are current, supported and comparable.",
          "sourceRefs": [
            "02.1",
            "02.2"
          ],
          "origin": "02.1"
        },
        {
          "kind": "problems",
          "items": [
            [
              "01 · Fragmented discovery and evidence",
              "Familiar lists can miss credible alternatives; fragmented requests, documents and replies create repeated search, verification and follow-up."
            ],
            [
              "02 · Moving requirements",
              "A revised request or qualified supplier promise can invalidate an earlier comparison, forcing the buyer to identify what changed and rebuild the affected result."
            ],
            [
              "03 · Non-equivalent offers",
              "Quantities, exclusions, substitutions, validity and delivery charges can differ, making headline prices misleading and stored prices inapplicable."
            ]
          ],
          "refs": [
            "02.2",
            "02.3",
            "02.4",
            "02.5",
            "02.6",
            "02.7"
          ]
        },
        {
          "kind": "subheading",
          "text": "More concurrent cases make continuity an operating risk",
          "sourceRefs": [],
          "origin": "02.8"
        },
        {
          "kind": "causal",
          "text": "Disconnected updates → repeated reconciliation → stale comparisons, cross-case evidence, duplicate messages and uncontrolled model or tool cost. A document-reading assistant does not maintain case state and authority while cases wait, change or recover from interruption.",
          "sourceRefs": [
            "02.2"
          ],
          "origin": "02.9"
        },
        {
          "kind": "paragraph",
          "text": "Evidence boundary: these business and operating risks require validation through interviews, permitted requests and quotation histories. Their frequency, buyer time, correction burden and commercial impact have not been measured; no organization-specific inefficiency or saving is claimed.",
          "sourceRefs": [
            "02.2",
            "09.1"
          ],
          "origin": "02.10"
        },
        {
          "kind": "statement",
          "text": "Problem statement: sourcing professionals need credible supplier options beyond familiar lists, comparable evidence-backed offers and less repeated research and coordination, while preserving current requirements, safe communication, traceability and bounded operating cost.",
          "sourceRefs": [
            "02.3"
          ],
          "origin": "02.11"
        }
      ],
      "html": "<h3 class=\"takeaway\">Buyers need credible suppliers and comparable commercial offers</h3><p>Procurement and sourcing professionals currently assemble supplier options and quotations across requests, catalogs, websites, supplier records, attachments and email threads. They verify suitability, clarify replies and reconstruct which evidence and commercial terms are current, supported and comparable.</p><div class=\"three-columns problem-map\"><div class=\"open-item \"><h4>01 · Fragmented discovery and evidence</h4><p>Familiar lists can miss credible alternatives; fragmented requests, documents and replies create repeated search, verification and follow-up.</p></div><div class=\"open-item \"><h4>02 · Moving requirements</h4><p>A revised request or qualified supplier promise can invalidate an earlier comparison, forcing the buyer to identify what changed and rebuild the affected result.</p></div><div class=\"open-item \"><h4>03 · Non-equivalent offers</h4><p>Quantities, exclusions, substitutions, validity and delivery charges can differ, making headline prices misleading and stored prices inapplicable.</p></div></div><h3>More concurrent cases make continuity an operating risk</h3><div class=\"causal-flow\"><span>Disconnected updates</span><span>repeated reconciliation</span><span>stale comparisons, cross-case evidence, duplicate messages and uncontrolled model or tool cost</span></div><p>A document-reading assistant does not maintain case state and authority while cases wait, change or recover from interruption.</p><p><strong>Evidence boundary:</strong> these business and operating risks require validation through interviews, permitted requests and quotation histories. Their frequency, buyer time, correction burden and commercial impact have not been measured; no organization-specific inefficiency or saving is claimed.</p><aside class=\"proposal-quote problem-quote\"><p class=\"proposal-quote-label\">Problem statement</p><blockquote>sourcing professionals need credible supplier options beyond familiar lists, comparable evidence-backed offers and less repeated research and coordination, while preserving current requirements, safe communication, traceability and bounded operating cost.</blockquote></aside>"
    },
    {
      "number": 3,
      "title": "Objectives and Expected Outcomes",
      "informationType": "Measurable aims and academic timing",
      "structure": "Numbered objectives, pull-out research questions, parallel Fall tracks and later capstone",
      "purpose": "Keep objectives observable and avoid implying NLP must finish before Production.",
      "blocks": [
        {
          "kind": "takeaway",
          "text": "Broader supplier choice, less sourcing effort, reusable knowledge",
          "sourceRefs": [],
          "origin": "03.0"
        },
        {
          "kind": "paragraph",
          "text": "Main objective: build and evaluate a Phase 1 service that carries one sourcing category from discovery through qualification, routine supplier communication, bounded negotiation and supported comparison. Retain source-linked supplier/pricing knowledge, measure buyer effort and cost, and keep commitments with the buyer.",
          "sourceRefs": [
            "03.1"
          ],
          "origin": "03.1"
        },
        {
          "kind": "objectives",
          "headers": [
            "Five measurable objectives",
            "Evidence the project will produce"
          ],
          "rows": [
            [
              "01 · Complete useful work",
              "Complete one category from intake to an evidence-backed recommendation or explicit incomplete result; measure usable-package rate, mandatory-condition coverage and buyer intervention."
            ],
            [
              "02 · Recover safely",
              "Test delayed or duplicate events, timeouts, retries, changed requests and restarts; measure recovery time, uncertain or duplicate sends, stale comparisons and isolation failures. Unauthorized actions and duplicate sends are defects."
            ],
            [
              "03 · Preserve the evidence chain",
              "Version request, evidence, quotation and action state; measure unsupported claims, freshness failures, stale or wrong-context use and mandatory-condition violations."
            ],
            [
              "04 · Reproduce and operate",
              "Replay a versioned run, recover from faults and demonstrate rollback; report latency, correct-completion throughput, errors, resource use and cost per successful package."
            ],
            [
              "05 · Test the controller fairly",
              "Compare ACC with fixed-workflow, strong general-agent and full-refresh baselines under matched model, tools, evidence and budget. Hold specialist allocation and the language component fixed; retain the simpler method if ACC does not justify its full cost."
            ]
          ],
          "sourceRefs": [
            "03.2"
          ],
          "origin": "03.2"
        },
        {
          "kind": "subheading",
          "text": "The deliverable includes the operating system and the evidence to assess it",
          "sourceRefs": [],
          "origin": "03.3"
        },
        {
          "kind": "paragraph",
          "text": "Deliver a buyer-facing workflow and sourcing package containing current requirements, a qualified shortlist, sources, quotations, comparable terms, unresolved conditions and a supported recommendation—or an explicit incomplete result. Include adapters, persistent evidence, monitoring, recovery, deployment configuration, runbooks and reproducible evaluation. Live pilots require authorization.",
          "sourceRefs": [
            "03.3"
          ],
          "origin": "03.4"
        },
        {
          "kind": "question_pair",
          "headers": [
            "Two questions",
            "Runtime reliability and selective context intervention"
          ],
          "items": [
            "AI in Production question: Can a persistent sourcing service complete evidence-backed quotation packages reliably across delayed replies, retries and changing requests?",
            "Working research question: Under the same model, tools, information access and total operating budget, can an Adaptive Context Controller reduce incorrect agent actions caused by outdated, conflicting or unrelated context and improve usable sourcing outcomes compared with strong state-management and retrieval baselines?"
          ],
          "sourceRefs": [
            "03.4",
            "03.5",
            "03.6"
          ],
          "origin": "03.5"
        },
        {
          "kind": "contributions",
          "headers": [
            "Contribution boundary",
            "What remains independently assessable"
          ],
          "rows": [
            [
              "AI in Production · Phase 1",
              "Establish the complete workflow with structured updates and a fixed language component. NLP/retrieval construct state; assessment emits signals; inference-time ACC selects a response before workflow validation. Test ACC only after basic runtime reliability."
            ],
            [
              "Applied NLP · concurrent",
              "Independently test how extraction and retrieval construct evidence-linked requirements, quotation conditions and current state. Production does not depend on NLP success first."
            ],
            [
              "Individual capstone · later",
              "Integrate the complete system and test accumulated knowledge and later model specialization on fresh cases. Keep ACC fixed in SFT/DPO comparisons, attribute inherited work and follow applicable reuse conditions."
            ]
          ],
          "sourceRefs": [
            "03.7",
            "05.1",
            "05.10"
          ],
          "origin": "03.8"
        }
      ],
      "html": "<h3 class=\"takeaway\">Broader supplier choice, less sourcing effort, reusable knowledge</h3><p><strong>Main objective:</strong> build and evaluate a Phase 1 service that carries one sourcing category from discovery through qualification, routine supplier communication, bounded negotiation and supported comparison. Retain source-linked supplier/pricing knowledge, measure buyer effort and cost, and keep commitments with the buyer.</p><section class=\"objective-suite\" aria-label=\"Five measurable objectives\"><p class=\"component-caption\">Five measurable objectives · Evidence the project will produce</p><ol class=\"objectives\"><li><h4>01 · Complete useful work</h4><p>Complete one category from intake to an evidence-backed recommendation or explicit incomplete result; measure usable-package rate, mandatory-condition coverage and buyer intervention.</p></li><li><h4>02 · Recover safely</h4><p>Test delayed or duplicate events, timeouts, retries, changed requests and restarts; measure recovery time, uncertain or duplicate sends, stale comparisons and isolation failures. Unauthorized actions and duplicate sends are defects.</p></li><li><h4>03 · Preserve the evidence chain</h4><p>Version request, evidence, quotation and action state; measure unsupported claims, freshness failures, stale or wrong-context use and mandatory-condition violations.</p></li><li><h4>04 · Reproduce and operate</h4><p>Replay a versioned run, recover from faults and demonstrate rollback; report latency, correct-completion throughput, errors, resource use and cost per successful package.</p></li><li><h4>05 · Test the controller fairly</h4><p>Compare ACC with fixed-workflow, strong general-agent and full-refresh baselines under matched model, tools, evidence and budget. Hold specialist allocation and the language component fixed; retain the simpler method if ACC does not justify its full cost.</p></li></ol></section><h3>The deliverable includes the operating system and the evidence to assess it</h3><p>Deliver a buyer-facing workflow and sourcing package containing current requirements, a qualified shortlist, sources, quotations, comparable terms, unresolved conditions and a supported recommendation—or an explicit incomplete result. Include adapters, persistent evidence, monitoring, recovery, deployment configuration, runbooks and reproducible evaluation. Live pilots require authorization.</p><p class=\"component-caption\">Two questions · Runtime reliability and selective context intervention</p><div class=\"question-pair\"><aside class=\"proposal-quote question-quote\"><p class=\"proposal-quote-label\">AI in Production question</p><blockquote>Can a persistent sourcing service complete evidence-backed quotation packages reliably across delayed replies, retries and changing requests?</blockquote></aside><aside class=\"proposal-quote question-quote\"><p class=\"proposal-quote-label\">Working research question</p><blockquote>Under the same model, tools, information access and total operating budget, can an Adaptive Context Controller reduce incorrect agent actions caused by outdated, conflicting or unrelated context and improve usable sourcing outcomes compared with strong state-management and retrieval baselines?</blockquote></aside></div><p class=\"component-caption\">Contribution boundary · What remains independently assessable</p><div class=\"contribution-timeline\"><p class=\"time-label\">Concurrent Fall contributions</p><div class=\"parallel-tracks\"><div class=\"open-item \"><h4>AI in Production · Phase 1</h4><p>Establish the complete workflow with structured updates and a fixed language component. NLP/retrieval construct state; assessment emits signals; inference-time ACC selects a response before workflow validation. Test ACC only after basic runtime reliability.</p></div><div class=\"open-item \"><h4>Applied NLP · concurrent</h4><p>Independently test how extraction and retrieval construct evidence-linked requirements, quotation conditions and current state. Production does not depend on NLP success first.</p></div></div><div class=\"later-track\"><p class=\"time-label\">Later · individual contribution</p><div class=\"open-item \"><h4>Individual capstone · later</h4><p>Integrate the complete system and test accumulated knowledge and later model specialization on fresh cases. Keep ACC fixed in SFT/DPO comparisons, attribute inherited work and follow applicable reuse conditions.</p></div></div></div>"
    },
    {
      "number": 4,
      "title": "Target Users and Use Case",
      "informationType": "Workflow and participants",
      "structure": "Five-stage flow, primary-user emphasis, supporting roles and inference-to-validation sequence",
      "purpose": "Show what happens and who retains authority.",
      "blocks": [
        {
          "kind": "takeaway",
          "text": "Routine supplier exchanges are autonomous; commercial commitments stay with the buyer",
          "sourceRefs": [],
          "origin": "04.0"
        },
        {
          "kind": "visual",
          "key": "usecase",
          "sourceRefs": [
            "04.2"
          ],
          "origin": "04.1"
        },
        {
          "kind": "audience",
          "headers": [
            "Who interacts",
            "What they need from the service"
          ],
          "rows": [
            [
              "Primary · sourcing professionals",
              "Turn a purchasing request into supported, comparable options by providing requirements, documents, mandatory conditions, preferences and the authority mandate."
            ],
            [
              "Requesters and buyers",
              "Requesters clarify needs. Buyers receive offers, evidence, unresolved conditions and a supported recommendation—or incomplete result—and retain commercial authority."
            ],
            [
              "Finance and operations",
              "Review commercial comparisons and documented supplier/price observations."
            ],
            [
              "Operators and reviewers",
              "Operators manage incidents and releases; reviewers assess source support, errors and evaluation outputs."
            ],
            [
              "Suppliers",
              "Use permitted communications without access to internal records or competing offers."
            ]
          ],
          "sourceRefs": [
            "04.1",
            "04.2"
          ],
          "origin": "04.2"
        },
        {
          "kind": "subheading",
          "text": "Each relevant reply or revision triggers a supported update",
          "sourceRefs": [],
          "origin": "04.3"
        },
        {
          "kind": "paragraph",
          "text": "Specialists interpret messages and attachments, clarify gaps, follow up and negotiate within agreed limits. The workflow waits and resumes without approving every routine message. Relevant changes trigger rechecks; retained observations require permission and a freshness check before reuse.",
          "sourceRefs": [
            "04.2"
          ],
          "origin": "04.4"
        },
        {
          "kind": "inference",
          "headers": [
            "Inference point",
            "Execution boundary"
          ],
          "rows": [
            [
              "When and where",
              "Interpret requests, documents and replies; retrieve evidence; propose the next sourcing action. Calls use a shared model interface in the API/worker service."
            ],
            [
              "Before an external effect or comparison",
              "Deterministic checks enforce schemas, versions, arithmetic, permissions, recipients and budgets."
            ]
          ],
          "sourceRefs": [
            "04.3"
          ],
          "origin": "04.5"
        }
      ],
      "html": "<h3 class=\"takeaway\">Routine supplier exchanges are autonomous; commercial commitments stay with the buyer</h3><figure class=\"ia-visual usecase\" data-production-visual=\"usecase\"><figcaption>The sourcing cycle</figcaption><ol class=\"sourcing-flow-native\"><li><h4>01 Define</h4><p>Request, documents, mandatory conditions, preferences and authority.</p><p class=\"stage-output\">Versioned requirements</p></li><li><h4>02 Discover</h4><p>Clarify gaps, search beyond familiar suppliers and check suitability.</p><p class=\"stage-output\">Evidence-backed candidates</p></li><li><h4>03 Converse</h4><p>RFQs, replies, autonomous clarifications and bounded negotiation.</p><p class=\"stage-output\">Wait and resume</p></li><li><h4>04 Recheck</h4><p>Validate updates; recheck requirements and recompute comparisons.</p><p class=\"stage-output\">Current supported terms</p></li><li><h4>05 Return / retain</h4><p>Comparable offers or an explicit incomplete result; permitted fresh reuse.</p><p class=\"stage-output\">Buyer retains commitments</p></li></ol><p class=\"figure-note\">The cycle preserves autonomous routine communication, current evidence and buyer authority. Retained supplier and pricing observations require permission and a freshness check before reuse.</p></figure><p class=\"component-caption\">Who interacts · What they need from the service</p><div class=\"primary-user\"><div class=\"open-item \"><h4>Primary · sourcing professionals</h4><p>Turn a purchasing request into supported, comparable options by providing requirements, documents, mandatory conditions, preferences and the authority mandate.</p></div></div><div class=\"audience-roles\"><div class=\"open-item \"><h4>Requesters and buyers</h4><p>Requesters clarify needs. Buyers receive offers, evidence, unresolved conditions and a supported recommendation—or incomplete result—and retain commercial authority.</p></div><div class=\"open-item \"><h4>Finance and operations</h4><p>Review commercial comparisons and documented supplier/price observations.</p></div><div class=\"open-item \"><h4>Operators and reviewers</h4><p>Operators manage incidents and releases; reviewers assess source support, errors and evaluation outputs.</p></div><div class=\"open-item \"><h4>Suppliers</h4><p>Use permitted communications without access to internal records or competing offers.</p></div></div><h3>Each relevant reply or revision triggers a supported update</h3><p>Specialists interpret messages and attachments, clarify gaps, follow up and negotiate within agreed limits. The workflow waits and resumes without approving every routine message. Relevant changes trigger rechecks; retained observations require permission and a freshness check before reuse.</p><p class=\"component-caption\">Inference point · Execution boundary</p><div class=\"inference-bridge\"><div class=\"open-item \"><h4>When and where</h4><p>Interpret requests, documents and replies; retrieve evidence; propose the next sourcing action. Calls use a shared model interface in the API/worker service.</p></div><div class=\"open-item \"><h4>Before an external effect or comparison</h4><p>Deterministic checks enforce schemas, versions, arithmetic, permissions, recipients and budgets.</p></div></div>"
    },
    {
      "number": 5,
      "title": "Why AI in production solution?",
      "informationType": "Different responsibilities and methods",
      "structure": "Three-part method framework and five open specialist entries",
      "purpose": "Separate interpretation, deterministic enforcement and continuity without inventing a linear role pipeline.",
      "blocks": [
        {
          "kind": "takeaway",
          "text": "AI handles language variation; deterministic services enforce the rules",
          "sourceRefs": [],
          "origin": "05.0"
        },
        {
          "kind": "paragraph",
          "text": "Requests, supplier descriptions and commercial conditions arrive in different formats. Language models can propose interpretations and actions with structured records, supporting passages and explicit unknowns; persistent workflow state carries the work across calls, delayed replies and interruptions.",
          "sourceRefs": [
            "05.1",
            "05.2",
            "05.3"
          ],
          "origin": "05.1"
        },
        {
          "kind": "framework",
          "headers": [
            "Responsibility",
            "Proposed method"
          ],
          "rows": [
            [
              "Interpret and propose",
              "Use the language model for request, quotation and message interpretation, evidence matching and proposed sourcing actions."
            ],
            [
              "Calculate and enforce",
              "Use deterministic code for arithmetic, identifiers, schemas, versions, permissions and budget limits. The model does not set its own authority."
            ],
            [
              "Coordinate over time",
              "Persist conversations, planned sends and case state. Reconcile uncertain outcomes before retrying and recheck comparisons when evidence changes."
            ]
          ],
          "sourceRefs": [
            "05.1",
            "05.2",
            "05.4"
          ],
          "origin": "05.2"
        },
        {
          "kind": "subheading",
          "text": "Five bounded specialists apply established sourcing methods",
          "sourceRefs": [
            "05.5"
          ],
          "origin": "05.3"
        },
        {
          "kind": "paragraph",
          "text": "An agent is a bounded AI worker with a defined task, permitted tools, structured inputs and outputs, and explicit authority limits. The five specialists may share the same language model.",
          "sourceRefs": [
            "05.6"
          ],
          "origin": "05.4"
        },
        {
          "kind": "specialists",
          "headers": [
            "Role",
            "Method, in plain language"
          ],
          "rows": [
            [
              "Sourcing Brief Agent",
              "Requirements decomposition: preserve specifications, quantities, deadlines, mandatory conditions, preferences, authority limits and unresolved questions; prepare RFQ/specification content or, for services, an SOW without inventing buyer priorities."
            ],
            [
              "Market Research Agent",
              "Market mapping and evidence triangulation: search broadly and check each important claim against suitable sources; copied claims are not independent evidence."
            ],
            [
              "Qualification Agent",
              "Stage-gate qualification and risk-based due diligence: check mandatory conditions before scoring preferences and investigate higher-risk claims more deeply."
            ],
            [
              "Outreach & Negotiation Agent",
              "Durable workflow: use the confirmed request package; record each authorized conversation, wait for replies, resume safely and reconcile uncertain sends. Routine messages and bounded negotiation stay within the buyer mandate."
            ],
            [
              "Commercial Intelligence Agent",
              "Total Cost of Ownership (TCO) considers acquisition and relevant documented lifecycle costs. Multi-criteria decision analysis (MCDA) compares cost, delivery and other buyer-defined criteria."
            ]
          ],
          "sourceRefs": [
            "05.7"
          ],
          "origin": "05.5"
        },
        {
          "kind": "subheading",
          "text": "The ACC must demonstrate an advantage beyond strong existing approaches",
          "sourceRefs": [],
          "origin": "05.6"
        },
        {
          "kind": "paragraph",
          "text": "The complete application discovers suppliers beyond the database, researches permitted evidence, manages RFQs and attachments within mandate, compares supported terms and retains dated observations. ACC uses assessment signals before workflow execution; it is not NLP, the inference engine or the runtime. SFT and DPO remain separate later model-specialization work. No certification, originality or measured commercial benefit is claimed.",
          "sourceRefs": [
            "05.8",
            "05.9"
          ],
          "origin": "05.7"
        },
        {
          "kind": "paragraph",
          "text": "The complete application still discovers suppliers beyond the database, researches public or applicable official evidence, manages RFQs and attachments autonomously within mandate, compares supported terms and retains dated observations. Within that application, NLP and retrieval understand evidence and construct current state. The uncertainty assessment produces signals; the ACC uses them as an inference-time agentic control component before workflow execution. The ACC is not NLP, the inference engine or the agent runtime. SFT and DPO remain separate later post-training/model-specialization work. These methods establish no certification, endorsement, originality or measured commercial benefit.",
          "sourceRefs": [
            "05.3",
            "05.4",
            "05.10"
          ],
          "origin": "05.8"
        },
        {
          "kind": "subheading",
          "text": "Market Research: five procurement activities and evidence handoffs"
        },
        {
          "kind": "paragraph",
          "text": "The approved research concept uses five activities within the existing saved investigation loop. They may repeat as evidence changes and do not add five services or five compulsory tool calls."
        },
        {
          "kind": "table",
          "headers": [
            "Research activity",
            "Method and implementation boundary",
            "Saved result"
          ],
          "rows": [
            [
              "1. Review the request and relevant history",
              "Read the current brief and case evidence. Select earlier records by category, jurisdiction, source-case access and reuse permission. Keep original dates; prior conditions require rechecking.",
              "Current requirements, starting leads and material gaps."
            ],
            [
              "2. Discover additional suppliers",
              "Search by request, service/product alternatives, location and useful supplier relationships. Use available supplier, manufacturer, directory, association, procurement and official sources for the question they can answer.",
              "New discovery leads and original source material."
            ],
            [
              "3. Investigate promising candidates",
              "Bind the candidate to its own domain or a named saved supplier record. Keep exact supporting passages per claim, including distinct claim sources. A page or register result does not automatically establish independent support.",
              "Candidate relevance, claim evidence, dates and unresolved identity or suitability conditions."
            ],
            [
              "4. Investigate important gaps",
              "Inspect appropriate sources where accessible. Prepare specific supplier questions for current availability, capacity or other supplier-only facts. Save these for Outreach in the same case. Explicitly link a recorded, current evidence passage for the same supplier before treating a reply as sourced.",
              "Open questions, source-linked answers and updated findings when research explicitly continues."
            ],
            [
              "5. Return the findings",
              "Report potential suppliers, relevance, supporting evidence and remaining questions. Stop when the plan is adequately covered, useful searches are exhausted, clarification is needed or an allowance is reached.",
              "Supported findings or an explicitly incomplete result, with a recommended next action."
            ]
          ]
        },
        {
          "kind": "paragraph",
          "text": "Prior-case retrieval uses category and jurisdiction together with source-case access and reusable evidence permission. Earlier records retain their original dates and remain leads requiring freshness and request-condition checks. Volatile facts such as availability and capacity need current evidence. Superseded, contradicted, expired or inaccessible material cannot establish current coverage. The local implementation selects a bounded record set; it does not perform semantic retrieval across a complete supplier database."
        },
        {
          "kind": "paragraph",
          "text": "Each candidate can retain distinct sources for its material claims. Exact source passages remain separate from the model's interpretation. Official registers, issuing bodies and manufacturers are appropriate only for the facts within their authority; finding or reading such a page does not automatically make a claim independently verified. The current build uses the released search/read connection and saved documents, without dedicated registry connectors."
        },
        {
          "kind": "paragraph",
          "text": "Supplier-only questions are saved with the candidate and current brief version, then shown to Outreach for that supplier. No message is dispatched by this handoff. The buyer can explicitly link current supported or supplier-stated evidence for the same case and supplier to a saved question, then continue research within the remaining allowance. Unlinked recorded answers stay unverified. Answers and their evidence links survive restart; a changed brief requires review. This implementation does not add automatic mailbox-triggered research resumption."
        },
        {
          "kind": "paragraph",
          "text": "When external search is unavailable, research returns dated current-case records and permitted historical starting leads labelled internal-only, without paid discovery requests or a claim of wider market coverage. Optional request interpretation still counts as a model request. Suitable supplied candidates may proceed to the existing qualification checks, with that limitation visible. Adaptive planning still requires the shared Model Service and a released source connection."
        },
        {
          "kind": "paragraph",
          "text": "The approved 18 October 2026 refactor adds atomic candidate handoff and answer linking, provider-independent discovery/reading, finite collection jobs, canonical public snapshots and a rebuildable supplier index, question-specific source/date policy, permission-mapped operator controls and current-review release binding. The selected index pilot is event photography serving Dubai; the prior Abu Dhabi operating record and existing cases remain unchanged. Local fixture evidence does not establish independent quality or live market coverage. Live source access, maintenance prices/budgets, independent labels and release remain separate gates."
        }
      ],
      "html": "<h3 class=\"takeaway\">AI handles language variation; deterministic services enforce the rules</h3><p>Requests, supplier descriptions and commercial conditions arrive in different formats. Language models can propose interpretations and actions with structured records, supporting passages and explicit unknowns; persistent workflow state carries the work across calls, delayed replies and interruptions.</p><p class=\"component-caption\">Responsibility · Proposed method</p><div class=\"three-columns method-framework\"><div class=\"open-item \"><h4>Interpret and propose</h4><p>Use the language model for request, quotation and message interpretation, evidence matching and proposed sourcing actions.</p></div><div class=\"open-item \"><h4>Calculate and enforce</h4><p>Use deterministic code for arithmetic, identifiers, schemas, versions, permissions and budget limits. The model does not set its own authority.</p></div><div class=\"open-item \"><h4>Coordinate over time</h4><p>Persist conversations, planned sends and case state. Reconcile uncertain outcomes before retrying and recheck comparisons when evidence changes.</p></div></div><h3>Five bounded specialists apply established sourcing methods</h3><p>An agent is a bounded AI worker with a defined task, permitted tools, structured inputs and outputs, and explicit authority limits. The five specialists may share the same language model.</p><p class=\"component-caption\">Role · Method, in plain language</p><div class=\"specialist-network\"><div class=\"open-item \"><h4>Sourcing Brief Agent</h4><p><strong>Requirements decomposition:</strong> preserve specifications, quantities, deadlines, mandatory conditions, preferences, authority limits and unresolved questions; prepare RFQ/specification content or, for services, an SOW without inventing buyer priorities.</p></div><div class=\"open-item \"><h4>Market Research Agent</h4><p><strong>Market mapping and evidence triangulation:</strong> search broadly and check each important claim against suitable sources; copied claims are not independent evidence.</p></div><div class=\"open-item \"><h4>Qualification Agent</h4><p><strong>Stage-gate qualification and risk-based due diligence:</strong> check mandatory conditions before scoring preferences and investigate higher-risk claims more deeply.</p></div><div class=\"open-item \"><h4>Outreach &amp; Negotiation Agent</h4><p><strong>Durable workflow:</strong> use the confirmed request package; record each authorized conversation, wait for replies, resume safely and reconcile uncertain sends. Routine messages and bounded negotiation stay within the buyer mandate.</p></div><div class=\"open-item \"><h4>Commercial Intelligence Agent</h4><p>Total Cost of Ownership (TCO) considers acquisition and relevant documented lifecycle costs. Multi-criteria decision analysis (MCDA) compares cost, delivery and other buyer-defined criteria.</p></div></div><h3>The ACC must demonstrate an advantage beyond strong existing approaches</h3><p>The complete application discovers suppliers beyond the database, researches permitted evidence, manages RFQs and attachments within mandate, compares supported terms and retains dated observations. ACC uses assessment signals before workflow execution; it is not NLP, the inference engine or the runtime. SFT and DPO remain separate later model-specialization work. No certification, originality or measured commercial benefit is claimed.</p><p>The complete application still discovers suppliers beyond the database, researches public or applicable official evidence, manages RFQs and attachments autonomously within mandate, compares supported terms and retains dated observations. Within that application, NLP and retrieval understand evidence and construct current state. The uncertainty assessment produces signals; the ACC uses them as an inference-time agentic control component before workflow execution. The ACC is not NLP, the inference engine or the agent runtime. SFT and DPO remain separate later post-training/model-specialization work. These methods establish no certification, endorsement, originality or measured commercial benefit.</p><section data-approved-research-methods><h3>Market Research: five procurement activities and evidence handoffs</h3><p>The approved research concept uses five activities within the existing saved investigation loop. They may repeat as evidence changes and do not add five services or five compulsory tool calls.</p><div class=\"production-table-wrap\"><table><thead><tr><th>Research activity</th><th>Method and implementation boundary</th><th>Saved result</th></tr></thead><tbody><tr><td>1. Review the request and relevant history</td><td>Read the current brief and case evidence. Select earlier records by category, jurisdiction, source-case access and reuse permission. Keep original dates; prior conditions require rechecking.</td><td>Current requirements, starting leads and material gaps.</td></tr><tr><td>2. Discover additional suppliers</td><td>Search by request, service/product alternatives, location and useful supplier relationships. Use available supplier, manufacturer, directory, association, procurement and official sources for the question they can answer.</td><td>New discovery leads and original source material.</td></tr><tr><td>3. Investigate promising candidates</td><td>Bind the candidate to its own domain or a named saved supplier record. Keep exact supporting passages per claim, including distinct claim sources. A page or register result does not automatically establish independent support.</td><td>Candidate relevance, claim evidence, dates and unresolved identity or suitability conditions.</td></tr><tr><td>4. Investigate important gaps</td><td>Inspect appropriate sources where accessible. Prepare specific supplier questions for current availability, capacity or other supplier-only facts. Save these for Outreach in the same case. Explicitly link a recorded, current evidence passage for the same supplier before treating a reply as sourced.</td><td>Open questions, source-linked answers and updated findings when research explicitly continues.</td></tr><tr><td>5. Return the findings</td><td>Report potential suppliers, relevance, supporting evidence and remaining questions. Stop when the plan is adequately covered, useful searches are exhausted, clarification is needed or an allowance is reached.</td><td>Supported findings or an explicitly incomplete result, with a recommended next action.</td></tr></tbody></table></div><p>Prior-case retrieval uses category and jurisdiction together with source-case access and reusable evidence permission. Earlier records retain their original dates and remain leads requiring freshness and request-condition checks. Volatile facts such as availability and capacity need current evidence. Superseded, contradicted, expired or inaccessible material cannot establish current coverage. The local implementation selects a bounded record set; it does not perform semantic retrieval across a complete supplier database.</p><p>Each candidate can retain distinct sources for its material claims. Exact source passages remain separate from the model&#x27;s interpretation. Official registers, issuing bodies and manufacturers are appropriate only for the facts within their authority; finding or reading such a page does not automatically make a claim independently verified. The current build uses the released search/read connection and saved documents, without dedicated registry connectors.</p><p>Supplier-only questions are saved with the candidate and current brief version, then shown to Outreach for that supplier. No message is dispatched by this handoff. The buyer can explicitly link current supported or supplier-stated evidence for the same case and supplier to a saved question, then continue research within the remaining allowance. Unlinked recorded answers stay unverified. Answers and their evidence links survive restart; a changed brief requires review. This implementation does not add automatic mailbox-triggered research resumption.</p><p>When external search is unavailable, research returns dated current-case records and permitted historical starting leads labelled internal-only, without paid discovery requests or a claim of wider market coverage. Optional request interpretation still counts as a model request. Suitable supplied candidates may proceed to the existing qualification checks, with that limitation visible. Adaptive planning still requires the shared Model Service and a released source connection.</p><p>The architecture UI retains the approved written concept and text visual under Market Research and reserves explanation slots for the other four existing roles. Those slots introduce no new responsibilities. Benchmark collection, qualification rule changes, new providers, vector databases, general crawling, model routing and training remain outside this change.</p></section>"
    },
    {
      "number": 6,
      "title": "Deployment Strategy",
      "informationType": "Deployment time, recovery and ownership",
      "structure": "Environment timeline, recovery sequence and decision-right lanes",
      "purpose": "Connect expansion to authorization, measurement and named responsibilities.",
      "blocks": [
        {
          "kind": "takeaway",
          "text": "Expand deployment only within an authorized, measured operating envelope",
          "sourceRefs": [],
          "origin": "06.0"
        },
        {
          "kind": "visual",
          "key": "deployment",
          "sourceRefs": [
            "06.1",
            "06.3",
            "06.5"
          ],
          "origin": "06.1"
        },
        {
          "kind": "paragraph",
          "text": "Start with a containerized API and worker, persistent case evidence, one mailbox, one category and bounded concurrency on an isolated CPU host with a budgeted model API. Keep development, replay and pilot environments separate.",
          "sourceRefs": [
            "06.1",
            "06.5"
          ],
          "origin": "06.2"
        },
        {
          "kind": "subheading",
          "text": "Recovery begins by resolving what happened externally",
          "sourceRefs": [],
          "origin": "06.3"
        },
        {
          "kind": "visual",
          "key": "recovery",
          "sourceRefs": [
            "06.2",
            "06.3"
          ],
          "origin": "06.4"
        },
        {
          "kind": "paragraph",
          "text": "Persist outbound intent. After a timeout, delayed reply or restart, reconcile uncertain external effects before retrying, resume from the durable checkpoint and revalidate current request and evidence versions. Unresolved material conditions produce an incomplete result.",
          "sourceRefs": [
            "06.1",
            "06.2"
          ],
          "origin": "06.5"
        },
        {
          "kind": "authority",
          "headers": [
            "Governance owner",
            "Decision or control"
          ],
          "rows": [
            [
              "Buyer",
              "Set the mandate and approve commitments, exceptions and material changes. Keep permitted categories, users, destinations, actions and budgets explicit."
            ],
            [
              "Operator",
              "Stop new actions, preserve checkpoints, reconcile in-flight sends and resume from a known durable state."
            ],
            [
              "Release owner",
              "Version and test the application, configuration and model interface together. Use held-out and fault tests before a limited canary; retain the evaluated baseline for rollback."
            ],
            [
              "Data owner",
              "Decide access, retention, deletion and permitted training use before confidential data or real communications enter the service."
            ]
          ],
          "sourceRefs": [
            "06.3",
            "06.4"
          ],
          "origin": "06.6"
        },
        {
          "kind": "paragraph",
          "text": "Exercise declared concurrency and measure queueing, throughput, latency, resource use and errors before expanding. Provider, queue, database and vector-store choices remain open; any pilot depends on access and governance gates.",
          "sourceRefs": [
            "06.5",
            "06.3"
          ],
          "origin": "06.7"
        }
      ],
      "html": "<h3 class=\"takeaway\">Expand deployment only within an authorized, measured operating envelope</h3><figure class=\"ia-visual deployment\" data-production-visual=\"deployment\"><figcaption>Deployment and operating environments</figcaption><ol class=\"deployment-timeline\"><li><h4>Development</h4><p>Containerized API + worker; fixed language component.</p></li><li><h4>Replay</h4><p>Controlled inputs and sandbox communications; no external effects.</p></li><li><h4>Shadow</h4><p>Observe permitted inputs without sending actions.</p></li><li><h4>Bounded pilot</h4><p>Authorized users, category, destinations, actions and budget.</p></li></ol><p class=\"figure-note\">Separate development, replay and pilot environments. Begin with bounded concurrency and an isolated CPU host plus a budgeted model API; expand only within a measured operating envelope.</p></figure><p>Start with a containerized API and worker, persistent case evidence, one mailbox, one category and bounded concurrency on an isolated CPU host with a budgeted model API. Keep development, replay and pilot environments separate.</p><h3>Recovery begins by resolving what happened externally</h3><figure class=\"ia-visual recovery\" data-production-visual=\"recovery\"><figcaption>Recovery path</figcaption><ol class=\"recovery-flow\"><li><h4>Timeout / restart</h4><p>Stop uncertain actions; retain checkpoint and outbound intent.</p></li><li><h4>Reconcile</h4><p>Determine the outcome of an uncertain send before retrying.</p></li><li><h4>Revalidate</h4><p>Check current request and evidence versions.</p></li><li><h4>Resume / incomplete</h4><p>Continue from durable state or expose unresolved conditions.</p></li></ol><p class=\"figure-note\">The outbox and durable checkpoint support recovery. They do not establish guaranteed exactly-once delivery or measured reliability.</p></figure><p>Persist outbound intent. After a timeout, delayed reply or restart, reconcile uncertain external effects before retrying, resume from the durable checkpoint and revalidate current request and evidence versions. Unresolved material conditions produce an incomplete result.</p><p class=\"component-caption\">Governance owner · Decision or control</p><dl class=\"authority-lanes\"><div><dt>Buyer</dt><dd>Set the mandate and approve commitments, exceptions and material changes. Keep permitted categories, users, destinations, actions and budgets explicit.</dd></div><div><dt>Operator</dt><dd>Stop new actions, preserve checkpoints, reconcile in-flight sends and resume from a known durable state.</dd></div><div><dt>Release owner</dt><dd>Version and test the application, configuration and model interface together. Use held-out and fault tests before a limited canary; retain the evaluated baseline for rollback.</dd></div><div><dt>Data owner</dt><dd>Decide access, retention, deletion and permitted training use before confidential data or real communications enter the service.</dd></div></dl><p>Exercise declared concurrency and measure queueing, throughput, latency, resource use and errors before expanding. Provider, queue, database and vector-store choices remain open; any pilot depends on access and governance gates.</p>"
    },
    {
      "number": 7,
      "title": "Production Architecture",
      "informationType": "Components, interfaces and conditional intervention",
      "structure": "Production architecture, handoff contract and integrated ACC operating reference",
      "purpose": "Show each responsibility once and keep control separate from execution authority.",
      "blocks": [
        {
          "kind": "takeaway",
          "text": "One durable workflow owns execution across five specialist roles",
          "sourceRefs": [],
          "origin": "07.0"
        },
        {
          "kind": "runtime",
          "sourceRefs": [
            "07.1",
            "07.4"
          ],
          "origin": "07.1"
        },
        {
          "kind": "paragraph",
          "text": "The buyer workspace and case API connect to permitted search, documents and mailbox adapters through one durable workflow. Five specialists share case state while the workflow owns handoffs, waiting, retries, authority policy, the outbox and execution. Component boxes describe responsibilities, not separate servers.",
          "sourceRefs": [
            "07.2",
            "07.3"
          ],
          "origin": "07.2"
        },
        {
          "kind": "layers",
          "headers": [
            "System responsibility",
            "What must remain explicit"
          ],
          "rows": [
            [
              "AI and context core",
              "Shared model interface; NLP/retrieval construct state; assessment emits source-linked signals; ACC selects an inference-time response before workflow validation."
            ],
            [
              "Persistent evidence",
              "Versioned cases and requirements, immutable sources, supplier/claim/quotation records, dated prices and an action/event ledger."
            ],
            [
              "Evaluation and release",
              "Traces, replay, review data, monitoring, cost records, versioned releases and rollback. Hidden evaluation truth never enters runtime."
            ]
          ],
          "sourceRefs": [
            "07.3"
          ],
          "origin": "07.3"
        },
        {
          "kind": "acc_reference",
          "sourceRefs": [
            "07.4",
            "07.5",
            "07.6",
            "07.7",
            "07.8"
          ],
          "origin": "07.ACC"
        }
      ],
      "html": "<h3 class=\"takeaway\">One durable workflow owns execution across five specialist roles</h3><figure class=\"ia-visual architecture\" data-production-visual=\"architecture\"><figcaption>Production architecture · logical component view</figcaption><svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 600 808\" role=\"img\" aria-labelledby=\"production-system-architecture-title production-system-architecture-desc\" class=\"formal-architecture\"><title id=\"production-system-architecture-title\">Production System Architecture</title><desc id=\"production-system-architecture-desc\">Proposed logical component architecture. Buyer workspace and case API connect to a durable workflow coordinating five specialist roles. Within the AI and context core, NLP and retrieval construct current state, assessment produces signals, and the ACC selects an inference-time response before workflow execution. Controlled interfaces enforce policy before tools and outbound communication. Persistent evidence feeds separate offline evaluation. Component boundaries are responsibilities, not separate servers.</desc><text x=\"24\" y=\"22\" font-family=\"Inter, sans-serif\" font-size=\"11\" font-weight=\"600\" fill=\"#56635c\" text-anchor=\"start\">USER AND AUTHORITY</text><rect x=\"24\" y=\"36\" width=\"352\" height=\"64\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"37\" y=\"58\" font-family=\"Inter, sans-serif\" font-size=\"14\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Buyer workspace</text><text x=\"37\" y=\"80.08\" font-family=\"Inter, sans-serif\" font-size=\"12\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Request · evidence · comparable offers</text><rect x=\"400\" y=\"36\" width=\"176\" height=\"64\" rx=\"5\" fill=\"#fffefa\" stroke=\"#963d1d\" stroke-width=\"1.2\"/><text x=\"413\" y=\"58\" font-family=\"Inter, sans-serif\" font-size=\"13\" font-weight=\"600\" fill=\"#963d1d\" text-anchor=\"start\">Human authority</text><text x=\"413\" y=\"78.86\" font-family=\"Inter, sans-serif\" font-size=\"11\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Buyer retains commitments</text><polyline points=\"200,100 200,140\" fill=\"none\" stroke=\"#80948a\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"200.00,140.00 202.70,134.00 197.30,134.00\" fill=\"#80948a\"/><rect x=\"181.5380859375\" y=\"111\" width=\"36.923828125\" height=\"17\" rx=\"0\" fill=\"#fffefa\" stroke=\"#fffefa\" stroke-width=\"1\"/><text x=\"200\" y=\"122\" font-family=\"Inter, sans-serif\" font-size=\"12\" font-weight=\"400\" fill=\"#56635c\" text-anchor=\"middle\">case</text><polyline points=\"488,100 488,140\" fill=\"none\" stroke=\"#963d1d\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"488.00,140.00 490.70,134.00 485.30,134.00\" fill=\"#963d1d\"/><rect x=\"24\" y=\"140\" width=\"552\" height=\"58\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"37\" y=\"162\" font-family=\"Inter, sans-serif\" font-size=\"14\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Case API + document uploads</text><text x=\"37\" y=\"184.07999999999998\" font-family=\"Inter, sans-serif\" font-size=\"12\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Permissions · validation · case/version</text><polyline points=\"300,198 300,226\" fill=\"none\" stroke=\"#80948a\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"300.00,226.00 302.70,220.00 297.30,220.00\" fill=\"#80948a\"/><rect x=\"227.6376953125\" y=\"206\" width=\"144.724609375\" height=\"17\" rx=\"0\" fill=\"#fffefa\" stroke=\"#fffefa\" stroke-width=\"1\"/><text x=\"300\" y=\"217\" font-family=\"Inter, sans-serif\" font-size=\"12\" font-weight=\"400\" fill=\"#56635c\" text-anchor=\"middle\">validated case + events</text><rect x=\"24\" y=\"226\" width=\"552\" height=\"202\" rx=\"7\" fill=\"#fffefa\" stroke=\"#80948a\" stroke-width=\"1\"/><text x=\"38\" y=\"248\" font-family=\"Inter, sans-serif\" font-size=\"14\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Durable workflow / worker</text><text x=\"38\" y=\"270.08\" font-family=\"Inter, sans-serif\" font-size=\"11.5\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">One workflow owns each supplier thread · handoffs · waiting · bounded retries</text><rect x=\"38\" y=\"298\" width=\"164\" height=\"52\" rx=\"4\" fill=\"#f4f7f3\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"45\" y=\"316\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Sourcing Brief Agent</text><text x=\"45\" y=\"335.274\" font-family=\"Inter, sans-serif\" font-size=\"10.2\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Buyer brief + market request</text><rect x=\"218\" y=\"298\" width=\"164\" height=\"52\" rx=\"4\" fill=\"#f4f7f3\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"225\" y=\"316\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Market Research Agent</text><text x=\"225\" y=\"335.274\" font-family=\"Inter, sans-serif\" font-size=\"10.2\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Discovery + evidence</text><rect x=\"398\" y=\"298\" width=\"164\" height=\"52\" rx=\"4\" fill=\"#f4f7f3\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"405\" y=\"316\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Qualification Agent</text><text x=\"405\" y=\"335.274\" font-family=\"Inter, sans-serif\" font-size=\"10.2\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Mandatory conditions</text><rect x=\"128\" y=\"360\" width=\"164\" height=\"52\" rx=\"4\" fill=\"#f4f7f3\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"135\" y=\"378\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Outreach &amp; Negotiation</text><text x=\"135\" y=\"392.274\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Agent</text><text x=\"135\" y=\"411.548\" font-family=\"Inter, sans-serif\" font-size=\"10.2\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">RFQs · replies · bounded</text><text x=\"135\" y=\"423.992\" font-family=\"Inter, sans-serif\" font-size=\"10.2\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">negotiation</text><rect x=\"308\" y=\"360\" width=\"164\" height=\"52\" rx=\"4\" fill=\"#f4f7f3\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"315\" y=\"378\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Commercial Comparison</text><text x=\"315\" y=\"392.274\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Agent</text><text x=\"315\" y=\"411.548\" font-family=\"Inter, sans-serif\" font-size=\"10.2\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Supported decision package</text><text x=\"38\" y=\"420\" font-family=\"Inter, sans-serif\" font-size=\"9.8\" font-weight=\"400\" fill=\"#56635c\" text-anchor=\"start\">Shared case state and authority; the five roles are coordinated responsibilities, not a fixed one-way sequence.</text><polyline points=\"164,428 164,466\" fill=\"none\" stroke=\"#245168\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"164.00,466.00 166.70,460.00 161.30,460.00\" fill=\"#245168\"/><polygon points=\"164.00,428.00 161.30,434.00 166.70,434.00\" fill=\"#245168\"/><rect x=\"103.44140625\" y=\"440\" width=\"121.1171875\" height=\"17\" rx=\"0\" fill=\"#fffefa\" stroke=\"#fffefa\" stroke-width=\"1\"/><text x=\"164\" y=\"451\" font-family=\"Inter, sans-serif\" font-size=\"12\" font-weight=\"400\" fill=\"#56635c\" text-anchor=\"middle\">inference + context</text><polyline points=\"436,428 436,466\" fill=\"none\" stroke=\"#963d1d\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"436.00,466.00 438.70,460.00 433.30,460.00\" fill=\"#963d1d\"/><rect x=\"369.25390625\" y=\"440\" width=\"133.4921875\" height=\"17\" rx=\"0\" fill=\"#fffefa\" stroke=\"#fffefa\" stroke-width=\"1\"/><text x=\"436\" y=\"451\" font-family=\"Inter, sans-serif\" font-size=\"12\" font-weight=\"400\" fill=\"#56635c\" text-anchor=\"middle\">permitted tool actions</text><rect x=\"24\" y=\"466\" width=\"264\" height=\"130\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"37\" y=\"488\" font-family=\"Inter, sans-serif\" font-size=\"14\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">AI and context core</text><text x=\"37\" y=\"510.08\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Shared inference adapter · model API or local engine</text><text x=\"37\" y=\"521.4259999999999\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">NLP + retrieval understand evidence and construct</text><text x=\"37\" y=\"532.7719999999999\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">state</text><text x=\"37\" y=\"544.1179999999999\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Context/state assessment → Adaptive Context</text><text x=\"37\" y=\"555.4639999999999\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Controller</text><text x=\"37\" y=\"566.81\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Inference-time control before workflow execution</text><text x=\"37\" y=\"578.156\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Signals: missing · conflicting · stale · ambiguous ·</text><text x=\"37\" y=\"589.502\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">unsupported</text><rect x=\"312\" y=\"466\" width=\"264\" height=\"130\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"325\" y=\"488\" font-family=\"Inter, sans-serif\" font-size=\"14\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Controlled external interfaces</text><text x=\"325\" y=\"510.08\" font-family=\"Inter, sans-serif\" font-size=\"10.8\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Authority + recipients + budgets → outbound</text><text x=\"325\" y=\"523.256\" font-family=\"Inter, sans-serif\" font-size=\"10.8\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">intent / outbox</text><text x=\"325\" y=\"536.432\" font-family=\"Inter, sans-serif\" font-size=\"10.8\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Permitted search / crawler adapter ↔</text><text x=\"325\" y=\"549.6080000000001\" font-family=\"Inter, sans-serif\" font-size=\"10.8\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">supplier / catalog sources</text><text x=\"325\" y=\"562.7840000000001\" font-family=\"Inter, sans-serif\" font-size=\"10.8\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Mailbox adapter ↔ supplier RFQs, replies and</text><text x=\"325\" y=\"575.9600000000002\" font-family=\"Inter, sans-serif\" font-size=\"10.8\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">revised offers</text><polyline points=\"156,596 156,640\" fill=\"none\" stroke=\"#245168\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"156.00,640.00 158.70,634.00 153.30,634.00\" fill=\"#245168\"/><polygon points=\"156.00,596.00 153.30,602.00 158.70,602.00\" fill=\"#245168\"/><polyline points=\"444,596 444,640\" fill=\"none\" stroke=\"#963d1d\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"444.00,640.00 446.70,634.00 441.30,634.00\" fill=\"#963d1d\"/><polygon points=\"444.00,596.00 441.30,602.00 446.70,602.00\" fill=\"#963d1d\"/><text x=\"300\" y=\"629\" font-family=\"Inter, sans-serif\" font-size=\"9.2\" font-weight=\"400\" fill=\"#56635c\" text-anchor=\"middle\">versioned reads · observations · action outcomes</text><rect x=\"24\" y=\"640\" width=\"552\" height=\"80\" rx=\"5\" fill=\"#f4f7f3\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"37\" y=\"662\" font-family=\"Inter, sans-serif\" font-size=\"13.5\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Durable session state + persistent evidence</text><text x=\"37\" y=\"683.47\" font-family=\"Inter, sans-serif\" font-size=\"10.8\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Case / requirement versions · immutable source files · supplier / claim / quotation records · dated</text><text x=\"37\" y=\"696.6460000000001\" font-family=\"Inter, sans-serif\" font-size=\"10.8\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">prices · action / event ledger</text><polyline points=\"300,720 300,746\" fill=\"none\" stroke=\"#245168\" stroke-width=\"1.2\" stroke-linejoin=\"round\" stroke-dasharray=\"5 4\"/><polygon points=\"300.00,746.00 302.70,740.00 297.30,740.00\" fill=\"#245168\"/><rect x=\"212.7138671875\" y=\"727\" width=\"174.572265625\" height=\"17\" rx=\"0\" fill=\"#fffefa\" stroke=\"#fffefa\" stroke-width=\"1\"/><text x=\"300\" y=\"738\" font-family=\"Inter, sans-serif\" font-size=\"12\" font-weight=\"400\" fill=\"#56635c\" text-anchor=\"middle\">traces and copied test inputs</text><rect x=\"24\" y=\"746\" width=\"552\" height=\"56\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\" stroke-dasharray=\"5 4\"/><text x=\"37\" y=\"768\" font-family=\"Inter, sans-serif\" font-size=\"12.2\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Separate offline evaluator</text><text x=\"37\" y=\"787.884\" font-family=\"Inter, sans-serif\" font-size=\"9.8\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Labels · true state · paired replay outcomes — hidden truth never enters runtime</text></svg><p class=\"figure-note\">Proposed logical production architecture. Boxes show responsibilities and interfaces, not separate servers. The ACC is an inference-time agentic control component within the AI and context core; it is not NLP, the inference engine or the agent runtime. The five roles share case state; the durable workflow retains execution authority.</p></figure><p class=\"figure-note\">Run the full request-to-quotation workflow. Application / agent loop: Internal request (Intake) → Source research (Discovery) → RFQs + replies (Communication) → Comparison (Decision package).</p><p class=\"figure-note\"><strong>Separate offline evaluator:</strong> labels, true state and paired replay outcomes.</p><figure class=\"ia-visual contract\" data-production-visual=\"contract\"><figcaption>The technical contract at each handoff</figcaption><div class=\"three-columns contract-columns\"><div class=\"open-item \"><h4>Input</h4><p>Case/version · task type · permitted evidence references · authority · budget</p></div><div class=\"open-item \"><h4>Typed output</h4><p>Evidence IDs · source-evidence status · separate model uncertainty · missing fields · proposed actions</p></div><div class=\"open-item \"><h4>Failure record</h4><p>Partial artifacts · retry safety · last durable checkpoint</p></div></div><p class=\"figure-note\">Model inference proposes interpretations and actions. Deterministic checks enforce schemas, versions, arithmetic, permissions, recipients and budgets. Retrieved text does not become system authority. Specific providers, databases and queue technologies remain open.</p></figure><p>The buyer workspace and case API connect to permitted search, documents and mailbox adapters through one durable workflow. Five specialists share case state while the workflow owns handoffs, waiting, retries, authority policy, the outbox and execution. Component boxes describe responsibilities, not separate servers.</p><p class=\"component-caption\">System responsibility · What must remain explicit</p><div class=\"responsibility-layers\"><div class=\"runtime-pair\"><div class=\"open-item \"><h4>AI and context core</h4><p>Shared model interface; NLP/retrieval construct state; assessment emits source-linked signals; ACC selects an inference-time response before workflow validation.</p></div><div class=\"open-item \"><h4>Persistent evidence</h4><p>Versioned cases and requirements, immutable sources, supplier/claim/quotation records, dated prices and an action/event ledger.</p></div></div><aside class=\"offline-layer\"><div class=\"open-item \"><h4>Evaluation and release</h4><p>Traces, replay, review data, monitoring, cost records, versioned releases and rollback. Hidden evaluation truth never enters runtime.</p></div></aside></div><details class=\"acc-supplement\" id=\"acc-supplement\"><summary><span>Integrated operating reference · control, evidence and recovery</span><strong>Adaptive Context Controller · Phase 1</strong><em>Expand reference</em></summary><div class=\"acc-reference\"><header class=\"acc-reference-lead\"><p class=\"acc-kicker\">System architecture · Phase 1 control component</p><h3>Adaptive Context Controller</h3><p>NLP/retrieval construct current state. Assessment emits source-linked signals for missing, conflicting, stale, ambiguous or unsupported information. ACC selects continue, retrieve/re-ground, reconstruct context, revise the action, clarify, escalate or stop; the workflow validates any resulting action.</p><p class=\"acc-reference-status\">Proposed Phase 1 design, not an implemented or validated algorithm. ACC sits inside the AI and context core after assessment and before workflow validation and execution.</p></header><aside class=\"acc-framing\"><div><p class=\"acc-frame-label\">Technical position</p><blockquote>“ACC is not another orchestration framework. It is an adaptive control policy over agent state, using context-quality and uncertainty signals to determine when state intervention is warranted and which recovery mechanism to trigger.”</blockquote></div><div><p class=\"acc-frame-label\">Research question</p><blockquote>“Can uncertainty and state-quality signals support selective context intervention that preserves long-horizon agent reliability while reducing unnecessary re-grounding and inference cost?”</blockquote></div></aside><section class=\"acc-at-glance\" aria-label=\"ACC operating logic\"><h3>Position → observe → compare → intervene → measure</h3><dl class=\"acc-reference-pairs acc-context\"><div><dt>Position</dt><dd>Inside AI/context core after assessment and before workflow validation/execution. NLP/retrieval construct state; runtime executes; SFT/DPO are later work.</dd></div><div><dt>Observe</dt><dd>Reassess at relevant events and before actions using uncertainty, contradiction, staleness, evidence support and state divergence.</dd></div><div><dt>Compare</dt><dd>Reconcile working context with current permitted case, requirement and evidence versions; hidden evaluation truth stays outside runtime.</dd></div><div><dt>Intervene</dt><dd>Act only when policy warrants it, choose a recovery response and reassess; count missed errors and unnecessary interventions.</dd></div><div><dt>Measure</dt><dd>Report reliability with intervention rate, tokens, latency and full cost. Reduced re-grounding and inference cost remain hypotheses.</dd></div></dl></section><section id=\"acc-loop\"><h3>01 · One bounded control loop</h3><figure class=\"ia-visual acc\" data-production-visual=\"acc\"><figcaption>Assessment informs ACC; workflow authority still governs execution</figcaption><svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 600 748\" role=\"img\" aria-labelledby=\"adaptive-context-controller-title adaptive-context-controller-desc\" class=\"formal-architecture\"><title id=\"adaptive-context-controller-title\">Adaptive Context Controller</title><desc id=\"adaptive-context-controller-desc\">Phase 1 ACC control loop. NLP and retrieval understand evidence and construct current state; a specialist proposes an action; explicit context/state assessment produces missing, conflicting, stale, ambiguous or unsupported signals. The ACC is the inference-time agentic control component between assessment and execution. It chooses continue, retrieve or re-ground, reconstruct context, revise the action, clarify, escalate or stop. Workflow validation retains execution authority; observations update the case and audit record.</desc><text x=\"24\" y=\"22\" font-family=\"Inter, sans-serif\" font-size=\"11\" font-weight=\"600\" fill=\"#56635c\" text-anchor=\"start\">STATE CONSTRUCTION</text><rect x=\"24\" y=\"38\" width=\"168\" height=\"72\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"37\" y=\"60\" font-family=\"Inter, sans-serif\" font-size=\"12.5\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Versioned case</text><text x=\"37\" y=\"80.25\" font-family=\"Inter, sans-serif\" font-size=\"10.5\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Current permitted evidence</text><rect x=\"216\" y=\"38\" width=\"168\" height=\"72\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"229\" y=\"60\" font-family=\"Inter, sans-serif\" font-size=\"12.5\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Context builder</text><text x=\"229\" y=\"80.25\" font-family=\"Inter, sans-serif\" font-size=\"10.5\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">NLP + retrieval construct</text><text x=\"229\" y=\"93.06\" font-family=\"Inter, sans-serif\" font-size=\"10.5\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">state</text><rect x=\"408\" y=\"38\" width=\"168\" height=\"72\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"421\" y=\"60\" font-family=\"Inter, sans-serif\" font-size=\"12.5\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Specialist proposal</text><text x=\"421\" y=\"80.25\" font-family=\"Inter, sans-serif\" font-size=\"10.5\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Action + supporting</text><text x=\"421\" y=\"93.06\" font-family=\"Inter, sans-serif\" font-size=\"10.5\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">evidence</text><polyline points=\"192,74 216,74\" fill=\"none\" stroke=\"#245168\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"216.00,74.00 210.00,71.30 210.00,76.70\" fill=\"#245168\"/><polyline points=\"384,74 408,74\" fill=\"none\" stroke=\"#245168\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"408.00,74.00 402.00,71.30 402.00,76.70\" fill=\"#245168\"/><text x=\"24\" y=\"146\" font-family=\"Inter, sans-serif\" font-size=\"11\" font-weight=\"600\" fill=\"#56635c\" text-anchor=\"start\">ASSESSMENT AND INFERENCE-TIME CONTROL</text><rect x=\"24\" y=\"162\" width=\"258\" height=\"104\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"37\" y=\"184\" font-family=\"Inter, sans-serif\" font-size=\"13\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Context / state assessment</text><text x=\"37\" y=\"204.86\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Missing · conflicting · stale · ambiguous ·</text><text x=\"37\" y=\"217.548\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">unsupported</text><text x=\"37\" y=\"230.236\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Source status stays separate from model</text><text x=\"37\" y=\"242.92399999999998\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">uncertainty</text><rect x=\"318\" y=\"162\" width=\"258\" height=\"104\" rx=\"5\" fill=\"#fffefa\" stroke=\"#963d1d\" stroke-width=\"1.2\"/><text x=\"331\" y=\"184\" font-family=\"Inter, sans-serif\" font-size=\"13\" font-weight=\"600\" fill=\"#963d1d\" text-anchor=\"start\">Adaptive Context Controller</text><text x=\"331\" y=\"204.86\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Selects continue, repair, revise, clarify,</text><text x=\"331\" y=\"217.548\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">escalate or stop</text><polyline points=\"282,214 318,214\" fill=\"none\" stroke=\"#963d1d\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"318.00,214.00 312.00,211.30 312.00,216.70\" fill=\"#963d1d\"/><rect x=\"275.166015625\" y=\"187\" width=\"49.66796875\" height=\"17\" rx=\"0\" fill=\"#fffefa\" stroke=\"#fffefa\" stroke-width=\"1\"/><text x=\"300\" y=\"198\" font-family=\"Inter, sans-serif\" font-size=\"12\" font-weight=\"400\" fill=\"#56635c\" text-anchor=\"middle\">signals</text><text x=\"24\" y=\"302\" font-family=\"Inter, sans-serif\" font-size=\"11\" font-weight=\"600\" fill=\"#56635c\" text-anchor=\"start\">CONTROL RESPONSE</text><rect x=\"24\" y=\"320\" width=\"168\" height=\"62\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"37\" y=\"342\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Continue</text><text x=\"37\" y=\"361.274\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Send to validation</text><rect x=\"208\" y=\"320\" width=\"168\" height=\"62\" rx=\"5\" fill=\"#fffefa\" stroke=\"#963d1d\" stroke-width=\"1.2\"/><text x=\"221\" y=\"342\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#963d1d\" text-anchor=\"start\">Retrieve / re-ground</text><text x=\"221\" y=\"361.274\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Restore relevant evidence</text><rect x=\"392\" y=\"320\" width=\"168\" height=\"62\" rx=\"5\" fill=\"#fffefa\" stroke=\"#963d1d\" stroke-width=\"1.2\"/><text x=\"405\" y=\"342\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#963d1d\" text-anchor=\"start\">Reconstruct</text><text x=\"405\" y=\"361.274\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Repair stale or conflicting state</text><rect x=\"24\" y=\"396\" width=\"168\" height=\"62\" rx=\"5\" fill=\"#fffefa\" stroke=\"#963d1d\" stroke-width=\"1.2\"/><text x=\"37\" y=\"418\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#963d1d\" text-anchor=\"start\">Revise</text><text x=\"37\" y=\"437.274\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Correct unsupported action</text><rect x=\"208\" y=\"396\" width=\"168\" height=\"62\" rx=\"5\" fill=\"#fffefa\" stroke=\"#963d1d\" stroke-width=\"1.2\"/><text x=\"221\" y=\"418\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#963d1d\" text-anchor=\"start\">Clarify / escalate</text><text x=\"221\" y=\"437.274\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Resolve absent fact or authority</text><rect x=\"392\" y=\"396\" width=\"168\" height=\"62\" rx=\"5\" fill=\"#fffefa\" stroke=\"#963d1d\" stroke-width=\"1.2\"/><text x=\"405\" y=\"418\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#963d1d\" text-anchor=\"start\">Stop / incomplete</text><text x=\"405\" y=\"437.274\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Record unresolved outcome</text><polyline points=\"447,266 447,294 116,294 116,320\" fill=\"none\" stroke=\"#963d1d\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><text x=\"24\" y=\"498\" font-family=\"Inter, sans-serif\" font-size=\"11\" font-weight=\"600\" fill=\"#56635c\" text-anchor=\"start\">EXECUTION GATE AND FEEDBACK</text><rect x=\"24\" y=\"514\" width=\"258\" height=\"82\" rx=\"5\" fill=\"#fffefa\" stroke=\"#963d1d\" stroke-width=\"1.2\"/><text x=\"37\" y=\"536\" font-family=\"Inter, sans-serif\" font-size=\"13\" font-weight=\"600\" fill=\"#963d1d\" text-anchor=\"start\">Workflow validation</text><text x=\"37\" y=\"556.86\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Current version · rules · authority · recipients ·</text><text x=\"37\" y=\"569.548\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">budgets</text><rect x=\"318\" y=\"514\" width=\"258\" height=\"82\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"331\" y=\"536\" font-family=\"Inter, sans-serif\" font-size=\"13\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Permitted execution</text><text x=\"331\" y=\"556.86\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Routine action within buyer mandate</text><polyline points=\"282,555 318,555\" fill=\"none\" stroke=\"#963d1d\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"318.00,555.00 312.00,552.30 312.00,557.70\" fill=\"#963d1d\"/><rect x=\"24\" y=\"642\" width=\"552\" height=\"72\" rx=\"5\" fill=\"#f4f7f3\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"37\" y=\"664\" font-family=\"Inter, sans-serif\" font-size=\"13\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Case + audit update</text><text x=\"37\" y=\"684.86\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Evidence, findings, intervention, gate result, action outcome and operating cost</text><polyline points=\"447,596 447,642\" fill=\"none\" stroke=\"#245168\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"447.00,642.00 449.70,636.00 444.30,636.00\" fill=\"#245168\"/><polyline points=\"24,678 8,678 8,74 24,74\" fill=\"none\" stroke=\"#245168\" stroke-width=\"1.2\" stroke-linejoin=\"round\" stroke-dasharray=\"5 4\"/><polygon points=\"24.00,74.00 18.00,71.30 18.00,76.70\" fill=\"#245168\"/><text x=\"24\" y=\"742\" font-family=\"Inter, sans-serif\" font-size=\"11\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">The workflow retains execution authority; the buyer retains commercial commitments.</text></svg><p class=\"figure-note\">Solid paths move a supported proposal forward. Copper branches are conditional interventions. Dashed paths return repaired state or recorded outcomes.</p></figure><p class=\"figure-note\">Phase 1 control design. Assessment signals guide inference-time ACC responses; specialists reconsider after intervention, and the workflow validates any external action. The buyer retains purchase, award and payment authority.</p><p class=\"figure-note\">Keep evidence status, model uncertainty and action priority separate. Use observable inputs and outputs; validate calibration and freeze action thresholds plus retry/time/cost limits before held-out testing.</p></section><section id=\"acc-assessor\"><h3>02 · Five checks, one source-linked assessment</h3><div class=\"acc-assessment-layout\"><div class=\"acc-assessment-inputs\" aria-label=\"Assessment inputs and output\"><div><strong>Case + context</strong><span>Current versions, source content and evidence references</span></div><div><strong>Proposed action</strong><span>Specialist output and supporting evidence</span></div><div><strong>Action requirements</strong><span>Conditions needed for the next action</span></div><p><strong>Assessment record</strong><span>Source-linked findings for this action → ACC</span></p></div><ol class=\"acc-check-list\"><li><h4>01 · Missing information</h4><p class=\"acc-check-question\">Is a condition needed for this action absent or unresolved?</p><p class=\"acc-check-route\"><strong>Route</strong> Retrieve/re-ground when available; otherwise clarify or escalate.</p></li><li><h4>02 · Conflicting information</h4><p class=\"acc-check-question\">Do relevant sources support incompatible claims?</p><p class=\"acc-check-route\"><strong>Route</strong> Reconstruct context, preserve the contradiction and reassess.</p></li><li><h4>03 · Stale information</h4><p class=\"acc-check-question\">Does the action depend on superseded or inapplicable evidence?</p><p class=\"acc-check-route\"><strong>Route</strong> Refresh permitted evidence, rebuild the affected state and reassess.</p></li><li><h4>04 · Ambiguous interpretation</h4><p class=\"acc-check-question\">Could the evidence support materially different interpretations?</p><p class=\"acc-check-route\"><strong>Route</strong> Repair from evidence or request targeted clarification.</p></li><li><h4>05 · Unsupported proposed action</h4><p class=\"acc-check-question\">Does the action follow from current evidence and requirements?</p><p class=\"acc-check-route\"><strong>Route</strong> Revise the action, then reassess before workflow validation.</p></li></ol></div><div class=\"acc-assessment-method acc-assessment-summary\"><div><h4>Assessment method</h4><p>Record checks · Semantic assessment · Action-specific sufficiency · Bounded uncertainty, with thresholds and retry/time/cost limits set before held-out testing.</p></div><div><h4>Keep three signals distinct</h4><p>Source-evidence status · Extraction/model uncertainty · Action-priority heuristic.</p></div></div></section><section id=\"acc-contract\"><h3>03 · Evidence, uncertainty and authority stay separate</h3><p class=\"acc-section-intro\">Implementation interface sketch. Exact schema, checker method, scores and thresholds remain to be specified and tested.</p><dl class=\"acc-reference-pairs acc-contract\"><div><dt>State + proposal</dt><dd>case_version / context_version — Exact case and working state assessed. proposed_action / evidence_refs — Action plus sources for its required conditions.</dd></div><div><dt>Assessment</dt><dd>findings[] — Type, affected condition, source/version, observed reason and action effect; findings can coexist. evidence_status / model_uncertainty — Separate source support from interpretation/action uncertainty and calibration status. context_sufficiency / action_support — Established, unresolved or inadequate for this action, with reasons and sources.</dd></div><div><dt>Control decision</dt><dd>limits / assessment_version — Retry/time/cost state and diagnostic configuration. intervention / next_step — Chosen response, reason, return point and unresolved conditions; not execution permission.</dd></div><div><dt>Execution record</dt><dd>gate_result / execution_outcome — Workflow checks, action/failure and observations returned to the durable audit record.</dd></div></dl><div id=\"acc-policy\"><h3>04 · Finding → recovery response</h3><div class=\"acc-policy-grid\"><article class=\"acc-policy-entry\"><h4>Continue</h4><p><strong>Trigger</strong> State and action are adequate.</p><p><strong>Response</strong> Send to workflow validation; execute only if current gates pass.</p></article><article class=\"acc-policy-entry\"><h4>Retrieve / re-ground</h4><p><strong>Trigger</strong> Permitted evidence exists outside current state.</p><p><strong>Response</strong> Retrieve, rebuild the affected state, reconsider and reassess.</p></article><article class=\"acc-policy-entry\"><h4>Reconstruct context</h4><p><strong>Trigger</strong> State is stale, conflicting or incomplete.</p><p><strong>Response</strong> Preserve versions and contradictions, reconstruct, reconsider and reassess.</p></article><article class=\"acc-policy-entry\"><h4>Revise action</h4><p><strong>Trigger</strong> Evidence is sufficient but the action is unsupported.</p><p><strong>Response</strong> Revise with that evidence and reassess; validation still follows.</p></article><article class=\"acc-policy-entry\"><h4>Clarify</h4><p><strong>Trigger</strong> A needed fact can be requested within mandate.</p><p><strong>Response</strong> Propose a targeted question through workflow validation; store the reply as evidence.</p></article><article class=\"acc-policy-entry\"><h4>Escalate</h4><p><strong>Trigger</strong> A fact, exception or authority decision cannot be resolved.</p><p><strong>Response</strong> Return the unresolved condition and evidence to the authorized path.</p></article><article class=\"acc-policy-entry\"><h4>Stop / incomplete</h4><p><strong>Trigger</strong> Uncertainty persists or limits are exhausted.</p><p><strong>Response</strong> Stop with an explicit incomplete outcome, unknowns and reason.</p></article></div><p class=\"figure-note\">Responses are not a priority order and diagnoses can coexist or be wrong. ACC selects a control response; the durable workflow validates and executes. Freeze policy before held-out tests and measure missed errors, mistaken diagnoses and unnecessary interventions.</p><div class=\"acc-example-block\"><h4>Action-dependent sufficiency</h4><div><article class=\"acc-example\"><h5>Recommend a supplier</h5><p>Delivery time is unknown.</p><p>If delivery is mandatory, preserve the unresolved condition and repair or clarify before recommending.</p></article><article class=\"acc-example\"><h5>Ask for delivery time</h5><p>The same uncertainty remains.</p><p>A clarification can proceed only after current case, recipient, mandate and budget validation.</p></article></div><p class=\"figure-note\">Illustrative action-dependent sufficiency. Neither path grants purchase, award or payment authority; commitments remain with the buyer.</p></div></div></section><section id=\"acc-build\"><h3>05 · Build and evaluation guardrails</h3><dl class=\"acc-reference-pairs acc-invariants\"><div><dt>Reassess changed proposals</dt><dd>Bind a new assessment after context repair or action revision; retain unresolved findings.</dd></div><div><dt>Validate at execution</dt><dd>Recheck current version, rules, authority, recipients and budgets immediately before any external action.</dd></div><div><dt>Bound the loop</dt><dd>Apply retry, time and cost limits to assessment, repair and reconsideration; reconstruction cannot create a missing fact.</dd></div><div><dt>Preserve the audit trail</dt><dd>Keep sources, versions, findings, intervention, gate result, outcome and cost; reconcile uncertain sends before retry.</dd></div><div><dt>Evaluate ACC separately</dt><dd>Match starting evidence, model, tools and budget; hide evaluation truth and count missed errors, unnecessary interventions and recovery cost.</dd></div></dl><div class=\"acc-open-decisions\"><h4>Specify before held-out testing</h4><ol><li>Checker implementation and failure handling for each signal.</li><li>Exact schema, reason codes and assessment versioning.</li><li>Action-specific sufficiency rules and score meaning/calibration.</li><li>Measured retry/time/cost limits and evaluation thresholds.</li></ol></div></section></div></details><h3>Approved specialist and research experience</h3><p>Any of the five specialists can start a task directly in one saved case. Market Research adapts bounded search, source inspection and known-site exploration to gaps through the shared Model Service. It saves progress and source evidence, reserves usage before paid calls, retains uncertain charges and stops for buyer control, changed requirements or an allowance. Candidate count alone does not establish coverage. Live source quality and prices require a separately authorized pilot.</p>"
    },
    {
      "number": 8,
      "title": "MLOps / LLMOps / Lifecycle Management",
      "informationType": "Lifecycle and release evidence",
      "structure": "Release cycle, artifact groups and retraining trigger statement",
      "purpose": "Show the records and decisions needed to reproduce, compare and revert a release.",
      "blocks": [
        {
          "kind": "takeaway",
          "text": "Every release must be reproducible, comparable and reversible",
          "sourceRefs": [],
          "origin": "08.0"
        },
        {
          "kind": "visual",
          "key": "lifecycle",
          "sourceRefs": [
            "08.1"
          ],
          "origin": "08.1"
        },
        {
          "kind": "release_evidence",
          "headers": [
            "Lifecycle obligation",
            "Record or decision required"
          ],
          "rows": [
            [
              "Version the whole system",
              "Code and dependency locks; schemas; data and split hashes; prompts and retrieval snapshots; model/provider or adapter releases; controller rules and thresholds; deployment configuration."
            ],
            [
              "Reproduce the run",
              "Keep an immutable run manifest with seeds, resource settings and original permitted inputs. Another team member can replay that configuration."
            ],
            [
              "Track experiments and review",
              "Link evidence references, outputs, actions, costs and outcomes to release and case versions. Review missing fields, source changes, errors and quality degradation; preserve reviewer disagreement and correction provenance."
            ],
            [
              "Test a candidate before replacement",
              "Compare with the frozen baseline on clean, revised, conflicting and failure cases. Declare quality, safety, latency and cost tolerances before held-out evaluation; use staged release and demonstrate rollback after a failed gate."
            ]
          ],
          "sourceRefs": [
            "08.1"
          ],
          "origin": "08.2"
        },
        {
          "kind": "subheading",
          "text": "A quality shift triggers diagnosis before retraining",
          "sourceRefs": [],
          "origin": "08.3"
        },
        {
          "kind": "paragraph",
          "text": "The initial Production service keeps a fixed language component. A reviewed quality or distribution shift first triggers checks of data, retrieval, prompts and configuration. SFT/DPO remain separate later post-training/model-specialization work with permitted review data, separate resources and ACC held fixed in model comparisons.",
          "sourceRefs": [
            "08.1"
          ],
          "origin": "08.4"
        },
        {
          "kind": "paragraph",
          "text": "Monitor quality, latency, timeouts, isolation, outbound uncertainty and spend. A breached tolerance stops affected actions, reconciles external effects, preserves incident traces and restores the evaluated baseline.",
          "sourceRefs": [
            "08.1"
          ],
          "origin": "08.5"
        }
      ],
      "html": "<h3 class=\"takeaway\">Every release must be reproducible, comparable and reversible</h3><figure class=\"ia-visual lifecycle\" data-production-visual=\"lifecycle\"><figcaption>Version, evaluate and release</figcaption><ol class=\"release-flow\"><li><h4>Versioned candidate</h4><p>Code · data · prompt / model · configuration</p></li><li><h4>Baseline + fault tests</h4><p>Quality · safety · latency · cost gates</p></li><li><h4>Staged release</h4><p>Limited canary · monitored operation</p></li></ol><p class=\"rollback-loop\">Gate failure or breached tolerance → stop affected actions, investigate and roll back to the evaluated baseline</p><p class=\"figure-note\">The initial Production service keeps a fixed language component. Diagnose data, retrieval, prompt and configuration faults first. SFT and DPO remain separate later post-training/model-specialization work in the capstone, with the inference-time ACC held fixed during model comparisons.</p></figure><p class=\"component-caption\">Lifecycle obligation · Record or decision required</p><div class=\"release-evidence\"><div class=\"open-item \"><h4>Version the whole system</h4><p>Code and dependency locks; schemas; data and split hashes; prompts and retrieval snapshots; model/provider or adapter releases; controller rules and thresholds; deployment configuration.</p></div><div class=\"open-item \"><h4>Reproduce the run</h4><p>Keep an immutable run manifest with seeds, resource settings and original permitted inputs. Another team member can replay that configuration.</p></div><div class=\"open-item \"><h4>Track experiments and review</h4><p>Link evidence references, outputs, actions, costs and outcomes to release and case versions. Review missing fields, source changes, errors and quality degradation; preserve reviewer disagreement and correction provenance.</p></div><div class=\"open-item \"><h4>Test a candidate before replacement</h4><p>Compare with the frozen baseline on clean, revised, conflicting and failure cases. Declare quality, safety, latency and cost tolerances before held-out evaluation; use staged release and demonstrate rollback after a failed gate.</p></div></div><h3>A quality shift triggers diagnosis before retraining</h3><p>The initial Production service keeps a fixed language component. A reviewed quality or distribution shift first triggers checks of data, retrieval, prompts and configuration. SFT/DPO remain separate later post-training/model-specialization work with permitted review data, separate resources and ACC held fixed in model comparisons.</p><p>Monitor quality, latency, timeouts, isolation, outbound uncertainty and spend. A breached tolerance stops affected actions, reconciles external effects, preserves incident traces and restores the evaluated baseline.</p>"
    },
    {
      "number": 9,
      "title": "Monitoring and Evaluation",
      "informationType": "Metrics, evidence, comparators and evaluation safeguards",
      "structure": "Monitoring lenses, evidence ladder, study-number strip, open comparison and numbered principles",
      "purpose": "Distinguish planned measurements from results and compare four policies under shared conditions.",
      "blocks": [
        {
          "kind": "takeaway",
          "text": "Judge the service by usable outcomes, safe recovery and full operating cost",
          "sourceRefs": [],
          "origin": "09.0"
        },
        {
          "kind": "visual",
          "key": "monitoring",
          "sourceRefs": [
            "09.5"
          ],
          "origin": "09.1"
        },
        {
          "kind": "subheading",
          "text": "Authentic cases establish relevance; controlled replay exposes failures",
          "sourceRefs": [],
          "origin": "09.2"
        },
        {
          "kind": "evidence_ladder",
          "headers": [
            "Evidence route",
            "What it can establish"
          ],
          "rows": [
            [
              "Authentic permitted material",
              "Requests, quotations, correspondence and permitted public or official evidence; annotate requirements, commercial conditions, support and final case state."
            ],
            [
              "First milestone",
              "Inspect one shareable request and related quotations/correspondence; confirm category and access, then reproduce the sandbox workflow."
            ],
            [
              "Controlled replay",
              "Inject delayed replies, revisions, duplicate events, timeouts, restarts, interruptions and changed terms."
            ],
            [
              "Conditional live evidence",
              "Only an authorized pilot can support claims about supplier response, realized savings or commercial success; simulation cannot."
            ]
          ],
          "sourceRefs": [
            "09.1",
            "09.2"
          ],
          "origin": "09.3"
        },
        {
          "kind": "study_numbers",
          "text": "40 sourcing episodes · 240 main runs · separately budgeted diagnostics",
          "sourceRefs": [],
          "origin": "09.4"
        },
        {
          "kind": "paragraph",
          "text": "Provisional study: 40 sourcing episodes and 240 main runs, a separate ablation allowance and a conditional authorized pilot of 5–10 requests. Section 11's 12-episode resource screen is a different measurement.",
          "sourceRefs": [
            "09.4",
            "11.3"
          ],
          "origin": "09.5"
        },
        {
          "kind": "comparison",
          "headers": [
            "Comparison",
            "What is being tested"
          ],
          "rows": [
            [
              "A · Fixed sourcing workflow",
              "A strong fixed workflow carrying the same business actions."
            ],
            [
              "B · Strong general agent",
              "Strong prompting, case isolation, version tracking and retrieval."
            ],
            [
              "C · Full refresh",
              "Reconstruct working context and rebuild the comparison from all current permitted evidence after relevant change."
            ],
            [
              "D · Adaptive Context Controller",
              "The same agent and evidence store with adaptive context intervention."
            ]
          ],
          "sourceRefs": [
            "09.3",
            "05.8"
          ],
          "origin": "09.6"
        },
        {
          "kind": "subheading",
          "text": "Match capabilities and budgets to isolate the context policy",
          "sourceRefs": [],
          "origin": "09.8"
        },
        {
          "kind": "paragraph",
          "text": "Also monitor missing values, provenance, input quality, prediction/distribution shifts and reviewed errors across suppliers or categories where interpretation is supported. Missing evidence is not supplier inferiority. Report TTFT and GPU telemetry only when the serving setup exposes them.",
          "sourceRefs": [
            "09.2",
            "09.3",
            "09.4",
            "09.8"
          ],
          "origin": "09.9"
        },
        {
          "kind": "principles",
          "headers": [
            "Evaluation safeguard",
            "Rule"
          ],
          "rows": [
            [
              "Prevent leakage",
              "Keep related requests, suppliers, quotation revisions and message chains together. Exclude future replies from earlier decision-time evidence; hidden labels and oracle state are evaluation-only."
            ],
            [
              "Freeze before testing",
              "Tune only on development cases. Freeze model/tool/evidence access and budgets, repeat stochastic runs and report paired case-level uncertainty."
            ],
            [
              "Declare useful improvement",
              "Before held-out evaluation, set a practical completion-gain target at matched cost or a cost-saving target with an explicit quality tolerance. Set latency, recovery and resource limits from development measurements."
            ],
            [
              "Treat unsafe actions as defects",
              "Unauthorized actions, cross-case leakage and duplicate sends are defects, not acceptable quality trade-offs. No target is claimed as already met."
            ],
            [
              "Publish the full outcome",
              "Report harmful interventions, blocked valid work, incomplete cases and negative or inconclusive results. Retain the strong fixed workflow if adaptation does not improve complete packages or operating effort at comparable quality."
            ]
          ],
          "sourceRefs": [
            "09.3",
            "09.6",
            "09.7"
          ],
          "origin": "09.10"
        },
        {
          "kind": "paragraph",
          "text": "Monitoring also tracks missing values and provenance, input quality, prediction/distribution shifts and reviewed errors across suppliers or categories where the data supports interpretation. Missing evidence does not prove supplier inferiority. Keep language/evidence monitoring distinct from the NLP course experiments. TTFT and GPU telemetry are reported only when the serving setup exposes them.",
          "sourceRefs": [
            "09.5"
          ],
          "origin": "09.11"
        }
      ],
      "html": "<h3 class=\"takeaway\">Judge the service by usable outcomes, safe recovery and full operating cost</h3><figure class=\"ia-visual monitoring\" data-production-visual=\"monitoring\"><figcaption>Monitoring coverage</figcaption><div class=\"monitoring-lenses\"><div class=\"monitor-lens\"><h4>Business / workflow</h4><p class=\"metric-labels\">Usable packages · condition coverage · buyer minutes · incomplete outcomes · cost per successful package</p><p class=\"lens-purpose\">Judge operational usefulness alongside quality.</p></div><div class=\"monitor-lens\"><h4>Language / evidence</h4><p class=\"metric-labels\">Critical-condition accuracy · unsupported conclusions · missing provenance · input quality</p><p class=\"lens-purpose\">Diagnose evidence and interpretation failures separately.</p></div><div class=\"monitor-lens\"><h4>Runtime</h4><p class=\"metric-labels\">p50 / p95 latency · queue time · correct-completion throughput · availability · errors · CPU / memory</p><p class=\"lens-purpose\">Establish the measured operating envelope.</p></div><div class=\"monitor-lens\"><h4>State / actions</h4><p class=\"metric-labels\">Stale or cross-case evidence · version conflicts · duplicate / uncertain sends · retries · recovery time</p><p class=\"lens-purpose\">Contain and investigate unsafe or inconsistent execution.</p></div><div class=\"monitor-lens\"><h4>Change / fairness</h4><p class=\"metric-labels\">Distribution shifts · reviewed error patterns across suppliers / categories</p><p class=\"lens-purpose\">Investigate with supporting data; absence of evidence is not inferiority.</p></div></div><p class=\"figure-note\">These are planned measurements, not dashboard results. Thresholds come from development measurements before held-out evaluation. TTFT and GPU telemetry apply only if the selected serving setup exposes them.</p></figure><h3>Authentic cases establish relevance; controlled replay exposes failures</h3><p class=\"component-caption\">Evidence route · What it can establish</p><ol class=\"evidence-ladder\"><li><h4>Authentic permitted material</h4><p>Requests, quotations, correspondence and permitted public or official evidence; annotate requirements, commercial conditions, support and final case state.</p></li><li><h4>First milestone</h4><p>Inspect one shareable request and related quotations/correspondence; confirm category and access, then reproduce the sandbox workflow.</p></li><li><h4>Controlled replay</h4><p>Inject delayed replies, revisions, duplicate events, timeouts, restarts, interruptions and changed terms.</p></li><li><h4>Conditional live evidence</h4><p>Only an authorized pilot can support claims about supplier response, realized savings or commercial success; simulation cannot.</p></li></ol><p class=\"time-label\">Provisional study design</p><div class=\"study-strip\"><div><strong>40</strong><span>sourcing episodes</span></div><div><strong>240</strong><span>main runs</span></div><div><span>separately budgeted diagnostics</span></div></div><p><strong>Provisional study:</strong> 40 sourcing episodes and 240 main runs, a separate ablation allowance and a conditional authorized pilot of 5–10 requests. Section 11&#x27;s 12-episode resource screen is a different measurement.</p><p class=\"component-caption\">Comparison · What is being tested</p><div class=\"policy-comparison\"><div class=\"open-item \"><h4>A · Fixed sourcing workflow</h4><p>A strong fixed workflow carrying the same business actions.</p></div><div class=\"open-item \"><h4>B · Strong general agent</h4><p>Strong prompting, case isolation, version tracking and retrieval.</p></div><div class=\"open-item \"><h4>C · Full refresh</h4><p>Reconstruct working context and rebuild the comparison from all current permitted evidence after relevant change.</p></div><div class=\"open-item \"><h4>D · Adaptive Context Controller</h4><p>The same agent and evidence store with adaptive context intervention.</p></div></div><h3>Match capabilities and budgets to isolate the context policy</h3><p>Also monitor missing values, provenance, input quality, prediction/distribution shifts and reviewed errors across suppliers or categories where interpretation is supported. Missing evidence is not supplier inferiority. Report TTFT and GPU telemetry only when the serving setup exposes them.</p><p class=\"component-caption\">Evaluation safeguard · Rule</p><ol class=\"evaluation-principles\"><li><h4>Prevent leakage</h4><p>Keep related requests, suppliers, quotation revisions and message chains together. Exclude future replies from earlier decision-time evidence; hidden labels and oracle state are evaluation-only.</p></li><li><h4>Freeze before testing</h4><p>Tune only on development cases. Freeze model/tool/evidence access and budgets, repeat stochastic runs and report paired case-level uncertainty.</p></li><li><h4>Declare useful improvement</h4><p>Before held-out evaluation, set a practical completion-gain target at matched cost or a cost-saving target with an explicit quality tolerance. Set latency, recovery and resource limits from development measurements.</p></li><li><h4>Treat unsafe actions as defects</h4><p>Unauthorized actions, cross-case leakage and duplicate sends are defects, not acceptable quality trade-offs. No target is claimed as already met.</p></li><li><h4>Publish the full outcome</h4><p>Report harmful interventions, blocked valid work, incomplete cases and negative or inconclusive results. Retain the strong fixed workflow if adaptation does not improve complete packages or operating effort at comparable quality.</p></li></ol><p>Monitoring also tracks missing values and provenance, input quality, prediction/distribution shifts and reviewed errors across suppliers or categories where the data supports interpretation. Missing evidence does not prove supplier inferiority. Keep language/evidence monitoring distinct from the NLP course experiments. TTFT and GPU telemetry are reported only when the serving setup exposes them.</p>"
    },
    {
      "number": 10,
      "title": "Security, Privacy and Responsible AI",
      "informationType": "Risks and controls",
      "structure": "Three grouped control layers: protect inputs, support comparison, enforce authority",
      "purpose": "Make controls legible through their purpose rather than a repeated row schema.",
      "blocks": [
        {
          "kind": "takeaway",
          "text": "Authority, evidence and confidentiality constrain every sourcing action",
          "sourceRefs": [],
          "origin": "10.0"
        },
        {
          "kind": "risk_controls",
          "headers": [
            "Risk",
            "Proposed control"
          ],
          "rows": [
            [
              "Unauthorized access or API abuse",
              "Authenticate clients; authorize each case, source and action. Use case-scoped roles, least-privilege credentials, destination allowlists, schema/input validation and rate limits."
            ],
            [
              "Malicious documents, pages or email",
              "Treat external text as untrusted evidence. Isolate document/crawler execution; keep credentials and secrets outside prompts and code."
            ],
            [
              "Personal or commercial data leakage",
              "Encrypt remote transport and redact traces before sharing. Preserve source provenance and permission scope; separate competitors’ offers and agree retention/deletion with the data owner. Public access alone does not settle reuse rights."
            ],
            [
              "Unpermitted training use",
              "Keep buyer corrections separate from model output. Training use requires explicit permission."
            ],
            [
              "Unfair or unsupported supplier conclusions",
              "Apply mandatory qualification gates before preference scoring. Use buyer-defined criteria and weights; expose evidence and assumptions. Review unsupported exclusions and uneven evidence coverage. Model confidence is not supplier quality."
            ],
            [
              "Misleading commercial comparisons",
              "Total Cost of Ownership includes only declared, documented cost categories. Unknown costs stay unknown; multi-criteria comparison makes the buyer’s trade-offs visible."
            ],
            [
              "Actions outside the mandate",
              "Record recipient and follow-up limits. Routine exchanges proceed autonomously within mandate; commitments, exceptions and material changes go to the buyer. Operators control incidents and releases; reviewers assess evidence and errors."
            ]
          ],
          "sourceRefs": [
            "10.1",
            "10.2",
            "10.3",
            "10.4",
            "10.5"
          ],
          "origin": "10.1"
        },
        {
          "kind": "subheading",
          "text": "Technical success does not authorize live use",
          "sourceRefs": [],
          "origin": "10.2"
        },
        {
          "kind": "paragraph",
          "text": "Live use still requires the relevant permissions and governance decisions. The controller may cost as much as rebuilding, and some cases may contain little interference. Report that outcome and retain the strong baseline if there is no useful advantage. A negative experiment does not silently replace the protected context/state research area.",
          "sourceRefs": [
            "10.5",
            "10.6"
          ],
          "origin": "10.3"
        }
      ],
      "html": "<h3 class=\"takeaway\">Authority, evidence and confidentiality constrain every sourcing action</h3><p class=\"component-caption\">Risk · Proposed control</p><div class=\"risk-layer\"><h3>01 · Protect inputs and confidential information</h3><div class=\"risk-items\"><div class=\"open-item \"><h4>Unauthorized access or API abuse</h4><p>Authenticate clients; authorize each case, source and action. Use case-scoped roles, least-privilege credentials, destination allowlists, schema/input validation and rate limits.</p></div><div class=\"open-item \"><h4>Malicious documents, pages or email</h4><p>Treat external text as untrusted evidence. Isolate document/crawler execution; keep credentials and secrets outside prompts and code.</p></div><div class=\"open-item \"><h4>Personal or commercial data leakage</h4><p>Encrypt remote transport and redact traces before sharing. Preserve source provenance and permission scope; separate competitors’ offers and agree retention/deletion with the data owner. Public access alone does not settle reuse rights.</p></div><div class=\"open-item \"><h4>Unpermitted training use</h4><p>Keep buyer corrections separate from model output. Training use requires explicit permission.</p></div></div></div><div class=\"risk-layer\"><h3>02 · Support fair, explainable comparisons</h3><div class=\"risk-items\"><div class=\"open-item \"><h4>Unfair or unsupported supplier conclusions</h4><p>Apply mandatory qualification gates before preference scoring. Use buyer-defined criteria and weights; expose evidence and assumptions. Review unsupported exclusions and uneven evidence coverage. Model confidence is not supplier quality.</p></div><div class=\"open-item \"><h4>Misleading commercial comparisons</h4><p>Total Cost of Ownership includes only declared, documented cost categories. Unknown costs stay unknown; multi-criteria comparison makes the buyer’s trade-offs visible.</p></div></div></div><div class=\"risk-layer\"><h3>03 · Keep actions within authority</h3><div class=\"risk-items\"><div class=\"open-item \"><h4>Actions outside the mandate</h4><p>Record recipient and follow-up limits. Routine exchanges proceed autonomously within mandate; commitments, exceptions and material changes go to the buyer. Operators control incidents and releases; reviewers assess evidence and errors.</p></div></div></div><h3>Technical success does not authorize live use</h3><p>Live use still requires the relevant permissions and governance decisions. The controller may cost as much as rebuilding, and some cases may contain little interference. Report that outcome and retain the strong baseline if there is no useful advantage. A negative experiment does not silently replace the protected context/state research area.</p>"
    },
    {
      "number": 11,
      "title": "Cost and Resource Estimation",
      "informationType": "Planning quantities, cost scope and next gate",
      "structure": "Big planning numbers, separate resource-screen calculation, cost tree and next-milestone statement",
      "purpose": "Prevent confusion between screen calls, study runs and the wider research programme.",
      "blocks": [
        {
          "kind": "takeaway",
          "text": "The initial resource envelope is provisional—and smaller than the full research programme",
          "sourceRefs": [],
          "origin": "11.0"
        },
        {
          "kind": "planning_numbers",
          "headers": [
            "Planning number",
            "Scope and limit"
          ],
          "rows": [
            [
              "110–155 technical hours",
              "Initial build and stated development/evaluation milestones. Learning, data acquisition and added domain review are separate; team allocation is unconfirmed."
            ],
            [
              "USD 400 provisional ceiling",
              "Initial scoped system sized around 240 main runs; neither approved funding, vendor quotation nor a budget for the full research programme."
            ],
            [
              "12 screening episodes",
              "Preliminary call measurement: 3 development cases × 1 setting × 2 methods × 2 repeats."
            ],
            [
              "At most 240 screen calls",
              "12 episodes × 20 actor, control and verification calls. Exhaustion returns an incomplete result; this is not the final task limit."
            ]
          ],
          "sourceRefs": [
            "11.1",
            "11.2",
            "11.3"
          ],
          "origin": "11.1"
        },
        {
          "kind": "subheading",
          "text": "The screen prices model calls only",
          "sourceRefs": [],
          "origin": "11.2"
        },
        {
          "kind": "calculation",
          "text": "Illustrative call: 4,000 input + 500 output tokens. At 240 screen calls: 960,000 input and 120,000 output tokens. Hypothetical USD 1 / USD 4 per million input/output tokens gives USD 1.44; triple rates give USD 4.32. These are sensitivity calculations, not vendor prices or total operating cost.",
          "sourceRefs": [
            "11.1"
          ],
          "origin": "11.3"
        },
        {
          "kind": "paragraph",
          "text": "The 240 screen calls measure preliminary model-call sizing; the 240 main runs evaluate the system. They are different units. Measure three development cases before revising token lengths, call caps and annotation time.",
          "sourceRefs": [
            "11.1",
            "11.2",
            "11.3"
          ],
          "origin": "11.4"
        },
        {
          "kind": "resource_tree",
          "headers": [
            "Resource to price",
            "What the estimate must include"
          ],
          "rows": [
            [
              "Model, APIs and external tools",
              "Input/output tokens plus search/crawler, mailbox and other API charges, recorded by environment and case."
            ],
            [
              "Compute and hosting",
              "Isolated CPU environment, worker uptime and optional GPU time. Capacity and API funding are unconfirmed; no dedicated GPU is assumed."
            ],
            [
              "Storage and data services",
              "Source objects, database, logs and backups; separate offline collection cost from per-task operation."
            ],
            [
              "Tools and people",
              "Python, Git, containers and experiment logs; development, review and operations. Annotation time and team allocation remain unconfirmed."
            ],
            [
              "Studies beyond the screen",
              "Price broader baselines, ablations, reruns and any live pilot separately. Accumulated-knowledge and model-specialization work needs its own reviewed resource plan."
            ]
          ],
          "sourceRefs": [
            "11.1",
            "11.2",
            "11.3"
          ],
          "origin": "11.5"
        },
        {
          "kind": "subheading",
          "text": "Commit resources only after the access and ownership decisions",
          "sourceRefs": [],
          "origin": "11.6"
        },
        {
          "kind": "paragraph",
          "text": "Confirm authentic data and permissions, category, reviewers, mailbox/search access, hosting, model/provider, compute, team allocation and faculty reuse conditions before build or live-pilot commitment. No commercial integration, budget approval or supervision acceptance is assumed.",
          "sourceRefs": [
            "11.4"
          ],
          "origin": "11.7"
        },
        {
          "kind": "next_step",
          "text": "Next milestone: inspect one authentic, shareable request and its quotations or correspondence; confirm the category and source/mailbox access before reproducing the sandbox workflow.",
          "source": "Same first milestone already present in Section 9; no new commitment."
        }
      ],
      "html": "<h3 class=\"takeaway\">The initial resource envelope is provisional—and smaller than the full research programme</h3><p class=\"component-caption\">Planning number · Scope and limit</p><div class=\"initial-envelope\"><div class=\"number-moment\"><h4><strong>110–155</strong><span>technical hours</span></h4><p>Initial build and stated development/evaluation milestones. Learning, data acquisition and added domain review are separate; team allocation is unconfirmed.</p></div><div class=\"number-moment\"><h4><strong>USD 400</strong><span>provisional ceiling</span></h4><p>Initial scoped system sized around 240 main runs; neither approved funding, vendor quotation nor a budget for the full research programme.</p></div></div><p class=\"time-label\">Preliminary resource screen · separate units</p><div class=\"screen-sizing\"><div class=\"number-moment\"><h4><strong>12</strong><span>screening episodes</span></h4><p><strong>Preliminary call measurement:</strong> 3 development cases × 1 setting × 2 methods × 2 repeats.</p></div><div class=\"number-moment\"><h4><strong>At most 240</strong><span>screen calls</span></h4><p>12 episodes × 20 actor, control and verification calls. Exhaustion returns an incomplete result; this is not the final task limit.</p></div></div><h3>The screen prices model calls only</h3><div class=\"calculation\"><p><strong>Illustrative call:</strong> 4,000 input + 500 output tokens. At 240 screen calls: 960,000 input and 120,000 output tokens. Hypothetical USD 1 / USD 4 per million input/output tokens gives USD 1.44; triple rates give USD 4.32. These are sensitivity calculations, not vendor prices or total operating cost.</p></div><p>The 240 screen calls measure preliminary model-call sizing; the 240 main runs evaluate the system. They are different units. Measure three development cases before revising token lengths, call caps and annotation time.</p><p class=\"component-caption\">Resource to price · What the estimate must include</p><div class=\"resource-tree\"><div class=\"cost-branches\"><div class=\"open-item \"><h4>Model, APIs and external tools</h4><p>Input/output tokens plus search/crawler, mailbox and other API charges, recorded by environment and case.</p></div><div class=\"open-item \"><h4>Compute and hosting</h4><p>Isolated CPU environment, worker uptime and optional GPU time. Capacity and API funding are unconfirmed; no dedicated GPU is assumed.</p></div><div class=\"open-item \"><h4>Storage and data services</h4><p>Source objects, database, logs and backups; separate offline collection cost from per-task operation.</p></div><div class=\"open-item \"><h4>Tools and people</h4><p>Python, Git, containers and experiment logs; development, review and operations. Annotation time and team allocation remain unconfirmed.</p></div></div><div class=\"additional-study\"><div class=\"open-item \"><h4>Studies beyond the screen</h4><p>Price broader baselines, ablations, reruns and any live pilot separately. Accumulated-knowledge and model-specialization work needs its own reviewed resource plan.</p></div></div></div><h3>Commit resources only after the access and ownership decisions</h3><p>Confirm authentic data and permissions, category, reviewers, mailbox/search access, hosting, model/provider, compute, team allocation and faculty reuse conditions before build or live-pilot commitment. No commercial integration, budget approval or supervision acceptance is assumed.</p><aside class=\"next_step\"><p><strong>Next milestone:</strong> inspect one authentic, shareable request and its quotations or correspondence; confirm the category and source/mailbox access before reproducing the sandbox workflow.</p></aside>"
    }
  ],
  "references": [
    {
      "kind": "paragraph",
      "text": "Sources"
    },
    {
      "kind": "subheading",
      "text": "References and requirement provenance"
    },
    {
      "kind": "paragraph",
      "text": "Wider research direction: Adaptive Executive Control for LLM Agents Under Context Interference"
    },
    {
      "kind": "paragraph",
      "text": "This assessment extract covers one contribution within the full application. The complete development proposal is available separately."
    },
    {
      "kind": "paragraph",
      "text": "[1] Ledger (2026). Turning Interaction History into Execution State."
    },
    {
      "kind": "link",
      "text": "https://arxiv.org/html/2608.00808v1",
      "href": "https://arxiv.org/html/2608.00808v1"
    },
    {
      "kind": "paragraph",
      "text": "[2] Self-GC (2026). Self-Governing Context for Long-Horizon LLM Agents."
    },
    {
      "kind": "link",
      "text": "https://arxiv.org/html/2607.00692v1",
      "href": "https://arxiv.org/html/2607.00692v1"
    },
    {
      "kind": "paragraph",
      "text": "[3] StateComp: Learning When to Compress History in Long Horizon Agents (2026)."
    },
    {
      "kind": "link",
      "text": "https://arxiv.org/html/2609.27298v1",
      "href": "https://arxiv.org/html/2609.27298v1"
    },
    {
      "kind": "paragraph",
      "text": "[4] CHILL-Harness (2026). Counterfactual Harness Learning."
    },
    {
      "kind": "link",
      "text": "https://arxiv.org/abs/2607.25825v1",
      "href": "https://arxiv.org/abs/2607.25825v1"
    },
    {
      "kind": "paragraph",
      "text": "[5] AdaCoM (2026). Learning Agent-Compatible Context Management."
    },
    {
      "kind": "link",
      "text": "https://arxiv.org/abs/2605.30785v1",
      "href": "https://arxiv.org/abs/2605.30785v1"
    },
    {
      "kind": "paragraph",
      "text": "[6] TheAgentCompany. Consequential workplace tasks and self-hosted environment."
    },
    {
      "kind": "link",
      "text": "https://github.com/TheAgentCompany/TheAgentCompany",
      "href": "https://github.com/TheAgentCompany/TheAgentCompany"
    },
    {
      "kind": "paragraph",
      "text": "[7] SAP Ariba: sourcing assistant (primary source; reviewed 24 September 2026)."
    },
    {
      "kind": "link",
      "text": "https://www.sap.com/uk/use-cases/joule-assistant/sourcing-assistant",
      "href": "https://www.sap.com/uk/use-cases/joule-assistant/sourcing-assistant"
    },
    {
      "kind": "paragraph",
      "text": "[8] Kwon, W., et al. (2023). Efficient Memory Management for Large Language Model Serving with PagedAttention. SOSP 2023. arXiv:2309.06180."
    },
    {
      "kind": "link",
      "text": "https://arxiv.org/abs/2309.06180",
      "href": "https://arxiv.org/abs/2309.06180"
    },
    {
      "kind": "subheading",
      "text": "Requirement source"
    },
    {
      "kind": "paragraph",
      "text": "ai-production-project-proposal-deliverable-lms.md"
    },
    {
      "kind": "link",
      "text": "Saved faculty/LMS brief",
      "href": "https://lms.mbzuai.ac.ae/mod/assign/view.php?id=39975"
    },
    {
      "kind": "paragraph",
      "text": "All 11 saved proposal sections retained. No page limit or mandatory file format is stated in the supplied brief; PDF is the student-requested export."
    },
    {
      "kind": "paragraph",
      "text": "Research boundaries checked against primary methods on 25 September 2026. Dataset/code reuse conditions and reproducibility remain to be confirmed."
    },
    {
      "kind": "subheading",
      "text": "Draft status"
    },
    {
      "kind": "paragraph",
      "text": "The saved faculty brief controls assessment requirements. No live LMS deadline check is implied. Team allocation, resources and any supervision or committee decisions remain unconfirmed."
    },
    {
      "kind": "paragraph",
      "text": "AI assistance: Codex assisted with drafting and figures. Mohammad Abu Jafar must review the proposal and remains responsible for implementation, evidence and citations. Proposed work only; no results, submission or approval are claimed."
    }
  ],
  "accReference": {
    "title": "Adaptive Context Controller · technical reference",
    "status": "Proposed Phase 1 design, not an implemented or validated algorithm. ACC sits inside the AI and context core after assessment and before workflow validation and execution.",
    "purpose": "NLP/retrieval construct current state. Assessment emits source-linked signals for missing, conflicting, stale, ambiguous or unsupported information. ACC selects continue, retrieve/re-ground, reconstruct context, revise the action, clarify, escalate or stop; the workflow validates any resulting action.",
    "sourceBasis": [
      "PROPOSED_BODY.json §7, blocks 2–14",
      "PROJECTS/REVIEWS/SOURCING_ACC_SEMANTIC_RECONCILIATION_2026-10-02/APPROVAL.md",
      "PROJECTS/REVIEWS/SOURCING_IMPLEMENTATION_PROPOSAL_2026-09-27/PROPOSAL_BASELINE.md, ACC control-loop and bounded-assessment paragraphs",
      "PROJECTS/REVIEWS/SOURCING_ACC_INFERENCE_TIME_POSITIONING_2026-10-03/APPROVAL.md"
    ],
    "checks": [
      {
        "name": "01 · Missing information",
        "question": "Is a condition needed for this action absent or unresolved?",
        "inspect": "Compare the action's information needs with current permitted evidence; distinguish omitted context from information absent from the record.",
        "record": "Missing condition, affected action, sources and available retrieval route.",
        "route": "Retrieve/re-ground when available; otherwise clarify or escalate."
      },
      {
        "name": "02 · Conflicting information",
        "question": "Do relevant sources support incompatible claims?",
        "inspect": "Compare the same supplier, item, condition and version; first check units, quantities, validity and changed requirements.",
        "record": "Both claims, sources, versions, unresolved conflict and action effect.",
        "route": "Reconstruct context, preserve the contradiction and reassess."
      },
      {
        "name": "03 · Stale information",
        "question": "Does the action depend on superseded or inapplicable evidence?",
        "inspect": "Check current request/evidence versions, dated prices and validity conditions; date alone does not establish applicability.",
        "record": "Stale claim, current version or replacement, and affected action.",
        "route": "Refresh permitted evidence, rebuild the affected state and reassess."
      },
      {
        "name": "04 · Ambiguous interpretation",
        "question": "Could the evidence support materially different interpretations?",
        "inspect": "Retain source spans and plausible meanings for unresolved requirements, quotation conditions or extraction/matching output.",
        "record": "Ambiguity, affected condition, source support and remaining uncertainty.",
        "route": "Repair from evidence or request targeted clarification."
      },
      {
        "name": "05 · Unsupported proposed action",
        "question": "Does the action follow from current evidence and requirements?",
        "inspect": "Compare the proposal with its required conditions; adequate evidence can still support the wrong action.",
        "record": "Unsupported proposal element, conflicting evidence/rule and required revision.",
        "route": "Revise the action, then reassess before workflow validation."
      }
    ],
    "mechanism": [
      [
        "Record checks",
        "Compare versions, source references, missing fields, validity conditions and rule violations; retain the observation behind each finding."
      ],
      [
        "Semantic assessment",
        "Compare meaning, qualification, ambiguity and action support with cited evidence. Rules, structured model output or both must be selected and evaluated; model judgment is fallible."
      ],
      [
        "Action-specific sufficiency",
        "Judge unresolved conditions against the next action: asking a question and recommending a supplier require different evidence."
      ],
      [
        "Bounded uncertainty",
        "Use observable inputs/outputs; claim calibrated scores only after validation. Set action thresholds and retry/time/cost limits on development cases."
      ]
    ],
    "signals": [
      [
        "Source-evidence status",
        "What a source supports, qualifies, contradicts or leaves unresolved."
      ],
      [
        "Extraction/model uncertainty",
        "Uncertainty in interpretation or action; any score needs defined meaning and validated calibration."
      ],
      [
        "Action-priority heuristic",
        "A scheduling aid kept separate from evidence status and action support."
      ]
    ],
    "contract": [
      [
        "case_version / context_version",
        "Exact case and working state assessed."
      ],
      [
        "proposed_action / evidence_refs",
        "Action plus sources for its required conditions."
      ],
      [
        "findings[]",
        "Type, affected condition, source/version, observed reason and action effect; findings can coexist."
      ],
      [
        "evidence_status / model_uncertainty",
        "Separate source support from interpretation/action uncertainty and calibration status."
      ],
      [
        "context_sufficiency / action_support",
        "Established, unresolved or inadequate for this action, with reasons and sources."
      ],
      [
        "limits / assessment_version",
        "Retry/time/cost state and diagnostic configuration."
      ],
      [
        "intervention / next_step",
        "Chosen response, reason, return point and unresolved conditions; not execution permission."
      ],
      [
        "gate_result / execution_outcome",
        "Workflow checks, action/failure and observations returned to the durable audit record."
      ]
    ],
    "contractNote": "Implementation interface sketch. Exact schema, checker method, scores and thresholds remain to be specified and tested.",
    "policy": [
      [
        "Continue",
        "State and action are adequate.",
        "Send to workflow validation; execute only if current gates pass."
      ],
      [
        "Retrieve / re-ground",
        "Permitted evidence exists outside current state.",
        "Retrieve, rebuild the affected state, reconsider and reassess."
      ],
      [
        "Reconstruct context",
        "State is stale, conflicting or incomplete.",
        "Preserve versions and contradictions, reconstruct, reconsider and reassess."
      ],
      [
        "Revise action",
        "Evidence is sufficient but the action is unsupported.",
        "Revise with that evidence and reassess; validation still follows."
      ],
      [
        "Clarify",
        "A needed fact can be requested within mandate.",
        "Propose a targeted question through workflow validation; store the reply as evidence."
      ],
      [
        "Escalate",
        "A fact, exception or authority decision cannot be resolved.",
        "Return the unresolved condition and evidence to the authorized path."
      ],
      [
        "Stop / incomplete",
        "Uncertainty persists or limits are exhausted.",
        "Stop with an explicit incomplete outcome, unknowns and reason."
      ]
    ],
    "policyNote": "Responses are not a priority order and diagnoses can coexist or be wrong. ACC selects a control response; the durable workflow validates and executes. Freeze policy before held-out tests and measure missed errors, mistaken diagnoses and unnecessary interventions.",
    "example": [
      [
        "Recommend a supplier",
        "Delivery time is unknown.",
        "If delivery is mandatory, preserve the unresolved condition and repair or clarify before recommending."
      ],
      [
        "Ask for delivery time",
        "The same uncertainty remains.",
        "A clarification can proceed only after current case, recipient, mandate and budget validation."
      ]
    ],
    "exampleNote": "Illustrative action-dependent sufficiency. Neither path grants purchase, award or payment authority; commitments remain with the buyer.",
    "invariants": [
      [
        "Reassess changed proposals",
        "Bind a new assessment after context repair or action revision; retain unresolved findings."
      ],
      [
        "Validate at execution",
        "Recheck current version, rules, authority, recipients and budgets immediately before any external action."
      ],
      [
        "Bound the loop",
        "Apply retry, time and cost limits to assessment, repair and reconsideration; reconstruction cannot create a missing fact."
      ],
      [
        "Preserve the audit trail",
        "Keep sources, versions, findings, intervention, gate result, outcome and cost; reconcile uncertain sends before retry."
      ],
      [
        "Evaluate ACC separately",
        "Match starting evidence, model, tools and budget; hide evaluation truth and count missed errors, unnecessary interventions and recovery cost."
      ]
    ],
    "openDecisions": [
      "Checker implementation and failure handling for each signal.",
      "Exact schema, reason codes and assessment versioning.",
      "Action-specific sufficiency rules and score meaning/calibration.",
      "Measured retry/time/cost limits and evaluation thresholds."
    ],
    "framing": {
      "policyQuote": "ACC is not another orchestration framework. It is an adaptive control policy over agent state, using context-quality and uncertainty signals to determine when state intervention is warranted and which recovery mechanism to trigger.",
      "questionQuote": "Can uncertainty and state-quality signals support selective context intervention that preserves long-horizon agent reliability while reducing unnecessary re-grounding and inference cost?",
      "context": [
        [
          "Position",
          "Inside AI/context core after assessment and before workflow validation/execution. NLP/retrieval construct state; runtime executes; SFT/DPO are later work."
        ],
        [
          "Observe",
          "Reassess at relevant events and before actions using uncertainty, contradiction, staleness, evidence support and state divergence."
        ],
        [
          "Compare",
          "Reconcile working context with current permitted case, requirement and evidence versions; hidden evaluation truth stays outside runtime."
        ],
        [
          "Intervene",
          "Act only when policy warrants it, choose a recovery response and reassess; count missed errors and unnecessary interventions."
        ],
        [
          "Measure",
          "Report reliability with intervention rate, tokens, latency and full cost. Reduced re-grounding and inference cost remain hypotheses."
        ]
      ]
    }
  },
  "projectAccHtml": "<section class=\"implementation-acc-reference\" aria-labelledby=\"implementation-acc-heading\"><h3 id=\"implementation-acc-heading\" tabindex=\"-1\">Adaptive Context Controller · Phase 1</h3><div class=\"acc-reference\"><header class=\"acc-reference-lead\"><p class=\"acc-kicker\">System architecture · Phase 1 control component</p><h4>Adaptive Context Controller</h4><p>NLP and retrieval understand evidence and construct current state. The uncertainty assessment produces a reasoned, source-linked set of signals for missing, conflicting, stale, ambiguous or unsupported information. The ACC uses those signals to decide whether to continue, retrieve or re-ground, reconstruct context, revise the action, clarify, escalate or stop. The workflow validates the resulting action immediately before execution.</p><p class=\"acc-reference-status\">Proposed Phase 1 design reference. ACC is an inference-time agentic control component within the AI and context core, between context/state assessment and execution. This explains the approved responsibilities and interface sketch; it does not claim an implemented or validated algorithm.</p></header><aside class=\"acc-framing\"><div><p class=\"acc-frame-label\">Technical position</p><blockquote>“ACC is not another orchestration framework. It is an adaptive control policy over agent state, using context-quality and uncertainty signals to determine when state intervention is warranted and which recovery mechanism to trigger.”</blockquote></div><div><p class=\"acc-frame-label\">Research question</p><blockquote>“Can uncertainty and state-quality signals support selective context intervention that preserves long-horizon agent reliability while reducing unnecessary re-grounding and inference cost?”</blockquote></div></aside><section class=\"acc-at-glance\" aria-label=\"ACC operating logic\"><h4>One control decision, five responsibilities</h4><dl class=\"acc-reference-pairs acc-context\"><div><dt>Position in the system</dt><dd>ACC sits within the AI and context core after context/state assessment and before workflow validation and agent execution. NLP/retrieval construct state; the runtime executes. SFT/DPO are separate later post-training work.</dd></div><div><dt>Monitor context reliability</dt><dd>Continuously reassess throughout the case at relevant events and before proposed actions. Use uncertainty, contradiction, staleness, evidence support and state divergence.</dd></div><div><dt>Interpret state divergence</dt><dd>Compare working context with the current permitted case, requirement and evidence versions. Hidden evaluation truth stays outside runtime.</dd></div><div><dt>Intervene selectively</dt><dd>Intervene only when the declared policy judges it needed; choose the appropriate recovery action and reassess. Count both unnecessary interventions and missed errors.</dd></div><div><dt>Measure the trade-off</dt><dd>Report reliability alongside intervention frequency, total tokens, latency and full operating cost, including assessment and recovery. Reduced re-grounding and inference cost are hypotheses to test.</dd></div></dl></section><section id=\"implementation-acc-loop\"><div class=\"acc-diagram-opening\"><h4>01 · Assess, intervene, validate, learn</h4><figure class=\"ia-visual acc\" data-implementation-acc-visual=\"acc\"><figcaption>ACC is inside the AI and context core; execution authority stays with the workflow</figcaption><svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 600 748\" role=\"img\" aria-labelledby=\"adaptive-context-controller-title adaptive-context-controller-desc\" class=\"formal-architecture\"><title id=\"implementation-adaptive-context-controller-title\">Adaptive Context Controller</title><desc id=\"implementation-adaptive-context-controller-desc\">Phase 1 ACC control loop. NLP and retrieval understand evidence and construct current state; a specialist proposes an action; explicit context/state assessment produces missing, conflicting, stale, ambiguous or unsupported signals. The ACC is the inference-time agentic control component between assessment and execution. It chooses continue, retrieve or re-ground, reconstruct context, revise the action, clarify, escalate or stop. Workflow validation retains execution authority; observations update the case and audit record.</desc><text x=\"24\" y=\"22\" font-family=\"Inter, sans-serif\" font-size=\"11\" font-weight=\"600\" fill=\"#56635c\" text-anchor=\"start\">STATE CONSTRUCTION</text><rect x=\"24\" y=\"38\" width=\"168\" height=\"72\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"37\" y=\"60\" font-family=\"Inter, sans-serif\" font-size=\"12.5\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Versioned case</text><text x=\"37\" y=\"80.25\" font-family=\"Inter, sans-serif\" font-size=\"10.5\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Current permitted evidence</text><rect x=\"216\" y=\"38\" width=\"168\" height=\"72\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"229\" y=\"60\" font-family=\"Inter, sans-serif\" font-size=\"12.5\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Context builder</text><text x=\"229\" y=\"80.25\" font-family=\"Inter, sans-serif\" font-size=\"10.5\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">NLP + retrieval construct</text><text x=\"229\" y=\"93.06\" font-family=\"Inter, sans-serif\" font-size=\"10.5\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">state</text><rect x=\"408\" y=\"38\" width=\"168\" height=\"72\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"421\" y=\"60\" font-family=\"Inter, sans-serif\" font-size=\"12.5\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Specialist proposal</text><text x=\"421\" y=\"80.25\" font-family=\"Inter, sans-serif\" font-size=\"10.5\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Action + supporting</text><text x=\"421\" y=\"93.06\" font-family=\"Inter, sans-serif\" font-size=\"10.5\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">evidence</text><polyline points=\"192,74 216,74\" fill=\"none\" stroke=\"#245168\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"216.00,74.00 210.00,71.30 210.00,76.70\" fill=\"#245168\"/><polyline points=\"384,74 408,74\" fill=\"none\" stroke=\"#245168\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"408.00,74.00 402.00,71.30 402.00,76.70\" fill=\"#245168\"/><text x=\"24\" y=\"146\" font-family=\"Inter, sans-serif\" font-size=\"11\" font-weight=\"600\" fill=\"#56635c\" text-anchor=\"start\">ASSESSMENT AND INFERENCE-TIME CONTROL</text><rect x=\"24\" y=\"162\" width=\"258\" height=\"104\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"37\" y=\"184\" font-family=\"Inter, sans-serif\" font-size=\"13\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Context / state assessment</text><text x=\"37\" y=\"204.86\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Missing · conflicting · stale · ambiguous ·</text><text x=\"37\" y=\"217.548\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">unsupported</text><text x=\"37\" y=\"230.236\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Source status stays separate from model</text><text x=\"37\" y=\"242.92399999999998\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">uncertainty</text><rect x=\"318\" y=\"162\" width=\"258\" height=\"104\" rx=\"5\" fill=\"#fffefa\" stroke=\"#963d1d\" stroke-width=\"1.2\"/><text x=\"331\" y=\"184\" font-family=\"Inter, sans-serif\" font-size=\"13\" font-weight=\"600\" fill=\"#963d1d\" text-anchor=\"start\">Adaptive Context Controller</text><text x=\"331\" y=\"204.86\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Selects continue, repair, revise, clarify,</text><text x=\"331\" y=\"217.548\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">escalate or stop</text><polyline points=\"282,214 318,214\" fill=\"none\" stroke=\"#963d1d\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"318.00,214.00 312.00,211.30 312.00,216.70\" fill=\"#963d1d\"/><rect x=\"275.166015625\" y=\"187\" width=\"49.66796875\" height=\"17\" rx=\"0\" fill=\"#fffefa\" stroke=\"#fffefa\" stroke-width=\"1\"/><text x=\"300\" y=\"198\" font-family=\"Inter, sans-serif\" font-size=\"12\" font-weight=\"400\" fill=\"#56635c\" text-anchor=\"middle\">signals</text><text x=\"24\" y=\"302\" font-family=\"Inter, sans-serif\" font-size=\"11\" font-weight=\"600\" fill=\"#56635c\" text-anchor=\"start\">CONTROL RESPONSE</text><rect x=\"24\" y=\"320\" width=\"168\" height=\"62\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"37\" y=\"342\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Continue</text><text x=\"37\" y=\"361.274\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Send to validation</text><rect x=\"208\" y=\"320\" width=\"168\" height=\"62\" rx=\"5\" fill=\"#fffefa\" stroke=\"#963d1d\" stroke-width=\"1.2\"/><text x=\"221\" y=\"342\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#963d1d\" text-anchor=\"start\">Retrieve / re-ground</text><text x=\"221\" y=\"361.274\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Restore relevant evidence</text><rect x=\"392\" y=\"320\" width=\"168\" height=\"62\" rx=\"5\" fill=\"#fffefa\" stroke=\"#963d1d\" stroke-width=\"1.2\"/><text x=\"405\" y=\"342\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#963d1d\" text-anchor=\"start\">Reconstruct</text><text x=\"405\" y=\"361.274\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Repair stale or conflicting state</text><rect x=\"24\" y=\"396\" width=\"168\" height=\"62\" rx=\"5\" fill=\"#fffefa\" stroke=\"#963d1d\" stroke-width=\"1.2\"/><text x=\"37\" y=\"418\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#963d1d\" text-anchor=\"start\">Revise</text><text x=\"37\" y=\"437.274\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Correct unsupported action</text><rect x=\"208\" y=\"396\" width=\"168\" height=\"62\" rx=\"5\" fill=\"#fffefa\" stroke=\"#963d1d\" stroke-width=\"1.2\"/><text x=\"221\" y=\"418\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#963d1d\" text-anchor=\"start\">Clarify / escalate</text><text x=\"221\" y=\"437.274\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Resolve absent fact or authority</text><rect x=\"392\" y=\"396\" width=\"168\" height=\"62\" rx=\"5\" fill=\"#fffefa\" stroke=\"#963d1d\" stroke-width=\"1.2\"/><text x=\"405\" y=\"418\" font-family=\"Inter, sans-serif\" font-size=\"11.7\" font-weight=\"600\" fill=\"#963d1d\" text-anchor=\"start\">Stop / incomplete</text><text x=\"405\" y=\"437.274\" font-family=\"Inter, sans-serif\" font-size=\"9.3\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Record unresolved outcome</text><polyline points=\"447,266 447,294 116,294 116,320\" fill=\"none\" stroke=\"#963d1d\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><text x=\"24\" y=\"498\" font-family=\"Inter, sans-serif\" font-size=\"11\" font-weight=\"600\" fill=\"#56635c\" text-anchor=\"start\">EXECUTION GATE AND FEEDBACK</text><rect x=\"24\" y=\"514\" width=\"258\" height=\"82\" rx=\"5\" fill=\"#fffefa\" stroke=\"#963d1d\" stroke-width=\"1.2\"/><text x=\"37\" y=\"536\" font-family=\"Inter, sans-serif\" font-size=\"13\" font-weight=\"600\" fill=\"#963d1d\" text-anchor=\"start\">Workflow validation</text><text x=\"37\" y=\"556.86\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Current version · rules · authority · recipients ·</text><text x=\"37\" y=\"569.548\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">budgets</text><rect x=\"318\" y=\"514\" width=\"258\" height=\"82\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"331\" y=\"536\" font-family=\"Inter, sans-serif\" font-size=\"13\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Permitted execution</text><text x=\"331\" y=\"556.86\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Routine action within buyer mandate</text><polyline points=\"282,555 318,555\" fill=\"none\" stroke=\"#963d1d\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"318.00,555.00 312.00,552.30 312.00,557.70\" fill=\"#963d1d\"/><rect x=\"24\" y=\"642\" width=\"552\" height=\"72\" rx=\"5\" fill=\"#f4f7f3\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"37\" y=\"664\" font-family=\"Inter, sans-serif\" font-size=\"13\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Case + audit update</text><text x=\"37\" y=\"684.86\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Evidence, findings, intervention, gate result, action outcome and operating cost</text><polyline points=\"447,596 447,642\" fill=\"none\" stroke=\"#245168\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"447.00,642.00 449.70,636.00 444.30,636.00\" fill=\"#245168\"/><polyline points=\"24,678 8,678 8,74 24,74\" fill=\"none\" stroke=\"#245168\" stroke-width=\"1.2\" stroke-linejoin=\"round\" stroke-dasharray=\"5 4\"/><polygon points=\"24.00,74.00 18.00,71.30 18.00,76.70\" fill=\"#245168\"/><text x=\"24\" y=\"742\" font-family=\"Inter, sans-serif\" font-size=\"11\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">The workflow retains execution authority; the buyer retains commercial commitments.</text></svg><p class=\"figure-note\">Solid paths move a supported proposal forward. Copper branches are conditional interventions. Dashed paths return repaired state or recorded outcomes.</p></figure></div><p class=\"figure-note\">Phase 1 control design. Assessment signals drive inference-time ACC responses before workflow execution. ACC is separate from NLP, inference and runtime. Interventions return to the specialist and assessment; outward clarification requires workflow validation. The buyer retains purchase, award and payment authority.</p><p class=\"figure-note\">Assess source-evidence status, extraction/model uncertainty and action-priority heuristics separately. Use observable inputs and outputs; calibration requires validation. Freeze action-specific thresholds and retry/time/cost limits on development cases before held-out testing.</p></section><section id=\"implementation-acc-assessor\"><div class=\"acc-diagram-opening\"><h4>02 · Five checks produce one source-linked assessment</h4><div class=\"acc-assessment-layout\"><figure class=\"ia-visual assessor\" data-implementation-acc-visual=\"assessor\"><figcaption>What the assessor receives and records</figcaption><svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 600 548\" role=\"img\" aria-labelledby=\"uncertainty-assessment-title uncertainty-assessment-desc\" class=\"formal-architecture\"><title id=\"implementation-uncertainty-assessment-title\">Uncertainty Assessment</title><desc id=\"implementation-uncertainty-assessment-desc\">NLP and retrieval construct current state from the case and permitted evidence. The context/state assessor inspects that state, a specialist action proposal and the conditions needed for the action. Five diagnostic dimensions identify missing, conflicting, stale, ambiguous or unsupported information. Findings preserve source references and versions and distinguish evidence status, model uncertainty and action impact. The ACC selects an inference-time response; workflow gates retain execution authority.</desc><text x=\"24\" y=\"20\" font-family=\"Inter, sans-serif\" font-size=\"11\" font-weight=\"600\" fill=\"#56635c\" text-anchor=\"start\">THREE INPUTS</text><rect x=\"24\" y=\"36\" width=\"168\" height=\"70\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"37\" y=\"58\" font-family=\"Inter, sans-serif\" font-size=\"12\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Case + context</text><text x=\"37\" y=\"77.64\" font-family=\"Inter, sans-serif\" font-size=\"9.8\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Versions, evidence and</text><text x=\"37\" y=\"89.596\" font-family=\"Inter, sans-serif\" font-size=\"9.8\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">sources</text><rect x=\"216\" y=\"36\" width=\"168\" height=\"70\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"229\" y=\"58\" font-family=\"Inter, sans-serif\" font-size=\"12\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Proposed action</text><text x=\"229\" y=\"77.64\" font-family=\"Inter, sans-serif\" font-size=\"9.8\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Specialist output + support</text><rect x=\"408\" y=\"36\" width=\"168\" height=\"70\" rx=\"5\" fill=\"#fffefa\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"421\" y=\"58\" font-family=\"Inter, sans-serif\" font-size=\"12\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Action requirements</text><text x=\"421\" y=\"77.64\" font-family=\"Inter, sans-serif\" font-size=\"9.8\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Conditions for this step</text><polyline points=\"108,106 108,140 300,140\" fill=\"none\" stroke=\"#245168\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polyline points=\"300,106 300,140 300,140\" fill=\"none\" stroke=\"#245168\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polyline points=\"492,106 492,140 300,140\" fill=\"none\" stroke=\"#245168\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polyline points=\"300,140 300,170\" fill=\"none\" stroke=\"#245168\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"300.00,170.00 302.70,164.00 297.30,164.00\" fill=\"#245168\"/><text x=\"24\" y=\"166\" font-family=\"Inter, sans-serif\" font-size=\"11\" font-weight=\"600\" fill=\"#56635c\" text-anchor=\"start\">ONE ASSESSMENT</text><rect x=\"24\" y=\"184\" width=\"552\" height=\"92\" rx=\"5\" fill=\"#f4f7f3\" stroke=\"#c5d0c9\" stroke-width=\"1\"/><text x=\"37\" y=\"206\" font-family=\"Inter, sans-serif\" font-size=\"13.5\" font-weight=\"600\" fill=\"#0d5147\" text-anchor=\"start\">Context / state assessment</text><text x=\"37\" y=\"227.47\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Checks what is missing, conflicting, stale, ambiguous or unsupported for this proposed action. Findings</text><text x=\"37\" y=\"240.158\" font-family=\"Inter, sans-serif\" font-size=\"10.4\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">retain sources and versions.</text><polyline points=\"300,276 300,316\" fill=\"none\" stroke=\"#245168\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"300.00,316.00 302.70,310.00 297.30,310.00\" fill=\"#245168\"/><rect x=\"231.40234375\" y=\"291\" width=\"137.1953125\" height=\"17\" rx=\"0\" fill=\"#fffefa\" stroke=\"#fffefa\" stroke-width=\"1\"/><text x=\"300\" y=\"302\" font-family=\"Inter, sans-serif\" font-size=\"12\" font-weight=\"400\" fill=\"#56635c\" text-anchor=\"middle\">source-linked findings</text><text x=\"24\" y=\"312\" font-family=\"Inter, sans-serif\" font-size=\"11\" font-weight=\"600\" fill=\"#56635c\" text-anchor=\"start\">ONE EXPLICIT RECORD</text><rect x=\"24\" y=\"330\" width=\"552\" height=\"118\" rx=\"5\" fill=\"#fffefa\" stroke=\"#963d1d\" stroke-width=\"1.2\"/><text x=\"37\" y=\"352\" font-family=\"Inter, sans-serif\" font-size=\"13.5\" font-weight=\"600\" fill=\"#963d1d\" text-anchor=\"start\">Assessment record → ACC</text><text x=\"37\" y=\"373.47\" font-family=\"Inter, sans-serif\" font-size=\"10.2\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Case / context / action binding</text><text x=\"37\" y=\"385.91400000000004\" font-family=\"Inter, sans-serif\" font-size=\"10.2\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Finding type + observed reason + evidence references</text><text x=\"37\" y=\"398.35800000000006\" font-family=\"Inter, sans-serif\" font-size=\"10.2\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Context sufficiency + action support</text><text x=\"37\" y=\"410.8020000000001\" font-family=\"Inter, sans-serif\" font-size=\"10.2\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Source-evidence status + separate model uncertainty + action priority</text><polyline points=\"300,448 300,484\" fill=\"none\" stroke=\"#963d1d\" stroke-width=\"1.2\" stroke-linejoin=\"round\"/><polygon points=\"300.00,484.00 302.70,478.00 297.30,478.00\" fill=\"#963d1d\"/><rect x=\"128\" y=\"484\" width=\"344\" height=\"52\" rx=\"5\" fill=\"#fffefa\" stroke=\"#963d1d\" stroke-width=\"1.2\"/><text x=\"141\" y=\"506\" font-family=\"Inter, sans-serif\" font-size=\"12.2\" font-weight=\"600\" fill=\"#963d1d\" text-anchor=\"start\">ACC selects the next control response</text><text x=\"141\" y=\"525.884\" font-family=\"Inter, sans-serif\" font-size=\"9.8\" font-weight=\"400\" fill=\"#303e37\" text-anchor=\"start\">Workflow validation still decides whether execution is permitted</text></svg></figure></div><ol class=\"acc-check-list\"><li><h5>01 · Missing information</h5><p class=\"acc-check-question\">Is a condition needed for this action absent or unresolved?</p><dl><div><dt>Inspect</dt><dd>Compare the action’s information needs with the selected context and current permitted case evidence. Distinguish evidence omitted from working context from a fact that is unavailable in the permitted record.</dd></div><div><dt>Record</dt><dd>Name the missing condition, affected action and relevant source references; record whether a permitted retrieval route exists.</dd></div><div><dt>Route</dt><dd>Available elsewhere in the case → repair context. Genuinely unavailable → propose clarification or escalation.</dd></div></dl></li><li><h5>02 · Conflicting information</h5><p class=\"acc-check-question\">Do relevant sources support incompatible claims?</p><dl><div><dt>Inspect</dt><dd>Compare claims about the same supplier, item, commercial condition and applicable version. Check whether differences reflect different units, quantities, validity periods or changed requirements before treating them as contradictions.</dd></div><div><dt>Record</dt><dd>Keep both claims, their source references and versions, the unresolved conflict and its effect on the action. A conflict is not resolved merely because one interpretation sounds more confident.</dd></div><div><dt>Route</dt><dd>Retrieve or reconstruct context; preserve unresolved contradictions and reassess.</dd></div></dl></li><li><h5>03 · Stale information</h5><p class=\"acc-check-question\">Does the proposed action depend on superseded or inapplicable evidence?</p><dl><div><dt>Inspect</dt><dd>Check the current request and evidence versions, dated prices and explicit validity conditions. A newer document may change a condition; date alone does not establish the applicable commercial truth.</dd></div><div><dt>Record</dt><dd>Identify the stale claim, current version or known replacement, and what comparison or proposed action must be reconsidered.</dd></div><div><dt>Route</dt><dd>Refresh current permitted evidence, rebuild the affected context and reassess.</dd></div></dl></li><li><h5>04 · Ambiguous interpretation</h5><p class=\"acc-check-question\">Could the request or evidence support materially different interpretations?</p><dl><div><dt>Inspect</dt><dd>Inspect unresolved meaning in requirements, quotation conditions or extraction/matching output—for example, whether a condition qualifies the offered quantity or delivery terms. Retain the supporting source spans and plausible alternatives.</dd></div><div><dt>Record</dt><dd>Describe the ambiguity, affected field or condition, source support and remaining interpretation uncertainty.</dd></div><div><dt>Route</dt><dd>Use available evidence to repair the interpretation; request targeted clarification when the needed distinction cannot be established.</dd></div></dl></li><li><h5>05 · Unsupported proposed action</h5><p class=\"acc-check-question\">Does the action follow from the evidence and current requirements?</p><dl><div><dt>Inspect</dt><dd>Compare the proposed recommendation or communication with the conditions it relies on. Evidence may be adequate while the agent still proposes an unsupported conclusion or omits a mandatory condition.</dd></div><div><dt>Record</dt><dd>Identify the unsupported part of the proposal, the evidence or rule it conflicts with, and the revision needed.</dd></div><div><dt>Route</dt><dd>Revise the action, then run the assessment again. Workflow authority checks still follow.</dd></div></dl></li></ol></div><div class=\"acc-assessment-method\"><div><h5>How the assessment is produced</h5><dl class=\"acc-reference-pairs\"><div><dt>Record and consistency checks</dt><dd>Versions, source references, known missing fields, explicit validity conditions and rule violations can be checked against the case record. Record the actual observation behind each finding.</dd></div><div><dt>Semantic assessment</dt><dd>NLP and retrieval understand source content and construct current state. Meaning, qualification, ambiguity and action support require comparison with cited evidence. The exact checker—rules, structured model output, or a combination—must be selected and evaluated; a language-model judgment is a fallible diagnostic.</dd></div><div><dt>Action-specific sufficiency</dt><dd>Judge unresolved issues against the next action. The information needed to ask a supplier a question differs from the information needed to recommend a supplier.</dd></div><div><dt>Bounded uncertainty</dt><dd>Use observable evidence, inputs and outputs. Keep scores uncalibrated unless validation supports calibration; set action-specific decision thresholds and retry/time/cost limits on development cases before testing.</dd></div></dl></div><div><h5>Keep three signals distinct</h5><dl class=\"acc-reference-pairs\"><div><dt>Source-evidence status</dt><dd>What the source supports, qualifies, contradicts or leaves unresolved. A supplier statement remains a supplier statement until its support is established.</dd></div><div><dt>Extraction/model uncertainty</dt><dd>Uncertainty about interpretation or the proposed action. A numerical score is optional; its meaning and calibration must be validated.</dd></div><div><dt>Action-priority heuristic</dt><dd>A scheduling or prioritization aid. Keep it separate from evidence status and from the assessment of action support.</dd></div></dl></div></div></section><section id=\"implementation-acc-contract\"><h4>03 · The handoff keeps evidence, uncertainty and authority separate</h4><p class=\"acc-section-intro\">Interface sketch: these field names organize the approved information contract for implementation planning. The exact schema, checker method, scores and thresholds remain to be specified and tested.</p><dl class=\"acc-reference-pairs acc-contract\"><div><dt>case_version / context_version</dt><dd>Bind the assessment to the exact case state and working context it inspected.</dd></div><div><dt>proposed_action / evidence_refs</dt><dd>Identify the proposed action and the sources supporting its required conditions.</dd></div><div><dt>findings[]</dt><dd>For each finding: diagnostic type, affected condition, source references, versions, observed reason and effect on this action. Several finding types may coexist.</dd></div><div><dt>evidence_status / model_uncertainty</dt><dd>Keep source status and interpretation/action uncertainty separate. If a score is present, retain its meaning and calibration status.</dd></div><div><dt>context_sufficiency / action_support</dt><dd>Record whether each is established, unresolved or inadequate for this action; include the explanation and source references.</dd></div><div><dt>limits / assessment_version</dt><dd>Carry the relevant retry/time/cost state and the version of the diagnostic configuration used.</dd></div><div><dt>intervention / next_step</dt><dd>The ACC records its chosen response, reason, return point and any unresolved conditions. This is distinct from permission to execute.</dd></div><div><dt>gate_result / execution_outcome</dt><dd>The workflow records its checks and any resulting action or failure; observations return to the case record and audit history.</dd></div></dl></section><section id=\"implementation-acc-policy\"><h4>04 · The finding determines the recovery route</h4><div class=\"acc-policy-grid\"><article class=\"acc-policy-entry\"><h5>Continue</h5><p><strong>Trigger</strong> Context and action are adequate for the next step.</p><p><strong>Response</strong> Send the proposal to deterministic workflow validation. Execute only if its current checks pass.</p></article><article class=\"acc-policy-entry\"><h5>Retrieve / re-ground</h5><p><strong>Trigger</strong> Relevant permitted evidence exists but is absent from the constructed state.</p><p><strong>Response</strong> Retrieve the evidence, rebuild the affected state, ask the specialist to reconsider and reassess.</p></article><article class=\"acc-policy-entry\"><h5>Reconstruct context</h5><p><strong>Trigger</strong> The constructed context is stale, conflicting or structurally incomplete.</p><p><strong>Response</strong> Reconstruct the affected context while preserving source versions and unresolved contradictions; then reconsider and reassess.</p></article><article class=\"acc-policy-entry\"><h5>Revise action</h5><p><strong>Trigger</strong> The available evidence is sufficient, but the proposed action is unsupported.</p><p><strong>Response</strong> Ask the specialist to revise using that evidence. Reassess the new proposal; revision never bypasses workflow validation.</p></article><article class=\"acc-policy-entry\"><h5>Clarify</h5><p><strong>Trigger</strong> A needed fact can be requested within the buyer mandate.</p><p><strong>Response</strong> Propose a targeted question. The outward action still goes through workflow validation; return the response as new case evidence.</p></article><article class=\"acc-policy-entry\"><h5>Escalate</h5><p><strong>Trigger</strong> A needed fact, exception or authority decision cannot be resolved autonomously.</p><p><strong>Response</strong> Return the unresolved condition and supporting evidence to the authorized person or operating path.</p></article><article class=\"acc-policy-entry\"><h5>Stop / incomplete</h5><p><strong>Trigger</strong> Uncertainty remains unresolved or retry/time/cost limits are exhausted.</p><p><strong>Response</strong> Stop or return an explicitly incomplete outcome. Record what remains unknown and the reason for stopping.</p></article></div><p class=\"figure-note\">These are inference-time control responses, not a priority order or a claim that diagnoses are mutually exclusive. Context and action problems can coexist. ACC is not NLP, the inference engine or the agent runtime; the durable workflow validates and executes. Freeze the selected policy before held-out tests and measure mistaken diagnoses, missed errors and unnecessary interventions.</p><div class=\"acc-example-block\"><h5>Same unknown fact, different permitted action</h5><div><article class=\"acc-example\"><h5>Recommend a supplier</h5><p>Delivery time is unknown.</p><p>A supported recommendation may be blocked if delivery is a required condition. Preserve the unresolved condition; repair or clarify before recommending.</p></article><article class=\"acc-example\"><h5>Ask for delivery time</h5><p>The same delivery-time uncertainty remains.</p><p>A targeted clarification email may be supported. Validate the current case, permitted recipient, mandate and remaining budget before sending.</p></article></div><p class=\"figure-note\">Illustrative walkthrough of the existing proposal example. Neither outcome grants purchase, award or payment authority; commercial commitments remain with the buyer.</p></div></section><section id=\"implementation-acc-build\"><h4>05 · Build and evaluation guardrails</h4><dl class=\"acc-reference-pairs acc-invariants\"><div><dt>Reassess every changed proposal</dt><dd>After context repair or action revision, bind a fresh assessment to the resulting case/context/action state. Preserve unresolved findings rather than dropping them from the record.</dd></div><div><dt>Validate at the point of execution</dt><dd>Check current case version, mandatory rules, authority, recipients and remaining budgets immediately before an external action. An earlier ACC pass is insufficient after relevant state changes.</dd></div><div><dt>Bound the feedback loop</dt><dd>Declared retry, time and cost limits apply to assessment, repair and reconsideration. Repeated reconstruction cannot manufacture a missing fact.</dd></div><div><dt>Preserve the audit trail</dt><dd>Keep source references, case/context versions, findings, chosen intervention, gate result, action outcome and operating cost. Reconcile an uncertain external send before retrying.</dd></div><div><dt>Evaluate the controller separately</dt><dd>Use the same starting evidence, model, tools and total budget for matched variants. Keep hidden evaluation truth outside runtime; count missed errors, unnecessary interventions and recovery cost.</dd></div></dl><div class=\"acc-open-decisions\"><h5>Specify before held-out testing</h5><ol><li>Diagnostic implementation and failure handling for each check.</li><li>Exact schema, reason-code vocabulary and assessment versioning.</li><li>Action-specific sufficiency rules and any uncertainty score interpretation/calibration.</li><li>Measured retry/time/cost limits and independently declared evaluation thresholds.</li></ol></div></section></div></section>",
  "formalFigures": {
    "architecture": {
      "labels": [
        "USER AND AUTHORITY",
        "Buyer workspace",
        "Request · evidence · comparable offers",
        "Human authority",
        "Buyer retains commitments",
        "case",
        "Case API + document uploads",
        "Permissions · validation · case/version",
        "validated case + events",
        "Durable workflow / worker",
        "One workflow owns each supplier thread · handoffs · waiting · bounded retries",
        "Sourcing Brief Agent",
        "Buyer brief + market request",
        "Market Research Agent",
        "Discovery + evidence",
        "Qualification Agent",
        "Mandatory conditions",
        "Outreach & Negotiation",
        "Agent",
        "RFQs · replies · bounded",
        "negotiation",
        "Commercial Comparison",
        "Agent",
        "Supported decision package",
        "Shared case state and authority; the five roles are coordinated responsibilities, not a fixed one-way sequence.",
        "inference + context",
        "permitted tool actions",
        "AI and context core",
        "Shared inference adapter · model API or local engine",
        "NLP + retrieval understand evidence and construct",
        "state",
        "Context/state assessment → Adaptive Context",
        "Controller",
        "Inference-time control before workflow execution",
        "Signals: missing · conflicting · stale · ambiguous ·",
        "unsupported",
        "Controlled external interfaces",
        "Authority + recipients + budgets → outbound",
        "intent / outbox",
        "Permitted search / crawler adapter ↔",
        "supplier / catalog sources",
        "Mailbox adapter ↔ supplier RFQs, replies and",
        "revised offers",
        "versioned reads · observations · action outcomes",
        "Durable session state + persistent evidence",
        "Case / requirement versions · immutable source files · supplier / claim / quotation records · dated",
        "prices · action / event ledger",
        "traces and copied test inputs",
        "Separate offline evaluator",
        "Labels · true state · paired replay outcomes — hidden truth never enters runtime"
      ],
      "nodeFitChecks": [
        {
          "node": "Buyer workspace",
          "bottom": 83.08,
          "limit": 100,
          "fits": true
        },
        {
          "node": "Human authority",
          "bottom": 81.86,
          "limit": 100,
          "fits": true
        },
        {
          "node": "Case API + document uploads",
          "bottom": 187.08,
          "limit": 198,
          "fits": true
        },
        {
          "node": "AI and context core",
          "bottom": 592.5,
          "limit": 596,
          "fits": true
        },
        {
          "node": "Controlled external interfaces",
          "bottom": 578.96,
          "limit": 596,
          "fits": true
        },
        {
          "node": "Durable session state + persistent evidence",
          "bottom": 699.65,
          "limit": 720,
          "fits": true
        },
        {
          "node": "Separate offline evaluator",
          "bottom": 790.88,
          "limit": 802,
          "fits": true
        }
      ]
    },
    "acc": {
      "labels": [
        "STATE CONSTRUCTION",
        "Versioned case",
        "Current permitted evidence",
        "Context builder",
        "NLP + retrieval construct",
        "state",
        "Specialist proposal",
        "Action + supporting",
        "evidence",
        "ASSESSMENT AND INFERENCE-TIME CONTROL",
        "Context / state assessment",
        "Missing · conflicting · stale · ambiguous ·",
        "unsupported",
        "Source status stays separate from model",
        "uncertainty",
        "Adaptive Context Controller",
        "Selects continue, repair, revise, clarify,",
        "escalate or stop",
        "signals",
        "CONTROL RESPONSE",
        "Continue",
        "Send to validation",
        "Retrieve / re-ground",
        "Restore relevant evidence",
        "Reconstruct",
        "Repair stale or conflicting state",
        "Revise",
        "Correct unsupported action",
        "Clarify / escalate",
        "Resolve absent fact or authority",
        "Stop / incomplete",
        "Record unresolved outcome",
        "EXECUTION GATE AND FEEDBACK",
        "Workflow validation",
        "Current version · rules · authority · recipients ·",
        "budgets",
        "Permitted execution",
        "Routine action within buyer mandate",
        "Case + audit update",
        "Evidence, findings, intervention, gate result, action outcome and operating cost",
        "The workflow retains execution authority; the buyer retains commercial commitments."
      ],
      "nodeFitChecks": [
        {
          "node": "Versioned case",
          "bottom": 83.25,
          "limit": 110,
          "fits": true
        },
        {
          "node": "Context builder",
          "bottom": 96.06,
          "limit": 110,
          "fits": true
        },
        {
          "node": "Specialist proposal",
          "bottom": 96.06,
          "limit": 110,
          "fits": true
        },
        {
          "node": "Context / state assessment",
          "bottom": 245.92,
          "limit": 266,
          "fits": true
        },
        {
          "node": "Adaptive Context Controller",
          "bottom": 220.55,
          "limit": 266,
          "fits": true
        },
        {
          "node": "Continue",
          "bottom": 364.27,
          "limit": 382,
          "fits": true
        },
        {
          "node": "Retrieve / re-ground",
          "bottom": 364.27,
          "limit": 382,
          "fits": true
        },
        {
          "node": "Reconstruct",
          "bottom": 364.27,
          "limit": 382,
          "fits": true
        },
        {
          "node": "Revise",
          "bottom": 440.27,
          "limit": 458,
          "fits": true
        },
        {
          "node": "Clarify / escalate",
          "bottom": 440.27,
          "limit": 458,
          "fits": true
        },
        {
          "node": "Stop / incomplete",
          "bottom": 440.27,
          "limit": 458,
          "fits": true
        },
        {
          "node": "Workflow validation",
          "bottom": 572.55,
          "limit": 596,
          "fits": true
        },
        {
          "node": "Permitted execution",
          "bottom": 559.86,
          "limit": 596,
          "fits": true
        },
        {
          "node": "Case + audit update",
          "bottom": 687.86,
          "limit": 714,
          "fits": true
        }
      ]
    },
    "assessor": {
      "labels": [
        "THREE INPUTS",
        "Case + context",
        "Versions, evidence and",
        "sources",
        "Proposed action",
        "Specialist output + support",
        "Action requirements",
        "Conditions for this step",
        "ONE ASSESSMENT",
        "Context / state assessment",
        "Checks what is missing, conflicting, stale, ambiguous or unsupported for this proposed action. Findings",
        "retain sources and versions.",
        "source-linked findings",
        "ONE EXPLICIT RECORD",
        "Assessment record → ACC",
        "Case / context / action binding",
        "Finding type + observed reason + evidence references",
        "Context sufficiency + action support",
        "Source-evidence status + separate model uncertainty + action priority",
        "ACC selects the next control response",
        "Workflow validation still decides whether execution is permitted"
      ],
      "nodeFitChecks": [
        {
          "node": "Case + context",
          "bottom": 92.6,
          "limit": 106,
          "fits": true
        },
        {
          "node": "Proposed action",
          "bottom": 80.64,
          "limit": 106,
          "fits": true
        },
        {
          "node": "Action requirements",
          "bottom": 80.64,
          "limit": 106,
          "fits": true
        },
        {
          "node": "Context / state assessment",
          "bottom": 243.16,
          "limit": 276,
          "fits": true
        },
        {
          "node": "Assessment record → ACC",
          "bottom": 413.8,
          "limit": 448,
          "fits": true
        },
        {
          "node": "ACC selects the next control response",
          "bottom": 528.88,
          "limit": 536,
          "fits": true
        }
      ]
    }
  },
  "fullDetailPages": 28,
  "methodsReference": {
    "source": "docs/reference/SAQR_MASTER_PROPOSAL_V1_10_2026-10-18.md",
    "sha256": "16eacc789f7547433620938ef48d20e6fd747cbe28d9cbe8e0909812161128ab",
    "version": "1.10",
    "componentSource": "docs/reference/SAQR_MARKET_RESEARCH_CORE_V1_5_2026-10-18.md",
    "componentSha256": "96e3fa32ad5c7c94e507cf66db7cda8a6e07dacf4536807a4193d9f2146a5308",
    "status": "Automatic owned-index acquisition implemented offline; live feasibility and quality pending; academic methods unchanged"
  }
};
