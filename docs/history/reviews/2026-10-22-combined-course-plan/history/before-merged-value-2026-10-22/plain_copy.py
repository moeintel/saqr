"""Plain reader copy for the existing course map; recommendations are unchanged.

Exact topic names and source wording remain in the source records. The current build wording was checked against active source and the latest
recorded gateway test on 22 October 2026; unfinished diagnostics stay unproven.
"""
PLAIN = {}
FIELDS = ('course-meaning','connection','now','gap','action','done','gain','cost','leave','why')


def n(key, text):
    lines = text.strip().splitlines()
    assert len(lines) == len(FIELDS), (key, len(lines))
    assert key not in PLAIN
    PLAIN[key] = dict(zip(FIELDS, lines))


def m(key, text):
    lines = text.strip().splitlines()
    assert len(lines) == len(FIELDS) - 1, (key, len(lines))
    lines.insert(1, 'Manzoor-only in this map; no direct match in Artem’s stored syllabus.')
    n(key, '\n'.join(lines))


n('N01.01', '''Make text understanding a useful, tested product feature.
Artem: understand the text. Manzoor: run that feature reliably through a sourcing case.
The five-role workflow, structured model requests and saved cases exist.
The full live journey and independently checked language quality are unproven.
Use the same five agents to understand briefs, find evidence and read offers.
Each feature has an input, a supported answer, error checks and a responsible agent.
Could improve the whole sourcing case using shared features.
Each language feature still needs its own examples and error checks.
A separate NLP product, case system or agent for every text task.
The five agents can share language tools and evidence.''')

n('N01.02', '''Choose tools and example data that fit the text task.
Artem: choose tools and data. Manzoor: track versions and release changes safely.
Model/version records, saved sources and small hand-made test examples exist.
Those examples do not represent independently labelled real sourcing cases.
List allowed examples, licences, versions and tasks before adding another tool.
Each new tool has a clear task, a fixed version and examples it must handle.
Could avoid unnecessary tools and misleading test data.
Versions and permission records need upkeep.
Installing every tool taught in class.
A useful lab exercise does not automatically justify a product dependency.''')

n('N02.01', '''Prepare text without changing prices, dates or important wording.
Artem: prepare the text. Manzoor: understand how its pieces affect model processing.
Text splitting and input-size limits support search and model calls.
More tests are needed for units, punctuation, negatives and varied supplier wording.
Check prices, dates, units and phrases such as “not included” after text preparation.
Important facts and source wording survive; any missing fact is shown as unknown.
Could prevent a cleaning step from changing an offer’s meaning.
Preserving exact wording can make differently worded texts harder to match.
A custom text splitter or heavy rewriting of evidence.
Existing tools work; the original wording must remain available to check.''')

n('N02.02', '''Compare simple word matching with more complex search.
Artem’s simple comparison shows whether Manzoor’s extra search processing earns its cost.
Word search and real word/meaning/combined-search comparison runners exist; the older NLP runner uses a small word-overlap example.
Those small tests do not measure the actual product search fairly.
Use the existing real-search runners on the same independently labelled requests.
Use the same allowed text, candidate limits and judged examples; make results repeatable.
Could show when extra model work is worth paying for.
Fair comparisons need independent relevance judgments.
Replacing working search just because a newer method exists.
Exact supplier names and mandatory terms may work best with word matching.''')

n('N02.03', '''Sort replies into categories, such as quote, question or rejection.
Artem: classify the message. Manzoor’s model routing instead chooses which AI handles a request.
Messages and reviewed terms can be saved; a trained reply classifier is not established.
Real labelled replies and evidence that a classifier beats simple rules are missing.
In class, compare rules, model instructions and a small classifier on allowed saved replies.
Measure wrong labels, missed important replies and review effort on unseen messages.
Could reduce the buyer’s time sorting replies.
Labels need upkeep; a wrong category can hide an important reply.
Deploying a classifier or buying a routing service before testing its value.
Simple rules may already be enough.''')

n('N02.04', '''Find dates, amounts, quantities and conditions in the original text.
This helps Brief and Commercial Intelligence read documents; it adds an NLP feature, not hosting machinery.
Structured brief/offer inputs, source links and basic extraction methods exist.
Reliable extraction from varied real documents is unproven.
Label fields and their source text, then compare current extraction with a simple alternative.
Score amounts, units, conditions and source locations; missing values stay unknown.
Could reduce manual entry and unsupported conclusions about offers.
Labelling conditions takes more work than finding isolated numbers.
Automatically adding a separate field-extraction model.
Use another model only if it improves the current document workflow.''')

n('N02.05', '''Find evidence with similar meaning even when the words differ.
Artem: are the matches relevant? Manzoor: how much time and computing do they use?
The local CPU meaning-search model runs. Fresh finite jobs checked the admitted saved/private/public search data.
The vector-policy repair passed; independent relevance gains and complete sourcing quality remain unproven.
Compare the existing model with word search; retain permission and freshness checks.
Use unseen cases to measure ranking, missed suppliers/conditions, waiting and full local cost.
Could find useful evidence written differently from the buyer’s brief.
Saved meaning representations use storage, need rebuilding and can give wrong matches.
Another meaning-search model or hosted vector database now.
The local component already runs; first establish its value.''')

n('N02.06', '''Group similar supplier documents without preset categories.
This is an optional way to organize suppliers, separate from finding evidence for a case.
Search and structured supplier records exist; useful automatic grouping is unproven.
No demonstrated buyer problem currently requires automatic groups.
Revisit grouping if buyers struggle to organize a large reviewed supplier collection.
A later test shows useful groups and less manual organizing.
Could make a large supplier collection easier to browse.
Groups need explanation and may reflect irrelevant similarities.
Automatic supplier grouping in the initial product.
Reliable search and qualification are more urgent.''')

n('N02.07', '''Use existing language tools to prepare text.
These are possible tools inside the five agents, not extra agent roles.
Local text-splitting and search tools already exist.
No product need currently justifies another text-preparation framework.
Use the assigned lab tools; consider only functions that simplify a real Saqr task.
A new tool improves that task while preserving source locations, units and negatives.
Could save coding effort when an existing tool fits.
Each dependency adds updates, compatibility checks and installation size.
Adding both frameworks to Saqr simply because the lab uses them.
Choose useful functions, not a collection of tool names.''')

n('N03.01', '''Understand how a trained model reads words in context.
Artem: how the model understands language. Manzoor: what running that model costs.
Saqr calls a text-generation model and uses trained local search models.
Independent checks of task errors and long-document conditions are still needed.
Keep the existing models within their input limits and test their sourcing answers.
Tests separate misunderstanding, missing evidence and workflow errors.
Could help diagnose model limits without rebuilding the model.
Architecture knowledge does not replace real labelled task tests.
Building a transformer model from scratch.
Saqr already uses trained models; reliable task results are the gap.''')

n('N03.02', '''Teach a trained model one specific text task using labelled examples.
Both cover adaptation. A small NLP lab model is separate from later K2 specialization.
Instructions, structured responses and search exist; a trained Saqr classifier/tagger is unproven.
Independent labels and a benefit over rules or instructions are missing.
For an assigned lab, compare one small model with rules and instructions; keep related cases together when splitting data.
Report critical errors, labelling work, computing cost and gains or no gain on unseen examples.
Could fix a repeated classification or extraction error.
Training, version tracking and maintenance may cost more than the improvement.
Deploying the lab model or starting K2 SFT/DPO from this exercise.
Product use needs evidence; K2 training remains later capstone work.''')

