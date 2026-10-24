"""Verify this approved delta against the preserved shared working tree."""
from pathlib import Path
import hashlib,json,re,subprocess,os
ROOT=Path(__file__).resolve().parents[4];GOV=Path(__file__).parent
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
manifest=json.loads((GOV/'APPROVED_SUCCESSORS.json').read_text())
assert sha(GOV/'APPROVAL.json')==manifest['approval_sha256']
assert sha(GOV/'ADDITIONAL_APPROVAL.json')==manifest['additional_approval_sha256']
baseline=json.loads((GOV/'WORKTREE_BEFORE.json').read_text());before=json.loads((GOV/'BEFORE.json').read_text());allowed=manifest['successors']
for name,digest in before.items():assert sha(GOV/'before'/name)==digest,name+' preserved before'
for name,entry in allowed.items():
 assert before[name]==entry['before'],name+' predecessor'
 assert sha(ROOT/name)==entry['after'],name+' successor'
unchanged=0
for name,digest in baseline.items():
 p=Path(name)
 if '__pycache__' in p.parts and p.suffix=='.pyc':continue
 assert (ROOT/name).exists(),name+' missing'
 expected=allowed[name]['after'] if name in allowed else digest
 assert sha(ROOT/name)==expected,name+' outside approved delta'
 if name not in allowed:unchanged+=1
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
 assert name in baseline or name in new,name+' unexplained new file'
print(json.dumps({'status':'pass','preexisting_files':len(baseline),'unrelated_files_unchanged':unchanged,'approved_existing_successors':len(allowed),'other_eight_concepts_exact':True,'explicit_new_files':len(new)}))
