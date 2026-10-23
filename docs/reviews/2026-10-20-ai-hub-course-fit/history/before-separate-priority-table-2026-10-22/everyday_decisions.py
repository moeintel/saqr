"""Short everyday-language decisions; fuller reasons stay in the saved map.

These are recommendations and possible benefits, not new results or approvals.
The same eighty concepts and recommendation categories remain in use.
"""
EASY = {}

def p(key, action, help, downside, worth):
    assert key not in EASY
    EASY[key] = dict(action=action, help=help, downside=downside, worth=worth)

# Week 1
p('01.01', 'Finish one case from the buyer’s request through supplier replies to the buyer’s final decision.',
  'Less chasing suppliers and repeating work.', 'Email and unusual replies take work to handle.',
  'A buyer finishes the task with fewer manual steps and keeps control of commitments.')
p('01.02', 'Keep the existing AI; check that it does not miss important details in long documents.',
  'Fewer missed conditions in briefs and offers.', 'Someone must check realistic examples.',
  'Important details survive, or Saqr clearly says what it could not read.')
p('01.03', 'Show which part of a case makes the buyer wait.',
  'Fix the delay that matters to the buyer.', 'Add timing records; some provider details stay hidden.',
  'The measurements point to a delay you can actually fix.')
p('01.04', 'In class, test whether reusing unchanged instructions makes the AI faster.',
  'May reduce waiting or running costs.', 'Uses memory; buyer information must stay separate.',
  'It saves time or money without old facts, worse answers or cross-buyer sharing.')
p('01.05', 'Use the two class GPUs to compare ways of running Saqr’s AI.',
  'Find a suitable way to run the product.', 'Setup takes time; two GPUs may not help.',
  'The results show better answers, lower costs, or more buyers served.')
p('01.06', 'Count cases finished correctly, time taken, and how much the buyer had to help.',
  'See whether Saqr actually does useful work.', 'People must judge the finished cases.',
  'The numbers include failures and help you improve the buyer’s experience.')
p('01.07', 'Keep simple records linking each result to its AI, instructions, source data and software.',
  'Find and undo changes that made things worse.', 'Records need updating.',
  'You can repeat a result; add tracking software only if simple files become difficult.')

# Week 2
p('02.01', 'In class, try long quotes and several requests together; see what fits.',
  'Avoid failures with real buyer documents.', 'Long documents and more users need more memory.',
  'The setup handles the documents buyers need at acceptable cost and waiting.')
p('02.02', 'In class, test the AI software’s way of handling several requests together.',
  'May serve more buyers on the same equipment.', 'An individual buyer may wait longer.',
  'More useful work finishes without making individual waits unacceptable.')
p('02.03', 'In class, check whether the AI software’s memory-saving feature helps.',
  'May fit more requests on one GPU.', 'It may not help your chosen AI or documents.',
  'More real work fits without worse answers or excessive waiting.')
p('02.04', 'Repeat the instruction-reuse test with long quotes and changed supplier terms.',
  'May avoid paying to process unchanged text again.', 'Long quotes still use memory; reused instructions do not check current facts.',
  'It saves time or money and still uses the latest facts.')
p('02.05', 'Decide who fixes Saqr, its saved data and the service running the AI.',
  'A stuck case has someone responsible for fixing it.', 'Running your own AI means more work to maintain it.',
  'Each important failure has an owner and a tested recovery step.')
p('02.06', 'Leave this large AI-running setup for later; keep the simpler connection.',
  'Could manage many AI computers as Saqr grows.', 'Much more software to set up and repair.',
  'Real demand creates a problem the simpler setup cannot handle.')
p('02.07', 'Put a case’s waits, errors and charges into one readable history.',
  'Explain stuck work and unexpected costs.', 'Save records without exposing private buyer text.',
  'You can explain failures and charges, including costs you cannot yet confirm.')

# Week 3
p('03.01', 'Compare the class setup with the online AI using the same sourcing tasks.',
  'Choose how to run Saqr using real results.', 'Different models or free class access can make the comparison misleading.',
  'The choice has better answers, waiting or total cost for your buyers.')
