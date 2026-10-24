"""Apply Moe's approved course-adoption wording and current reference bindings."""
from pathlib import Path
from html import escape
import ast, copy, hashlib, json, re, shutil, subprocess

GOV=Path(__file__).resolve().parent
ROOT=GOV.parents[3]
REVIEW=ROOT/'docs/reviews/2026-10-23-master-course-adoption'
APP=ROOT/'web/src/ai-project'
OLD='SAQR_MASTER_PROPOSAL_V2_5_2026-10-20'
NEW='SAQR_MASTER_PROPOSAL_V2_6_2026-10-23'
OLD_SOURCE='docs/reference/'+OLD+'.md'
NEW_SOURCE='docs/reference/'+NEW+'.md'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
def replace(path,before,after,count=1):
    text=path.read_text();assert text.count(before)>=count,(str(path),before[:100])
    path.write_text(text.replace(before,after,count))

approved=read(REVIEW/'changes.json');scope=read(REVIEW/'scope.json')
assert not (GOV/'BEFORE.json').exists(),'Do not replay an adoption'
assert sha(ROOT/OLD_SOURCE)==approved['sourceSha256']
assert sha(REVIEW/'proposed-master-v2.6.md')==approved['proposedSha256']
for path,digest in scope['protectedHashes'].items():assert sha(ROOT/path)==digest,path
candidate=(ROOT/OLD_SOURCE).read_text()
for item in approved['changes']:
    assert candidate.count(item['before'])==1,item['id']
    candidate=candidate.replace(item['before'],item['after'],1)
assert candidate==(REVIEW/'proposed-master-v2.6.md').read_text()
for item in approved['activationMetadata']:
    assert candidate.count(item['before'])==1
    candidate=candidate.replace(item['before'],item['after'],1)
final_hash=hashlib.sha256(candidate.encode()).hexdigest()
controlled={path for group in scope['requiredSynchronization'] if group['kind']=='Required after approval' for path in group['paths'] if (ROOT/path).is_file()}
controlled.update(scope['protectedHashes'])
for path in sorted(controlled):
    target=GOV/'before'/path;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/path,target)
write(GOV/'BEFORE.json',{path:sha(ROOT/path) for path in sorted(controlled)})
listed={p for p in subprocess.check_output(['git','ls-files','-co','--exclude-standard','-z'],cwd=ROOT).decode().split('\0') if p}
parallel={p:sha(ROOT/p) for p in sorted(listed) if (ROOT/p).is_file() and
          (p.startswith(('backend/','config/','deploy/','evaluations/','tests/','web/src/agents/')) or p=='five-agents-concepts.html') and '__pycache__' not in Path(p).parts}
write(GOV/'PARALLEL_WORK_BASELINE.json',parallel)
write(GOV/'APPROVED_SCOPE.json',dict(status='Explicitly approved by Moe',date='2026-10-23',
    userAnswer='Approve draft and required synchronization',
    question='Approve the exact proposed Master v2.6 and synchronization scope; preserve v2.5; interpret W01.05 Test first as the bounded class comparison; runtime implementation and experiments remain separate.',
    review=dict(path=str(REVIEW.relative_to(ROOT)),changesSha256=sha(REVIEW/'changes.json'),scopeSha256=sha(REVIEW/'scope.json'),proposedSha256=approved['proposedSha256']),
    previousMaster=dict(path=OLD_SOURCE,version='2.5',sha256=approved['sourceSha256']),
    activeMaster=dict(path=NEW_SOURCE,version='2.6',sha256=final_hash),
    bodyChanges=16,coverChanges=3,activationMetadata=approved['activationMetadata'],
    requiredSynchronization=scope['requiredSynchronization'],
    necessaryTestSynchronization='A new test helper records exact approved document successors without changing the other chat’s existing successor helper. Historical v2.5 reader tests use preserved snapshots; new v2.6 tests cover the active reader.',
    exclusions=scope['notChanged']))