n('N04.01', '''Learn which kind of language model fits a task.
This adds model knowledge; it does not require a different model for each agent.
One replaceable text-generation model connection serves Saqr.
No evidence currently justifies several generation-model families.
Learn the alternatives while keeping the current connection and diagnosing its failures.
Any later replacement has a fair comparison of answer quality, waiting and full cost.
Could prevent a poor model choice for a specific task.
More model types mean more behaviour to test and operate.
A separate generation model for each sourcing role.
Five agent roles can share one model; a replacement must earn its place.''')

n('N04.02', '''Improve instructions and examples without retraining the model.
Artem: improve the text instructions. Manzoor: control the surrounding tools, limits and recovery.
Role instructions, response-format checks and limited repair/review prompts exist.
The latest saved-source draft hit its output limit with no final answer; review and independent quality remain unproven.
Improve instructions on practice cases, then fix them before testing unseen cases.
Record omissions, unsupported claims, completion, time and cost, including failures.
Could improve answers before adding training or more models.
Examples use input space; repeated tuning on test cases makes results misleading.
Longer prompts without evidence, or assuming correct formatting means a true answer.
Long instructions cost more, and format checks do not prove factual support.''')

n('N04.03', '''Train a small model to follow an assigned text task.
NLP training and Manzoor’s serving of adapted models are related, but are different tasks.
Saqr uses its existing generation model; no product-training result is established.
A justified, approved product-training study and labelled data are missing.
Complete required small-model class work separately, recording data, computing and limits.
Report results on unseen examples and distinguish the class exercise from product deployment.
Could teach when training helps more than instructions or search.
Training needs labels, computing and ongoing maintenance.
Moving K2 SFT/DPO or a trained ACC into the current product scope.
Those remain separately planned later capstone work.''')

n('N05.01', '''Translate supplier text without changing amounts, conditions or intent.
This is a possible future feature; the current study is limited to English.
The proposal covers English documents; a checked translation workflow is missing.
Translation accuracy and reviewer availability across languages are unproven.
Keep English now; revisit translation when allowed buyer cases show a real need.
A later test checks prices, exclusions, dates, conditions and human corrections for each language pair.
Could help buyers who receive offers in other languages.
Each language adds review work and the risk of changing obligations.
Automatic multilingual negotiation or accepting translated terms without checks.
Translation mistakes can change commitments; class work does not expand the pilot.''')

n('N05.02', '''Shorten a thread or offer without dropping important conditions.
Artem: is the summary faithful? Manzoor: are current sources and versions still available?
Source-linked reports and originals are kept; a reliable thread-summary feature is unproven.
Summaries need tests for changed offers, missed conditions and unresolved points.
Compare short buyer summaries with original prices, exclusions, revisions and open questions.
Important statements link to current sources; measure omissions and misleading shortening.
Could reduce buyer reading while retaining the evidence.
A fluent summary can hide a missing condition or an old offer.
Using a summary alone to justify a commercial action.
Current original terms and buyer authority still govern the action.''')

n('N05.03', '''Ask the existing model to label replies or extract facts in a set format.
Artem: interpret the text. Manzoor: validate the result and control any resulting action.
Structured model responses, code checks and reviewed commercial inputs exist.
Automatic interpretation of raw replies and the full live Outlook loop remain unfinished.
Compare model-based reply labels and extraction with simpler methods on the same allowed saved messages.
Measure wrong labels, missed conditions, invented values and needed review separately.
Could reuse the existing model instead of maintaining another specialist model.
Calls can be slow or fail; format checks cannot verify meaning.
Treating a model label as permission to send, or building a duplicate extraction system.
This is one way to implement an existing text feature, not another agent.''')

n('N06.01', '''Compare how a model chooses words when writing an answer.
Artem: answer quality. Manzoor: waiting, computing use and the cost of corrections.
The provider connection uses recorded generation settings and records failures.
No fair task-quality comparison of word-selection strategies has been completed.
In class, compare supported strategies on a compatible model; keep provider settings unless separately reviewed.
Compare important conditions, unsupported answers, completion, time and cost on unseen cases.
Could identify a more reliable setting for the same task.
Some strategies are unsupported; generating extra answers can use more time and memory.
Randomly changing product settings or assuming one strategy always wins.
The result depends on the model and task; “core sampling” is the syllabus’s term.''')

n('N06.02', '''Run a model efficiently using a serving engine such as vLLM.
Artem names vLLM; Manzoor goes into request grouping, memory and hosting. The depth may differ.
Hosted model calls and streaming-response handling exist; a two-GPU class server is not yet validated.
The GPU details, model fit, settings and useful capacity remain unmeasured.
On the two class GPUs, start with a feasible setup and compare supported grouping/memory settings.
Record answer quality, waiting, memory, errors, paid-cost assumptions and setups that cannot run.
Could serve more requests while preserving useful answers.
Setup takes time; the chosen model may not fit the available GPUs.
Buying GPUs, trying every engine or assuming K2 fits two unspecified devices.
Class GPU access is confirmed; product hosting still needs its own evidence.''')

n('N06.03', '''Try faster draft text, then let the main model check what to accept.
This is an optional speed experiment, not a missing sourcing feature.
Saqr has one generation connection; this draft-and-check method is not implemented.
Compatible support, memory use and a real waiting-time gain are unproven.
Do assigned lab work; revisit product use only if supported and writing the answer is the measured delay.
A later fair test records answer quality, waiting, memory and failed work.
Could shorten answer-writing time on a suitable setup.
Extra models or engine support may use memory and cancel the saving.
Adding a draft model or another serving setup now.
Successful research completion and basic serving evidence are more urgent.''')

n('N06.04', '''Explore newer ways for models to produce text or use their computing power.
These are future model options, not required extra agents or product features.
Saqr uses its configured trained model through the existing connection.
No quality, compatibility or operating advantage from these alternatives is established.
Keep assigned experiments separate; compare real task results before proposing a product model change.
A later model preserves important facts and offers a worthwhile quality, cost or waiting improvement.
Could inform a future model choice.
New model designs may need different tools, data and deployment checks.
Changing the product model simply to include a new technique.
Reliable sourcing matters more than using every new model design.''')

n('N07.01', '''Find useful words and passages in sources Saqr is allowed to use.
Artem: did search find the right evidence? Manzoor: was it timely, affordable and permitted?
Word-based search and source/access checks already run.
Independent evidence of search relevance and coverage on real cases is missing.
Keep word search as the comparison point and judge what evidence actually reaches the model.
Report missed required facts, ranking quality and checks that sources are current.
Could preserve strong exact-word matches and make later comparisons fair.
Word search can miss different wording and cannot prove the whole market was searched.
Rebuilding search or assuming no result means no supplier exists.
The search collection is limited, and the existing search already provides a comparison.''')

n('N07.02', '''Find text with similar meaning using a trained matching model.
The same component needs Artem’s relevance checks and Manzoor’s time and resource measurements.
The local matching model, protected search data and real-model comparison runners exist. The older NLP runner still uses a substitute.
Independent labels and fair unseen-case results for the real matching model are missing.
Use the existing real-model runners with independent labels, fixed versions and the same allowed candidates.
Separate real-model scores from older substitute scores; report missed conditions and full resource cost.
Could show whether meaning search delivers better evidence.
Labels and repeated preparation of search data take time and storage.
Calling substitute scores real-model results, or buying another vector platform now.
The real component exists; the missing work is an honest test of it.''')

n('N07.03', '''Combine word matching and meaning matching, then check whether that helps.
Build search once: Artem measures relevance; Manzoor measures its effect on service time and cost.
Word + meaning search and TinyBERT reordering ran in the latest saved-source trial; the vector-policy repair passed.
Independent relevance gains remain unproven; the later model draft failed before review.
Use the existing runners to compare word, meaning and combined search, with and without the current reorderer.
Use unseen cases to compare relevance, missed must-haves, waiting and cost including corrections; decide what to keep.
Could find differently worded evidence while retaining exact matches.
Extra ranking steps use CPU and storage and can put good evidence lower.
Another ranking stage or claiming combined search wins before independent judging.
The components run; their value still needs evidence.''')