p('03.02', 'Use the class memory test to find when requests fail or start waiting.',
  'Set sensible limits before buyers hit failures.', 'Testing takes time and needs readable measurements.',
  'It explains a failure or gives you a useful request limit.')
p('03.03', 'In class, mix quick questions with long quotes and compare the waiting.',
  'Quick buyer actions may stay responsive during research.', 'Helping short requests may slow long ones.',
  'Waiting improves without worse answers or leaving long cases stuck.')
p('03.04', 'Use the same instruction-reuse experiment; do not build a second feature.',
  'May reduce repeated AI work.', 'Uses memory and adds information-separation checks.',
  'It saves time or money without old facts, worse answers or cross-buyer sharing.')
p('03.05', 'Keep the tool that puts useful evidence first. Add speed tools only for a measured delay.',
  'Keep useful scoring without unnecessary new software.', 'More tools mean more compatibility checks.',
  'A new tool saves time or money without worse buying advice.')
p('03.06', 'In class, measure waiting with short documents, long documents and several users.',
  'Know how many buyers Saqr can realistically support.', 'Tests use computing time and need answer checks.',
  'The results show sensible limits, including slow and failed requests.')

# Week 4
p('04.01', 'Keep Saqr’s buying workflow separate from the service running the AI.',
  'Change AI providers without rebuilding the buyer features.', 'The connection still needs testing when it changes.',
  'AI changes or outages do not lose the sourcing case or its history.')
p('04.02', 'If class tests use separate full AI copies, start with simple request sharing.',
  'Could reduce waiting when several AI copies are running.', 'More routing rules can send requests to a busy computer.',
  'Several copies exist and the smarter choice clearly beats the simple one.')
p('04.03', 'Leave separate computers for reading inputs and writing answers for later.',
  'Could stop long documents delaying other buyers.', 'More computers, transfers and failures to manage.',
  'The whole service improves enough to justify the extra cost and work.')
p('04.04', 'Do not add AI-memory transfer software unless a chosen setup needs it.',
  'Could let different AI computers share processing work.', 'Extra setup, data protection and failure handling.',
  'An already justified setup needs it and it works safely.')
p('04.05', 'Do not automate adding and removing AI computers yet.',
  'Could handle busy periods with less wasted capacity.', 'Wrong guesses can increase bills or leave buyers waiting.',
  'Repeated demand cannot be handled simply and automation shows a worthwhile saving.')
p('04.06', 'Check that cases survive a failed AI request or a restart.',
  'Buyers can continue without starting again.', 'Unfinished calls and charges need careful checking.',
  'Tests preserve progress and prevent blindly repeating external actions.')

# Week 5
p('05.01', 'Check the class GPUs and what the chosen AI can run on them.',
  'Avoid choosing equipment that cannot do the job.', 'Preparation time; no new buyer feature by itself.',
  'The checks rule out bad choices or explain a useful tradeoff.')
p('05.02', 'In class, compare one AI copy with two, if each fits on one GPU.',
  'May serve more buyers at once.', 'Two copies use more memory and need request sharing.',
  'Extra completed work justifies the extra running cost and upkeep.')
p('05.03', 'Do not split the AI into stages across GPUs unless it needs that to run.',
  'Could fit an AI model too large for one device.', 'Moving work between stages can make answers slower.',
  'You need that model’s answer quality or can show a clear overall gain.')
p('05.04', 'With Manzoor, compare one AI-running program or setting at a time.',
  'Find one useful improvement for Saqr.', 'Trying every tool takes time away from buyer features.',
  'The change gives better answers, less waiting or lower total cost.')
p('05.05', 'Keep the job queue; add priority rules only if buyer waiting is a problem.',
  'Quick buyer actions need not wait behind long research.', 'Some long jobs could wait too long.',
  'The change improves waiting without unfairly delaying other work.')
p('05.06', 'Leave automatic adjustment of how many requests run together for later.',
  'Could keep waiting reasonable as demand changes.', 'Another control to tune; bad changes can worsen waiting.',
  'Simple fixed settings repeatedly fail and the automatic version clearly helps.')