# Preserve the exact predecessor before creating the new source and lock.
old_lock_path=ROOT/'docs/governance/reference-v2.5/SOURCE_LOCK.json'
old_lock=read(old_lock_path)
archive=ROOT/'docs/reference/archive/v2.5';archive.mkdir(exist_ok=False)
old_reader_path=ROOT/old_lock['readerProjection']['path']
for path,name in [(ROOT/OLD_SOURCE,OLD+'.md'),(old_reader_path,OLD+'.json'),(old_lock_path,'SOURCE_LOCK.json')]:shutil.copyfile(path,archive/name)
archive_record=dict(status='archived',archived='2026-10-23',reason='Superseded by Moe-approved Master v2.6 course adoption.',
    retainedVersionedPath=OLD_SOURCE,archiveCopy=str((archive/(OLD+'.md')).relative_to(ROOT)),sha256=approved['sourceSha256'],
    readerProjection=dict(path=str((archive/(OLD+'.json')).relative_to(ROOT)),sha256=sha(old_reader_path)),
    sourceLock=str(old_lock_path.relative_to(ROOT)),preservedLockSha256=sha(old_lock_path),
    replacedBy=dict(path=NEW_SOURCE,sha256=final_hash),policy='Retain original v2.5 source, reader and lock bytes at their original and archive paths.')
write(archive/'ARCHIVE.json',archive_record)
(ROOT/NEW_SOURCE).write_text(candidate)
(APP/'PROJECTS/REQUIREMENTS'/(NEW+'.md')).write_text(candidate)

# Reuse the existing renderer without executing its adoption/build side effects.
renderer=ROOT/'docs/reviews/2026-10-20-master-editorial-rewrite/build_review.py'
env={'escape':escape,'re':re};functions=[n for n in ast.parse(renderer.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in {'inline','render'}]
exec(compile(ast.Module(body=functions,type_ignores=[]),str(renderer),'exec'),env)
render=env['render']
def section_render(text):
    return re.sub(r'<(/?)h([3-6])(?=[ >])',lambda m:'<'+m[1]+'h'+str(int(m[2])-1),render(text))
starts=list(re.finditer(r'^## (.+)$',candidate,re.M))
reader=read(old_reader_path)
changed_sections={int(item['section']) for item in approved['changes'] if item['section'].isdigit()}
for number in changed_sections:
    item=reader['sections'][number-1];start=starts[number-1];end=starts[number]
    item['html']=section_render(candidate[start.end():end.start()])
old_notes=copy.deepcopy(reader['technicalNotes'])
for item in approved['changes']:
    if not item['section'].startswith('Technical note '):continue
    letter=item['section'].split()[-1];note=next(n for n in reader['technicalNotes'] if n['letter']==letter)
    a,b=render(item['before']).strip(),render(item['after']).strip()
    assert note['html'].count(a)==1,item['id'];note['html']=note['html'].replace(a,b,1)
for before,after in zip(old_notes,reader['technicalNotes']):
    if before['html']!=after['html']:
        assert reader['technicalNotesHtml'].count(before['html'])==1
        reader['technicalNotesHtml']=reader['technicalNotesHtml'].replace(before['html'],after['html'],1)
reader.update(version='2.6',date='2026-10-23',status='Active Master approved by Moe; v2.5 archived.',source=NEW_SOURCE,
    sourceHash=final_hash,approvedReview=str((REVIEW/'changes.json').relative_to(ROOT)),
    approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),rerankingStatus='implemented-local-trial; independent promotion pending')
new_reader_path=APP/'PROJECTS/REQUIREMENTS'/(NEW+'.json');write(new_reader_path,reader)
idea_path=APP/'PROJECTS/IDEAS/harness-executive-control/project.json';idea=read(idea_path);full=idea['completeProposal']
full.update(source='/src/ai-project/PROJECTS/REQUIREMENTS/'+NEW+'.md',referenceVersion='2.6',sourceMarkdown=candidate,
    sourceHash=final_hash,sections=copy.deepcopy(reader['sections']),technicalNotes=copy.deepcopy(reader['technicalNotes']),
    technicalNotesHtml=reader['technicalNotesHtml'],previousReference=archive_record,
    approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),exportStatus=full['exportStatus'].replace('v2.5','v2.6'))
