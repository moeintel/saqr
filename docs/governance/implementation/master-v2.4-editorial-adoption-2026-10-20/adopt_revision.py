"""Adopt the user-approved editorial rewrite and its current reference bindings only."""
from pathlib import Path
from html import escape
import ast, copy, hashlib, json, re, shutil, subprocess

ROOT=Path(__file__).resolve().parents[4]
GOV=Path(__file__).resolve().parent
APP=ROOT/'web/src/ai-project'
REVIEW=ROOT/'docs/reviews/2026-10-20-master-editorial-rewrite'
PRIOR=ROOT/'docs/governance/implementation/master-v2.3-evidence-feasibility-2026-10-20'
OLD='SAQR_MASTER_PROPOSAL_V2_3_2026-10-20'
NEW='SAQR_MASTER_PROPOSAL_V2_4_2026-10-20'
OLD_SOURCE='docs/reference/'+OLD+'.md'
NEW_SOURCE='docs/reference/'+NEW+'.md'
OLD_LOCK=ROOT/'docs/governance/reference-v2.3/SOURCE_LOCK.json'
NEW_LOCK=ROOT/'docs/governance/reference-v2.4/SOURCE_LOCK.json'
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_text())
def write(p,value):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
def pure(path,names,env):
    nodes=[n for n in ast.parse(path.read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),env)
    return env

approved=read(REVIEW/'changes.json');scope=read(REVIEW/'proposed-adoption-scope.json')
lock=read(OLD_LOCK);candidate=(REVIEW/'proposed-master-v2.4.md').read_text()
assert sha(candidate.encode())==approved['proposedSha256']
assert sha((ROOT/OLD_SOURCE).read_bytes())==approved['beforeSha256']==lock['canonicalSha256']
assert not (ROOT/NEW_SOURCE).exists() and not NEW_LOCK.exists() and not (GOV/'BEFORE.json').exists()
env=pure(REVIEW/'build_review.py',['inline','render','split_sections'],{'escape':escape,'re':re})
render=lambda s:re.sub(r'<(/?)h([2-6])>',lambda m:'<'+m[1]+'h'+str(int(m[2])-1)+'>',env['render'](s))
parts=env['split_sections'](candidate)
old_reader=read(APP/'PROJECTS/REQUIREMENTS'/(OLD+'.json'))
reader=copy.deepcopy(old_reader)
reader['sections']=[]
for number in range(1,14):
    block=parts[str(number)];title,body=block.split('\n',1)
    assert title.startswith('## '+str(number)+'. ')
    reader['sections'].append(dict(number=number,title=title.split('. ',1)[1],html=render(body)))
notes_header,*notes_blocks=re.split(r'(?=^### [A-F]\. )',parts['Technical notes'],flags=re.M)
note_intro=notes_header.split('\n',1)[1]
notes=[]
for block in notes_blocks:
    heading,body=block.split('\n',1);letter,title=re.match(r'^### ([A-F])\. (.+)$',heading).groups()
    notes.append(dict(letter=letter,title=title,html=render(body)))
assert len(notes)==6
reader['technicalNotes']=notes
reader['technicalNotesHtml']=render(note_intro)+'\n'+'\n'.join('<h3 id="technical-note-'+n['letter']+'">'+n['letter']+'. '+escape(n['title'])+'</h3>'+n['html'] for n in notes)
reader['referencesHtml']=render(parts['References'].split('\n',1)[1])

# Preserve all existing affected files, source locks and protected course/parallel work.
controlled=set(read(PRIOR/'BEFORE.json'))
controlled.update(p for group in scope['files'].values() if isinstance(group,list) for p in group if (ROOT/p).is_file())
controlled.update('web/'+p for p in ['src/settings-definition.js','tests/settings-experience.test.js','tests/integration-repairs.test.js'])
controlled.update(str(p.relative_to(ROOT)) for p in (ROOT/'web/tests').glob('*.test.js'))
controlled={p for p in controlled if not p.startswith('docs/reviews/2026-10-20-master-evidence-feasibility/')}
controlled.update(str(p.relative_to(ROOT)) for p in REVIEW.iterdir() if p.is_file())
before={}
for name in sorted(controlled):
    path=ROOT/name
    if not path.is_file():continue
    target=GOV/'before'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,target)
    before[name]=sha(path.read_bytes())
