"""Everyday explanations and the same recorded build checkpoint.

Shortening does not establish a new result. Original course names and all prior
build evidence remain in the structured map and expanded technical detail.
"""
SIMPLE = {}

def p(key, topic, meaning, has, missing):
    assert key not in SIMPLE
    SIMPLE[key] = dict(topic=topic, meaning=meaning, has=has, missing=missing)

# Week 1
p('01.01', 'Keeping a case moving',
  'Prepare the information, run the AI, check its answer and save the work.',
  'Saves cases and actions. Earlier research reached Qualification; the latest research test failed.',
  'The complete journey through supplier replies and the buyer’s decision.')
p('01.02', 'How AI reads and writes',
  'The AI uses small pieces of text and their relationships to write an answer.',
  'Online AI for answers; search tools run on this computer.',
  'Evidence from long briefs and quotes that important conditions are not missed.')
p('01.03', 'Why an answer takes time',
  'The AI first reads your request, then writes its answer. Either can be slow.',
  'Records total AI-call and search time.',
  'A clear breakdown of where the buyer is waiting.')
p('01.04', 'Reusing unchanged instructions',
  'Keep earlier AI reading work so identical instructions need less processing.',
  'Uses repeated instructions and checks whether evidence is current.',
  'A check of class-software support and a comparison showing whether reuse helps.')
p('01.05', 'Ways to share AI work',
  'GPUs are AI processors. Models can run copies, split work, or use internal specialist sections.',
  'Uses online AI and search on this computer.',
  'The planned two-GPU class setup and its results.')
p('01.06', 'Counting useful results',
  'Count work finished correctly and on time, not just how many answers the AI produces.',
  'Records time, attempts, failures and unfinished work.',
  'Human-checked scores for useful, timely case completion.')
p('01.07', 'Knowing which version worked',
  'Record the AI, instructions, source data and software behind each result.',
  'Saved versions, settings and test records.',
  'Updated comparison records whenever the software changes.')

# Week 2
p('02.01', 'How much GPU memory is needed',
  'Longer documents and more requests at once use more GPU memory.',
  'Online AI and search running on this computer.',
  'Class GPU details and measurements of what fits.')
p('02.02', 'Handling requests together',
  'Let requests share the AI processor, adding new ones as others finish.',
  'Groups local search work and limits queued jobs.',
  'Main-AI request grouping and its waiting/capacity benefit are not yet checked.')
p('02.03', 'Using GPU memory efficiently',
  'Store the AI’s temporary reading work in small blocks to waste less memory.',
  'Working online AI calls and local search.',
  'Check whether the class AI software supports this and how much it helps.')
p('02.04', 'Reuse without old facts',
  'Reuse unchanged instructions while still giving the AI the latest quotation and requirements.',
  'Checks changed evidence, dates and access rights.',
  'A reuse-on/off comparison, including changed facts and possible no benefit.')
p('02.05', 'Who runs each part',
  'One part writes AI answers; other software manages the requests and computers.',
  'Runs case work and calls an online AI service.',
  'Named owners and recovery steps for Saqr and the AI service.')
p('02.06', 'Managing many AI computers',
  'Send requests between AI computers, move temporary memory and adjust available capacity.',
  'One case coordinator and a simple online AI connection.',
  'The larger system is not built; no current need has been shown.')
p('02.07', 'Explaining waits and charges',
  'Keep a history showing what ran, how long it took, what failed and what it cost.',
  'Saved actions, search times and AI-use records.',
  'One readable history; some provider timings and costs are still unknown.')

# Week 3
p('03.01', 'Comparing AI setups fairly',
  'Give each setup the same tasks and note any differences in models or conditions.',
  'Online AI calls work; the connection can be replaced.',
  'A repeatable comparison with the class setup.')
p('03.02', 'When memory runs short',
  'Watch memory use and what happens when more requests arrive than can fit.',
  'Limits on local search and online AI calls.',
  'Measurements of class GPU memory pressure and failures.')
p('03.03', 'Long and short requests together',
  'Read long documents in pieces while continuing to answer other requests.',
  'Limits on AI calls and grouped local search work.',
  'A comparison of main-AI settings with short and long requests.')
p('03.04', 'Automatic instruction reuse',
  'The AI software notices identical starting text and reuses its earlier processing.',
  'Shared instructions; each case’s evidence stays separate.',
  'A test showing whether automatic reuse reduces waiting.')
p('03.05', 'Making an AI model run efficiently',
  'Prepare a model file for software that can run it efficiently.',
  'A working local tool that scores which evidence looks relevant.',
  'Keep checking that tool; other model conversions are optional and untested.')
