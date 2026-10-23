"""Apply only the approved Master adoption and current-authority references."""
from pathlib import Path
import copy, hashlib, json, re, shutil

ROOT=Path(__file__).resolve().parents[4]
GOV=Path(__file__).resolve().parent
REVIEW=ROOT/'docs/reviews/2026-10-19-master-proposal-v2'
APP=ROOT/'web/src/ai-project'
OLD='SAQR_MASTER_PROPOSAL_V1_10_2026-10-18.md'
NEW='SAQR_MASTER_PROPOSAL_V2_0_2026-10-19.md'
CANONICAL='docs/reference/'+NEW
sha=lambda data:hashlib.sha256(data).hexdigest()

approved=json.loads((REVIEW/'master-proposal.json').read_text())
md=(REVIEW/'master-proposal.md').read_text()
md=md.replace('Proposed v2.0 · 19 October 2026 · Complete replacement draft for review.', '**Reference version:** 2.0 · 19 October 2026.\n\n**Reference control:** Active Master approved by the user; v1.10 archived with its original bytes.\n\n**Adoption status:** Product reference approved. Faculty approval, empirical outcomes and live release are separate. Reranking remains planned in this approved proposal.')
newhash=sha(md.encode())
for p in [ROOT/CANONICAL,APP/'PROJECTS/REQUIREMENTS'/NEW]:
    assert not p.exists(),p
    p.write_text(md)
active=copy.deepcopy(approved)
active.update(version='2.0',status='Active Master Proposal approved 19 October 2026; v1.10 archived.',source=CANONICAL,sourceHash=newhash,approvedReview='docs/reviews/2026-10-19-master-proposal-v2/index.html',rerankingStatus='planned')
projection=APP/'PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_0_2026-10-19.json'
projection.write_text(json.dumps(active,ensure_ascii=False,indent=2)+'\n')

archive=ROOT/'docs/reference/archive/v1.10'
archive.mkdir(parents=True,exist_ok=False)
shutil.copyfile(ROOT/'docs/reference'/OLD,archive/OLD)
archive_record={'status':'archived','archived':'2026-10-19','reason':'Superseded by the user-approved Master v2.0.','retainedVersionedPath':'docs/reference/'+OLD,'archiveCopy':'docs/reference/archive/v1.10/'+OLD,'sha256':sha((archive/OLD).read_bytes()),'sourceLock':'docs/governance/reference-v1.10/SOURCE_LOCK.json','replacedBy':{'path':CANONICAL,'sha256':newhash},'policy':'Original source and lock bytes retained for historical links and evidence; this version is no longer active.'}
(archive/'ARCHIVE.json').write_text(json.dumps(archive_record,indent=2)+'\n')

catalog_path=APP/'PROJECTS/IDEAS/harness-executive-control/project.json'
idea=json.loads(catalog_path.read_text())
old=idea['completeProposal']
idea['academicReference']={'source':old['source'],'sourceHash':old['sourceHash'],'status':'Archived source provenance for the unchanged academic learning map.','learningMap':copy.deepcopy(next(b for b in old['blocks'] if b.get('headers')==['Phase / component','AI knowledge applied','Evidence produced']))}
idea['projectHeaderMetadata']={k:v.strip() for k,v in re.findall(r'^\*\*(Subtitle|Author|Date|Status):\*\*\s*(.+)$',old['sourceMarkdown'],re.M)}
full={k:copy.deepcopy(v) for k,v in old.items() if k in ['title','filename','technicalRole']}
full.update(source='/src/ai-project/PROJECTS/REQUIREMENTS/'+NEW,scope='Master Proposal: the complete product and research programme in 13 sections, with distinct course submissions, buyer authority and staged release gates.',format='approved-master-v2',referenceVersion='2.0',sourceMarkdown=md,sourceHash=newhash,sections=copy.deepcopy(active['sections']),referencesHtml=active['referencesHtml'],blocks=[{'kind':'heading','level':2,'text':str(s['number'])+'. '+s['title']} for s in active['sections']]+[{'kind':'heading','level':2,'text':'References'}],exportStatus='Existing PDFs and PPT retain their prior approved versions; v2.0 is the active editable Master. No exports regenerated.',previousReference=archive_record,approvalRecord='docs/governance/implementation/master-v2-adoption-2026-10-19/APPROVED_SCOPE.json')
idea['completeProposal']=full
catalog_path.write_text(json.dumps(idea,ensure_ascii=False,indent=2)+'\n')