write(GOV/'BEFORE.json',before)
protected={p:sha((ROOT/p).read_bytes()) for p in read(PRIOR/'PROTECTED_FILES.json') if p not in controlled}
for name in [OLD_SOURCE,str(OLD_LOCK.relative_to(ROOT)),str((APP/'PROJECTS/REQUIREMENTS'/(OLD+'.json')).relative_to(ROOT)),str((APP/'PROJECTS/REQUIREMENTS'/(OLD+'.md')).relative_to(ROOT))]:
    protected[name]=sha((ROOT/name).read_bytes())
for p in (ROOT/'docs/reference/archive').rglob('*'):
    if p.is_file():protected[str(p.relative_to(ROOT))]=sha(p.read_bytes())
write(GOV/'PROTECTED_FILES.json',protected)
parallel=set(read(PRIOR/'PARALLEL_WORK_BASELINE.json'))
listed=subprocess.check_output(['git','ls-files','-co','--exclude-standard','-z'],cwd=ROOT).decode().split('\0')
parallel.update(p for p in listed if p and (p.startswith(('backend/','config/','evaluations/','tests/')) or any(t in p.lower() for t in ['reranking','hybrid-search','benchmark'])))
parallel={p:sha((ROOT/p).read_bytes()) for p in sorted(parallel) if (ROOT/p).is_file() and not p.startswith(str(GOV.relative_to(ROOT))+'/') and '__pycache__' not in Path(p).parts}
write(GOV/'PARALLEL_WORK_BASELINE.json',parallel)
write(GOV/'APPROVED_SCOPE.json',dict(approved='2026-10-20',
    userInstruction='ok approved, apply the rewrite as active Master v2.4, archive v2.3 and update the professor comments and references. keep course text and the other chat’s reranking work unchanged',
    approvedReview=str((REVIEW/'changes.json').relative_to(ROOT)),approvedReviewSha256=sha((REVIEW/'changes.json').read_bytes()),
    approvedScope=str((REVIEW/'proposed-adoption-scope.json').relative_to(ROOT)),approvedScopeSha256=sha((REVIEW/'proposed-adoption-scope.json').read_bytes()),
    priorSource=dict(path=OLD_SOURCE,sha256=approved['beforeSha256']),activeSource=dict(path=NEW_SOURCE,sha256=approved['proposedSha256'],version='2.4'),
    requiredSynchronization=scope['required'],exclusions=scope['exclusions'],
    additionalRequiredReference='Settings current Master source path/checksum and their copy assertions only; no Settings question, control or runtime change.',
    notes='Six unnumbered technical notes remain inside the approved Master; preserve thirteen numbered sections and expose notes through the existing reader/rail.'))

# Archive old bytes before publishing a successor. Old versioned source and lock stay immutable.
archive=ROOT/'docs/reference/archive/v2.3';archive.mkdir(exist_ok=False)
old_reader_path=APP/'PROJECTS/REQUIREMENTS'/(OLD+'.json')
for path,name in [(ROOT/OLD_SOURCE,OLD+'.md'),(old_reader_path,OLD+'.json'),(OLD_LOCK,'SOURCE_LOCK.json')]:shutil.copyfile(path,archive/name)
archive_record=dict(status='archived',archived='2026-10-20',reason='Superseded by the approved complete editorial rewrite in Master v2.4.',retainedVersionedPath=OLD_SOURCE,archiveCopy=str((archive/(OLD+'.md')).relative_to(ROOT)),sha256=approved['beforeSha256'],readerProjection=dict(path=str((archive/(OLD+'.json')).relative_to(ROOT)),sha256=sha(old_reader_path.read_bytes())),sourceLock=str(OLD_LOCK.relative_to(ROOT)),preservedLockSha256=sha(OLD_LOCK.read_bytes()),replacedBy=dict(path=NEW_SOURCE,sha256=approved['proposedSha256']),policy='Original v2.3 source, reader and lock remain immutable.')
write(archive/'ARCHIVE.json',archive_record)
(ROOT/NEW_SOURCE).write_text(candidate);(APP/'PROJECTS/REQUIREMENTS'/(NEW+'.md')).write_text(candidate)
reader.update(version='2.4',date='2026-10-20',status='Active Master Proposal approved 20 October 2026; v2.3 archived.',source=NEW_SOURCE,sourceHash=approved['proposedSha256'],approvedReview=str((REVIEW/'changes.json').relative_to(ROOT)),approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),rerankingStatus='planned')
reader_path=APP/'PROJECTS/REQUIREMENTS'/(NEW+'.json');write(reader_path,reader)
write(GOV/'PROJECTION_REPLACEMENTS.json',[dict(section=s['number'],before=old_reader['sections'][i]['html'],after=s['html']) for i,s in enumerate(reader['sections'])]+[dict(section='technical-notes',before=None,after=reader['technicalNotesHtml']),dict(section='references',before=old_reader['referencesHtml'],after=reader['referencesHtml'])])