write(idea_path,idea)
bundle=APP/'project-data.js';prefix,payload=bundle.read_text().split('window.MAAI_PROJECTS = ',1);catalogue=json.loads(payload.rsplit(';',1)[0])
for current in catalogue['ideas']:
    if current.get('slug')==idea['slug'] and current.get('collection')=='current':current['completeProposal']=copy.deepcopy(full)
bundle.write_text(prefix.replace('Master v2.5','Master v2.6')+'window.MAAI_PROJECTS = '+json.dumps(catalogue,ensure_ascii=False,indent=2)+';\n')

# Current source/version labels only. Leave dated implementation sections intact.
for name in ['README.md','web/src/ai-project/PROJECTS/IDEAS/harness-executive-control.md']:
    path=ROOT/name;text=path.read_text().replace(OLD+'.md',NEW+'.md').replace('Master Proposal v2.5','Master Proposal v2.6').replace('approved Master v2.5','approved Master v2.6');path.write_text(text)
path=ROOT/'AGENTS.md';text=path.read_text();old_para=next(p for p in text.split('\n\n') if p.startswith('The active Master Proposal is'))
new_para=old_para.replace(OLD+'.md',NEW+'.md').replace('reference-v2.5/SOURCE_LOCK.json','reference-v2.6/SOURCE_LOCK.json').replace('Master v2.4 is archived at','Master v2.5 is archived at `docs/reference/archive/v2.5/`; v2.4 is archived at')
new_para=new_para.replace('The approved Master keeps reranking marked as planned; separate implementation work does not automatically revise that proposal status.','The approved Master records hybrid/TinyBERT as implemented and enabled for the separately approved local trial; independent quality promotion and deployment remain pending. Proposal approval does not authorize wider runtime changes.')
replace(path,old_para,new_para)
path=ROOT/'docs/architecture.md';text=path.read_text();old_para=next(p for p in text.split('\n\n') if p.startswith('Current proposal authority:'))
replace(path,old_para,old_para.replace(OLD+'.md',NEW+'.md').replace('approved v2.5','approved v2.6').replace('The Master retains reranking as planned; current implementation work and live-release evidence remain separate.','The Master records the approved local hybrid/TinyBERT trial; independent quality promotion, target deployment and wider live release remain separate.'))
path=ROOT/'docs/REPOSITORY_AUTHORITY.md';text=path.read_text();text=text.replace('Master Proposal v2.5 (approved 20 October 2026)','Master Proposal v2.6 (approved 23 October 2026)').replace(OLD+'.md',NEW+'.md').replace('reference-v2.5/SOURCE_LOCK.json','reference-v2.6/SOURCE_LOCK.json')
text=text.replace('Master v2.5 is the active approved product proposal. Master v2.4,','Master v2.6 is the active approved product proposal. Master v2.5, v2.4,').replace('Reranking remains planned in that proposal; parallel implementation work and any promotion are separately governed.','The proposal records implemented local hybrid/TinyBERT activation; independent quality promotion and wider deployment remain separately governed.');path.write_text(text)
replace(ROOT/'web/src/settings-definition.js',"source: '"+OLD_SOURCE+"',\n  sha256: '"+approved['sourceSha256']+"',","source: '"+NEW_SOURCE+"',\n  sha256: '"+final_hash+"',")
replace(APP/'index.html','Reference 2.5 · Updated 20 October 2026','Reference 2.6 · Updated 23 October 2026')
replace(APP/'index.html','20261020-master-v25','20261023-master-v26')
path=APP/'project-workspace.js';text=path.read_text().replace('Master v2.5','Master v2.6').replace('v2.4, v2.3, v2.2, v2.1, v2.0 and v1.10 archived','v2.5, v2.4, v2.3, v2.2, v2.1, v2.0 and v1.10 archived').replace('Reranking remains planned in the approved proposal. Live operations remain disabled.','Hybrid/TinyBERT are enabled for the approved local trial; independent quality promotion remains pending. Live communication retains separate release gates.');path.write_text(text)
replace(APP/'project-body.js','[data-master-version="2.5"]','[data-master-version="2.6"]')
needle='<a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_4_2026-10-20.md">Archived Master v2.4</a>'
replace(APP/'project-presentation.js',needle,'<a href="/src/ai-project/PROJECTS/REQUIREMENTS/'+OLD+'.md">Archived Master v2.5</a> · '+needle)
context_path=APP/'PROJECTS/REQUIREMENTS/project-context.json';context=read(context_path)
for link in context['links']:
    if link['label']=='Master Proposal':
        link['href']=link['href'].replace(OLD+'.md',NEW+'.md');link['note']='Approved active Master v2.6: course adoption, GPU-first comparison and dated local implementation; v2.5 and earlier references preserved.'
