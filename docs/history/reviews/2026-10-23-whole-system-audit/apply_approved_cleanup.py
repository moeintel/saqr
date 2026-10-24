"""Apply only after the human approves this exact frozen review. Never self-approve."""
from pathlib import Path
import hashlib
import json
import os
import stat
import tempfile

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
GOV=ROOT/'docs/governance/implementation/whole-system-cleanup-2026-10-23'
def h(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(p.read_text())
approval_path=GOV/'APPROVAL.json'
if not approval_path.exists():raise SystemExit('No human approval record: active files were not changed.')
approval=load(approval_path)
if approval.get('status')!='explicitly_approved' or not approval.get('verbatim_user_response'):
    raise SystemExit('An explicit human response bound to this review is required.')
for path,digest in approval['review_artifacts'].items():
    assert h((OUT/path).read_bytes())==digest,path+' review changed after approval'
changes=load(OUT/'changes.json')
if (GOV/'APPLIED.json').exists():raise SystemExit('Adoption already recorded. Inspect it rather than rerunning.')
original={}
for c in changes:
    path=ROOT/c['path']
    assert not path.is_symlink() and path.parent.resolve().is_relative_to(ROOT.resolve()),c['path']
    if c['before']:
        assert path.exists() and h(path.read_bytes())==c['before'],c['path']+' predecessor drift'
        original[c['path']]=(path.read_bytes(),stat.S_IMODE(path.stat().st_mode))
    elif path.exists():
        assert c['path'].startswith('docs/archive/') and h(path.read_bytes())==c['after'],c['path']+' new-path collision'
    if c['after']:assert h((OUT/'proposed-files'/c['path']).read_bytes())==c['after'],c['path']

def replace(path,data,mode):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,temp=tempfile.mkstemp(prefix='.saqr-cleanup-',dir=path.parent)
    try:
        with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
        os.chmod(temp,mode);os.replace(temp,path)
    finally:
        if os.path.exists(temp):os.unlink(temp)

applied=[]
ordered=sorted(changes,key=lambda c:(not c['path'].startswith('docs/archive/'),c['path']))
try:
    for c in ordered:
        path=ROOT/c['path']
        if c['before']:assert h(path.read_bytes())==c['before'],c['path']+' changed during adoption'
        if c['after']:
            replace(path,(OUT/'proposed-files'/c['path']).read_bytes(),original.get(c['path'],(None,0o644))[1])
        else:path.unlink()
        applied.append(c)
except Exception:
    # Revert only bytes we wrote; never overwrite a concurrent edit.
    for c in reversed(applied):
        if c['path'].startswith('docs/archive/'):continue
        path=ROOT/c['path']
        ours=not path.exists() if c['after'] is None else path.exists() and h(path.read_bytes())==c['after']
        if not ours:continue
        if c['path'] in original:replace(path,*original[c['path']])
        elif path.exists():path.unlink()
    raise
for c in changes:
    path=ROOT/c['path']
    assert (h(path.read_bytes())==c['after']) if c['after'] else not path.exists(),c['path']
result=dict(status='applied_pending_post_adoption_verification',approval_sha256=h(approval_path.read_bytes()),active_paths=35,predecessors=32,changes=changes,open_release_gate='A22: no common provider/data-permission policy was implemented or activated',runtime_settings_changed=False,experiments_run=0)
(GOV/'APPLIED.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='changes'},indent=2))
