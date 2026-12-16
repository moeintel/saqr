import {agentGuide} from '../agents/guide-content.js';

// A presentation summary of the existing guides, current code and dated evidence.
// Full source notes remain in About; this reader grants no operating authority.
export const agentPresentation = {
  "team": {
    "summary": "Four roles share one case. Supplier Intelligence has two tools. The buyer makes the final decision.",
    "purpose": "Start with one specialist, or ask the Sourcing Lead to coordinate an agreed amount of work. Everyone uses the same requirements, sources and saved progress.",
    "built": [
      "Five specialist tools share one saved case. Lead coordination needs explicit buyer approval and fixed limits.",
      "Code checks access, versions, exact prices, usage and buyer decisions.",
      "Known offers, drawings and saved replies have development checks."
    ],
    "pending": [
      "Independent sourcing quality and reduced buyer effort are not established.",
      "The professor’s Mac, planned GPU service and university hosting still need checking.",
      "Live messages, purchases and wider experiments need separate approval."
    ],
    "next": "Check the receiving machine, then complete the separately approved independent evaluations.",
    "steps": [
      [
        "Choose the next useful work",
        "Use any specialist directly, or approve limited Lead coordination with a work limit and deadline."
      ],
      [
        "Find options, then check supplier fit",
        "Research finds evidence. Qualification checks confirmed conditions. Each tool can be used separately."
      ],
      [
        "Resolve supplier questions",
        "Prepare covered questions within agreed limits. Live sending still needs separate current approval."
      ],
      [
        "Compare supported offers",
        "Use current requirements, exact calculations and source-backed terms. Keep missing information visible."
      ]
    ]
  },
  "brief": {
    "summary": "Turns a buying need into a confirmed brief. Coordinates only the work the buyer delegates.",
    "purpose": "Save the goal first. Keep suggested requirements separate from confirmed facts. Use the same case for direct specialist work and any agreed follow-up.",
    "steps": [
      [
        "Save the buying need",
        "Keep the buyer’s words and the outcome of every selected upload."
      ],
      [
        "Prepare the brief",
        "Use permitted sources through the shared AI service, or edit facts locally. Keep source links."
      ],
      [
        "Ask what matters next",
        "Ask for a missing decision only when the next action needs it."
      ],
      [
        "Confirm the requirements",
        "Save the buyer’s confirmation against the current draft and version. The purchase budget and AI allowance stay separate."
      ],
      [
        "Choose how to continue",
        "Use a specialist directly, or approve limited coordination with work and decision limits and a deadline."
      ],
      [
        "Review the result",
        "Check the permitted action and current evidence. Continue within the original limits, ask the buyer or stop."
      ]
    ],
    "built": [
      "Proposed requirements, quantities, units, preferences and open questions linked to their sources.",
      "The buyer reviews additions, changes and removals before confirming a version. Large documents wait for every required part to succeed.",
      "Approved coordination uses current actions, complete support review and context checks. Late or outdated results are withheld."
    ],
    "pending": [
      "Accuracy on unfamiliar purchasing documents has not been independently measured.",
      "A good conversation or manually checked brief does not prove complete automatic sourcing.",
      "Another AI attempt needs current data/provider permission and enough remaining allowance."
    ],
    "next": "Review new briefs against complete originals. Measure missing requirements and corrections before claiming reliable preparation.",
    "outputs": [
      "A source-linked brief with confirmed requirements and open questions.",
      "A sourcing plan, next decisions and limited specialist assignments.",
      "A supported result, or a clear explanation of what is incomplete, blocked or waiting for the buyer."
    ]
  },
  "research": {
    "summary": "Research finds suppliers worth contacting. Check the shortlist here or open Qualification directly.",
    "purpose": "Search permitted saved cases, the private directory and saved public sources first. Check gaps only within the case’s current permissions and original limits.",
    "boundary": "A search match does not prove capability, availability or qualification. A formal handoff needs a complete current review. A sourced lead can enter Qualification with its gaps still open; the buyer confirms the conditions.",
    "method": [
      [
        "Agree the search",
        "Confirm what to examine and its fixed limits."
      ],
      [
        "Check saved sources first",
        "Check access, source dates and relevance before using evidence."
      ],
      [
        "Follow the gaps",
        "Check suitable permitted public sources within the same limits. Bulk collection needs separate approval."
      ],
      [
        "Review the whole answer",
        "Check every material statement against its exact source. A complete review can still be partial."
      ]
    ],
    "built": [
      "Word search, optional local meaning search and optional passage ranking. Default: word search only.",
      "Access is checked before search. Saving or sharing rechecks source rights and viewers. Expired, undated or unverified quotations stay historical.",
      "Money conditions stay unknown in Research and never exclude a supplier. A requested currency is not proof of a supplier price.",
      "Limited public checks and separate bulk collection keep their original permissions, limits and deadlines. Neither qualifies a supplier."
    ],
    "pending": [
      "Relevance, coverage and the benefit of meaning search or ranking lack independent evaluation.",
      "A shortlist or Partial result is not supplier qualification or an accepted handoff.",
      "Public sources and real feeds still need current rights, approved sources and remaining limits."
    ],
    "next": "Agree sources and independent labels before measuring search quality. For an open condition, check saved evidence first.",
    "loop": "When permitted new sources or supplier answers arrive, search again explicitly and repeat the affected checks. Stop or return an incomplete answer when the original limits are reached. Reopening never resets the allowance.",
    "technical": "Search methods: BM25 matches words; local vectors match meaning; RRF combines ranked lists; optional TinyBERT reranks passages. Default: BM25/off.",
    "outputs": [
      "One shortlist with each source, the checks completed and the gaps left to resolve.",
      "A result for each requirement, including missing facts.",
      "Questions for the buyer or supplier and a clear research outcome."
    ]
  },
  "qualification": {
    "summary": "Check a known supplier directly or use the same check on the Research shortlist.",
    "purpose": "Check a known supplier or the Research shortlist. Reuse the passage to show pass, fail or unknown for each must-have. Flag missing or disputed proof.",
    "built": [
      "Each finding keeps its supplier, case or offer, requirement version and required unit.",
      "Offer facts need current quotation validity and complete supporting sources. Conflicts stay Unknown; a reviewed replacement keeps the older claim as history.",
      "Money checks keep exact amounts, currency, price basis and buyer tolerance. Final checks recheck access, case limits and expiry."
    ],
    "pending": [
      "Correctness on unfamiliar supplier evidence has not been independently established.",
      "A matching excerpt, Research result or AI suggestion cannot prove complete support or waive a buyer condition.",
      "Supplier suitability, offer comparability and buyer approval remain separate decisions."
    ],
    "next": "Resolve the specific gap. A supplier can confirm its delivery date. A manufacturer or issuer must confirm authorization."
  },
  "outreach": {
    "summary": "Prepares supplier questions and reviews saved replies. Any wider exchange needs explicit buyer approval.",
    "purpose": "Keep the recipient, permitted wording, questions, deadline, message count and cost limits together. Review material changes before work resumes.",
    "boundary": "No award, contract acceptance, requirement change, signature, purchase or payment is delegated. Requests must say they are requests only and follow the buyer’s approved wording and question policy.",
    "steps": [
      [
        "Agree the conversation limits",
        "Approve the exact recipient, permitted positions and disclosures, source questions, limits and deadline."
      ],
      [
        "Check the permissions",
        "External mail and AI processing need separate current approvals. External conversations start paused."
      ],
      [
        "Use the allowed channel",
        "The default is a simulated exchange. Before any allowed send, code checks the exact message, access and original limits."
      ],
      [
        "Review the original reply",
        "Keep complete originals. Unsupported or conflicting content and attachments stay on hold."
      ],
      [
        "Recheck before continuing",
        "Material changes return to supplier and offer checks. Buyer resume is separate; uncertain sends are never resent automatically."
      ]
    ],
    "built": [
      "Drafts and saved-reply reviews keep buyer requests, conditions that must be met, charge passages and unresolved terms. Edits hide outdated assessments.",
      "Limited conversation controls and optional email adapters (SMTP/IMAP) exist in code. Test exchanges do not prove real delivery.",
      "Pause, takeover, stop and guarded recovery keep the original message, deadline, allowance and uncertain charges."
    ],
    "pending": [
      "Current AI reply review accepts only the exact saved reply awaiting review. General follow-up AI requests, wider conversation runs and sending remain blocked.",
      "Real mail-service setup, independent reply accuracy and negotiation outcomes remain unproven.",
      "A configured account or saved approval cannot release a case, message or commercial commitment."
    ],
    "next": "Keep the saved reply linked to its original source. Check real services and obtain separate limited approval before any live exchange.",
    "loop": "Further messages must stay within the original approval and follow-up limits. Pause, resume and recovery do not renew the deadline or allowance. Changed requirements return to the buyer. Never automatically resend an uncertain message.",
    "returns": [
      [
        "The discussion exceeds approval",
        "Stop or ask the buyer. Never invent a concession."
      ],
      [
        "A reply changes facts or terms",
        "Review the original and repeat the supplier and offer checks."
      ],
      [
        "Delivery is uncertain",
        "Keep the original message and charges. Never resend automatically; recovery needs proven worker exit and current permission."
      ]
    ],
    "outputs": [
      "Quotation requests, follow-ups and questions linked to their sources.",
      "Original replies, saved messages, costs and visible waiting or review state.",
      "Changed terms returned for source review and fresh supplier/offer checks."
    ],
    "method": [
      [
        "Agree the limits",
        "Confirm the recipient, wording, questions, deadline, message count and cost ceiling."
      ],
      [
        "Prepare the request",
        "Use approved positions and permitted source information. Sending is a separate controlled action."
      ],
      [
        "Review the reply",
        "Keep the original message and inspect material changes, conditions and missing terms."
      ],
      [
        "Recheck before resuming",
        "Repeat supplier and offer checks; any buyer resume is separate."
      ]
    ]
  },
  "commercial": {
    "summary": "Reads offer terms, checks supported costs and explains which offers can fairly be compared.",
    "purpose": "Compare the same confirmed buying need. Keep quantities, currency, exclusions, price conditions and validity visible. Never invent missing charges or terms.",
    "method": [
      [
        "Read the originals",
        "Keep exact terms, source documents and later revisions."
      ],
      [
        "Check the figures",
        "Calculate supported quantities, rates, fees, discounts and tax."
      ],
      [
        "Check a fair comparison",
        "Apply required conditions first. Missing currency or charging details stay unresolved."
      ],
      [
        "Review tender scoring if used",
        "Scores need buyer review, reasons and current sources. Apply the technical pass mark and agreed weighting. Blank or outdated scores stay pending; a tie for the highest score needs the buyer to choose."
      ],
      [
        "Explain the choice",
        "Show the supported result, missing terms and limits."
      ]
    ],
    "steps": [
      [
        "Keep each term with its source",
        "Separate quoted facts, interpretations, exclusions and unanswered questions."
      ],
      [
        "Check the calculations",
        "Use stated quantities, rates and charging details. Never invent a missing currency or tax basis."
      ],
      [
        "Check the required conditions",
        "Apply mandatory conditions first. Incomplete or outdated support stays visible."
      ],
      [
        "Compare equivalent terms",
        "Use supported same-currency totals and buyer preferences. Any tender scoring follows reviewed technical criteria, its pass mark and agreed weighting."
      ],
      [
        "Explain the available choice",
        "Show the evidence, limits and questions that remain before a decision."
      ]
    ],
    "built": [
      "Offer reading, saved-reply review, exact decimal calculations and supported same-currency comparisons.",
      "Reviewed product identities, price revisions and separate benchmark, quoted, negotiated, contracted and paid records. Old prices do not prove current savings.",
      "Original image/PDF reading and fixed local text-reading software (OCR) have known-source checks. Readings are advisory; original review and financial HOLD remain.",
      "Optional buyer-reviewed tender scoring applies the technical pass mark and agreed technical/commercial weighting. Blank or outdated scores stay pending."
    ],
    "pending": [
      "Independent accuracy on unfamiliar offers, drawings and replies is not established. Known examples do not prove general visual understanding.",
      "The proposed one-request / 60-second / AED 0.10 test limit is unchanged. Two-stage development checks do not meet it.",
      "The receiving/target host, MoVA image path and independent human tests on unfamiliar sources remain open. AI superiority over the non-AI comparison is unproven."
    ],
    "next": "Agree scoring, document permissions and independent reviewers. Run the separately approved unfamiliar-document pilot before the main quality study."
  }
};