p('03.06', 'Testing real waiting times',
  'Try different document sizes and several users; include slow and failed requests.',
  'Records search time and total AI-call time.',
  'Busy-use tests and detailed timing of the main AI’s answer.')

# Week 4
p('04.01', 'Separating Saqr from its AI host',
  'Managing a buying case is different from managing the computers that run the AI.',
  'A case coordinator and a replaceable AI connection.',
  'Clear ownership of Saqr and the chosen AI-running setup.')
p('04.02', 'Choosing an AI copy',
  'Choose between full AI copies using their earlier work and queue waits.',
  'One path to the main online AI.',
  'No choice between several copies or measured benefit from doing so.')
p('04.03', 'Separating reading and writing',
  'Use different AI computers to read requests and to write answers.',
  'Online AI processes long research requests.',
  'No split setup selected or measured reason to add one.')
p('04.04', 'Moving temporary AI memory',
  'Move earlier AI reading work between computers when a split setup requires it.',
  'Saved supplier evidence, which is different from temporary AI memory.',
  'No selected setup needing these transfers.')
p('04.05', 'Adding or removing AI capacity',
  'Decide how many AI workers run, which computers they use and when capacity changes.',
  'Workers have fixed limits, deadlines and saved case progress.',
  'No automatic AI-computer management or demonstrated need for it.')
p('04.06', 'Surviving failures and busy periods',
  'Check what happens when the AI service fails or many requests arrive together.',
  'Saved progress, recovery checks and records of uncertain charges.',
  'Repeated recovery tests on the chosen host.')

# Week 5
p('05.01', 'Understanding the class hardware',
  'Check GPU memory, calculation speed and the connection between GPUs.',
  'Local timing measurements and comparison tools.',
  'The selected class model, GPU details and measurements.')
p('05.02', 'Running two AI copies',
  'For answering requests, each GPU can run a full model copy and handle separate requests.',
  'One main online AI and case limits.',
  'A two-copy class comparison, if the model fits each GPU.')
p('05.03', 'Splitting a model into stages',
  'Put successive parts of one AI model on different GPUs.',
  'Separate buying steps; the AI model itself is not split this way.',
  'No staged model setup or reason to choose one yet.')
p('05.04', 'Choosing AI-running software',
  'Compare one program or request-handling setting using the same tasks.',
  'An online AI starting point and comparison tools.',
  'One focused class comparison agreed with Manzoor.')
p('05.05', 'Deciding which job goes first',
  'Serve jobs by arrival, length, importance or deadline.',
  'Queued jobs and fixed work limits.',
  'Tests of buyer waiting and fairness when busy.')
p('05.06', 'Adjusting request grouping automatically',
  'Change how many requests share the AI processor as demand or waiting changes.',
  'A controller for case information, not GPU request grouping.',
  'No automatic grouping control or measured need for it.')

# Week 6
p('06.01', 'Idle time between model stages',
  'In a staged model, one GPU may wait while another finishes its part.',
  'Recoverable case steps; no model split into stages.',
  'A chosen staged model to measure, if ever needed.')
p('06.02', 'Sharing one calculation across GPUs',
  'Split calculations inside one part of a model; the GPUs keep exchanging results.',
  'Online AI and search running on this computer.',
  'A supported two-GPU class test and its measurements.')
p('06.03', 'Experts inside an AI model',
  'Some AI models contain internal specialist sections and choose which ones to use.',
  'Five sourcing agents, which are different from specialist sections inside an AI model.',
  'No setup selected for spreading those internal sections across devices.')
p('06.04', 'Combining model-splitting methods',
  'Use several ways of splitting a model to suit the available computers.',
  'A simple online AI connection and local search.',
  'No demonstrated need for a combined setup.')
p('06.05', 'Finding and fixing slow parts',
  'Measure first, then check whether smaller number formats save work without worse answers.',
  'Fixed model files and checks on results and resource use.',
  'Fair comparisons of model speed, cost and answer quality.')

# Week 7
p('07.01', 'Three different job queues',
  'Choose the computer, send the request, then decide what the AI processes next.',
  'Separate queues for research and other background work.',
  'Clear buyer waiting and AI-capacity limits.')
p('07.02', 'Sharing a GPU',
  'Jobs can take turns, run together, or use supported separate parts of a GPU.',
  'Local search and online AI; no shared-GPU setup.',
  'No established need or tested separation between GPU-sharing jobs.')
p('07.03', 'Limits for each buyer',
  'Decide whether a new request may start, must wait, or is refused.',
  'Case budgets, deadlines and checks before starting work.',
  'Buyer/team limits and clear waiting messages for shared use.')