idea_path=APP/'PROJECTS/IDEAS/harness-executive-control/project.json';idea=read(idea_path);old_idea=copy.deepcopy(idea)
full=idea['completeProposal'];full.update(source='/src/ai-project/PROJECTS/REQUIREMENTS/'+NEW+'.md',referenceVersion='2.4',sourceMarkdown=candidate,sourceHash=approved['proposedSha256'],sections=copy.deepcopy(reader['sections']),referencesHtml=reader['referencesHtml'],technicalNotes=copy.deepcopy(notes),technicalNotesHtml=reader['technicalNotesHtml'],previousReference=archive_record,approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),exportStatus='Existing PDFs and PPT retain their prior approved versions; v2.4 is the active editable Master. No exports regenerated.')
full['blocks']=[dict(kind='heading',level=2,text=str(s['number'])+'. '+s['title']) for s in reader['sections']]+[dict(kind='heading',level=2,text=t) for t in ['Technical notes','References']]
assert {k:v for k,v in idea.items() if k!='completeProposal'}=={k:v for k,v in old_idea.items() if k!='completeProposal'}
write(idea_path,idea)
bundle=APP/'project-data.js';catalog=json.loads(bundle.read_text().split('window.MAAI_PROJECTS = ',1)[1].rsplit(';',1)[0])
for item in catalog['ideas']:
    if item.get('slug')==idea['slug'] and item.get('collection')=='current':item['completeProposal']=copy.deepcopy(full)
bundle.write_text('// Controlled local project catalogue; active Master v2.4, historical decisions preserved.\nwindow.MAAI_PROJECTS = '+json.dumps(catalog,ensure_ascii=False,indent=2)+';\n')
def replace(name,before,after,count=None):
    p=ROOT/name;text=p.read_text();assert before in text,(name,before)
    p.write_text(text.replace(before,after) if count is None else text.replace(before,after,count))
for name in ['AGENTS.md','README.md','docs/REPOSITORY_AUTHORITY.md','web/src/ai-project/PROJECTS/IDEAS/harness-executive-control.md']:
    p=ROOT/name;text=p.read_text().replace(OLD+'.md',NEW+'.md').replace('reference-v2.3/SOURCE_LOCK.json','reference-v2.4/SOURCE_LOCK.json')
    text=text.replace('Master Proposal v2.3','Master Proposal v2.4').replace('Master v2.3 is the active','Master v2.4 is the active').replace('approved Master v2.3','approved Master v2.4').replace('v2.3 / core','v2.4 / core')
    p.write_text(text)
replace('AGENTS.md','Master v2.2 is archived at','Master v2.3 is archived at `docs/reference/archive/v2.3/`; v2.2 is archived at',1)
replace('docs/REPOSITORY_AUTHORITY.md','Master v2.2, v2.1 and v2.0 are archived','Master v2.3, v2.2, v2.1 and v2.0 are archived',1)
replace('docs/architecture.md','Current proposal authority: `'+OLD_SOURCE+'` (approved v2.3)','Current proposal authority: `'+NEW_SOURCE+'` (approved v2.4)',1)
replace('web/src/settings-definition.js',"source: '"+OLD_SOURCE+"',\n  sha256: '"+approved['beforeSha256']+"',","source: '"+NEW_SOURCE+"',\n  sha256: '"+approved['proposedSha256']+"',",1)
replace('web/src/ai-project/index.html','Reference 2.3 · Updated 20 October 2026','Reference 2.4 · Updated 20 October 2026',1)
replace('web/src/ai-project/index.html','20261020-master-v23','20261020-master-v24')
replace('web/src/ai-project/project-workspace.js','Master v2.3','Master v2.4')
replace('web/src/ai-project/project-workspace.js','v2.2, v2.1, v2.0 and v1.10 archived','v2.3, v2.2, v2.1, v2.0 and v1.10 archived')
replace('web/src/ai-project/project-body.js','[data-master-version="2.3"]','[data-master-version="2.4"]',1)
needle='<a href="/src/ai-project/PROJECTS/REQUIREMENTS/SAQR_MASTER_PROPOSAL_V2_2_2026-10-20.md">Archived Master v2.2</a>'
replace('web/src/ai-project/project-presentation.js',needle,'<a href="/src/ai-project/PROJECTS/REQUIREMENTS/'+OLD+'.md">Archived Master v2.3</a> · '+needle,1)
replace('web/src/ai-project/project-presentation.js',"${sections}${heading(full.sections.length+1,'References')}","${sections}${full.technicalNotesHtml?`${heading(full.sections.length+1,'Technical notes')}${body(full.technicalNotesHtml)}`:''}${heading(full.sections.length+(full.technicalNotesHtml?2:1),'References')}",1)
context_path=APP/'PROJECTS/REQUIREMENTS/project-context.json';context=read(context_path)
for link in context['links']:
    if link['label']=='Master Proposal':
        link['href']=link['href'].replace(OLD+'.md',NEW+'.md');link['note']='Approved active Master v2.4: complete editorial rewrite with retained technical notes; v2.3 and earlier versions preserved in the archive.'