write(context_path,context)
production_path=APP/'PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json';production=read(production_path);prior_sections=copy.deepcopy(production['sections'])
production['methodsReference'].update(version='2.6',source=NEW_SOURCE,sha256=final_hash,previousReference=dict(version='2.5',source=OLD_SOURCE,sha256=approved['sourceSha256'],status='archived; original method provenance retained'))
production['referencesHtml']=production['referencesHtml'].replace(OLD+'.md',NEW+'.md').replace('>Master Proposal v2.5</a>','>Master Proposal v2.6</a>');write(production_path,production)
path=APP/'sourcing-production-data.js';prefix,payload=path.read_text().split('window.MAAI_PRODUCTION_PROPOSAL = ',1);data=json.loads(payload.rsplit(';',1)[0]);data['methodsReference']=copy.deepcopy(production['methodsReference']);data['referencesHtml']=production['referencesHtml'];data['sourceHash']=sha(production_path)
path.write_text(prefix.replace('Master v2.5','Master v2.6')+'window.MAAI_PRODUCTION_PROPOSAL = '+json.dumps(data,ensure_ascii=False,indent=2)+';\n')
assert production['sections']==prior_sections
path=ROOT/'docs/assessments/ai_in_production/requirements-checklist.md';text=path.read_text();first,rest=text.split('\n',1);first=first.replace('approved 20 October 2026','approved 23 October 2026').replace('Master Proposal v2.5','Master Proposal v2.6').replace(OLD+'.md',NEW+'.md');path.write_text(first+'\n'+rest)

new_lock=copy.deepcopy(old_lock);new_lock.pop('activeCopies',None)
new_lock.update(status='active Master v2.6 approved by Moe; course adoption and local implementation status; independent quality and release gates retained',
    recorded='2026-10-23',referenceVersion='2.6',canonicalPath=NEW_SOURCE,canonicalSha256=final_hash,
    readerProjection=dict(path=str(new_reader_path.relative_to(ROOT)),sha256=sha(new_reader_path)),
    previousReference=dict(path=OLD_SOURCE,sha256=approved['sourceSha256']),archiveRecord=str((archive/'ARCHIVE.json').relative_to(ROOT)),
    approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),
    approvedReview=dict(path=str((REVIEW/'changes.json').relative_to(ROOT)),sha256=sha(REVIEW/'changes.json')),
    previousSourceLock=dict(path=str(old_lock_path.relative_to(ROOT)),sha256=sha(old_lock_path)),
    reranking='Implemented and locally enabled by separate prior approval; independent quality promotion pending.')
new_lock['documentNavigation']['mainSubmission']='Master Proposal v2.6 is the intended AI in Production submission; not submitted or faculty approved.'
new_lock['documentNavigation']['bodyPolicy']='Only the approved course-adoption patch and cover activation metadata. Separate course, Academic plan, Applied NLP and Supporting bodies, exports and runtime remain unchanged.'
new_lock_path=ROOT/'docs/governance/reference-v2.6/SOURCE_LOCK.json';assert not new_lock_path.exists();write(new_lock_path,new_lock)
for path,digest in parallel.items():assert sha(ROOT/path)==digest,path
write(GOV/'CORE_ADOPTION.json',dict(active=NEW_SOURCE,sha256=final_hash,archive='v2.5',otherChatFilesExact=len(parallel),status='Core adopted; review synchronization and verification follow'))
print(json.dumps(read(GOV/'CORE_ADOPTION.json'),indent=2))
