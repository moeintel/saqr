"""Apply only the explicitly approved simple-example replacements and current bindings."""
from pathlib import Path
from html import escape
import ast,copy,hashlib,json,re,shutil,subprocess
ROOT=Path(__file__).resolve().parents[4];GOV=Path(__file__).resolve().parent
PREVIEW=ROOT/'docs/reviews/2026-10-20-simple-commencement-example'
APP=ROOT/'web/src/ai-project';PROF=ROOT/'docs/reviews/2026-10-19-ai-in-production-revision'
READY=ROOT/'docs/reviews/2026-10-20-master-v2.4-manzoor-readiness'
PRIOR=ROOT/'docs/governance/implementation/master-v2.4-editorial-adoption-2026-10-20'
OLD='SAQR_MASTER_PROPOSAL_V2_4_2026-10-20';NEW=OLD.replace('V2_4','V2_5')
OLD_SOURCE='docs/reference/'+OLD+'.md';NEW_SOURCE='docs/reference/'+NEW+'.md'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
def write(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def replace(p,a,b,count=None):
 s=p.read_text();assert a in s,(str(p),a[:100]);p.write_text(s.replace(a,b) if count is None else s.replace(a,b,count))
def pure_renderer():
 path=ROOT/'docs/reviews/2026-10-20-master-editorial-rewrite/build_review.py'
 ns=[n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in {'inline','render'}]
 env={'escape':escape,'re':re};exec(compile(ast.Module(body=ns,type_ignores=[]),str(path),'exec'),env);return env['render']
render=pure_renderer();approved=read(PREVIEW/'changes.json');scope=read(PREVIEW/'scope.json')
lockpath=ROOT/'docs/governance/reference-v2.4/SOURCE_LOCK.json';lock=read(lockpath)
assert sha(ROOT/OLD_SOURCE)==approved['sourceSha256']==lock['canonicalSha256']
candidate=(PREVIEW/'proposed-master-v2.5.md').read_text()
assert hashlib.sha256(candidate.encode()).hexdigest()==approved['proposedSha256']
expected=(ROOT/OLD_SOURCE).read_text()
for c in approved['bodyReplacements']+approved['metadataEdits']:
 assert expected.count(c['before'])==1;c_before=c['before'];expected=expected.replace(c_before,c['after'],1)
assert expected==candidate
assert not (GOV/'BEFORE.json').exists() and not (ROOT/NEW_SOURCE).exists()
# Preserve the current checkout, never use Git HEAD to overwrite parallel work.
listed=set(p for p in subprocess.check_output(['git','ls-files','-co','--exclude-standard','-z'],cwd=ROOT).decode().split('\0') if p)
listed={p for p in listed if (ROOT/p).is_file() and not p.startswith(str(GOV.relative_to(ROOT))+'/')}
write(GOV/'REPOSITORY_BASELINE.json',{p:sha(ROOT/p) for p in sorted(listed)})
controlled={p for group in scope['affectedRepresentations'].values() for p in group if (ROOT/p).is_file()}
controlled.add('web/tests/command-refinement.test.js') # Required exact-copy manifest chain; no behavior change.
controlled.update(str(p.relative_to(ROOT)) for p in PREVIEW.iterdir() if p.is_file())
controlled.update([OLD_SOURCE,str(lockpath.relative_to(ROOT)),str((APP/'PROJECTS/REQUIREMENTS'/(OLD+'.json')).relative_to(ROOT)),str((APP/'PROJECTS/REQUIREMENTS'/(OLD+'.md')).relative_to(ROOT))])
for p in controlled:
 target=GOV/'before'/p;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/p,target)
write(GOV/'BEFORE.json',{p:sha(ROOT/p) for p in sorted(controlled)})
parallel=set(read(PRIOR/'PARALLEL_WORK_BASELINE.json'))|{p for p in listed if p.startswith(('backend/','config/','evaluations/','tests/')) or any(w in p.lower() for w in ['reranking','hybrid-search','benchmark'])}
parallel={p:sha(ROOT/p) for p in sorted(parallel) if (ROOT/p).is_file() and '__pycache__' not in Path(p).parts}
write(GOV/'PARALLEL_WORK_BASELINE.json',parallel)
protected={p:sha(ROOT/p) for p in read(PRIOR/'PROTECTED_FILES.json') if (ROOT/p).is_file()}
for p in [OLD_SOURCE,str(lockpath.relative_to(ROOT)),str((APP/'PROJECTS/REQUIREMENTS'/(OLD+'.json')).relative_to(ROOT)),str((APP/'PROJECTS/REQUIREMENTS'/(OLD+'.md')).relative_to(ROOT))]:protected[p]=sha(ROOT/p)
for p in (ROOT/'docs/reference/archive').rglob('*'):
 if p.is_file():protected[str(p.relative_to(ROOT))]=sha(p)