# Week 6
p('06.01', 'Only study idle stages if you already need to split the AI into stages.',
  'Could reduce wasted time in that setup.', 'Extra measuring and balancing work.',
  'A necessary split has avoidable waiting that is worth fixing.')
p('06.02', 'In class, test splitting one model’s calculations across both GPUs when needed.',
  'May let a suitable AI model fit.', 'The GPUs spend time talking to each other.',
  'Better answers or more useful work justify the extra cost and setup.')
p('06.03', 'Learn this, but do not spread the AI’s internal experts across devices now.',
  'Could help run a future expert-based AI model.', 'Specialized software and device communication.',
  'A model you actually need requires it or clearly benefits from it.')
p('06.04', 'Leave combinations of model-splitting methods for later.',
  'Could run a model simpler setups cannot handle.', 'More settings and harder fault-finding.',
  'Simpler choices cannot meet a real need at acceptable cost.')
p('06.05', 'Find the slow part first; test smaller number formats only if they could help.',
  'May reduce waiting or computing cost.', 'Changing numbers can change facts and rankings.',
  'Measure delays now; keep a smaller format only if savings preserve facts and acceptable answer quality.')

# Week 7
p('07.01', 'Show where a case is waiting and which service is holding it up.',
  'Buyers can distinguish waiting from stuck work.', 'Connect records from several work queues.',
  'The status is accurate and shows what to do next.')
p('07.02', 'Do not make unrelated jobs share a GPU without a real need.',
  'Could reduce paying for unused computing time.', 'Taking turns does not separate memory; jobs can slow each other.',
  'The saving matters and sharing meets the required separation and waiting limits.')
p('07.03', 'Finish buyer and team limits, with clear messages when work must wait.',
  'One buyer cannot take everyone else’s capacity.', 'Some useful requests must wait or be refused.',
  'Busy-use tests enforce buyer limits, show waiting or refusal, and keep budgets separate.')
p('07.04', 'Let buyers stop new work and see what is still running or chargeable.',
  'More control without losing case history.', 'Stopping Saqr may not stop an accepted outside request.',
  'No new work starts and uncertain actions are checked before retrying.')
p('07.05', 'For class, assign GPUs simply; leave special placement tools for later.',
  'Could help large jobs find enough free devices.', 'Another scheduling tool to operate.',
  'Real competing jobs cannot be handled well by simple allocation.')

# Week 8
p('08.01', 'Choose one initial way to run Saqr’s AI after the class and online comparisons.',
  'A service buyers can afford and you can maintain.', 'Provider dependency, or the work of running it yourself.',
  'It meets needed answer quality, waiting, privacy and realistic paid costs.')
p('08.02', 'Check services are ready before accepting work; stop them without losing cases.',
  'Fewer abandoned cases during outages and updates.', 'Wrong checks can stop a service that could still work.',
  'Start, stop and outage tests preserve cases and usage records.')
p('08.03', 'In class, compare starting the AI from cold with keeping it ready.',
  'May shorten the buyer’s first wait.', 'Keeping it ready can cost money while unused.',
  'Faster first responses are useful enough to justify the idle cost.')
p('08.04', 'Choose one safe update method and practise returning to the previous version.',
  'A bad update need not stop every buyer.', 'Temporary extra resources and careful handling of saved work.',
  'You can recover without losing cases or sending supplier messages twice.')
p('08.05', 'Keep one main AI model for now; add model choice only for a clear problem.',
  'Could use cheaper AI for simpler tasks.', 'Wrong model choices can cause extra attempts and worse answers.',
  'Total case cost improves while answers and waiting remain acceptable.')
p('08.06', 'Keep evidence checks; try whole-answer reuse only for stable, low-risk information.',
  'Avoid doing still-valid work again.', 'Similar questions may involve different prices or access rights.',
  'It saves useful work without old facts or another buyer’s information.')
p('08.07', 'Keep working search; compare whether the extra ranking step finds better evidence.',
  'May produce a better-supported supplier shortlist.', 'Extra processing, storage and waiting.',
  'Better evidence or fewer missed conditions justify the added time and cost.')