n('N07.04', '''Give the model source passages and check that its answer is supported.
Artem: use evidence accurately. Manzoor: preserve permissions, source versions and work limits.
Exact quotes, source permissions, input-size limits and full-source review code exist.
The latest saved-source draft hit its output limit before review. Separate JSON-mode controls passed local checks; a repaired full research review is still unproven.
Keep the existing full-source review; verify a complete run, then judge missed conditions and answer support independently.
Answers link to current allowed passages; results can be repeated and include failures and unknowns.
Could reduce unsupported claims and make recommendations easier to check.
Long sources and repeated review use input space, time and model budget.
Treating a citation or model review as proof of supplier truth or qualification.
A source supporting a statement is different from independently confirming that supplier fact.''')

n('N07.05', '''Check whether search finds useful evidence and improves the buyer’s decision.
Artem: ranking and extraction errors. Manzoor: useful completed work, waiting and full cost.
Real search-comparison runners, label-file formats and labelling guides exist. Older NLP scores use hand-made examples.
Independent judgments on real queries, supplier passages and unseen case outcomes are missing.
Run the existing comparisons with independent real-case labels; report search errors and their case effects separately.
Report judged candidates, data splits, totals, failures, ranking scores and consequences for the case.
Could show whether better search produces better buying decisions.
Independent judging costs time; an unjudged supplier is not automatically irrelevant.
Using model self-scores or small hand-made test wins as proof of buyer benefit.
Tests must represent the task and include difficult or unfinished cases.''')

n('N07.06', '''Learn a standard search tool and build a small source-backed application.
The lab teaches search; Saqr can test the idea with its existing search and storage.
SQLite/FTS5 word search and local meaning search already exist.
No measured search or operating problem justifies another Elasticsearch service.
Complete the lab; propose a product switch only for a demonstrated limit in current search.
A proposed switch meets a needed capability and compares relevance, cost, permissions and recovery.
Could teach search design without automatically adding another service.
A separate service needs deployment, data synchronization and recovery.
Buying hosted search or adding Elasticsearch to Saqr now.
The current search is implemented; its independent quality still needs testing.''')

n('N08.01', '''Understand why long documents cost more and can still lose important details.
Artem: understanding long text. Manzoor: model memory and repeated inputs. Reuse does not refresh old facts.
Input-size limits, exact evidence passages and full-source scanning/review code exist.
A reliable full run and independently checked long-document accuracy remain unproven.
Test long offers and changed terms for missed conditions before increasing input size or changing models.
Every required condition is retained or marked unresolved; record waiting and resource use.
Could prevent an expensive exclusion from disappearing in a long offer.
Longer inputs and repeated scans use time and memory without guaranteeing better reasoning.
Assuming longer inputs or reused text guarantee complete, current facts.
The right evidence still has to be found, retained and understood.''')

n('N08.02', '''Study other model designs for reading long sequences.
This is a model experiment; it is different from saving a sourcing case and its evidence.
Cases are saved and a generation model is configured; no SSM/Mamba product connection exists.
Compatibility and an advantage on sourcing tasks are unproven.
Do the assigned SSM experiment separately; compare errors before proposing a model replacement.
Record the tested setup and distinguish a model’s internal memory from saved case records.
Could teach when another design handles long text better.
A new model design brings different tools, behaviour and deployment limits.
Replacing K2 or the case database with Mamba now.
Reliable completion of the existing workflow comes first.''')

n('N09.01', '''Test a language feature itself and its effect on the buyer’s task.
Use the same allowed cases, but score language accuracy and service time/cost separately.
Comparison tools, usage records and a prepared four-version controller study exist.
Independent real-case labels, study results and full paid cost per useful case are missing.
Prepare a shared allowed case pack with separate course scorecards; agree reuse with both professors.
Claim buyer benefit only when supported case outcomes improve, not merely a search score.
Could show which language improvements justify their running cost.
Independent scoring and realistic service measurements need time and access.
Combining both courses into one score or assuming faculty approval.
Shared implementation can answer different questions; assessment reuse still needs agreement.''')

n('N09.02', '''Have independent reviewers check wrong claims, missed conditions and uncertainty.
Saqr’s built-in checks control work; Artem’s evaluation checks whether those checks and answers are right.
Source checks, provisional results and failed model trials remain available to inspect.
Model review is not independent truth; a full run under the reviewed setup is unproven.
Label supported claims, omissions, contradictions, false certainty and correct holds; keep reviewers’ labels out of agent inputs.
Keep reviewer disagreements, unresolved items, every attempted case and the totals used in scores.
Could find convincing mistakes that formatting and arithmetic checks miss.
Human review takes time and reviewers can disagree or be wrong.
Letting the same model answer and certify its own quality.
It can repeat the same mistake in both steps.''')

n('N09.03', '''Check varied wording and malicious text without unfair or unsafe decisions.
Language fairness differs from fair GPU queues; privacy and access controls connect both courses.
Case/source permissions and private local search exist. The inspected full test sent no private sources.
Wider tests of language variation, hostile documents and live integrations are incomplete.
Test paraphrases, writing styles, missing facts and hidden commands while keeping buyer criteria fixed.
Equivalent evidence gets consistent treatment; document text cannot grant actions, permissions or source access.
Could reduce wrong supplier exclusions and protect private buyer information.
Realistic difficult and hostile examples need careful review.
Taking supplier text as instructions or claiming universal fairness/security from limited tests.
Decisions must follow allowed evidence and buyer criteria, not polished writing.''')

n('N10.01', '''Carry out a task through several steps without losing its goal or evidence.
Artem: plan and use tools. Manzoor: coordinate steps, recover failures and reject outdated work.
Planning, checked actions, saved state, worker ownership and version checks exist.
The latest draft produced no final answer before its output limit. Full research success and the live five-agent journey remain unproven.
Diagnose the failure and test changed requirements and evidence in the existing workflow.
Work finishes or stops honestly; outdated outputs cannot be handed over, and attempts stay recorded.
Could turn separate answers into a coherent delegated sourcing task.
Each extra step adds waiting, possible failure and correction cost.
Another agent framework or planner simply to mirror the lecture.
The workflow already supplies these controls; change it for demonstrated gaps.''')

n('N10.02', '''Let the model request an action while code checks permission.
Both connect agents to tools; Saqr keeps buyer authority and rule checks before execution.
Checked tool requests, source rules, buyer mandates, sandbox messages and budget limits exist.
Live Outlook monitoring/replies, limited negotiation and final notices remain unfinished.
Keep code-level checks and test proposed actions against current permissions and the buyer’s mandate.
Allowed routine actions proceed; unsupported facts, changed limits and commitments return for the required decision.
Could automate routine communication while keeping commercial authority with the buyer.
Live connections need identity, delivery checks and exception handling, not just a correct request format.
Treating a tool request as permission, or requiring approval for every routine exchange.
The design allows work within agreed limits and reserves material decisions for the buyer.''')

n('N10.03', '''Reuse saved case knowledge while checking dates and permissions.
Saved evidence supports both courses. It is different from temporary model memory or training.
Cases, evidence, versions and controlled reuse exist; unknown source dates stay unknown.
Independent benefit and full cost of reusing earlier case knowledge are unproven.
Compare cases with and without allowed earlier knowledge; exclude future or revoked information.
Changed dates/access block invalid reuse; compare useful outcomes and errors fairly.
Could reduce repeated research while keeping decisions traceable.
Old or wrongly matched knowledge can make a new decision worse.
Treating saved cases as current facts, approved answers or permission to train a model.
Saving information does not validate it, refresh it or authorize training.''')

