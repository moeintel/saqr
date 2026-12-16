from pathlib import Path
from html import escape as h
from urllib.parse import urlparse, unquote, quote
import argparse, hashlib, json
from checklist import complete_current_checklist
from check_alignment import verified_references

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OUT=ROOT/'web/src/software-review'
CONTENT=json.loads((HERE/'content.json').read_text())
PAYLOAD=CONTENT['payload'];D=PAYLOAD['data'];CTX=PAYLOAD['context'];ROLE=PAYLOAD['roles'];GROUPS=D['groups'];ROWS={r['number']:r for r in D['rows']};DEF=D['verdict_definitions'];MAIN=D['remote_main'];constants=CONTENT['presentation']
CURRENT=json.loads((ROOT/PAYLOAD['current_status_path']).read_text());PAYLOAD['currentStatus']=CURRENT
SOURCE_AUDIT=json.loads((OUT/'evidence/alignment-audit.json').read_text())
SOURCE_AUDIT['references']=verified_references(SOURCE_AUDIT)
STATUS_HREF='/api/documentation/'+PAYLOAD['current_status_path'].removesuffix('status.json')+'index.html'
RECONCILIATION_PATH=CURRENT['all_tab_reconciliation']['path']
RECONCILIATION=json.loads((ROOT/RECONCILIATION_PATH).read_text())
RECONCILIATION_HREF='/api/documentation/'+RECONCILIATION_PATH
PACKAGE_HREF='/api/documentation/docs/exports/fall-2026-status-'+CURRENT['edition'].removeprefix('software-status-')+'/saqr-proposal-and-current-status.zip'
RECEIPT_HREF='/'+CURRENT['current_sprint']['comparison_receipt'].removeprefix('web/')
assert sorted(ROWS)==list(range(1,33))
assert all(len(r['source_record']['locked_exact_cells'])==6 for r in D['rows'])
assert hashlib.sha256(json.dumps([r['source_record']['locked_exact_cells']for r in D['rows']],ensure_ascii=False).encode()).hexdigest()==CONTENT['protected_locked_cells_sha256']
def ul(xs,presence=False):
 parts=[]
 for x in xs:
  if presence and ': ' in x:
   name,value=x.split(': ',1);parts.append('<li>'+h(name)+': <strong>'+h(value)+'</strong></li>')
  else:parts.append('<li>'+h(x)+'</li>')
 return '<ul>'+''.join(parts)+'</ul>'
def stamp(kind):return '<span class="stamp '+h(kind)+'" title="'+h(DEF[kind]['description'])+'">'+h(DEF[kind]['label'])+'</span>'
def sprint_checklist():
 s=CURRENT['current_sprint']
 done=s['current_done']
 assert 1<=len(done)<=4 and all(isinstance(x,str) and x.strip() for x in done),'A compact current summary is required; historical notes are not the visible current summary'
 comparison=s['current_comparison_summary']
 assert isinstance(comparison,str) and comparison.strip(),'A readable current comparison summary is required'
 history=''
 if 'current_done' in s:
  history='<details class="source-disclosure"><summary>Complete sprint checks and development history</summary>'+ul(s['done'])+'<p class="small">'+h(s.get('comparison_summary',''))+'</p></details>'
 return '<section class="article-section decision-summary" data-sprint="'+h(s['id'])+'"><div class="section-meta">'+h(CURRENT['date_label'])+' · '+h(s['status'])+'</div><h2>'+h(s.get('title','Priority 1 · Offers and replies'))+'</h2><div class="consequence-grid"><div><h3>Done</h3>'+ul(done)+'</div><div><h3>Remaining</h3>'+ul(s['remaining'])+'</div></div><p class="small">'+h(comparison)+'</p>'+history+'<details class="source-disclosure"><summary>Exact remaining quality limits</summary>'+ul(CURRENT.get('known_development_limits',[]))+'</details><div class="evidence-nav"><a href="'+h('/'+s['comparison_receipt'].removeprefix('web/'))+'">Sprint checks and exact limits ↗</a><a href="'+h(RECONCILIATION_HREF)+'">All-tab reconciliation · 12 findings ↗</a><a href="#decision-20">Offer detail →</a><a href="#decision-17">Reply detail →</a></div></section>'

def link(value):
 u=urlparse(value)
 if u.fragment.startswith('decision-'):return '#'+u.fragment
 name=Path(unquote(u.path)).name
 return '../evidence/'+name if (ROOT/'evidence'/name).is_file() else value

