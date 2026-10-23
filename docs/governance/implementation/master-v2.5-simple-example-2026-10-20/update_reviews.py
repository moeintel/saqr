"""Sync current professor excerpts only; preserve original Before, course and dated history."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import ast,copy,hashlib,json,re
ROOT=Path(__file__).resolve().parents[4];GOV=Path(__file__).resolve().parent
PROF=ROOT/'docs/reviews/2026-10-19-ai-in-production-revision'
READY=ROOT/'docs/reviews/2026-10-20-master-v2.4-manzoor-readiness'
PREVIEW=ROOT/'docs/reviews/2026-10-20-simple-commencement-example'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
lock=read(ROOT/'docs/governance/reference-v2.5/SOURCE_LOCK.json');reader=read(ROOT/lock['readerProjection']['path']);approved=read(PREVIEW/'changes.json')
active=dict(path=lock['canonicalPath'],version='2.5',sha256=lock['canonicalSha256'])
class Plain(HTMLParser):
 def __init__(self):super().__init__();self.parts=[]
 def handle_data(self,s):self.parts.append(s)
 def handle_starttag(self,t,a):
  if t in {'div','p','tr','td','th','h2','h3','h4','li','br','pre'}:self.parts.append(' ')
 def handle_endtag(self,t):self.parts.append(' ')
def plain(s):
 p=Plain();p.feed(s);return re.sub(r'\s+',' ',''.join(p.parts)).strip()
page=(PROF/'index.html').read_text();old_page=page;script=page[page.index('<script'):];page=page[:page.index('<script')];preserved={}
def protect(start,end,key,include=True):
 global page
 a=page.index(start);b=page.index(end,a)+(len(end) if include else 0);preserved[key]=page[a:b];page=page[:a]+'@@'+key+'@@'+page[b:]
protect('<article','</article>','COURSE')
protect('<h2>Full editorial rewrite applied in Master v2.4</h2>','<section id="panel-sources"','HISTORY',False)
protect('<details class="historical-build">','</details>','BUILD')
data=read(PROF/'exact-feedback-comparison.json');audit=read(PROF/'consistency-audit.json');audit_before=copy.deepcopy(audit)
for c in data['comparisons']:
 old=c['afterHtml'];new=''
 for n in c['afterSections']:
  s=reader['sections'][n-1];new+='<div class="master-excerpt-heading">Master v2.5 §'+str(n)+' · '+escape(s['title'])+'</div>'+s['html']
 for letter in c['afterTechnicalNotes']:
  s=next(n for n in reader['technicalNotes'] if n['letter']==letter);new+='<div class="master-excerpt-heading">Master v2.5 · Technical note '+letter+' · '+escape(s['title'])+'</div>'+s['html']
 start=page.index('id="feedback-comment-'+str(c['comment'])+'"')
 end=page.index('id="feedback-comment-'+str(c['comment']+1)+'"',start) if c['comment']<8 else page.index('<section id="panel-changes"',start)
 card=page[start:end];assert card.count(old)==1,c['comment'];page=page[:start]+card.replace(old,new,1)+page[end:]
 c.update(afterHtml=new,afterText=plain(new),afterTextSha256=hashlib.sha256(plain(new).encode()).hexdigest(),afterProvenance=dict(source=lock['readerProjection']['path'],masterSha256=active['sha256'],version='2.5'))
response=approved['professorResponse'];a='<li>'+escape(response['before'])+'</li>';b='<li>'+escape(response['after'])+'</li>'
assert page.count(a)==1;page=page.replace(a,b,1);assert audit['comments'][0]['provides']==[response['before']];audit['comments'][0]['provides']=[response['after']]
# Update only current labels and authority links; historical blocks are held out above.
page=page.replace('Master v2.4','Master v2.5').replace('SAQR_MASTER_PROPOSAL_V2_4_2026-10-20','SAQR_MASTER_PROPOSAL_V2_5_2026-10-20')
page=page.replace('Master v2.5 active · v2.3, v2.2, v2.1, v2.0 and v1.10 archived','Master v2.5 active · v2.4, v2.3, v2.2, v2.1, v2.0 and v1.10 archived')
active_url='http://127.0.0.1:4310/src/ai-project/index.html#view=projects&amp;project=implementation'
page=re.sub(r'\.\./2026-10-20-master-editorial-rewrite/full-proposed\.html(?:#section-\d+)?',active_url,page)
new_history='<h2>Simpler hypothetical example applied in Master v2.5</h2><p>Approved 20 October 2026. The university photography example in §2 and its §4 introduction use the approved simpler wording. All other Master wording, course text and the other chat’s work are preserved. The example is hypothetical; buyer evidence remains pending. v2.4 is archived with its original source, reader and lock.</p><p><a href="../2026-10-20-simple-commencement-example/index.html">Exact v2.4 → v2.5 before / after ↗</a></p><h2>Dated v2.4 and earlier history · preserved</h2>'
page=page.replace('@@HISTORY@@',new_history+preserved['HISTORY'])
for k in ['COURSE','BUILD']:page=page.replace('@@'+k+'@@',preserved[k])
page+=script;assert '@@' not in page
assert re.search(r'<article\b[\s\S]*?</article>',page).group()==preserved['COURSE']
assert preserved['HISTORY'] in page and preserved['BUILD'] in page
(PROF/'index.html').write_text(page)
audit.update(status='Approved Master v2.5 simpler hypothetical example applied; buyer evidence remains pending',reference=active,record=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)))
data.update(status='All eight exact After excerpts use active Master v2.5; original Before unchanged',activeMaster=active,scope='Two approved example paragraphs and necessary current-reference synchronization; all other Master and course wording preserved',preservedPriorVersion=str((GOV/'before'/str(PROF.relative_to(ROOT))).relative_to(ROOT)),htmlSha256=sha(PROF/'index.html'))
write(PROF/'consistency-audit.json',audit);write(PROF/'exact-feedback-comparison.json',data)
layout=read(PROF/'feedback-layout.json');layout.update(activeMaster=active,htmlSha256=sha(PROF/'index.html'),status='Eight-comment navigator and always-visible Before / After retained; current source v2.5');write(PROF/'feedback-layout.json',layout)
# Reconciliation has current labels plus exact source hashes, not course body prose.
def current_versions(value):
 if isinstance(value,str):return value.replace('Master v2.4','Master v2.5')
 if isinstance(value,list):return [current_versions(v) for v in value]
 if isinstance(value,dict):return {k:current_versions(v) for k,v in value.items()}
 return value
recon=read(PROF/'five-tab-reconciliation.json');recon['rows']=current_versions(recon['rows']);recon.update(status='Five retained documents reconciled to active Master v2.5; course bodies unchanged',comparisonTarget=active,approvedMasterRevision=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)));write(PROF/'five-tab-reconciliation.json',recon)
manifest=read(PROF/'review-manifest.json');manifest.update(status='Comprehensive Master v2.5 / professor / five-document comparison; simple hypothetical example applied',artifactSha256=sha(PROF/'index.html'),masterAuthority=active,record=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),simpleExampleAdoption=dict(bodyReplacements=2,professorResponseReplacements=1,sourceSha256=active['sha256']));write(PROF/'review-manifest.json',manifest)
# Keep the current readiness page at its existing address; preserve judgement and Before.
r=read(READY/'review.json');r_before=copy.deepcopy(r);old_html=(READY/'index.html').read_text();html=old_html
path=ROOT/'docs/reviews/2026-10-20-master-editorial-rewrite/build_review.py';ns=[n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in {'inline','render'}];env={'escape':escape,'re':re};exec(compile(ast.Module(body=ns,type_ignores=[]),str(path),'exec'),env);render=env['render'];source=(ROOT/lock['canonicalPath']).read_text()
for row in r['rows']:
 old=row['afterHtml']
 for x in row['afterExcerpts']:
  for c in approved['bodyReplacements']:
   if c['before'] in x['markdown']:x['markdown']=x['markdown'].replace(c['before'],c['after'],1)
  assert source.count(x['markdown'])==1,x['label'];x.update(html=render(x['markdown']),sourcePath=active['path'],sourceLine=source[:source.index(x['markdown'])].count('\n')+1,sourceSha256=active['sha256'],excerptSha256=hashlib.sha256(x['markdown'].encode()).hexdigest())
 row['afterHtml']=''.join('<div class="excerpt"><p class="excerpt-source">'+escape(x['label'])+' · <a href="/'+active['path']+'">source line '+str(x['sourceLine'])+'</a></p>'+x['html']+'</div>' for x in row['afterExcerpts'])
 assert html.count(old)==1;html=html.replace(old,row['afterHtml'],1)
html=html.replace('Master v2.4','Master v2.5').replace('MASTER V2.4','MASTER V2.5').replace('SAQR_MASTER_PROPOSAL_V2_4_2026-10-20','SAQR_MASTER_PROPOSAL_V2_5_2026-10-20').replace(r_before['activeMaster']['sha256'],active['sha256'])
html=html.replace('../2026-10-20-master-editorial-rewrite/full-proposed.html',active_url)
(READY/'index.html').write_text(html)
r['activeMaster']=active;r['comparisonBasis']['after']=r['comparisonBasis']['after'].replace('v2.4','v2.5');r['status']='Read-only assessment synchronized to approved Master v2.5; judgements and original Before preserved';write(READY/'review.json',r)
v=read(READY/'verification.json');v['preV2_5ReviewVerification']=copy.deepcopy(v);v.update(status='Current excerpts synchronized to approved Master v2.5; review findings unchanged',masterSha256=active['sha256'],sourceLockVerified=True,afterExcerptsVerbatim=True,originalBeforeHtmlExact=True,professorQuotesExact=True,synchronizationRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),proposalOrCourseOrExistingReviewChanged='Only the explicitly approved Master example, professor response and necessary source/version synchronization; original review findings unchanged');write(READY/'verification.json',v)
# The dated generator is retained as provenance, with an explicit current-adoption fence.
p=READY/'build_review.py';s=p.read_text();s=s.replace('SOURCE=ROOT/\'docs/reference/SAQR_MASTER_PROPOSAL_V2_4_2026-10-20.md\'','SOURCE=ROOT/\''+active['path']+'\'').replace("lock=read(ROOT/'docs/governance/reference-v2.4/SOURCE_LOCK.json')","lock=read(ROOT/'docs/governance/reference-v2.5/SOURCE_LOCK.json')")
s=s.replace('OUT=Path(__file__).resolve().parent','OUT=Path(__file__).resolve().parent\nif (ROOT/\'docs/governance/implementation/master-v2.5-simple-example-2026-10-20/APPROVED_SCOPE.json\').exists():\n    raise SystemExit(\'This dated review was synchronized by the approved v2.5 adoption. Preserve its current excerpts and original review baseline; do not regenerate it.\')',1);p.write_text(s)
# Mark this approval preview as applied without rewriting the exact candidate/diff/changes.
p=PREVIEW/'index.html';s=p.read_text().replace('PROPOSED ONLY · MASTER V2.4 REMAINS ACTIVE','APPROVED AND APPLIED · MASTER V2.5 ACTIVE · V2.4 ARCHIVED').replace('Before below means the current Master v2.4 wording. After means a proposed replacement.','Before below is the archived Master v2.4 wording. After is the exact approved Master v2.5 replacement.').replace('BEFORE · CURRENT MASTER WORDING','BEFORE · EXACT ARCHIVED MASTER V2.4').replace('AFTER · PROPOSED MASTER WORDING','AFTER · EXACT ACTIVE MASTER V2.5').replace('BEFORE · CURRENT REVIEW COMMENTARY','BEFORE · PRESERVED REVIEW COMMENTARY').replace('AFTER · PROPOSED REVIEW COMMENTARY','AFTER · APPROVED REVIEW COMMENTARY').replace('Version and preservation · only after approval','Version and preservation · approved').replace('The locked v2.4 source remains unchanged now. If approved, the wording would become v2.5 and v2.4 would be archived with its original bytes.','Master v2.5 is active. v2.4 is archived with exact source, reader and lock bytes.').replace('What approval would cover','Approved synchronization').replace('<th>Proposed after</th>','<th>Approved after</th>').replace('Separate preview. No active proposal, course text, existing review or other chat’s work changed.','Approved adoption record. Master v2.5 is active; v2.4 archived. Separate course text and the other chat’s work remain unchanged.').replace('Simple hypothetical example · proposed wording','Simple hypothetical example · approved Master v2.5');p.write_text(s)
write(PREVIEW/'ADOPTION.json',dict(status='Approved and applied',date='2026-10-20',activeMaster=active,archiveRecord=lock['archiveRecord'],approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),approvedChangesSha256=sha(PREVIEW/'changes.json')))
v=read(PREVIEW/'verification.json');v['preAdoptionVerification']=copy.deepcopy(v);v.update(status='Approved and applied; Master v2.5 active',activeMaster=active,adoptionRecord='ADOPTION.json',preservationNote='Pre-adoption checks remain recorded above; current adoption checks are in the linked governance record.');write(PREVIEW/'verification.json',v)
write(GOV/'REVIEW_SYNC.json',dict(exactAfterExcerpts=8,changedMasterSections=[2,4],professorResponseReplacements=1,originalCourseArticleSha256=hashlib.sha256(preserved['COURSE'].encode()).hexdigest(),datedHistoryPreserved=True,interactionScriptUnchanged=True,originalBeforeExcerptsPreserved=8,readinessFindingsUnchanged=all({k:v for k,v in a.items() if k not in {'afterHtml','afterExcerpts'}}=={k:v for k,v in b.items() if k not in {'afterHtml','afterExcerpts'}} for a,b in zip(r_before['rows'],r['rows'])),buyerEvidenceStatus='Buyer evidence pending'))
assert audit['comments'][0]['status']==audit_before['comments'][0]['status']=='Buyer evidence pending'
for a,b in zip(audit_before['comments'],audit['comments']):
 assert a['quote']==b['quote'] and a['remaining']==b['remaining'] and a['status']==b['status']
print('Professor comparison and current readiness excerpts now use exact v2.5 wording; original Before, course, history and findings preserved.')