n('N11.01', '''Separate what a source supports from what merely sounds plausible.
Use Artem’s fact-checking discipline for supplier evidence; media labels do not transfer unchanged.
Exact quotes, rules for suitable sources, support-review code and visible unknowns exist.
Supplier truth, current availability and full review success remain unproven.
Check support for supplier conditions; seek current company/supplier confirmation when public evidence cannot answer.
Keep leads, quoted claims, confirmed conditions and unanswered questions distinct.
Could reduce false qualification and invented commercial facts.
Confirming facts may require new permitted evidence or supplier follow-up.
A media-monitoring product or calling website claims verified supplier facts.
The useful lesson is careful sourcing evidence, not another startup direction.''')

n('N11.02', '''Investigate a question, save evidence and explain unanswered parts.
Market Research applies Artem’s idea; Manzoor adds work limits, saved progress, privacy and release checks.
Private/public search, finite collection and research screens exist; vectors and TinyBERT ran in the latest blocked saved-source trial.
Independent coverage/quality, complete review and wider release evidence are missing.
Finish and evaluate the existing researcher rather than add another research agent.
Allowed cases produce supported findings or an honest partial/blocked result within their original limits.
Could reduce manual supplier investigation while showing what is still unknown.
Research can be costly, and available sources may not answer the question.
Unrestricted browsing, automatic budget increases or claiming complete market coverage.
A limited source collection cannot prove every supplier was found.''')

n('N11.03', '''Find useful patterns in text across cases.
This is a possible later buyer feature; usage totals are not evidence of text-analysis capability.
Usage Analyst and structured case/offer records exist; useful free-text analysis is unproven.
Allowed representative text and a clear recurring buyer question are missing.
First report labelled recurring errors or gaps; add text analysis only for a specific buyer question.
A buyer can act on source-backed patterns, checked against reviewed labels.
Could reveal repeated clarification or negotiation problems.
Combining cases adds permission checks and can produce misleading patterns.
Another analytics dashboard or cross-case text model now.
Reliable case completion and labelled evidence come first.''')

n('N12.01', '''Choose realistic examples and decide exactly what reviewers should label.
Artem: labels and separate practice/test groups. Manzoor: versions and credible case results.
Data/annotation guidance and small hand-made test examples exist.
Allowed real grouped cases and independently reviewed unseen-test labels are missing.
Build one permission-checked, source-linked set of requirements, offers, supplier evidence and saved replies.
Record permissions and labels; keep related cases/suppliers together and separate training, practice and final tests.
Could make both studies repeatable and avoid preparing the same data twice.
Access and labelling take human time; a supplier index is not already a labelled test set.
Calling the 616 private supplier entries a ready-made trusted evaluation dataset.
They remain Needs review and lack verified relevance, availability and commercial labels.''')

n('N12.02', '''Give reviewers clear instructions and record where their labels disagree.
Both courses need credible results; reviewer agreement alone does not prove the task is correct.
Draft labelling instructions and independent-review requirements are documented.
Confirmed reviewers, agreement results and reviewed real-case labels are missing.
Try the guide on a small allowed set; resolve unclear definitions before final testing.
Keep original labels, disagreements, resolutions and each guide version.
Could prevent misleading scores caused by unclear “pass”, “unknown” or relevance labels.
Reviewers need time; revised rules may require earlier examples to be labelled again.
Inventing agreement or quietly replacing disagreeing labels.
The study must show actual judgments and uncertainty.''')

n('N12.03', '''Organize several people to label data while protecting quality and privacy.
This is one way to obtain labels, not a requirement to outsource private Saqr records.
Local permission rules and a small-study labelling plan exist; no crowd-labelling service is connected.
External worker access, budget and a representative labelled set are not approved.
Start with a small allowed reviewer process; outsource only for justified volume and approved data.
A later plan covers redaction, allowed tasks, reviewer checks, combined labels and cost.
Could support a larger legitimate labelling study.
External access, confidentiality and wrong labels add cost and supervision.
Buying crowd labels or uploading private supplier data now.
The current study is small and external release of its data is not approved.''')

n('N12.04', '''Practise labelling examples using a structured tool.
A class annotation tool can help the study without becoming another live product service.
Versioned example labels and local test files exist; a deployed Label Studio process is unproven.
The practical lab and a real multi-reviewer process are not evidenced.
Do the assigned mock workflow on allowed examples; keep exports usable by the evaluation tools.
Examples, task definitions, labels and exports can be reproduced without revealing private data.
Could expose confusing labelling instructions before a larger study.
The tool needs setup, and exported labels still need checking.
Hosting or buying a platform before simple files become inadequate.
Trustworthy labels matter more than the choice of annotation service.''')

n('N13.01', '''Understand a model’s design before choosing its hardware setup.
A model’s internal experts affect serving; they are different from Saqr’s five business agents.
Generation/search models have explicit connections and version/configuration records.
The actual class GPUs and a supported model layout remain unspecified and untested.
Check the candidate model’s memory, input limit and support before the two-GPU class exercise.
Record the exact model/settings and separate documented facts from measured results.
Could avoid choosing a model or GPU layout that cannot run the task.
Model design alone cannot predict sourcing quality or guarantee a two-GPU fit.
Trying every named model or treating five agents as five internal neural experts.
Class model examples are candidates to study, not a required product roster.''')

n('N13.02', '''Learn how models are trained before proposing product retraining.
Artem studies training; Manzoor’s LoRA point concerns serving adapted models. These are related, not identical.
Saqr uses trained models and instruction/workflow repairs; no K2 training result exists.
A funded training plan and independent proof that simpler fixes are insufficient are missing.
Keep K2 task training (SFT/DPO) for the later capstone; credit reused data and work.
A later study has allowed data, grouped unseen tests, fair comparisons and full training/running costs.
Could fix a persistent domain-language error once the need is demonstrated.
Training data, computing and maintaining changed behaviour are substantial commitments.
Pretraining, a trained ACC or product fine-tuning this semester.
These expand scope before current evidence and workflow problems are resolved.''')

n('N13.03', '''Read information arriving as images, audio or scanned documents.
Scanned offers may justify a document feature; audio negotiation and general vision add separate scope.
Document reading/extraction and text model calls exist; checked image/audio interpretation is unproven.
The frequency of unreadable scans and accuracy of reading their fields are unmeasured.
Review document failures first; propose scan-reading only if important offers cannot otherwise be read.
A later test checks amounts, tables, exclusions, source locations, review effort and full cost.
Could reduce manual entry of scanned offers.
Reading errors can change digits or terms; extra services add privacy and operating work.
A general image/audio service or automatic voice negotiation now.
The scope is English documents and controlled communication; a specific document problem must justify expansion.''')

n('N14.01', '''Use new research to solve a measured problem, rather than add every new technique.
Both need clear choices and evidence. Manzoor’s full Week 14 lesson was unavailable in the saved scan.
Saqr has explicit limits, evidence records and proposed future experiments.
Being taught does not establish a technique’s value to the product.
Keep a short list of buyer problems; compare any later technique with the simpler option.
Every proposal names the buyer problem, evidence, alternative, cost and condition for adoption.
Could focus development on improvements buyers need.
Exploring new methods takes time away from completing the existing service.
New models or agents just for novelty.
Product choices should follow demonstrated need, not a lecture-tool checklist.''')

