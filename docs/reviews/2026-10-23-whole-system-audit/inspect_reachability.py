"""Trace native imports, including implicit package initialization."""
from pathlib import Path
import ast
import json

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
SOURCE=ROOT/'backend/src'
modules={'.'.join(p.relative_to(SOURCE).with_suffix('').parts).removesuffix('.__init__'):p for p in SOURCE.rglob('*.py')}
def imported(tree,module='',package=False):
    pkg=module if package else module.rpartition('.')[0]
    names=set()
    for n in ast.walk(tree):
        if isinstance(n,ast.Import):names.update(a.name for a in n.names)
        elif isinstance(n,ast.ImportFrom):
            prefix='.'.join(pkg.split('.')[:len(pkg.split('.'))-n.level+1]) if n.level else ''
            base='.'.join(x for x in [prefix,n.module or ''] if x)
            names.add(base);names.update(base+'.'+a.name for a in n.names)
    result=set()
    for name in names:
        parts=name.split('.')
        result.update('.'.join(parts[:i]) for i in range(1,len(parts)+1) if '.'.join(parts[:i]) in modules)
    return result
edges={m:imported(ast.parse(p.read_text()),m,p.name=='__init__.py') for m,p in modules.items()}
roots=['saqr.api.app','saqr.worker','saqr.controls.local_accounts']
todo=[]
for root in roots:
    parts=root.split('.');todo.extend('.'.join(parts[:i]) for i in range(1,len(parts)+1) if '.'.join(parts[:i]) in modules)
reached=set()
while todo:
    name=todo.pop()
    if name in reached:continue
    reached.add(name);todo.extend(edges[name]-reached)
unreached=set(modules)-reached
references={m:[] for m in unreached}
for folder in ['tests','evaluations']:
    for p in (ROOT/folder).rglob('*.py'):
        if '__pycache__' in p.parts:continue
        hits=imported(ast.parse(p.read_text()))&unreached
        for m in hits:references[m].append(str(p.relative_to(ROOT)))
report=dict(method='Conservative AST import closure from the three installed CLI entries, including implicit package initializers and conditional imports. No dynamic internal-module loader was found. Test/evaluation imports are checked separately; absence remains an internal-caller finding, not proof about external consumers.',modules=len(modules),roots=roots,reachable=len(reached),unreached={m:dict(path=str(modules[m].relative_to(ROOT)),references=references[m],kind='package_initializer' if modules[m].name=='__init__.py' else 'module') for m in sorted(unreached)},edges={m:sorted(v) for m,v in edges.items()})
(OUT/'python-reachability.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='edges'},indent=2))
