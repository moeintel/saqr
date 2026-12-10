import ast,builtins,json,subprocess,sys,time,re,os,hashlib
from pathlib import Path
source=Path('/source/backend/src/saqr/integrations/search/reader.py').read_text()
node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='_communicate_collection')
samples=[]
class ObservedFile:
    def __init__(self,inner):self.inner=inner
    def __enter__(self):return self
    def __exit__(self,*a):return self.inner.__exit__(*a)
    def read(self,*a):
        raw=self.inner.read(*a);samples.append(raw);return raw
def observed_open(path,*a,**kw):
    inner=builtins.open(path,*a,**kw)
    return ObservedFile(inner) if str(path).startswith('/proc/') else inner
namespace={'monotonic':time.monotonic,'subprocess':subprocess,'sys':sys,'open':observed_open}
exec(compile(ast.Module(body=[node],type_ignores=[]),'exact-supervisor-source','exec'),namespace)
failures=[];counts=0
for trial in range(512):
    samples.clear();last={}
    child=subprocess.Popen([sys.executable,'-c','import time; time.sleep(.015); print(123)'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    original=child.communicate
    def observed(*a,**kw):
        # Stress only: shorten sampling intervals, keeping the original decisions.
        if 'timeout' in kw:kw['timeout']=min(kw['timeout'],.001)
        value=original(*a,**kw);last['stdout']=value[0].decode(errors='replace');return value
    child.communicate=observed
    try:
        out,_=namespace['_communicate_collection'](child,b'{}');assert out.strip()==b'123'
    except Exception as error:
        raw=samples[-1] if samples else ''
        failure={'trial':trial,'error':str(error),'cause':repr(error.__cause__),'poll_after_cleanup':child.poll(),'final_stdout':last.get('stdout'),'last_status':[l for l in raw.splitlines() if l.startswith(('State:','VmRSS:','Name:'))]}
        failures.append(failure);print(json.dumps(failure),flush=True)
        if len(failures)>=3:break
    counts+=1
receipt={'platform':sys.platform,'python':sys.version,'trials':trial+1,'sampling_interval_stress_seconds':.001,'supervisor_source_sha256':hashlib.sha256(source.encode()).hexdigest(),'label':os.environ.get('CI_PROBE_LABEL','baseline'),'failures':failures}
Path('/evidence/'+os.environ.get('CI_PROBE_LABEL','baseline')+'-supervisor-stress.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True)