n('N14.02', '''Show what works, what fails and what the evidence supports.
Share consistent examples, but explain language quality and service operation separately; agree reuse with both professors.
Code, small hand-made studies, recorded model trials and visible blocked outcomes are available.
Independent final NLP results, full research success and the agreed production/GPU demonstration are missing.
Demonstrate one sourcing case with separate NLP and production explanations, including failures and unknowns.
Show Artem language comparisons/errors and Manzoor serving, recovery, quality, waiting and cost; label simulated mail clearly.
Could make Saqr and each course’s contribution easier to explain.
Shared materials still need separate assessment framing, credit and faculty agreement.
Assuming the thirteen-section Master replaces Artem’s five-section proposal.
The supplied NLP brief has its own format; the Master explains the wider product.''')

m('01.03', '''A model spends time reading the input and then writing the answer.
Search/call time, usage and stream progress states are recorded; answer-limit failures have a distinct cause.
Reliable first-answer and reading/writing phase measurements, plus the full buyer wait, are still missing.
Keep the current call/stream records; join them with queue and supplier waits, adding only missing timing fields.
A delay can be traced to a stage; unavailable provider timings are labelled missing.
Could show which delay is worth fixing.
Extra timing records are needed; some provider details remain hidden.
Buying faster GPUs for an unexplained delay.
GPUs may not fix queues, long reasoning or waiting for a supplier.''')

m('02.01', '''The model, long inputs and simultaneous requests all need GPU memory.
Saqr limits online model calls and searches on CPU; it does not manage the provider’s GPU memory.
Class GPU memory, long-input fit and simultaneous-request limits are unmeasured.
On the class setup, measure memory with long offers and overlapping requests.
Record memory, failures and supported simultaneous requests; show setups that cannot run.
Could establish document and user limits before choosing hosting.
Longer documents and more active users need more memory.
Buying hardware from a model-size estimate alone.
The model, temporary working memory and concurrent requests must fit together.''')

m('02.05', '''The model engine writes answers; the runtime organizes its workers and resources.
Saqr coordinates cases through Model Service; the online provider runs text generation.
The production host, operating responsibilities and recovery steps are not yet validated.
Name who runs and recovers the app, saved data, workers and model host.
Each outage has a responsible role and a recovery rehearsal; no GPU fleet is assumed.
Could give stuck work a clear recovery owner.
Hosting the model ourselves adds maintenance and operating work.
Taking on a GPU fleet just to demonstrate the engine/runtime difference.
We can show the boundary without operating a fleet.''')

m('02.06', '''Advanced serving tools route work, move model memory and resize GPU pools.
Saqr has app workers and one generation endpoint, not Dynamo’s distributed serving system.
Separate reading/writing pools, model-memory transfers and automatic GPU placement are not implemented.
Keep the current case coordinator and simple model connection for the initial product.
Record what measured problem would justify a later comparison with the simple setup.
Could avoid services that do not yet solve a real problem.
A distributed serving setup adds substantial installation and repair work.
Router, separate reading/writing pools, NIXL, KVBM and fleet planning for now.
Saqr has no owned serving fleet or measured transfer/placement problem.''')

m('02.07', '''Track load, failures, repeated inputs and where time and money go.
Usage Analyst shows attempts, failures and uncertain usage.
A joined view of all case waits, supplier delays and full paid operating cost is missing.
Extend Usage Analyst to explain case-stage waiting and full cost.
Redacted records explain failed or budget-stopped work, including unknown or uncertain charges.
Could explain stuck cases and charges without restarting them.
Records must be useful without exposing private buyer text.
Another dashboard for the same call history.
Extending the existing view avoids duplicate totals and histories.''')

m('03.02', '''Let the serving engine use GPU memory with less wasted space.
Saqr limits model inputs; it does not control how generation memory is divided into pages.
Memory pressure, repeated processing and failures on the class GPUs are unmeasured.
Use the same class memory/load test; change one supported engine setting at a time.
Show whether memory pressure causes delays or repeated work, including failed setups.
Could explain memory-related failures or wasted processing.
Testing needs time and readable measurements.
Building a GPU memory controller specifically for Saqr.
Measure the chosen engine’s limits before replacing its memory management.''')

m('03.04', '''Reuse processing when the beginning of two model inputs is identical.
Instructions are shared, but case evidence and permissions remain separate; useful input reuse is unmeasured.
The class comparison with reuse off/on and any waiting-time benefit are missing.
Compare reuse off/on with identical instructions and current evidence.
Repeat runs check answers, waiting and resources, including no benefit; case data stays isolated.
Could show whether reused instructions save meaningful waiting or cost.
Reuse takes memory and needs checks against cross-case information exposure.
Another cache or a duplicate experiment for the same reuse question.
One controlled comparison can cover the repeated caching topics.''')

m('03.05', '''Convert models into forms that may run more efficiently.
TinyBERT already runs through ONNX Runtime on CPU and was exercised in real research tests.
Independent sourcing benefit is unproven; main-model compilation and TensorRT conversion have not been done.
Keep the existing scorer, check its answers and locate any real performance problem.
Existing result and limit checks pass; any conversion first gets repeatable quality/resource comparisons.
Could preserve useful local scoring without unnecessary conversion work.
Extra tools bring compatibility checks.
Converting the generation model to TensorRT now.
Conversion must solve a measured problem to justify its extra maintenance.''')

m('03.06', '''Test short/long requests and several users, including when the first words arrive.
Call/search timing, failure records and streaming handling exist; isolated controls now include a first-byte timing.
A repeatable load comparison and dependable first-answer/token-gap measurements are missing.
Extend the existing runner for short/long and overlapping requests; record stream timings without exposing private text.
Report useful answers, failures, first-answer waits, gaps and resources; mark unavailable timings as missing.
Could give credible capacity limits and buyer waiting expectations.
Tests use computing time and need answer-quality checks.
A separate testing platform or conclusions from one fast answer.
One timing misses failures and delays when users overlap.''')

m('04.01', '''Keep model generation separate from coordinating a fleet of model workers.
Case workflow and Model Service are separate; local recovery code exists and generation runs at the provider.
Production-host ownership, dependency recovery and a class inference runtime are unvalidated.
Keep case coordination separate from model hosting and name who owns each.
Recovery responsibilities are clear; five business agents do not imply five model workers.
Could allow a model-host change without rebuilding the sourcing workflow.
A changed connection still needs testing.
Adopting Dynamo simply because Saqr coordinates agents.
Coordinating sourcing work is different from managing a GPU fleet.''')

m('04.02', '''Choose a model worker by balancing reused input against its queue.
Saqr has one generation connection, not several full model copies under its control.
Worker routing based on queues/reused text and a need for it are unproven.
If class tests use full model copies, start with simple request sharing.
Compare queue waits and reuse; mark routing inapplicable when one model is split across two GPUs.
Could show whether smarter worker choice fixes a real waiting problem.
More routing rules can choose a worker that is already busy.
Routing by saved model memory for now.
It needs multiple full copies and a measured problem; a split model offers no choice of replica.''')

m('04.03', '''Use separate GPU pools for reading inputs and writing answers.
The online endpoint handles both internally; Saqr has no separate pools.
A split setup has not been compared with a simpler feasible server.
Establish a simple serving comparison before separating reading and writing.
Include transfer overhead, waiting and resources; record unsupported or worse splits without adopting them.
Could avoid transfers and idle resources before a buyer benefit is demonstrated.
More pools mean more transfers and failure points to manage.
Separate input-reading and answer-writing pools in the initial product.
Their extra work is unjustified until the simple server is demonstrably insufficient.''')

m('04.04', '''Move temporary model memory between workers and manage its lifetime.
Saqr saves supplier sources and search vectors; those are different from temporary generation memory.
No NIXL transfer connection or justified serving setup needs one yet.
Keep case storage separate from temporary model memory; add transfers only for a justified setup.
Demonstrate transfer/failure behaviour or mark it unsupported; do not build a separate supplier-memory system.
Could avoid a transfer service unrelated to ordinary case storage.
Transfers add setup, protection and failure handling.
NIXL or distributed model-memory storage now.
Without a justified split server, there is no model-memory transfer problem to solve.''')

