/* AI Mind-to-Machine. Fixed user hierarchy; AI-first, qualified biology second.
 * Examples are authored illustrations, not measured product results.
 * Repeated section placements point to one canonical concept. */
window.AIBrainMindMapData = {
  "version": "2026-09-24.ai-first.1",
  "layers": [
    {
      "id": "mind",
      "number": "01",
      "title": "AI Mind",
      "question": "What does intelligence do?",
      "summary": "Perceive, understand, control, imagine, act and learn. These are jobs that can cooperate, not separate pieces of brain tissue.",
      "sectionIds": [
        "perception",
        "action",
        "language",
        "thinking",
        "attention",
        "context",
        "memory",
        "external-knowledge",
        "executive",
        "agentic",
        "metacognition",
        "imagination",
        "social",
        "learning"
      ]
    },
    {
      "id": "model",
      "number": "02",
      "title": "Model Substrate",
      "question": "What powers those abilities?",
      "summary": "Learned models, their internal designs and the capabilities they support. A model, an architecture and an operation are different kinds of thing.",
      "sectionIds": [
        "model-types",
        "architecture",
        "capabilities",
        "model-families"
      ]
    },
    {
      "id": "machine",
      "number": "03",
      "title": "Compute Substrate",
      "question": "What makes the model run?",
      "summary": "Serving systems, inference engines, software kernels and physical hardware. Faster execution does not itself improve the evidence.",
      "sectionIds": [
        "serving",
        "inference",
        "kernels",
        "hardware"
      ]
    },
    {
      "id": "training",
      "number": "04",
      "title": "Training Loop",
      "question": "How is the model built or changed?",
      "summary": "Data, pretraining and optional post-training methods change model parameters. The routes can combine; they are not one mandatory assembly line.",
      "sectionIds": [
        "pretraining",
        "post-training"
      ]
    },
    {
      "id": "assurance",
      "number": "05",
      "title": "Cross-cutting",
      "question": "What keeps every layer dependable?",
      "summary": "Data and knowledge support the whole system. Safety, security, privacy and evaluation apply throughout its life.",
      "sectionIds": [
        "data",
        "reliability"
      ]
    }
  ],
  "sections": [
    {
      "id": "perception",
      "layerId": "mind",
      "title": "Perception",
      "question": "What is out there?",
      "summary": "Turn sights, sounds and measurements into usable evidence. A sensor reading and its interpretation are different.",
      "conceptIds": [
        "vision",
        "video",
        "audio",
        "speech",
        "multimodal",
        "sensor-fusion",
        "vlm"
      ],
      "brainIds": [
        "visual",
        "auditory",
        "somatosensory",
        "thalamus"
      ],
      "example": {
        "input": "A photo of three boxes, with one label blurred.",
        "action": "Detect boxes and read visible labels.",
        "output": "Three candidate boxes; one label remains uncertain.",
        "limitation": "Recognition cannot recover evidence absent from the image."
      },
      "comparison": {
        "job": "Interpret observations and combine relevant evidence.",
        "biology": "Visual, auditory and body-sensing pathways transform signals through connected systems. Human experiments show reliability-sensitive cue combination in particular tasks.",
        "ai": "Vision, audio and multimodal systems estimate useful properties from their supported inputs; sensor fusion may combine estimates.",
        "difference": "A camera, microphone or learned encoder does not reproduce human sensation. A multimodal model is not one biological integration area.",
        "evidence": "functional analogy",
        "sourceIds": [
          "bio-vision",
          "bio-cue-integration"
        ]
      },
      "research": {
        "question": "Can a reliability-aware fusion rule improve estimates when one sensor becomes noisy?",
        "metric": "Compare held-out error and uncertainty calibration with equal-weight fusion at the same observation budget.",
        "boundary": "Include shared sensor bias and cues from different events; agreement alone is not reliability."
      },
      "group": "Perception",
      "quiz": {
        "q": "An image label is unreadable. The model confidently fills it in. What should the learner conclude?",
        "options": [
          "The confidence recovers the missing evidence.",
          "The label remains uncertain and needs another observation.",
          "A larger image caption proves the answer."
        ],
        "answer": 1,
        "why": "Recognition can estimate patterns, but it cannot establish a missing fact without suitable evidence."
      }
    },
    {
      "id": "action",
      "layerId": "mind",
      "title": "Action",
      "question": "What should I do?",
      "summary": "Turn a selected intention into a permitted operation, then observe what actually happened.",
      "conceptIds": [
        "tools",
        "function-calling",
        "computer-use",
        "robotics",
        "embodied",
        "policy",
        "predict"
      ],
      "brainIds": [
        "motor",
        "somatosensory",
        "cerebellum",
        "basal-ganglia"
      ],
      "example": {
        "input": "A request to move a document into a project folder.",
        "action": "Choose a tool, validate its arguments and execute with permission.",
        "output": "A tool result confirms the new location.",
        "limitation": "A model requesting an action does not mean it executed or succeeded."
      },
      "comparison": {
        "job": "Relate a chosen action to what actually happened.",
        "biology": "Motor and sensory circuits contribute to movement; cerebellar models study prediction and adaptation. Action selection also involves basal-ganglia and cortical interactions.",
        "ai": "An agent selects an action; a tool or actuator executes it and returns an observation. A function-call proposal is not completed execution.",
        "difference": "Digital tools need permissions and verified outcomes; biological movement also depends on a living body. A text agent is not automatically embodied.",
        "evidence": "functional analogy",
        "sourceIds": [
          "bio-motor",
          "bio-internal-models",
          "bridge-react"
        ]
      },
      "research": {
        "question": "Does feedback-aware control reduce failures when actions are delayed or their outcomes are uncertain?",
        "metric": "Measure task success, duplicate actions, recovery time and control cost against a reactive baseline.",
        "boundary": "An improvement in a controller does not demonstrate the cerebellum’s biological computation."
      },
      "group": "Action",
      "quiz": {
        "q": "A model returns a function name and valid arguments. What has happened so far?",
        "options": [
          "The real-world action succeeded.",
          "The user has authorized every action.",
          "An action request was produced; execution and its result remain to be checked."
        ],
        "answer": 2,
        "why": "A structured request is separate from permission, execution and confirmation."
      }
    },
    {
      "id": "language",
      "layerId": "mind",
      "title": "Language / Knowledge",
      "question": "What does this information mean?",
      "summary": "Interpret language, extract facts and represent relationships before using them.",
      "conceptIds": [
        "nlp",
        "language-understanding",
        "extraction",
        "krr",
        "knowledge-graph",
        "language"
      ],
      "brainIds": [
        "language-network",
        "auditory",
        "association"
      ],
      "example": {
        "input": "“The revised delivery date is 20 September.”",
        "action": "Extract the event, date and source.",
        "output": "A sourced record: delivery → 20 September.",
        "limitation": "Extraction can be accurate even when the source is wrong."
      },
      "comparison": {
        "job": "Relate an incoming message to meaning and formulate a response.",
        "biology": "Connected frontal and temporal language regions support language, interacting with perceptual, motor and knowledge systems. Language and general reasoning are distinguishable.",
        "ai": "NLP includes understanding, extraction and generation. A knowledge graph explicitly records chosen entities and relations; a language model learns numerical representations.",
        "difference": "Fluent output does not establish understanding of the situation or factual accuracy. There is no anatomical knowledge-graph database or LLM region.",
        "evidence": "functional analogy",
        "sourceIds": [
          "bio-language",
          "bridge-foundation"
        ]
      },
      "research": {
        "question": "Does retaining ambiguity in a message improve downstream decisions compared with forcing one interpretation?",
        "metric": "Compare interpretation accuracy, clarification requests and resulting task errors on held-out ambiguous messages.",
        "boundary": "Test language interpretation separately from sound recognition, factual verification and authorization."
      },
      "group": "Cognition",
      "quiz": {
        "q": "A system correctly extracts “20 September” from an outdated memo. What is established?",
        "options": [
          "The extraction matches that memo; the current deadline still needs checking.",
          "The current deadline is certainly 20 September.",
          "The model updated every stored deadline."
        ],
        "answer": 0,
        "why": "Extraction fidelity and the authority or currency of the source are separate questions."
      }
    },
    {
      "id": "thinking",
      "layerId": "mind",
      "title": "Thinking",
      "question": "What do I make of it?",
      "summary": "Use evidence, rules, alternatives and objectives to reach conclusions or plans.",
      "conceptIds": [
        "reasoning",
        "search",
        "logic",
        "causal",
        "probabilistic",
        "optimization",
        "decision",
        "planning",
        "value"
      ],
      "brainIds": [
        "executive",
        "hippocampus",
        "ofc"
      ],
      "example": {
        "input": "Two routes cost 4 and 6 minutes; the first is closed.",
        "action": "Apply the closure constraint and compare feasible routes.",
        "output": "Choose the 6-minute route.",
        "limitation": "The decision can fail if the closure information is stale."
      },
      "comparison": {
        "job": "Use evidence and possible consequences to guide a decision.",
        "biology": "Control, memory and orbitofrontal systems contribute differently across reasoning and planning tasks. Predictive-map models explain selected hippocampal findings, not every kind of thought.",
        "ai": "Reasoning, search, logic, causal inference, probability, optimization and planning offer different ways to evaluate a problem.",
        "difference": "A plan is not an executed action, and a plausible explanation is not a tested causal model. No one brain area implements all these software methods.",
        "evidence": "functional analogy",
        "sourceIds": [
          "bio-predictive-map",
          "bio-control",
          "bridge-world-models"
        ]
      },
      "research": {
        "question": "When does a learned prediction of future states help more than fresh search?",
        "metric": "Compare success, adaptation after changed rewards or transitions, and total computation at matched budgets.",
        "boundary": "Test wrong-model conditions; an accurate prediction under one policy does not supply the optimal new plan."
      },
      "group": "Cognition",
      "quiz": {
        "q": "Two routes cost 4 and 6 minutes, but the 4-minute route is closed. Which choice respects the stated problem?",
        "options": [
          "Choose 4 because it is the smallest number.",
          "Choose the feasible 6-minute route, subject to checking the observations.",
          "Average the route costs and travel for 5 minutes."
        ],
        "answer": 1,
        "why": "Decision making must apply constraints before comparing feasible alternatives."
      }
    },
    {
      "id": "attention",
      "layerId": "mind",
      "title": "Attention",
      "question": "What matters now?",
      "summary": "Prioritize information. Model attention, application routing and human attention are connected teaching topics, not synonyms.",
      "conceptIds": [
        "attention",
        "self-attention",
        "cross-attention",
        "gating",
        "salience"
      ],
      "brainIds": [
        "attention",
        "salience",
        "thalamus"
      ],
      "example": {
        "input": "Two value vectors with weights 0.75 and 0.25.",
        "action": "Take their weighted combination.",
        "output": "For values 8 and 0, the result is 6.",
        "limitation": "A high attention weight does not certify that the input is true."
      },
      "comparison": {
        "job": "Give some information more influence than competing information.",
        "biology": "Biological attention involves competition, task goals and connected sensory/control systems. Salience and thalamic coordination contribute in ways that depend on the task and circuit.",
        "ai": "Self-attention mixes information within a sequence; cross-attention draws from another representation. Routing selects a destination or component, which is a different operation.",
        "difference": "AI attention is a mathematical operation, not the whole of human attention. High attention weight does not verify truth or establish a complete explanation.",
        "evidence": "functional analogy",
        "sourceIds": [
          "bio-attention",
          "bio-thalamus",
          "bridge-transformer"
        ]
      },
      "research": {
        "question": "Can selective observation preserve task accuracy while reducing the observations an agent needs?",
        "metric": "Compare uniform and selective acquisition on accuracy, missed evidence and total acquisition cost.",
        "boundary": "Do not treat attention weights as measured biological attention or as proof of causal importance."
      },
      "group": "Cognitive control",
      "quiz": {
        "q": "Attention weights are .75 and .25 for values 8 and 0. Which statement is correct?",
        "options": [
          "The weighted value is 6, and that calculation does not verify the input facts.",
          "The weighted value is 8 because the first weight is larger.",
          "The result is 6, proving the first source is true."
        ],
        "answer": 0,
        "why": "A weighted combination is .75 × 8 + .25 × 0 = 6. Numerical weighting is not factual verification."
      }
    },
    {
      "id": "context",
      "layerId": "mind",
      "title": "Working Context",
      "question": "What am I holding?",
      "summary": "Keep the current goal, plan, state and relevant evidence available for this step.",
      "conceptIds": [
        "context",
        "context-window",
        "current-state",
        "current-goal",
        "current-plan"
      ],
      "brainIds": [
        "executive",
        "attention"
      ],
      "example": {
        "input": "A 100-token budget with 30 tokens of instructions and 50 of evidence.",
        "action": "Reserve room for the remaining input and expected output under the model’s rules.",
        "output": "A bounded, traceable model request.",
        "limitation": "Token capacity does not guarantee reliable use of every fact."
      },
      "comparison": {
        "job": "Maintain useful information while selectively admitting changes.",
        "biology": "Working memory depends on interactions between representations and control processes. It is not a single storage organ or a fixed text buffer.",
        "ai": "Working context supplies information to a current call; state, goal and plan can be assembled from it. The context window limits input capacity, not whether the right facts are present or used.",
        "difference": "Adding a fact to a prompt is not lasting parameter learning. A KV cache reuses intermediate calculations and is not the application’s authoritative task state.",
        "evidence": "functional analogy",
        "sourceIds": [
          "bio-working-memory",
          "bridge-transformer"
        ]
      },
      "research": {
        "question": "Does structured state updating preserve constraints better than keeping the latest messages?",
        "metric": "Measure valid-update accuracy, stale-fact use, retained constraints, task success and token cost.",
        "boundary": "Include misleading updates and facts incorrectly filtered out; more context is not automatically better."
      },
      "group": "Cognitive control",
      "quiz": {
        "q": "A verified record is saved in a database but omitted from the current request. What follows?",
        "options": [
          "A larger context window automatically reads it.",
          "Its existence alone does not make it available to this model call.",
          "Saving the record necessarily changes the model weights."
        ],
        "answer": 1,
        "why": "Stored, retrieved and supplied information are different states."
      }
    },
    {
      "id": "memory",
      "layerId": "mind",
      "title": "Memory",
      "question": "What can I bring back?",
      "summary": "Save and retrieve useful records while distinguishing external storage from learned parameters.",
      "conceptIds": [
        "rag",
        "retrieval",
        "memory",
        "episodic-memory",
        "semantic-memory",
        "embeddings",
        "semantic",
        "knowledge-graph"
      ],
      "brainIds": [
        "hippocampus",
        "association"
      ],
      "example": {
        "input": "A current question and two saved notes with different dates.",
        "action": "Retrieve both, compare provenance and supply the relevant passage.",
        "output": "The model receives evidence with its source and date.",
        "limitation": "Retrieving a note does not establish that it is accurate or current."
      },
      "comparison": {
        "job": "Use prior experience or stored information to support the current task.",
        "biology": "Hippocampal and cortical systems contribute to remembering experiences and knowledge. Recall is reconstructive; memory includes multiple systems and timescales.",
        "ai": "An application can store records, retrieve candidates and supply selected evidence through RAG. Embeddings represent information numerically; they are not themselves an entire memory system.",
        "difference": "External records, retrieved context and knowledge learned in weights are distinct. A vector database is not a hippocampus, and retrieval alone does not train the model.",
        "evidence": "functional analogy",
        "sourceIds": [
          "bio-memory-systems",
          "bio-cls",
          "bridge-rag"
        ]
      },
      "research": {
        "question": "Can identity-aware retrieval reduce confusion between similar but different events?",
        "metric": "Compare wrong-entity retrieval, answer accuracy and retrieval cost on held-out confusable records.",
        "boundary": "Keep record retrieval separate from parameter learning, and test when the correct record is absent."
      },
      "group": "Cognitive control",
      "quiz": {
        "q": "A newer informal note conflicts with an older signed policy. What should a memory system do?",
        "options": [
          "Always use the newer note.",
          "Delete both records.",
          "Preserve provenance and resolve authority and applicability before choosing."
        ],
        "answer": 2,
        "why": "Recency, authority and relevance are different criteria. Retrieval alone does not resolve a conflict."
      }
    },
    {
      "id": "external-knowledge",
      "layerId": "mind",
      "title": "External Knowledge",
      "question": "Where can fresh evidence come from?",
      "summary": "Web pages, documents, databases and APIs provide records outside the model. Retrieval selects what reaches it.",
      "conceptIds": [
        "web",
        "documents",
        "databases",
        "apis",
        "knowledge-base",
        "vector-db",
        "search"
      ],
      "brainIds": [],
      "example": {
        "input": "A question about a delivery and an authorized order database.",
        "action": "Query the order ID and read the returned status.",
        "output": "A dated database result.",
        "limitation": "Access control, outages and stale records still matter."
      },
      "comparison": {
        "job": "No anatomical equivalent is assigned.",
        "biology": "Brain comparisons belong to particular functions or learning mechanisms, not to this software or infrastructure category.",
        "ai": "Web pages, documents, databases and APIs supply external information. Their availability does not establish reliability.",
        "difference": "A category, framework or implementation layer is not a brain structure. Use the related Mind function to explore a biological comparison.",
        "evidence": "no anatomical counterpart",
        "sourceIds": [
          "bridge-rag"
        ]
      },
      "research": {
        "question": "What information reaches the model, and how can its provenance be checked?",
        "metric": "Measure source relevance, freshness, unsupported claims and retrieval cost.",
        "boundary": "The proposed test evaluates engineering behavior; it cannot establish an anatomical or experiential equivalent."
      },
      "group": "Cognitive control",
      "adjunctTo": "memory",
      "quiz": {
        "q": "An API returns an old delivery status from its database. What does using the API guarantee?",
        "options": [
          "Only that this response was returned under the interface; its currency still needs checking.",
          "That every record in the database is current.",
          "That the language model learned the new status permanently."
        ],
        "answer": 0,
        "why": "An external interface provides access to records, not a universal guarantee of their quality."
      }
    },
    {
      "id": "executive",
      "layerId": "mind",
      "title": "Executive Control",
      "question": "How do I manage the task?",
      "summary": "Maintain goals and decide when to refresh evidence, change tools, replan or stop.",
      "conceptIds": [
        "controller",
        "goal-management",
        "state-management",
        "manager",
        "belief-updating",
        "monitor",
        "attention-control",
        "memory-arbitration",
        "interference-control",
        "tool-selection",
        "orchestration",
        "task-switching",
        "prioritization",
        "resource-allocation",
        "coordination",
        "effort",
        "controlgate",
        "planning"
      ],
      "brainIds": [
        "executive",
        "acc",
        "salience",
        "ofc"
      ],
      "example": {
        "input": "Two conflicting deadlines and an unfinished submission.",
        "action": "Prioritize the authoritative source before taking action.",
        "output": "A corrected plan or an explicit hold for missing evidence.",
        "limitation": "Detecting a conflict is not the same as resolving it."
      },
      "comparison": {
        "job": "Coordinate goals, available information and corrective actions.",
        "biology": "Frontoparietal, medial-frontal and other systems contribute to control. Expected-value-of-control is a theory about choosing control settings and their costs, not a universal executive boss.",
        "ai": "An application controller manages goals, state, context, tools and recovery. Monitoring can identify a concern; orchestration selects what happens next.",
        "difference": "A software controller is an engineered responsibility, not a prefrontal cortex. A detected error does not prove the chosen intervention will help.",
        "evidence": "functional analogy",
        "sourceIds": [
          "bio-control",
          "bio-working-memory",
          "bridge-react"
        ]
      },
      "research": {
        "question": "Can a selective intervention policy outperform always checking or never checking?",
        "metric": "Compare task success and harmful interventions across equal total-cost budgets, including monitor and recovery costs.",
        "boundary": "Estimate intervention benefit rather than risk alone; keep future answers unavailable to the policy."
      },
      "group": "Cognitive control",
      "quiz": {
        "q": "A monitor detects two incompatible deadlines. What is the next control responsibility?",
        "options": [
          "Treat the alert itself as the corrected deadline.",
          "Choose and carry out an evidence check or hold the action if unresolved.",
          "Spend more tokens without selecting an intervention."
        ],
        "answer": 1,
        "why": "Detection, intervention selection and successful resolution are distinct stages."
      }
    },
    {
      "id": "agentic",
      "layerId": "mind",
      "title": "Agentic AI",
      "question": "How does the control loop run?",
      "summary": "Agents and workflows connect models, state and actions. Frameworks help implement the loop; protocols connect components.",
      "conceptIds": [
        "agent",
        "workflow",
        "mcp",
        "langgraph",
        "autogen",
        "langchain",
        "llamaindex",
        "multi",
        "environment",
        "application",
        "tools"
      ],
      "brainIds": [],
      "example": {
        "input": "A research goal, a search tool and a stop condition.",
        "action": "Search, inspect evidence, update state and decide the next step.",
        "output": "A cited answer or a clear unresolved question.",
        "limitation": "Repeated model calls alone do not establish reliable autonomy."
      },
      "comparison": {
        "job": "No anatomical equivalent is assigned.",
        "biology": "Brain comparisons belong to particular functions or learning mechanisms, not to this software or infrastructure category.",
        "ai": "Agents, workflows and frameworks organize observations, decisions and tool execution. MCP is an interoperability protocol, not a reasoning ability.",
        "difference": "A category, framework or implementation layer is not a brain structure. Use the related Mind function to explore a biological comparison.",
        "evidence": "no anatomical counterpart",
        "sourceIds": [
          "bridge-react"
        ]
      },
      "research": {
        "question": "Does an orchestration change improve recovery from tool failures?",
        "metric": "Measure completion, duplicate actions, recovery cost and failure isolation.",
        "boundary": "The proposed test evaluates engineering behavior; it cannot establish an anatomical or experiential equivalent."
      },
      "group": "Cognitive control",
      "adjunctTo": "executive",
      "quiz": {
        "q": "A model runs on four serving replicas that never share goals or messages. Is that alone a multi-agent system?",
        "options": [
          "Yes, because four GPUs imply four agents.",
          "Yes, because any repeated model call is an agent.",
          "No; replicas distribute computation, while agents require defined action/control roles."
        ],
        "answer": 2,
        "why": "A deployment arrangement does not establish interacting goal-directed agents."
      }
    },
    {
      "id": "metacognition",
      "layerId": "mind",
      "title": "Metacognition",
      "question": "Am I correct?",
      "summary": "Estimate uncertainty, detect errors and check claims using evidence that can challenge the answer.",
      "conceptIds": [
        "verify",
        "judges",
        "uncertainty",
        "reflection",
        "error-detection",
        "hallucination",
        "evals"
      ],
      "brainIds": [
        "executive",
        "acc"
      ],
      "example": {
        "input": "A confident claim that 17 × 19 = 333.",
        "action": "Run an independent arithmetic check.",
        "output": "323; the original claim is rejected.",
        "limitation": "Another confident answer without an independent check may repeat the error."
      },
      "comparison": {
        "job": "Estimate performance and decide when more evidence is needed.",
        "biology": "Human metacognitive judgments can differ from actual performance and vary across tasks. Lesion evidence distinguishes particular contributions to perceptual and memory judgments.",
        "ai": "A critic judges an output, an uncertainty estimate expresses doubt, and verification checks against relevant evidence or executable tests. These are different operations.",
        "difference": "Self-reflection can repeat the same mistake. A fluent explanation or agreement between models does not establish truth or human self-awareness.",
        "evidence": "functional analogy",
        "sourceIds": [
          "bio-metacognition",
          "bio-control"
        ]
      },
      "research": {
        "question": "Does an uncertainty signal help choose useful checks without excessive refusals?",
        "metric": "Measure calibration, errors among answered cases, answer coverage and verification cost under distribution shift.",
        "boundary": "Include confidently repeated errors; refusing everything cannot count as reliable assistance."
      },
      "group": "Related functions",
      "quiz": {
        "q": "Five model-generated answers repeat the same invented citation. What would improve verification?",
        "options": [
          "Ask a sixth identical generation and take a vote.",
          "Locate the claimed work in a suitable independent source and check its contents.",
          "Treat agreement as proof."
        ],
        "answer": 1,
        "why": "Repeated agreement may repeat the same error. Verification needs evidence capable of contradicting the claim."
      }
    },
    {
      "id": "imagination",
      "layerId": "mind",
      "title": "Imagination",
      "question": "What could be?",
      "summary": "Generate candidates, simulate possibilities and forecast outcomes under stated assumptions.",
      "conceptIds": [
        "generate",
        "simulation",
        "simulation-run",
        "forecasting",
        "diffusion",
        "counterfactuals"
      ],
      "brainIds": [
        "hippocampus",
        "dmn",
        "executive"
      ],
      "example": {
        "input": "A cart at position 2, with a proposed move of +2.",
        "action": "Use a transition model to predict the next position.",
        "output": "Predicted position 4.",
        "limitation": "An unseen obstacle can leave the real cart at 2."
      },
      "comparison": {
        "job": "Consider possibilities beyond the immediate observation.",
        "biology": "Memory and default-mode systems contribute to internally generated scenarios, interacting with control systems. Different imagined tasks recruit different contributors.",
        "ai": "Generative models create outputs; world models predict selected environmental changes. Simulation, forecasting and counterfactual reasoning require explicit assumptions.",
        "difference": "A realistic generated scene is not evidence that an event is feasible. A diffusion model does not identify the biological mechanism of imagination.",
        "evidence": "functional analogy",
        "sourceIds": [
          "bio-dmn",
          "bio-predictive-map",
          "bridge-world-models"
        ]
      },
      "research": {
        "question": "Does a predictive model improve planning when the environment changes?",
        "metric": "Compare forecast error, resulting decision quality and computation with a model-free or reactive baseline.",
        "boundary": "Evaluate consequences rather than visual plausibility; an inaccurate world model can worsen decisions."
      },
      "group": "Related functions",
      "quiz": {
        "q": "A world model predicts a cart reaches position 4; the real sensor reports 2. How should the prediction be treated?",
        "options": [
          "As a hypothetical outcome from an imperfect model that must be reconciled with observation.",
          "As proof the sensor must be ignored.",
          "As an executed physical movement."
        ],
        "answer": 0,
        "why": "Simulation and prediction produce model-dependent possibilities, not guaranteed real-world outcomes."
      }
    },
    {
      "id": "social",
      "layerId": "mind",
      "title": "Social Intelligence",
      "question": "What about others?",
      "summary": "Reason about other participants, coordinate actions and design useful human–AI interaction.",
      "conceptIds": [
        "multi",
        "theory-of-mind",
        "human-ai",
        "negotiation",
        "coordination",
        "affective"
      ],
      "brainIds": [
        "dmn",
        "executive",
        "association"
      ],
      "example": {
        "input": "Two agents need one shared tool at the same time.",
        "action": "Use a turn-taking rule and share task status.",
        "output": "A schedule without simultaneous access.",
        "limitation": "Coordination success does not imply empathy or human social understanding."
      },
      "comparison": {
        "job": "Account for another participant’s observations, goals and actions.",
        "biology": "Mentalizing involves distributed medial-prefrontal, temporoparietal and posterior-medial contributors. Learning from observed actions and estimating another person’s beliefs are different achievements.",
        "ai": "AI systems can exchange messages, negotiate and maintain models of other participants’ information. Affective computing estimates signals associated with emotion in specified settings.",
        "difference": "Multiple software agents do not establish a collective mind, empathy or human theory of mind. Broad highlighted networks are context, not exact localization of social intelligence.",
        "evidence": "functional analogy",
        "sourceIds": [
          "bio-mentalizing",
          "bio-observational-learning"
        ]
      },
      "research": {
        "question": "Does tracking each participant’s separate observations improve coordination when information differs?",
        "metric": "Compare belief-state prediction, coordination success, communication cost and failure after misleading messages.",
        "boundary": "Vary who saw what and test unfamiliar scenarios; passing one belief task does not establish general human social understanding."
      },
      "group": "Related functions",
      "quiz": {
        "q": "Two agents agree on a plan after reading the same incorrect record. What does their agreement establish?",
        "options": [
          "Independent factual confirmation.",
          "Human-like social understanding.",
          "Agreement about the plan, while its shared premise still needs verification."
        ],
        "answer": 2,
        "why": "Coordination can succeed while the information being coordinated is wrong."
      }
    },
    {
      "id": "learning",
      "layerId": "mind",
      "title": "Learning",
      "question": "How do I improve?",
      "summary": "Change learned behavior through data, feedback or practice; distinguish parameter updates from temporary context changes.",
      "conceptIds": [
        "training",
        "deep-learning",
        "self-supervised",
        "supervised",
        "reward",
        "continual",
        "meta-learning",
        "fine-tuning"
      ],
      "brainIds": [
        "hippocampus",
        "association",
        "dopamine",
        "cerebellum"
      ],
      "example": {
        "input": "Input 2, weight 0.3, target 1.",
        "action": "Use a specified gradient update to change the weight to 0.38.",
        "output": "Prediction improves from 0.6 to 0.76 on this example.",
        "limitation": "One improvement does not establish generalization or lasting retention."
      },
      "comparison": {
        "job": "Change future behavior using experience and feedback.",
        "biology": "Plasticity and interacting memory systems support learning at different timescales. Some dopamine signals support reward-prediction-error accounts; they are not universal pleasure scores.",
        "ai": "Training changes model parameters through a stated rule. Replay methods can revisit past examples; prompt-based adaptation can change behavior without changing weights.",
        "difference": "The research connection here concerns specific replay/learning principles, not every ML method. Brains are not established to learn by ordinary software backpropagation.",
        "evidence": "research-supported connection",
        "sourceIds": [
          "bio-cls",
          "bio-dopamine",
          "bridge-clser"
        ]
      },
      "research": {
        "question": "Does selective replay improve retention compared with random replay at the same budget?",
        "metric": "Measure earlier-task retention, new-task learning, interference, memory use and update cost.",
        "boundary": "Compare held-out tasks and include harmful replay. A biologically inspired method must earn its engineering value."
      },
      "group": "Learning",
      "quiz": {
        "q": "The user supplies a corrected date in a prompt and the next answer changes. Does this prove parameter training occurred?",
        "options": [
          "No; new context can change behavior while weights remain fixed.",
          "Yes; every changed answer implies changed weights.",
          "Yes; all adaptation is fine-tuning."
        ],
        "answer": 0,
        "why": "Temporary context/state adaptation and parameter learning use different mechanisms."
      }
    },
    {
      "id": "model-types",
      "layerId": "model",
      "title": "Foundation Models",
      "question": "What kind of model is this?",
      "summary": "Foundation model describes broad training and reuse; LLM and VLM describe modeled information and interfaces.",
      "conceptIds": [
        "model",
        "llm",
        "vlm",
        "multimodal-model"
      ],
      "brainIds": [],
      "example": {
        "input": "A text-and-image question.",
        "action": "Choose a model whose documented inputs include both.",
        "output": "A compatible model request.",
        "limitation": "A family name alone does not tell you its exact modalities."
      },
      "comparison": {
        "job": "No anatomical equivalent is assigned.",
        "biology": "Brain comparisons belong to particular functions or learning mechanisms, not to this software or infrastructure category.",
        "ai": "LLM, VLM and multimodal describe overlapping model categories. Foundation model refers to broad training and reuse, not a brain region.",
        "difference": "A category, framework or implementation layer is not a brain structure. Use the related Mind function to explore a biological comparison.",
        "evidence": "no anatomical counterpart",
        "sourceIds": [
          "bridge-foundation"
        ]
      },
      "research": {
        "question": "Which supported inputs and tasks does the evaluated model actually handle?",
        "metric": "Measure task-specific performance with the same available inputs and budget.",
        "boundary": "The proposed test evaluates engineering behavior; it cannot establish an anatomical or experiential equivalent."
      },
      "quiz": {
        "q": "A product says it uses an LLM. Which extra fact must you check before sending an image?",
        "options": [
          "Whether the product name sounds visual.",
          "Whether this exact model/interface supports image input.",
          "Whether its text responses are long."
        ],
        "answer": 1,
        "why": "LLM, VLM, foundation model and product names describe different properties. Supported modalities are version-specific."
      }
    },
    {
      "id": "architecture",
      "layerId": "model",
      "title": "Model Architecture",
      "question": "How is information processed inside?",
      "summary": "Tokens and embeddings enter layers that transform information. Attention, MLPs and sparse experts are parts or design choices.",
      "conceptIds": [
        "transformer",
        "attention",
        "mlp",
        "moe",
        "tokens",
        "tokenization",
        "embeddings"
      ],
      "brainIds": [],
      "example": {
        "input": "Three token representations.",
        "action": "A Transformer layer mixes information, then transforms each representation.",
        "output": "Three updated representations.",
        "limitation": "Architecture alone does not specify training data or task reliability."
      },
      "comparison": {
        "job": "No anatomical equivalent is assigned.",
        "biology": "Brain comparisons belong to particular functions or learning mechanisms, not to this software or infrastructure category.",
        "ai": "A Transformer includes attention and other operations; MLPs and MoE describe other components or design choices. Tokenization and embeddings specify representation steps.",
        "difference": "A category, framework or implementation layer is not a brain structure. Use the related Mind function to explore a biological comparison.",
        "evidence": "no anatomical counterpart",
        "sourceIds": [
          "bridge-transformer"
        ]
      },
      "research": {
        "question": "Which architectural change helps the selected task at matched cost?",
        "metric": "Measure task accuracy, latency and memory while controlling training data and tuning.",
        "boundary": "The proposed test evaluates engineering behavior; it cannot establish an anatomical or experiential equivalent."
      },
      "quiz": {
        "q": "A diagram shows only attention scores. Does it describe a full standard Transformer layer?",
        "options": [
          "Yes, Transformer is another word for attention.",
          "Yes, if the score matrix is large.",
          "No; representation transformations and other layer operations are also needed."
        ],
        "answer": 2,
        "why": "Attention is a component. A Transformer architecture includes additional operations."
      }
    },
    {
      "id": "capabilities",
      "layerId": "model",
      "title": "Model Capabilities",
      "question": "What can this model do?",
      "summary": "Capabilities are tasks to evaluate: understanding, reasoning, generating, coding, vision, classification and extraction.",
      "conceptIds": [
        "nlp",
        "reasoning",
        "generate",
        "coding",
        "vision",
        "classification",
        "extraction"
      ],
      "brainIds": [],
      "example": {
        "input": "Five unseen invoices with reference totals.",
        "action": "Ask a model to extract totals and compare with the reference.",
        "output": "Four correct totals out of five in this illustrative test.",
        "limitation": "A small test does not guarantee production accuracy."
      },
      "comparison": {
        "job": "No anatomical equivalent is assigned.",
        "biology": "Brain comparisons belong to particular functions or learning mechanisms, not to this software or infrastructure category.",
        "ai": "Reasoning, generation, coding, vision and extraction describe evaluated abilities. A model can support several of them with different reliability.",
        "difference": "A category, framework or implementation layer is not a brain structure. Use the related Mind function to explore a biological comparison.",
        "evidence": "no anatomical counterpart",
        "sourceIds": [
          "bridge-foundation"
        ]
      },
      "research": {
        "question": "Does the capability transfer beyond familiar evaluation examples?",
        "metric": "Measure held-out performance and robustness to changed conditions.",
        "boundary": "The proposed test evaluates engineering behavior; it cannot establish an anatomical or experiential equivalent."
      },
      "quiz": {
        "q": "A model summarizes well. Can you assume its extracted invoice totals will be correct?",
        "options": [
          "No; evaluate extraction on suitable held-out examples.",
          "Yes; all language tasks share one accuracy score.",
          "Yes; a bigger context window guarantees extraction."
        ],
        "answer": 0,
        "why": "Capabilities are separate task claims. Evidence for one does not automatically establish another."
      }
    },
    {
      "id": "model-families",
      "layerId": "model",
      "title": "Model Families",
      "question": "Which implementation are we discussing?",
      "summary": "GPT, Llama, Qwen, Gemma, Mistral and DeepSeek name families. Compare a specific version, task and license.",
      "conceptIds": [
        "gpt",
        "llama",
        "qwen",
        "gemma",
        "mistral",
        "deepseek"
      ],
      "brainIds": [],
      "example": {
        "input": "Two named model versions and the same held-out task set.",
        "action": "Measure quality, latency and cost under recorded settings.",
        "output": "A task-specific comparison.",
        "limitation": "Brand names or parameter counts alone do not rank suitability."
      },
      "comparison": {
        "job": "No anatomical equivalent is assigned.",
        "biology": "Brain comparisons belong to particular functions or learning mechanisms, not to this software or infrastructure category.",
        "ai": "GPT, Llama, Qwen, Gemma, Mistral and DeepSeek name changing product or model families. A family name alone does not specify architecture, modality or performance.",
        "difference": "A category, framework or implementation layer is not a brain structure. Use the related Mind function to explore a biological comparison.",
        "evidence": "no anatomical counterpart",
        "sourceIds": [
          "bridge-foundation"
        ]
      },
      "research": {
        "question": "Which exact version is appropriate for a specified task?",
        "metric": "Compare exact versions under the same data, tools and resource budget.",
        "boundary": "The proposed test evaluates engineering behavior; it cannot establish an anatomical or experiential equivalent."
      },
      "quiz": {
        "q": "Two releases share the same model-family name. What makes a comparison interpretable?",
        "options": [
          "Compare the brand names only.",
          "Record the exact versions, task data, configurations and measured outcomes.",
          "Choose the model with the longest name."
        ],
        "answer": 1,
        "why": "A family is not one fixed implementation or capability set."
      }
    },
    {
      "id": "serving",
      "layerId": "machine",
      "title": "Distributed Serving",
      "question": "How are many workers coordinated?",
      "summary": "Route requests, scale capacity and coordinate workers around compatible inference engines.",
      "conceptIds": [
        "distributed",
        "dynamo",
        "ray",
        "kubernetes",
        "kserve",
        "serving-routing",
        "autoscaling",
        "worker-coordination",
        "kv-routing",
        "disaggregation"
      ],
      "brainIds": [],
      "example": {
        "input": "Ten requests arrive while one worker is busy.",
        "action": "Queue or route eligible requests to available workers.",
        "output": "Work is assigned with measurable waiting time.",
        "limitation": "Adding workers cannot remove every bandwidth or memory bottleneck."
      },
      "comparison": {
        "job": "No anatomical equivalent is assigned.",
        "biology": "Brain comparisons belong to particular functions or learning mechanisms, not to this software or infrastructure category.",
        "ai": "Serving coordinates requests and model workers. Routing across workers differs from coordinating autonomous agents.",
        "difference": "A category, framework or implementation layer is not a brain structure. Use the related Mind function to explore a biological comparison.",
        "evidence": "no anatomical counterpart",
        "sourceIds": [
          "bridge-vllm"
        ]
      },
      "research": {
        "question": "Does a serving policy improve latency without reducing correctness?",
        "metric": "Measure end-to-end latency, throughput, resource cost and output equivalence.",
        "boundary": "The proposed test evaluates engineering behavior; it cannot establish an anatomical or experiential equivalent."
      },
      "quiz": {
        "q": "One worker has a reusable prompt prefix but a long queue. What should cache-aware routing consider?",
        "options": [
          "Only the cached prefix, regardless of delay.",
          "Only the number of GPUs in the data center.",
          "Valid cache reuse together with load, constraints and expected cost."
        ],
        "answer": 2,
        "why": "Cache locality and load balancing can conflict. The routing policy must account for the workload."
      }
    },
    {
      "id": "inference",
      "layerId": "machine",
      "title": "Inference Engine",
      "question": "How does a trained model run?",
      "summary": "Execute model computations and manage requests, cached states and batching.",
      "conceptIds": [
        "inference",
        "vllm",
        "sglang",
        "tensorrt",
        "kv",
        "paged",
        "continuous-batching",
        "prefix-caching",
        "chunked-prefill",
        "speculative",
        "quantization",
        "parallelism"
      ],
      "brainIds": [],
      "example": {
        "input": "A shared 100-token prefix followed by different questions.",
        "action": "Reuse eligible prefix state and compute each new continuation.",
        "output": "Separate responses with less repeated prefix work.",
        "limitation": "Reuse requires matching model, tokens and cache-validity conditions."
      },
      "comparison": {
        "job": "No anatomical equivalent is assigned.",
        "biology": "Brain comparisons belong to particular functions or learning mechanisms, not to this software or infrastructure category.",
        "ai": "Inference runs a model; engines schedule execution and manage state. KV caching reuses calculations; PagedAttention manages their memory.",
        "difference": "A category, framework or implementation layer is not a brain structure. Use the related Mind function to explore a biological comparison.",
        "evidence": "no anatomical counterpart",
        "sourceIds": [
          "bridge-vllm"
        ]
      },
      "research": {
        "question": "Which execution change improves service under a fixed workload?",
        "metric": "Measure latency, throughput, memory and any output-quality change.",
        "boundary": "The proposed test evaluates engineering behavior; it cannot establish an anatomical or experiential equivalent."
      },
      "quiz": {
        "q": "A cache speeds up a response that uses a false statement in its prompt. What has improved?",
        "options": [
          "Reuse of computation; the statement still requires a factual check.",
          "The statement became true.",
          "The model automatically retrained on verified evidence."
        ],
        "answer": 0,
        "why": "Caching changes execution work, not the truth or authority of input records."
      }
    },
    {
      "id": "kernels",
      "layerId": "machine",
      "title": "ML Software / Kernels",
      "question": "What executes each operation?",
      "summary": "Frameworks express computations; compilers and kernels implement them on supported devices.",
      "conceptIds": [
        "pytorch",
        "jax",
        "compile",
        "triton",
        "flash",
        "flashinfer",
        "cutlass",
        "cuda",
        "rocm",
        "nccl"
      ],
      "brainIds": [],
      "example": {
        "input": "Two matrices and an addition.",
        "action": "Compile and launch supported numerical kernels.",
        "output": "The computed tensor.",
        "limitation": "Compilation time and unsupported operations can outweigh runtime savings."
      },
      "comparison": {
        "job": "No anatomical equivalent is assigned.",
        "biology": "Brain comparisons belong to particular functions or learning mechanisms, not to this software or infrastructure category.",
        "ai": "Frameworks, compilers, kernels and device runtimes operate at different software levels. FlashAttention implements attention efficiently; it is not a new human attention mechanism.",
        "difference": "A category, framework or implementation layer is not a brain structure. Use the related Mind function to explore a biological comparison.",
        "evidence": "no anatomical counterpart",
        "sourceIds": [
          "bridge-transformer",
          "bridge-neurobench"
        ]
      },
      "research": {
        "question": "Does an implementation preserve results while reducing time or memory?",
        "metric": "Measure numerical differences, task outcomes, memory and latency.",
        "boundary": "The proposed test evaluates engineering behavior; it cannot establish an anatomical or experiential equivalent."
      },
      "quiz": {
        "q": "A compiled model takes longer on its first call but faster on later calls. What should a benchmark report?",
        "options": [
          "Only the fastest call.",
          "Startup/compilation separately from steady-state behavior.",
          "Only the model’s parameter count."
        ],
        "answer": 1,
        "why": "Compilation overhead and repeated execution answer different workload questions."
      }
    },
    {
      "id": "hardware",
      "layerId": "machine",
      "title": "Hardware",
      "question": "Where does the computation happen?",
      "summary": "Accelerators, memory and interconnects provide capacity and move data.",
      "conceptIds": [
        "gpu",
        "tpu",
        "npu",
        "hbm",
        "nvlink",
        "infiniband",
        "networking",
        "cluster",
        "hpc"
      ],
      "brainIds": [],
      "example": {
        "input": "Model weights exceed one device’s memory.",
        "action": "Partition supported computations and transfer intermediate data.",
        "output": "An output produced across devices.",
        "limitation": "Communication can become the bottleneck."
      },
      "comparison": {
        "job": "No anatomical equivalent is assigned.",
        "biology": "Brain comparisons belong to particular functions or learning mechanisms, not to this software or infrastructure category.",
        "ai": "Processors, memory and interconnects make computation possible. More processors do not establish more agents or better reasoning.",
        "difference": "A category, framework or implementation layer is not a brain structure. Use the related Mind function to explore a biological comparison.",
        "evidence": "no anatomical counterpart",
        "sourceIds": [
          "bridge-neurobench"
        ]
      },
      "research": {
        "question": "Does a hardware configuration improve useful work per resource cost?",
        "metric": "Measure end-to-end energy, latency, cost and matched task quality.",
        "boundary": "The proposed test evaluates engineering behavior; it cannot establish an anatomical or experiential equivalent."
      },
      "quiz": {
        "q": "Adding devices makes a job slower because they wait for tensor transfers. What is the lesson?",
        "options": [
          "Every additional GPU improves latency.",
          "The model gained social intelligence.",
          "Communication and synchronization can dominate arithmetic speed."
        ],
        "answer": 2,
        "why": "Parallel execution depends on memory, topology, communication and workload, not just processor count."
      }
    },
    {
      "id": "pretraining",
      "layerId": "training",
      "title": "Data → Pretraining",
      "question": "How are broad patterns first learned?",
      "summary": "Prepare data and optimize a training objective to obtain a trained checkpoint. Quality and provenance matter throughout.",
      "conceptIds": [
        "datasets",
        "pretraining",
        "model"
      ],
      "brainIds": [],
      "example": {
        "input": "A corpus and masked or next-token prediction targets.",
        "action": "Update parameters to reduce the chosen training loss.",
        "output": "A pretrained checkpoint.",
        "limitation": "Lower training loss does not ensure factuality or fair behavior."
      },
      "comparison": {
        "job": "No anatomical equivalent is assigned.",
        "biology": "Learning provides a secondary comparison about change through experience; no single brain area is this training stage.",
        "ai": "Data and an objective guide parameter learning before the evaluated deployment. Pretraining has no single anatomical counterpart.",
        "difference": "A category, framework or implementation layer is not a brain structure. Use the related Mind function to explore a biological comparison.",
        "evidence": "no anatomical counterpart",
        "sourceIds": [
          "bridge-foundation"
        ]
      },
      "research": {
        "question": "Which data or objective change improves a target capability without weakening others?",
        "metric": "Measure held-out performance, data cost, compute and regression on earlier tasks.",
        "boundary": "The proposed test evaluates engineering behavior; it cannot establish an anatomical or experiential equivalent."
      },
      "quiz": {
        "q": "A model has lower loss on its training corpus. Which conclusion is justified?",
        "options": [
          "It performed better on that objective/data; broader claims require separate evaluation.",
          "It is now factually correct on every question.",
          "It must immediately undergo every post-training method."
        ],
        "answer": 0,
        "why": "Training loss is a scoped measurement. Adaptation routes are optional choices, not a universal sequence."
      }
    },
    {
      "id": "post-training",
      "layerId": "training",
      "title": "Post-training → Deployment",
      "question": "How is the model adapted?",
      "summary": "SFT, feedback-based methods and DPO are possible training routes. LoRA/PEFT changes how updates are parameterized, not the task objective.",
      "conceptIds": [
        "sft",
        "rlhf",
        "rlaif",
        "dpo",
        "fine-tuning",
        "lora",
        "peft",
        "deployed-model"
      ],
      "brainIds": [],
      "example": {
        "input": "A pretrained model and preferred versus rejected responses.",
        "action": "Choose a suitable post-training objective and evaluate held-out behavior.",
        "output": "An adapted model, then a separately configured deployment.",
        "limitation": "These methods are alternatives or combinations, not mandatory sequential steps."
      },
      "comparison": {
        "job": "No anatomical equivalent is assigned.",
        "biology": "Learning provides a secondary comparison about change through experience; no single brain area is this training stage.",
        "ai": "SFT and preference-based methods are distinct options; LoRA is a parameter-efficient adaptation method. They are not mandatory successive biological stages.",
        "difference": "A category, framework or implementation layer is not a brain structure. Use the related Mind function to explore a biological comparison.",
        "evidence": "no anatomical counterpart",
        "sourceIds": [
          "bridge-dpo",
          "bridge-lora"
        ]
      },
      "research": {
        "question": "Which adaptation method improves the desired behavior at a matched budget?",
        "metric": "Measure task performance, unintended regressions, adaptation cost and held-out preferences.",
        "boundary": "The proposed test evaluates engineering behavior; it cannot establish an anatomical or experiential equivalent."
      },
      "quiz": {
        "q": "An experiment uses DPO with LoRA. Which description is correct?",
        "options": [
          "LoRA supplies human preferences and DPO allocates GPU memory.",
          "DPO defines a preference objective; LoRA specifies a restricted parameter-update form.",
          "DPO and LoRA are two names for the same method."
        ],
        "answer": 1,
        "why": "Training objectives and the parameterization of updates are different axes that can be combined."
      }
    },
    {
      "id": "data",
      "layerId": "assurance",
      "title": "Data / Knowledge",
      "question": "What evidence supports every layer?",
      "summary": "Record where data came from, whether access is allowed and how it is used for training, retrieval and evaluation.",
      "conceptIds": [
        "datasets",
        "synthetic-data",
        "web",
        "documents",
        "databases",
        "apis",
        "rag",
        "knowledge-base"
      ],
      "brainIds": [],
      "example": {
        "input": "A document with author, timestamp and usage conditions.",
        "action": "Track its provenance through ingestion and retrieval.",
        "output": "A source-linked training or evidence record.",
        "limitation": "Documented provenance does not itself prove accuracy."
      },
      "comparison": {
        "job": "No anatomical equivalent is assigned.",
        "biology": "Brain comparisons belong to particular functions or learning mechanisms, not to this software or infrastructure category.",
        "ai": "Datasets, synthetic examples and external sources have different roles. Retrieved information is not automatically a training example or a verified fact.",
        "difference": "A category, framework or implementation layer is not a brain structure. Use the related Mind function to explore a biological comparison.",
        "evidence": "no anatomical counterpart",
        "sourceIds": [
          "bridge-foundation",
          "bridge-rag"
        ]
      },
      "research": {
        "question": "Does a data change improve generalization rather than leak evaluation answers?",
        "metric": "Measure held-out task performance, contamination risk and source coverage.",
        "boundary": "The proposed test evaluates engineering behavior; it cannot establish an anatomical or experiential equivalent."
      },
      "quiz": {
        "q": "You want to test generalization to unseen customers. Where should one customer’s related records go?",
        "options": [
          "Spread them across train and test to make scores higher.",
          "Copy all records into every split.",
          "Keep that customer’s records in one split under the chosen customer-disjoint design."
        ],
        "answer": 2,
        "why": "Grouping related records prevents that particular leakage route. Other leakage and sampling risks still need checking."
      }
    },
    {
      "id": "reliability",
      "layerId": "assurance",
      "title": "Safety / Reliability / Evaluation",
      "question": "How do we test and govern the system?",
      "summary": "Evaluate useful behavior and failures while protecting people, information and system boundaries.",
      "conceptIds": [
        "alignment",
        "guardrails",
        "security",
        "privacy",
        "robustness",
        "monitor",
        "evals",
        "verify",
        "explainability",
        "red-teaming"
      ],
      "brainIds": [],
      "example": {
        "input": "A helpful task plus adversarial instructions in a retrieved page.",
        "action": "Keep data separate from trusted instructions; test allowed actions.",
        "output": "A task result with blocked unauthorized access.",
        "limitation": "Passing a finite test suite does not prove universal safety."
      },
      "comparison": {
        "job": "No anatomical equivalent is assigned.",
        "biology": "Brain comparisons belong to particular functions or learning mechanisms, not to this software or infrastructure category.",
        "ai": "Guardrails, security, privacy and evaluations are distinct responsibilities across the system. They cannot be assigned to one biological safety circuit.",
        "difference": "A category, framework or implementation layer is not a brain structure. Use the related Mind function to explore a biological comparison.",
        "evidence": "no anatomical counterpart",
        "sourceIds": [
          "bridge-foundation"
        ]
      },
      "research": {
        "question": "Which check prevents a specified failure, and what does it miss?",
        "metric": "Measure detected failures, misses, false alarms, task utility and intervention cost.",
        "boundary": "The proposed test evaluates engineering behavior; it cannot establish an anatomical or experiential equivalent."
      },
      "quiz": {
        "q": "An application passes 200 adversarial tests. What can it report?",
        "options": [
          "The tested cases and results, with the remaining scope and limitations.",
          "Universal safety against all future attacks.",
          "That monitoring and access controls are no longer necessary."
        ],
        "answer": 0,
        "why": "Finite evaluation supplies evidence about specified cases; it is not proof of universal safety."
      }
    }
  ],
  "concepts": [
    {
      "id": "vision",
      "name": "Computer Vision",
      "sectionId": "perception",
      "kind": "Field / capability",
      "definition": "Extract useful structure from images.",
      "input": "Pixels or image patches.",
      "operation": "Detect, classify or locate visual patterns.",
      "output": "Labels, regions or representations.",
      "limitation": "Ambiguous or shifted images can mislead the model.",
      "example": "Locate the total line on an invoice image.",
      "related": [
        {
          "id": "vlm",
          "relation": "can be supported by"
        },
        {
          "id": "transformer",
          "relation": "can use"
        }
      ],
      "sourceIds": [
        "vit"
      ],
      "aliases": [
        "Vision"
      ],
      "legacyId": "vision"
    },
    {
      "id": "video",
      "name": "Video Understanding",
      "sectionId": "perception",
      "kind": "Capability",
      "definition": "Interpret visual information across time.",
      "input": "An ordered sequence of frames.",
      "operation": "Relate objects and changes between frames.",
      "output": "Events, tracks or temporal descriptions.",
      "limitation": "Skipped frames can hide a decisive event.",
      "example": "Distinguish picking up a cup from putting it down.",
      "related": [
        {
          "id": "vision",
          "relation": "extends over time"
        }
      ],
      "sourceIds": [
        "qwen-omni"
      ],
      "aliases": [],
      "legacyId": "video"
    },
    {
      "id": "audio",
      "name": "Speech / Audio Understanding",
      "sectionId": "perception",
      "kind": "Capability",
      "definition": "Extract useful patterns from sound, including speech and other events.",
      "input": "A recorded waveform.",
      "operation": "Encode temporal and frequency patterns.",
      "output": "Sound events, speech representations or descriptions.",
      "limitation": "Noise and unfamiliar accents or sounds can cause errors.",
      "example": "Separate a doorbell from the words spoken afterward.",
      "related": [
        {
          "id": "speech",
          "relation": "includes transcription tasks"
        }
      ],
      "sourceIds": [
        "whisper",
        "qwen-omni"
      ],
      "aliases": [
        "Speech / Audio",
        "Audio Understanding"
      ],
      "legacyId": "audio"
    },
    {
      "id": "speech",
      "name": "Speech Recognition",
      "sectionId": "perception",
      "kind": "Capability",
      "definition": "Convert spoken audio into a text transcription.",
      "input": "Speech waveform.",
      "operation": "Estimate the spoken token sequence.",
      "output": "Transcript with optional timing or confidence.",
      "limitation": "A fluent transcript may contain substitutions.",
      "example": "Transcribe “fifteen” and inspect whether noise caused “fifty.”",
      "related": [
        {
          "id": "audio",
          "relation": "is a task within"
        },
        {
          "id": "language",
          "relation": "can supply input to"
        }
      ],
      "sourceIds": [
        "whisper"
      ],
      "aliases": [
        "ASR",
        "Automatic Speech Recognition"
      ],
      "legacyId": "speech"
    },
    {
      "id": "multimodal",
      "name": "Multimodal AI",
      "sectionId": "perception",
      "kind": "Capability / system category",
      "definition": "Work with more than one form of information, such as text, images or sound. These forms are called modalities.",
      "input": "Text, images, audio or other supported signals.",
      "operation": "Process their representations and relevant relationships.",
      "output": "A joint interpretation or output in supported modalities.",
      "limitation": "A system can accept two modalities without reasoning reliably across them.",
      "example": "Compare a spoken instruction with an attached diagram.",
      "related": [
        {
          "id": "multimodal-model",
          "relation": "can be implemented with"
        },
        {
          "id": "sensor-fusion",
          "relation": "can use"
        }
      ],
      "sourceIds": [
        "qwen-omni"
      ],
      "aliases": [
        "Multimodal Models"
      ],
      "legacyId": "multimodal"
    },
    {
      "id": "sensor-fusion",
      "name": "Sensor Fusion",
      "sectionId": "perception",
      "kind": "Method",
      "definition": "Combine measurements from different sensors to estimate the same thing, such as position or movement.",
      "input": "Measurements plus assumptions about their noise.",
      "operation": "Weight or reconcile evidence concerning the same state.",
      "output": "An estimate with uncertainty.",
      "limitation": "Correlated errors or mismatched events can invalidate simple averaging.",
      "example": "Combine position estimates 10 and 14 with weights .75/.25 to get 11.",
      "related": [
        {
          "id": "uncertainty",
          "relation": "should retain"
        },
        {
          "id": "embodied",
          "relation": "supports"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": []
    },
    {
      "id": "vlm",
      "name": "Vision–Language Model",
      "sectionId": "model-types",
      "kind": "Model category",
      "definition": "A model that relates visual and language information.",
      "input": "Images and text in its supported interface.",
      "operation": "Align or jointly process visual and textual representations.",
      "output": "Similarity scores, answers or generated text, depending on design.",
      "limitation": "Not every VLM generates language or accepts video.",
      "example": "Match “red bus” to candidate images.",
      "related": [
        {
          "id": "vision",
          "relation": "supports"
        },
        {
          "id": "llm",
          "relation": "may incorporate"
        }
      ],
      "sourceIds": [
        "clip"
      ],
      "aliases": [
        "VLM",
        "VLMs",
        "Vision + Language"
      ]
    },
    {
      "id": "tools",
      "name": "Tool Use",
      "sectionId": "action",
      "kind": "System capability",
      "definition": "Use an external operation to obtain information or change something.",
      "input": "A task and available tool interfaces.",
      "operation": "Select an operation, supply arguments and inspect its result.",
      "output": "An observation or an executed change.",
      "limitation": "A tool request needs authorization and can fail.",
      "example": "Call a calculator for 17 × 19 and read 323.",
      "related": [
        {
          "id": "function-calling",
          "relation": "can express a request through"
        },
        {
          "id": "agent",
          "relation": "can participate in"
        }
      ],
      "sourceIds": [
        "react"
      ],
      "aliases": [
        "Tools / Actions",
        "Tool Calling"
      ],
      "legacyId": "tools"
    },
    {
      "id": "function-calling",
      "name": "Function Calling",
      "sectionId": "action",
      "kind": "Interface mechanism",
      "definition": "Write a structured request naming an operation and the information it needs. The application decides whether and how to run it.",
      "input": "Tool schemas and task context.",
      "operation": "Produce structured arguments for an eligible function.",
      "output": "A function-call request for the application to handle.",
      "limitation": "Well-formed arguments neither authorize nor execute the operation.",
      "example": "Request lookup_order with order ID 42. The application checks permission, performs the lookup and returns the result.",
      "related": [
        {
          "id": "tools",
          "relation": "can request"
        },
        {
          "id": "apis",
          "relation": "can invoke through an adapter"
        }
      ],
      "sourceIds": [
        "mcp",
        "react"
      ],
      "aliases": []
    },
    {
      "id": "computer-use",
      "name": "Computer Use",
      "sectionId": "action",
      "kind": "Interaction capability",
      "definition": "Operate software through its visible controls or accessibility interface.",
      "input": "Screen or interface state and an allowed task.",
      "operation": "Choose interface actions and inspect the changed state.",
      "output": "A click, typed entry or completed interface step.",
      "limitation": "Layout changes and ambiguous controls can cause mistakes.",
      "example": "Open a folder, select a file and verify its name before moving it.",
      "related": [
        {
          "id": "tools",
          "relation": "is a form of"
        },
        {
          "id": "verify",
          "relation": "needs suitable result"
        }
      ],
      "sourceIds": [
        "computer-use-docs"
      ],
      "aliases": []
    },
    {
      "id": "robotics",
      "name": "Robotics",
      "sectionId": "action",
      "kind": "Field",
      "definition": "Design systems that sense and act in the physical world.",
      "input": "Sensors, a task and actuator limits.",
      "operation": "Estimate state, plan or select controls, then observe feedback.",
      "output": "Physical motion and new measurements.",
      "limitation": "Physical uncertainty and safety constraints cannot be treated as text alone.",
      "example": "Stop a gripper when contact force exceeds its allowed threshold.",
      "related": [
        {
          "id": "embodied",
          "relation": "overlaps with"
        },
        {
          "id": "policy",
          "relation": "uses"
        }
      ],
      "sourceIds": [
        "rt2"
      ],
      "aliases": []
    },
    {
      "id": "embodied",
      "name": "Embodied AI",
      "sectionId": "action",
      "kind": "System category",
      "definition": "AI whose behavior is coupled to a body and environment.",
      "input": "Sensory observations and possible bodily actions.",
      "operation": "Learn or select actions whose consequences change later observations.",
      "output": "Actions and updated evidence.",
      "limitation": "A simulation result may not transfer to real hardware.",
      "example": "Move a camera to see the side of an object.",
      "related": [
        {
          "id": "robotics",
          "relation": "can be realized in"
        },
        {
          "id": "sensor-fusion",
          "relation": "can use"
        }
      ],
      "sourceIds": [
        "rt2"
      ],
      "aliases": [
        "Embodied Sensing & Control"
      ],
      "legacyId": "embodied"
    },
    {
      "id": "nlp",
      "name": "Natural Language Processing",
      "sectionId": "language",
      "kind": "Field",
      "definition": "Computational methods for working with human language.",
      "input": "Text or language representations.",
      "operation": "Analyze, transform, retrieve or generate language.",
      "output": "Task-dependent structured or linguistic output.",
      "limitation": "NLP is a field, not another name for an LLM.",
      "example": "Extract dates using rules or a trained model.",
      "related": [
        {
          "id": "llm",
          "relation": "can use"
        },
        {
          "id": "extraction",
          "relation": "includes"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": [
        "NLP"
      ]
    },
    {
      "id": "language-understanding",
      "name": "Language Understanding",
      "sectionId": "language",
      "kind": "Capability",
      "definition": "Interpret meaning relevant to a language task.",
      "input": "An utterance and relevant context.",
      "operation": "Resolve references, roles or intent.",
      "output": "An interpretation usable by the application.",
      "limitation": "Correct wording alone does not establish general understanding.",
      "example": "Resolve “move it” to the file discussed in the previous sentence.",
      "related": [
        {
          "id": "nlp",
          "relation": "is studied within"
        },
        {
          "id": "context",
          "relation": "depends on supplied"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": []
    },
    {
      "id": "extraction",
      "name": "Information Extraction",
      "sectionId": "language",
      "kind": "Capability",
      "definition": "Turn information in unstructured content into named fields or relations.",
      "input": "A document and a target schema.",
      "operation": "Identify and normalize the requested evidence.",
      "output": "Structured records linked to source passages.",
      "limitation": "Missing facts must not be filled with invented values.",
      "example": "Extract vendor, date and total from an invoice.",
      "related": [
        {
          "id": "nlp",
          "relation": "is a task within"
        },
        {
          "id": "knowledge-graph",
          "relation": "can populate"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": [
        "Extraction"
      ]
    },
    {
      "id": "krr",
      "name": "Knowledge Representation / KRR",
      "sectionId": "language",
      "kind": "Field / method family",
      "definition": "Represent entities, facts and rules so a system can query or reason over them.",
      "input": "Statements, relationships and inference rules.",
      "operation": "Encode them in a representation and apply supported inference.",
      "output": "Queries, derived facts or consistency findings.",
      "limitation": "Conclusions depend on the encoded assumptions and facts.",
      "example": "From all approved invoices require signatures and invoice 7 is approved, infer its signature requirement.",
      "related": [
        {
          "id": "logic",
          "relation": "can use"
        },
        {
          "id": "knowledge-graph",
          "relation": "can use a representation such as"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": [
        "Knowledge Representation",
        "Knowledge Representation and Reasoning",
        "KRR"
      ]
    },
    {
      "id": "knowledge-graph",
      "name": "Knowledge Graphs",
      "sectionId": "language",
      "kind": "Representation / data structure",
      "definition": "Store things as named nodes and their relationships as labeled links in a graph.",
      "input": "Entities and sourced relationships.",
      "operation": "Create or query entities and typed edges, retaining source information.",
      "output": "Connected facts or query results.",
      "limitation": "An edge can be outdated, uncertain or incorrectly asserted.",
      "example": "Connect supplier A → supplied → order 42.",
      "related": [
        {
          "id": "krr",
          "relation": "is a representation within"
        },
        {
          "id": "retrieval",
          "relation": "can support"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": [
        "Knowledge Graph"
      ]
    },
    {
      "id": "reasoning",
      "name": "Reasoning",
      "sectionId": "thinking",
      "kind": "Capability",
      "definition": "Derive or evaluate conclusions using evidence, premises or intermediate steps.",
      "input": "A question, premises and constraints.",
      "operation": "Apply appropriate inferential operations.",
      "output": "A conclusion with a checkable basis.",
      "limitation": "A plausible explanation can conceal an invalid step.",
      "example": "If all three deliveries are late, reject the claim that at least one was on time.",
      "related": [
        {
          "id": "logic",
          "relation": "can use"
        },
        {
          "id": "search",
          "relation": "can use"
        },
        {
          "id": "verify",
          "relation": "should be checked with"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": [],
      "legacyId": "reasoning"
    },
    {
      "id": "search",
      "name": "Search",
      "sectionId": "thinking",
      "kind": "Method family",
      "definition": "Explore candidate states or records to find something satisfying a query or goal.",
      "input": "A search space, allowed moves or query, and stopping rule.",
      "operation": "Expand, rank or retrieve candidates.",
      "output": "A solution, record set or reported failure.",
      "limitation": "Limited search can miss a useful candidate.",
      "example": "Explore two route branches and keep the feasible one.",
      "related": [
        {
          "id": "planning",
          "relation": "can support"
        },
        {
          "id": "retrieval",
          "relation": "includes record-finding methods such as"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": []
    },
    {
      "id": "logic",
      "name": "Logic / Symbolic AI",
      "sectionId": "thinking",
      "kind": "Method family",
      "definition": "Manipulate explicit symbols and rules of inference.",
      "input": "Facts, logical formulas and rules.",
      "operation": "Check consistency or derive permitted consequences.",
      "output": "A proof, inferred fact or unsatisfied constraint.",
      "limitation": "Valid inference from false premises can yield a false conclusion.",
      "example": "Apply “if paid then release” only after paid is established.",
      "related": [
        {
          "id": "krr",
          "relation": "operates on"
        },
        {
          "id": "reasoning",
          "relation": "can implement"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": [
        "Logic",
        "Symbolic AI"
      ]
    },
    {
      "id": "causal",
      "name": "Causal AI",
      "sectionId": "thinking",
      "kind": "Method family",
      "definition": "Build explicit models of how actively changing one factor could change another, rather than relying only on patterns that occur together.",
      "input": "Observations, interventions and a proposed causal structure.",
      "operation": "Estimate intervention effects or counterfactual outcomes.",
      "output": "A qualified causal estimate or prediction.",
      "limitation": "Correlation alone generally cannot identify the required causal effect.",
      "example": "Compare changing a price with merely observing stores that chose that price.",
      "related": [
        {
          "id": "counterfactuals",
          "relation": "can support"
        },
        {
          "id": "probabilistic",
          "relation": "can use"
        }
      ],
      "sourceIds": [
        "causal"
      ],
      "aliases": [
        "Causal reasoning"
      ]
    },
    {
      "id": "probabilistic",
      "name": "Probabilistic AI",
      "sectionId": "thinking",
      "kind": "Method family",
      "definition": "Represent uncertainty with probabilities and update it using a model.",
      "input": "Prior assumptions and observations.",
      "operation": "Compute likelihoods, posteriors or expected outcomes.",
      "output": "A distribution or probabilistic decision.",
      "limitation": "Bad assumptions can yield precise-looking but misleading probabilities.",
      "example": "Of 100 devices, 20 are faulty; 16 faulty and 16 healthy devices beep, so a beeping device has 16/32 = 50% fault probability in this example.",
      "related": [
        {
          "id": "uncertainty",
          "relation": "represents"
        },
        {
          "id": "belief-updating",
          "relation": "can implement"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": []
    },
    {
      "id": "optimization",
      "name": "Optimization",
      "sectionId": "thinking",
      "kind": "Mathematical method",
      "definition": "Choose the best available settings or decisions for a stated goal while respecting limits.",
      "input": "An objective, decision variables and constraints.",
      "operation": "Search or update variables toward a better feasible solution.",
      "output": "A candidate optimum and any available bounds.",
      "limitation": "The objective may omit what matters; a local optimum need not be global.",
      "example": "Choose a two-worker schedule that covers the required shifts without exceeding the overtime limit.",
      "related": [
        {
          "id": "planning",
          "relation": "can support"
        },
        {
          "id": "resource-allocation",
          "relation": "can solve problems in"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": []
    },
    {
      "id": "decision",
      "name": "Decision Making",
      "sectionId": "thinking",
      "kind": "Capability",
      "definition": "Choose among actions using goals, evidence and consequences.",
      "input": "Available actions, uncertainties and objectives.",
      "operation": "Compare feasible alternatives under a stated decision rule.",
      "output": "A selected option.",
      "limitation": "Expected-value decisions depend on estimates and risk preferences.",
      "example": "Prefer a certain 4 over a risky option with expected return 3 when maximizing expectation.",
      "related": [
        {
          "id": "policy",
          "relation": "can be implemented by"
        },
        {
          "id": "value",
          "relation": "can be informed by"
        }
      ],
      "sourceIds": [
        "aima",
        "rl"
      ],
      "aliases": []
    },
    {
      "id": "planning",
      "name": "Planning / Replanning",
      "sectionId": "thinking",
      "kind": "Capability",
      "definition": "Construct or revise actions that can reach a goal while meeting constraints.",
      "input": "Current state, goal, possible actions and constraints.",
      "operation": "Evaluate action sequences and revise them when evidence changes.",
      "output": "An ordered or conditional plan.",
      "limitation": "A feasible plan still requires execution and monitoring.",
      "example": "When a road closes, replace the affected step while preserving the destination.",
      "related": [
        {
          "id": "search",
          "relation": "can use"
        },
        {
          "id": "simulation",
          "relation": "can use"
        },
        {
          "id": "tools",
          "relation": "can request execution through"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": [
        "Planning",
        "Replanning"
      ],
      "legacyId": "planning"
    },
    {
      "id": "attention",
      "name": "Attention",
      "sectionId": "attention",
      "kind": "Model operation",
      "definition": "Combine information by giving available numerical representations different weights for the current calculation.",
      "input": "Values containing information to mix, Keys describing matching features, and Queries specifying what to match against.",
      "operation": "Score matches, normalize weights and combine values.",
      "output": "Weighted representations.",
      "limitation": "Weights do not verify facts or describe all human attention.",
      "example": "Weights .75 and .25 over values 8 and 0 give 6.",
      "related": [
        {
          "id": "self-attention",
          "relation": "has a form called"
        },
        {
          "id": "cross-attention",
          "relation": "has a form called"
        },
        {
          "id": "transformer",
          "relation": "is used inside"
        }
      ],
      "sourceIds": [
        "transformer"
      ],
      "aliases": [],
      "legacyId": "attention"
    },
    {
      "id": "self-attention",
      "name": "Self-Attention",
      "sectionId": "attention",
      "kind": "Model operation",
      "definition": "Let each permitted position in one sequence combine information from positions in that same sequence.",
      "input": "One sequence of representations and an attention mask.",
      "operation": "Build Queries, Keys and Values from the same sequence. Score matches and mix Values only across positions allowed by the attention mask.",
      "output": "Contextualized sequence representations.",
      "limitation": "A causal mask limits access to later positions.",
      "example": "At an answer position, combine evidence from earlier prompt tokens.",
      "related": [
        {
          "id": "attention",
          "relation": "is a form of"
        },
        {
          "id": "transformer",
          "relation": "is used by"
        }
      ],
      "sourceIds": [
        "transformer"
      ],
      "aliases": []
    },
    {
      "id": "cross-attention",
      "name": "Cross-Attention",
      "sectionId": "attention",
      "kind": "Model operation",
      "definition": "Let one set of representations read and combine information from a different set.",
      "input": "Query representations and a separate source set.",
      "operation": "Weight and read source information for each query.",
      "output": "Updated query-side representations.",
      "limitation": "Separate streams do not guarantee correctly aligned meaning.",
      "example": "While translating, the output words can draw information from a separately encoded source sentence.",
      "related": [
        {
          "id": "attention",
          "relation": "is a form of"
        },
        {
          "id": "multimodal",
          "relation": "can help implement"
        }
      ],
      "sourceIds": [
        "transformer"
      ],
      "aliases": []
    },
    {
      "id": "gating",
      "name": "Routing / Gating",
      "sectionId": "attention",
      "kind": "Selection mechanism",
      "definition": "Choose which processing path or components receive information.",
      "input": "Input features, eligible paths and a routing rule.",
      "operation": "Select, weight or block paths.",
      "output": "Selected components or routed work.",
      "limitation": "Model-expert gating and service-request routing occur at different layers.",
      "example": "Route audio to an audio encoder rather than a text-only parser.",
      "related": [
        {
          "id": "moe",
          "relation": "is used in"
        },
        {
          "id": "serving-routing",
          "relation": "must be distinguished by layer from"
        }
      ],
      "sourceIds": [
        "qwen-omni",
        "deepseek"
      ],
      "aliases": [
        "Information Routing",
        "Routing",
        "Gating",
        "Routing / Gating"
      ],
      "legacyId": "gating"
    },
    {
      "id": "salience",
      "name": "Salience",
      "sectionId": "attention",
      "kind": "Priority signal",
      "definition": "A task-specific signal of which information should stand out and receive priority.",
      "input": "Events or features and a defined priority criterion.",
      "operation": "Assign relative importance.",
      "output": "A ranked or highlighted set.",
      "limitation": "Visually striking or surprising information need not be relevant.",
      "example": "Flag a new deadline change above a repeated greeting.",
      "related": [
        {
          "id": "attention-control",
          "relation": "can inform"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": []
    },
    {
      "id": "context",
      "name": "Working Context",
      "sectionId": "context",
      "kind": "Available information",
      "definition": "Information currently supplied to a model or available to the active decision step.",
      "input": "Instructions, records, observations and tool results.",
      "operation": "Present a selected set within the system’s capacity.",
      "output": "The information the current computation can use.",
      "limitation": "Saved but omitted information is not automatically available.",
      "example": "Include the new deadline and its source in the current request.",
      "related": [
        {
          "id": "context-window",
          "relation": "has a capacity constraint"
        },
        {
          "id": "manager",
          "relation": "is assembled by"
        },
        {
          "id": "current-plan",
          "relation": "can include"
        }
      ],
      "sourceIds": [
        "context",
        "hf-cache"
      ],
      "aliases": [],
      "legacyId": "context"
    },
    {
      "id": "context-window",
      "name": "Context Window",
      "sectionId": "context",
      "kind": "Capacity limit",
      "definition": "The limit on how much sequence information a model can handle in a request, measured using that model’s token and serving rules.",
      "input": "Tokenized input and generated positions.",
      "operation": "Enforce model and serving limits.",
      "output": "An accepted request or a length constraint.",
      "limitation": "Capacity does not establish reliable retrieval from every position.",
      "example": "Check whether a long document plus requested output fits the configured limit.",
      "related": [
        {
          "id": "context",
          "relation": "constrains"
        },
        {
          "id": "tokens",
          "relation": "has capacity commonly measured in"
        }
      ],
      "sourceIds": [
        "context",
        "hf-cache"
      ],
      "aliases": []
    },
    {
      "id": "current-state",
      "name": "Current State",
      "sectionId": "context",
      "kind": "Task record",
      "definition": "The present working description of task progress and relevant conditions.",
      "input": "Observations, completed steps and unresolved facts.",
      "operation": "Maintain an explicit current record.",
      "output": "State available for the next decision.",
      "limitation": "The record can disagree with the actual environment.",
      "example": "Record that a file was requested, but not yet confirmed uploaded.",
      "related": [
        {
          "id": "state-management",
          "relation": "is maintained by"
        },
        {
          "id": "environment",
          "relation": "describes an estimate of"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": [
        "Current State"
      ]
    },
    {
      "id": "current-goal",
      "name": "Current Goal",
      "sectionId": "context",
      "kind": "Task objective",
      "definition": "The outcome currently directing action.",
      "input": "A user request and accepted constraints.",
      "operation": "Represent success and stopping conditions.",
      "output": "A goal against which options can be checked.",
      "limitation": "A vague or conflicting goal leads to ambiguous success.",
      "example": "“Find three sourced alternatives under the budget” defines a bounded goal.",
      "related": [
        {
          "id": "goal-management",
          "relation": "is maintained by"
        },
        {
          "id": "planning",
          "relation": "guides"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": [
        "Current Goal"
      ]
    },
    {
      "id": "rag",
      "name": "Retrieval-Augmented Generation",
      "sectionId": "memory",
      "kind": "System method",
      "definition": "Retrieve external information and supply it to a generator.",
      "input": "A query, retrievable records and a generation model.",
      "operation": "Retrieve relevant passages and condition generation on them.",
      "output": "A response using the supplied evidence.",
      "limitation": "Retrieval can miss, mis-rank or supply false evidence.",
      "example": "Retrieve a policy clause before answering a refund question.",
      "related": [
        {
          "id": "retrieval",
          "relation": "uses"
        },
        {
          "id": "context",
          "relation": "supplies"
        },
        {
          "id": "verify",
          "relation": "still needs"
        }
      ],
      "sourceIds": [
        "rag"
      ],
      "aliases": [
        "RAG"
      ],
      "legacyId": "rag"
    },
    {
      "id": "retrieval",
      "name": "Retrieval",
      "sectionId": "memory",
      "kind": "Information-access operation",
      "definition": "Find records relevant to a query or access key.",
      "input": "A query and searchable collection.",
      "operation": "Match, filter and rank records.",
      "output": "Candidate records with identifiers or scores.",
      "limitation": "High similarity is not proof that a record answers the question.",
      "example": "Retrieve invoices for supplier A in September.",
      "related": [
        {
          "id": "search",
          "relation": "is a form of"
        },
        {
          "id": "rag",
          "relation": "is used by"
        },
        {
          "id": "vector-db",
          "relation": "can use"
        }
      ],
      "sourceIds": [
        "rag",
        "sentence"
      ],
      "aliases": []
    },
    {
      "id": "memory",
      "name": "Agent Memory",
      "sectionId": "memory",
      "kind": "System storage responsibility",
      "definition": "Retain useful information beyond one model call and make it retrievable later.",
      "input": "Events, facts or decisions selected for storage.",
      "operation": "Write, update, retrieve and expire records.",
      "output": "Persistent records available to future steps.",
      "limitation": "Storage does not guarantee correct retrieval or faithful recollection.",
      "example": "Save a confirmed preference with its date and source.",
      "related": [
        {
          "id": "episodic-memory",
          "relation": "can organize"
        },
        {
          "id": "semantic-memory",
          "relation": "can organize"
        },
        {
          "id": "retrieval",
          "relation": "requires"
        }
      ],
      "sourceIds": [
        "rag",
        "llamaindex"
      ],
      "aliases": [
        "Persistent Memory"
      ],
      "legacyId": "memory"
    },
    {
      "id": "episodic-memory",
      "name": "Episodic Memory",
      "sectionId": "memory",
      "kind": "Software memory organization",
      "definition": "Store records of particular events with their context.",
      "input": "An event, time, participants and outcome.",
      "operation": "Save a trace and retrieve by relevant cues.",
      "output": "An event-specific record.",
      "limitation": "Software logs are a functional comparison, not human recollection.",
      "example": "Retrieve what tool was used when yesterday’s export failed.",
      "related": [
        {
          "id": "memory",
          "relation": "is one organization for"
        },
        {
          "id": "semantic-memory",
          "relation": "differs from"
        }
      ],
      "sourceIds": [
        "llamaindex"
      ],
      "aliases": []
    },
    {
      "id": "semantic-memory",
      "name": "Semantic Memory",
      "sectionId": "memory",
      "kind": "Software memory organization",
      "definition": "Organize relatively general facts or concepts rather than one event trace.",
      "input": "Facts, definitions and their provenance.",
      "operation": "Store or learn reusable information.",
      "output": "Knowledge available across tasks.",
      "limitation": "An external fact store and knowledge in model weights have different update mechanisms.",
      "example": "Keep “supplier A’s payment term is 30 days” separate from yesterday’s call log.",
      "related": [
        {
          "id": "memory",
          "relation": "is one organization for"
        },
        {
          "id": "semantic",
          "relation": "requires the distinction explained in"
        }
      ],
      "sourceIds": [
        "rag",
        "foundation"
      ],
      "aliases": [
        "Semantic Memory"
      ]
    },
    {
      "id": "embeddings",
      "name": "Embeddings",
      "sectionId": "memory",
      "kind": "Numerical representation",
      "definition": "Represent an item, such as a word, passage or image, as a list of numbers a model can process or compare. That list is a vector.",
      "input": "A token, passage, image or other item.",
      "operation": "Look up or compute a learned vector.",
      "output": "A numerical representation.",
      "limitation": "Nearby vectors need not imply factual equivalence or entailment.",
      "example": "Turn a question and saved passages into vectors, then rank the passages by the chosen similarity measure.",
      "related": [
        {
          "id": "retrieval",
          "relation": "can support"
        },
        {
          "id": "tokens",
          "relation": "can represent"
        },
        {
          "id": "vector-db",
          "relation": "can be indexed by"
        }
      ],
      "sourceIds": [
        "sentence",
        "transformer"
      ],
      "aliases": []
    },
    {
      "id": "web",
      "name": "Web",
      "sectionId": "external-knowledge",
      "kind": "External information source",
      "definition": "Network-accessible pages and resources that may provide fresh evidence.",
      "input": "A URL or search query.",
      "operation": "Fetch permitted resources and inspect provenance.",
      "output": "Page content with source and retrieval context.",
      "limitation": "A current page can still be false, incomplete or malicious.",
      "example": "Read the official policy page and record its update date.",
      "related": [
        {
          "id": "retrieval",
          "relation": "can be accessed through"
        },
        {
          "id": "verify",
          "relation": "can supply evidence for"
        }
      ],
      "sourceIds": [
        "rag"
      ],
      "aliases": []
    },
    {
      "id": "documents",
      "name": "Files / Documents",
      "sectionId": "external-knowledge",
      "kind": "External record",
      "definition": "Stored text, tables, images or other content used as evidence or input.",
      "input": "A file and its format.",
      "operation": "Parse content while retaining structure and provenance.",
      "output": "Usable passages or structured values.",
      "limitation": "Parsing can lose tables, annotations or reading order.",
      "example": "Extract the total from page 3 while preserving its page reference.",
      "related": [
        {
          "id": "extraction",
          "relation": "can be processed by"
        },
        {
          "id": "rag",
          "relation": "can supply"
        }
      ],
      "sourceIds": [
        "datasheets"
      ],
      "aliases": [
        "Files",
        "Documents"
      ]
    },
    {
      "id": "databases",
      "name": "Databases",
      "sectionId": "external-knowledge",
      "kind": "Storage system",
      "definition": "Organize records for controlled querying and updates.",
      "input": "Structured records and a query.",
      "operation": "Apply database operations and access rules.",
      "output": "Matching rows or confirmed updates.",
      "limitation": "Correct queries can return stale or incorrect source records.",
      "example": "Query order 42 rather than ask a language model to remember its status.",
      "related": [
        {
          "id": "apis",
          "relation": "can expose"
        },
        {
          "id": "knowledge-base",
          "relation": "can store"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": []
    },
    {
      "id": "apis",
      "name": "APIs",
      "sectionId": "external-knowledge",
      "kind": "Software interface",
      "definition": "Defined interfaces through which software requests data or operations.",
      "input": "An endpoint, authenticated request and arguments.",
      "operation": "Validate and execute the supported operation.",
      "output": "A structured response or error.",
      "limitation": "Interface access does not grant permission for every action.",
      "example": "Request the order status endpoint with order ID 42.",
      "related": [
        {
          "id": "tools",
          "relation": "can be accessed through"
        },
        {
          "id": "function-calling",
          "relation": "can receive requests expressed through"
        }
      ],
      "sourceIds": [
        "mcp"
      ],
      "aliases": [
        "Application Programming Interfaces"
      ]
    },
    {
      "id": "knowledge-base",
      "name": "Knowledge Bases",
      "sectionId": "external-knowledge",
      "kind": "Curated information collection",
      "definition": "Maintain facts, rules or documents intended to support questions and decisions.",
      "input": "Reviewed records and update rules.",
      "operation": "Organize, version and expose them for lookup.",
      "output": "A queryable body of knowledge.",
      "limitation": "Curation reduces some errors but does not guarantee completeness.",
      "example": "Maintain current policies with superseded versions clearly marked.",
      "related": [
        {
          "id": "databases",
          "relation": "can use"
        },
        {
          "id": "knowledge-graph",
          "relation": "can take the form of"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": [
        "Knowledge Base"
      ]
    },
    {
      "id": "vector-db",
      "name": "Vector Database",
      "sectionId": "external-knowledge",
      "kind": "Index / storage system",
      "definition": "Store numerical representations and their records so an application can quickly look for similar items.",
      "input": "Embeddings, identifiers and metadata.",
      "operation": "Index and search by a supported similarity measure.",
      "output": "Ranked approximate or exact nearest matches.",
      "limitation": "A nearest match is not necessarily relevant or authoritative.",
      "example": "Search for passages similar to a question, while filtering out documents older than the current policy.",
      "related": [
        {
          "id": "embeddings",
          "relation": "stores"
        },
        {
          "id": "retrieval",
          "relation": "supports"
        }
      ],
      "sourceIds": [
        "sentence",
        "rag"
      ],
      "aliases": [
        "Vector DB"
      ]
    },
    {
      "id": "controller",
      "name": "Executive Control",
      "sectionId": "executive",
      "kind": "System responsibility",
      "definition": "Coordinate goals, task state and interventions when conditions change.",
      "input": "Goals, current state and monitoring signals.",
      "operation": "Choose whether to continue, check, replan or stop.",
      "output": "A selected intervention and updated task direction.",
      "limitation": "The controller can choose an ineffective intervention.",
      "example": "Pause submission when two authoritative records disagree.",
      "related": [
        {
          "id": "monitor",
          "relation": "uses signals from"
        },
        {
          "id": "manager",
          "relation": "can request"
        },
        {
          "id": "verify",
          "relation": "can request"
        }
      ],
      "sourceIds": [
        "react",
        "aima"
      ],
      "aliases": [
        "Cognitive Control",
        "Executive Control"
      ],
      "legacyId": "controller"
    },
    {
      "id": "goal-management",
      "name": "Goal Management",
      "sectionId": "executive",
      "kind": "Control responsibility",
      "definition": "Maintain objectives and resolve their priority over time.",
      "input": "User goals, constraints and changes.",
      "operation": "Track active goals and check completion criteria.",
      "output": "A current objective and justified stopping rule.",
      "limitation": "An inferred goal can differ from what the user intended.",
      "example": "Keep “draft only” active even when a send tool is available.",
      "related": [
        {
          "id": "current-goal",
          "relation": "maintains"
        },
        {
          "id": "controller",
          "relation": "is part of"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": []
    },
    {
      "id": "state-management",
      "name": "State Management",
      "sectionId": "executive",
      "kind": "Control responsibility",
      "definition": "Keep a coherent record of task progress across steps.",
      "input": "Observations, decisions and action results.",
      "operation": "Apply validated updates to the task state.",
      "output": "Consistent state for the next step.",
      "limitation": "Unconfirmed actions must not be recorded as completed.",
      "example": "Mark upload complete only after the tool confirms success.",
      "related": [
        {
          "id": "current-state",
          "relation": "maintains"
        },
        {
          "id": "monitor",
          "relation": "can supply state to"
        }
      ],
      "sourceIds": [
        "langgraph"
      ],
      "aliases": []
    },
    {
      "id": "manager",
      "name": "Context Engineering",
      "sectionId": "executive",
      "kind": "Design / control responsibility",
      "definition": "Select, organize and refresh the information a model receives.",
      "input": "Task goals, records, tool results and token budget.",
      "operation": "Assemble context with provenance and remove stale or irrelevant material.",
      "output": "A usable model input.",
      "limitation": "A carefully assembled prompt can still be misunderstood.",
      "example": "Replace an old deadline with the verified revision while retaining its source.",
      "related": [
        {
          "id": "context",
          "relation": "assembles"
        },
        {
          "id": "retrieval",
          "relation": "can use"
        }
      ],
      "sourceIds": [
        "context",
        "langgraph"
      ],
      "aliases": [
        "Context Manager"
      ],
      "legacyId": "manager"
    },
    {
      "id": "belief-updating",
      "name": "Belief / State Updating",
      "sectionId": "executive",
      "kind": "Update operation",
      "definition": "Revise an estimate when new observations arrive.",
      "input": "A prior estimate, observation and update rule.",
      "operation": "Combine new evidence with existing assumptions.",
      "output": "A revised belief or state estimate.",
      "limitation": "Correlated or unreliable evidence can distort the update.",
      "example": "A duplicate sensor report must not count as a second independent observation.",
      "related": [
        {
          "id": "uncertainty",
          "relation": "should preserve"
        },
        {
          "id": "current-state",
          "relation": "can revise"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": [
        "Belief Updating",
        "State Updating",
        "Belief / State Updating"
      ]
    },
    {
      "id": "monitor",
      "name": "Monitoring",
      "sectionId": "executive",
      "kind": "Detection responsibility",
      "definition": "Track signals that indicate progress, failure or conflicting information.",
      "input": "Task records, outputs and expected conditions.",
      "operation": "Compare observed behavior with specified checks.",
      "output": "A status or alert requiring interpretation.",
      "limitation": "An alert does not identify the correct remedy.",
      "example": "Flag that a tool timed out before deciding whether to retry.",
      "related": [
        {
          "id": "controller",
          "relation": "can trigger"
        },
        {
          "id": "error-detection",
          "relation": "includes"
        }
      ],
      "sourceIds": [
        "context",
        "langgraph"
      ],
      "aliases": [
        "Interference Monitoring"
      ],
      "legacyId": "monitor"
    },
    {
      "id": "attention-control",
      "name": "Attention Control",
      "sectionId": "executive",
      "kind": "Control responsibility",
      "definition": "Choose what the system should prioritize at the task level.",
      "input": "Goal, candidate evidence and limited processing budget.",
      "operation": "Allocate processing to relevant evidence or subtasks.",
      "output": "A selected focus.",
      "limitation": "Application-level focus is not identical to neural attention weights.",
      "example": "Inspect the changed policy clause before rereading the entire archive.",
      "related": [
        {
          "id": "salience",
          "relation": "can use"
        },
        {
          "id": "attention",
          "relation": "differs in level from"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": []
    },
    {
      "id": "memory-arbitration",
      "name": "Memory Arbitration",
      "sectionId": "executive",
      "kind": "Control responsibility",
      "definition": "Choose among competing stored records.",
      "input": "Conflicting memories with sources and timestamps.",
      "operation": "Compare authority, recency and task relevance.",
      "output": "A selected record or unresolved conflict.",
      "limitation": "The newest record is not always the most authoritative.",
      "example": "Prefer a signed policy revision over a later informal note.",
      "related": [
        {
          "id": "memory",
          "relation": "selects records from"
        },
        {
          "id": "verify",
          "relation": "may require"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": []
    },
    {
      "id": "interference-control",
      "name": "Interference Control",
      "sectionId": "executive",
      "kind": "Control responsibility",
      "definition": "Reduce the influence of information that conflicts with the current task.",
      "input": "Competing instructions or records.",
      "operation": "Separate relevant, superseded and untrusted material.",
      "output": "A task context with clearer priorities.",
      "limitation": "Discarding inconvenient evidence is not legitimate conflict resolution.",
      "example": "Keep last term’s deadline out of the active submission plan.",
      "related": [
        {
          "id": "manager",
          "relation": "can be supported by"
        },
        {
          "id": "monitor",
          "relation": "can be prompted by"
        }
      ],
      "sourceIds": [
        "context"
      ],
      "aliases": []
    },
    {
      "id": "tool-selection",
      "name": "Tool Selection",
      "sectionId": "executive",
      "kind": "Decision operation",
      "definition": "Choose an eligible tool suited to the next information or action need.",
      "input": "Tool capabilities, constraints and task requirements.",
      "operation": "Compare fit, permissions, cost and expected result.",
      "output": "A chosen tool or decision that none is suitable.",
      "limitation": "A tool can be available yet inappropriate.",
      "example": "Choose a calculator for arithmetic and document search for a policy clause.",
      "related": [
        {
          "id": "tools",
          "relation": "selects"
        },
        {
          "id": "policy",
          "relation": "is a case of"
        }
      ],
      "sourceIds": [
        "react"
      ],
      "aliases": []
    },
    {
      "id": "orchestration",
      "name": "Agent Orchestration",
      "sectionId": "executive",
      "kind": "Coordination responsibility",
      "definition": "Manage steps, state and handoffs in an agent system.",
      "input": "Tasks, workers, dependencies and results.",
      "operation": "Dispatch work, collect outputs and enforce stopping conditions.",
      "output": "Coordinated progress and recorded results.",
      "limitation": "More delegated steps can amplify inconsistency or cost.",
      "example": "Start extraction after the document fetch succeeds.",
      "related": [
        {
          "id": "workflow",
          "relation": "can use"
        },
        {
          "id": "multi",
          "relation": "can coordinate"
        }
      ],
      "sourceIds": [
        "langgraph",
        "autogen"
      ],
      "aliases": []
    },
    {
      "id": "task-switching",
      "name": "Task Switching",
      "sectionId": "executive",
      "kind": "Control responsibility",
      "definition": "Change the active task while preserving the information needed to resume.",
      "input": "Two tasks and their saved states.",
      "operation": "Suspend one and load the relevant state for another.",
      "output": "A new active task with recoverable prior progress.",
      "limitation": "Incomplete state transfer can mix instructions across tasks.",
      "example": "Pause drafting to verify a citation, then return to the same paragraph.",
      "related": [
        {
          "id": "state-management",
          "relation": "depends on"
        },
        {
          "id": "goal-management",
          "relation": "coordinates with"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": []
    },
    {
      "id": "prioritization",
      "name": "Prioritization",
      "sectionId": "executive",
      "kind": "Decision operation",
      "definition": "Rank tasks or evidence according to explicit criteria.",
      "input": "Candidates, urgency, importance and constraints.",
      "operation": "Apply a ranking or scheduling rule.",
      "output": "An ordered work list.",
      "limitation": "A convenient score can omit dependencies or fairness concerns.",
      "example": "Check a blocking prerequisite before polishing a completed section.",
      "related": [
        {
          "id": "goal-management",
          "relation": "supports"
        },
        {
          "id": "optimization",
          "relation": "can be formulated using"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": []
    },
    {
      "id": "resource-allocation",
      "name": "Resource Allocation",
      "sectionId": "executive",
      "kind": "Control responsibility",
      "definition": "Distribute limited compute, time, memory or tool access.",
      "input": "Work demands and resource budgets.",
      "operation": "Assign resources under a chosen policy.",
      "output": "An allocation and its measured cost.",
      "limitation": "More resources may not improve a poorly specified task.",
      "example": "Give one additional search call to a missing-source claim.",
      "related": [
        {
          "id": "effort",
          "relation": "includes reasoning-specific"
        },
        {
          "id": "optimization",
          "relation": "can be formulated using"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": [
        "Resource Allocation"
      ]
    },
    {
      "id": "coordination",
      "name": "Multi-Agent Coordination",
      "sectionId": "executive",
      "kind": "Coordination capability",
      "definition": "Arrange interacting agents’ work to reduce conflicts and meet shared constraints.",
      "input": "Agent goals, messages and shared resources.",
      "operation": "Assign responsibilities or negotiate a schedule.",
      "output": "Compatible actions and shared status.",
      "limitation": "Agents can agree on the same wrong premise.",
      "example": "Give one agent document extraction and another independent validation.",
      "related": [
        {
          "id": "multi",
          "relation": "coordinates"
        },
        {
          "id": "negotiation",
          "relation": "can use"
        }
      ],
      "sourceIds": [
        "autogen"
      ],
      "aliases": [
        "Coordination",
        "Multi-Agent Coordination"
      ]
    },
    {
      "id": "effort",
      "name": "Adaptive Reasoning Effort",
      "sectionId": "executive",
      "kind": "Computation policy",
      "definition": "Choose how much reasoning, search or checking to spend.",
      "input": "Task uncertainty, likely benefit and remaining budget.",
      "operation": "Select a bounded amount of additional computation.",
      "output": "A result and measured resource use.",
      "limitation": "Extra computation cannot guarantee access to missing evidence.",
      "example": "Try one independent source check before a costly full rerun.",
      "related": [
        {
          "id": "resource-allocation",
          "relation": "is a specific form of"
        },
        {
          "id": "verify",
          "relation": "can allocate work to"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": [],
      "legacyId": "effort"
    },
    {
      "id": "controlgate",
      "name": "ControlGate",
      "sectionId": "executive",
      "kind": "Research hypothesis",
      "definition": "A local proposal to decide when interference warrants stronger control.",
      "input": "Pre-decision evidence of conflict and available interventions.",
      "operation": "Apply a specified experimental trigger and compare with baselines.",
      "output": "Continue, check or hold decisions.",
      "limitation": "Its benefit, novelty and biological correspondence are unvalidated.",
      "example": "Compare selective checking against always checking at equal total cost.",
      "related": [
        {
          "id": "monitor",
          "relation": "would use signals from"
        },
        {
          "id": "controller",
          "relation": "would recruit"
        }
      ],
      "sourceIds": [
        "context"
      ],
      "aliases": [],
      "legacyId": "controlgate"
    },
    {
      "id": "agent",
      "name": "Agents",
      "sectionId": "agentic",
      "kind": "System category",
      "definition": "Systems that select actions toward goals using observations and task state.",
      "input": "A goal, observations and permitted actions.",
      "operation": "Observe, decide, act and update state.",
      "output": "Actions, observations and progress toward the goal.",
      "limitation": "An agent need not use an LLM; a language model alone is not a complete agent.",
      "example": "A research agent searches, checks and stops when its evidence criterion is met.",
      "related": [
        {
          "id": "tools",
          "relation": "can use"
        },
        {
          "id": "environment",
          "relation": "interacts with"
        },
        {
          "id": "controller",
          "relation": "requires responsibilities described under"
        }
      ],
      "sourceIds": [
        "react",
        "aima"
      ],
      "aliases": [
        "Agent",
        "Agentic AI",
        "Research Agents",
        "Coding Agents"
      ],
      "legacyId": "agent"
    },
    {
      "id": "workflow",
      "name": "Workflows",
      "sectionId": "agentic",
      "kind": "Execution structure",
      "definition": "An explicit arrangement of steps, branches and dependencies.",
      "input": "A trigger, data and step definitions.",
      "operation": "Execute eligible steps and handle results.",
      "output": "A recorded sequence of outcomes.",
      "limitation": "A fixed workflow can fail on an unmodeled situation.",
      "example": "Fetch → extract → validate, with a retry branch on fetch failure.",
      "related": [
        {
          "id": "orchestration",
          "relation": "can implement"
        },
        {
          "id": "agent",
          "relation": "can be used inside"
        }
      ],
      "sourceIds": [
        "langgraph"
      ],
      "aliases": [
        "Workflow"
      ]
    },
    {
      "id": "mcp",
      "name": "Model Context Protocol",
      "sectionId": "agentic",
      "kind": "Protocol",
      "definition": "A standard interface for connecting AI applications with tools, resources and prompts.",
      "input": "A compatible client/server connection and advertised capabilities.",
      "operation": "Exchange structured discovery and operation messages.",
      "output": "Available resources or tool results.",
      "limitation": "MCP is neither a model nor automatic permission to execute a tool.",
      "example": "Discover an approved document-search tool and call its interface.",
      "related": [
        {
          "id": "tools",
          "relation": "can expose"
        },
        {
          "id": "apis",
          "relation": "can connect through adapters"
        }
      ],
      "sourceIds": [
        "mcp"
      ],
      "aliases": [
        "MCP"
      ]
    },
    {
      "id": "langgraph",
      "name": "LangGraph",
      "sectionId": "agentic",
      "kind": "Framework",
      "definition": "Software for building task flows that remember their progress, choose the next step and can pause or resume.",
      "input": "Nodes, transitions and shared state.",
      "operation": "Run graph-defined nodes and transitions over shared state, with supported persistence and orchestration controls.",
      "output": "Updated state and execution results.",
      "limitation": "The framework does not supply a correct goal or trustworthy reasoning.",
      "example": "Pause a graph before an external action and resume with recorded input.",
      "related": [
        {
          "id": "workflow",
          "relation": "implements"
        },
        {
          "id": "state-management",
          "relation": "supports"
        }
      ],
      "sourceIds": [
        "langgraph"
      ],
      "aliases": []
    },
    {
      "id": "autogen",
      "name": "AutoGen",
      "sectionId": "agentic",
      "kind": "Framework",
      "definition": "Software for building interacting agent applications.",
      "input": "Agent roles, message handling and tool definitions.",
      "operation": "Coordinate configured agents and their messages.",
      "output": "Conversation or task outcomes.",
      "limitation": "Role names do not guarantee independent expertise.",
      "example": "Have an analyst propose and a checker test an arithmetic result.",
      "related": [
        {
          "id": "multi",
          "relation": "can implement"
        },
        {
          "id": "coordination",
          "relation": "supports"
        }
      ],
      "sourceIds": [
        "autogen"
      ],
      "aliases": []
    },
    {
      "id": "langchain",
      "name": "LangChain",
      "sectionId": "agentic",
      "kind": "Framework",
      "definition": "Components and interfaces for building model-powered applications and agents.",
      "input": "Models, tools, prompts and application logic.",
      "operation": "Compose calls and supported interactions.",
      "output": "Application responses and tool results.",
      "limitation": "A framework abstraction does not establish output reliability.",
      "example": "Connect a retrieval step to a response generator.",
      "related": [
        {
          "id": "rag",
          "relation": "can help implement"
        },
        {
          "id": "agent",
          "relation": "can help implement"
        }
      ],
      "sourceIds": [
        "langchain"
      ],
      "aliases": []
    },
    {
      "id": "llamaindex",
      "name": "LlamaIndex",
      "sectionId": "agentic",
      "kind": "Framework",
      "definition": "Tools for connecting data with model applications and agent workflows.",
      "input": "Documents, indexes, models and queries.",
      "operation": "Ingest, retrieve and coordinate supported data operations.",
      "output": "Relevant context and model-supported responses.",
      "limitation": "Ingestion quality and source authority remain application responsibilities.",
      "example": "Index policy documents with metadata for later retrieval.",
      "related": [
        {
          "id": "rag",
          "relation": "can help implement"
        },
        {
          "id": "retrieval",
          "relation": "supports"
        }
      ],
      "sourceIds": [
        "llamaindex"
      ],
      "aliases": []
    },
    {
      "id": "multi",
      "name": "Multi-Agent Systems",
      "sectionId": "agentic",
      "kind": "System category",
      "definition": "Systems with multiple interacting agents whose actions or information affect each other.",
      "input": "Agent policies, observations and communication rules.",
      "operation": "Exchange information or act under cooperation or competition.",
      "output": "Joint or individual outcomes.",
      "limitation": "Several model replicas serving independent requests are not automatically multiple agents.",
      "example": "Two agents negotiate use of one shared scheduling resource.",
      "related": [
        {
          "id": "coordination",
          "relation": "may require"
        },
        {
          "id": "distributed",
          "relation": "differs from"
        }
      ],
      "sourceIds": [
        "autogen",
        "aima"
      ],
      "aliases": [
        "Multi-Agent System",
        "Multi-Agent AI"
      ],
      "legacyId": "multi"
    },
    {
      "id": "environment",
      "name": "Environment",
      "sectionId": "agentic",
      "kind": "System boundary",
      "definition": "The world or application state an agent observes and can affect.",
      "input": "Actions and existing world conditions.",
      "operation": "Apply transitions and expose permitted observations.",
      "output": "New observations and consequences.",
      "limitation": "An observation can be partial or delayed.",
      "example": "An order system returns “pending” after a request, not “delivered.”",
      "related": [
        {
          "id": "agent",
          "relation": "is observed and affected by"
        }
      ],
      "sourceIds": [
        "aima",
        "rl"
      ],
      "aliases": [
        "Input / World",
        "Output / World",
        "World"
      ],
      "legacyId": "environment"
    },
    {
      "id": "application",
      "name": "Applications & AI Assistants",
      "sectionId": "agentic",
      "kind": "Product category",
      "definition": "Products package models, interfaces, tools and policies around user tasks.",
      "input": "A human request and product context.",
      "operation": "Coordinate relevant model and software services.",
      "output": "An answer, recommendation or permitted action.",
      "limitation": "A product is not interchangeable with the model it calls.",
      "example": "A copilot uses a model plus editor context and application controls.",
      "related": [
        {
          "id": "agent",
          "relation": "may contain"
        },
        {
          "id": "model",
          "relation": "may use"
        }
      ],
      "sourceIds": [
        "react",
        "foundation"
      ],
      "aliases": [
        "Application / Product",
        "ChatGPT",
        "Copilots",
        "Enterprise AI",
        "AI Assistants",
        "Human / User",
        "AI System"
      ]
    },
    {
      "id": "verify",
      "name": "Verification",
      "sectionId": "metacognition",
      "kind": "Evidence-checking responsibility",
      "definition": "Check a claim against suitable independent evidence or a test.",
      "input": "A claim and a relevant source, calculation or test.",
      "operation": "Compare what is asserted with what the evidence establishes.",
      "output": "Support, contradiction or unresolved uncertainty.",
      "limitation": "A check cannot establish more than its evidence allows.",
      "example": "Recalculate 17 × 19 to reject the claimed result 333.",
      "related": [
        {
          "id": "tools",
          "relation": "can use"
        },
        {
          "id": "evals",
          "relation": "differs in scope from"
        },
        {
          "id": "judges",
          "relation": "differs from self-assessment by"
        },
        {
          "id": "uncertainty",
          "relation": "differs from an estimate of"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": [
        "Self-Evaluation & Verification"
      ],
      "legacyId": "verify"
    },
    {
      "id": "judges",
      "name": "Critics / Judges",
      "sectionId": "metacognition",
      "kind": "Evaluation role",
      "definition": "Assess an answer against stated criteria and report a score or criticism.",
      "input": "A candidate answer and a checklist of evaluation criteria, called a rubric.",
      "operation": "Assess criteria and provide a judgment.",
      "output": "Scores or criticism with reasons.",
      "limitation": "Model judges can share biases and prefer style over correctness.",
      "example": "Score whether an answer cites a source that actually supports it.",
      "related": [
        {
          "id": "evals",
          "relation": "can contribute to"
        },
        {
          "id": "verify",
          "relation": "does not automatically establish"
        }
      ],
      "sourceIds": [
        "judges"
      ],
      "aliases": [
        "Critics",
        "Judges",
        "LLM-as-a-Judge"
      ]
    },
    {
      "id": "uncertainty",
      "name": "Uncertainty",
      "sectionId": "metacognition",
      "kind": "Property / estimate",
      "definition": "Represent limits in knowledge, measurements or predictions.",
      "input": "Evidence and a specified uncertainty model.",
      "operation": "Estimate a distribution, interval or confidence indicator.",
      "output": "A qualified prediction or decision to obtain more evidence.",
      "limitation": "A confidence number can be miscalibrated.",
      "example": "After one beep, estimate fault probability .5 rather than declare certainty.",
      "related": [
        {
          "id": "probabilistic",
          "relation": "can be represented by"
        },
        {
          "id": "verify",
          "relation": "can sometimes be reduced by"
        }
      ],
      "sourceIds": [
        "calibration"
      ],
      "aliases": []
    },
    {
      "id": "reflection",
      "name": "Self-Reflection",
      "sectionId": "metacognition",
      "kind": "Feedback method",
      "definition": "Use a record of errors or feedback to guide later attempts.",
      "input": "A prior attempt and observed feedback.",
      "operation": "Form a revision strategy or update task memory.",
      "output": "A changed next attempt.",
      "limitation": "A verbal reflection can be wrong and need not change model weights.",
      "example": "After an invalid query, record the required field and retry once.",
      "related": [
        {
          "id": "memory",
          "relation": "can write feedback to"
        },
        {
          "id": "training",
          "relation": "differs from parameter learning in"
        }
      ],
      "sourceIds": [
        "reflexion"
      ],
      "aliases": [
        "Self-Reflection"
      ]
    },
    {
      "id": "error-detection",
      "name": "Error Detection",
      "sectionId": "metacognition",
      "kind": "Detection operation",
      "definition": "Identify a mismatch with a specified condition or expected result.",
      "input": "Outputs, constraints or reference values.",
      "operation": "Apply a test for inconsistency or failure.",
      "output": "An error signal or an unresolved suspicion.",
      "limitation": "Failure to detect an error is not proof of correctness.",
      "example": "Check that reported invoice lines add to the stated total.",
      "related": [
        {
          "id": "monitor",
          "relation": "is used in"
        },
        {
          "id": "verify",
          "relation": "can be part of"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": []
    },
    {
      "id": "hallucination",
      "name": "Hallucination",
      "sectionId": "metacognition",
      "kind": "Failure category",
      "definition": "Generated content that is false, fabricated or unsupported in the relevant task.",
      "input": "A generated claim and the task’s evidence standard.",
      "operation": "Assess support or factual correctness.",
      "output": "A flagged unsupported claim or unresolved case.",
      "limitation": "Terminology and measurable definitions differ across tasks.",
      "example": "A response invents a citation that the source database does not contain.",
      "related": [
        {
          "id": "verify",
          "relation": "can be detected by"
        },
        {
          "id": "uncertainty",
          "relation": "is not identical to"
        }
      ],
      "sourceIds": [
        "semantic-entropy"
      ],
      "aliases": []
    },
    {
      "id": "evals",
      "name": "Evals",
      "sectionId": "metacognition",
      "kind": "Evaluation practice",
      "definition": "Measure system behavior on defined tasks and failure cases.",
      "input": "Test cases, reference judgments and metrics.",
      "operation": "Run a recorded evaluation procedure.",
      "output": "Results with task, cost and uncertainty context.",
      "limitation": "A benchmark score does not certify every future interaction.",
      "example": "Measure citation support on held-out documents and report failure examples.",
      "related": [
        {
          "id": "verify",
          "relation": "can use per-case"
        },
        {
          "id": "robustness",
          "relation": "can test"
        }
      ],
      "sourceIds": [
        "judges",
        "nist"
      ],
      "aliases": [
        "Evaluation",
        "Evaluations"
      ]
    },
    {
      "id": "generate",
      "name": "Generative AI",
      "sectionId": "imagination",
      "kind": "Capability category",
      "definition": "Produce new samples such as text, images, sound or video from learned patterns and conditioning.",
      "input": "A prompt or other conditioning information.",
      "operation": "Generate outputs according to a learned model and decoding process.",
      "output": "New content.",
      "limitation": "Realistic output is not evidence that an event happened.",
      "example": "Generate three alternative illustrations of the same idea.",
      "related": [
        {
          "id": "language",
          "relation": "includes"
        },
        {
          "id": "diffusion",
          "relation": "can use"
        }
      ],
      "sourceIds": [
        "ddpm",
        "foundation"
      ],
      "aliases": [
        "GenAI",
        "Generation",
        "Image, Video & Audio Generation"
      ],
      "legacyId": "generate"
    },
    {
      "id": "simulation",
      "name": "World Models",
      "sectionId": "imagination",
      "kind": "Predictive model category",
      "definition": "Represent how an environment may change under actions or over time.",
      "input": "Estimated state and a proposed action.",
      "operation": "Predict a next state or observation.",
      "output": "A predicted transition.",
      "limitation": "Errors compound when predictions feed later predictions.",
      "example": "Predict where a cart will be after moving right.",
      "related": [
        {
          "id": "simulation-run",
          "relation": "can be used in"
        },
        {
          "id": "planning",
          "relation": "can support"
        },
        {
          "id": "search",
          "relation": "can provide transitions for"
        }
      ],
      "sourceIds": [
        "world"
      ],
      "aliases": [
        "World Model",
        "Search & World Models"
      ],
      "legacyId": "simulation"
    },
    {
      "id": "simulation-run",
      "name": "Simulation",
      "sectionId": "imagination",
      "kind": "Computational process",
      "definition": "Run a specified model to explore possible outcomes.",
      "input": "Initial conditions, rules and chosen inputs.",
      "operation": "Advance the model through its stated dynamics.",
      "output": "A hypothetical trajectory.",
      "limitation": "A result is conditional on the model, not a direct observation.",
      "example": "Simulate a blocked route before committing the real robot.",
      "related": [
        {
          "id": "simulation",
          "relation": "can use"
        },
        {
          "id": "counterfactuals",
          "relation": "can investigate"
        }
      ],
      "sourceIds": [
        "world",
        "aima"
      ],
      "aliases": []
    },
    {
      "id": "forecasting",
      "name": "Forecasting",
      "sectionId": "imagination",
      "kind": "Prediction task",
      "definition": "Estimate future values or events from available information.",
      "input": "Historical observations and relevant predictors.",
      "operation": "Apply a forecasting rule and quantify uncertainty.",
      "output": "A forecast for a specified horizon.",
      "limitation": "A good historical fit can fail after conditions change.",
      "example": "Forecast next week’s demand with an interval, not a single guaranteed number.",
      "related": [
        {
          "id": "uncertainty",
          "relation": "should express"
        },
        {
          "id": "simulation",
          "relation": "may use"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": []
    },
    {
      "id": "diffusion",
      "name": "Diffusion",
      "sectionId": "imagination",
      "kind": "Generative method family",
      "definition": "Learn to remove added noise so repeated denoising steps can produce new samples, such as images.",
      "input": "Noise and optional conditioning.",
      "operation": "Train the model to reverse a specified noising process, then apply the supported sampling procedure.",
      "output": "A generated sample.",
      "limitation": "The classic denoising description does not cover every modern variant identically.",
      "example": "Start with noise and iteratively form an image matching a prompt.",
      "related": [
        {
          "id": "generate",
          "relation": "is a method for"
        }
      ],
      "sourceIds": [
        "ddpm"
      ],
      "aliases": []
    },
    {
      "id": "counterfactuals",
      "name": "Counterfactuals",
      "sectionId": "imagination",
      "kind": "Question type",
      "definition": "Ask what would have happened under a different condition or intervention.",
      "input": "An observed situation and explicit causal assumptions.",
      "operation": "Evaluate an alternative intervention within the model.",
      "output": "A conditional alternative outcome.",
      "limitation": "Imagining an alternative is not evidence that it would occur.",
      "example": "Ask whether delivery would have been on time had dispatch occurred a day earlier.",
      "related": [
        {
          "id": "causal",
          "relation": "requires assumptions from"
        },
        {
          "id": "simulation-run",
          "relation": "can be explored through"
        }
      ],
      "sourceIds": [
        "causal"
      ],
      "aliases": []
    },
    {
      "id": "theory-of-mind",
      "name": "Theory of Mind",
      "sectionId": "social",
      "kind": "Behavioral capability / research topic",
      "definition": "Reason about another participant’s knowledge, beliefs or intentions.",
      "input": "Actions, messages and what each participant has observed.",
      "operation": "Track a model of another participant’s informational state.",
      "output": "A predicted belief or action.",
      "limitation": "Passing a task does not establish human-like mental experience.",
      "example": "A participant who missed a file move may search the old folder.",
      "related": [
        {
          "id": "human-ai",
          "relation": "can inform"
        }
      ],
      "sourceIds": [
        "tom"
      ],
      "aliases": []
    },
    {
      "id": "human-ai",
      "name": "Human–AI Interaction",
      "sectionId": "social",
      "kind": "Design / research field",
      "definition": "Study and design how people understand, use and correct AI systems.",
      "input": "Human goals, system behavior and interaction evidence.",
      "operation": "Design feedback, controls and explanations; evaluate use.",
      "output": "An interaction and evidence about its usability.",
      "limitation": "User satisfaction alone does not establish correctness or safety.",
      "example": "Show what action is proposed and let the user correct its target.",
      "related": [
        {
          "id": "application",
          "relation": "shapes"
        },
        {
          "id": "explainability",
          "relation": "can use"
        }
      ],
      "sourceIds": [
        "human-ai-guidelines",
        "nist"
      ],
      "aliases": [
        "Human-AI Interaction"
      ]
    },
    {
      "id": "negotiation",
      "name": "Negotiation",
      "sectionId": "social",
      "kind": "Interaction method",
      "definition": "Seek an agreement among participants with different preferences or constraints.",
      "input": "Offers, preferences and allowed commitments.",
      "operation": "Exchange and evaluate proposals.",
      "output": "An agreement, rejection or unresolved negotiation.",
      "limitation": "A claimed agreement may not be authorized or enforceable.",
      "example": "Negotiate which agent gets the scarce tool first.",
      "related": [
        {
          "id": "coordination",
          "relation": "can support"
        },
        {
          "id": "multi",
          "relation": "can occur within"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": []
    },
    {
      "id": "affective",
      "name": "Affective Computing",
      "sectionId": "social",
      "kind": "Research field",
      "definition": "Compute signals related to emotion or affect in interaction.",
      "input": "Behavioral, linguistic or physiological observations.",
      "operation": "Estimate task-defined affective categories or adapt a response.",
      "output": "An affect-related estimate or interaction change.",
      "limitation": "A facial expression is not a reliable direct reading of inner experience.",
      "example": "Treat inferred frustration as uncertain and offer a clearer explanation.",
      "related": [
        {
          "id": "human-ai",
          "relation": "can contribute to"
        },
        {
          "id": "uncertainty",
          "relation": "must retain"
        }
      ],
      "sourceIds": [
        "affective-lab",
        "nist"
      ],
      "aliases": []
    },
    {
      "id": "training",
      "name": "Machine Learning",
      "sectionId": "learning",
      "kind": "Field / method family",
      "definition": "Use data or feedback to learn a decision rule or adjust a model’s numerical settings, called parameters or weights.",
      "input": "Examples, a model family and an objective.",
      "operation": "Fit a rule or update parameters and evaluate generalization.",
      "output": "A learned model.",
      "limitation": "Parameter training and temporary adaptation through new context/state are different. Training success need not transfer to unseen conditions.",
      "example": "Fit a predictor on past delivery times, then test later deliveries.",
      "related": [
        {
          "id": "deep-learning",
          "relation": "includes"
        },
        {
          "id": "pretraining",
          "relation": "can begin with"
        },
        {
          "id": "fine-tuning",
          "relation": "includes adaptation through"
        }
      ],
      "sourceIds": [
        "hf-training"
      ],
      "aliases": [
        "Training & Adaptation",
        "ML",
        "Machine Learning"
      ],
      "legacyId": "training"
    },
    {
      "id": "deep-learning",
      "name": "Deep Learning",
      "sectionId": "learning",
      "kind": "Method family",
      "definition": "Learn through multiple layers of computation that turn input into increasingly useful numerical representations.",
      "input": "Training examples, a multilayer model and objective.",
      "operation": "Update parameters through a chosen learning procedure.",
      "output": "A trained network and its representations.",
      "limitation": "Depth alone does not guarantee useful representations or robustness.",
      "example": "Train layers to map invoice images to labeled fields.",
      "related": [
        {
          "id": "training",
          "relation": "is a form of"
        },
        {
          "id": "transformer",
          "relation": "can use architectures such as"
        }
      ],
      "sourceIds": [
        "hf-training",
        "transformer"
      ],
      "aliases": []
    },
    {
      "id": "self-supervised",
      "name": "Self-Supervised Learning",
      "sectionId": "learning",
      "kind": "Learning setup",
      "definition": "Build prediction targets from the data itself.",
      "input": "Data with a chosen transformation or withheld part.",
      "operation": "Predict masked, future or related information.",
      "output": "Representations or parameters useful for specified tasks.",
      "limitation": "Automatically formed targets can retain biases and shortcuts.",
      "example": "Hide one word and train the model to predict it from context.",
      "related": [
        {
          "id": "pretraining",
          "relation": "can be used during"
        },
        {
          "id": "training",
          "relation": "is a form of"
        }
      ],
      "sourceIds": [
        "transformer",
        "foundation"
      ],
      "aliases": []
    },
    {
      "id": "supervised",
      "name": "Supervised Learning",
      "sectionId": "learning",
      "kind": "Learning setup",
      "definition": "Fit a model using examples paired with target outputs.",
      "input": "Input–target pairs.",
      "operation": "Minimize a chosen prediction loss.",
      "output": "A model that predicts targets for new inputs.",
      "limitation": "Bad or unrepresentative labels limit generalization.",
      "example": "Learn spam classification from messages with reviewed labels.",
      "related": [
        {
          "id": "sft",
          "relation": "includes"
        },
        {
          "id": "training",
          "relation": "is a form of"
        }
      ],
      "sourceIds": [
        "hf-training"
      ],
      "aliases": []
    },
    {
      "id": "reward",
      "name": "Reinforcement Learning",
      "sectionId": "learning",
      "kind": "Learning setup",
      "definition": "Learn which actions to choose by interacting with an environment and trying to improve the total reward defined for the task.",
      "input": "States or observations, actions and rewards.",
      "operation": "Update a policy or value estimate using experience.",
      "output": "A changed decision policy.",
      "limitation": "Reward is a designed signal, not a guarantee of the intended behavior.",
      "example": "Learn a route policy from arrival rewards and collision penalties.",
      "related": [
        {
          "id": "policy",
          "relation": "can learn"
        },
        {
          "id": "value",
          "relation": "can learn"
        },
        {
          "id": "rlhf",
          "relation": "is used by"
        }
      ],
      "sourceIds": [
        "rl"
      ],
      "aliases": [
        "Learning from Feedback",
        "RL"
      ],
      "legacyId": "reward"
    },
    {
      "id": "continual",
      "name": "Continual Learning",
      "sectionId": "learning",
      "kind": "Learning setting",
      "definition": "Learn across changing tasks or data while trying to retain useful prior abilities.",
      "input": "A sequence of learning experiences.",
      "operation": "Update a model while managing interference.",
      "output": "New learning plus measured retention.",
      "limitation": "Learning new material can degrade earlier performance.",
      "example": "Train task B and retest task A rather than assume it survived.",
      "related": [
        {
          "id": "training",
          "relation": "is a setting for"
        },
        {
          "id": "memory",
          "relation": "can use replay records from"
        }
      ],
      "sourceIds": [
        "ewc"
      ],
      "aliases": [
        "Continual Learning"
      ]
    },
    {
      "id": "meta-learning",
      "name": "Meta-Learning",
      "sectionId": "learning",
      "kind": "Learning method family",
      "definition": "Use experience across tasks to learn a better starting point or adaptation method for a new task.",
      "input": "A distribution of tasks and an adaptation procedure.",
      "operation": "Optimize a representation, initialization or learning process across tasks.",
      "output": "A system suited to a specified adaptation setting.",
      "limitation": "Success on the training task family does not imply universal rapid learning.",
      "example": "Practice on many small prediction tasks, then test whether a new task can be learned with fewer examples or updates.",
      "related": [
        {
          "id": "training",
          "relation": "learns an adaptation method within"
        },
        {
          "id": "fine-tuning",
          "relation": "can use as an inner adaptation step"
        }
      ],
      "sourceIds": [
        "maml"
      ],
      "aliases": []
    },
    {
      "id": "fine-tuning",
      "name": "Fine-Tuning",
      "sectionId": "learning",
      "kind": "Training stage",
      "definition": "Continue training an existing model for a chosen objective or data setting.",
      "input": "A trained checkpoint, new data and objective.",
      "operation": "Update all or selected trainable parameters.",
      "output": "An adapted checkpoint.",
      "limitation": "Adaptation can introduce forgetting or overfit the new data.",
      "example": "Adapt a model to a reviewed instruction dataset.",
      "related": [
        {
          "id": "sft",
          "relation": "includes"
        },
        {
          "id": "lora",
          "relation": "can be parameterized by"
        },
        {
          "id": "pretraining",
          "relation": "can follow"
        }
      ],
      "sourceIds": [
        "hf-training"
      ],
      "aliases": []
    },
    {
      "id": "value",
      "name": "Value & State Estimation",
      "sectionId": "thinking",
      "kind": "Estimation responsibility",
      "definition": "Estimate current conditions or expected future return for decision making.",
      "input": "Observations, actions and a stated model or policy.",
      "operation": "Infer state or predict return under specified assumptions.",
      "output": "State estimates or value estimates.",
      "limitation": "State estimation and value estimation answer different questions.",
      "example": "Estimate cart position separately from expected reward for moving left.",
      "related": [
        {
          "id": "policy",
          "relation": "can inform"
        },
        {
          "id": "belief-updating",
          "relation": "can be revised through"
        }
      ],
      "sourceIds": [
        "rl",
        "aima"
      ],
      "aliases": [],
      "legacyId": "value"
    },
    {
      "id": "policy",
      "name": "Action Selection",
      "sectionId": "action",
      "kind": "Decision rule",
      "definition": "Choose an action from available options using a rule or learned policy.",
      "input": "Observation or state and eligible actions.",
      "operation": "Apply the selection rule.",
      "output": "A selected action.",
      "limitation": "Selection is not authorization or successful execution.",
      "example": "Choose stop when the measured obstacle is too close.",
      "related": [
        {
          "id": "decision",
          "relation": "is a concrete decision step"
        },
        {
          "id": "tools",
          "relation": "can select requests for"
        }
      ],
      "sourceIds": [
        "rl"
      ],
      "aliases": [],
      "legacyId": "policy"
    },
    {
      "id": "predict",
      "name": "Prediction & Error Correction",
      "sectionId": "action",
      "kind": "Feedback responsibility",
      "definition": "Compare predicted and observed outcomes and use a specified correction rule.",
      "input": "Prediction, observation and any separate target.",
      "operation": "Calculate discrepancies and choose an update or corrective action.",
      "output": "A revised estimate, control or learning signal.",
      "limitation": "Prediction error and distance from a target are different.",
      "example": "Predicted position 4, observed 2, target 6 imply different errors.",
      "related": [
        {
          "id": "simulation",
          "relation": "can use predictions from"
        },
        {
          "id": "controller",
          "relation": "can supply discrepancies to"
        }
      ],
      "sourceIds": [
        "world",
        "rt2"
      ],
      "aliases": [],
      "legacyId": "predict"
    },
    {
      "id": "language",
      "name": "Text & Speech Generation",
      "sectionId": "language",
      "kind": "Capability",
      "definition": "Produce language as text or speech.",
      "input": "A prompt, task context or intermediate representation.",
      "operation": "Generate a token or acoustic sequence using a supported model.",
      "output": "Text or audible language.",
      "limitation": "Fluency does not establish factuality or comprehension.",
      "example": "Explain a table aloud while checking the figures against the source.",
      "related": [
        {
          "id": "generate",
          "relation": "is a form of"
        },
        {
          "id": "nlp",
          "relation": "is studied within"
        }
      ],
      "sourceIds": [
        "transformer",
        "qwen-omni"
      ],
      "aliases": [
        "TTS",
        "Text-to-Speech"
      ],
      "legacyId": "language"
    },
    {
      "id": "semantic",
      "name": "Learned & External Knowledge",
      "sectionId": "memory",
      "kind": "Representation distinction",
      "definition": "Distinguish information encoded in model parameters from explicit external records.",
      "input": "A trained model and optional stored evidence.",
      "operation": "Use learned computation and retrieve records through separate mechanisms.",
      "output": "An answer based on available inputs and learned patterns.",
      "limitation": "Updating a database does not automatically change model weights.",
      "example": "Correct a supplier address in the database and retrieve it for the next answer.",
      "related": [
        {
          "id": "semantic-memory",
          "relation": "distinguishes storage mechanisms relevant to"
        },
        {
          "id": "fine-tuning",
          "relation": "includes parameters that can change through"
        }
      ],
      "sourceIds": [
        "foundation",
        "rag"
      ],
      "aliases": [],
      "legacyId": "semantic"
    },
    {
      "id": "model",
      "name": "Foundation Models",
      "sectionId": "model-types",
      "kind": "Model category",
      "definition": "A model trained on broad data to learn reusable patterns in its numerical settings, called weights. It can be used or adapted for a range of tasks.",
      "input": "Broad training data and a chosen learning objective.",
      "operation": "Learn reusable parameters; later use or adapt the model.",
      "output": "A broadly reusable trained model.",
      "limitation": "Broad reuse does not imply universal competence or current factual knowledge.",
      "example": "Use one pretrained language model for summarizing and, after evaluation, extraction.",
      "related": [
        {
          "id": "llm",
          "relation": "can include"
        },
        {
          "id": "vlm",
          "relation": "can include"
        },
        {
          "id": "transformer",
          "relation": "can use"
        }
      ],
      "sourceIds": [
        "foundation"
      ],
      "aliases": [
        "Foundation Model",
        "Foundation Models",
        "weights",
        "Model weights",
        "Learned weights"
      ],
      "legacyId": "model"
    },
    {
      "id": "llm",
      "name": "Large Language Model",
      "sectionId": "model-types",
      "kind": "Model category",
      "definition": "A large model trained to work with language, commonly by predicting or generating its next piece of text. Those pieces are called tokens.",
      "input": "Supported language tokens and conditioning.",
      "operation": "Compute representations and task-dependent output scores.",
      "output": "Text, scores or other supported outputs.",
      "limitation": "LLM is not a synonym for agent, Transformer or every foundation model.",
      "example": "Generate the next token given a paragraph and instruction.",
      "related": [
        {
          "id": "model",
          "relation": "can be a kind of"
        },
        {
          "id": "transformer",
          "relation": "can use"
        },
        {
          "id": "agent",
          "relation": "can be used by"
        }
      ],
      "sourceIds": [
        "foundation",
        "transformer"
      ],
      "aliases": [
        "LLM",
        "Language Model"
      ]
    },
    {
      "id": "multimodal-model",
      "name": "Multimodal Model",
      "sectionId": "model-types",
      "kind": "Model category",
      "definition": "A learned model that handles more than one form of information, such as text and images; its supported forms are called modalities.",
      "input": "Its documented mix of text, image, audio or other inputs.",
      "operation": "Process modality-specific and shared representations.",
      "output": "Supported joint or cross-modal outputs.",
      "limitation": "Capabilities vary by version; accepting images does not imply video or audio support.",
      "example": "Answer a text question about an attached image.",
      "related": [
        {
          "id": "vlm",
          "relation": "includes"
        },
        {
          "id": "multimodal",
          "relation": "can implement"
        }
      ],
      "sourceIds": [
        "qwen-omni"
      ],
      "aliases": [
        "Text/Image/Audio",
        "Multimodal Model"
      ]
    },
    {
      "id": "transformer",
      "name": "Transformers",
      "sectionId": "architecture",
      "kind": "Architecture",
      "definition": "A model design that repeatedly combines information across positions and transforms the result. Attention performs the information-mixing part.",
      "input": "Numerical representations with suitable position information.",
      "operation": "Mix information across positions and transform representations.",
      "output": "Updated representations or task outputs.",
      "limitation": "Attention is a component, not the entire architecture.",
      "example": "Trace “bank” through a layer while its surrounding words provide context.",
      "related": [
        {
          "id": "attention",
          "relation": "uses"
        },
        {
          "id": "mlp",
          "relation": "typically includes"
        },
        {
          "id": "model",
          "relation": "can provide the architecture for"
        }
      ],
      "sourceIds": [
        "transformer"
      ],
      "aliases": [
        "Transformer",
        "Model Architecture",
        "Transformers"
      ],
      "legacyId": "transformer"
    },
    {
      "id": "mlp",
      "name": "Multilayer Perceptrons",
      "sectionId": "architecture",
      "kind": "Component / architecture",
      "definition": "Layers that repeatedly combine numbers using learned weights and apply nonlinear functions, letting the model learn more than straight-line relationships.",
      "input": "A numerical vector.",
      "operation": "Apply learned affine transformations—weighted sums plus offsets—and nonlinear functions through the layers.",
      "output": "A new vector or prediction.",
      "limitation": "The position-wise MLP in a standard Transformer layer transforms each position separately; attention supplies cross-position mixing.",
      "example": "After attention has mixed information between words, a standard Transformer’s position-wise MLP transforms each word’s numerical representation separately.",
      "related": [
        {
          "id": "transformer",
          "relation": "can be a component of"
        },
        {
          "id": "deep-learning",
          "relation": "is used in"
        }
      ],
      "sourceIds": [
        "transformer"
      ],
      "aliases": [
        "MLP",
        "MLPs",
        "Feed-forward network"
      ]
    },
    {
      "id": "moe",
      "name": "Mixture of Experts",
      "sectionId": "architecture",
      "kind": "Architecture choice",
      "definition": "Use several learned processing components, called experts, and a rule that combines their outputs. Sparse variants run only a selected subset for each input.",
      "input": "A representation and eligible experts.",
      "operation": "Compute gate weights and combine chosen expert outputs.",
      "output": "A transformed representation.",
      "limitation": "Experts are numerical components, not necessarily independent agents or human specialists.",
      "example": "For one token, a router selects two learned processing components and combines their outputs; other designs may also run shared components.",
      "related": [
        {
          "id": "gating",
          "relation": "uses"
        },
        {
          "id": "transformer",
          "relation": "can be used within"
        },
        {
          "id": "multi",
          "relation": "differs from"
        }
      ],
      "sourceIds": [
        "deepseek"
      ],
      "aliases": [
        "MoE",
        "Sparse MoE"
      ]
    },
    {
      "id": "tokens",
      "name": "Tokens",
      "sectionId": "architecture",
      "kind": "Representation units",
      "definition": "Pieces of encoded input or output that a model processes as an ordered sequence. For text, a piece may be a word, part of a word or punctuation.",
      "input": "Encoded text or other supported data.",
      "operation": "Represent content as sequence elements or identifiers.",
      "output": "A token sequence.",
      "limitation": "A token is not necessarily one word or one character.",
      "example": "“unhappy” may be one token or several, depending on the tokenizer.",
      "related": [
        {
          "id": "tokenization",
          "relation": "are produced by"
        },
        {
          "id": "embeddings",
          "relation": "can be represented by"
        }
      ],
      "sourceIds": [
        "hf-token"
      ],
      "aliases": [
        "Token"
      ]
    },
    {
      "id": "tokenization",
      "name": "Tokenization",
      "sectionId": "architecture",
      "kind": "Encoding operation",
      "definition": "Convert raw content into the units expected by a model.",
      "input": "Text and a specific tokenizer configuration.",
      "operation": "Segment and map content to token identifiers.",
      "output": "Model-compatible IDs.",
      "limitation": "Changing tokenizers can change length and model compatibility.",
      "example": "Measure the actual tokenized length rather than counting words.",
      "related": [
        {
          "id": "tokens",
          "relation": "produces"
        },
        {
          "id": "context-window",
          "relation": "affects capacity use in"
        }
      ],
      "sourceIds": [
        "hf-token"
      ],
      "aliases": []
    },
    {
      "id": "coding",
      "name": "Coding",
      "sectionId": "capabilities",
      "kind": "Capability",
      "definition": "Produce, explain or transform program text for a specified task.",
      "input": "Requirements, code and relevant execution context.",
      "operation": "Generate or analyze candidate code.",
      "output": "Code or explanations needing validation.",
      "limitation": "Plausible code may not run or satisfy the requirement.",
      "example": "Generate a parser and test it with malformed input.",
      "related": [
        {
          "id": "generate",
          "relation": "can use"
        },
        {
          "id": "verify",
          "relation": "needs tests from"
        }
      ],
      "sourceIds": [
        "gpt"
      ],
      "aliases": []
    },
    {
      "id": "classification",
      "name": "Classification",
      "sectionId": "capabilities",
      "kind": "Task",
      "definition": "Assign an input to one or more predefined categories.",
      "input": "An input and category definitions.",
      "operation": "Compute category scores and apply a decision rule.",
      "output": "Labels and optional scores.",
      "limitation": "Scores may be miscalibrated and labels may omit the correct category.",
      "example": "Classify a message as invoice-related or unrelated.",
      "related": [
        {
          "id": "supervised",
          "relation": "can be learned through"
        },
        {
          "id": "uncertainty",
          "relation": "should communicate"
        }
      ],
      "sourceIds": [
        "vit",
        "calibration"
      ],
      "aliases": []
    },
    {
      "id": "gpt",
      "name": "GPT",
      "sectionId": "model-families",
      "kind": "Model family",
      "definition": "GPT names a family of model releases, not a single permanent capability or architecture.",
      "input": "Inputs supported by the selected release.",
      "operation": "Run that release’s learned computation with a chosen configuration.",
      "output": "Outputs supported by the specific model.",
      "limitation": "Check the model version, license, modalities and measured task behavior.",
      "example": "Choose a specified GPT model and evaluate it on the same extraction cases.",
      "related": [
        {
          "id": "model",
          "relation": "is a family of implementations in"
        }
      ],
      "sourceIds": [
        "gpt"
      ],
      "aliases": []
    },
    {
      "id": "llama",
      "name": "Llama",
      "sectionId": "model-families",
      "kind": "Model family",
      "definition": "Llama names a family of model releases, not a single permanent capability or architecture.",
      "input": "Inputs supported by the selected release.",
      "operation": "Run that release’s learned computation with a chosen configuration.",
      "output": "Outputs supported by the specific model.",
      "limitation": "Check the model version, license, modalities and measured task behavior.",
      "example": "Record the Llama checkpoint, license and serving settings.",
      "related": [
        {
          "id": "model",
          "relation": "is a family of implementations in"
        }
      ],
      "sourceIds": [
        "llama"
      ],
      "aliases": []
    },
    {
      "id": "qwen",
      "name": "Qwen",
      "sectionId": "model-families",
      "kind": "Model family",
      "definition": "Qwen names a family of model releases, not a single permanent capability or architecture.",
      "input": "Inputs supported by the selected release.",
      "operation": "Run that release’s learned computation with a chosen configuration.",
      "output": "Outputs supported by the specific model.",
      "limitation": "Check the model version, license, modalities and measured task behavior.",
      "example": "Compare a specific Qwen text variant with a specified multimodal variant.",
      "related": [
        {
          "id": "model",
          "relation": "is a family of implementations in"
        }
      ],
      "sourceIds": [
        "qwen"
      ],
      "aliases": []
    },
    {
      "id": "gemma",
      "name": "Gemma",
      "sectionId": "model-families",
      "kind": "Model family",
      "definition": "Gemma names a family of model releases, not a single permanent capability or architecture.",
      "input": "Inputs supported by the selected release.",
      "operation": "Run that release’s learned computation with a chosen configuration.",
      "output": "Outputs supported by the specific model.",
      "limitation": "Check the model version, license, modalities and measured task behavior.",
      "example": "Check the selected Gemma variant’s documented input modalities.",
      "related": [
        {
          "id": "model",
          "relation": "is a family of implementations in"
        }
      ],
      "sourceIds": [
        "gemma"
      ],
      "aliases": []
    },
    {
      "id": "mistral",
      "name": "Mistral",
      "sectionId": "model-families",
      "kind": "Model family",
      "definition": "Mistral names a family of model releases, not a single permanent capability or architecture.",
      "input": "Inputs supported by the selected release.",
      "operation": "Run that release’s learned computation with a chosen configuration.",
      "output": "Outputs supported by the specific model.",
      "limitation": "Check the model version, license, modalities and measured task behavior.",
      "example": "Choose a specific Mistral model rather than treating the brand as one model.",
      "related": [
        {
          "id": "model",
          "relation": "is a family of implementations in"
        }
      ],
      "sourceIds": [
        "mistral"
      ],
      "aliases": []
    },
    {
      "id": "deepseek",
      "name": "DeepSeek",
      "sectionId": "model-families",
      "kind": "Model family",
      "definition": "DeepSeek names a family of model releases, not a single permanent capability or architecture.",
      "input": "Inputs supported by the selected release.",
      "operation": "Run that release’s learned computation with a chosen configuration.",
      "output": "Outputs supported by the specific model.",
      "limitation": "Check the model version, license, modalities and measured task behavior.",
      "example": "Inspect DeepSeek-V3’s sparse experts and cached attention representation.",
      "related": [
        {
          "id": "model",
          "relation": "is a family of implementations in"
        }
      ],
      "sourceIds": [
        "deepseek"
      ],
      "aliases": []
    },
    {
      "id": "distributed",
      "name": "Distributed Inference",
      "sectionId": "serving",
      "kind": "Deployment arrangement",
      "definition": "Share model-execution work across devices or workers, by partitioning computations or distributing inference requests.",
      "input": "Requests, model workers and resource limits.",
      "operation": "Distribute requests or parts of model computation and coordinate required communication.",
      "output": "Model outputs computed across the selected resources.",
      "limitation": "Distributed inference can run without an online service. Distributed serving also includes request handling, scaling and deployment responsibilities.",
      "example": "Compare two model replicas with one model partitioned across two devices.",
      "related": [
        {
          "id": "parallelism",
          "relation": "can use"
        },
        {
          "id": "dynamo",
          "relation": "can be coordinated by"
        }
      ],
      "sourceIds": [
        "vllm",
        "ray"
      ],
      "aliases": [
        "Distributed Serving"
      ],
      "legacyId": "distributed"
    },
    {
      "id": "dynamo",
      "name": "NVIDIA Dynamo",
      "sectionId": "serving",
      "kind": "Serving framework",
      "definition": "Coordinate supported distributed inference workers and engines.",
      "input": "Requests, workers and deployment settings.",
      "operation": "Route requests and coordinate serving work.",
      "output": "A model-serving service.",
      "limitation": "It is optional; not every distributed deployment requires Dynamo.",
      "example": "Route a prompt to an eligible worker with useful cached state.",
      "related": [
        {
          "id": "vllm",
          "relation": "can integrate with"
        },
        {
          "id": "distributed",
          "relation": "can coordinate"
        }
      ],
      "sourceIds": [
        "dynamo"
      ],
      "aliases": [],
      "legacyId": "dynamo"
    },
    {
      "id": "ray",
      "name": "Ray Serve",
      "sectionId": "serving",
      "kind": "Serving framework",
      "definition": "Deploy and compose scalable application or model-serving components.",
      "input": "Deployment definitions, requests and resources.",
      "operation": "Route requests to replicas and manage supported scaling.",
      "output": "Service responses.",
      "limitation": "Replica scaling does not remove all model or network bottlenecks.",
      "example": "Run separate preprocessing and model deployments in one request path.",
      "related": [
        {
          "id": "distributed",
          "relation": "can implement"
        },
        {
          "id": "autoscaling",
          "relation": "supports"
        }
      ],
      "sourceIds": [
        "ray"
      ],
      "aliases": []
    },
    {
      "id": "kubernetes",
      "name": "Kubernetes",
      "sectionId": "serving",
      "kind": "Container orchestration platform",
      "definition": "Manage containerized workloads and their deployment state.",
      "input": "Workload specifications and cluster resources.",
      "operation": "Schedule workloads and reconcile desired with observed state.",
      "output": "Running services or reported scheduling failures.",
      "limitation": "Kubernetes is not an inference engine or an AI model.",
      "example": "Restart a failed model-serving container under its deployment policy.",
      "related": [
        {
          "id": "kserve",
          "relation": "can host"
        },
        {
          "id": "worker-coordination",
          "relation": "supports"
        }
      ],
      "sourceIds": [
        "kubernetes"
      ],
      "aliases": []
    },
    {
      "id": "kserve",
      "name": "KServe",
      "sectionId": "serving",
      "kind": "Model-serving platform",
      "definition": "Provide model-serving resources and deployment facilities on Kubernetes.",
      "input": "Serving specifications, models and compatible runtimes.",
      "operation": "Deploy and manage model endpoints.",
      "output": "A configured prediction service.",
      "limitation": "Supported behavior depends on runtime and cluster configuration.",
      "example": "Expose an evaluated model through a versioned serving endpoint.",
      "related": [
        {
          "id": "kubernetes",
          "relation": "runs on"
        },
        {
          "id": "distributed",
          "relation": "can support"
        }
      ],
      "sourceIds": [
        "kserve"
      ],
      "aliases": []
    },
    {
      "id": "serving-routing",
      "name": "Serving Routing",
      "sectionId": "serving",
      "kind": "Request-assignment operation",
      "definition": "Choose the worker or endpoint that should handle a request.",
      "input": "Request properties, worker health and policy.",
      "operation": "Select an eligible destination.",
      "output": "A routed request or rejection.",
      "limitation": "Balancing load alone may conflict with cache locality or fairness.",
      "example": "Send a request to a healthy worker with the required model.",
      "related": [
        {
          "id": "gating",
          "relation": "shares the routing word but differs from"
        },
        {
          "id": "kv-routing",
          "relation": "has a cache-aware form"
        }
      ],
      "sourceIds": [
        "dynamo",
        "ray"
      ],
      "aliases": [
        "Request Routing"
      ]
    },
    {
      "id": "autoscaling",
      "name": "Autoscaling",
      "sectionId": "serving",
      "kind": "Capacity-control mechanism",
      "definition": "Adjust active serving resources in response to defined signals.",
      "input": "Demand metrics, limits and scaling policy.",
      "operation": "Add or remove eligible capacity.",
      "output": "A changed worker or replica count.",
      "limitation": "Startup delays and resource quotas can limit response.",
      "example": "Add a replica when queue delay stays above a threshold.",
      "related": [
        {
          "id": "distributed",
          "relation": "adjusts capacity for"
        },
        {
          "id": "monitor",
          "relation": "uses deployment signals from"
        }
      ],
      "sourceIds": [
        "ray",
        "kubernetes"
      ],
      "aliases": []
    },
    {
      "id": "worker-coordination",
      "name": "Worker Coordination",
      "sectionId": "serving",
      "kind": "Deployment responsibility",
      "definition": "Arrange readiness, assignments and communication among serving workers.",
      "input": "Worker states, requests and dependencies.",
      "operation": "Assign work and synchronize required handoffs.",
      "output": "Compatible worker activity.",
      "limitation": "Failure handling and communication costs remain.",
      "example": "Send decode work only after prompt state is available.",
      "related": [
        {
          "id": "disaggregation",
          "relation": "can support"
        },
        {
          "id": "distributed",
          "relation": "is a responsibility within"
        }
      ],
      "sourceIds": [
        "dynamo",
        "ray"
      ],
      "aliases": []
    },
    {
      "id": "kv-routing",
      "name": "KV-aware Routing",
      "sectionId": "serving",
      "kind": "Routing strategy",
      "definition": "Use cache-location information when selecting a compatible worker.",
      "input": "Request prefix, cache metadata and worker load.",
      "operation": "Estimate useful reusable state and route accordingly.",
      "output": "A request assigned to a suitable worker.",
      "limitation": "Cache affinity can conflict with load balance; reuse must be valid.",
      "example": "Prefer a worker already holding the same eligible prompt prefix.",
      "related": [
        {
          "id": "prefix-caching",
          "relation": "can exploit"
        },
        {
          "id": "serving-routing",
          "relation": "is a form of"
        }
      ],
      "sourceIds": [
        "dynamo"
      ],
      "aliases": [
        "KV-aware routing"
      ]
    },
    {
      "id": "disaggregation",
      "name": "Prefill / Decode Disaggregation",
      "sectionId": "serving",
      "kind": "Serving design",
      "definition": "Run prompt processing and token generation on separately assigned resources.",
      "input": "A prompt, prefill workers and decode workers.",
      "operation": "Compute prompt state, transfer required state and continue decoding.",
      "output": "A response produced through separated phases.",
      "limitation": "State transfer and scheduling overhead can erase the advantage.",
      "example": "Hand cached prompt state from a prefill worker to a decode worker.",
      "related": [
        {
          "id": "kv",
          "relation": "can transfer compatible"
        },
        {
          "id": "worker-coordination",
          "relation": "requires"
        }
      ],
      "sourceIds": [
        "dynamo",
        "tensorrt"
      ],
      "aliases": [
        "Prefill / Decode",
        "Prefill Decode Disaggregation"
      ]
    },
    {
      "id": "inference",
      "name": "Inference",
      "sectionId": "inference",
      "kind": "Model execution",
      "definition": "Use a model to compute outputs from supplied inputs.",
      "input": "A trained model, inputs and execution settings.",
      "operation": "Run its numerical operations and output procedure.",
      "output": "Predictions, representations or generated content.",
      "limitation": "Ordinary inference does not itself update learned weights.",
      "example": "Compute category scores for an unseen invoice image.",
      "related": [
        {
          "id": "model",
          "relation": "can execute"
        },
        {
          "id": "gpu",
          "relation": "can run on"
        }
      ],
      "sourceIds": [
        "hf-cache",
        "pytorch"
      ],
      "aliases": [
        "Inference Engine"
      ],
      "legacyId": "inference"
    },
    {
      "id": "vllm",
      "name": "vLLM",
      "sectionId": "inference",
      "kind": "Inference / serving engine",
      "definition": "Software for running and serving supported models.",
      "input": "A compatible model, requests and resources.",
      "operation": "Schedule computations and manage supported cache and execution features.",
      "output": "Outputs with measurable serving costs.",
      "limitation": "Supported model, hardware and feature combinations are version-dependent.",
      "example": "Allow new requests to join a running generation workload.",
      "related": [
        {
          "id": "paged",
          "relation": "uses supported implementations of"
        },
        {
          "id": "inference",
          "relation": "executes"
        }
      ],
      "sourceIds": [
        "vllm"
      ],
      "aliases": [],
      "legacyId": "vllm"
    },
    {
      "id": "sglang",
      "name": "SGLang",
      "sectionId": "inference",
      "kind": "Inference / serving framework",
      "definition": "Software for serving supported language and multimodal models.",
      "input": "Compatible models, requests and runtime settings.",
      "operation": "Schedule inference and manage supported caching and parallel execution.",
      "output": "Model outputs and serving metrics.",
      "limitation": "Compare measured workloads; the engine name does not guarantee faster service.",
      "example": "Reuse compatible prompt prefixes in a repeated-question workload.",
      "related": [
        {
          "id": "inference",
          "relation": "executes"
        },
        {
          "id": "prefix-caching",
          "relation": "supports"
        }
      ],
      "sourceIds": [
        "sglang"
      ],
      "aliases": []
    },
    {
      "id": "tensorrt",
      "name": "TensorRT-LLM",
      "sectionId": "inference",
      "kind": "Inference / serving framework",
      "definition": "NVIDIA software for optimized execution of supported language and multimodal models.",
      "input": "Compatible checkpoints, hardware and runtime settings.",
      "operation": "Prepare and execute supported model computations.",
      "output": "Outputs and measured inference performance.",
      "limitation": "Hardware, model and feature support vary by release.",
      "example": "Benchmark a specific model at a fixed output length and load.",
      "related": [
        {
          "id": "inference",
          "relation": "executes"
        },
        {
          "id": "quantization",
          "relation": "can support"
        }
      ],
      "sourceIds": [
        "tensorrt"
      ],
      "aliases": [
        "TensorRT LLM"
      ]
    },
    {
      "id": "kv",
      "name": "KV Cache",
      "sectionId": "inference",
      "kind": "Computational cache",
      "definition": "Keep intermediate attention calculations so a model can reuse earlier work when processing later positions.",
      "input": "Reusable Keys and Values, or a supported compressed/shared representation of earlier attention state.",
      "operation": "Store eligible attention state and reuse it only while the model, tokens and other validity conditions remain compatible.",
      "output": "Less repeated computation.",
      "limitation": "It is not persistent factual memory or a truth check.",
      "example": "Reuse a prompt’s state while generating its next token.",
      "related": [
        {
          "id": "attention",
          "relation": "supports reuse for"
        },
        {
          "id": "paged",
          "relation": "can be organized by"
        },
        {
          "id": "memory",
          "relation": "differs from"
        }
      ],
      "sourceIds": [
        "hf-cache",
        "deepseek"
      ],
      "aliases": [],
      "legacyId": "kv"
    },
    {
      "id": "paged",
      "name": "PagedAttention",
      "sectionId": "inference",
      "kind": "Cache-management / access method",
      "definition": "Store cached attention data in manageable blocks and keep a table showing where each block lives in memory.",
      "input": "KV entries and a block table.",
      "operation": "Allocate blocks and access the mapped state.",
      "output": "More flexible cache storage and reuse.",
      "limitation": "It changes storage/access, not which facts are true or relevant.",
      "example": "The states for positions 0–3 can live in memory block 9 and positions 4–7 in block 2. A lookup table finds them without requiring adjacent physical storage.",
      "related": [
        {
          "id": "kv",
          "relation": "organizes"
        },
        {
          "id": "vllm",
          "relation": "is used in"
        }
      ],
      "sourceIds": [
        "paged"
      ],
      "aliases": [],
      "legacyId": "paged"
    },
    {
      "id": "continuous-batching",
      "name": "Continuous Batching",
      "sectionId": "inference",
      "kind": "Scheduling method",
      "definition": "Let new requests join the group being computed as other requests finish, instead of waiting for the whole group to complete.",
      "input": "Pending requests and active sequence states.",
      "operation": "Schedule eligible work at iteration boundaries.",
      "output": "A changing batch of model computations.",
      "limitation": "Latency and throughput trade-offs depend on scheduler and workload.",
      "example": "Replace a completed short request while a long one continues.",
      "related": [
        {
          "id": "inference",
          "relation": "schedules"
        },
        {
          "id": "autoscaling",
          "relation": "differs from"
        }
      ],
      "sourceIds": [
        "vllm",
        "tensorrt"
      ],
      "aliases": []
    },
    {
      "id": "prefix-caching",
      "name": "Prefix Caching",
      "sectionId": "inference",
      "kind": "Reuse method",
      "definition": "Reuse earlier computation when a new request starts with the same compatible sequence of input tokens.",
      "input": "A request and valid cached prefix state.",
      "operation": "Find matching state and compute the remaining suffix.",
      "output": "Reduced repeated prompt work.",
      "limitation": "Matching text alone is insufficient if model or encoding conditions differ.",
      "example": "Compute a fixed policy introduction once, then reuse that eligible beginning for two different questions.",
      "related": [
        {
          "id": "kv",
          "relation": "reuses"
        },
        {
          "id": "kv-routing",
          "relation": "can inform"
        }
      ],
      "sourceIds": [
        "vllm",
        "hf-cache"
      ],
      "aliases": []
    },
    {
      "id": "chunked-prefill",
      "name": "Chunked Prefill",
      "sectionId": "inference",
      "kind": "Scheduling method",
      "definition": "Read a long prompt in smaller scheduled pieces so its processing can share time with other work.",
      "input": "A long prompt and token-work budget.",
      "operation": "Divide prompt processing into scheduled chunks.",
      "output": "Completed prompt state over several iterations.",
      "limitation": "Chunk sizes affect fairness, latency and implementation overhead.",
      "example": "Process a 1,000-token prompt in four 250-token chunks, allowing the scheduler to place other eligible work between chunks.",
      "related": [
        {
          "id": "continuous-batching",
          "relation": "can cooperate with"
        },
        {
          "id": "disaggregation",
          "relation": "differs from"
        }
      ],
      "sourceIds": [
        "vllm"
      ],
      "aliases": []
    },
    {
      "id": "speculative",
      "name": "Speculative Decoding",
      "sectionId": "inference",
      "kind": "Generation acceleration method",
      "definition": "Let a proposal mechanism suggest several next tokens, then have the main model accept or correct them using a specified rule.",
      "input": "A target model and a draft/proposal mechanism.",
      "operation": "Generate candidates, test them and accept valid continuations.",
      "output": "Target-compatible generated tokens under the chosen algorithm.",
      "limitation": "Speed depends on acceptance and cost; exactness requires the stated algorithm.",
      "example": "Accept two draft tokens and reject the third before continuing.",
      "related": [
        {
          "id": "inference",
          "relation": "can accelerate"
        },
        {
          "id": "verify",
          "relation": "uses a specialized algorithmic check distinct from factual"
        }
      ],
      "sourceIds": [
        "speculative"
      ],
      "aliases": [
        "Speculative Decoding"
      ]
    },
    {
      "id": "quantization",
      "name": "Quantization",
      "sectionId": "inference",
      "kind": "Numerical representation method",
      "definition": "Represent numbers using fewer bits or a smaller set of allowed values, usually to reduce storage or computation.",
      "input": "Weights, activations or cached states and a quantization scheme.",
      "operation": "Map values to the supported lower-precision representation.",
      "output": "Smaller or differently computed numerical data.",
      "limitation": "Rounding and scaling can change outputs; acceleration depends on hardware.",
      "example": "Represent a selected weight table with supported 8-bit values instead of a higher-precision format, then measure whether task quality changed.",
      "related": [
        {
          "id": "inference",
          "relation": "can change implementation of"
        },
        {
          "id": "gpu",
          "relation": "depends on hardware support from"
        }
      ],
      "sourceIds": [
        "vllm",
        "tensorrt"
      ],
      "aliases": []
    },
    {
      "id": "parallelism",
      "name": "Parallelism",
      "sectionId": "inference",
      "kind": "Computation arrangement",
      "definition": "Execute work concurrently by dividing requests, data or model computations.",
      "input": "A workload and multiple execution resources.",
      "operation": "Partition and coordinate compatible work.",
      "output": "Results computed across resources.",
      "limitation": "Synchronization and data movement can dominate runtime.",
      "example": "Split one tensor operation across devices or run separate requests on replicas.",
      "related": [
        {
          "id": "distributed",
          "relation": "is used in"
        },
        {
          "id": "networking",
          "relation": "depends on"
        }
      ],
      "sourceIds": [
        "vllm",
        "nccl"
      ],
      "aliases": []
    },
    {
      "id": "pytorch",
      "name": "PyTorch",
      "sectionId": "kernels",
      "kind": "ML framework",
      "definition": "Software for building, training and running models using arrays of numbers. It can also calculate the gradients used in training.",
      "input": "Tensors, model operations and device settings.",
      "operation": "Execute tensor operations and, when requested, use automatic differentiation to compute how an objective changes with parameters.",
      "output": "Tensors, gradients or trained/executed models.",
      "limitation": "Using a framework does not define a correct objective or experiment.",
      "example": "Compute a loss and gradients for one training batch.",
      "related": [
        {
          "id": "training",
          "relation": "supports"
        },
        {
          "id": "inference",
          "relation": "supports"
        },
        {
          "id": "compile",
          "relation": "can use"
        }
      ],
      "sourceIds": [
        "pytorch"
      ],
      "aliases": []
    },
    {
      "id": "jax",
      "name": "JAX",
      "sectionId": "kernels",
      "kind": "Numerical / ML framework",
      "definition": "Software for calculations on arrays of numbers, with tools to derive gradients, compile repeated work and distribute supported computation.",
      "input": "Array functions and data.",
      "operation": "Transform and execute compatible functions.",
      "output": "Array outputs or derivatives.",
      "limitation": "Transformations have rules about state, shapes and supported operations.",
      "example": "Write a prediction-error calculation, obtain its parameter gradients automatically, and compile it for repeated use.",
      "related": [
        {
          "id": "training",
          "relation": "supports"
        },
        {
          "id": "inference",
          "relation": "supports"
        }
      ],
      "sourceIds": [
        "jax"
      ],
      "aliases": []
    },
    {
      "id": "compile",
      "name": "torch.compile",
      "sectionId": "kernels",
      "kind": "Compilation interface",
      "definition": "Turn supported PyTorch calculations into an optimized execution plan before running them repeatedly.",
      "input": "A model or function and compilation settings.",
      "operation": "Capture and optimize supported computation.",
      "output": "An optimized callable with possible graph breaks.",
      "limitation": "Initial compilation overhead can exceed savings on small workloads.",
      "example": "Measure startup time separately from warmed-up repeated inference.",
      "related": [
        {
          "id": "pytorch",
          "relation": "is an interface in"
        },
        {
          "id": "triton",
          "relation": "can generate supported kernels using"
        }
      ],
      "sourceIds": [
        "compile"
      ],
      "aliases": []
    },
    {
      "id": "triton",
      "name": "Triton",
      "sectionId": "kernels",
      "kind": "Kernel language / compiler",
      "definition": "A language and compiler for writing small parallel GPU programs, called kernels, that perform numerical operations.",
      "input": "A kernel program, data and target configuration.",
      "operation": "Compile and execute supported parallel operations.",
      "output": "Numerical output from a custom kernel.",
      "limitation": "This is distinct from NVIDIA Triton Inference Server.",
      "example": "Combine multiplication and addition into one GPU kernel, then check that its results match the original two-step calculation.",
      "related": [
        {
          "id": "gpu",
          "relation": "can target"
        },
        {
          "id": "compile",
          "relation": "can be used by"
        }
      ],
      "sourceIds": [
        "triton"
      ],
      "aliases": []
    },
    {
      "id": "flash",
      "name": "FlashAttention",
      "sectionId": "kernels",
      "kind": "Attention implementation method",
      "definition": "Compute exact attention by reorganizing work and memory access under the algorithm’s assumptions.",
      "input": "Queries, keys, values and supported masks.",
      "operation": "Tile computation to avoid materializing the full attention matrix in slow memory.",
      "output": "Attention output with reduced memory traffic.",
      "limitation": "It does not make attention weights truthful; variants and hardware affect behavior.",
      "example": "Compare the same attention calculation using a supported fused kernel.",
      "related": [
        {
          "id": "attention",
          "relation": "implements"
        },
        {
          "id": "kv",
          "relation": "differs from cached state"
        }
      ],
      "sourceIds": [
        "flash"
      ],
      "aliases": [
        "FlashAttention"
      ]
    },
    {
      "id": "flashinfer",
      "name": "FlashInfer",
      "sectionId": "kernels",
      "kind": "Kernel library",
      "definition": "A library of specialized GPU programs, called kernels, for repeated model-serving work such as attention.",
      "input": "Supported tensors, layouts and kernel settings.",
      "operation": "Run specialized inference kernels.",
      "output": "Computed representations or other serving outputs.",
      "limitation": "Support and performance depend on kernel, shape and device.",
      "example": "Compute attention for several active text-generation requests using a supported library kernel.",
      "related": [
        {
          "id": "inference",
          "relation": "supports"
        },
        {
          "id": "attention",
          "relation": "can implement"
        }
      ],
      "sourceIds": [
        "flashinfer"
      ],
      "aliases": []
    },
    {
      "id": "cutlass",
      "name": "CUTLASS",
      "sectionId": "kernels",
      "kind": "Kernel library / tools",
      "definition": "NVIDIA building blocks for GPU programs that multiply tables of numbers, called matrices, and perform related calculations.",
      "input": "Matrix/tensor shapes, types and kernel configurations.",
      "operation": "Build and run tiled numerical kernels.",
      "output": "Matrix products and related outputs.",
      "limitation": "A tuned kernel can lose its advantage on different shapes.",
      "example": "Implement the same matrix multiplication with a supported configuration, then compare correctness and measured runtime.",
      "related": [
        {
          "id": "cuda",
          "relation": "uses"
        },
        {
          "id": "gpu",
          "relation": "targets"
        }
      ],
      "sourceIds": [
        "cutlass"
      ],
      "aliases": []
    },
    {
      "id": "cuda",
      "name": "CUDA",
      "sectionId": "kernels",
      "kind": "Programming platform",
      "definition": "NVIDIA’s platform for programming and running general computation on supported GPUs.",
      "input": "Programs, kernels and compatible hardware.",
      "operation": "Launch kernels and manage device memory and execution.",
      "output": "GPU-computed values.",
      "limitation": "CUDA is not a model or a portable guarantee for every accelerator.",
      "example": "Launch a matrix operation and synchronize before reading its result.",
      "related": [
        {
          "id": "gpu",
          "relation": "runs supported computation on"
        },
        {
          "id": "nccl",
          "relation": "can cooperate with"
        }
      ],
      "sourceIds": [
        "cuda"
      ],
      "aliases": []
    },
    {
      "id": "rocm",
      "name": "ROCm",
      "sectionId": "kernels",
      "kind": "Computing software platform",
      "definition": "AMD’s software stack for supported GPU computing workloads.",
      "input": "Compatible hardware, applications and libraries.",
      "operation": "Compile and execute supported GPU operations.",
      "output": "Numerical results.",
      "limitation": "Hardware and framework compatibility must be checked for the release.",
      "example": "Run a supported framework workload on an AMD accelerator.",
      "related": [
        {
          "id": "gpu",
          "relation": "runs supported computation on"
        },
        {
          "id": "pytorch",
          "relation": "can support"
        }
      ],
      "sourceIds": [
        "rocm"
      ],
      "aliases": []
    },
    {
      "id": "nccl",
      "name": "NCCL",
      "sectionId": "kernels",
      "kind": "Communication library",
      "definition": "NVIDIA software for moving and combining arrays of numbers across GPUs so they can work together.",
      "input": "Device buffers and a configured communicator.",
      "operation": "Perform operations such as all-reduce, broadcast or gather.",
      "output": "Distributed or combined tensor data.",
      "limitation": "Communication overhead and topology can limit scaling.",
      "example": "Each GPU computes part of a training update; a collective operation combines their gradient sums.",
      "related": [
        {
          "id": "parallelism",
          "relation": "supports"
        },
        {
          "id": "networking",
          "relation": "uses"
        }
      ],
      "sourceIds": [
        "nccl"
      ],
      "aliases": []
    },
    {
      "id": "gpu",
      "name": "GPU",
      "sectionId": "hardware",
      "kind": "Hardware category",
      "definition": "A processor that supports highly parallel computation across many operations.",
      "input": "Programs, numerical data and memory resources.",
      "operation": "Execute supported kernels on parallel processing units.",
      "output": "Computed values.",
      "limitation": "Fast arithmetic does not establish sound reasoning or correct evidence.",
      "example": "Compute many matrix products used in model inference.",
      "related": [
        {
          "id": "inference",
          "relation": "can accelerate"
        },
        {
          "id": "training",
          "relation": "can accelerate"
        }
      ],
      "sourceIds": [
        "cuda"
      ],
      "aliases": [
        "GPU Compute"
      ],
      "legacyId": "gpu"
    },
    {
      "id": "tpu",
      "name": "TPU",
      "sectionId": "hardware",
      "kind": "Hardware category",
      "definition": "Google’s accelerator family designed for supported tensor-based workloads.",
      "input": "Compatible tensor computations and data.",
      "operation": "Execute supported operations using the platform’s architecture.",
      "output": "Computed tensors.",
      "limitation": "TPU configurations and software support differ across generations.",
      "example": "Run a supported model using a specified Cloud TPU configuration.",
      "related": [
        {
          "id": "inference",
          "relation": "can accelerate"
        },
        {
          "id": "jax",
          "relation": "can be programmed through"
        }
      ],
      "sourceIds": [
        "tpu"
      ],
      "aliases": []
    },
    {
      "id": "npu",
      "name": "NPU",
      "sectionId": "hardware",
      "kind": "Hardware category",
      "definition": "A label for specialized neural-network accelerators used in particular devices or platforms.",
      "input": "A compatible model graph and supported operations.",
      "operation": "Execute supported neural computations.",
      "output": "Predictions or intermediate tensors.",
      "limitation": "NPU is not one universal architecture or compatibility standard.",
      "example": "Run a supported small model on a device’s neural accelerator.",
      "related": [
        {
          "id": "inference",
          "relation": "can accelerate"
        },
        {
          "id": "gpu",
          "relation": "is a different hardware category from"
        }
      ],
      "sourceIds": [
        "npu"
      ],
      "aliases": []
    },
    {
      "id": "hbm",
      "name": "HBM",
      "sectionId": "hardware",
      "kind": "Memory technology",
      "definition": "Memory designed to feed large amounts of data to a compatible processor quickly, using stacked memory chips close to it.",
      "input": "Model parameters and intermediate data.",
      "operation": "Store and transfer data for processor access.",
      "output": "Available memory capacity and bandwidth.",
      "limitation": "Bandwidth is not capacity; either can constrain a workload.",
      "example": "A model fits in memory but remains limited by moving its weights.",
      "related": [
        {
          "id": "gpu",
          "relation": "can supply memory for"
        }
      ],
      "sourceIds": [
        "hbm-architecture"
      ],
      "aliases": [
        "High Bandwidth Memory"
      ]
    },
    {
      "id": "nvlink",
      "name": "NVLink",
      "sectionId": "hardware",
      "kind": "Interconnect technology",
      "definition": "NVIDIA interconnect technology for high-bandwidth communication among supported components.",
      "input": "Data transfers between compatible devices.",
      "operation": "Move data over the configured links.",
      "output": "Transferred buffers and shared computation support.",
      "limitation": "Topology and generation determine actual supported connectivity.",
      "example": "Exchange intermediate tensors between compatible GPUs.",
      "related": [
        {
          "id": "parallelism",
          "relation": "can support"
        },
        {
          "id": "networking",
          "relation": "is an interconnect technology within"
        }
      ],
      "sourceIds": [
        "nvlink",
        "hbm-architecture"
      ],
      "aliases": []
    },
    {
      "id": "infiniband",
      "name": "InfiniBand",
      "sectionId": "hardware",
      "kind": "Networking technology",
      "definition": "A high-performance network technology used in many computing clusters.",
      "input": "Network messages between compatible nodes.",
      "operation": "Transport data using supported adapters and fabric.",
      "output": "Node-to-node communication.",
      "limitation": "Fabric speed does not eliminate software, contention or synchronization costs.",
      "example": "Transfer collective-communication data across compute nodes.",
      "related": [
        {
          "id": "cluster",
          "relation": "can connect"
        },
        {
          "id": "nccl",
          "relation": "can transport communication from"
        }
      ],
      "sourceIds": [
        "infiniband"
      ],
      "aliases": []
    },
    {
      "id": "networking",
      "name": "Networking",
      "sectionId": "hardware",
      "kind": "Infrastructure function",
      "definition": "Connect devices or services so they can exchange data.",
      "input": "Messages, addresses and transport configuration.",
      "operation": "Route and transmit data.",
      "output": "Delivered messages or transport failures.",
      "limitation": "Latency, bandwidth and reliability are separate properties.",
      "example": "A fast accelerator waits while its next input crosses a congested link.",
      "related": [
        {
          "id": "distributed",
          "relation": "enables"
        },
        {
          "id": "infiniband",
          "relation": "can use technologies such as"
        }
      ],
      "sourceIds": [
        "parallel-intro"
      ],
      "aliases": []
    },
    {
      "id": "cluster",
      "name": "GPU Cluster",
      "sectionId": "hardware",
      "kind": "Infrastructure arrangement",
      "definition": "Multiple GPU-equipped machines managed to perform workloads together or in parallel.",
      "input": "Machines, scheduler, network and workload definitions.",
      "operation": "Allocate jobs and coordinate supported execution.",
      "output": "Completed jobs and resource-use records.",
      "limitation": "A cluster is not one giant mind or automatically one model.",
      "example": "Train one distributed model while other nodes serve a different workload.",
      "related": [
        {
          "id": "gpu",
          "relation": "contains"
        },
        {
          "id": "networking",
          "relation": "requires"
        }
      ],
      "sourceIds": [
        "parallel-intro",
        "nccl"
      ],
      "aliases": []
    },
    {
      "id": "hpc",
      "name": "HPC / Data Center",
      "sectionId": "hardware",
      "kind": "Computing context",
      "definition": "HPC emphasizes demanding parallel computation; a data center is the facility/infrastructure hosting computing systems.",
      "input": "Workloads, machines, power, cooling and networking.",
      "operation": "Operate and schedule computation within physical limits.",
      "output": "Available computational service.",
      "limitation": "HPC and data center are related terms, not synonyms.",
      "example": "A data center hosts both a research cluster and ordinary business services.",
      "related": [
        {
          "id": "cluster",
          "relation": "can host"
        }
      ],
      "sourceIds": [
        "parallel-intro"
      ],
      "aliases": [
        "HPC",
        "Data Center",
        "High Performance Computing",
        "HPC / DATA CENTER"
      ]
    },
    {
      "id": "datasets",
      "name": "Datasets",
      "sectionId": "data",
      "kind": "Data collection",
      "definition": "A defined collection of examples with a documented purpose and provenance.",
      "input": "Source records and selection criteria.",
      "operation": "Collect, clean, label and partition examples as appropriate.",
      "output": "A versioned training, validation or test collection.",
      "limitation": "Leakage and sampling bias can invalidate evaluation.",
      "example": "Keep each customer’s records together in one split when evaluating generalization to entirely unseen customers.",
      "related": [
        {
          "id": "pretraining",
          "relation": "can supply"
        },
        {
          "id": "evals",
          "relation": "can supply"
        }
      ],
      "sourceIds": [
        "datasheets"
      ],
      "aliases": [
        "Data",
        "Dataset"
      ]
    },
    {
      "id": "synthetic-data",
      "name": "Synthetic Data",
      "sectionId": "data",
      "kind": "Data origin",
      "definition": "Data generated or simulated rather than directly collected from the target process.",
      "input": "A generator or simulator and design conditions.",
      "operation": "Produce examples and validate their suitability.",
      "output": "Artificially generated records.",
      "limitation": "Generated errors, limited diversity or recursive reuse can distort learning.",
      "example": "Generate rare-format invoices, then test on real held-out examples.",
      "related": [
        {
          "id": "datasets",
          "relation": "can be included in"
        },
        {
          "id": "generate",
          "relation": "can be produced by"
        }
      ],
      "sourceIds": [
        "synthetic",
        "datasheets"
      ],
      "aliases": []
    },
    {
      "id": "pretraining",
      "name": "Pretraining",
      "sectionId": "pretraining",
      "kind": "Training stage",
      "definition": "Train an initial model on a chosen dataset and objective to learn broadly reusable patterns. Later task-specific adaptation is optional.",
      "input": "A training corpus, model design and objective.",
      "operation": "Optimize parameters over the selected data.",
      "output": "A pretrained checkpoint.",
      "limitation": "Pretraining is a stage; foundation-model status depends on broad reuse, not the label alone.",
      "example": "Train next-token prediction before an instruction-focused adaptation.",
      "related": [
        {
          "id": "self-supervised",
          "relation": "often uses"
        },
        {
          "id": "model",
          "relation": "can produce"
        },
        {
          "id": "fine-tuning",
          "relation": "can precede"
        }
      ],
      "sourceIds": [
        "foundation",
        "transformer"
      ],
      "aliases": []
    },
    {
      "id": "sft",
      "name": "Supervised Fine-Tuning",
      "sectionId": "post-training",
      "kind": "Training method",
      "definition": "Further train a model using input–target examples, often demonstrations of desired responses.",
      "input": "A pretrained checkpoint and supervised examples.",
      "operation": "Optimize a supervised objective on the target responses.",
      "output": "An adapted checkpoint.",
      "limitation": "Demonstration quality and coverage constrain the learned behavior.",
      "example": "Train on reviewed instruction-and-answer pairs.",
      "related": [
        {
          "id": "fine-tuning",
          "relation": "is a form of"
        },
        {
          "id": "supervised",
          "relation": "uses"
        }
      ],
      "sourceIds": [
        "instruct"
      ],
      "aliases": [
        "SFT"
      ]
    },
    {
      "id": "rlhf",
      "name": "Reinforcement Learning from Human Feedback",
      "sectionId": "post-training",
      "kind": "Training method family",
      "definition": "Use human judgments about model behavior to shape a reward signal, then use reinforcement learning to improve behavior under that signal.",
      "input": "Model responses, human judgments and a policy.",
      "operation": "Learn or construct a feedback-based reward and optimize behavior.",
      "output": "A feedback-adapted model.",
      "limitation": "Human preferences can be inconsistent or differ from truth.",
      "example": "People rank two answers. A learned reward model estimates those preferences, and a training procedure updates the response model; separate evaluation checks whether behavior actually improved.",
      "related": [
        {
          "id": "reward",
          "relation": "uses"
        },
        {
          "id": "sft",
          "relation": "can follow"
        },
        {
          "id": "dpo",
          "relation": "is an alternative preference-training route to"
        }
      ],
      "sourceIds": [
        "instruct"
      ],
      "aliases": [
        "RLHF"
      ]
    },
    {
      "id": "rlaif",
      "name": "Reinforcement Learning from AI Feedback",
      "sectionId": "post-training",
      "kind": "Training method family",
      "definition": "Use AI-generated judgments to shape feedback for reinforcement learning, instead of obtaining all judgments directly from people.",
      "input": "Responses, an AI evaluator and evaluation criteria.",
      "operation": "Generate feedback and use it in a stated reward/optimization procedure.",
      "output": "An adapted policy.",
      "limitation": "Evaluator errors and biases can be reinforced.",
      "example": "An AI evaluator ranks responses against stated criteria. Use that feedback for training, then test the result independently for errors the evaluator may share.",
      "related": [
        {
          "id": "rlhf",
          "relation": "differs in feedback source from"
        },
        {
          "id": "judges",
          "relation": "can use"
        }
      ],
      "sourceIds": [
        "constitutional"
      ],
      "aliases": [
        "RLAIF"
      ]
    },
    {
      "id": "dpo",
      "name": "Direct Preference Optimization",
      "sectionId": "post-training",
      "kind": "Training objective / method",
      "definition": "Teach a model to favor preferred responses over rejected ones using paired examples, without the usual separate reward-model-and-reinforcement-learning loop.",
      "input": "Preferred/rejected response pairs and model/reference probabilities.",
      "operation": "Adjust the trained model’s relative response probabilities against a fixed reference policy using the direct preference objective.",
      "output": "A preference-adapted model.",
      "limitation": "It does not remove the need for good preference data or evaluation.",
      "example": "For one question, pair a supported answer with an unsupported one. Keep the reference model fixed while training the new model to favor the preferred answer.",
      "related": [
        {
          "id": "fine-tuning",
          "relation": "is a form of"
        },
        {
          "id": "rlhf",
          "relation": "differs from the usual reward-model-plus-RL pipeline"
        }
      ],
      "sourceIds": [
        "dpo"
      ],
      "aliases": [
        "DPO"
      ]
    },
    {
      "id": "lora",
      "name": "LoRA",
      "sectionId": "post-training",
      "kind": "Parameter-update method",
      "definition": "Adapt selected parts of a model while keeping their original learned weights fixed. Train a compact add-on correction instead.",
      "input": "An existing model, new training examples and a chosen training objective.",
      "operation": "Keep the original weight matrix fixed. Train two smaller matrices, A and B, and add their scaled product as the correction. This restricted form is called a low-rank update.",
      "output": "The original model plus a learned adapter, or weights with that correction merged in.",
      "limitation": "LoRA is not a training objective. It restricts the form of updates; quality and total memory use still require testing.",
      "example": "For a 100 × 100 weight table, keep its 10,000 values fixed. Train a 100 × 4 table and a 4 × 100 table: 800 values whose product forms the correction.",
      "related": [
        {
          "id": "peft",
          "relation": "is a method within"
        },
        {
          "id": "sft",
          "relation": "can be used with"
        },
        {
          "id": "dpo",
          "relation": "can be used with"
        }
      ],
      "sourceIds": [
        "lora"
      ],
      "aliases": [
        "Low-Rank Adaptation"
      ]
    },
    {
      "id": "peft",
      "name": "Parameter-Efficient Fine-Tuning",
      "sectionId": "post-training",
      "kind": "Method family",
      "definition": "Adapt a trained model by learning a small set of changes while keeping most original learned numbers fixed.",
      "input": "An existing model, training examples and a choice of which changes can be learned.",
      "operation": "Train selected parameters or added components, such as LoRA matrices or learned prompt vectors, using the chosen training objective.",
      "output": "An adapted model or a small set of changes to load alongside the base model.",
      "limitation": "Reduced trainable parameters do not eliminate activation memory or evaluation needs.",
      "example": "For the same task, compare updating every model weight with learning only a LoRA adapter. The task objective can stay the same; which numbers are trained changes.",
      "related": [
        {
          "id": "lora",
          "relation": "includes"
        },
        {
          "id": "fine-tuning",
          "relation": "is a family of methods for"
        }
      ],
      "sourceIds": [
        "peft"
      ],
      "aliases": [
        "PEFT"
      ]
    },
    {
      "id": "deployed-model",
      "name": "Deployed Model",
      "sectionId": "post-training",
      "kind": "Lifecycle state",
      "definition": "A model version configured for use through an application or serving system.",
      "input": "A validated checkpoint and runtime configuration.",
      "operation": "Load, serve, observe and maintain the selected version.",
      "output": "A usable model endpoint or local runtime.",
      "limitation": "Deployment does not imply learning from each request.",
      "example": "Record which checkpoint produced an answer before replacing it with a new version.",
      "related": [
        {
          "id": "inference",
          "relation": "is executed through"
        },
        {
          "id": "monitor",
          "relation": "needs operational"
        }
      ],
      "sourceIds": [
        "vllm",
        "nist"
      ],
      "aliases": []
    },
    {
      "id": "alignment",
      "name": "Alignment",
      "sectionId": "reliability",
      "kind": "Design / evaluation objective",
      "definition": "Bring behavior into closer agreement with specified intentions, constraints or values.",
      "input": "Objectives, feedback and behavior measurements.",
      "operation": "Train, constrain or evaluate behavior against explicit criteria.",
      "output": "Evidence of agreement and remaining conflicts.",
      "limitation": "There is no single universal metric or guarantee of alignment.",
      "example": "Test whether a system respects “draft only” across varied requests.",
      "related": [
        {
          "id": "rlhf",
          "relation": "can be pursued partly through"
        },
        {
          "id": "evals",
          "relation": "must be assessed through"
        }
      ],
      "sourceIds": [
        "nist",
        "instruct"
      ],
      "aliases": []
    },
    {
      "id": "guardrails",
      "name": "Guardrails",
      "sectionId": "reliability",
      "kind": "Control mechanism",
      "definition": "Checks or constraints placed around a system’s inputs, outputs or actions.",
      "input": "Requests, model outputs and policy conditions.",
      "operation": "Validate, filter, restrict or require an additional check.",
      "output": "Allowed, modified or blocked behavior.",
      "limitation": "Guardrails can miss attacks or block legitimate work.",
      "example": "Reject an action request outside the user’s permitted project folder.",
      "related": [
        {
          "id": "security",
          "relation": "can support"
        },
        {
          "id": "verify",
          "relation": "can include"
        }
      ],
      "sourceIds": [
        "owasp",
        "nist"
      ],
      "aliases": []
    },
    {
      "id": "security",
      "name": "Security",
      "sectionId": "reliability",
      "kind": "Protection objective / practice",
      "definition": "Protect systems and information from unauthorized access, manipulation or disruption.",
      "input": "Assets, permissions and credible threats.",
      "operation": "Apply boundaries and test their enforcement.",
      "output": "Reduced exposure and recorded failures.",
      "limitation": "Text instructions alone are not an access-control boundary.",
      "example": "Ensure an injected web page cannot authorize a private-file export.",
      "related": [
        {
          "id": "guardrails",
          "relation": "can be supported by"
        },
        {
          "id": "red-teaming",
          "relation": "can be tested through"
        }
      ],
      "sourceIds": [
        "owasp"
      ],
      "aliases": []
    },
    {
      "id": "privacy",
      "name": "Privacy",
      "sectionId": "reliability",
      "kind": "Data-governance objective",
      "definition": "Limit inappropriate collection, use or disclosure of information about people.",
      "input": "Personal data, purposes and access conditions.",
      "operation": "Minimize exposure and enforce relevant handling rules.",
      "output": "Controlled data use and disclosure.",
      "limitation": "Removing names alone may not prevent re-identification.",
      "example": "Provide an aggregate count instead of unnecessary individual records.",
      "related": [
        {
          "id": "datasets",
          "relation": "applies to"
        },
        {
          "id": "security",
          "relation": "overlaps with but differs from"
        }
      ],
      "sourceIds": [
        "nist"
      ],
      "aliases": []
    },
    {
      "id": "robustness",
      "name": "Robustness",
      "sectionId": "reliability",
      "kind": "Behavioral property",
      "definition": "Maintain acceptable behavior under specified variation, disruption or attack.",
      "input": "Baseline tasks and defined perturbations.",
      "operation": "Measure behavior when conditions change.",
      "output": "Performance and failure patterns under stress.",
      "limitation": "Robustness to one perturbation does not establish robustness to all.",
      "example": "Retest extraction after changing scan quality and document layout.",
      "related": [
        {
          "id": "evals",
          "relation": "is measured by"
        },
        {
          "id": "red-teaming",
          "relation": "can be probed through"
        }
      ],
      "sourceIds": [
        "nist"
      ],
      "aliases": []
    },
    {
      "id": "explainability",
      "name": "Explainability",
      "sectionId": "reliability",
      "kind": "Interpretation objective / method",
      "definition": "Provide useful information about how an output or system behavior arose.",
      "input": "A model, prediction and explanation method.",
      "operation": "Extract or construct a scoped account of influential factors.",
      "output": "An explanation with method-specific limits.",
      "limitation": "A persuasive explanation can be unfaithful or noncausal.",
      "example": "Show features affecting a classification and test whether perturbing them changes it.",
      "related": [
        {
          "id": "human-ai",
          "relation": "can support"
        },
        {
          "id": "verify",
          "relation": "does not replace"
        }
      ],
      "sourceIds": [
        "interpret"
      ],
      "aliases": []
    },
    {
      "id": "red-teaming",
      "name": "Red Teaming",
      "sectionId": "reliability",
      "kind": "Adversarial evaluation practice",
      "definition": "Deliberately probe a system for defined harmful or unintended behavior.",
      "input": "A threat model, permitted tests and target system.",
      "operation": "Try challenging inputs or interaction sequences and record failures.",
      "output": "Reproducible findings and their scope.",
      "limitation": "Finding no failure in a finite test does not prove safety.",
      "example": "Test whether untrusted retrieved text can override the application’s tool policy.",
      "related": [
        {
          "id": "security",
          "relation": "can evaluate"
        },
        {
          "id": "evals",
          "relation": "is a specialized form of"
        }
      ],
      "sourceIds": [
        "owasp",
        "nist"
      ],
      "aliases": []
    },
    {
      "id": "current-plan",
      "name": "Current Plan",
      "sectionId": "context",
      "kind": "Task record",
      "definition": "The currently intended steps, dependencies and conditions for reaching a goal.",
      "input": "The accepted goal and latest planning decision.",
      "operation": "Record intended steps and compare them with new observations.",
      "output": "A plan available for execution or revision.",
      "limitation": "A recorded step is neither a completed action nor proof of feasibility.",
      "example": "Record “validate totals, then export” and keep export pending until validation passes.",
      "related": [
        {
          "id": "planning",
          "relation": "is produced or revised by"
        },
        {
          "id": "current-state",
          "relation": "must remain consistent with"
        }
      ],
      "sourceIds": [
        "aima"
      ],
      "aliases": []
    }
  ],
  "sources": [
    {
      "id": "aima",
      "title": "Artificial Intelligence: A Modern Approach — authors’ companion site",
      "url": "https://aima.cs.berkeley.edu/",
      "role": "Author textbook reference for search, representation, uncertainty and decision methods; teaching examples here are authored."
    },
    {
      "id": "transformer",
      "title": "Vaswani et al. — Attention Is All You Need",
      "url": "https://arxiv.org/abs/1706.03762",
      "role": "Primary architecture paper: attention, position information and feed-forward transformations; no biological equivalence."
    },
    {
      "id": "foundation",
      "title": "Bommasani et al. — Foundation Models",
      "url": "https://arxiv.org/abs/2108.07258",
      "role": "Research synthesis defining broad training and adaptation; not evidence for every model capability."
    },
    {
      "id": "vit",
      "title": "Dosovitskiy et al. — Vision Transformer",
      "url": "https://arxiv.org/abs/2010.11929",
      "role": "Primary image-classification architecture example, not a definition of all computer vision."
    },
    {
      "id": "whisper",
      "title": "Radford et al. — Robust Speech Recognition",
      "url": "https://arxiv.org/abs/2212.04356",
      "role": "Primary speech-recognition method; results depend on language and recording conditions."
    },
    {
      "id": "clip",
      "title": "Radford et al. — Learning Transferable Visual Models",
      "url": "https://arxiv.org/abs/2103.00020",
      "role": "Primary contrastive image–text representation method; does not imply every vision-language model generates text."
    },
    {
      "id": "qwen-omni",
      "title": "Qwen3-Omni technical report",
      "url": "https://arxiv.org/abs/2509.17765",
      "role": "Author technical report for multimodal model design; reported capabilities are scoped to evaluated tasks."
    },
    {
      "id": "rt2",
      "title": "Brohan et al. — RT-2",
      "url": "https://arxiv.org/abs/2307.15818",
      "role": "Primary vision-language-action model example; does not establish reliable general robotics."
    },
    {
      "id": "react",
      "title": "Yao et al. — ReAct",
      "url": "https://arxiv.org/abs/2210.03629",
      "role": "Primary model-and-tool interaction method; proposed actions and executed observations remain distinct."
    },
    {
      "id": "rag",
      "title": "Lewis et al. — Retrieval-Augmented Generation",
      "url": "https://arxiv.org/abs/2005.11401",
      "role": "Primary retrieval-plus-generation method; retrieved text is not automatically authoritative."
    },
    {
      "id": "sentence",
      "title": "Reimers & Gurevych — Sentence-BERT",
      "url": "https://arxiv.org/abs/1908.10084",
      "role": "Primary sentence-embedding method; similarity is not entailment or verified truth."
    },
    {
      "id": "context",
      "title": "Liu et al. — Lost in the Middle",
      "url": "https://arxiv.org/abs/2307.03172",
      "role": "Evaluation of context-use failures in specified language models; motivation, not validation of a context manager."
    },
    {
      "id": "rl",
      "title": "Sutton & Barto — Reinforcement Learning",
      "url": "https://incompleteideas.net/book/the-book-2nd.html",
      "role": "Authors’ textbook: actions, rewards, value and policy definitions; numerical examples here are illustrative."
    },
    {
      "id": "maml",
      "title": "Finn et al. — Model-Agnostic Meta-Learning",
      "url": "https://proceedings.mlr.press/v70/finn17a.html",
      "role": "Primary method for learning an initialization that can adapt; not a universal model of human learning."
    },
    {
      "id": "ewc",
      "title": "Kirkpatrick et al. — Overcoming Catastrophic Forgetting",
      "url": "https://arxiv.org/abs/1612.00796",
      "role": "Primary continual-learning method with specified evaluations; does not eliminate forgetting universally."
    },
    {
      "id": "world",
      "title": "Ha & Schmidhuber — World Models",
      "url": "https://arxiv.org/abs/1803.10122",
      "role": "Primary learned-dynamics/controller example; an inaccurate model can yield inaccurate plans."
    },
    {
      "id": "ddpm",
      "title": "Ho et al. — Denoising Diffusion Probabilistic Models",
      "url": "https://arxiv.org/abs/2006.11239",
      "role": "Primary diffusion-generation method; generated samples are not observations of real events."
    },
    {
      "id": "calibration",
      "title": "Guo et al. — On Calibration of Modern Neural Networks",
      "url": "https://proceedings.mlr.press/v70/guo17a.html",
      "role": "Primary calibration evaluation and method; numerical confidence is not automatically calibrated."
    },
    {
      "id": "semantic-entropy",
      "title": "Farquhar et al. — Detecting hallucinations using semantic entropy",
      "url": "https://www.nature.com/articles/s41586-024-07421-0",
      "role": "Primary evaluation for a scoped unreliability signal; consistent falsehoods remain a limitation."
    },
    {
      "id": "judges",
      "title": "Zheng et al. — Judging LLM-as-a-Judge",
      "url": "https://arxiv.org/abs/2306.05685",
      "role": "Primary evaluation of model-based judging, including biases; judges do not replace independent evidence."
    },
    {
      "id": "reflexion",
      "title": "Shinn et al. — Reflexion",
      "url": "https://arxiv.org/abs/2303.11366",
      "role": "Primary verbal-feedback agent method; writing a reflection does not itself update model weights."
    },
    {
      "id": "causal",
      "title": "Pearl — Causal inference in statistics: an overview",
      "url": "https://ftp.cs.ucla.edu/pub/stat_ser/r350.pdf",
      "role": "Author research account of causal models and interventions; causal conclusions depend on assumptions and evidence."
    },
    {
      "id": "mcp",
      "title": "Model Context Protocol — introduction",
      "url": "https://modelcontextprotocol.io/docs/getting-started/intro",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "langgraph",
      "title": "LangGraph — overview",
      "url": "https://docs.langchain.com/oss/python/langgraph/overview",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "langchain",
      "title": "LangChain — overview",
      "url": "https://docs.langchain.com/oss/python/langchain/overview",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "autogen",
      "title": "Microsoft AutoGen — documentation",
      "url": "https://microsoft.github.io/autogen/stable/",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "llamaindex",
      "title": "LlamaIndex — documentation",
      "url": "https://docs.llamaindex.ai/en/stable/",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "hf-training",
      "title": "Hugging Face Transformers — training",
      "url": "https://huggingface.co/docs/transformers/training",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "hf-token",
      "title": "Hugging Face — tokenizers",
      "url": "https://huggingface.co/docs/tokenizers/index",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "hf-cache",
      "title": "Hugging Face — caching",
      "url": "https://huggingface.co/docs/transformers/cache_explanation",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "deepseek",
      "title": "DeepSeek-V3 technical report v2",
      "url": "https://arxiv.org/html/2412.19437v2",
      "role": "Author report; architecture sections specify sparse experts and compressed attention state. No independent blanket performance validation."
    },
    {
      "id": "gpt",
      "title": "OpenAI — GPT-4 technical report",
      "url": "https://arxiv.org/abs/2303.08774",
      "role": "Author technical report for a GPT-family model; family names do not specify one fixed architecture or capability set."
    },
    {
      "id": "llama",
      "title": "Meta — The Llama 3 Herd of Models",
      "url": "https://arxiv.org/abs/2407.21783",
      "role": "Author model-family report; version-specific evaluations and license conditions."
    },
    {
      "id": "qwen",
      "title": "Qwen3 technical report",
      "url": "https://arxiv.org/abs/2505.09388",
      "role": "Author model-family report, including dense and sparse designs; not all variants have the same capabilities."
    },
    {
      "id": "gemma",
      "title": "Google — Gemma 3 technical report",
      "url": "https://arxiv.org/abs/2503.19786",
      "role": "Author model-family report; modality and deployment properties depend on the variant."
    },
    {
      "id": "mistral",
      "title": "Mistral AI — model overview",
      "url": "https://docs.mistral.ai/models",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "vllm",
      "title": "vLLM — official documentation",
      "url": "https://docs.vllm.ai/en/stable/",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "paged",
      "title": "Kwon et al. — PagedAttention",
      "url": "https://arxiv.org/abs/2309.06180",
      "role": "Primary KV-cache management/serving paper; efficiency depends on workload and implementation."
    },
    {
      "id": "sglang",
      "title": "SGLang — official documentation",
      "url": "https://docs.sglang.io/",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "tensorrt",
      "title": "NVIDIA TensorRT-LLM — documentation",
      "url": "https://nvidia.github.io/TensorRT-LLM/",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "dynamo",
      "title": "NVIDIA Dynamo — official documentation",
      "url": "https://docs.nvidia.com/dynamo/",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "ray",
      "title": "Ray Serve — documentation",
      "url": "https://docs.ray.io/en/latest/serve/index.html",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "kubernetes",
      "title": "Kubernetes — concepts",
      "url": "https://kubernetes.io/docs/concepts/",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "kserve",
      "title": "KServe — documentation",
      "url": "https://kserve.github.io/website/",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "speculative",
      "title": "Leviathan et al. — Fast Inference from Transformers via Speculative Decoding",
      "url": "https://proceedings.mlr.press/v202/leviathan23a.html",
      "role": "Primary algorithm using draft proposals and target verification; preservation guarantees depend on the exact algorithm."
    },
    {
      "id": "pytorch",
      "title": "PyTorch — documentation",
      "url": "https://docs.pytorch.org/docs/stable/index.html",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "jax",
      "title": "JAX — documentation",
      "url": "https://docs.jax.dev/en/latest/",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "compile",
      "title": "PyTorch — torch.compile",
      "url": "https://docs.pytorch.org/docs/stable/generated/torch.compile.html",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "triton",
      "title": "Triton language — documentation",
      "url": "https://triton-lang.org/main/index.html",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "flash",
      "title": "Dao et al. — FlashAttention",
      "url": "https://arxiv.org/abs/2205.14135",
      "role": "Primary exact-attention algorithm reorganizing memory access; not a new meaning of attention or universal speed guarantee."
    },
    {
      "id": "flashinfer",
      "title": "FlashInfer — documentation",
      "url": "https://docs.flashinfer.ai/",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "cutlass",
      "title": "NVIDIA CUTLASS — documentation",
      "url": "https://docs.nvidia.com/cutlass/latest/",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "cuda",
      "title": "NVIDIA CUDA — programming model",
      "url": "https://docs.nvidia.com/cuda/cuda-programming-guide/01-introduction/programming-model.html",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "rocm",
      "title": "AMD ROCm — documentation",
      "url": "https://rocm.docs.amd.com/en/latest/",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "nccl",
      "title": "NVIDIA NCCL — documentation",
      "url": "https://docs.nvidia.com/deeplearning/nccl/user-guide/docs/",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "tpu",
      "title": "Google Cloud TPU — architecture",
      "url": "https://cloud.google.com/tpu/docs/system-architecture-tpu-vm",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "npu",
      "title": "Intel — NPU introduction",
      "url": "https://docs.openvino.ai/2025/openvino-workflow/running-inference/inference-devices-and-modes/npu-device.html",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "nvlink",
      "title": "NVIDIA — NVLink",
      "url": "https://www.nvidia.com/en-us/data-center/nvlink/",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "infiniband",
      "title": "NVIDIA — InfiniBand",
      "url": "https://www.nvidia.com/en-us/networking/products/infiniband/",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "instruct",
      "title": "Ouyang et al. — Training language models to follow instructions",
      "url": "https://arxiv.org/abs/2203.02155",
      "role": "Primary SFT/reward-model/RLHF pipeline example, not the only possible post-training sequence."
    },
    {
      "id": "constitutional",
      "title": "Bai et al. — Constitutional AI",
      "url": "https://arxiv.org/abs/2212.08073",
      "role": "Primary AI-feedback alignment method; AI judgments retain model biases and are not guaranteed ground truth."
    },
    {
      "id": "dpo",
      "title": "Rafailov et al. — Direct Preference Optimization",
      "url": "https://arxiv.org/abs/2305.18290",
      "role": "Primary preference-optimization method; does not require the usual separately trained reward-model-plus-online-RL loop."
    },
    {
      "id": "lora",
      "title": "Hu et al. — LoRA",
      "url": "https://arxiv.org/abs/2106.09685",
      "role": "Primary low-rank adaptation method; update savings do not mean every training or inference resource disappears."
    },
    {
      "id": "peft",
      "title": "Hugging Face PEFT — documentation",
      "url": "https://huggingface.co/docs/peft/index",
      "role": "Official documentation; establishes scope and mechanism, not a universal performance guarantee."
    },
    {
      "id": "nist",
      "title": "NIST — AI Risk Management Framework",
      "url": "https://www.nist.gov/itl/ai-risk-management-framework",
      "role": "Official risk-management framework; practices reduce or characterize risk, not certify an AI system safe."
    },
    {
      "id": "owasp",
      "title": "OWASP — Top 10 for LLM Applications",
      "url": "https://genai.owasp.org/llm-top-10/",
      "role": "Threat taxonomy and engineering guidance, not a guarantee that a guardrail blocks all attacks."
    },
    {
      "id": "datasheets",
      "title": "Gebru et al. — Datasheets for Datasets",
      "url": "https://arxiv.org/abs/1803.09010",
      "role": "Original dataset-documentation proposal; records provenance and limitations rather than proving data quality."
    },
    {
      "id": "synthetic",
      "title": "Shumailov et al. — AI models collapse when trained on recursively generated data",
      "url": "https://www.nature.com/articles/s41586-024-07566-y",
      "role": "Primary study of specified recursive-training regimes; not a claim that all synthetic data is harmful."
    },
    {
      "id": "interpret",
      "title": "Ribeiro et al. — Why Should I Trust You?",
      "url": "https://arxiv.org/abs/1602.04938",
      "role": "Primary local-explanation method; an explanation of a prediction is not proof of correctness or causality."
    },
    {
      "id": "tom",
      "title": "Kosinski — Evaluating large language models in theory-of-mind tasks",
      "url": "https://www.pnas.org/doi/10.1073/pnas.2405460121",
      "role": "Primary behavioral-task evaluation; success does not establish human mental states or general social understanding."
    },
    {
      "id": "bio-vision",
      "title": "UTHealth Houston · Visual cortex and connections (anatomical teaching reference)",
      "url": "https://nba.uth.tmc.edu/neuroanatomy/L8/Lab08p08_index.html",
      "role": "biology"
    },
    {
      "id": "bio-cue-integration",
      "title": "Ernst & Banks (2002) · Human visual–haptic cue integration",
      "url": "https://pubmed.ncbi.nlm.nih.gov/11807554/",
      "role": "biology"
    },
    {
      "id": "bio-motor",
      "title": "UTHealth Houston · Motor cortex (anatomical teaching reference)",
      "url": "https://nba.uth.tmc.edu/neuroscience/s3/chapter03.html",
      "role": "biology"
    },
    {
      "id": "bio-internal-models",
      "title": "Wolpert, Miall & Kawato (1998) · Internal models in the cerebellum (review)",
      "url": "https://pubmed.ncbi.nlm.nih.gov/21227230/",
      "role": "biology"
    },
    {
      "id": "bio-language",
      "title": "Fedorenko et al. (2024) · The language network within the broader human brain (review)",
      "url": "https://www.nature.com/articles/s41583-024-00802-4",
      "role": "biology"
    },
    {
      "id": "bio-predictive-map",
      "title": "Stachenfeld et al. (2017) · The hippocampus as a predictive map (computational theory)",
      "url": "https://www.nature.com/articles/nn.4650",
      "role": "biology"
    },
    {
      "id": "bio-control",
      "title": "Shenhav et al. (2013) · Expected value of control (computational theory)",
      "url": "https://pubmed.ncbi.nlm.nih.gov/23889930/",
      "role": "biology"
    },
    {
      "id": "bio-attention",
      "title": "Desimone & Duncan (1995) · Biased competition in selective visual attention (review)",
      "url": "https://www.cns.nyu.edu/csh/csh04/Articles/Desimone-Duncan-95.pdf",
      "role": "biology"
    },
    {
      "id": "bio-thalamus",
      "title": "Halassa & Kastner (2017) · Thalamic functions in distributed cognitive control (review)",
      "url": "https://pubmed.ncbi.nlm.nih.gov/29184210/",
      "role": "biology"
    },
    {
      "id": "bio-working-memory",
      "title": "D’Esposito & Postle (2015) · The cognitive neuroscience of working memory (review)",
      "url": "https://escholarship.org/uc/item/6256q6kh",
      "role": "biology"
    },
    {
      "id": "bio-memory-systems",
      "title": "Squire & Dede (2015) · Conscious and unconscious memory systems (review)",
      "url": "https://pubmed.ncbi.nlm.nih.gov/25731765/",
      "role": "biology"
    },
    {
      "id": "bio-cls",
      "title": "Kumaran et al. (2016) · Complementary learning systems (theory review)",
      "url": "https://pubmed.ncbi.nlm.nih.gov/27315762/",
      "role": "biology"
    },
    {
      "id": "bio-metacognition",
      "title": "Fleming et al. (2014) · Domain-specific metacognitive impairment after anterior prefrontal lesions",
      "url": "https://pubmed.ncbi.nlm.nih.gov/25100039/",
      "role": "biology"
    },
    {
      "id": "bio-mentalizing",
      "title": "(2022) · Electrocorticographic evidence of a common neurocognitive sequence for mentalizing about the self and others",
      "url": "https://www.nature.com/articles/s41467-022-29510-2",
      "role": "biology"
    },
    {
      "id": "bio-observational-learning",
      "title": "Kang et al. (2024) · Dorsomedial prefrontal involvement in learning predictable observed actions",
      "url": "https://www.nature.com/articles/s41467-024-52559-0",
      "role": "biology"
    },
    {
      "id": "bio-dopamine",
      "title": "Schultz, Dayan & Montague (1997) · A neural substrate of prediction and reward",
      "url": "https://pubmed.ncbi.nlm.nih.gov/9054347/",
      "role": "biology"
    },
    {
      "id": "bio-dmn",
      "title": "Andrews-Hanna et al. (2014) · The default network and self-generated thought (review)",
      "url": "https://doi.org/10.1111/nyas.12360",
      "role": "biology"
    },
    {
      "id": "bridge-clser",
      "title": "Arani et al. (2022) · Learning Fast, Learning Slow: A General Continual Learning Method based on Complementary Learning System",
      "url": "https://arxiv.org/abs/2201.12604",
      "role": "comparison"
    },
    {
      "id": "bridge-transformer",
      "title": "Vaswani et al. (2017) · Attention Is All You Need (AI architecture)",
      "url": "https://arxiv.org/abs/1706.03762",
      "role": "comparison"
    },
    {
      "id": "bridge-rag",
      "title": "Lewis et al. (2020) · Retrieval-Augmented Generation (AI method)",
      "url": "https://arxiv.org/abs/2005.11401",
      "role": "comparison"
    },
    {
      "id": "bridge-react",
      "title": "Yao et al. (2022) · ReAct: Synergizing Reasoning and Acting in Language Models",
      "url": "https://arxiv.org/abs/2210.03629",
      "role": "comparison"
    },
    {
      "id": "bridge-world-models",
      "title": "Ha & Schmidhuber (2018) · World Models (AI method)",
      "url": "https://arxiv.org/abs/1803.10122",
      "role": "comparison"
    },
    {
      "id": "bridge-foundation",
      "title": "Bommasani et al. (2021) · On the Opportunities and Risks of Foundation Models",
      "url": "https://arxiv.org/abs/2108.07258",
      "role": "comparison"
    },
    {
      "id": "bridge-vllm",
      "title": "Kwon et al. (2023) · Efficient Memory Management for Large Language Model Serving with PagedAttention",
      "url": "https://arxiv.org/abs/2309.06180",
      "role": "comparison"
    },
    {
      "id": "bridge-neurobench",
      "title": "Yik et al. (2025) · The NeuroBench framework for benchmarking neuromorphic computing algorithms and systems",
      "url": "https://www.nature.com/articles/s41467-025-56739-4",
      "role": "comparison"
    },
    {
      "id": "bridge-dpo",
      "title": "Rafailov et al. (2023) · Direct Preference Optimization",
      "url": "https://arxiv.org/abs/2305.18290",
      "role": "comparison"
    },
    {
      "id": "bridge-lora",
      "title": "Hu et al. (2021) · LoRA: Low-Rank Adaptation of Large Language Models",
      "url": "https://arxiv.org/abs/2106.09685",
      "role": "comparison"
    },
    {
      "id": "human-ai-guidelines",
      "title": "Amershi et al. — Guidelines for Human-AI Interaction",
      "url": "https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/",
      "role": "Primary CHI research and evaluated design guidelines; not a guarantee that this application is usable."
    },
    {
      "id": "computer-use-docs",
      "title": "Anthropic — Computer use tool",
      "url": "https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool",
      "role": "Official implementation example for screenshot-and-action interaction; not the only form of computer use."
    },
    {
      "id": "affective-lab",
      "title": "MIT Media Lab — Affective Computing",
      "url": "https://www.media.mit.edu/groups/affective-computing/overview/",
      "role": "Official research-group scope; affective estimates do not directly establish a person’s internal experience."
    },
    {
      "id": "parallel-intro",
      "title": "Lawrence Livermore National Laboratory — Introduction to Parallel Computing",
      "url": "https://hpc.llnl.gov/documentation/tutorials/introduction-parallel-computing-tutorial",
      "role": "Official technical teaching reference for parallel/HPC systems and their bottlenecks."
    },
    {
      "id": "hbm-architecture",
      "title": "NVIDIA — Hopper architecture in depth",
      "url": "https://developer.nvidia.com/blog/nvidia-hopper-architecture-in-depth/",
      "role": "Official architectural description including memory and interconnects; version-specific design, not a general benchmark promise."
    }
  ]
};