write(GOV/'PROTECTED_FILES.json',protected)
write(GOV/'APPROVED_SCOPE.json',dict(date='2026-10-20',userInstruction='ok approved, apply this simpler example to the Master and professor comments. make v2.5 active and archive v2.4. keep course text and the other chat’s reranking work unchanged',approvedChanges=dict(path=str((PREVIEW/'changes.json').relative_to(ROOT)),sha256=sha(PREVIEW/'changes.json')),approvedScope=dict(path=str((PREVIEW/'scope.json').relative_to(ROOT)),sha256=sha(PREVIEW/'scope.json')),activeSource=dict(path=NEW_SOURCE,version='2.5',sha256=approved['proposedSha256']),previousSource=dict(path=OLD_SOURCE,version='2.4',sha256=approved['sourceSha256']),bodyReplacementCount=2,coverMetadataEdits=2,professorResponseReplacements=1,requiredSynchronization=scope['requiredSynchronization'],exclusions=scope['exclusions'],necessaryAssertionSynchronization='Existing command-refinement exact-copy manifest chain also needs the v2.5 approved successor. No UI behavior or parallel-work test changes.'))
# Archive exact prior source/reader/lock before creating the successor.
archive=ROOT/'docs/reference/archive/v2.4';archive.mkdir(exist_ok=False)
readerpath=APP/'PROJECTS/REQUIREMENTS'/(OLD+'.json')
for p,name in [(ROOT/OLD_SOURCE,OLD+'.md'),(readerpath,OLD+'.json'),(lockpath,'SOURCE_LOCK.json')]:shutil.copyfile(p,archive/name)
archive_record=dict(status='archived',archived='2026-10-20',reason='Superseded by the approved simpler hypothetical example in Master v2.5.',retainedVersionedPath=OLD_SOURCE,archiveCopy=str((archive/(OLD+'.md')).relative_to(ROOT)),sha256=approved['sourceSha256'],readerProjection=dict(path=str((archive/(OLD+'.json')).relative_to(ROOT)),sha256=sha(readerpath)),sourceLock=str(lockpath.relative_to(ROOT)),preservedLockSha256=sha(lockpath),replacedBy=dict(path=NEW_SOURCE,sha256=approved['proposedSha256']),policy='Original v2.4 source, reader and source lock remain immutable.')
write(archive/'ARCHIVE.json',archive_record)
(ROOT/NEW_SOURCE).write_text(candidate);(APP/'PROJECTS/REQUIREMENTS'/(NEW+'.md')).write_text(candidate)
reader=read(readerpath);old_reader=copy.deepcopy(reader)
for c in approved['bodyReplacements']:
 section=reader['sections'][c['section']-1];a=render(c['before']).strip();b=render(c['after']).strip()
 assert section['html'].count(a)==1,(c['id'],a);section['html']=section['html'].replace(a,b,1)
reader.update(version='2.5',date='2026-10-20',status='Active Master Proposal approved 20 October 2026; v2.4 archived.',source=NEW_SOURCE,sourceHash=approved['proposedSha256'],approvedReview=str((PREVIEW/'changes.json').relative_to(ROOT)),approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),rerankingStatus='planned')
new_reader=APP/'PROJECTS/REQUIREMENTS'/(NEW+'.json');write(new_reader,reader)
idea_path=APP/'PROJECTS/IDEAS/harness-executive-control/project.json';idea=read(idea_path);full=idea['completeProposal']
full.update(source='/src/ai-project/PROJECTS/REQUIREMENTS/'+NEW+'.md',referenceVersion='2.5',sourceMarkdown=candidate,sourceHash=approved['proposedSha256'],sections=copy.deepcopy(reader['sections']),previousReference=archive_record,approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),exportStatus=full['exportStatus'].replace('v2.4','v2.5'))
write(idea_path,idea)
bundle=APP/'project-data.js';prefix,payload=bundle.read_text().split('window.MAAI_PROJECTS = ',1);catalog=json.loads(payload.rsplit(';',1)[0])
for i in catalog['ideas']:
 if i.get('slug')==idea['slug'] and i.get('collection')=='current':i['completeProposal']=copy.deepcopy(full)
bundle.write_text(prefix.replace('Master v2.4','Master v2.5')+'window.MAAI_PROJECTS = '+json.dumps(catalog,ensure_ascii=False,indent=2)+';\n')
for name in ['AGENTS.md','README.md','docs/REPOSITORY_AUTHORITY.md','web/src/ai-project/PROJECTS/IDEAS/harness-executive-control.md']:
 p=ROOT/name;s=p.read_text().replace(OLD+'.md',NEW+'.md').replace('reference-v2.4/SOURCE_LOCK.json','reference-v2.5/SOURCE_LOCK.json').replace('Master Proposal v2.4','Master Proposal v2.5').replace('Master v2.4 is the active','Master v2.5 is the active').replace('approved Master v2.4','approved Master v2.5').replace('v2.4 / core','v2.5 / core');p.write_text(s)