m('04.05', '''Decide how many model workers to run and where they fit.
App jobs save progress and have limits/deadlines; they do not place or scale GPU workers.
Automatic GPU placement and recurring demand needing it are unproven.
Measure demand and begin with simple fixed capacity limits.
Record the revisit trigger; later tests include startup time, idle resources and queues.
Could avoid unnecessary controllers and expensive capacity guesses.
Bad capacity choices can increase bills or leave buyers waiting.
Automatic fleet placement or scaling for the two class GPUs.
A fixed class allocation can be managed simply.''')

m('04.06', '''Check what happens during bursts, failed calls and stopped workers.
Local restart/accounting checks preserve uncertain usage; the recorded research test stopped visibly.
Target-host recovery, busy-load resilience and failover between model copies are unproven.
Rehearse restarts, failed calls and uncertain work using existing case recovery.
Work resumes or stops clearly; external actions are not duplicated and usage history remains.
Could let buyers continue without lost progress or blindly repeated actions.
Unfinished calls and their possible charges need checking.
Calling local app recovery proof of model-fleet failover.
A local database test does not test remote model workers, deployment or live mail.''')

m('05.01', '''Understand GPU memory, computing limits and device-to-device communication.
CPU search measurements and online generation exist; generation GPU use has not been profiled.
The class hardware, connections and model fit remain unknown.
Record GPU memory, connections and model fit before choosing the class layout.
Explain which two-GPU tests can run and which hardware facts remain unknown.
Could rule out impossible tests and explain communication costs.
Preparation takes time and adds no buyer feature by itself.
Buying GPUs or choosing a complex split before checking the hardware.
More devices do not automatically improve useful work.''')

m('05.02', '''Use separate full model copies to serve separate requests.
Saqr uses one generation endpoint; agent roles and CPU scorers are not full generation-model copies.
Two-copy memory fit and useful concurrent-case performance are untested.
If each copy fits, compare one copy with two independently serving copies in class.
Compare completed cases, waiting and resources; do not assume training or faster single answers.
Could show whether a second copy usefully serves more buyers.
Two copies need memory and a way to share requests.
Distributed training or claiming two copies make one answer faster.
Copies handle separate requests and help only when there is enough concurrent demand.''')

m('05.03', '''Put different stages of a model on different GPUs.
Saqr has workflow stages; its generation model is not split into a GPU pipeline.
A model-fit need and a supported pipeline setup are unproven.
Consider a staged model only if it needs and supports that layout.
Compare fit, transfer time and idle stages with a simpler feasible setup; the split may be rejected.
Could make a needed model usable when it cannot fit a simpler setup.
Transfers between stages can slow answers.
Splitting a model just to use both GPUs.
Transfers and idle stages may add waiting without improving useful work.''')

m('05.05', '''Decide which queued task runs next.
Limited queued jobs and due-time checks exist; alternative inference queue rules have not been compared.
Mixed short/long buyer tasks need waiting and fairness measurements.
Measure short and long waits; add simple priority only if a fairness problem appears.
Both short and long tasks get acceptable waits; keep the simpler rule if no problem is found.
Could keep quick buyer actions from waiting indefinitely behind research.
Giving short tasks priority can leave long jobs waiting too long.
Complex scheduling or customer priority tiers now.
Test simple limits first; elaborate priorities can unfairly delay long cases.''')

m('05.06', '''Automatically adjust request grouping to meet waiting-time targets.
ACC responds to case-information problems; it does not change generation batches or GPU capacity.
No automatic batching controller or demonstrated need for one exists.
Choose simple fixed request-grouping settings from class results first.
Record a revisit trigger; later tests check stable behaviour and missed targets separately from ACC.
Could avoid another controller before fixed settings are shown to be inadequate.
A new controller needs tuning and can make waiting worse.
An automatic batching controller; keep ACC’s role unchanged.
Fixed settings are simpler until measured demand shows they cannot cope.''')

m('06.01', '''Find time wasted when model-pipeline stages wait for each other.
Saqr has recoverable business stages, not a pipeline-split generation model.
No justified model pipeline has been selected to measure idle stages.
Measure idle stages only inside an already justified staged setup.
Report stage imbalance and transfer delays, or state that pipeline serving was not selected.
Could reduce waiting if a staged model becomes necessary.
Measuring and balancing stages adds work.
Building a pipeline solely to study its idle time.
That creates a problem that the product did not need.''')

m('06.02', '''Split calculations within a model layer across GPUs.
Online generation and CPU search exist; no two-GPU tensor split has been deployed for class.
Hardware/model support and a valid two-device comparison are missing.
Test a supported split for a real memory/fit need; compare one GPU when feasible.
Record fit, correctness, waiting and communication overhead; identify an impossible one-GPU comparison.
Could show whether splitting enables a needed model or useful capacity.
The GPUs spend time communicating.
Assuming a tensor split makes answers faster.
Communication may outweigh the gain; fit and answer quality come first.''')

m('06.04', '''Combine model-splitting methods to suit the hardware connections.
Saqr uses one online model connection and local CPU search, without combined GPU layouts.
A need for combined layouts and an implemented setup are missing.
Begin with the simplest feasible layout; combine methods only for a proven need.
Record the model/demand trigger; access to two GPUs alone does not justify the work.
Could avoid unnecessary settings and difficult device communication problems.
More settings make failures harder to diagnose.
Combined GPU parallelism in the initial product.
Simpler layouts should be tested before adding combined splits.''')

m('06.05', '''Find the limiting resource and check changes that use less numerical detail.
Model-setting checks, CPU timings and usage records exist. The latest saved-source low-effort draft failed at its output limit.
Isolated controls point to the strict-schema response path; a repaired full run and GPU/precision comparisons remain unproven.
Diagnose the current failure; test lower precision in class only if hardware limits justify it.
Keep required-condition accuracy; record resources/waiting and reject changes that worsen quality.
Could reduce memory or cost while preserving prices, conditions and ranking.
Lower numerical precision can change answers and rankings.
Adopting lower precision from a speed result alone.
A useful change must preserve acceptable quality as well as save resources.''')

m('07.01', '''Separate choosing hardware, choosing a model worker and grouping requests.
Research/collection jobs, workers and saved waiting states exist; they do not schedule a GPU cluster.
Clear joined queue explanations and measured shared-model capacity are missing.
Show where a case is waiting and which app or model limit is holding it.
An operator can identify the queue and applicable limit without a cluster scheduler.
Could help distinguish normal waiting from stuck work.
Records from several queues need to be connected.
A cluster scheduler now.
Saqr has no owned GPU fleet; clearer case queues address the immediate problem.''')

m('07.02', '''Different ways of sharing a GPU provide different levels of separation.
Search/ranking models run on local CPU and generation is online; no GPU-sharing setup is implemented.
A need for GPU sharing and tests of interference/separation are missing.
Use separate fixed capacity until unrelated workloads genuinely need to share.
Record the revisit trigger; later tests check interference and isolation before buyer use.
Could avoid workloads slowing each other or false claims of buyer isolation.
Taking turns does not separate memory; shared work can interfere.
MPS, MIG and GPU time-sharing in the product now.
Separate class allocation is simpler until sharing has a demonstrated purpose.''')

m('07.03', '''Limit how much shared work is accepted so one buyer cannot consume everything.
Case budgets, time/action limits and checks before work starts exist; prior charges were retained in the recorded trial.
Fair buyer/team limits and clear busy-period messages need shared-pilot validation.
Complete and test buyer/team limits with clear waiting or refusal messages.
Concurrent cases respect separate budgets and limits; accepted work remains bounded.
Could protect each buyer’s budget and fair access to shared capacity.
Some useful requests must wait or be refused.
Complex paid-priority tiers.
Per-case limits alone do not prove a fair service shared by several buyers.''')

