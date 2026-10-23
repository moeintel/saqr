"""Adopt the exact approved 13 replacements and 2 cover edits; no runtime changes."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import ast, copy, hashlib, json, re, shutil

ROOT=Path(__file__).resolve().parents[4]
GOV=Path(__file__).resolve().parent
APP=ROOT/'web/src/ai-project'
REVIEW=ROOT/'docs/reviews/2026-10-20-master-evidence-feasibility'
PRIOR=ROOT/'docs/governance/implementation/master-v2.2-clarifications-2026-10-20'
OLD='SAQR_MASTER_PROPOSAL_V2_2_2026-10-20'
NEW='SAQR_MASTER_PROPOSAL_V2_3_2026-10-20'
OLD_SOURCE='docs/reference/'+OLD+'.md'
NEW_SOURCE='docs/reference/'+NEW+'.md'
OLD_LOCK=ROOT/'docs/governance/reference-v2.2/SOURCE_LOCK.json'
NEW_LOCK=ROOT/'docs/governance/reference-v2.3/SOURCE_LOCK.json'
sha=lambda b:hashlib.sha256(b).hexdigest()
read_json=lambda p:json.loads(p.read_text())
def write_json(p,d):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def pure(path,names,env):
    nodes=[n for n in ast.parse(path.read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),env)
    return env

approved=read_json(REVIEW/'changes.json')
old_lock=read_json(OLD_LOCK)
original=(ROOT/OLD_SOURCE).read_text()
assert sha(original.encode())==approved['sourceSha256']==old_lock['canonicalSha256']
assert len(approved['replacements'])==13 and len(approved['metadataEdits'])==2
assert not (ROOT/NEW_SOURCE).exists() and not NEW_LOCK.exists()
assert not (GOV/'BEFORE.json').exists()

# Calculate the source and reader candidate before mutating any active representation.
env=pure(ROOT/'docs/reviews/2026-10-19-master-v2-manzoor-gap-proposal/build_preview.py',
         ['inline','render'],{'escape':escape,'re':re})
render=lambda s:re.sub(r'<(/?)h([2-6])>',lambda m:'<'+m[1]+'h'+str(int(m[2])-1)+'>',env['render'](s))
convert=pure(ROOT/'docs/reviews/2026-10-19-master-proposal-v2/build_review.py',
             ['Node','Tree','descendants','md','to_md'],{'HTMLParser':HTMLParser,'re':re})
helpers=pure(ROOT/'docs/governance/implementation/master-v2.1-manzoor-adoption-2026-10-19/adopt_revision.py',
             ['Plain','plain','Elements'],{'HTMLParser':HTMLParser,'re':re})
plain,Elements=helpers['plain'],helpers['Elements']
reader=copy.deepcopy(read_json(APP/'PROJECTS/REQUIREMENTS'/(OLD+'.json')))
body=original;html_changes=[]
for c in approved['replacements']:
    assert body.count(c['before'])==1,c['id']
    body=body.replace(c['before'],c['after'],1)
    section=reader['sections'][c['section']-1];source=section['html']
    parsed=Elements(source);parsed.feed(source)
    target=plain(render(c['before']))
    tags={'tr'} if c['before'].startswith('|') else {'p','div'}
    matches=[(tag,a,b) for tag,a,b in parsed.spans if tag in tags and plain(source[a:b])==target]
    assert matches,('Missing exact reader target',c['id'])
    tag,start,end=max(matches,key=lambda x:x[2]-x[1])
    after=('<tr>'+''.join('<td>'+env['inline'](x.strip())+'</td>' for x in c['after'].strip('|').split('|'))+'</tr>') if tag=='tr' else render(c['after'])
    assert plain(after)==plain(render(c['after'])),c['id']
    section['html']=source[:start]+after+source[end:]
    html_changes.append(dict(id=c['id'],section=c['section'],before=source[start:end],after=after))
for e in approved['metadataEdits']:
    assert body.count(e['before'])==1
    body=body.replace(e['before'],e['after'],1)
assert body==(REVIEW/'proposed-master-v2.3.txt').read_text()
assert sha(body.encode())==approved['proposedSha256']
parts=list(re.finditer(r'^## (\d+)\. (.+)$',body,re.M))
for i,match in enumerate(parts):
    end=parts[i+1].start() if i+1<len(parts) else body.index('## References')
    assert convert['to_md'](reader['sections'][i]['html'])==body[match.end():end].strip(),('Reader round trip',i+1)
for n in [12,13]:
    assert reader['sections'][n-1]==read_json(APP/'PROJECTS/REQUIREMENTS'/(OLD+'.json'))['sections'][n-1]
new_hash=sha(body.encode())

controlled=[
    'AGENTS.md','README.md','docs/REPOSITORY_AUTHORITY.md','docs/architecture.md',
    'docs/assessments/ai_in_production/requirements-checklist.md','web/src/settings-definition.js',
    'web/src/ai-project/index.html','web/src/ai-project/project-data.js','web/src/ai-project/project-body.js',
    'web/src/ai-project/project-workspace.js','web/src/ai-project/project-presentation.js',
    'web/src/ai-project/sourcing-production-data.js',
    'web/src/ai-project/PROJECTS/IDEAS/harness-executive-control/project.json',
    'web/src/ai-project/PROJECTS/IDEAS/harness-executive-control.md',
    'web/src/ai-project/PROJECTS/REQUIREMENTS/project-context.json',
    'web/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json',
]
controlled += [str(p.relative_to(ROOT)) for p in (ROOT/'web/tests').glob('*.test.js')]
for folder in [ROOT/'docs/reviews/2026-10-19-ai-in-production-revision',REVIEW]:
    controlled += [str(p.relative_to(ROOT)) for p in folder.iterdir() if p.is_file()]
controlled=sorted(set(controlled))
before={}
for name in controlled:
    p=ROOT/name;target=GOV/'before'/name
    target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
    before[name]=sha(p.read_bytes())
write_json(GOV/'BEFORE.json',before)
protected={p:sha((ROOT/p).read_bytes()) for p in read_json(PRIOR/'PROTECTED_FILES.json') if p not in controlled}
for name in [OLD_SOURCE,str(OLD_LOCK.relative_to(ROOT)),
             'web/src/ai-project/PROJECTS/REQUIREMENTS/'+OLD+'.json',
             'web/src/ai-project/PROJECTS/REQUIREMENTS/'+OLD+'.md']:
    protected[name]=sha((ROOT/name).read_bytes())
write_json(GOV/'PROTECTED_FILES.json',protected)
parallel={}
for base in ['backend','config','evaluations','tests']:
    for p in (ROOT/base).rglob('*'):
        if p.is_file() and p.suffix in {'.py','.json','.toml','.md'} and not any(x in p.parts for x in ['__pycache__','.venv','.pytest_cache']):
            parallel[str(p.relative_to(ROOT))]=sha(p.read_bytes())
for folder in (ROOT/'docs/governance/implementation').glob('reranking*2026-10-*'):
    for p in folder.rglob('*'):
        if p.is_file() and 'before' not in p.relative_to(folder).parts:
            parallel[str(p.relative_to(ROOT))]=sha(p.read_bytes())
for folder in ['docs/reviews/2026-10-19-reranking-implementation','docs/reviews/2026-10-20-reranking-performance-review','docs/reviews/2026-10-20-tinybert-offline-candidate']:
    for p in (ROOT/folder).rglob('*'):
        if p.is_file():parallel[str(p.relative_to(ROOT))]=sha(p.read_bytes())
write_json(GOV/'PARALLEL_WORK_BASELINE.json',parallel)
write_json(GOV/'APPROVED_SCOPE.json',dict(approved='2026-10-20',
    userInstruction='ok approved, apply the 13 replacements and two cover edits, including the conditional endpoint plan. make v2.3 active and archive v2.2. keep course text unchanged and don’t touch the other chat’s reranking work.',
    approvedChanges=str((REVIEW/'changes.json').relative_to(ROOT)),approvedChangesSha256=sha((REVIEW/'changes.json').read_bytes()),
    approvedScope=str((REVIEW/'scope.json').relative_to(ROOT)),approvedScopeSha256=sha((REVIEW/'scope.json').read_bytes()),
    priorSource=dict(path=OLD_SOURCE,sha256=approved['sourceSha256']),activeSource=dict(path=NEW_SOURCE,version='2.3',sha256=new_hash),
    replacements=[c['id'] for c in approved['replacements']],bodyReplacements=13,coverEdits=2,
    requiredSynchronization=read_json(REVIEW/'scope.json')['requiredSynchronization'],exclusions=read_json(REVIEW/'scope.json')['exclusions'],
    conditionalEndpoint='Proposal plan only; no spending, provisioning, download, model call, confidential dispatch or live release.'))

archive=ROOT/'docs/reference/archive/v2.2';archive.mkdir(exist_ok=False)
old_reader_path=APP/'PROJECTS/REQUIREMENTS'/(OLD+'.json')
for p,name in [(ROOT/OLD_SOURCE,OLD+'.md'),(old_reader_path,OLD+'.json'),(OLD_LOCK,'SOURCE_LOCK.json')]:
    shutil.copyfile(p,archive/name)
archive_record=dict(status='archived',archived='2026-10-20',reason='Superseded by the 13 approved replacements and two cover edits in Master v2.3.',
    retainedVersionedPath=OLD_SOURCE,archiveCopy=str((archive/(OLD+'.md')).relative_to(ROOT)),sha256=approved['sourceSha256'],
    readerProjection=dict(path=str((archive/(OLD+'.json')).relative_to(ROOT)),sha256=sha(old_reader_path.read_bytes())),
    sourceLock=str(OLD_LOCK.relative_to(ROOT)),preservedLockSha256=sha(OLD_LOCK.read_bytes()),
    replacedBy=dict(path=NEW_SOURCE,sha256=new_hash),policy='Original v2.2 source, reader and lock remain immutable.')
write_json(archive/'ARCHIVE.json',archive_record)
(ROOT/NEW_SOURCE).write_text(body);(APP/'PROJECTS/REQUIREMENTS'/(NEW+'.md')).write_text(body)
reader.update(version='2.3',status='Active Master Proposal approved 20 October 2026; v2.2 archived.',source=NEW_SOURCE,sourceHash=new_hash,
    approvedReview=str((REVIEW/'changes.json').relative_to(ROOT)),approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),rerankingStatus='planned')
reader_path=APP/'PROJECTS/REQUIREMENTS'/(NEW+'.json');write_json(reader_path,reader)
write_json(GOV/'PROJECTION_REPLACEMENTS.json',html_changes)

idea_path=APP/'PROJECTS/IDEAS/harness-executive-control/project.json';idea=read_json(idea_path);old_idea=copy.deepcopy(idea)
full=idea['completeProposal'];full.update(source='/src/ai-project/PROJECTS/REQUIREMENTS/'+NEW+'.md',referenceVersion='2.3',sourceMarkdown=body,sourceHash=new_hash,
    sections=copy.deepcopy(reader['sections']),referencesHtml=reader['referencesHtml'],previousReference=archive_record,
    approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),
    exportStatus='Existing PDFs and PPT retain their prior approved versions; v2.3 is the active editable Master. No exports regenerated.')
assert {k:v for k,v in idea.items() if k!='completeProposal'}=={k:v for k,v in old_idea.items() if k!='completeProposal'}
write_json(idea_path,idea)
bundle=APP/'project-data.js';catalog=json.loads(bundle.read_text().split('window.MAAI_PROJECTS = ',1)[1].rsplit(';',1)[0])
for item in catalog['ideas']:
    if item.get('slug')==idea['slug'] and item.get('collection')=='current':item['completeProposal']=copy.deepcopy(full)
bundle.write_text('// Controlled local project catalogue; active Master v2.3, historical decisions preserved.\nwindow.MAAI_PROJECTS = '+json.dumps(catalog,ensure_ascii=False,indent=2)+';\n')

def replace(name,before,after,count=None):
    p=ROOT/name;s=p.read_text();assert before in s,(name,before)
    p.write_text(s.replace(before,after) if count is None else s.replace(before,after,count))
for name in ['AGENTS.md','README.md','docs/REPOSITORY_AUTHORITY.md','web/src/ai-project/PROJECTS/IDEAS/harness-executive-control.md']:
    p=ROOT/name;s=p.read_text().replace(OLD+'.md',NEW+'.md').replace('reference-v2.2/SOURCE_LOCK.json','reference-v2.3/SOURCE_LOCK.json')
    s=s.replace('Master Proposal v2.2','Master Proposal v2.3').replace('Master v2.2 is the active','Master v2.3 is the active').replace('approved Master v2.2','approved Master v2.3').replace('v2.2 / core','v2.3 / core')
    p.write_text(s)
replace('AGENTS.md','Master v2.1 is archived at','Master v2.2 is archived at `docs/reference/archive/v2.2/`; v2.1 is archived at',1)
replace('docs/REPOSITORY_AUTHORITY.md','Master v2.1 and v2.0 are archived with its source/projection/lock bytes preserved.','Master v2.2, v2.1 and v2.0 are archived with their source/projection/lock bytes preserved.',1)
replace('docs/architecture.md','Current proposal authority: `'+OLD_SOURCE+'` (approved v2.2)','Current proposal authority: `'+NEW_SOURCE+'` (approved v2.3)',1)
replace('web/src/settings-definition.js',"source: '"+OLD_SOURCE+"',\n  sha256: '"+approved['sourceSha256']+"',","source: '"+NEW_SOURCE+"',\n  sha256: '"+new_hash+"',",1)
replace('web/src/ai-project/index.html','Reference 2.2 · Updated 20 October 2026','Reference 2.3 · Updated 20 October 2026',1)
replace('web/src/ai-project/index.html','20261020-master-v22','20261020-master-v23')
replace('web/src/ai-project/project-workspace.js','Master v2.2','Master v2.3')
replace('web/src/ai-project/project-workspace.js','v2.1, v2.0 and v1.10 archived','v2.2, v2.1, v2.0 and v1.10 archived')
replace('web/src/ai-project/project-body.js','[data-master-version="2.2"]','[data-master-version="2.3"]',1)
needle='<a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_1_2026-10-19.md">Archived Master v2.1</a>'
replace('web/src/ai-project/project-presentation.js',needle,'<a href="/src/ai-project/PROJECTS/REQUIREMENTS/'+OLD+'.md">Archived Master v2.2</a> · '+needle,1)
context_path=APP/'PROJECTS/REQUIREMENTS/project-context.json';context=read_json(context_path)
for link in context['links']:
    if link['label']=='Master Proposal':
        link['href']=link['href'].replace(OLD+'.md',NEW+'.md')
        link['note']='Approved active Master v2.3: 13 replacements and two cover edits, including the conditional endpoint plan; v2.2 and earlier versions preserved in the archive.'
write_json(context_path,context)
production_path=APP/'PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json'
production=read_json(production_path);prior_production=copy.deepcopy(production)
production['methodsReference'].update(version='2.3',source=NEW_SOURCE,sha256=new_hash)
production['methodsReference']['previousReference']=dict(version='2.2',source=OLD_SOURCE,sha256=approved['sourceSha256'],status='archived; original method provenance retained')
production['referencesHtml']=production['referencesHtml'].replace(OLD+'.md',NEW+'.md').replace('>Master Proposal v2.2</a>','>Master Proposal v2.3</a>')
assert production['sections']==prior_production['sections'];write_json(production_path,production)
prod_bundle=APP/'sourcing-production-data.js';s=prod_bundle.read_text();data=json.loads(s.split('window.MAAI_PRODUCTION_PROPOSAL = ',1)[1].rsplit(';',1)[0])
data['methodsReference']=copy.deepcopy(production['methodsReference']);data['referencesHtml']=production['referencesHtml'];data['sourceHash']=sha(production_path.read_bytes())
prod_bundle.write_text(s.split('window.MAAI_PRODUCTION_PROPOSAL = ',1)[0].replace('Master v2.2','Master v2.3')+'window.MAAI_PRODUCTION_PROPOSAL = '+json.dumps(data,ensure_ascii=False,indent=2)+';\n')
replace('docs/assessments/ai_in_production/requirements-checklist.md','Master Proposal v2.2','Master Proposal v2.3',1)
replace('docs/assessments/ai_in_production/requirements-checklist.md',OLD+'.md',NEW+'.md',1)

lock=copy.deepcopy(old_lock)
for k in ['activeCopies','approvedReview']:lock.pop(k,None)
lock.update(status='active Master v2.3 approved by the user; conditional endpoint plan only; faculty/results/live release separate; reranking remains planned',recorded='2026-10-20',referenceVersion='2.3',
    canonicalPath=NEW_SOURCE,canonicalSha256=new_hash,readerProjection=dict(path=str(reader_path.relative_to(ROOT)),sha256=sha(reader_path.read_bytes())),
    previousReference=dict(path=OLD_SOURCE,sha256=approved['sourceSha256']),archiveRecord=str((archive/'ARCHIVE.json').relative_to(ROOT)),
    approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),approvedReview=dict(path=str((REVIEW/'changes.json').relative_to(ROOT)),sha256=sha((REVIEW/'changes.json').read_bytes())),
    previousSourceLock=dict(path=str(OLD_LOCK.relative_to(ROOT)),sha256=sha(OLD_LOCK.read_bytes())))
lock['documentNavigation']['mainSubmission']='Master Proposal v2.3 is the intended AI in Production submission; not submitted or faculty approved.'
lock['documentNavigation']['bodyPolicy']='Course, academic-plan, NLP and appendix bodies unchanged. Approved 13 replacements and two cover edits applied in v2.3; endpoint conditional and reranking planned.'
NEW_LOCK.parent.mkdir(exist_ok=False);write_json(NEW_LOCK,lock)
for name,digest in protected.items():assert sha((ROOT/name).read_bytes())==digest,name
for name,digest in parallel.items():assert sha((ROOT/name).read_bytes())==digest,name
write_json(GOV/'CHECKS.json',dict(status='Source adopted; professor review and final checks in progress',approvedBodyReplacements=13,
    coverEdits=2,activeSourceSha256=new_hash,exactApprovedSource=True,projectionRoundTripExact=True,
    v2_2ArchivedExact=True,courseSectionsUnchanged=True,otherChatFilesUnchanged=len(parallel),rerankingStatus='planned'))
print(json.dumps({'active':NEW_SOURCE,'sha256':new_hash,'bodyReplacements':13,'parallelFilesPreserved':len(parallel)},indent=2))
