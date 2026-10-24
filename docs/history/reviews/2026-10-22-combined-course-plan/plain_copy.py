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
Use the existing five-role workflow; check the language features together in one controlled sourcing case.
Each role has a clear input, evidence-backed output and error check. A controlled case covers all five roles; live readiness is assessed separately.
Shared language tools could improve the whole sourcing case,
but each feature still needs its own examples and error checks.
Keep separate agents and case systems for individual text tasks out of the plan;
the five existing agents can share tools and evidence.''')

n('N01.02', '''Choose tools and example data that fit the text task.
Artem: choose tools and data. Manzoor: track versions and release changes safely.
Model/version records, saved sources and small hand-made test examples exist.
Those examples do not represent independently labelled real sourcing cases.
List allowed examples, licences, versions and tasks before adding another tool.
Each new tool has a clear task, a fixed version and examples it must handle.
Careful tool and data choices could prevent unnecessary dependencies and misleading tests.
Keeping versions and data permissions current still takes work.
Choose libraries for a useful task rather than install everything taught in class,
since a useful lab tool may add no product value.''')

n('N02.01', '''Prepare text without changing prices, dates or important wording.
Artem: prepare the text. Manzoor: understand how its pieces affect model processing.
Text splitting and input-size limits support search and model calls.
More tests are needed for units, punctuation, negatives and varied supplier wording.
Check prices, dates, units and phrases such as “not included” after text preparation.
Important facts and source wording survive; any missing fact is shown as unknown.
Careful text preparation could preserve prices, units and exclusions,
although retaining exact wording can make differently phrased texts harder to match.
Keep original evidence and avoid heavy rewriting or a custom splitter;
buyers must still be able to check the exact source wording.''')

n('N02.02', '''Compare simple word matching with more complex search.
Artem’s simple comparison shows whether Manzoor’s extra search processing earns its cost.
Word search and real word/meaning/combined-search comparison scripts exist; the older NLP test script uses a small word-overlap example.
Independent judgments on real requests are missing; the small examples cannot establish product search quality.
Use the existing real-search test scripts on the same independently labelled requests.
Use the same allowed text, candidate limits and judged examples; make results repeatable.
A fair comparison could show when meaning search earns its extra cost.
It needs independent human judgments about which results are relevant.
Keep working word search until a comparison justifies replacing it;
exact supplier names and must-have terms can favour word matching.''')

n('N02.03', '''Sort replies into categories, such as quote, question or rejection.
Artem: classify the message. Manzoor’s model routing instead chooses which AI handles a request.
Messages and reviewed terms can be saved; a trained reply-sorting model is not established.
Real labelled replies and evidence that a reply-sorting model beats simple rules are missing.
In class, compare rules, model instructions and a small reply-sorting model on allowed saved replies.
Measure wrong labels, missed important replies and review effort on unseen messages.
Sorting replies automatically could save buyer time,
but labels need upkeep and a wrong label can hide an important reply.
Defer buying or deploying a reply-sorting model until it beats the simpler option,
since rules may already do the job.''')

n('N02.04', '''Find dates, amounts, quantities and conditions in the original text.
This helps Brief and Commercial Intelligence read documents; it adds an NLP feature, not hosting machinery.
Structured brief/offer inputs, source links and basic extraction methods exist.
Reliable extraction from varied real documents is unproven.
Label fields and their source text, then compare current extraction with a simple alternative.
Score amounts, units, conditions and source locations; missing values stay unknown.
Extracting offer fields could reduce manual entry.
Conditions take more work to label correctly than isolated numbers.
Do not add another extraction model by default;
it must improve the existing document workflow.''')

n('N02.05', '''Find evidence with similar meaning even when the words differ.
Artem: are the matches relevant? Manzoor: how much time and computing do they use?
The local meaning-search model works. Recorded checks covered allowed saved-case, private and public search data.
Search-data checks passed; independent relevance gains and complete sourcing quality are still unproven.
Compare the existing model with word search; retain permission and freshness checks.
Use unseen cases to measure ranking, missed suppliers/conditions, waiting and full local cost.
Meaning search could find relevant evidence written in different words.
Its saved search data needs storage and rebuilding, and similar-looking matches can be wrong.
Keep another search model or hosted vector database out for now;
the local component already runs and needs an independent value check first.''')

n('N02.06', '''Group similar supplier documents without preset categories.
This is an optional way to organize suppliers, separate from finding evidence for a case.
Search and structured supplier records exist; useful automatic grouping is unproven.
No demonstrated buyer problem currently requires automatic groups.
Revisit grouping if buyers struggle to organize a large reviewed supplier collection.
A later test shows useful groups and less manual organizing.
Automatic grouping could make a large supplier collection easier to browse,
but the groups may reflect irrelevant similarities and need explaining.
Leave automatic supplier grouping out of the initial product,
because reliable search and qualification are more urgent.''')

n('N02.07', '''Use existing language tools to prepare text.
These are possible tools inside the five agents, not extra agent roles.
Local text-splitting and search tools already exist.
No product need currently justifies another text-preparation framework.
Use the assigned lab tools; consider only functions that simplify a real Saqr task.
Record the lab result, including no improvement. Add a tool only if it simplifies a Saqr task and preserves source locations, units and negatives.
A suitable library could save coding effort,
but each dependency adds updates, installation size and compatibility work.
Do not add both lab frameworks automatically;
keep the functions that help a Saqr task, rather than every tool name.''')

n('N03.01', '''Understand how a trained model reads words in context.
Artem: how the model understands language. Manzoor: what running that model costs.
Saqr calls a text model and uses trained local search models.
Independent checks of task errors and long-document conditions are still needed.
Keep the existing models within their input limits and test their sourcing answers.
Tests separate misunderstanding, missing evidence and workflow errors.
Understanding model design could help explain limits and task failures,
but architecture knowledge does not establish answer quality.
Do not build a transformer from scratch;
Saqr already uses trained models and needs reliable task results.''')

n('N03.02', '''Teach a trained model one specific text task using labelled examples.
Both cover adaptation. A small NLP lab model is separate from later K2 specialization.
Instructions, structured responses and search exist; a trained Saqr reply-label or field-extraction model is unproven.
Independent labels and a benefit over rules or instructions are missing.
For an assigned lab, compare one small model with rules and instructions; keep related cases together when splitting data.
Report critical errors, labelling work, computing cost and gains or no gain on unseen examples.
A small trained task model could fix a repeated sorting or extraction error.
Training, version tracking and upkeep may still cost more than the improvement.
Keep lab-model deployment and K2 product training out of the current plan;
product adoption needs evidence, and K2 training belongs to later capstone work.''')

n('N04.01', '''Learn which kind of language model fits a task.
This adds model knowledge; it does not require a different model for each agent.
One replaceable text model connection serves Saqr.
No evidence currently justifies several text-model families.
Learn the alternatives while keeping the current connection and diagnosing its failures.
Any later replacement has a fair comparison of answer quality, waiting and full cost.
Comparing model types could help choose a suitable model for a task.
Every additional model brings more behaviour to test and operate.
Do not assign a separate text model to every agent;
five roles can share one model, and another must earn its place.''')

n('N04.02', '''Improve instructions and examples without retraining the model.
Artem: improve the text instructions. Manzoor: control the surrounding tools, limits and recovery.
Role instructions, response-format checks and limited repair/review prompts exist.
The newest reported real draft still hit its output limit without an accepted answer. Successful diagnostic answers do not prove full-case quality.
Improve instructions on practice cases, then freeze them before testing unseen cases.
Record omissions, unsupported claims, completion, time and cost, including failures.
Better instructions could improve answers before training or adding models.
Examples use input space, and tuning on final test cases makes the results misleading.
Do not lengthen prompts without evidence that it helps;
long instructions and correct formatting do not establish a true answer.''')

n('N04.03', '''Train a small model to follow an assigned text task.
NLP training and Manzoor’s serving of adapted models are related, but are different tasks.
Saqr uses its existing text model; no product-training result is established.
No checked class-training result or approved product-training study is recorded.
Complete required small-model class work separately, recording data, computing and limits.
Report results on unseen examples and distinguish the class exercise from product deployment.
The class exercise could show when training helps more than prompts or search.
Training still requires labels, computing and ongoing upkeep.
Keep K2 product training and a learned context controller outside the current product;
those remain later capstone work.''')

n('N05.01', '''Translate supplier text without changing amounts, conditions or intent.
This is a possible future feature; the current study is limited to English.
The proposal covers English documents; a checked translation workflow is missing.
Translation accuracy and reviewer availability across languages are unproven.
Keep English now; revisit translation when allowed buyer cases show a real need.
A later test checks prices, exclusions, dates, conditions and human corrections for each language pair.
Translation could help buyers read offers in other languages,
but it adds review work and can change the meaning of obligations.
Keep automatic multilingual negotiation and unchecked translated terms outside the pilot;
class exercises do not expand its English-document scope.''')

n('N05.02', '''Shorten a thread or offer without dropping important conditions.
Artem: is the summary faithful? Manzoor: are current sources and versions still available?
Source-linked reports and originals are kept; a reliable thread-summary feature is unproven.
Summaries need tests for changed offers, missed conditions and unresolved points.
Add short buyer summaries using existing source links; test prices, exclusions, revisions and open questions against the originals.
Important statements link to current sources; measure omissions and misleading shortening.
Summaries could reduce reading while keeping the original evidence available,
but fluent wording can hide a condition or repeat an old offer.
Do not use a summary alone to justify a commercial action;
current original terms and buyer approval must still govern it.''')

n('N05.03', '''Ask the existing model to label replies or extract facts in a set format.
Artem: interpret the text. Manzoor: validate the result and control any resulting action.
Structured model responses, code checks and reviewed commercial inputs exist.
Automatic interpretation of raw replies and the full live Outlook loop remain unfinished.
Compare reply labels and fact extraction on the same allowed saved messages. Use the checked method in the planned Outlook flow.
Record wrong labels, missed conditions, invented values and review effort. Interpreting a reply never grants permission to act.
Reusing the current model could help interpret replies without another model to maintain.
Calls can be slow or fail, and format checks do not verify meaning.
Avoid a duplicate extraction system and sending on a model label alone;
a label can help interpret a message but grants no authority to act.''')

n('N06.01', '''Compare how a model chooses words when writing an answer.
Artem: answer quality. Manzoor: waiting, computing use and the cost of corrections.
The provider connection uses recorded generation settings and records failures.
No fair task-quality comparison of word-selection strategies has been completed.
In class, compare supported strategies on a compatible model; keep provider settings unless separately reviewed.
Compare important conditions, unsupported answers, completion, time and cost on unseen cases.
Comparing generation settings could identify a more reliable option.
Some settings are unsupported, and generating extra answers uses time and memory.
Avoid random setting changes or assuming one method always wins;
the result depends on the model and the task.''')

n('N06.02', '''Run a model efficiently using a serving engine such as vLLM.
Artem names vLLM; Manzoor goes into request grouping, memory and hosting. The depth may differ.
Saqr has an online model connection. The IFM repair receives complete replies and checks their format locally; no two-GPU class server is validated.
The GPU details, model fit, settings and useful capacity remain unmeasured.
On the two class GPUs, start with a feasible setup and compare supported grouping/memory settings.
Record answer quality, waiting, memory, errors, paid-cost assumptions and setups that cannot run.
An efficient model server could handle more requests while preserving useful answers.
Setup takes time, and the chosen model may not fit the two class GPUs.
Do not buy GPUs or test every serving engine now;
class access is confirmed, while model fit and product hosting still need evidence.''')

n('N06.03', '''Try faster draft text, then let the main model check what to accept.
This is an optional speed experiment, not a missing sourcing feature.
Saqr has one text-model connection; this draft-and-check method is not implemented.
Compatible support, memory use and a real waiting-time gain are unproven.
Do assigned lab work; revisit product use only if supported and writing the answer is the measured delay.
A later fair test records answer quality, waiting, memory and failed work.
Draft-and-check generation could shorten answer-writing time on a suitable setup,
but extra model memory and support work may cancel the saving.
Defer the extra draft model and serving setup;
reliable completion and basic serving tests come first.''')

n('N06.04', '''Explore newer ways for models to produce text or use their computing power.
These are future model options, not required extra agents or product features.
Saqr uses its configured trained model through the existing connection.
No quality, compatibility or operating advantage from these alternatives is established.
Keep assigned experiments separate; compare real task results before proposing a product model change.
A later model preserves important facts and offers a worthwhile quality, cost or waiting improvement.
Studying new model designs could inform a future choice.
Each alternative may need different tools and deployment checks.
Do not change the product model merely to include a new technique;
reliable sourcing matters more than novelty.''')

n('N07.01', '''Find useful words and passages in sources Saqr is allowed to use.
Artem: did search find the right evidence? Manzoor: was it timely, affordable and permitted?
Word-based search and source/access checks already run.
Independent evidence of search relevance and coverage on real cases is missing.
Keep word search as the comparison point and judge what evidence actually reaches the model.
Report missed required facts, ranking quality and checks that sources are current.
Word search could preserve exact matches and give later comparisons a fair starting point.
It can still miss different wording and suppliers outside the index.
Do not rebuild search or read an empty result as proof that no supplier exists;
the working search covers a limited collection.''')

n('N07.02', '''Find text with similar meaning using a trained matching model.
The same component needs Artem’s relevance checks and Manzoor’s time and resource measurements.
The local matching model, protected search data and real-model comparison scripts exist. The older NLP test script still uses a substitute.
Independent labels and fair unseen-case results for the real matching model are missing.
Use the existing real-model test scripts with independently checked labels, fixed versions and the same allowed candidates.
Separate real-model scores from older substitute scores; report missed conditions and full resource cost.
Testing the real matching model could show whether meaning search delivers better evidence.
Independent labels and rebuilding search data take time and storage.
Do not add another search-data platform or present substitute scores as real-model results;
the real component exists and needs an honest test.''')

n('N07.03', '''Combine word matching and meaning matching, then check whether that helps.
Build search once: Artem measures relevance; Manzoor measures its effect on service time and cost.
Word + meaning search and TinyBERT ordering ran in saved-source tests; search-data refresh checks passed.
Independent relevance gains remain unproven; the newest reported model draft still failed before complete review.
Use the existing test scripts to compare word, meaning and combined search, with and without the current reorderer.
Use unseen cases to compare relevance, missed must-haves, waiting and cost including corrections; decide what to keep.
Combined search could find different wording while retaining exact matches.
The extra ranking uses CPU and storage and can push good evidence lower.
Do not add another ranking stage or claim hybrid search is better yet;
the components run, but their independent value is unproven.''')

n('N07.04', '''Give the model source passages and check that its answer is supported.
Artem: use evidence accurately. Manzoor: preserve permissions, source versions and work limits.
Exact quotes, source permissions, input limits, full-source review code and local response-format checks exist.
The buffered-response repair is implemented, but the newest reported draft still hit its output limit. Complete accepted review remains unproven.
Keep the existing full-source review; verify a complete run, then judge missed conditions and answer support independently.
Answers link to current allowed passages; results can be repeated and include failures and unknowns.
Linking answers to their evidence could reduce unsupported claims and make recommendations easier to check.
Long documents and repeated review consume time, input space and budget.
Do not treat a citation or model review as supplier verification;
a source supporting a statement is different from confirming the supplier fact.''')

n('N07.05', '''Check whether search finds useful evidence and improves the buyer’s decision.
Artem: ranking and extraction errors. Manzoor: useful completed work, waiting and full cost.
Real search-comparison scripts, label-file formats and labelling guides exist. Older NLP scores use hand-made examples.
Independent judgments on real queries, supplier passages and unseen case outcomes are missing.
Run the existing comparisons with independent real-case labels; report search errors and their case effects separately.
Report judged candidates, data splits, totals, failures, ranking scores and consequences for the case.
Search evaluation could show whether better results improve buyer decisions.
Independent judging takes time, and unjudged evidence must remain unknown.
Do not use self-scores or wins on small hand-made examples as proof of buyer benefit;
realistic tests must include difficult and unfinished cases.''')

n('N07.06', '''Learn a standard search tool and build a small application that answers from sources.
The lab teaches search; Saqr can test the idea with its existing search and storage.
SQLite/FTS5 word search and local meaning search already exist.
No measured search or operating problem justifies another Elasticsearch service.
Complete the lab; propose a product switch only for a demonstrated limit in current search.
Finish the lab on permitted text and record results. Propose a product switch only if it meets a real need and passes quality, cost, access and recovery checks.
The lab could teach search design without adding a live service to Saqr.
A separate Elasticsearch service would add deployment, synchronization and recovery work.
Keep hosted search and Elasticsearch out of Saqr for now;
the existing search works and needs independent quality testing first.''')

n('N08.01', '''Understand why long documents cost more and can still lose important details.
Artem: understanding long text. Manzoor: model memory and repeated inputs. Reuse does not refresh old facts.
Input-size limits, exact evidence passages and full-source scanning/review code exist.
A reliable full run and independently checked long-document accuracy remain unproven.
Test long offers and changed terms for missed conditions before increasing input size or changing models.
Every required condition is retained or marked unresolved; record waiting and resource use.
Long-document checks could prevent important conditions disappearing from offers.
Longer inputs and repeat scans consume time and memory without guaranteeing accuracy.
Do not assume longer inputs or reused text ensure complete, current facts;
the right evidence still has to be selected, retained and understood.''')

n('N08.02', '''Study other model designs for reading long sequences.
This is a model experiment; it is different from saving a sourcing case and its evidence.
Cases are saved and a text model is configured; no SSM/Mamba product connection exists.
Compatibility and an advantage on sourcing tasks are unproven.
Do the assigned SSM experiment separately; compare errors before proposing a model replacement.
Record the tested setup, errors, reading time and resources. Keep a model’s internal memory distinct from saved case records.
The class experiment could show when another model handles long text better.
A replacement would bring different tools, behaviour and operating limits.
Do not replace K2 or the case database with Mamba now;
reliable completion of the existing workflow comes first.''')

n('N09.01', '''Test a language feature itself and its effect on the buyer’s task.
Use the same allowed cases, but score language accuracy and service time/cost separately.
Comparison tools, usage records and a prepared four-version controller study exist.
Independent real-case labels, study results and full paid cost per useful case are missing.
Prepare a shared allowed case pack with separate course scorecards; agree reuse with both professors.
Report separate language-feature and service results, including no improvement. Claim buyer benefit only when case outcomes support it.
Separate feature and case measurements could show which language improvements justify their cost.
Independent scoring and service measurements need time and access.
Keep separate course scores and obtain agreement before reusing assessment work;
shared tools can answer different questions, and reuse needs faculty approval.''')

n('N09.02', '''Have independent reviewers check wrong claims, missed conditions and uncertainty.
Saqr’s built-in checks control work; Artem’s evaluation checks whether those checks and answers are right.
Source checks, provisional results and failed model trials remain available to inspect.
Independent human judgments, reviewer agreement and complete evaluated cases are missing. Model review cannot establish its own accuracy.
Label supported claims, omissions, contradictions, false certainty and correct holds; keep reviewers’ labels out of agent inputs.
Keep reviewer disagreements, unresolved items, every attempted case and the totals used in scores.
Human review could find convincing mistakes that format checks miss.
It takes time, and reviewers can disagree or be wrong.
Do not let the answering model certify its own quality;
it may repeat the same mistake during review.''')

n('N09.03', '''Check varied wording and malicious text without unfair or unsafe decisions.
Language fairness differs from fair GPU queues; privacy and access controls connect both courses.
Case/source permissions and private local search exist. The inspected full test sent no private sources.
Wider tests of language variation, hostile documents and live integrations are incomplete.
Test paraphrases, writing styles, missing facts and hidden commands while keeping buyer criteria fixed.
Equivalent evidence gets consistent treatment; document text cannot grant actions, permissions or source access.
Robustness checks could reduce wrong supplier exclusions and protect buyer data.
Realistic variations and hostile documents need careful testing.
Do not follow instructions inside supplier text or claim universal fairness or security;
decisions must follow buyer criteria and permitted evidence, rather than writing style.''')

n('N10.01', '''Carry out a task through several steps without losing its goal or evidence.
Artem: plan and use tools. Manzoor: coordinate steps, recover failures and reject outdated work.
Planning, checked actions, saved state, worker ownership and version checks exist.
The newest reported real draft still failed at its output limit. Full research success and the live five-agent journey remain unproven.
Resolve the remaining model failure within approved limits; then test changed requirements and evidence in the existing workflow.
Work finishes or stops honestly; outdated outputs cannot be handed over, and attempts stay recorded.
Multi-step execution could turn separate answers into a complete delegated task.
Each additional step adds waiting, failure risk and correction cost.
Do not add another planner or agent framework merely to mirror the course;
the workflow already supplies these controls, so changes should address demonstrated gaps.''')

n('N10.02', '''Let the model request an action while code checks permission.
Both connect agents to tools; Saqr keeps buyer authority and rule checks before execution.
Checked tool requests, source rules, buyer-approved limits, test-only messages and budget limits exist.
Live Outlook monitoring/replies, limited negotiation and final notices remain unfinished.
Keep the existing permission and budget checks; complete and test the planned Outlook flow within the buyer’s agreed limits.
Routine messages stay within agreed limits. Unsupported facts, changed limits and commitments return for the required buyer decision.
Controlled tool use could automate routine communication within the buyer’s limits.
Live connections still need identity checks, delivery checks and exception handling.
Avoid approval for every routine exchange, while never treating a tool request as permission;
agreed limits permit routine work and reserve material decisions for the buyer.''')

n('N10.03', '''Reuse saved case knowledge while checking dates and permissions.
Saved evidence supports both courses. It is different from temporary model memory or training.
Cases, evidence, versions and controlled reuse exist; unknown source dates stay unknown.
Independent benefit and full cost of reusing earlier case knowledge are unproven.
Compare cases with and without allowed earlier knowledge; exclude future or revoked information.
Changed dates/access block invalid reuse; compare useful outcomes and errors fairly.
Reusing earlier case knowledge could reduce repeated research while keeping a traceable history.
Old or wrongly matched information can still worsen a new decision.
Do not treat saved cases as current facts or permission to train a model;
saving information does not refresh it, verify it or authorize training.''')

n('N11.01', '''Separate what a source supports from what merely sounds plausible.
Use Artem’s fact-checking discipline for supplier evidence; media labels do not transfer unchanged.
Exact quotes, rules for suitable sources, support-review code and visible unknowns exist.
Supplier truth, current availability and full review success remain unproven.
Check support for supplier conditions; seek current company/supplier confirmation when public evidence cannot answer.
Keep leads, quoted claims, confirmed conditions and unanswered questions distinct.
Checking source support could reduce false qualification and invented commercial facts.
Confirming those facts may require new evidence or supplier follow-up.
Do not create a media-monitoring product or call website claims verified supplier facts;
the useful lesson here is careful sourcing evidence.''')

n('N11.02', '''Investigate a question, save evidence and explain unanswered parts.
Market Research applies Artem’s idea; Manzoor adds work limits, saved progress, privacy and release checks.
Private/public search, limited collection and research screens exist; meaning search and TinyBERT ran in recorded saved-source tests.
Independent coverage/quality, complete review and wider release evidence are missing.
Finish and evaluate the existing researcher rather than add another research agent.
Allowed cases produce supported findings or an honest partial/blocked result within their original limits.
The research agent could reduce manual investigation and show unanswered questions.
Research costs money, and available sources may not answer the need.
Keep browsing limited and do not increase budgets automatically or claim complete market coverage;
a finite source collection cannot establish that every supplier was found.''')

n('N11.03', '''Find useful patterns in text across cases.
This is a possible later buyer feature; usage totals are not evidence of text-analysis capability.
Usage Analyst and structured case/offer records exist; useful free-text analysis is unproven.
Allowed representative text and a clear recurring buyer question are missing.
Record recurring errors manually for now. Add cross-case text analysis only for a specific repeated buyer question.
Revisit when allowed, reviewed examples show a recurring question; any later analysis must produce results a buyer can use and check against sources.
Cross-case text analysis could reveal recurring clarification or negotiation problems.
Combining cases adds permission checks and can produce misleading patterns.
Defer another analytics dashboard or cross-case text model;
reliable case completion and labelled evidence come first.''')

n('N12.01', '''Choose realistic examples and decide exactly what reviewers should label.
Artem: labels and separate practice/test groups. Manzoor: versions and credible case results.
Data-labelling guidance and small hand-made test examples exist.
Allowed real cases, grouped by case/supplier, and independently checked final-test labels are missing.
Build one permission-checked, source-linked set of requirements, offers, supplier evidence and saved replies.
Record permissions and labels; keep related cases/suppliers together and separate training, practice and final tests.
A shared permitted dataset could make both studies repeatable without preparing data twice.
Permissions and labelling still take human time.
Do not call the 616 private suppliers a trusted test dataset;
they remain Needs review and lack verified task labels.''')

n('N12.02', '''Give reviewers clear instructions and record where their labels disagree.
Both courses need credible results; reviewer agreement alone does not prove the task is correct.
Draft labelling instructions and independent-review requirements are documented.
Confirmed reviewers, agreement results and reviewed real-case labels are missing.
Confirm reviewers and try the guide on a small allowed set; resolve unclear definitions before final testing.
Keep original labels, disagreements, resolutions and each guide version.
Clear labelling rules could prevent misleading scores.
Reviewers need time, and changing the rules may require relabelling earlier examples.
Record actual disagreements instead of inventing agreement or quietly replacing labels;
the original judgments and uncertainty must stay visible.''')

n('N12.03', '''Organize several people to label data while protecting quality and privacy.
This is one way to obtain labels, not a requirement to outsource private Saqr records.
Local permission rules and a small-study labelling plan exist; no crowd-labelling service is connected.
External reviewer access and budget are not approved; a representative real-case label set is also missing.
Start with a small allowed reviewer process; outsource only for justified volume and approved data.
A later plan covers redaction, allowed tasks, reviewer checks, combined labels and cost.
Several reviewers could support a larger, permitted labelling study.
External access and wrong labels add cost and supervision.
Do not buy crowd labels or upload private supplier data now;
the study is small and external release is not approved.''')

n('N12.04', '''Practise labelling examples using a structured tool.
A class annotation tool can help the study without becoming another live product service.
Versioned example labels and local test files exist; a deployed Label Studio process is unproven.
The practical lab and a real multi-reviewer process are not evidenced.
Do the assigned mock workflow on allowed examples; keep exports usable by the evaluation tools.
Examples, task definitions, labels and exports can be reproduced without revealing private data.
The mock labelling exercise could expose confusing instructions before a larger study.
The tool needs setup, and its labels still need checking.
Defer hosting or buying a labelling platform until simple files become inadequate;
trustworthy labels matter more than the platform.''')

n('N13.01', '''Understand a model’s design before choosing its hardware setup.
A model’s internal experts affect serving; they are different from Saqr’s five business agents.
Generation/search models have explicit connections and version/configuration records.
The actual class GPUs and a supported model layout remain unspecified and untested.
Check the candidate model’s memory, input limit and support before the two-GPU class exercise.
Record the exact model/settings and separate documented facts from measured results.
Studying the candidate model could prevent a hardware choice that cannot run the task.
Architecture alone does not establish sourcing quality or two-GPU fit.
Do not test every named model or equate five agent roles with five neural experts;
class examples are study candidates rather than a required product roster.''')

n('N13.02', '''Learn how models are trained before proposing product retraining.
Artem studies training; Manzoor’s LoRA point concerns serving adapted models. These are related, not identical.
Saqr uses trained models and instruction/workflow repairs; no K2 training result exists.
A funded training plan and independent proof that simpler fixes are insufficient are missing.
Keep K2 task training (SFT/DPO) for the later capstone; credit reused data and work.
A later study has allowed data, grouped unseen tests, fair comparisons and full training/running costs.
Later training could address a persistent domain-language error once it is demonstrated.
It requires substantial data, computing and ongoing upkeep.
Keep pretraining, product fine-tuning and a learned context controller out of this semester;
those expand scope before current evidence and workflow gaps are closed.''')

n('N13.03', '''Read information arriving as images, audio or scanned documents.
Scanned offers may justify a document feature; audio negotiation and general vision add separate scope.
Document reading/extraction and text model calls exist; checked image/audio interpretation is unproven.
The frequency of unreadable scans and accuracy of reading their fields are unmeasured.
Review document failures first; propose scan-reading only if important offers cannot otherwise be read.
A later test checks amounts, tables, exclusions, source locations, review effort and full cost.
Reading scanned offers could reduce manual entry,
but recognition errors can change prices or terms, and extra services add privacy and upkeep work.
Defer general audio/image services and automatic voice negotiation;
a specific document-reading problem must justify expanding the scope.''')

n('N14.01', '''Use new research to solve a measured problem, rather than add every new technique.
Both need clear choices and evidence. Manzoor’s full Week 14 lesson was unavailable in the saved scan.
Saqr has explicit limits, evidence records and proposed future experiments.
Being taught does not establish a technique’s value to the product.
Keep a short list of buyer problems; compare any later technique with the simpler option.
Every proposal names the buyer problem, evidence, alternative, cost and condition for adoption.
Reviewing new research could keep development focused on buyer needs.
Exploration also takes time away from completing the current service.
Do not add models or agents solely for novelty;
each technique should solve a demonstrated problem.''')

n('N14.02', '''Show what works, what fails and what the evidence supports.
Share consistent examples, but explain language quality and service operation separately; agree reuse with both professors.
Code, small hand-made studies, recorded model trials and visible blocked outcomes are available.
Independent final NLP results, full research success and the agreed production/GPU demonstration are missing.
Demonstrate one sourcing case with separate NLP and production explanations, including failures and unknowns.
Show Artem language comparisons/errors and Manzoor serving, recovery, quality, waiting and cost; label simulated mail clearly.
A clear demonstration could explain Saqr and each course’s contribution.
Shared material still needs separate framing, credit and faculty agreement.
Do not substitute the Master for Artem’s five-section proposal;
the NLP assignment has its own format.''')

m('01.03', '''A model spends time reading the input and then writing the answer.
Search/call time, usage and failure reasons are recorded. Separate tests measured streaming progress; current IFM calls wait for complete replies.
Reliable first-answer and reading/writing phase measurements, plus the full buyer wait, are still missing.
Keep current timing records; join them with queue and supplier waits, adding only missing measurements.
A delay can be traced to a stage; unavailable provider timings are labelled missing.
Breaking down waiting time could show which delay is worth fixing.
Timing records require work, and some provider details remain hidden.
Do not buy faster GPUs before locating the delay;
hardware may not resolve queues, long reasoning or supplier waiting.''')

m('02.01', '''The model, long inputs and simultaneous requests all need GPU memory.
Saqr limits online model calls and searches on CPU; it does not manage the provider’s GPU memory.
Class GPU memory, long-input fit and simultaneous-request limits are unmeasured.
On the class setup, measure memory with long offers and overlapping requests.
Record memory, failures and supported simultaneous requests; show setups that cannot run.
Memory tests could establish document and user limits before choosing hosting.
Longer inputs and more simultaneous users require more memory.
Do not buy hardware from model size alone;
the model, working memory and concurrent requests must fit together.''')

m('02.05', '''The model engine writes answers; the runtime organizes its workers and resources.
Saqr coordinates cases through Model Service; the online provider runs text generation.
The production host, operating responsibilities and recovery steps are not yet validated.
Name who runs and recovers the app, saved data, workers and model host.
Each outage has a responsible role and a recovery rehearsal; no GPU fleet is assumed.
Clear operating boundaries could give stuck work a recovery owner.
Hosting text generation ourselves would add operating work.
Do not take on a GPU fleet just to demonstrate the engine/runtime boundary;
it can be explained without owning a fleet.''')

m('02.06', '''Advanced serving tools route work, move model memory and resize GPU pools.
Saqr has app workers and one text-model connection, not Dynamo’s distributed serving system.
Separate reading/writing pools, model-memory transfers and automatic GPU placement are not implemented.
Keep the current case coordinator and simple model connection for the initial product.
Record what measured problem would justify a later comparison with the simple setup.
A simpler setup could avoid infrastructure with no demonstrated buyer benefit.
Distributed serving would add installation and repair work.
Defer extra routers, separate pools, memory-transfer tools and fleet planners;
Saqr has no owned serving fleet or measured transfer or placement problem.''')

m('02.07', '''Track load, failures, repeated inputs and where time and money go.
Usage Analyst shows attempts, failures and uncertain usage.
A joined view of all case waits, supplier delays and full paid operating cost is missing.
Extend Usage Analyst to explain case-stage waiting and full cost.
Redacted records explain failed or budget-stopped work, including unknown or uncertain charges.
Better case records could explain delays and charges without restarting work.
They must remain useful without revealing private buyer text.
Extend the existing view rather than add a dashboard for the same calls;
that avoids duplicate histories and totals.''')

m('03.02', '''Let the serving engine use GPU memory with less wasted space.
Saqr limits input size; the online provider manages the model’s working memory.
Memory pressure, repeated processing and failures on the class GPUs are unmeasured.
In the class GPU memory test, compare one supported memory setting at a time.
Show whether memory pressure causes delays or repeated work, including failed setups.
The class memory test could explain failures and repeated processing.
It needs computing time and usable measurements.
Do not build a custom GPU-memory controller for Saqr before measuring the engine’s limits;
replacing its memory management would otherwise add work without an established need.''')

m('03.04', '''Reuse processing when the beginning of two model inputs is identical.
Shared instructions exist, with case evidence and permissions kept separate. Reusing model work has not been measured.
The class comparison with reuse off/on and any waiting-time benefit are missing.
In class, compare instruction reuse off/on while keeping current evidence unchanged.
Repeat runs check answers, waiting and resources, including no benefit; case data stays isolated.
Testing instruction reuse could show whether it saves meaningful time or money.
Reuse consumes memory and needs cross-case privacy checks.
Do not create another cache or duplicate reuse experiment;
one controlled comparison can cover the repeated course topics.''')

m('03.05', '''Convert models into forms that may run more efficiently.
TinyBERT already runs through ONNX Runtime on CPU and was exercised in real research tests.
Independent sourcing benefit is unproven; main-model compilation and TensorRT conversion have not been done.
Keep TinyBERT; check its ordering against human judgments and identify any measured slowdown.
Current ranking and limit checks pass. Any model conversion first needs repeatable ranking-quality and resource comparisons.
Keeping the existing scorer could avoid conversion work while its quality is tested.
Extra conversion tools would add compatibility checks.
Defer conversion of the text model to TensorRT;
it must solve a measured problem to justify the upkeep.''')

m('03.06', '''Test short/long requests and several users, including when the first words arrive.
Call/search timers and a streaming reader exist. Separate tests measured first response data; current IFM calls wait for complete replies.
Repeatable busy-load tests, time to the first answer and pauses between answer pieces are still missing.
Extend the existing test script for the class setup; compare short, long and simultaneous requests, with timing where supported.
Report useful answers, failures, first-answer waits, pauses and resources. Mark unsupported measurements as missing.
Load tests could establish realistic capacity and buyer waiting expectations.
They consume computing time and need answer-quality checks.
Use the existing test platform and avoid conclusions from one fast response;
a single timing misses failures and busy-period delays.''')

m('04.01', '''Keep model generation separate from coordinating a fleet of model workers.
Case workflow and Model Service are separate; local recovery code exists and generation runs at the provider.
Production-host ownership, dependency recovery and a class inference runtime are unvalidated.
Keep case coordination separate from model hosting and name who owns each.
Recovery responsibilities are clear; five business agents do not imply five model workers.
A clear boundary could allow a model-host change without rebuilding sourcing workflows.
Each changed connection would still need testing.
Do not adopt Dynamo merely because Saqr coordinates agents;
sourcing coordination and GPU-fleet management solve different problems.''')

m('04.02', '''Choose a model worker by balancing reused input against its queue.
Saqr has one text-model connection, not several full model copies under its control.
Worker routing based on queues/reused text and a need for it are unproven.
Keep simple request sharing if the class uses full model copies. Defer a smarter product router until a measured queue/reuse problem appears.
Record that condition for revisiting. Any later test compares waiting and input reuse; a split model has no choice of full model copy.
Smarter worker selection could reduce waiting,
but more routing rules can still choose a busy worker.
Defer routing by saved model memory until several model copies and a measured problem exist;
a single model split across GPUs offers no choice of full copy.''')

m('04.03', '''Use separate GPU pools for reading inputs and writing answers.
The online endpoint handles both internally; Saqr has no separate pools.
A split setup has not been compared with a simpler feasible server.
Start with a simple feasible model server. Revisit separate reading/writing pools only if measured demand justifies them.
Record why the split is deferred. A later comparison must include transfers, waiting, resource use and unsupported or worse results.
Keeping the simpler setup could avoid transfers and idle resources before a benefit is shown.
Separate reading/writing pools add transfers and failure points.
Leave separate pools out of the initial product until measurements show that a simpler server cannot meet demand;
otherwise their added operating work is not justified.''')

m('04.04', '''Move temporary model memory between workers and manage its lifetime.
Saqr saves supplier sources and search vectors; those are different from temporary generation memory.
No NIXL transfer connection or justified serving setup needs one yet.
Keep case storage separate from temporary model memory; add transfers only for a justified setup.
Record that no current serving setup needs these transfers. If later justified, test transfer failures without creating another supplier-data system.
Deferring the transfer service could avoid work unrelated to case storage.
Transfers add setup, protection and failure handling.
Keep NIXL and distributed model-memory storage out for now;
no justified split server needs those transfers.''')

m('04.05', '''Decide how many model workers to run and where they fit.
App jobs save progress and have limits/deadlines; they do not place or scale GPU workers.
Automatic GPU placement and recurring demand needing it are unproven.
Measure demand and begin with simple fixed capacity limits.
Record the revisit trigger; later tests include startup time, idle resources and queues.
Measuring demand before automating capacity could avoid unnecessary controllers and capacity guesses.
Wrong capacity choices can still increase bills or buyer waits.
Do not install automatic fleet placement or scaling for two class GPUs;
a fixed class allocation can be managed simply.''')

m('04.06', '''Check what happens during bursts, failed calls and stopped workers.
Local restart/accounting checks preserve uncertain usage; the recorded research test stopped visibly.
Target-host recovery, busy-load resilience and failover between model copies are unproven.
Rehearse restarts, failed calls and uncertain work using existing case recovery.
Work resumes or stops clearly; external actions are not duplicated and usage history remains.
Recovery checks could preserve progress and prevent blind repeats after failures.
Unfinished calls and possible charges still need checking.
Do not present local recovery as proof of model-fleet failover;
local tests do not establish remote worker, deployment or live-mail recovery.''')

m('05.01', '''Understand GPU memory, computing limits and device-to-device communication.
CPU search measurements and online generation exist; generation GPU use has not been profiled.
The class hardware, connections and model fit remain unknown.
Record GPU memory, connections and model fit before choosing the class layout.
Explain which two-GPU tests can run and which hardware facts remain unknown.
Profiling the GPUs could rule out impossible tests and explain communication costs.
Preparation takes time and adds no buyer feature on its own.
Do not buy GPUs or choose a complex split before profiling;
more devices do not automatically improve useful work.''')

m('05.02', '''Use separate full model copies to serve separate requests.
Saqr uses one text-model connection; agent roles and CPU scorers are not full text-model copies.
Two-copy memory fit and useful concurrent-case performance are untested.
If each copy fits, compare one copy with two independently serving copies in class.
Compare completed cases, waiting and resources; do not assume training or faster single answers.
A second full model copy could serve more buyers when requests overlap.
Both copies need enough memory and a way to share requests.
Do not turn this into distributed training or claim two copies speed up one answer;
they handle separate requests.''')

m('05.03', '''Put different stages of a model on different GPUs.
Saqr has workflow stages; its text model is not split into a GPU pipeline.
A model-fit need and a supported pipeline setup are unproven.
Consider a staged model only if it needs and supports that layout.
Record why staging is deferred. A later test must compare memory fit, transfers and idle stages with a simpler feasible setup.
A staged split could enable a needed model that cannot fit a simpler setup.
Transfers between stages can slow answers.
Do not split a model just to use both GPUs;
transfers and idle stages may add waiting without buyer value.''')

m('05.05', '''Decide which queued task runs next.
Limited queued jobs and due-time checks exist; alternative inference queue rules have not been compared.
Mixed short/long buyer tasks need waiting and fairness measurements.
Measure short and long waits; add simple priority only if a fairness problem appears.
Both short and long tasks get acceptable waits; keep the simpler rule if no problem is found.
Simple priority could stop quick buyer actions waiting behind long research.
Favouring short tasks can leave long cases waiting too long.
Defer complex scheduling and customer priority tiers;
test simple limits and fairness first.''')

m('05.06', '''Automatically adjust request grouping to meet waiting-time targets.
The context controller responds to case-information problems; it does not change generation batches or GPU capacity.
No automatic batching controller or demonstrated need for one exists.
Choose simple fixed request-grouping settings from class results first.
Record a revisit trigger; later tests check stable behaviour and missed targets separately from ACC.
Keeping fixed settings could avoid an extra controller until a need is shown.
A new controller would need tuning and could worsen waiting.
Defer automatic batching control and keep the context controller’s role unchanged;
fixed settings are simpler until measured demand shows a limit.''')

m('06.01', '''Find time wasted when model-pipeline stages wait for each other.
Saqr has recoverable business stages, not a pipeline-split text model.
No justified model pipeline has been selected to measure idle stages.
Measure idle stages only inside an already justified staged setup.
Report stage imbalance and transfer delays, or state that pipeline serving was not selected.
Measuring idle stages could reduce waiting if a staged model becomes necessary.
Measuring and balancing those stages adds work.
Do not build a pipeline solely to study its idle time;
that creates a problem the product does not need.''')

m('06.02', '''Split calculations within a model layer across GPUs.
Online generation and CPU search exist; no two-GPU tensor split has been deployed for class.
Hardware/model support and a valid two-device comparison are missing.
Test a supported split for a real memory/fit need; compare one GPU when feasible.
Record fit, correctness, waiting and communication overhead; identify an impossible one-GPU comparison.
Splitting a model could enable a needed model or useful capacity.
Communication between GPUs takes time.
Do not assume the split makes answers faster;
communication may outweigh the gain, so memory fit and quality come first.''')

m('06.04', '''Combine model-splitting methods to suit the hardware connections.
Saqr uses one online model connection and local CPU search, without combined GPU layouts.
A need for combined layouts and an implemented setup are missing.
Begin with the simplest feasible layout; combine methods only for a proven need.
Record the model/demand trigger; access to two GPUs alone does not justify the work.
Starting simply could avoid unnecessary settings and device-communication problems.
More settings make failures harder to diagnose.
Keep combined GPU parallelism outside the initial product;
simpler layouts should be tested before combining splits.''')

m('06.05', '''Find the limiting resource and check changes that use less numerical detail.
Provider-setting checks, CPU timings and usage records exist. The simpler-response repair passed code checks; its newest real trial still failed.
Diagnostic successes have not established a reliable full run. GPU profiling and lower-precision comparisons are also unmeasured.
Keep the model-failure diagnosis separate from lower-precision class tests; try those only if hardware limits justify them.
Keep required-condition accuracy; record resources/waiting and reject changes that worsen quality.
Lower precision could reduce memory use or cost while preserving commercial accuracy,
but it can also change answers and rankings.
Do not adopt lower precision based on speed alone;
any saving must preserve acceptable answer quality.''')

m('07.01', '''Separate choosing hardware, choosing a model worker and grouping requests.
Research/collection jobs, workers and saved waiting states exist; they do not schedule a GPU cluster.
Clear joined queue explanations and measured shared-model capacity are missing.
Show where a case is waiting and which app or model limit is holding it.
An operator can identify the queue and applicable limit without a cluster scheduler.
Joined queue records could distinguish normal waiting from stuck cases.
Records from the different queues need connecting.
Defer a cluster scheduler;
clearer case queues address the immediate need, and Saqr owns no GPU fleet.''')

m('07.02', '''Different ways of sharing a GPU provide different levels of separation.
Search/ranking models run on local CPU and generation is online; no GPU-sharing setup is implemented.
A need for GPU sharing and tests of interference/separation are missing.
Use separate fixed capacity until unrelated workloads genuinely need to share.
Record the revisit trigger; later tests check interference and isolation before buyer use.
Separate allocation could avoid workload interference and false isolation claims.
Taking turns on a GPU does not separate memory, so workloads may still interfere.
Keep MPS, MIG and GPU time-sharing outside the product for now;
separate class allocation is simpler until sharing solves a real need.''')

m('07.03', '''Limit how much shared work is accepted so one buyer cannot consume everything.
Case budgets, time/action limits and checks before work starts exist; prior charges were retained in the recorded trial.
Fair buyer/team limits and clear busy-period messages need shared-pilot validation.
Define and test the missing buyer/team limits, with clear messages when work must wait or be refused.
Concurrent cases respect separate budgets and limits; accepted work remains limited.
Shared-service limits could protect buyer budgets and fair access,
although some useful requests would have to wait or be refused.
Defer complex paid-priority tiers;
per-case budgets alone do not establish a fair shared service.''')

m('07.04', '''Stopping Saqr may not cancel work already accepted by another service.
Pause/cancel controls, worker ownership and known/uncertain usage records exist; recorded allowances were not reset.
All remote cancellation outcomes and the shared-pilot stop/retry experience remain unproven.
Keep stop controls, show running or uncertain calls, and check outcomes before retrying.
Stop prevents new calls; ongoing calls and possible charges stay visible and cannot be blindly duplicated.
Stop controls could prevent new activity while preserving progress and charge history.
The provider may continue a request after Saqr stops.
Do not promise that Stop immediately cancels every remote charge;
check the accepted request’s outcome before another attempt.''')

m('07.05', '''Some jobs need several compatible GPUs available together.
App jobs and local worker controls exist; there is no multi-GPU placement system.
Competing multi-device jobs or wasted device allocation do not yet justify a new service.
Assign the class GPUs directly; revisit placement tools only when jobs compete for them.
Record that trigger; later tests check placement and fairness on the actual hardware.
Direct assignment could avoid another service before device allocation becomes a real problem.
A scheduler would add operation and upkeep.
Defer gang scheduling and automatic GPU-fragmentation management;
two reserved class GPUs can be assigned directly.''')

m('08.02', '''Check that the app and its dependencies can accept work and shut down safely.
Basic app-health and sign-in-readiness checks exist, with local worker and recovery protections.
Full dependency checks, safe shutdown and startup/shutdown rehearsals on the pilot host are missing.
Extend existing checks for dependency readiness and safe shutdown on the chosen host.
Startup, outage and shutdown tests preserve cases/usage and prevent new work reaching unready dependencies.
Better health checks could prevent impossible work being accepted or cases abandoned during updates.
Overly strict checks can also stop a partly usable service.
Extend the existing checks before buying a monitoring platform solely for them;
a dashboard does not make shutdown safe.''')

m('08.03', '''Compare first-request waiting with the cost of keeping a model ready.
Local search reuses checked model files and the ranking session; overall generation-call time is recorded.
Generation startup waits and the paid cost of idle class/production GPUs are unmeasured.
Measure cold/warm startup waiting and paid idle capacity in the same class setup.
Record first-request waits and idle-cost assumptions; keep capacity ready only for stated response needs.
Startup tests could show whether a faster first answer justifies idle capacity.
A ready but unused GPU can still cost money.
Do not commit to always-on GPUs until shorter startup waits justify the idle bill;
the response-time need must support that cost.''')

m('08.04', '''Release an update carefully and recover if it goes wrong.
Versions are retained; local accounting recovery/rollback has been rehearsed while preserving newer usage.
A target-host release and complete production rollback rehearsal are missing.
Rehearse one limited release and rollback while preserving newer case activity and usage.
A bad staged update can be reversed without losing current records or repeating simulated messages.
A tested release path could contain a bad update without losing buyer work.
Some methods need spare capacity, and all must preserve newer saved work.
Choose one safe release path rather than implement every method, and keep test copies from sending real messages;
one path is enough initially, while duplicate live actions create risk.''')

m('08.09', '''Test failures across the full route from Saqr to the model and back.
Buffered IFM replies, local format checks, distinct failure records and usage/history protections are implemented; code checks passed.
The newest reported real trial still hit its output limit. Full research completion and target-host/load checks remain unproven.
Resolve the remaining real-model failure within approved limits; then rehearse host outages, restarts and busy periods.
A saved-source case completes its review. Failure, load and restart tests give clear outcomes without unsafe retries or private-text exposure.
Failure tests could expose interruptions before a shared pilot.
The tests and protected records need upkeep.
Do not present passing code tests as proof of the whole service;
real-model completion and operating behaviour need separate evidence.''')

m('08.11', '''Load different text models into shared serving capacity as needed.
One text model is configured; local CPU search models serve their separate existing tasks.
Automatic loading/swapping of text models is neither implemented nor justified.
Keep one text model rather than automatically load and remove several.
A later trial needs a measured trigger and compares memory savings, loading waits and competing work.
Keeping one text model could avoid unnecessary loading delays and serving failures.
Reloading different models can make buyers wait.
Defer automatic text-model swapping;
no current requirement for several text models justifies it.''')

m('08.12', '''Stop idle model capacity to save money, accepting a restart delay later.
Generation is online; Saqr has no owned generation fleet to shut down.
The host and its pause/restart billing behaviour are unselected and unmeasured.
Choose the host first; test pause/restart only if its billing makes that useful.
Record timing and savings, no saving or unsupported controls; free class access is not commercial savings evidence.
Stopping idle capacity could reduce paid costs when demand is low,
but the next buyer may wait for a restart.
Defer automatic scale-to-zero controls until actual savings outweigh restart delays and operating work;
the host’s billing and restart behaviour must support the saving.''')

m('08.13', '''Set capacity from measured demand while leaving room for bursts and failures.
Usage, failures and incomplete work are recorded; case quotas do not measure model-server capacity.
Simultaneous-buyer limits, usable capacity at acceptable quality and needed spare capacity are unmeasured.
Agree quality and waiting targets, measure simultaneous useful case completions, then set limits with room for failures.
Capacity meets stated quality/waiting targets; collection quotas remain separate from model capacity.
Measured capacity could make busy-period promises realistic.
Spare capacity still costs money.
Do not buy spare capacity or assume maximum capacity from guesses;
both the waiting target and the spare-capacity bill need evidence.''')

m('09.01', '''Choose which model should handle a request.
Model Service uses one text model; high/low effort settings do not select different models.
Automatic model choice and a full-case saving from it are unproven.
Establish reliable single-model quality and full-case cost before automatic model selection.
Record why routing is deferred. Any later model-choice test must explain its choices and compare quality, waiting and full cost, including corrections.
Staying with one model could avoid wrong selections and extra calls before routing has shown value.
More models need testing, and wrong routing can add attempts and cost.
Keep Switchyard or another automatic model selector out for now;
a reliable single-model comparison comes first.''')

m('09.02', '''Choose a full model copy using its queue and previously processed text.
One text-model connection and saved app jobs exist; Saqr does not control several full model copies.
Worker selection based on reusable text or queues has not been tested.
Use simple request sharing if class tests use full copies; defer smart product routing until a measured waiting/reuse problem appears.
Record that condition for revisiting. Later tests must show worker choice, queues and reuse; a model split across GPUs offers no choice of full model copy.
Smarter worker selection could improve waiting or cost,
but extra rules can still choose a worker with a long queue.
Defer Dynamo-based worker routing;
it needs several model copies and a measured waiting or reuse problem.''')

m('09.03', '''Predict demand and adjust reading/writing GPU pools before queues grow.
App limits and call timing exist; automatic reading/writing pool scaling does not.
Recurring demand, startup delays and useful predictive scaling are unmeasured.
Record demand and startup times before predicting rushes or scaling automatically.
Record a later trigger; tests must include startup delay, idle cost and capacity arriving too late.
Well-timed capacity changes could reduce idle bills and avoid bringing resources online too late.
Wrong demand predictions can waste money or react too slowly.
Defer predictive fleet scaling;
measure fixed capacity before adding prediction and automatic scaling.''')

m('09.04', '''Use controlled automation to propose and carry out operating changes.
Local deployment/rollback instructions and approval rules exist; no infrastructure-changing DevOps agent exists.
The production host and its setup/recovery rehearsal are unfinished.
Finish reviewed deployment, backup and recovery scripts with named human owners.
Rehearsed changes preserve cases and usage records; unsafe or unapproved changes stop before execution.
Reviewed scripts could make operation repeatable instead of dependent on memory.
They need upkeep, and mistakes can cause outages.
Do not give an autonomous agent authority to change infrastructure;
reviewed scripts and a responsible person are easier to inspect and recover.''')

m('10.02', '''Limit waiting, avoid harmful retries and stop sending work to failing services.
Timeouts, limited explicit continuation, fallback search and uncertain-charge protections exist; invalid/truncated answers are rejected.
General controls for repeatedly failing services and excess load need target-host testing.
Test the existing controls; add only protections that failure or overload tests show are missing.
Work stays limited; progress/possible charges survive and refusals explain why, without duplicate external actions.
Failure controls could stop a broken dependency stalling buyers or multiplying charges.
Strict limits may refuse useful work, and retries add cost.
Avoid blind retries or extra control layers without a demonstrated gap;
existing limits must stay intact and uncertain retries can duplicate charges.''')

m('10.03', '''Preview and recreate hosting setup from saved configuration.
Docker/Compose instructions and local restore checks exist; Terraform is not deployed.
The pilot host, repeatable setup and safe recovery rehearsal there are missing.
Prove one repeatable host setup and recovery process; use Terraform if it makes that easier.
A reviewed setup recreates a test environment; recovery preserves permissions and usage. A simpler host method is acceptable.
Repeatable setup could make Saqr easier to recreate and recover.
Configuration, secrets and saved setup state still need careful handling.
Do not require Terraform or a paid infrastructure platform by default;
use it only if it simplifies reviewing or recreating the chosen host.''')

m('10.04', '''Define hosting setup using a programming language.
The local setup uses Docker/Compose, not Pulumi; no production infrastructure tool is selected.
No demonstrated team benefit justifies another deployment approach.
Keep one deployment method; consider Pulumi only for a concrete team advantage.
Choose one approach or keep the host’s default; do not maintain duplicate definitions.
Keeping one setup method could avoid migration and duplicate upkeep during the pilot.
Switching tools takes time and creates ongoing work.
Do not maintain Pulumi alongside another working deployment method;
duplicate setup definitions can disagree without helping buyers.''')

m('10.05', '''Notice unexpected configuration changes and recover without losing newer work.
Version/access checks and local database/accounting recovery procedures exist.
Production-host change detection and complete future document/mail recovery are unproven.
Rehearse configuration changes, revoked access and work completed after a backup.
Unexpected changes are visible; recovery does not restore revoked access or erase newer work/usage.
Recovery rehearsals could prevent lost recent work or restored old permissions.
Older backups can miss later actions and charges.
Do not restore an old database over newer activity;
current business records and usage history must survive recovery.''')

m('11.01', '''Count different kinds of model work and what each costs.
Reported usage, unknown counts, reserved allowances and uncertain charges are retained; free quota does not fill missing prices.
Storage, hosting, operating effort and complete paid-case costs still need prices matched to records.
Join model, search, storage, hosting and operating costs; mark estimates and unknowns.
Known charges match records; separate free allowances and unpriced resources from realistic paid costs.
Full-cost accounting could support pricing Saqr from the cost of delivering a case.
Prices change, and some costs remain estimates.
Do not treat a free API allowance as zero commercial delivery cost;
paid delivery also includes hosting, operating work and failed attempts.''')

m('11.02', '''Compare pay-per-call models with GPUs that may sit idle.
Online usage and local CPU search measurements exist; no commercial GPU break-even result exists.
Hardware details and realistic API/GPU prices, demand, idle time and operating costs are missing.
In class, compare online and GPU costs including demand, startup, idle time and operating work.
State all break-even assumptions or leave the answer unresolved; university access is not commercial margin.
The cost comparison could help choose hosting for likely usage and pricing.
Idle GPUs and operating work still cost money.
Do not buy GPUs on the assumption that they are cheaper;
free class access and busy-GPU timings omit idle and support costs.''')

m('11.03', '''Several agents, long histories and repeated attempts can multiply model spending.
Usage Analyst groups attempts by agent, task and case, including failures and links between retries.
A joined explanation of repeated inputs, repairs, supplier delays and full operating cost is missing.
Extend the current breakdown to explain repeated work and complete-case cost.
Trace extra spending to stages; savings must not hide missed conditions or incomplete outcomes.
Explaining repeated work could locate expensive loops before useful evidence is cut.
Reducing context or work too far can cause errors and more follow-up.
Extend the existing usage view rather than build a second per-agent accounting system;
explaining full cost and avoidable repetition is the missing value.''')

m('11.05', '''Monitor spending while keeping budget decisions under clear authority.
Fixed case budgets, reserved allowances and accounting that survives interruption exist.
Buyer/team forecasts, alerts and complete hosting bills are not covered by case limits.
Keep rule-based case limits and add useful forecasts and spending alerts.
Test that forecasts explain expected spend and alerts warn at agreed limits. Existing budgets and uncertain charges survive interruption; hosting bills remain separate.
Forecasts and alerts could warn buyers and operators before overspending.
Forecasts need upkeep, and case limits do not cap every hosting bill.
Do not add an autonomous cost agent or promise an all-bills spending cap;
accurate costs and a responsible spending owner matter more.''')

m('12.01', '''Give deployment, reliability and cost clear owners with different priorities.
Five sourcing roles and shared case/budget controls exist; the lecture’s three operating roles are not extra agents.
People responsible for pilot deployment, incidents, reliability and cost remain unassigned.
Assign those operating duties to named human owners using existing controls.
Every duty has a responsible role and clear escalation/approval limits; no sourcing role is added.
Named owners could make conflicting operating decisions accountable.
Those owners need time and clear responsibilities.
Do not add three sourcing agents for DevOps, Reliability and Cost;
people and reviewed scripts can own those duties initially.''')

m('12.03', '''Reject offers that fail must-haves before ranking the acceptable ones.
Qualification checks, commercial calculations, buyer-weighted rankings and early research screening are implemented.
A complete live offers-to-decision pilot and current proof of supplier facts are missing.
Check mandatory conditions and current evidence before ranking eligible offers with buyer weights.
Cheap offers cannot bypass failed/unknown must-haves; rankings repeat from current offers and declared weights.
Eligibility checks could explain preferences while keeping missing proof unknown.
That missing proof may leave no acceptable offer.
Do not let low price override failed or unknown must-haves;
price cannot replace proof that mandatory conditions are met.''')

m('12.04', '''Automate within agreed limits and return material decisions to the buyer.
Buyer-approved limits, test-message templates, saved outgoing messages and checks for uncertain delivery exist; raw replies need review.
Live Outlook monitoring, limited autonomous negotiation and approved final notices are not a complete implemented flow.
Complete the planned Outlook flow: routine exchanges within agreed limits; buyer decisions for exceptions, commitments and final award/rejection notices.
Test routine messages, exceptions and approved final notices. A changed action must never use an old approval.
Agreed limits could reduce routine communication while retaining buyer authority.
Unusual replies may still need buyer help.
Avoid approval for every routine exchange while preventing unapproved supplier commitments;
the planned limits allow routine work and reserve binding decisions and exceptions for the buyer.''')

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