m('07.04', '''Stopping Saqr may not cancel work already accepted by another service.
Pause/cancel controls, worker ownership and known/uncertain usage records exist; recorded allowances were not reset.
All remote cancellation outcomes and the shared-pilot stop/retry experience remain unproven.
Keep stop controls, show running or uncertain calls, and check outcomes before retrying.
Stop prevents new calls; ongoing calls and possible charges stay visible and cannot be blindly duplicated.
Could stop new activity without losing progress or charge history.
A provider may continue a request after Saqr stops.
Promising that Stop immediately cancels all remote charges.
Check the accepted request’s outcome before sending another.''')

m('07.05', '''Some jobs need several compatible GPUs available together.
App jobs and local worker controls exist; there is no multi-GPU placement system.
Competing multi-device jobs or wasted device allocation do not yet justify a new service.
Assign the class GPUs directly; revisit placement tools only when jobs compete for them.
Record that trigger; later tests check placement and fairness on the actual hardware.
Could avoid an extra service before device allocation is a real problem.
Another scheduling tool needs operation and maintenance.
Gang scheduling or automatic fragmentation management now.
Two reserved class GPUs can be assigned directly.''')

m('08.02', '''Check that the app and its dependencies can accept work and shut down safely.
Basic API health/auth-readiness checks and local worker/recovery protections exist.
Full dependency checks, safe shutdown and startup/shutdown rehearsals on the pilot host are missing.
Extend existing checks for dependency readiness and safe shutdown on the chosen host.
Startup, outage and shutdown tests preserve cases/usage and prevent new work reaching unready dependencies.
Could avoid accepting impossible work or abandoning cases during updates.
Overly strict checks can stop a partly usable service.
Buying a monitoring platform solely for health checks.
Extend the checks first; a dashboard does not make shutdown safe.''')

m('08.03', '''Compare first-request waiting with the cost of keeping a model ready.
Local search reuses checked model files and the ranking session; overall generation-call time is recorded.
Generation startup waits and the paid cost of idle class/production GPUs are unmeasured.
Measure cold/warm startup waiting and paid idle capacity in the same class setup.
Record first-request waits and idle-cost assumptions; keep capacity ready only for stated response needs.
Could show whether a faster first answer is worth idle capacity.
A ready but unused GPU can still cost money.
Committing to always-on GPUs.
A shorter first wait may not justify idle bills without enough demand.''')

m('08.04', '''Release an update carefully and recover if it goes wrong.
Versions are retained; local accounting recovery/rollback has been rehearsed while preserving newer usage.
A target-host release and complete production rollback rehearsal are missing.
Rehearse one limited release and rollback while preserving newer case activity and usage.
A bad staged update can be reversed without losing current records or repeating messages.
Could contain a bad update without losing buyer work.
Temporary spare capacity and careful handling of saved work are needed.
Every release method, or allowing test copies to send real messages.
One safe release path is enough initially; duplicate mechanisms add work and risk.''')

m('08.09', '''Test failures across the full route from Saqr to the model and back.
Streaming, format checks, distinct failure reasons and usage/history guards are implemented; recorded code checks passed.
The latest saved-source draft failed at its output limit. Full research completion and target-host/load tests are missing.
Finish the current diagnosis and test only an approved repair; then rehearse host outages, restarts and busy periods.
Dependency failures, overload and restarts produce clear outcomes without unsafe retries or private-text leakage.
Could expose service interruptions before a shared pilot.
Tests and records need maintenance and protection of private data.
Calling passing code tests proof that the full service works.
Real model completion and operating behaviour need separate evidence.''')

m('08.11', '''Load different generation models into shared serving capacity as needed.
One generation model is configured; local CPU search models serve their separate existing tasks.
Automatic loading/swapping of generation models is neither implemented nor justified.
Keep one generation model rather than automatically load and remove several.
A later trial needs a measured trigger and compares memory savings, loading waits and competing work.
Could avoid unnecessary loading delays and serving failures.
Reloading models can make buyers wait.
Automatic generation-model swapping.
Several required generation models do not currently exist to justify it.''')

m('08.12', '''Stop idle model capacity to save money, accepting a restart delay later.
Generation is online; Saqr has no owned generation fleet to shut down.
The host and its pause/restart billing behaviour are unselected and unmeasured.
Choose the host first; test pause/restart only if its billing makes that useful.
Record timing and savings, no saving or unsupported controls; free class access is not commercial savings evidence.
Could reduce paid idle time when requests are infrequent.
The next buyer may wait for a restart.
Automatic scale-to-zero controls yet.
They help only if actual bill savings outweigh restart delays and operating work.''')

m('08.13', '''Set capacity from measured demand while leaving room for bursts and failures.
Usage, failures and incomplete work are recorded; case quotas do not measure model-server capacity.
Simultaneous-buyer limits, usable capacity at acceptable quality and needed spare capacity are unmeasured.
Set limits from useful completed work and allow room for failures.
Capacity meets stated quality/waiting targets; collection quotas remain separate from model capacity.
Could make busy-period promises match what Saqr can deliver.
Spare computing capacity costs money.
Assuming maximum capacity or buying spare capacity from guesses.
Overload delays buyers; spare capacity and its bill need a measured justification.''')

m('09.01', '''Choose which model should handle a request.
Model Service uses one generation model; high/low effort settings do not select different models.
Automatic model choice and a full-case saving from it are unproven.
Establish reliable single-model quality and full-case cost before automatic model selection.
Later routing/fallback choices are traceable and compared on quality, waiting and cost including corrections.
Could avoid extra calls and wrong selections before a benefit is shown.
More models mean more testing, and a wrong choice can add attempts and cost.
Switchyard or another automatic model selector now.
A reliable single-model comparison comes first; wrong routing can cost more.''')

m('09.02', '''Choose a full model copy using its queue and previously processed text.
One generation endpoint and saved app jobs exist; Saqr does not control several full model copies.
Worker selection based on reusable text or queues has not been tested.
If class tests use full copies, start with simple request sharing.
Record worker choice, queue waits and reuse; one model split across GPUs has no replica choice.
Could show whether smarter worker selection improves waiting or cost.
Extra routing rules can pick a worker with a long queue.
Dynamo-based worker routing yet.
It needs multiple copies and a measured waiting/reuse problem to justify it.''')

m('09.03', '''Predict demand and adjust reading/writing GPU pools before queues grow.
App limits and call timing exist; automatic reading/writing pool scaling does not.
Recurring demand, startup delays and useful predictive scaling are unmeasured.
Record demand and startup times before predicting rushes or scaling automatically.
Record a later trigger; tests must include startup delay, idle cost and capacity arriving too late.
Could avoid idle bills or capacity that arrives after buyers have already waited.
Wrong predictions can waste money or react too late.
Predictive fleet scaling for now.
Measure simple fixed capacity before adding demand prediction and automatic scaling.''')

m('09.04', '''Use controlled automation to propose and carry out operating changes.
Local deployment/rollback instructions and approval rules exist; no infrastructure-changing DevOps agent exists.
The production host and its setup/recovery rehearsal are unfinished.
Finish reviewed deployment, backup and recovery scripts with named human owners.
Rehearsed changes preserve cases and usage records; unsafe or unapproved changes stop before execution.
Could make operation repeatable instead of dependent on memory.
Scripts need upkeep and mistakes can cause outages.
Giving an autonomous agent authority to change infrastructure.
Reviewed scripts and a responsible person are easier to inspect and recover during a pilot.''')