write(context_path,context)
production_path=APP/'PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-19.json';production=read(production_path);prior_production=copy.deepcopy(production)
production['methodsReference'].update(version='2.4',source=NEW_SOURCE,sha256=approved['proposedSha256'],previousReference=dict(version='2.3',source=OLD_SOURCE,sha256=approved['beforeSha256'],status='archived; original method provenance retained'))
production['referencesHtml']=production['referencesHtml'].replace(OLD+'.md',NEW+'.md').replace('>Master Proposal v2.3</a>','>Master Proposal v2.4</a>')
assert production['sections']==prior_production['sections'];write(production_path,production)
prod_bundle=APP/'sourcing-production-data.js';text=prod_bundle.read_text();data=json.loads(text.split('window.MAAI_PRODUCTION_PROPOSAL = ',1)[1].rsplit(';',1)[0])
data['methodsReference']=copy.deepcopy(production['methodsReference']);data['referencesHtml']=production['referencesHtml'];data['sourceHash']=sha(production_path.read_bytes())
prod_bundle.write_text(text.split('window.MAAI_PRODUCTION_PROPOSAL = ',1)[0].replace('Master v2.3','Master v2.4')+'window.MAAI_PRODUCTION_PROPOSAL = '+json.dumps(data,ensure_ascii=False,indent=2)+';\n')
replace('docs/assessments/ai_in_production/requirements-checklist.md','Master Proposal v2.3','Master Proposal v2.4',1)
replace('docs/assessments/ai_in_production/requirements-checklist.md',OLD+'.md',NEW+'.md',1)
new_lock=copy.deepcopy(lock)
for key in ['activeCopies','approvedReview']:new_lock.pop(key,None)
new_lock.update(status='active Master v2.4 approved by the user; editorial rewrite; evidence/faculty/live gates unchanged; reranking remains planned',referenceVersion='2.4',recorded='2026-10-20',canonicalPath=NEW_SOURCE,canonicalSha256=approved['proposedSha256'],readerProjection=dict(path=str(reader_path.relative_to(ROOT)),sha256=sha(reader_path.read_bytes())),previousReference=dict(path=OLD_SOURCE,sha256=approved['beforeSha256']),archiveRecord=str((archive/'ARCHIVE.json').relative_to(ROOT)),approvalRecord=str((GOV/'APPROVED_SCOPE.json').relative_to(ROOT)),approvedReview=dict(path=str((REVIEW/'changes.json').relative_to(ROOT)),sha256=sha((REVIEW/'changes.json').read_bytes())),previousSourceLock=dict(path=str(OLD_LOCK.relative_to(ROOT)),sha256=sha(OLD_LOCK.read_bytes())))
new_lock['documentNavigation']['mainSubmission']='Master Proposal v2.4 is the intended AI in Production submission; not submitted or faculty approved.'
new_lock['documentNavigation']['bodyPolicy']='Separate course, academic-plan, NLP and appendix bodies unchanged. Complete approved editorial rewrite with six technical notes applied as v2.4; study/authority/evidence gates retained. Reranking planned.'
NEW_LOCK.parent.mkdir(exist_ok=False);write(NEW_LOCK,new_lock)
for name,digest in protected.items():assert sha((ROOT/name).read_bytes())==digest,name
for name,digest in parallel.items():assert sha((ROOT/name).read_bytes())==digest,name
write(GOV/'CHECKS.json',dict(status='Exact approved source and reader adopted; professor comparison and checks in progress',activeSourceSha256=approved['proposedSha256'],exactApprovedSource=True,numberedSections=13,technicalNotes=6,sourceAndArchiveProtected=len(protected),parallelFilesPreserved=len(parallel)))
print(json.dumps(dict(active=NEW_SOURCE,sha256=approved['proposedSha256'],sections=13,notes=6,protected=len(protected),parallel=len(parallel)),indent=2))