def refs(row):
 out=[];seen=set()
 for ref in row.get('current_proposal_evidence',[]):
  assert hashlib.sha256((ROOT/ref['path']).read_bytes()).hexdigest()==ref['sha256']
  assert (ROOT/ref['path']).read_text().splitlines()[ref['line']-1]==ref['expected_line']
  out.append('<li><a href="/api/documentation/'+h(ref['path'])+'"><strong>Current v0.12 proposal · line '+str(ref['line'])+'</strong><span>'+h(ref['expected_line'])+'</span></a></li>')
 for kind,key in [('Code','code'),('Proposal','proposal')]:
  for r in [ref for ref in SOURCE_AUDIT['references'] if ref['row']==row['number'] and ref['kind']==key]:
   ident=(r['path'],r.get('line'))
   if ident in seen:continue
   seen.add(ident)
   label='<strong>'+('5 December proposal' if kind=='Proposal' else kind)+' · line '+str(r['line'])+'</strong><span>'+h(r['path'])+'</span>'
   if r.get('verified_blob_commit'):
    url='https://github.com/moeintel/saqr/blob/'+r['verified_blob_commit']+'/'+r['path']+'#L'+str(r['line'])
    out.append('<li><a target="_blank" rel="noopener" href="'+h(url)+'">'+label+' ↗</a></li>')
   else:out.append('<li>'+label+'<small>Current file hash and exact line recorded in source check.</small></li>')
 add=row['source_record'].get('proposal_addendum_path')
 if add:out.append('<li><a href="https://github.com/moeintel/saqr/blob/'+MAIN+'/'+h(add)+'" target="_blank" rel="noopener">Adopted 3 December status successor ↗</a></li>')
 return '<ul class="source-links">'+''.join(out)+'</ul>'

def original_source(row):
 r=row['source_record'];labels=['Decision number','Decision','Original position','Locked components','Original locked status','Business purpose']
 return '<details class="source-disclosure"><summary>Exact original locked table · six cells</summary><dl class="original-cells">'+''.join('<dt>'+label+'</dt><dd data-original-cell="'+str(i)+'">'+h(value)+'</dd>' for i,(label,value)in enumerate(zip(labels,r['locked_exact_cells'])))+'</dl></details><details class="source-disclosure"><summary>Preserved decision-source snapshot · earlier wording</summary><dl class="original-cells"><dt>Locked components</dt><dd>'+h(r['locked_component'])+'</dd><dt>Code wording at the preserved snapshot</dt><dd>'+h(r['current_code_presence'])+'</dd><dt>Proposal wording at the preserved snapshot</dt><dd>'+h(r['current_proposal_presence'])+'</dd></dl>'+('<p class="small">Dated scope record: '+h(r['accepted_scope_evidence']['exact_line'])+'</p>'if r.get('accepted_scope_evidence')else '')+'</details>'