bundle_path=APP/'project-data.js'
bundle_text=bundle_path.read_text()
catalog=json.loads(bundle_text.split('window.MAAI_PROJECTS = ',1)[1].rsplit(';',1)[0])
for bundled in catalog['ideas']:
    if bundled.get('slug')==idea['slug'] and bundled.get('collection')=='current':
        for key in ['completeProposal','academicReference','projectHeaderMetadata']:bundled[key]=copy.deepcopy(idea[key])
bundle_path.write_text('// Controlled local project catalogue; active Master v2.0, historical decisions preserved.\nwindow.MAAI_PROJECTS = '+json.dumps(catalog,ensure_ascii=False,indent=2)+';\n')

def replace(path,old,new,count=None):
    s=path.read_text();assert old in s,(path,str(old)[:120]);path.write_text(s.replace(old,new) if count is None else s.replace(old,new,count))

replace(ROOT/'AGENTS.md','The current locked proposal is `docs/reference/'+OLD+'`. Its SHA-256 is recorded in `docs/governance/reference-v1.10/SOURCE_LOCK.json`.','The active Master Proposal is `'+CANONICAL+'`. Its SHA-256 is recorded in `docs/governance/reference-v2.0/SOURCE_LOCK.json`. Master v1.10 is archived at `docs/reference/archive/v1.10/`; its original versioned source and lock remain preserved. The approved Master keeps reranking marked as planned; separate implementation work does not automatically revise that proposal status.')
replace(ROOT/'docs/architecture.md','Current authority: `docs/reference/'+OLD+'` (locked v1.10).','Current proposal authority: `'+CANONICAL+'` (approved v2.0); v1.10 is archived with original bytes preserved. The Master retains reranking as planned; current implementation work and live-release evidence remain separate.')
replace(APP/'index.html','Reference 1.10 · Updated 18 October 2026','Reference 2.0 · Updated 19 October 2026')
replace(ROOT/'web/src/settings-definition.js',"source: 'docs/reference/"+OLD+"',\n  sha256: '16eacc789f7547433620938ef48d20e6fd747cbe28d9cbe8e0909812161128ab',","source: '"+CANONICAL+"',\n  sha256: '"+newhash+"',")
replace(APP/'PROJECTS/IDEAS/harness-executive-control.md',OLD,NEW)
context=APP/'PROJECTS/REQUIREMENTS/project-context.json'
c=json.loads(context.read_text())
for link in c['links']:
    if link['label']=='Master Proposal':
        link['href']=link['href'].replace(OLD,NEW)
        link['note']='Approved active Master v2.0: 13 product sections; v1.10 archived with original bytes and change control preserved.'
context.write_text(json.dumps(c,ensure_ascii=False,indent=2)+'\n')

# Only source-anchor metadata changes inside the concept; preserve all concept prose.
concept=ROOT/'five-agents-concepts.html'
s=concept.read_text()
m=re.search(r'(<script type="application/json" id="concept-pages">)(.*?)(</script>)',s,re.S)
d=json.loads(m.group(2));concept_anchors=0
for page in d['pages'].values():
    def anchor(m):
        global concept_anchors
        concept_anchors+=1
        label=re.sub(r'v1\.(?:9|10)\b','v2.0',m.group(2))
        return m.group(1).replace(OLD,NEW)+label+m.group(3)
    page['html']=re.sub(r'(<a\b[^>]*href="docs/reference/'+re.escape(OLD)+r'"[^>]*>)(.*?)(</a>)',anchor,page['html'],flags=re.S)
serialized=json.dumps(d,ensure_ascii=True).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
concept.write_text(s[:m.start(2)]+serialized+s[m.end(2):])

