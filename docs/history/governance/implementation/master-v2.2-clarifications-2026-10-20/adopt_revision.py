"""Apply only the approved four clarifications, version metadata and current bindings."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import ast
import copy
import difflib
import hashlib
import json
import re
import shutil

ROOT = Path(__file__).resolve().parents[4]
GOV = Path(__file__).resolve().parent
APP = ROOT / 'web/src/ai-project'
REVIEW = ROOT / 'docs/reviews/2026-10-20-master-clarifications'
OLD = 'SAQR_MASTER_PROPOSAL_V2_1_2026-10-19'
NEW = 'SAQR_MASTER_PROPOSAL_V2_2_2026-10-20'
OLD_SOURCE = 'docs/reference/' + OLD + '.md'
NEW_SOURCE = 'docs/reference/' + NEW + '.md'
OLD_LOCK = ROOT / 'docs/governance/reference-v2.1/SOURCE_LOCK.json'
NEW_LOCK = ROOT / 'docs/governance/reference-v2.2/SOURCE_LOCK.json'
sha = lambda b: hashlib.sha256(b).hexdigest()
read_json = lambda p: json.loads(p.read_text())
def write_json(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
def pure(path, names, env):
    tree = ast.parse(path.read_text())
    nodes = [n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes} == set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),env)
    return env

approved = read_json(REVIEW/'changes.json')
old_lock = read_json(OLD_LOCK)
original = (ROOT/OLD_SOURCE).read_text()
assert sha(original.encode()) == approved['sourceSha256'] == old_lock['canonicalSha256']
assert len(approved['changes']) == 7 and len(approved['groups']) == 4
assert not (ROOT/NEW_SOURCE).exists() and not NEW_LOCK.exists() and not (GOV/'BEFORE.json').exists()

controlled = [
    'AGENTS.md','README.md','docs/REPOSITORY_AUTHORITY.md','docs/architecture.md',
    'web/src/settings-definition.js','web/src/ai-project/index.html',
    'web/src/ai-project/project-data.js','web/src/ai-project/project-workspace.js',
    'web/src/ai-project/project-presentation.js','web/src/ai-project/project-body.js',
    'web/src/ai-project/sourcing-production-data.js',
    'web/src/ai-project/PROJECTS/IDEAS/harness-executive-control/project.json',
    'web/src/ai-project/PROJECTS/IDEAS/harness-executive-control.md',
    'web/src/ai-project/PROJECTS/REQUIREMENTS/project-context.json',
    'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json',
    'docs/assessments/ai_in_production/requirements-checklist.md',
]
controlled += [str(p.relative_to(ROOT)) for p in (ROOT/'web/tests').glob('*.test.js')]
for folder in ['docs/reviews/2026-10-19-ai-in-production-revision','docs/reviews/2026-10-20-master-clarifications']:
    controlled += [str(p.relative_to(ROOT)) for p in (ROOT/folder).iterdir() if p.is_file()]
controlled += ['docs/reviews/2026-10-19-master-v2-manzoor-gap-proposal/index.html']
controlled = sorted(set(controlled))
before = {}
for name in controlled:
    p=ROOT/name; target=GOV/'before'/name
    target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
    before[name]=sha(p.read_bytes())
write_json(GOV/'BEFORE.json',before)

# Preserve current locked bodies/assets and all parallel runtime/review work as exact byte checks.
protected = read_json(ROOT/'docs/governance/implementation/ai-project-consolidation-2026-10-20/PROTECTED_FILES.json')
protected = {p:sha((ROOT/p).read_bytes()) for p in protected if p not in controlled}
for name in [OLD_SOURCE,str(OLD_LOCK.relative_to(ROOT)),
             'web/src/ai-project/PROJECTS/REQUIREMENTS/'+OLD+'.json',
             'web/src/ai-project/PROJECTS/REQUIREMENTS/'+OLD+'.md',
             'docs/assessments/ai_in_production/proposal-draft.md','five-agents-concepts.html']:
    protected[name]=sha((ROOT/name).read_bytes())
write_json(GOV/'PROTECTED_FILES.json',protected)
parallel={}
for base in ['backend','config','evaluations','tests']:
    for p in (ROOT/base).rglob('*'):
        if p.is_file() and p.suffix in {'.py','.json','.toml','.md'} and not any(x in p.parts for x in ['__pycache__','.venv','.pytest_cache']):
            parallel[str(p.relative_to(ROOT))]=sha(p.read_bytes())
for p in (ROOT/'docs/governance/implementation').glob('reranking*2026-10-*'):
    for f in p.rglob('*'):
        if f.is_file() and 'before' not in f.relative_to(p).parts:
            parallel[str(f.relative_to(ROOT))]=sha(f.read_bytes())
for folder in ['docs/reviews/2026-10-19-reranking-implementation','docs/reviews/2026-10-20-reranking-performance-review','docs/reviews/2026-10-20-tinybert-offline-candidate']:
    for p in (ROOT/folder).rglob('*'):
        if p.is_file():parallel[str(p.relative_to(ROOT))]=sha(p.read_bytes())
write_json(GOV/'PARALLEL_WORK_BASELINE.json',parallel)

env=pure(ROOT/'docs/reviews/2026-10-19-master-v2-manzoor-gap-proposal/build_preview.py', ['inline','render'], {'escape':escape,'re':re})
render=lambda s:re.sub(r'<(/?)h([2-6])>',lambda m:'<'+m[1]+'h'+str(int(m[2])-1)+'>',env['render'](s))
convert=pure(ROOT/'docs/reviews/2026-10-19-master-proposal-v2/build_review.py', ['Node','Tree','descendants','md','to_md'], {'HTMLParser':HTMLParser,'re':re})
helpers=pure(ROOT/'docs/governance/implementation/master-v2.1-manzoor-adoption-2026-10-19/adopt_revision.py', ['Plain','plain','Elements'], {'HTMLParser':HTMLParser,'re':re})
plain,Elements=helpers['plain'],helpers['Elements']
reader=copy.deepcopy(read_json(APP/'PROJECTS/REQUIREMENTS'/(OLD+'.json')))
body=original; html_changes=[]
for c in approved['changes']:
    assert body.count(c['before'])==1,c['id']
    body=body.replace(c['before'],c['after'],1)
    section=reader['sections'][c['section']-1]; source=section['html']
    parsed=Elements(source);parsed.feed(source)
    target=plain(render(c['before']))
    allowed={'tr'} if c['before'].startswith('|') else {'p','div'}
    matches=[(tag,a,b) for tag,a,b in parsed.spans if tag in allowed and plain(source[a:b])==target]
    assert matches,(c['id'],target)
    tag,start,end=max(matches,key=lambda x:x[2]-x[1])
    after=('<tr>'+''.join('<td>'+env['inline'](x.strip())+'</td>' for x in c['after'].strip('|').split('|'))+'</tr>') if tag=='tr' else render(c['after'])
    assert plain(after)==plain(render(c['after']))
    before_html=source[start:end]
    section['html']=source[:start]+after+source[end:]
    html_changes.append(dict(id=c['id'],section=c['section'],before=before_html,after=after))

for edit in approved['administrativeMetadata']:
    assert body.count(edit['before'])==1
    body=body.replace(edit['before'],edit['after'],1)
assert sha(body.encode())==approved['proposedPostApprovalSha256']
assert body==(REVIEW/'proposed-master-v2.2.txt').read_text()
parts=list(re.finditer(r'^## (\d+)\. (.+)$',body,re.M))
for i,match in enumerate(parts):
    end=parts[i+1].start() if i+1<len(parts) else body.index('## References')
    assert convert['to_md'](reader['sections'][i]['html'])==body[match.end():end].strip(),i+1
new_hash=sha(body.encode())

archive=ROOT/'docs/reference/archive/v2.1';archive.mkdir(exist_ok=False)
old_reader_path=APP/'PROJECTS/REQUIREMENTS'/(OLD+'.json')
for source,name in [(ROOT/OLD_SOURCE,OLD+'.md'),(old_reader_path,OLD+'.json'),(OLD_LOCK,'SOURCE_LOCK.json')]:shutil.copyfile(source,archive/name)
archive_record=dict(status='archived',archived='2026-10-20',reason='Superseded by the four approved clarifications in Master v2.2.',
    retainedVersionedPath=OLD_SOURCE,archiveCopy=str((archive/(OLD+'.md')).relative_to(ROOT)),sha256=approved['sourceSha256'],
    readerProjection=dict(path=str((archive/(OLD+'.json')).relative_to(ROOT)),sha256=sha(old_reader_path.read_bytes())),
    sourceLock=str(OLD_LOCK.relative_to(ROOT)),preservedLockSha256=sha(OLD_LOCK.read_bytes()),
    replacedBy=dict(path=NEW_SOURCE,sha256=new_hash),policy='Original v2.1 source, projection and lock remain immutable.')
write_json(archive/'ARCHIVE.json',archive_record)
(ROOT/NEW_SOURCE).write_text(body);(APP/'PROJECTS/REQUIREMENTS'/(NEW+'.md')).write_text(body)
reader.update(version='2.2',status='Active Master Proposal approved 20 October 2026; v2.1 archived.',source=NEW_SOURCE,sourceHash=new_hash,
    approvedReview=str((REVIEW/'changes.json').relative_to(ROOT)),approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),rerankingStatus='planned')
reader_path=APP/'PROJECTS/REQUIREMENTS'/(NEW+'.json');write_json(reader_path,reader)
write_json(GOV/'PROJECTION_REPLACEMENTS.json',html_changes)

idea_path=APP/'PROJECTS/IDEAS/harness-executive-control/project.json';idea=read_json(idea_path);old_idea=copy.deepcopy(idea)
full=idea['completeProposal'];full.update(source='/src/ai-project/PROJECTS/REQUIREMENTS/'+NEW+'.md',referenceVersion='2.2',sourceMarkdown=body,sourceHash=new_hash,
    sections=copy.deepcopy(reader['sections']),referencesHtml=reader['referencesHtml'],previousReference=archive_record,
    approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),
    exportStatus='Existing PDFs and PPT retain their prior approved versions; v2.2 is the active editable Master. No exports regenerated.')
write_json(idea_path,idea)
assert {k:v for k,v in idea.items() if k!='completeProposal'}=={k:v for k,v in old_idea.items() if k!='completeProposal'}
bundle=APP/'project-data.js';catalog=json.loads(bundle.read_text().split('window.MAAI_PROJECTS = ',1)[1].rsplit(';',1)[0])
for item in catalog['ideas']:
    if item.get('slug')==idea['slug'] and item.get('collection')=='current':item['completeProposal']=copy.deepcopy(full)
bundle.write_text('// Controlled local project catalogue; active Master v2.2, historical decisions preserved.\nwindow.MAAI_PROJECTS = '+json.dumps(catalog,ensure_ascii=False,indent=2)+';\n')

def replace(name,before,after,count=None):
    p=ROOT/name;s=p.read_text();assert before in s,(name,before)
    p.write_text(s.replace(before,after) if count is None else s.replace(before,after,count))
for name in ['AGENTS.md','README.md','docs/REPOSITORY_AUTHORITY.md','web/src/ai-project/PROJECTS/IDEAS/harness-executive-control.md']:
    p=ROOT/name;s=p.read_text();s=s.replace(OLD+'.md',NEW+'.md').replace('reference-v2.1/SOURCE_LOCK.json','reference-v2.2/SOURCE_LOCK.json')
    s=s.replace('Master Proposal v2.1','Master Proposal v2.2').replace('Master v2.1 is the active','Master v2.2 is the active').replace('approved Master v2.1','approved Master v2.2').replace('v2.1 / core','v2.2 / core')
    if name=='README.md':s=s.replace('Master Proposal v2.2 (approved 19 October 2026)','Master Proposal v2.2 (approved 20 October 2026)')
    p.write_text(s)
replace('AGENTS.md','Master v2.0 is archived at','Master v2.1 is archived at `docs/reference/archive/v2.1/`; v2.0 is archived at',1)
replace('docs/REPOSITORY_AUTHORITY.md','Master v2.0 is archived with','Master v2.1 and v2.0 are archived with',1)
replace('docs/REPOSITORY_AUTHORITY.md','v2.1 / core','v2.2 / core') if 'v2.1 / core' in (ROOT/'docs/REPOSITORY_AUTHORITY.md').read_text() else None
replace('docs/architecture.md','Current proposal authority: `'+OLD_SOURCE+'` (approved v2.1)','Current proposal authority: `'+NEW_SOURCE+'` (approved v2.2)',1)
replace('web/src/settings-definition.js',"source: '"+OLD_SOURCE+"',\n  sha256: '"+approved['sourceSha256']+"',","source: '"+NEW_SOURCE+"',\n  sha256: '"+new_hash+"',",1)
replace('web/src/ai-project/index.html','Reference 2.1 · Updated 19 October 2026','Reference 2.2 · Updated 20 October 2026',1)
replace('web/src/ai-project/index.html','20261020-three-document-navigation','20261020-master-v22')
replace('web/src/ai-project/project-workspace.js','Master v2.1','Master v2.2')
replace('web/src/ai-project/project-workspace.js','v2.0 and v1.10 archived','v2.1, v2.0 and v1.10 archived')
replace('web/src/ai-project/project-body.js','[data-master-version="2.1"]','[data-master-version="2.2"]',1)
replace('web/src/ai-project/project-presentation.js','<a href="/src/ai-project/PROJECTS/REQUIREMENTS/'+ 'SAQR_MASTER_PROPOSAL_V2_0_2026-10-19.md">Archived Master v2.0</a>',
    '<a href="/src/ai-project/PROJECTS/REQUIREMENTS/'+OLD+'.md">Archived Master v2.1</a> · <a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_0_2026-10-19.md">Archived Master v2.0</a>',1)
context_path=APP/'PROJECTS/REQUIREMENTS/project-context.json';context=read_json(context_path)
for link in context['links']:
    if link['label']=='Master Proposal':
        link['href']=link['href'].replace(OLD+'.md',NEW+'.md')
        link['note']='Approved active Master v2.2: four clarified issues; v2.1, v2.0 and v1.10 preserved in the archive.'
write_json(context_path,context)

# Reference metadata only: all eleven sections, independent questions and protocols stay unchanged.
production_path=APP/'PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json'
production=read_json(production_path);prior_production=copy.deepcopy(production)
production['methodsReference'].update(version='2.2',source=NEW_SOURCE,sha256=new_hash)
production['methodsReference']['previousReference']=dict(version='2.1',source=OLD_SOURCE,sha256=approved['sourceSha256'],status='archived; original method provenance retained')
production['referencesHtml']=production['referencesHtml'].replace(OLD+'.md',NEW+'.md').replace('>Master Proposal v2.1</a>','>Master Proposal v2.2</a>')
assert production['sections']==prior_production['sections']
write_json(production_path,production)
prod_bundle=APP/'sourcing-production-data.js';s=prod_bundle.read_text();data=json.loads(s.split('window.MAAI_PRODUCTION_PROPOSAL = ',1)[1].rsplit(';',1)[0])
data['methodsReference']=copy.deepcopy(production['methodsReference']);data['referencesHtml']=production['referencesHtml'];data['sourceHash']=sha(production_path.read_bytes())
prod_bundle.write_text(s.split('window.MAAI_PRODUCTION_PROPOSAL = ',1)[0].replace('Master v2.1','Master v2.2')+'window.MAAI_PRODUCTION_PROPOSAL = '+json.dumps(data,ensure_ascii=False,indent=2)+';\n')
replace('docs/assessments/ai_in_production/requirements-checklist.md','Master Proposal v2.1','Master Proposal v2.2',1)
replace('docs/assessments/ai_in_production/requirements-checklist.md',OLD+'.md',NEW+'.md',1)

lock=copy.deepcopy(old_lock)
for k in ['activeCopies','approvedReview']:lock.pop(k,None)
lock.update(status='active Master v2.2 approved by the user; faculty/results/live release separate; reranking remains planned',recorded='2026-10-20',referenceVersion='2.2',
    canonicalPath=NEW_SOURCE,canonicalSha256=new_hash,readerProjection=dict(path=str(reader_path.relative_to(ROOT)),sha256=sha(reader_path.read_bytes())),
    previousReference=dict(path=OLD_SOURCE,sha256=approved['sourceSha256']),archiveRecord=str((archive/'ARCHIVE.json').relative_to(ROOT)),
    approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),approvedReview=dict(path=str((REVIEW/'changes.json').relative_to(ROOT)),sha256=sha((REVIEW/'changes.json').read_bytes())),
    previousSourceLock=dict(path=str(OLD_LOCK.relative_to(ROOT)),sha256=sha(OLD_LOCK.read_bytes())))
lock['documentNavigation']['mainSubmission']='Master Proposal v2.2 is the intended AI in Production submission; not submitted or faculty approved.'
lock['documentNavigation']['bodyPolicy']='Course, academic-plan, NLP and appendix bodies unchanged. Four approved Master clarifications applied in v2.2; reranking remains planned.'
NEW_LOCK.parent.mkdir(exist_ok=False);write_json(NEW_LOCK,lock)
write_json(GOV/'APPROVED_SCOPE.json',dict(approved='2026-10-20',
    userInstruction='ok approved, apply the four fixes and make v2.2 the active Master. archive v2.1, update the professor comments, keep course text unchanged and don’t touch the other chat’s reranking work.',
    approvedChanges=str((REVIEW/'changes.json').relative_to(ROOT)),approvedChangesSha256=sha((REVIEW/'changes.json').read_bytes()),
    priorSource=dict(path=OLD_SOURCE,sha256=approved['sourceSha256']),activeSource=dict(path=NEW_SOURCE,sha256=new_hash,version='2.2'),
    groups=[g['id'] for g in approved['groups']],changeIds=[c['id'] for c in approved['changes']],
    requiredSynchronization=read_json(REVIEW/'scope.json')['required'],exclusions=read_json(REVIEW/'scope.json')['excluded'],
    necessaryBinding='Change the existing visual workflow selector from Master 2.1 to 2.2. No layout or proposal wording beyond the approved edits.'))
for name,digest in protected.items():assert sha((ROOT/name).read_bytes())==digest,name
for name,digest in parallel.items():assert sha((ROOT/name).read_bytes())==digest,name
write_json(GOV/'CHECKS.json',dict(status='Source adopted; professor review and final checks in progress',approvedBodyReplacements=7,
    approvedSemanticFixes=4,administrativeCoverEdits=2,activeSourceSha256=new_hash,exactApprovedSource=True,projectionRoundTripExact=True,
    v2_1ArchivedExact=True,courseSectionsUnchanged=True,otherChatFilesUnchanged=len(parallel),rerankingStatus='planned'))
print(json.dumps({'active':NEW_SOURCE,'sha256':new_hash,'bodyReplacements':7,'parallelFilesPreserved':len(parallel)}))
