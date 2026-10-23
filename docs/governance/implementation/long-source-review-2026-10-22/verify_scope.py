"""Verify this approved delta against the preserved shared working tree."""
from pathlib import Path
import hashlib,json,re,subprocess,os
ROOT=Path(__file__).resolve().parents[4];GOV=Path(__file__).parent
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
manifest=json.loads((GOV/'APPROVED_SUCCESSORS.json').read_text())
assert sha(GOV/'APPROVAL.json')==manifest['approval_sha256']
baseline=json.loads((GOV/'WORKTREE_BEFORE.json').read_text());before=json.loads((GOV/'BEFORE.json').read_text());allowed=manifest['successors']
for name,digest in before.items():assert sha(GOV/'before'/name)==digest,name+' preserved before'
for name,entry in allowed.items():
 assert before[name]==entry['before'],name+' predecessor'
 assert sha(ROOT/name)==entry['after'],name+' successor'
external=json.loads((GOV/'EXTERNAL_WORK.json').read_text())
external_paths=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z','--',external['prefix']],cwd=ROOT).decode().split('\0')
external_now={name:sha(ROOT/name) for name in filter(None,external_paths) if (ROOT/name).is_file()}
external_new={name:digest for name,digest in external_now.items() if name not in baseline}
external_changed={name:{'before':baseline[name],'after':digest} for name,digest in external_now.items() if name in baseline and digest!=baseline[name]}
assert not set(allowed).intersection(external_now),'Concurrent work overlaps the approved repair'
(GOV/'EXTERNAL_WORK_FINAL.json').write_text(json.dumps({'notice':'Read-only final observation of ongoing separate course-guide work; excluded from this approval, not changed by this agent.','new':external_new,'changed':external_changed},indent=2)+'\n')
unchanged=0
for name,digest in baseline.items():
 p=Path(name)
 if '__pycache__' in p.parts and p.suffix=='.pyc':continue
 assert (ROOT/name).exists(),name+' missing'
 expected=allowed[name]['after'] if name in allowed else external_changed.get(name,{}).get('after',digest)
 assert sha(ROOT/name)==expected,name+' outside approved delta'
 if name not in allowed and name not in external_changed:unchanged+=1
html=(ROOT/'five-agents-concepts.html').read_text();data=json.loads(re.search(r'<script type="application/json" id="concept-pages">([\s\S]*?)</script>',html)[1]);sync=json.loads((GOV/'CONCEPT_SYNC.json').read_text())
for name,page in data['pages'].items():
 assert hashlib.sha256(page['html'].encode()).hexdigest()==sync['after'][name],name+' concept successor'
 if name not in sync['changed']:assert sync['before'][name]==sync['after'][name],name+' unrelated concept'
assert sorted(sync['changed'])==['research/explanation','research/map','team/explanation','team/map']
# Exact permitted new files are frozen separately, never inferred from a broad directory exemption.
new=json.loads((GOV/'NEW_FILES.json').read_text())
for name,digest in new.items():assert sha(ROOT/name)==digest,name+' new-file digest'
current=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z'],cwd=ROOT).decode().split('\0')
for name in filter(None,current):
 p=Path(name)
 if name.startswith(str(GOV.relative_to(ROOT))+'/') or '__pycache__' in p.parts and p.suffix=='.pyc':continue
 if (ROOT/name).is_symlink() and name not in baseline:
  stage=subprocess.check_output(['git','ls-files','--stage','--',name],cwd=ROOT).decode().split()
  assert stage and stage[0]=='120000',name+' unexplained symlink'
  blob=subprocess.check_output(['git','cat-file','blob',stage[1]],cwd=ROOT)
  assert os.fsencode(os.readlink(ROOT/name))==blob,name+' changed tracked symlink'
  continue
 assert name in baseline or name in new or name in external_new,name+' unexplained new file'
print(json.dumps({'status':'pass','preexisting_files':len(baseline),'unrelated_files_unchanged':unchanged,'approved_existing_successors':len(allowed),'other_eight_concepts_exact':True,'explicit_new_files':len(new),'concurrent_external_new_files':len(external_new),'concurrent_external_changed_files':len(external_changed)}))