p('07.04', 'What stopping really stops',
  'Stopping Saqr may not stop an outside AI request already accepted.',
  'Pause/cancel history and records of known or uncertain charges.',
  'Clear running status and checked decisions before retrying.')
p('07.05', 'Finding enough GPUs together',
  'Some jobs need several suitable GPUs at once, not scattered free memory.',
  'Jobs with fixed limits and simple worker controls.',
  'No demonstrated need for a special multi-GPU job-placement tool.')

# Week 8
p('08.01', 'The parts of AI hosting',
  'Separate the AI program, its request connection, the hosting service and each running copy.',
  'Working online AI calls and local search tools.',
  'A checked class setup and a choice for running the product.')
p('08.02', 'Ready to start and safe to stop',
  'Check a service is alive, ready for work and safe to shut down.',
  'Service health checks and workers with fixed limits.',
  'Readiness and safe-stop tests on the chosen host.')
p('08.03', 'Starting fresh or staying ready',
  'Keeping AI ready can shorten the first wait, but may cost money while unused.',
  'Reuses local models and records call times.',
  'Class startup/waiting measurements and clear paid idle-cost assumptions.')
p('08.04', 'Updating without losing work',
  'Release a change carefully and return to the earlier version if it fails.',
  'Saved versions, controlled switching and local recovery.',
  'An update-and-recovery rehearsal on the chosen host.')
p('08.05', 'Choosing different AI models',
  'Use different models for different tasks, or try a stronger one after a poor answer.',
  'One main answering model plus separate search tools.',
  'No automatic model choice or proven reason to add it.')
p('08.06', 'Reusing work safely',
  'Reuse earlier work only while its facts, access rights and request still match.',
  'Checks on saved evidence, changed access and how current it is.',
  'Whole-answer reuse is untested; existing safeguards still need checking.')
p('08.07', 'Finding the best evidence',
  'Search for useful evidence, put the best passages first and give them to the AI.',
  'Search, extra ranking and must-have checks ran; the overall research test still failed.',
  'Human checks of evidence quality and a successful current transfer to Qualification.')
p('08.08', 'Useful answers at a sensible cost',
  'Lower costs only while answers remain good enough and arrive in time.',
  'Usage records and a plan to compare four versions.',
  'The planned 240 runs and full costs per outcome.')
p('08.09', 'Testing the whole chain',
  'Watch each step and deliberately test slow services, heavy use and failures.',
  'Activity records. Latest real test failed on wrong reference numbers and then timed out.',
  'A successful test of later fixes, recovery and busy use.')
p('08.10', 'Extra training for a specific task',
  'Train a small add-on to change how an existing AI handles a task.',
  'The existing model with better information and instructions.',
  'No extra training yet; later work needs persistent mistakes and separate test examples.')
p('08.11', 'Taking turns in model memory',
  'Load different AI models as needed instead of keeping them all in memory.',
  'Local search tools and one online answering model.',
  'No automatic model swapping or demonstrated need for it.')
p('08.12', 'Pausing unused AI',
  'Pause unused AI capacity and accept a wait when it starts again.',
  'Online AI calls and limits on local work.',
  'A chosen host with useful pause and billing controls.')
p('08.13', 'How many buyers can use Saqr',
  'Choose a safe user limit and keep spare capacity for busy periods and failures.',
  'Usage, failure and unfinished-case records.',
  'Measured simultaneous-buyer limits and spare AI capacity.')

# Week 9
p('09.01', 'Choosing a model for a request',
  'Decide which language model should answer each request.',
  'One main answering model behind a replaceable connection.',
  'No automatic model selector or measured reason to add one.')
p('09.02', 'Choosing between copies',
  'Choose between full copies of the same AI using their queues and earlier work.',
  'One main AI route and saved research tasks.',
  'No Saqr-controlled model copies or comparison between them.')
p('09.03', 'Preparing for busy periods',
  'Start extra AI capacity before a predicted rush, allowing for startup time.',
  'Fixed job limits and recorded AI-call times.',
  'Measured recurring demand and a reason to automate capacity changes.')
p('09.04', 'Automating updates and repairs',
  'Automate known setup and recovery steps; keep important changes under human approval.',
  'Saved operating steps and approval rules.',
  'A rehearsed setup and recovery process on the chosen host.')

# Week 10
p('10.01', 'Targets and customer promises',
  'Measure reliability, set targets and track missed targets before making promises to customers.',
  'Records waits, failures and unfinished work.',
  'Pilot targets, review dates and reports of missed targets.')
p('10.02', 'Keeping failures under control',
  'Limit waits and retries; stop using broken services and refuse work when overloaded.',
  'Wait/retry limits, fallback checks and checks on uncertain charges.',
  'Failure and overload tests on the chosen host.')
