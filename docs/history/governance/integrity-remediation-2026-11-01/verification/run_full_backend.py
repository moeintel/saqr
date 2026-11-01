"""Run every repository test file in four isolated pytest processes."""
from pathlib import Path
import json
import os
import subprocess
import sys

root=next(p for p in Path(__file__).resolve().parents if (p/'backend/pyproject.toml').is_file())
out=Path(__file__).parent
files=sorted((root/'tests').rglob('test_*.py'))
groups=[[] for _ in range(4)]; weights=[0]*4
for path in sorted(files,key=lambda p:p.stat().st_size,reverse=True):
    group=min(range(4),key=lambda i:weights[i])
    groups[group].append(str(path)); weights[group]+=path.stat().st_size
assert len({p for g in groups for p in g})==len(files)
(out/'backend-shards.json').write_text(json.dumps({'files':len(files),'groups':groups,'allocation':'Each file exactly once; balanced by source size; independent temporary fixtures'},indent=2)+'\n')
processes=[]
for index,group in enumerate(groups,1):
    stream=(out/f'backend-shard-{index}.log').open('w')
    command=[str(root/'backend/.venv/bin/python'),'-m','pytest','-c','pyproject.toml',*sorted(group),
             '--tb=short','--durations=5','-rs',f'--junitxml={out}/backend-shard-{index}.xml']
    processes.append((subprocess.Popen(command,cwd=root/'backend',env=os.environ.copy(),stdout=stream,stderr=subprocess.STDOUT),stream))
codes=[]
for process,stream in processes:
    codes.append(process.wait()); stream.close()
(out/'backend-exits.json').write_text(json.dumps(codes)+'\n')
print(json.dumps({'exit_codes':codes,'test_files':len(files)}),flush=True)
sys.exit(0 if codes==[0,0,0,0] else 1)