replace(ROOT/'AGENTS.md','Master v2.3 is archived at','Master v2.4 is archived at `docs/reference/archive/v2.4/`; v2.3 is archived at',1)
replace(ROOT/'docs/REPOSITORY_AUTHORITY.md','Master v2.3, v2.2, v2.1 and v2.0 are archived','Master v2.4, v2.3, v2.2, v2.1 and v2.0 are archived',1)
replace(ROOT/'docs/architecture.md','Current proposal authority: `'+OLD_SOURCE+'` (approved v2.4)','Current proposal authority: `'+NEW_SOURCE+'` (approved v2.5)',1)
replace(ROOT/'web/src/settings-definition.js',"source: '"+OLD_SOURCE+"',\n  sha256: '"+approved['sourceSha256']+"',","source: '"+NEW_SOURCE+"',\n  sha256: '"+approved['proposedSha256']+"',",1)
replace(APP/'index.html','Reference 2.4 · Updated 20 October 2026','Reference 2.5 · Updated 20 October 2026',1)
replace(APP/'index.html','20261020-master-v24','20261020-master-v25')
replace(APP/'project-workspace.js','Master v2.4','Master v2.5')
replace(APP/'project-workspace.js','v2.3, v2.2, v2.1, v2.0 and v1.10 archived','v2.4, v2.3, v2.2, v2.1, v2.0 and v1.10 archived')
replace(APP/'project-body.js','[data-master-version="2.4"]','[data-master-version="2.5"]',1)
needle='<a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_3_2026-10-20.md">Archived Master v2.3</a>'
replace(APP/'project-presentation.js',needle,'<a href="/src/ai-project/PROJECTS/REQUIREMENTS/'+OLD+'.md">Archived Master v2.4</a> · '+needle,1)
context_path=APP/'PROJECTS/REQUIREMENTS/project-context.json';context=read(context_path)
for link in context['links']:
 if link['label']=='Master Proposal':
  link['href']=link['href'].replace(OLD+'.md',NEW+'.md');link['note']='Approved active Master v2.5: simpler hypothetical commencement photography example; v2.4 and earlier versions preserved in the archive.'
write(context_path,context)
production_path=APP/'PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json';production=read(production_path);production_before=copy.deepcopy(production)
production['methodsReference'].update(version='2.5',source=NEW_SOURCE,sha256=approved['proposedSha256'],previousReference=dict(version='2.4',source=OLD_SOURCE,sha256=approved['sourceSha256'],status='archived; original method provenance retained'))
production['referencesHtml']=production['referencesHtml'].replace(OLD+'.md',NEW+'.md').replace('>Master Proposal v2.4</a>','>Master Proposal v2.5</a>')
assert production['sections']==production_before['sections'];write(production_path,production)
p=APP/'sourcing-production-data.js';prefix,payload=p.read_text().split('window.MAAI_PRODUCTION_PROPOSAL = ',1);data=json.loads(payload.rsplit(';',1)[0]);data['methodsReference']=copy.deepcopy(production['methodsReference']);data['referencesHtml']=production['referencesHtml'];data['sourceHash']=sha(production_path);p.write_text(prefix.replace('Master v2.4','Master v2.5')+'window.MAAI_PRODUCTION_PROPOSAL = '+json.dumps(data,ensure_ascii=False,indent=2)+';\n')
p=ROOT/'docs/assessments/ai_in_production/requirements-checklist.md';s=p.read_text().replace('Master Proposal v2.4','Master Proposal v2.5').replace(OLD+'.md',NEW+'.md');p.write_text(s)
new_lock=copy.deepcopy(lock);new_lock.pop('activeCopies',None)
new_lock.update(status='active Master v2.5 approved by the user; simpler hypothetical example; evidence/faculty/live gates unchanged; reranking remains planned',referenceVersion='2.5',canonicalPath=NEW_SOURCE,canonicalSha256=approved['proposedSha256'],readerProjection=dict(path=str(new_reader.relative_to(ROOT)),sha256=sha(new_reader)),previousReference=dict(path=OLD_SOURCE,sha256=approved['sourceSha256']),archiveRecord=str((archive/'ARCHIVE.json').relative_to(ROOT)),approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),approvedReview=dict(path=str((PREVIEW/'changes.json').relative_to(ROOT)),sha256=sha(PREVIEW/'changes.json')),previousSourceLock=dict(path=str(lockpath.relative_to(ROOT)),sha256=sha(lockpath)))
new_lock['documentNavigation']['mainSubmission']='Master Proposal v2.5 is the intended AI in Production submission; not submitted or faculty approved.'
new_lock['documentNavigation']['bodyPolicy']='Separate course, academic-plan, NLP and appendix bodies unchanged. Two approved example paragraphs simplified as v2.5; all other Master wording, study/authority/evidence gates and six technical notes retained. Reranking planned.'
new_lockpath=ROOT/'docs/governance/reference-v2.5/SOURCE_LOCK.json';assert not new_lockpath.exists();write(new_lockpath,new_lock)
for name,digest in protected.items():assert sha(ROOT/name)==digest,name
for name,digest in parallel.items():assert sha(ROOT/name)==digest,name
print(json.dumps(dict(active=NEW_SOURCE,sha256=approved['proposedSha256'],archive='v2.4',bodyReplacements=2,protected=len(protected),parallel=len(parallel)),indent=2))