p('08.08', 'Compare the planned Saqr versions using complete cases, buyer effort and all running costs.',
  'See whether useful sourcing can be affordable to deliver.', 'People must check cases and account for missing costs.',
  'The comparison shows what is affordable and useful, including failures and no improvement.')
p('08.09', 'Keep failure records; retest fixes when authorized and practise outages, restarts and busy periods.',
  'Fewer unexplained stuck cases.', 'Tests and records need upkeep and private-data protection.',
  'You can find a failure and recover safely; a software fix alone is not proof.')
p('08.10', 'Keep training for the later capstone; first improve the information and instructions.',
  'Could fix a repeated, specific AI mistake.', 'Needs training examples and upkeep; training does not update supplier facts.',
  'It fixes persistent mistakes better than simpler changes on unseen examples.')
p('08.11', 'Do not add automatic switching of loaded AI models now.',
  'Could save memory if several models become necessary.', 'Loading models again can make buyers wait.',
  'Several needed models waste enough memory to justify the added waiting and upkeep.')
p('08.12', 'Wait until you choose a host before adding pause-and-restart controls.',
  'May reduce bills when nobody is using Saqr.', 'Restarting can make the next buyer wait.',
  'The paid bill really falls enough to justify the wait and recovery work.')
p('08.13', 'Set realistic pilot limits and leave room for busy periods and failures.',
  'More believable buyer waiting times.', 'Spare computing capacity costs money.',
  'The limits work in ordinary and busy use at a cost you can support.')

# Week 9
p('09.01', 'Keep one main AI model; leave automatic model selection for later.',
  'Could improve specific answers or reduce their cost.', 'More models and wrong choices can mean extra attempts, cost and testing.',
  'It improves quality or full cost enough, without unacceptable waiting or errors.')
p('09.02', 'If class tests use separate full AI copies, start with simple request sharing.',
  'May avoid repeated work across several AI copies.', 'More rules can choose a computer with a long queue.',
  'It clearly improves time or cost over simple sharing.')
p('09.03', 'Measure real demand before predicting it and automatically adding AI capacity.',
  'Could reduce queues during regular busy periods.', 'Bad guesses can waste money or add capacity too late.',
  'Repeated demand defeats the simple setup and the extra system handles it economically.')
p('09.04', 'Finish simple, approved steps for updating and repairing Saqr; no extra AI agent.',
  'Less repeated manual work when updating or repairing Saqr.', 'Scripts need maintenance; mistakes can cause outages.',
  'They make the work more repeatable or less laborious without bypassing approval.')

# Week 10
p('10.01', 'Decide acceptable buyer waiting and failures before making promises to customers.',
  'Focus on delays and failures buyers care about.', 'Stronger promises need more support and spare capacity.',
  'The promises match buyer needs and what you can reliably afford to deliver.')
p('10.02', 'Keep limits on waits and retries; fix only missing failure controls.',
  'One failed service is less likely to stall everyone.', 'Strict limits may refuse useful work; retries add cost.',
  'Failures stay contained and uncertain actions are not blindly repeated.')
p('10.03', 'Keep one way to set up and restore Saqr; add a setup tool only if needed.',
  'Rebuild the service without relying on someone’s memory.', 'Setup files, secrets and saved settings need care.',
  'Keep setup repeatable now; add a tool only if it simplifies setup or recovery.')
p('10.04', 'Keep one setup tool; do not add another doing the same job.',
  'Could suit a future team’s programming skills better.', 'Switching tools takes time and creates maintenance work.',
  'A clear improvement is worth the cost of switching.')
p('10.05', 'Practise recovery without losing newer work or restoring old access permissions.',
  'Safer recovery for buyer information and actions.', 'Old backups may miss later changes and charges.',
  'Current access stays correct and later work is accounted for before reopening.')

# Week 11
p('11.01', 'Show the full cost of a sourcing case, including costs you still do not know.',
  'Price Saqr with a realistic view of costs.', 'Prices change; some costs need estimates.',
  'Paid costs and unknowns are visible; free university access is shown separately.')