def decision(row):
 n=row['number'];g=next(g for g in GROUPS if g['id']==row['group']);p='d'+str(n)
 header='<header class="article-head"><p class="breadcrumb"><a href="#overview">Docs</a><span>›</span><a href="#decision-'+str(g['rows'][0])+'">'+h(constants['SHORT'][GROUPS.index(g)])+'</a><span>›</span><span>'+f'{n:02d}'+'</span></p><h1>'+h(row['capability'])+'</h1><div class="article-meta">'+stamp(row['verdict'])+'<span>Decision '+f'{n:02d}'+' of 32</span></div><p class="purpose" id="'+p+'-purpose"><strong>Business objective.</strong> '+h(g['objective'])+'</p></header>'
 summary='<section class="article-section decision-summary" id="'+p+'-summary"><h2>What matters now</h2><div class="consequence-grid"><div id="'+p+'-difference"><h3>Missing or different from locked</h3><p data-field="difference">'+h(row['difference'])+'</p></div><div id="'+p+'-impact"><h3>Business impact</h3><p data-field="impact">'+h(row['impact'])+'</p></div></div><div id="'+p+'-plan" class="priority-action"><h3 class="field-label">Exact plan / next action</h3><div class="plan-callout" data-field="plan"><h3>'+h(row['plan']['title'])+'</h3><p>'+h(row['plan']['action'])+'</p></div></div></section>'
 comparison='<section class="article-section" id="'+p+'-comparison"><h2>Locked, code and proposal</h2><p class="small">Current component descriptions and exact limits are separate from the dated source links below. <a href="'+h(RECEIPT_HREF)+'">Read the dated source recheck →</a>. The original 5 December snapshot is preserved. <a href="/src/software-review/evidence/supplier-intelligence-alignment.json">Supplier shortlist source checks</a>.</p><table class="source-comparison"><tbody><tr id="'+p+'-locked"><th scope="row">Locked approach</th><td data-field="locked">'+ul(row['locked_bullets'])+'</td></tr><tr id="'+p+'-code"><th scope="row">Current codebase</th><td data-field="code">'+ul(row['code_bullets'],True)+'</td></tr><tr id="'+p+'-proposal"><th scope="row">Current proposal</th><td data-field="proposal">'+ul(row['proposal_bullets'],True)+'</td></tr></tbody></table></section>'
 sources='<section class="article-section" id="'+p+'-sources"><h2>Evidence and original wording</h2><p class="small">Original decision-source snapshot checked against fetched main '+MAIN[:8]+' and adopted proposal/status on 5 December. The original snapshot remains preserved. The references below use the separately reviewed current file hashes and exact lines; GitHub links are supplied only for hash-verified committed blobs. Current repairs and full-project gaps are in <a href="#project">Full project &amp; deployment</a>; their verification is recorded separately. Core feature trials and the earlier activation remain dated 3 December. <a href="/src/software-review/evidence/source-audit.json">Read this source audit →</a> · <a href="/src/software-review/evidence/tab-verification.json">5 December tab checks →</a></p>'+original_source(row)+refs(row)+'<details class="source-disclosure"><summary>What this verdict establishes</summary><p>'+h(DEF[row['verdict']]['description'])+'</p></details></section>'
 pagination='<nav class="topic-pagination" aria-label="Adjacent documentation topics"><button data-previous><span>← Previous</span><strong></strong></button><button data-next><span>Next →</span><strong></strong></button></nav>'
 return '<article class="doc-page decision-doc" id="decision-'+str(n)+'" data-page="decision-'+str(n)+'" data-id="'+str(n)+'" hidden>'+header+summary+comparison+sources+pagination+'</article>'

def overview():
 roles='<div class="role-grid">'+''.join('<section class="role"><h3>'+h(ROLE['labels'][k])+'</h3><p>'+h(constants['ROLE_PURPOSE'][k])+'</p></section>'for k in ['lead','supplier_intelligence','commercial_intelligence','supplier_engagement'])+'</div>'
 principles='<div class="principle-grid">'+''.join('<div><h3>'+h(name)+'</h3><p>'+h(copy)+'</p></div>'for name,copy in constants['PRINCIPLES'])+'</div>'
 topics=''.join('<a class="feature-link" href="#decision-'+str(g['rows'][0])+'"><strong>'+h(g['label'])+' <span>↗</span></strong><p>'+h(g['objective'])+'</p></a>'for g in GROUPS)
 proofs=''.join('<div><span>'+h(p['label'])+'</span><strong>'+h(p['value'])+'</strong><p>'+h(p['note'])+'</p></div>'for p in CTX['proofs'])
 ledger='<p class="small">Dated activation statement · 3 December</p><p data-context="headline">'+h(CTX['headline']).replace('\n','\n<br>')+'</p><table class="source-comparison"><tbody>'+''.join('<tr data-context="ledger"><th scope="row">'+h(x['label'])+'</th><td>'+h(x['status'])+'</td></tr>'for x in CTX['ledger'])+'</tbody></table>'
 recorded='<details class="source-disclosure recorded-details"><summary>Recorded tests and saved-work preservation · 3 December</summary><div><p data-context="hero">'+h(CTX['hero'])+'</p>'+ledger+'<div class="proofs">'+proofs+'</div>'+''.join('<p class="small" data-context="notice">'+h(t)+'</p>'for t in CTX['notices'])+'</div></details>'
 priorities='<div class="submission-shortcuts">'+''.join('<a href="#remaining-'+str(i)+'"><span>'+f'{i:02d}'+'</span><strong>'+h(x['title'])+'</strong><small>'+h(x['stamp'])+'</small></a>'for i,x in enumerate(CTX['actions'],1))+'</div>'
 return '<article class="doc-page" id="overview" data-page="overview"><header class="article-head"><p class="breadcrumb"><a href="#overview">Docs</a><span>›</span><span>Understand Saqr</span></p><h1>Understand Saqr</h1><p class="article-lead">A buyer-controlled workspace for a supported buying decision.</p><p>Saqr keeps the buying need, suppliers, source evidence and checked offers in one durable case. Specialist capabilities help prepare the work; the buyer retains final commercial authority.</p></header>'+sprint_checklist()+'<p class="small">Native tab · 5 December · <a href="/src/software-review/evidence/tab-verification.json">Read the separate integration checks →</a>. The core implementation evidence below keeps its original dates.</p><p class="small">The current implementation sprint starts from merged main <code>'+h(CURRENT['source_base_main'][:8])+'</code>; exact changed-source, merge and activation checks are recorded separately. All 192 locked cells, original proposal/PDF and frozen methods remain preserved. Project proposal and Saqr Agents explain the current software, buyer restrictions and all seven remaining project groups. <a href="/src/software-review/evidence/alignment-audit.json">Read the dated source audit →</a>. Historical evidence and remaining submission gates retain their dates and limits.</p><p class="purpose-note">This review explains the locked choices and remaining work. It does not establish that AI adds reliable buying value. <a href="#purpose">Original objective and evidence limits →</a></p><section class="article-section" id="overview-proof"><h2>Current position</h2><dl class="status-definitions"><dt>Built</dt><dd>'+h(CURRENT.get('software_summary',CURRENT['verification']))+'</dd><dt>Recorded local setup</dt><dd>Finite supplier conversations and price-trend analysis remain restricted in the recorded buyer setup. Ordinary saved chat is a separate path.</dd><dt>Still unproven</dt><dd>Offer/reply accuracy, real supplier outcomes and buying benefit remain unproven.</dd></dl><p class="small">Current source, native findings, merge and activation are recorded in the current status and its exact receipt. Earlier counts and preservation figures below remain dated 3 December records.</p>'+recorded+'</section><section class="article-section" id="overview-next"><h2>Before submission · read first</h2>'+priorities+'<p class="small">Review the exact local demo scope, test the receiving machine and disclose the remaining evidence gaps. The current source update does not establish independent accuracy, real supplier qualification or faculty acceptance.</p></section><section class="article-section" id="overview-purpose"><h2>Five business purposes</h2><div class="features">'+topics+'</div></section><section class="article-section" id="overview-roles"><h2>Four roles, five capabilities</h2>'+roles+'<p class="small"><strong>Why four roles but five capabilities?</strong> Supplier Intelligence owns Research and Qualification as separate, independently usable tools. The other three are Brief, Supplier Engagement and Commercial Analysis. Lead coordination is separate bounded case management.</p><div class="note-callout">The capabilities can be used independently. This guide does not imply a mandatory sequence, concurrent execution or five separate model servers.</div></section><section class="article-section" id="overview-controls"><h2>How the case stays controlled</h2>'+principles+'</section>'+boundaries()+'</article>'