p('10.03', 'A repeatable computer setup',
  'Save reviewed setup instructions in files so the environment can be recreated.',
  'Saved local setup files.',
  'A proven setup and restore process on the chosen host.')
p('10.04', 'Another setup tool',
  'Pulumi describes computer setup using a programming language.',
  'One setup approach; it does not use Pulumi.',
  'No current reason to add a second setup tool.')
p('10.05', 'Spotting changes and restoring safely',
  'Detect unexpected setup changes and recover without losing newer work or current permissions.',
  'Version checks, recovery controls and usage records.',
  'Checks for unexpected changes and a restore rehearsal on the chosen host.')

# Week 11
p('11.01', 'What an AI request costs',
  'Reading, writing and reused text can have different charges; a full case includes more costs.',
  'Tracks usage, set-aside spending and uncertain charges.',
  'Complete case costs, including computers and services without known prices yet.')
p('11.02', 'Online AI or your own GPUs',
  'Compare paying per request with running GPUs, including unused time and maintenance.',
  'Online AI and local computer-use records.',
  'Class GPU costs, realistic demand assumptions and a fair comparison.')
p('11.03', 'Extra work from several agents',
  'Several agents and repeated attempts can multiply text, waiting and cost.',
  'Records usage for each attempt and work stage.',
  'Clear cost views for each agent and the complete case.')
p('11.04', 'The price of a speed improvement',
  'Check whether faster or cheaper settings cause worse answers or more corrections.',
  'Comparison tools and starting-point checks.',
  'A one-change comparison of answers, waiting and all costs, including worse results.')
p('11.05', 'Keeping spending visible and limited',
  'Use spending rules, estimates and alerts; another AI agent is optional.',
  'Fixed case budgets and limits on AI and search work.',
  'Buyer/team estimates, alerts and separate computer-running cost estimates.')

# Week 12
p('12.01', 'Who keeps the product running',
  'Assign responsibility for running Saqr, preventing failures and controlling costs.',
  'Five sourcing roles, a case workflow and spending rules.',
  'Named operating owners and clear routes for asking for help.')
p('12.02', 'Stopping out-of-date decisions',
  'Agents may use different case versions; changed facts must stop outdated decisions.',
  'Checks versions, dates and whether a review is still current.',
  'Scored tests with agents acting together, plus recovery on the chosen host.')
p('12.03', 'When agents disagree',
  'Use buyer requirements and priorities to settle conflicting recommendations before comparing scores.',
  'Must-have checks, checked calculations and early supplier screening.',
  'A complete live run from offers to buyer decision; factual gaps remain.')
p('12.04', 'Routine work and buyer approval',
  'Agents handle routine work within limits; the buyer approves important changes and commitments.',
  'Buyer limits, approval rules and test-only email.',
  'A successful current transfer of research to Qualification and real Outlook sending/reading.')

# Week 13
p('13.01', 'Five agents, one sourcing case',
  'One coordinator moves the case forward while specialist agents do their parts.',
  'Research, qualification and quote tools exist. Latest research case failed.',
  'The full live journey, including supplier email.')
p('13.02', 'Only the access each agent needs',
  'Give each agent only the information and actions allowed for its case and job.',
  'Access checks; private data stays local. Safe error-feedback changes passed software checks.',
  'Wider malicious-document tests and checks at real external connections.')
p('13.03', 'Keeping the evidence and its dates',
  'Keep original sources and history, then revisit advice when the facts change.',
  'Evidence history and report checks. The latest real AI test failed.',
  'A successful real run through later fixes and independent checks of answer quality.')
p('13.04', 'The buyer can step in',
  'The buyer sets spending and action limits, approves important decisions and takes over exceptions.',
  'Spending, buyer-authority and private-information controls.',
  'Live buyer takeover and checks that final messages match approval.')
p('13.05', 'Checking whether Saqr helps buyers',
  'Judge the finished sourcing result and buyer effort, not just passing software tests.',
  'Tests and comparison tools. An earlier AI correction passed; the latest research test failed.',
  'Independent quality checks, buyer benefit and proof on the chosen host.')

# Week 14
p('14.01', 'Showing normal and difficult cases',
  'Demonstrate ordinary work, busy periods and failures, including the system’s limits.',
  'Saved trials and software fixes; the latest research result is blocked.',
  'A full five-agent busy/failure test and confirmed Week 14 details.')
p('14.02', 'Explaining your product choices',
  'Explain why each addition belongs in Saqr, with its benefits, costs and supporting evidence.',
  'Code, saved versions, usage records, test reports and your choices.',
  'Complete independent quality, cost and recovery evidence.')