p('11.02', 'Use class measurements to compare paid online AI with paying for your own GPUs.',
  'Choose a way to run Saqr that fits expected usage.', 'Unused GPUs and operating work still cost money.',
  'Realistic demand and full costs justify the chosen way of running it.')
p('11.03', 'Keep the five roles; remove repeated instructions or calls only where they are wasteful.',
  'May reduce waiting and cost per case.', 'Cutting too much can cause mistakes or more questions.',
  'The whole case costs less or finishes sooner without missing important facts.')
p('11.04', 'In class, compare one possible speed or cost improvement at a time.',
  'Avoid choosing cheaper but worse answers.', 'Fair comparisons and human checking take time.',
  'Useful results, waiting and total cost justify keeping the change.')
p('11.05', 'Keep spending rules; add clear cost estimates and alerts, not another AI agent.',
  'Buyers can see likely spend and act before overspending.', 'Estimates need upkeep; case limits do not cap every bill.',
  'The alert tells someone what action to take and shows uncertain costs honestly.')

# Week 12
p('12.01', 'Name people responsible for keeping Saqr running, reliable and affordable.',
  'Someone owns each important operating problem.', 'Those people need time and clear responsibilities.',
  'Every serious problem has a named owner and approval route.')
p('12.02', 'Keep checks that stop an old decision when requirements, quotes or evidence change.',
  'Avoid buying decisions based on superseded facts.', 'Rechecking can delay work and raise more questions.',
  'Old actions stop and the buyer can still inspect what changed.')
p('12.03', 'Keep buyer rules and checked calculations ahead of an AI’s preferred offer.',
  'Explain why an offer qualifies and scores well.', 'Missing proof may leave no acceptable offer yet.',
  'Low prices cannot override failed or unproven must-haves, and scores can be reproduced.')
p('12.04', 'Allow routine supplier messages within buyer limits; ask the buyer about important changes and commitments.',
  'Less repetitive correspondence while the buyer keeps authority.', 'Unusual replies can still require buyer help.',
  'Routine exchanges work within limits and important decisions need current buyer approval.')

# Week 13
p('13.01', 'Connect agents, Outlook, a buyer message dashboard, negotiation within limits and approved award/rejection notices.',
  'Delegate the whole sourcing task.', 'Email, unusual replies and uncertain delivery take substantial work.',
  'A permitted case finishes with traceable buyer-approved messages, acceptable buyer effort and no blind duplicate sends.')
p('13.02', 'Keep access limits in code; test that documents cannot give agents extra permission.',
  'Protect private buyer information and block unauthorized actions.', 'Stricter checks can sometimes block legitimate work.',
  'Wrong-case access and unauthorized actions are blocked; these protections are required.')
p('13.03', 'Keep original evidence and dates; check conclusions again when supplier terms change.',
  'Buyers can see what supports the recommendation.', 'Fresh checks use time and storage; AI review can still miss errors.',
  'Advice has current supporting evidence, or clearly says what is still unknown.')
p('13.04', 'Finish buyer pause, takeover and approval of final supplier messages.',
  'Delegate routine work while keeping commercial control.', 'Too many approval requests bring the work back to the buyer.',
  'Buyers can intervene and old approvals cannot authorize new commitments.')
p('13.05', 'Compare complete cases with a simpler way of doing the work.',
  'Find whether Saqr saves worthwhile buyer effort.', 'Real examples and independent checking take time.',
  'A fair comparison includes failures and buyer effort; only supported gains are claimed.')

# Week 14
p('14.01', 'Practise ordinary, busy and failed cases, including the planned two-GPU class work.',
  'Find problems before a buyer pilot.', 'Practice takes time; sample replies do not prove working email.',
  'Problems are clear and actionable; confirm Week 14 requirements with Manzoor.')
p('14.02', 'For each addition, record the buyer problem, benefit, downside and simpler alternative.',
  'Keep the product focused on useful work.', 'Update the record as you learn more.',
  'Each addition solves a real need or provides a necessary protection.')