def boundaries():return '<section class="article-section source-boundary" id="boundaries"><h2>Evidence boundary</h2>'+''.join('<p class="small" data-context="footer">'+h(t)+'</p>'for t in CTX['footer'])+'<div class="evidence-nav">'+''.join('<a href="'+h(link(x['href']))+'">'+h(x['text'])+'</a>'for x in CTX['links'])+'<a href="/src/software-review/evidence/alignment-audit.json">Dated exact-source review ↗</a><a href="/src/software-review/evidence/source-audit.json">Original 5 December source audit ↗</a><a href="/src/software-review/evidence/review-data.json">Complete comparison source ↗</a></div></section>'

def remaining():
 actions=''
 for i,x in enumerate(CTX['actions'],1):actions+='<section class="article-section action" id="remaining-'+str(i)+'" data-context="action"><div class="section-meta">'+h(x['stamp'])+'</div><h2>'+h(x['title'])+'</h2><p>'+h(x['text'])+'</p><div class="evidence-nav">'+''.join('<a href="'+h(link(v['href']))+'">'+h(v['text'])+'</a>'for v in x['links'])+'</div></section>'
 return '<article class="doc-page" id="remaining" data-page="remaining" hidden><header class="article-head"><p class="breadcrumb"><a href="#overview">Docs</a><span>›</span><span>Before submission</span></p><h1>What still needs doing</h1><p class="article-lead">The exact plan, with the software and evidence limits preserved.</p></header>'+actions+'<section class="article-section" id="remaining-limits"><h2>Limits to disclose</h2>'+ul(CTX['limits'])+'</section><section class="article-section" id="remaining-verdicts"><h2>What every verdict means</h2>'+''.join('<div class="verdict-definition">'+stamp(k)+'<p>'+h(v['description'])+'</p></div>'for k,v in DEF.items())+'</section>'+boundaries().replace('id="boundaries"','id="remaining-boundaries"')+'</article>'