const escape=value=>String(value??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#39;');
const list=rows=>'<ul>'+rows.map(text=>`<li>${escape(text)}</li>`).join('')+'</ul>';
const pairs=rows=>'<dl class="agent-guide-pairs">'+rows.map(([title,text])=>`<div><dt>${escape(title)}</dt><dd>${escape(text)}</dd></div>`).join('')+'</dl>';
const section=(id,title,body,classes='')=>`<section class="${classes}" aria-labelledby="agent-guide-${id}"><h3 id="agent-guide-${id}">${escape(title)}</h3>${body}</section>`;

function architecture(group,item,copy) {
  const titles={team:'From buying need to buyer decision',brief:'From request to confirmed next step',qualification:'From evidence to checked conditions',outreach:'From question to reviewed answer',commercial:'From offers to a fair comparison'};
  const map=group==='research'?{"title":"From buying need to supplier options","input":["The buying need","Confirmed requirements, location, timing and search limits."],"inputNote":"Saved cases / Private directory / Saved public sources","stages":[{"title":"1. Check requirements and access","frame":"check","text":"Use permitted, current evidence.","detail":"Exclude only proven mismatches. Missing or conflicting facts stay unknown."},{"branches":[{"title":"2A. Match words","text":"Find exact words, names and product codes.","tone":"words"},{"title":"2B. Match meaning","text":"Optional search for related meanings.","tone":"meaning"}]},{"title":"3. Combine the matches","text":"Bring both lists together when meaning search is enabled."},{"title":"4. Rank evidence if enabled","text":"Reorder relevant passages using the reviewed local option.","detail":"Default: word search only. Local trial settings have separate limits."},{"title":"5. Check public sources if allowed","frame":"optional","text":"After saved sources, check suitable public pages within the case’s current permission and limits.","detail":"Keep source records. Bulk collection needs separate approval.","note":"Optional · original limits · no supplier messages"},{"title":"6. Review the whole answer","text":"Check every material statement against its source.","detail":"Private supplier text and derived private names stay local."}],"output":["Supplier options, evidence and gaps","Findings, sources and unanswered questions."],"outputNote":"Ready / Partial / Blocked describes research only. Transfer to Qualification is a separate choice."}:{title:titles[group],input:item.start,output:item.result,stages:(copy.steps||item.steps.map(([,title,text])=>[title,text])).map(([title,text],index)=>({title:`${index+1}. ${title}`,text,frame:index===0?'check':group==='outreach'&&index===2?'optional':''}))};
  const stage=part=>part.branches?`<li class="agent-guide-branch-stage"><div class="agent-guide-branches" role="group" aria-label="Two local search methods">${part.branches.map(branch=>`<div class="agent-guide-branch agent-guide-branch-${branch.tone}"><h4>${escape(branch.title)}</h4><p>${escape(branch.text)}</p></div>`).join('')}</div></li>`:`<li class="agent-guide-stage${part.frame?' agent-guide-stage-'+part.frame:''}"><h4>${escape(part.title)}</h4><p>${escape(part.text)}</p>${part.detail?`<p class="agent-guide-stage-detail">${escape(part.detail)}</p>`:''}${part.note?`<p class="agent-guide-stage-note">${escape(part.note)}</p>`:''}</li>`;
  return `<section class="agent-guide-architecture" aria-labelledby="agent-guide-map-title"><header class="agent-guide-map-heading"><h3 id="agent-guide-map-title">${escape(map.title)}</h3></header><figure class="agent-guide-map" aria-labelledby="agent-guide-map-title" aria-describedby="agent-guide-map-caption"><div class="agent-guide-start"><h4>${escape(map.input[0])}</h4><p>${escape(map.input[1])}</p>${map.inputNote?`<p class="agent-guide-map-meta">${escape(map.inputNote)}</p>`:''}</div><ol class="agent-guide-stages">${map.stages.map(stage).join('')}</ol><div class="agent-guide-result"><h4>${escape(map.output[0])}</h4><p>${escape(map.output[1])}</p>${map.outputNote?`<p class="agent-guide-stage-detail">${escape(map.outputNote)}</p>`:''}</div><figcaption id="agent-guide-map-caption">Changed information repeats the affected checks.${group==='research'?' Both searches combine only when enabled; the branches do not imply parallel work.':''}</figcaption></figure></section>`;
}

export function renderProjectAgentReading(group='team') {
  if(!Object.hasOwn(agentPresentation,group))group='team';
  const item=agentGuide[group],copy=agentPresentation[group];
  return `<div class="agent-presentation-page agent-presentation-main" data-agent-reading-page="1" data-agent-presentation="${group}"><div class="project-agent-overview"><div class="project-agent-explanation">${section('purpose','What this covers',`<p>${escape(copy.purpose)}</p>`)}${section('outputs','What you get',list(copy.outputs||item.outputs))}${section('authority','The buyer decides',`<p>${escape(copy.boundary||item.boundary)}</p>`,'agent-guide-authority')}${section('method','How it works',pairs(copy.method||item.method))}</div>${architecture(group,item,copy)}</div></div>
  <div class="agent-presentation-page agent-presentation-detail" data-agent-reading-page="2"><header class="agent-presentation-detail-heading"><p class="agent-guide-eyebrow">${escape(item.title)} / current build and remaining work</p><h3 id="agent-guide-status">Built and still open</h3><p>Evidence reviewed 16 December 2026. Test dates and their limits are shown below.</p></header><div class="agent-presentation-status"><section aria-labelledby="agent-presentation-built"><h4 id="agent-presentation-built">Built</h4>${list(copy.built)}</section><section aria-labelledby="agent-presentation-open"><h4 id="agent-presentation-open">Still open</h4>${list(copy.pending)}<div class="agent-presentation-next"><h4>Next step</h4><p>${escape(copy.next)}</p></div></section></div><div class="agent-presentation-notes">${section('return-title','When things change',`<p>${escape(copy.loop||item.loop)}</p>`)}${section('questions','If an answer is missing',pairs(copy.returns||item.returns))}${section('example','Example',`<p>${escape(item.example)}</p>`)}</div>${copy.technical?`<p class="agent-presentation-terms">${escape(copy.technical)}</p>`:''}<section class="agent-presentation-shared" aria-labelledby="agent-presentation-support"><h3 id="agent-presentation-support">What all four roles share</h3><div><section><h4>One saved case</h4><p>Requirements, originals, earlier versions and open work stay together. Access is checked again before reuse.</p></section><section><h4>Shared AI service</h4><p>Model Service handles AI requests. Code checks rights, costs, calculations and actions. External processing needs current permission.</p></section><section><h4>When information changes</h4><p>The context controller (ACC) can refresh, find support, ask questions, refer or stop. Actions still need permission; not every path uses ACC.</p></section></div></section><footer class="agent-presentation-evidence"><p><strong>Evidence:</strong> 10 December Linux run: 5,668 application and 1,645 interface tests passed; two known skips. The separate 8 December images passed 107 text-reading checks (OCR). These are software checks; sourcing quality remains unproven.</p><p><strong>Master checklist: 14 Done / 8 Remaining.</strong> Local passes do not prove independent accuracy, target-machine readiness or faculty acceptance.</p><nav aria-label="Supporting evidence"><a href="#view=projects&amp;project=software-review">Software Review</a><a href="#view=projects&amp;project=software-review&amp;topic=journey">Refactor Journey</a><a href="#view=projects&amp;project=software-review&amp;topic=handoff">Handoff &amp; demo</a><a href="/?view=about&amp;section=agents&amp;agent=${group}&amp;mode=explanation">Complete technical notes</a></nav></footer></div>`;
}