m('10.02', '''Limit waiting, avoid harmful retries and stop sending work to failing services.
Timeouts, limited explicit continuation, fallback search and uncertain-charge protections exist; invalid/truncated answers are rejected.
General controls for repeatedly failing services and excess load need target-host testing.
Test the existing controls; add only protections that failure or overload tests show are missing.
Work stays limited; progress/possible charges survive and refusals explain why, without duplicate external actions.
Could stop one broken dependency from stalling buyers or multiplying charges.
Strict limits may refuse useful work; retries can add cost.
Blind retries or extra control layers without a demonstrated gap.
Existing limits should stay intact; retrying uncertain work can duplicate charges.''')

m('10.03', '''Preview and recreate hosting setup from saved configuration.
Docker/Compose instructions and local restore checks exist; Terraform is not deployed.
The pilot host, repeatable setup and safe recovery rehearsal there are missing.
Prove one repeatable host setup and recovery process; use Terraform if it makes that easier.
A reviewed setup recreates a test environment; recovery preserves permissions and usage. A simpler host method is acceptable.
Could make Saqr easier to recreate and recover.
Configuration, secrets and saved setup state need careful handling.
Requiring Terraform or buying an infrastructure-management platform by default.
Use the tool only if it simplifies reviewing or recreating the chosen host.''')

m('10.04', '''Define hosting setup using a programming language.
The local setup uses Docker/Compose, not Pulumi; no production infrastructure tool is selected.
No demonstrated team benefit justifies another deployment approach.
Keep one deployment method; consider Pulumi only for a concrete team advantage.
Choose one approach or keep the host’s default; do not maintain duplicate definitions.
Could avoid migration and duplicate maintenance during the pilot.
Switching tools takes time and creates ongoing work.
Pulumi alongside another working deployment method.
Duplicate setup definitions can disagree without helping the buyer.''')

m('10.05', '''Notice unexpected configuration changes and recover without losing newer work.
Version/access checks and local database/accounting recovery procedures exist.
Production-host change detection and complete future document/mail recovery are unproven.
Rehearse configuration changes, revoked access and work completed after a backup.
Unexpected changes are visible; recovery does not restore revoked access or erase newer work/usage.
Could prevent recovery from losing recent work or reviving old permissions.
Old backups may miss later activity and charges.
Restoring an old database over newer actions and charges.
Recovery must preserve current business records and usage history.''')

m('11.01', '''Count different kinds of model work and what each costs.
Reported usage, unknown counts, reserved allowances and uncertain charges are retained; free quota does not fill missing prices.
Storage, hosting, operating effort and full paid cost per case still need pricing and reconciliation.
Join model, search, storage, hosting and operating costs; mark estimates and unknowns.
Known charges match records; separate free allowances and unpriced resources from realistic paid costs.
Could support pricing Saqr from the actual cost of delivering a case.
Prices change and some costs must be estimated.
Treating a free API allowance as zero commercial delivery cost.
A paid service still has inference, hosting and operating costs, including failed attempts.''')

m('11.02', '''Compare pay-per-call models with GPUs that may sit idle.
Online usage and local CPU search measurements exist; no commercial GPU break-even result exists.
Hardware details and realistic API/GPU prices, demand, idle time and operating costs are missing.
In class, compare online and GPU costs including demand, startup, idle time and operating work.
State all break-even assumptions or leave the answer unresolved; university access is not commercial margin.
Could help choose hosting that fits likely usage and pricing.
Unused GPUs and operating work still cost money.
Buying GPUs because they are assumed to be cheaper.
Free class access and busy-GPU timings omit idle capacity and support costs.''')

m('11.03', '''Several agents, long histories and repeated attempts can multiply model spending.
Usage Analyst groups attempts by agent, task and case, including failures and links between retries.
A joined explanation of repeated inputs, repairs, supplier delays and full operating cost is missing.
Extend the current breakdown to explain repeated work and complete-case cost.
Trace extra spending to stages; savings must not hide missed conditions or incomplete outcomes.
Could locate expensive loops before cutting useful evidence or work.
Cutting too much context or work can cause errors and more follow-up.
Another per-agent usage ledger.
The ledger exists; explaining total cost and avoidable repetition adds value.''')

m('11.05', '''Monitor spending while keeping budget decisions under clear authority.
Fixed case budgets, reserved allowances and accounting that survives interruption exist.
Buyer/team forecasts, alerts and complete hosting bills are not covered by case limits.
Keep rule-based case limits and add useful forecasts and spending alerts.
Limits/uncertain reservations survive interruption; distinguish estimated, free, known and unpriced costs.
Could warn buyers and operators before excessive spending.
Forecasts need upkeep; a case limit cannot stop every hosting bill.
An autonomous cost agent or promises that case limits cap every bill.
Accurate costs and a responsible spending owner matter more than another agent.''')

m('12.01', '''Give deployment, reliability and cost clear owners with different priorities.
Five sourcing roles and shared case/budget controls exist; the lecture’s three operating roles are not extra agents.
People responsible for pilot deployment, incidents, reliability and cost remain unassigned.
Assign those operating duties to named human owners using existing controls.
Every duty has a responsible role and clear escalation/approval limits; no sourcing role is added.
Could make operating decisions accountable when priorities conflict.
Those people need time and clear responsibilities.
Adding DevOps, Reliability and Cost as three more sourcing agents.
These are operating duties; people and reviewed scripts can own them initially.''')

m('12.03', '''Reject offers that fail must-haves before ranking the acceptable ones.
Qualification checks, commercial calculations, buyer-weighted rankings and early research screening are implemented.
A complete live offers-to-decision pilot and current proof of supplier facts are missing.
Check mandatory conditions and current evidence before ranking eligible offers with buyer weights.
Cheap offers cannot bypass failed/unknown must-haves; rankings repeat from current offers and declared weights.
Could explain eligibility and preference while keeping missing proof unknown.
Missing evidence may leave no acceptable offer yet.
Letting low price override failed or unknown mandatory conditions.
A cheap but ineligible offer is not a valid choice.''')

m('12.04', '''Automate within agreed limits and return material decisions to the buyer.
Buyer mandates, sandbox templates, saved outgoing messages and uncertain-send checks exist; raw replies need review.
Live Outlook monitoring, limited autonomous negotiation and approved final notices are not a complete implemented flow.
Carry mandates into Outlook and keep buyer approval for material changes and commitments.
Routine permitted messages proceed; exceptions need authority and an old approval cannot authorize a changed action.
Could reduce repetitive communication while retaining buyer commercial authority.
Unusual replies may still need buyer help.
Approval for every routine exchange, or independent supplier commitments.
The design delegates within the mandate and reserves exceptions/binding decisions for the buyer.''')

# Coverage is a reader classification of the recorded snapshot, not a readiness score.
# Existing components still need independent checks; “partial” retains missing work.
EXISTING = set('''N02.01 N02.02 N02.05 N03.01 N04.02 N07.01 N07.02 N07.03 N07.04
N08.01 N10.01 N10.02 N10.03 N11.01 N11.02 03.05 04.01 07.04 12.03'''.split())
PROPOSED = {'N05.02', 'N05.03', '08.13', '12.01'}
COVERAGE_LABELS = {
    'exists': 'Component exists · needs checks',
    'partial': 'Partly covered · work remains',
    'add': 'New work proposed · not proven',
    'class': 'Class test · no product commitment',
    'later': 'Leave out of Saqr for now',
}


def coverage_for(row):
    if row['choice'] == 'class': return 'class'
    if row['choice'] == 'later': return 'later'
    if row['id'] in EXISTING: return 'exists'
    if row['id'] in PROPOSED: return 'add'
    return 'partial'