def glossary():return '<article class="doc-page" id="glossary" data-page="glossary" hidden><header class="article-head"><p class="breadcrumb"><a href="#overview">Docs</a><span>›</span><span>Plain-language terms</span></p><h1>Understand the terms</h1><p class="article-lead">Short explanations linked to the exact numbered decisions.</p></header>'+''.join('<section class="article-section term" id="term-'+str(i)+'"><h2>'+h(t['term'])+'</h2><p>'+h(t['meaning'])+'</p><p><strong>In Saqr:</strong> '+h(t['here'])+'</p><div class="evidence-nav"><a href="#decision-'+str(t['decision'])+'">Read decision '+str(t['decision'])+' →</a>'+('<a href="'+h(t['source'])+'" target="_blank" rel="noopener">Official reference ↗</a>'if t.get('source')else '')+'</div></section>'for i,t in enumerate(PAYLOAD['terms']))+'</article>'


def purpose():
 p=PAYLOAD['originalIntent']
 stages=''.join('<tr><th scope="row">'+h(x['stage'])+'<strong>'+str(x['documents'])+' documents</strong></th><td><p>'+h(x['scope'])+'</p><p class="small">'+h(x['evidence'])+'</p></td></tr>'for x in p['requested_stages'])
 gates=''.join('<tr><th scope="row">'+h(x['gate'])+'</th><td>'+h(x['pilot'])+'</td><td>'+h(x['main'])+'</td></tr>'for x in p['proposed_gates'])
 return '<article class="doc-page" id="purpose" data-page="purpose" hidden><header class="article-head"><p class="breadcrumb">Software review<span>›</span>Purpose &amp; evidence</p><h1>What this review is for</h1><p class="article-lead">Understand Saqr, compare the locked choices and identify the remaining work.</p><p>This is a dated implementation and submission review. The 32 decisions retain their original locked wording, current-code evidence, proposal position, difference, business impact and exact plan. It is not a replacement proposal, a live runtime monitor or a completed research result.</p></header><section class="article-section" id="purpose-original"><h2>The original quotation question</h2><p><strong>'+h(p['objective'])+'</strong></p><p>The reviewed engineering records do not yet demonstrate that advantage. Repairs and accepted drafts are useful software evidence; independent correctness, completeness and buying benefit remain unproven.</p><table class="source-comparison intent-stages"><tbody>'+stages+'</tbody></table></section><section class="article-section" id="purpose-measure"><h2>What must be measured</h2>'+ul(p['measure'])+'<p>References and scoring must be fixed before execution. Score precision and recall from source-anchored facts; calculate F1 per quotation, then average quotations equally. Count delivery failures separately, preserve critical omissions and unsupported claims, and leave raw accuracy unmeasurable when rejected bodies were not retained.</p></section><section class="article-section" id="purpose-boundaries"><h2>Keep these distinctions</h2>'+ul(p['boundaries'])+'<details class="source-disclosure"><summary>Original proposed product gates · not a claim of approval or results</summary><div class="gate-scroll" tabindex="0"><table class="product-gates"><thead><tr><th>Gate</th><th>Six-document pilot</th><th>Sixty-document main evaluation</th></tr></thead><tbody>'+gates+'</tbody></table></div><p>'+h(p['threshold_status'])+'</p><p>Predeclare document/format coverage, supplier/template grouping and the paired confidence-interval method. Keep development, pilot and main sets separate. Do not tune on evaluation data, replace difficult cases or run until a favourable result appears. Every gate must be reported as pass, fail or unmeasurable; unknown usage cannot support a resource pass.</p></details></section><section class="article-section" id="purpose-authority"><h2>Architecture and operating authority</h2><p>One durable sourcing case, four roles with five independently usable capabilities, the shared Model Service and ACC, deterministic commercial/source controls and final buyer authority remain binding. This read-only tab starts no model, collection, supplier or purchasing work.</p><p>The adopted v0.10 manuscript, preserved 3 December status and current implementation companion have different dated roles. The original locked source and frozen academic protocols remain exact. Faculty acceptance and receiving-machine readiness remain unconfirmed.</p><div class="evidence-nav"><a href="/src/software-review/evidence/source-audit.json" target="_blank" rel="noopener">Source audit ↗</a><a href="#remaining">Exact remaining actions →</a></div></section></article>'


