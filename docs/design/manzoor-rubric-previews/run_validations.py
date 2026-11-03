"""Repeat two disposable software experiments; no private environment is loaded."""
from pathlib import Path
import argparse,hashlib,json,os,platform,sqlite3,subprocess,time,xml.etree.ElementTree as ET

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
GROUPS={
 'admission':[
  'tests/integration/test_course_runtime_controls.py::test_atomic_account_capacity_and_case_budget',
  'tests/integration/test_course_runtime_controls.py::test_concurrent_admission_is_serialized_and_case_keys_are_distinct',
  'tests/integration/test_course_runtime_controls.py::test_queue_is_owned_bounded_idempotent_and_drainable'],
 'recovery':[
  'tests/recovery/test_course_runtime_shutdown.py::test_real_forced_exit_closes_dispatch_and_keeps_unknown_work',
  'tests/recovery/test_course_runtime_shutdown.py::test_isolated_restore_never_overwrites_newer_usage',
  'tests/recovery/test_course_runtime_shutdown.py::test_fixture_preparation_refuses_existing_runtime_files']}

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--python',required=True);args=parser.parse_args()
 out=HERE/'evidence/current';out.mkdir(exist_ok=True)
 env={k:v for k,v in os.environ.items() if not k.startswith(('SAQR_','OPENAI_','ANTHROPIC_'))}
 env['PYTHONPATH']=os.pathsep.join(str(ROOT/p) for p in ['backend/src','tests','tests/integration'])
 environment=json.loads(subprocess.check_output([args.python,'-c','import json,platform,sqlite3,pytest,fastapi,pydantic;print(json.dumps({"python":platform.python_version(),"platform":platform.platform(),"sqlite":sqlite3.sqlite_version,"pytest":pytest.__version__,"fastapi":fastapi.__version__,"pydantic":pydantic.__version__}))'],env=env))
 manifest={'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'date':'2026-11-03','environment':environment,'data':'Temporary synthetic fixtures; injected provider; network blocked by tests/conftest.py. No private runtime, credentials, acquisition or supplier action.','sources':{},'runs':[]}
 for name,tests in GROUPS.items():
  for test in tests:
   relative=test.split('::')[0];manifest['sources'][relative]=hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()
  argv=[args.python,'-m','pytest',f'--rootdir={ROOT}',*tests,'-v','--durations=10','-p','no:cacheprovider',f'--junitxml={out/name}.xml']
  started=time.monotonic()
  with (out/f'{name}.log').open('w') as stream:completed=subprocess.run(argv,cwd=ROOT,env=env,stdout=stream,stderr=subprocess.STDOUT)
  elapsed=round(time.monotonic()-started,4)
  tree=ET.parse(out/f'{name}.xml');cases=tree.findall('.//testcase')
  failures=len(tree.findall('.//failure'))+len(tree.findall('.//error'))
  result={'experiment':name,'tests':len(cases),'passed':len(cases)-failures-len(tree.findall('.//skipped')),'failures':failures,'exit_code':completed.returncode,'wall_seconds':elapsed,'pytest_seconds':float(tree.find('.//testsuite').get('time')),'test_ids':tests,'command':['PYTHONPATH=backend/src:tests:tests/integration','<compatible-python>','-m','pytest','--rootdir=.',*tests,'-v','--durations=10','-p','no:cacheprovider',f'--junitxml=evidence/current/{name}.xml']}
  manifest['runs'].append(result)
  (out/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
  print(json.dumps(result),flush=True)
  if completed.returncode or failures or len(cases)!=3:raise SystemExit('Validation failed; inspect the retained log.')
 manifest['status']='passed';(out/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')

if __name__=='__main__':main()