# Preserve all eleven course sections. Only the current-authority citation and metadata move.
production_path=APP/'PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json'
production=json.loads(production_path.read_text())
ref=production['methodsReference']
ref.update(version='2.0',source=CANONICAL,sha256=newhash)
ref['previousReference']={'version':'1.10','source':'docs/reference/'+OLD,'sha256':'16eacc789f7547433620938ef48d20e6fd747cbe28d9cbe8e0909812161128ab','status':'archived; original method provenance retained'}
production['referencesHtml']=production['referencesHtml'].replace(OLD,NEW).replace('>Master Proposal v1.10</a>','>Master Proposal v2.0</a>')
review_path=ROOT/'docs/reviews/2026-10-19-ai-in-production-revision/index.html'
review=review_path.read_text().replace(OLD,NEW).replace('>Master Proposal v1.10</a>','>Master Proposal v2.0</a>')
review=review.replace('Master v1.10 unchanged','Master v2.0 active · v1.10 archived')
review_path.write_text(review)
article=re.search(r'<article\b[\s\S]*?</article>',review).group()
production['sourceReviewArticleSha256']=sha(article.encode())
production['sourceReviewHtmlSha256']=sha(review.encode())
production_path.write_text(json.dumps(production,ensure_ascii=False,indent=2)+'\n')
prod_bundle=APP/'sourcing-production-data.js'
oldtext=prod_bundle.read_text();data=json.loads(oldtext.split('window.MAAI_PRODUCTION_PROPOSAL = ',1)[1].rsplit(';',1)[0])
for key in ['methodsReference','referencesHtml','sourceReviewArticleSha256','sourceReviewHtmlSha256']:data[key]=copy.deepcopy(production[key])
data['sourceHash']=sha(production_path.read_bytes())
prod_bundle.write_text(oldtext.split('window.MAAI_PRODUCTION_PROPOSAL = ',1)[0]+'window.MAAI_PRODUCTION_PROPOSAL = '+json.dumps(data,ensure_ascii=False,indent=2)+';\n')
replace(ROOT/'docs/assessments/ai_in_production/proposal-draft.md',OLD,NEW)
replace(ROOT/'docs/assessments/ai_in_production/proposal-draft.md','[Master Proposal v1.10]','[Master Proposal v2.0]')

lockdir=ROOT/'docs/governance/reference-v2.0';lockdir.mkdir(exist_ok=False)
oldlock=json.loads((ROOT/'docs/governance/reference-v1.10/SOURCE_LOCK.json').read_text())
lock={'status':'active Master approved by the user; live operations disabled; reranking remains planned in this proposal','recorded':'2026-10-19','referenceVersion':'2.0','canonicalPath':CANONICAL,'canonicalSha256':newhash,'readerProjection':{'path':str(projection.relative_to(ROOT)),'sha256':sha(projection.read_bytes())},'componentCore':oldlock['componentCore'],'previousReference':{'path':'docs/reference/'+OLD,'sha256':archive_record['sha256']},'previousComponentCore':oldlock['previousComponentCore'],'archiveRecord':str((archive/'ARCHIVE.json').relative_to(ROOT)),'approvalRecord':'docs/governance/implementation/master-v2-adoption-2026-10-19/APPROVED_SCOPE.json','approvedReview':{'path':'docs/reviews/2026-10-19-master-proposal-v2/master-proposal.json','sha256':sha((REVIEW/'master-proposal.json').read_bytes())},'exports':'Prior approved PDF/PPT bytes retained and labelled previous; no regeneration.','courseText':'All course body sections, questions and assessment protocols unchanged; current authority citation and metadata updated.','reranking':'Planned in the approved Master; parallel implementation work and promotion are separately governed.'}
(lockdir/'SOURCE_LOCK.json').write_text(json.dumps(lock,ensure_ascii=False,indent=2)+'\n')
(GOV/'APPROVED_SCOPE.json').write_text(json.dumps({'approved':'2026-10-19','userInstruction':'ok approved, make this the active Master Proposal and archive v1.10. update the references, keep the course text unchanged, and keep the other chat’s reranking work marked as planned.','canonicalSource':CANONICAL,'canonicalSha256':newhash,'approvedBody':str((REVIEW/'master-proposal.json').relative_to(ROOT)),'scope':['Activate the exact approved thirteen-section body and references as Master v2.0.','Archive v1.10, retaining original source/lock bytes and historical provenance.','Update active authority references and preserve the academic learning-map dependency.','Preserve course prose/questions/protocols, current header/rail/assets and export bytes.','Keep reranking planned in the approved Master; do not touch parallel implementation or runtime/defaults.'],'excluded':['Course rewrites, tab removal, new PDF/PPT exports.','Reranking, mailbox, collection, model, purchase or training implementation/activation.','Changes to buyer authority, brand or approved body wording.'],'conceptSourceAnchorsUpdated':concept_anchors},ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'active':CANONICAL,'sha256':newhash,'conceptSourceAnchors':concept_anchors,'courseSectionsChanged':0,'archivedMasterBytesPreserved':archive_record['sha256']},indent=2))