def all_tab_reconciliation(record):
 expected=('T1','T2','T3','T4','T5','T6','S1','S2','S3','G1','G2','G3')
 assert tuple(item['id'] for item in record['findings'])==expected,'The maintained reconciliation must contain all twelve adopted findings exactly once'
 rows=[]
 for item in record['findings']:
  current=''.join('<li><code>'+h(ref['path'])+':'+h(str(ref['line']))+'</code><br><span class="small">File SHA-256: <code>'+h(ref['file_sha256'])+'</code></span></li>' for ref in item['current_source_anchors'])
  earlier=''
  links=item['original_source_links']
  assert [entry['observation_index'] for entry in links]==list(range(len(item['original_observation_anchors']))),'Every recorded observation needs its separate link classification'
  for index,ref in enumerate(item['original_observation_anchors']):
   proof=links[index]
   recorded=hashlib.sha256(json.dumps(ref,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
   assert proof['finding_id']==item['id'] and proof['original_observation_sha256']==recorded,'Recorded source observation changed after link verification'
   if proof['status']=='verified_committed_blob':
    assert proof['file_sha256']==ref['observed_file_sha256'] and proof['line_sha256']==ref['observed_line_sha256']
    assert proof['commit']==ref['observed_at_base_main'] and proof['line']==ref['line']
    assert proof['original_path']==ref['path']
    assert proof['canonical_path']==ref['path'] if proof['link_resolution']=='as_recorded' else proof['link_resolution']=='verified_canonical_alias'
    href='https://github.com/moeintel/saqr/blob/'+proof['commit']+'/'+quote(proof['canonical_path'],safe='/')+'#L'+str(proof['line'])
    earlier+='<li><a href="'+h(href)+'" target="_blank" rel="noopener">Earlier verified source: '+h(proof['canonical_path'])+':'+h(str(proof['line']))+' · '+h(proof['commit'][:8])+' ↗</a></li>'
   else:
    assert proof['status']=='uncommitted_working_copy'
    assert proof['recorded_file_sha256']==ref['observed_file_sha256'] and proof['recorded_line_sha256']==ref['observed_line_sha256']
    earlier+='<li>Working-copy observation: <code>'+h(ref['path'])+':'+h(str(ref['line']))+'</code> · recorded base <code>'+h(proof['recorded_base_main'][:8])+'</code><br><span class="small">Recorded file SHA-256: <code>'+h(proof['recorded_file_sha256'])+'</code>. No committed-source link is claimed.</span></li>'
  sources='<details class="source-disclosure"><summary>Recorded supporting sources</summary><p class="small">Current source references are recorded with exact file hashes. Only separately verified committed blobs are linked. Working-copy observations retain their recorded base and hashes without a commit link. Earlier evidence does not certify the current revision.</p><ul>'+current+earlier+'</ul><a href="'+h(RECONCILIATION_HREF)+'">Complete maintained source record ↗</a></details>'
  rows.append('<tr data-reconciliation-finding="'+h(item['id'])+'"><th scope="row">'+h(item['id'])+' · '+h(item['title'])+sources+'</th><td>'+h(item['difference_from_locked_or_current_presentation'])+'</td><td>'+h(item['business_impact'])+'</td><td>'+h(item['bounded_resolution'])+'<p class="small">Application: '+h(item['application'])+' · Final-main verification: '+h(item['final_main_verification'])+'</p></td></tr>')
 return '<section class="article-section" id="project-reconciliation"><h2>Master reconciliation · all 12 findings</h2><p>This table is derived from the maintained all-tab source record. It supports the single master checklist; it is not another plan. Status and verification retain the scope recorded for each finding.</p><div class="gate-scroll" tabindex="0"><table class="source-comparison project-table"><thead><tr><th scope="col">Tab / item</th><th scope="col">Confirmed difference</th><th scope="col">Business impact</th><th scope="col">Correction / remaining action</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table></div><p class="small"><a href="'+h(RECONCILIATION_HREF)+'">Read the complete maintained reconciliation and exact sources ↗</a></p></section>'


def full_project():
 status=CURRENT
 repair_rows=''.join('<tr><th scope="row">'+h(x['id'])+' · '+h(x.get('verdict_label','SOURCE FIXED'))+'<br>'+h(x['title'])+'</th><td>'+h(x['behavior'])+'</td><td>'+h(x['remaining'])+'</td></tr>' for x in status['repairs'])
 areas=''.join('<tr><th scope="row">'+h(x['area'])+'</th><td>'+h(x['status'].replace('_',' '))+'</td><td>'+h(x['limit'])+'</td></tr>' for x in status['delivery_areas'])
 missing=''.join('<section class="article-section" id="project-'+h(x['id'].lower())+'"><div class="section-meta">OPEN · '+h(x['id'])+'</div><h2>'+h(x['title'])+'</h2><h3>What is missing</h3><p>'+h(x['missing'])+'</p><h3>Business impact</h3><p>'+h(x['impact'])+'</p><div class="priority-action"><h3>Exact next action</h3><p>'+h(x['next_action'])+'</p></div></section>' for x in status['remaining_groups'])
 return '<article class="doc-page" id="project" data-page="project" hidden><header class="article-head"><p class="breadcrumb"><a href="#overview">Docs</a><span>›</span>Full project</p><h1>Full project &amp; deployment</h1><p><a href="'+h(RECONCILIATION_HREF)+'">Read the maintained all-tab reconciliation: 12 findings, sources, differences, impacts and resolutions ↗</a></p><p class="article-lead">Source repairs and seven remaining groups. The locked architecture stays unchanged.</p><p>This includes CPU hosting, GPU serving, operations and both academic studies, even where work is unfinished. A source repair is separate from exact-image, target-host or independent-quality acceptance.</p></header>'+sprint_checklist()+complete_current_checklist(status)+all_tab_reconciliation(RECONCILIATION)+'<section class="article-section"><h2>What changed in the software</h2><div class="gate-scroll" tabindex="0"><table class="source-comparison project-table"><thead><tr><th>Repair</th><th>Implemented behavior</th><th>Remaining qualification</th></tr></thead><tbody>'+repair_rows+'</tbody></table></div><p class="small">Exact verification and changed-source identities: <a href="'+h(RECEIPT_HREF)+'">current implementation receipt ↗</a>. Earlier dated trials remain separate.</p></section><section class="article-section"><h2>What remains before a complete project claim</h2><p>The seven groups below remain open. Before submitting the local demonstration, verify the package on the professor’s Mac and disclose these limits. They do not all have to be presented as completed to demonstrate the working local software.</p>'+ul([x['id']+' · '+x['title'] for x in status['remaining_groups']])+'</section>'+missing+'<section class="article-section"><h2>All 17 delivery and evidence areas</h2><div class="gate-scroll" tabindex="0"><table class="source-comparison project-table"><thead><tr><th>Area</th><th>Current position</th><th>Limit</th></tr></thead><tbody>'+areas+'</tbody></table></div></section><section class="article-section"><h2>Unchanged authority and delivery</h2>'+ul(status['unchanged_architecture'])+'<p>'+h(status['quality_boundary'])+'</p><p>'+h(status['receiving_machine'])+'</p><p>'+h(status['deployment_boundary'])+'</p><div class="evidence-nav"><a href="'+h(STATUS_HREF)+'">Current proposal/status companion ↗</a><a href="'+h(PACKAGE_HREF)+'">Download paired proposal package ↗</a><a href="#purpose">Original objective →</a></div></section></article>'

NAV_LABELS={28:'Price trends & negotiation'}
sidebar='<button class="search-launch" data-search-open><span class="search-icon" aria-hidden="true"></span><span>Search docs…</span><kbd>⌘ K</kbd></button><nav aria-label="Documentation topics"><a class="topic" href="#purpose" data-topic="purpose">Purpose &amp; evidence</a><a class="topic" href="#journey" data-topic="journey">Refactor Journey</a><a class="topic" href="#overview" data-topic="overview">Overview</a><a class="topic" href="#remaining" data-topic="remaining">Before submission</a><a class="topic" href="#handoff" data-topic="handoff">Handoff &amp; demo</a><a class="topic" href="#project" data-topic="project">Full project &amp; deployment</a><a class="topic" href="#glossary" data-topic="glossary">Plain-language terms</a>'
for i,g in enumerate(GROUPS):sidebar+='<details class="nav-group" data-group="'+g['id']+'" open><summary>'+h(constants['SHORT'][i])+'<span class="chevron" aria-hidden="true">›</span></summary><div>'+''.join('<a class="topic" href="#decision-'+str(n)+'" data-topic="decision-'+str(n)+'" title="'+h(ROWS[n]['capability'])+'" aria-label="Decision '+str(n)+': '+h(ROWS[n]['capability'])+'"><span class="nav-number">'+f'{n:02d}'+'</span><span>'+h(NAV_LABELS.get(n,ROWS[n]['capability']))+'</span></a>'for n in g['rows'])+'</div></details>'
sidebar+='</nav><div class="sidebar-foot"><a href="/src/software-review/evidence/source-audit.json">Source verification ↗</a><a href="#purpose">Purpose and evidence limits →</a><span>32 decisions · complete source</span></div>'

encoded=json.dumps(PAYLOAD,ensure_ascii=False,separators=(',',':')).replace(chr(60),chr(92)+'u003c').replace(chr(62),chr(92)+'u003e').replace(chr(38),chr(92)+'u0026')
body='<div class="review-tools"><span>Current implementation edition · '+h(CURRENT['date_label'])+'</span><div><button class="copy-page" id="copy-page" title="Copy the complete current topic">Copy article</button><span class="copy-state" id="copy-state" role="status" aria-live="polite"></span><a href="/src/software-review/evidence/supplier-intelligence-alignment.json" target="_blank" rel="noopener">Current source checks ↗</a></div></div><div class="docs-layout"><aside class="docs-sidebar" aria-label="Review topics">'+sidebar+'</aside><main class="doc-main" id="main" tabindex="-1">'+'<article class="doc-page journey-doc" id="journey" data-page="journey" hidden><h1 class="journey-topic-title">Refactor Journey</h1><p class="breadcrumb"><a href="#overview">Software Review</a><span>›</span><span>Refactor Journey</span></p><div data-review-journey><p role="status">Open Refactor Journey to load the saved timeline.</p></div></article>'+'<article class="doc-page embedded-doc" id="handoff" data-page="handoff" hidden><h1 class="embedded-topic-title">Handoff &amp; demo</h1><p class="breadcrumb"><a href="#overview">Software Review</a><span>›</span><span>Handoff &amp; demo</span></p><div data-review-handoff><p role="status">Open Handoff &amp; demo to load the saved instructions and full checklist.</p></div></article>'+overview()+purpose()+remaining()+full_project()+glossary()+''.join(decision(row)for row in D['rows'])+'<article class="doc-page" id="not-found" data-page="not-found" hidden><header class="article-head"><h1>Topic not found</h1><p>The requested topic is outside this review. No other decision has been substituted.</p><p><a href="#overview">Return to the overview →</a></p></header></article><footer class="doc-footer"><span>Software review · dated evidence snapshot</span><span>Locked architecture and canonical proposal preserved. Native delivery and software checks do not establish independent AI accuracy or buying benefit.</span></footer></main></div><dialog id="search-dialog" aria-labelledby="search-title"><div class="search-dialog-head"><label id="search-title" for="doc-search">Search Saqr review</label><button id="search-close" aria-label="Close search">Esc</button></div><div class="search-input-wrap"><span class="search-icon" aria-hidden="true"></span><input id="doc-search" type="search" placeholder="Try quotations, BM25, pricing or source rights…" autocomplete="off"></div><div class="search-results-heading"><span id="search-count" role="status" aria-live="polite"></span><button id="search-clear">Clear</button></div><div id="search-results"></div><div class="search-dialog-foot">↑ ↓ to move · Enter to open · Esc to close</div></dialog><script id="source-data" type="application/json">'+encoded+'</script>'
# Evidence opens separately; in-report topic links stay in the same reading surface.
import re
body=re.sub(r'<a href="(/src/software-review/evidence/[^"]+|/api/documentation/[^"]+)"(?! target=)',r'<a href="\1" target="_blank" rel="noopener"',body)
assert not any(value in body for value in ['file://','/Users/','/private/','/tmp/'])
files={OUT/'report.css':(HERE/'report.css').read_text(),OUT/'report.html':body+'\n',OUT/'evidence/review-data.json':json.dumps(D,ensure_ascii=False,indent=2)+'\n'}
# Portable handoff projections share the existing read-only static reader tree.
files[OUT/'evidence/start-guide.txt']=(ROOT/'docs/handoff/README.txt').read_text()
files[OUT/'evidence/handoff-verification.json']=(ROOT/'docs/handoff/VERIFICATION.json').read_text()
for filename in ['supported-price-columns.pdf','fictional-quotation.txt']:
 source=ROOT/'docs/handoff/fixtures'/filename
 destination=OUT/'evidence/handoff'/filename
 if '--check' in __import__('sys').argv:
  assert destination.read_bytes()==source.read_bytes(),str(destination)+' differs from handoff input'
 else:
  destination.parent.mkdir(parents=True,exist_ok=True);destination.write_bytes(source.read_bytes())
parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
for path,text in files.items():
 if args.check:
  assert path.read_text()==text,str(path.relative_to(ROOT))+' differs from its maintained source'
 else:
  path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text)
print('Software review projection '+('checked'if args.check else 'built')+':32 decisions,192 exact locked cells.')
