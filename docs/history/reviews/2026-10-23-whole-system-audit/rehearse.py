"""Clone public/source trees into a private disposable rehearsal, never runtime data."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import tempfile

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
TARGET=Path(tempfile.mkdtemp(prefix='saqr-whole-system-rehearsal-'))
os.chmod(TARGET,0o700)
excluded={'.venv','node_modules','__pycache__','.pytest_cache','dist','.git','var','.DS_Store'}
def ignore(directory,names):
    return {name for name in names if name in excluded or name=='.env' or name.startswith('.env.') and name!='.env.example' or Path(name).suffix in {'.sqlite','.sqlite3','.db','.eml'}}
for name in ['backend','web','docs','config','deploy','evaluations','tests','brand','scripts']:
    shutil.copytree(ROOT/name,TARGET/name,ignore=ignore,copy_function=lambda a,b: subprocess.run(['cp','-c',a,b],check=True,capture_output=True) and b)
for p in ROOT.iterdir():
    if p.is_file() and (not p.name.startswith('.') or p.name in {'.gitignore','.env.example'}):
        if p.suffix in {'.db','.sqlite','.sqlite3','.eml'}:continue
        shutil.copy2(p,TARGET/p.name)
changes=json.loads((OUT/'changes.json').read_text())
for c in changes:
    path=TARGET/c['path']
    if c['operation']=='remove':path.unlink()
    else:
        path.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(OUT/'proposed-files'/c['path'],path)
subprocess.run(['git','init','-q',str(TARGET)],check=True)
info=dict(gitContext='New empty local Git repository for path-boundary tests; original Git metadata is not copied',path=str(TARGET),status='isolated_unapproved_candidate',excluded=sorted(excluded|{'.env','.sqlite','.sqlite3','.db','.eml'}),activeSourceWrites=0,modelCalls=0)
(OUT/'rehearsal.json').write_text(json.dumps(info,indent=2)+'\n')
print(json.dumps(info))
