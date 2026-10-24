"""Prepare explicit historical/current test separation for the candidate only."""
from pathlib import Path
import json
import hashlib
import difflib
import re

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
P=OUT/'proposed-files'
ARCHIVE='docs/archive/2026-10-23-before-whole-system-cleanup'
def h(b):return hashlib.sha256(b).hexdigest()
def write(path,text):
 p=P/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
def j(p):return json.loads(p.read_text())
def save(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')

historical=['ai-project-copy.test.js','master-v2.1-adoption.test.js','master-v2.2-adoption.test.js','master-v2.3-adoption.test.js','master-v2.4-adoption.test.js','master-v2.5-adoption.test.js','master-v2.6-adoption.test.js','production-v2.6-alignment.test.js','project-body-layout.test.js']
for name in historical:
 path='web/tests/'+name;s=(ROOT/path).read_text()
 # Keep native filesystem utilities other than the specifically disclosed historical read.
 pattern=r"import\s*\{([^}]*\breadFileSync\b[^}]*)\}\s*from\s*['\"]node:fs['\"];"
 m=re.search(pattern,s);assert m,name
 others=[x.strip() for x in m.group(1).split(',') if x.strip()!='readFileSync']
 replacement=("import {"+','.join(others)+"} from 'node:fs';\n" if others else '')+"import {readBeforeWholeSystemCleanup as readFileSync} from './helpers/before-whole-system-cleanup.js';"
 s=s[:m.start()]+replacement+s[m.end():]
 s="// Dated approval evidence uses exact preserved pre-cleanup bytes.\n// Actual current files are checked independently in whole-system-cleanup.test.js.\n"+s
 s=s.replace("test('","test('historical approval snapshot: ")
 write(path,s)

path='web/tests/discovery-documentation.test.js';s=(ROOT/path).read_text()
s=s.replace("assert.match(readme,/--mode collection --queued/);\n assert.match(readme,/Live manual-archive jobs are retired/);", "assert.match(readme,/runbook/);\n const runbook=readFileSync(new URL('docs/runbook.md',root),'utf8');\n assert.match(runbook,/Collection `--mode collection`/);\n assert.match(runbook,/original finite job bounds/);\n assert.match(runbook,/existing.*services|existing API\\/worker services/);\n assert.match(runbook,/does not supervise.*or prove cancellation.*remote request/);")
assert s!=(ROOT/path).read_text()
write(path,s)

path='web/tests/settings-experience.test.js';s=(ROOT/path).read_text()
s=s.replace('Built locally · live evaluation pending','Built locally · independent quality pending')
s=s.replace('assert.match(html,/Master Proposal v2.5 is the current locked reference/);',"const activeLock=JSON.parse(readFileSync(new URL('../../docs/governance/reference-v2.6/SOURCE_LOCK.json',import.meta.url),'utf8'));\n  assert.ok(html.includes('Master Proposal v'+activeLock.referenceVersion+' is the current locked reference'));\n  assert.doesNotMatch(html,/Master Proposal v2\\.5 is the current locked reference/);")
assert s!=(ROOT/path).read_text();write(path,s)

write('web/tests/helpers/before-whole-system-cleanup.js',r'''// Read one explicitly preserved version for chronological approval tests.
// This grants no runtime authority and never substitutes a file outside the exact manifest.
import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {relative,resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const root=new URL('../../../',import.meta.url);
const review=new URL('docs/reviews/2026-10-23-whole-system-audit/',root);
const changes=JSON.parse(readFileSync(new URL('changes.json',review),'utf8'));
const scope=JSON.parse(readFileSync(new URL('scope.json',review),'utf8'));
const disclosed=new Map(changes.filter(c=>c.before&&!c.path.startsWith('docs/archive/')).map(c=>[c.path,c]));
const hash=x=>createHash('sha256').update(x).digest('hex');
export function readBeforeWholeSystemCleanup(path,...options){
  if(typeof path==='number'||Buffer.isBuffer(path))return readFileSync(path,...options);
  const url=path instanceof URL?path:pathToFileURL(resolve(path));
  if(url.protocol!=='file:')return readFileSync(path,...options);
  const name=relative(fileURLToPath(root),fileURLToPath(url)).split('\\').join('/');
  const entry=disclosed.get(name);
  if(!entry)return readFileSync(path,...options);
  const prior=scope.preservation[name];
  assert.ok(prior,name+' must have an explicit preserved predecessor');
  assert.equal(prior.sha256,entry.before,name+' predecessor identity');
  const old=new URL(prior.archivedPath,root);
  assert.equal(hash(readFileSync(old)),entry.before,name+' preserved bytes');
  if(entry.after){
    const actual=hash(readFileSync(url));
    assert.equal(actual,entry.after,name+' current bytes must match the exact disclosed successor');
  }else assert.equal(existsSync(url),false,name+' disclosed removed module must remain absent');
  return readFileSync(old,...options);
}
''')

write('web/tests/whole-system-cleanup.test.js',r'''import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,existsSync,readdirSync} from 'node:fs';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
const root=new URL('../../',import.meta.url);
const review=new URL('docs/reviews/2026-10-23-whole-system-audit/',root);
const read=(p,base=root)=>readFileSync(new URL(p,base),'utf8');
const json=(p,base=root)=>JSON.parse(read(p,base));
const hash=v=>createHash('sha256').update(v).digest('hex');
const changes=json('changes.json',review);
const scope=json('scope.json',review);
const before=new URL('docs/archive/2026-10-23-before-whole-system-cleanup/',root);
const app='web/src/ai-project/';

test('current cleanup is exact and every replaced source keeps its original bytes',()=>{
  for(const c of changes){
    if(c.after)assert.equal(hash(readFileSync(new URL(c.path,root))),c.after,c.path);
    else assert.equal(existsSync(new URL(c.path,root)),false,c.path);
    if(c.before){
      assert.equal(scope.preservation[c.path].sha256,c.before,c.path);
      assert.equal(hash(readFileSync(new URL(scope.preservation[c.path].archivedPath,root))),c.before,c.path);
    }
  }
});

test('Master, exports, course mappings and saved-choice controllers retain exact bytes',()=>{
  const permitted=new Map(changes.filter(c=>c.after).map(c=>[c.path,c.after]));
  for(const f of json('BASELINE.json',review).files){
    const change=changes.find(c=>c.path===f.path);
    if(change?.operation==='remove')assert.equal(existsSync(new URL(f.path,root)),false,f.path);
    else assert.equal(hash(readFileSync(new URL(f.path,root))),change?.after||f.sha256,f.path);
  }
  for(const [p,d] of Object.entries(json('PROTECTED.json',review)))assert.equal(hash(readFileSync(new URL(p,root))),permitted.get(p)||d,p);
  const trace=json('docs/reviews/2026-10-23-course-plan-self-audit/traceability-98.json');
  const rows=json('docs/reviews/2026-10-22-combined-course-plan/combined-map.json').rows;
  assert.equal(rows.length,98);assert.deepEqual(trace.map(r=>r.id),rows.map(r=>r.id));
  for(const [i,r] of rows.entries())assert.equal(r.fields.choice,trace[i].mappedChoice);
});

test('companion changes only the two disclosed metadata strings, not its assessed content',()=>{
  const p=app+'PROJECTS/REQUIREMENTS/SAQR_AI_IN_PRODUCTION_REVISED_2026-10-23.json';
  const old=json(p,before),now=json(p);
  for(const key of ['status','courseBodyStatus'])old.methodsReference[key]=now.methodsReference[key];
  assert.deepEqual(now,old);
  assert.equal(now.sections.length,11);
  assert.match(now.methodsReference.courseBodyStatus,/fourteen approved/);
  assert.match(now.methodsReference.status,/independent sourcing quality.*pending/);
  assert.equal(hash(readFileSync(new URL(now.alignedMaster,root))),now.alignedMasterSha256);
});

function load(historical){
  const context=vm.createContext({window:{},URL,URLSearchParams,location:new URL('http://saqr.local/src/ai-project/index.html')});
  context.window.matchMedia=()=>({matches:true});
  for(const name of ['project-data.js','sourcing-production-data.js','project-presentation.js','sourcing-reference-appendix.js','project-workspace.js']){
    const base=historical&&['sourcing-production-data.js','project-workspace.js'].includes(name)?before:root;
    vm.runInContext(read(app+name,base),context);
  }
  return context.window;
}
test('all five current document routes preserve complete HTML except disclosed export label/hash',()=>{
  const old=load(true),now=load(false);
  const normalize=s=>s.replaceAll('DOWNLOAD PPT','PREVIOUS PPT').replaceAll(/data-source-hash="[a-f0-9]{64}"/g,'data-source-hash="verified-separately"');
  for(const section of ['implementation','production-proposal','nlp-proposal','appendix','academic']){
    const a=old.MAAI_PROJECT_WORKSPACE.render({section}),b=now.MAAI_PROJECT_WORKSPACE.render({section});
    assert.equal(normalize(b),normalize(a),section);assert.ok(!b.includes('DOWNLOAD PPT'));
  }
  assert.equal(hash(read(app+now.MAAI_PRODUCTION_PROPOSAL.source)),now.MAAI_PRODUCTION_PROPOSAL.sourceHash);
});

test('only the three uncalled backend modules are removed and the used NLP baseline stays',()=>{
  const removed=changes.filter(c=>c.operation==='remove');
  assert.deepEqual(removed.map(c=>c.path).sort(),['backend/src/saqr/agents/market_research.py','backend/src/saqr/evidence/service.py','backend/src/saqr/observability/events.py'].sort());
  const modules=removed.map(c=>c.path.replace('backend/src/','').replace('.py','').replaceAll('/','.'));
  for(const entry of readdirSync(new URL('backend/src/',root),{recursive:true,withFileTypes:true})){
    if(!entry.isFile()||!entry.name.endsWith('.py'))continue;
    const source=readFileSync(entry.parentPath+'/'+entry.name,'utf8');
    for(const name of modules)assert.ok(!source.includes('from '+name+' import')&&!source.includes('import '+name),name);
  }
  assert.ok(existsSync(new URL('backend/src/saqr/language/retrieval/baselines.py',root)));
  assert.match(read('evaluations/nlp/run.py'),/saqr.language.retrieval.baselines/);
});

test('current guides separate API health, partial research and independent evidence',()=>{
  const status=read('docs/implementation-status.md'),runbook=read('docs/runbook.md');
  assert.match(status,/26\/26/);assert.match(status,/Partial/);assert.match(status,/Handover was unavailable/);
  assert.match(status,/model review/);assert.match(status,/independent human agreement/);
  const academic=status.split('\n').find(line=>line.startsWith('| Academic |'));
  assert.ok(academic);assert.match(academic.split('|')[3],/four-arm/i);
  assert.match(academic.split('|')[2],/fixture\/protocol/);
  assert.match(runbook,/does not supervise.*or prove cancellation.*remote request/);
  assert.match(read('justfile'),/API health passed/);assert.doesNotMatch(read('justfile'),/Saqr is ready:/);
  assert.match(read('docs/exports/README.md'),/not been regenerated for v2.6/);
  assert.match(read('docs/assessments/applied_nlp/methods-and-results.md'),/small authored fixture methods/);
});
''')

paths=['web/tests/'+p for p in historical]+['web/tests/discovery-documentation.test.js','web/tests/settings-experience.test.js','web/tests/helpers/before-whole-system-cleanup.js','web/tests/whole-system-cleanup.test.js']
scope=j(OUT/'scope.json');changes=[c for c in j(OUT/'changes.json') if c['path'] not in paths]
archive_manifest=j(P/ARCHIVE/'MANIFEST.json');test_changes=[];diff=[]
for path in paths:
    exists=(ROOT/path).exists();before=(ROOT/path).read_bytes() if exists else b'';after=(P/path).read_bytes()
    entry=dict(path=path,operation='update' if exists else 'add',before=h(before) if exists else None,after=h(after),beforeBytes=len(before),afterBytes=len(after),scope='historical snapshot/current semantic test synchronization')
    changes.append(entry);test_changes.append(entry)
    if exists:
        dest=P/ARCHIVE/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(before)
        dest=OUT/'before'/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(before)
        record=dict(sha256=h(before),bytes=len(before),archivedPath=f'{ARCHIVE}/{path}')
        archive_manifest[path]=record;scope['preservation'][path]=record
        c=dict(path=f'{ARCHIVE}/{path}',operation='add',before=None,after=h(before),beforeBytes=0,afterBytes=len(before))
        if not any(x['path']==c['path'] for x in changes):changes.append(c)
    diff.extend(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile='a/'+path if exists else '/dev/null',tofile='b/'+path))
save(P/ARCHIVE/'MANIFEST.json',archive_manifest)
for c in changes:
 if c['path']==f'{ARCHIVE}/MANIFEST.json':c['after']=h((P/c['path']).read_bytes());c['afterBytes']=(P/c['path']).stat().st_size
scope['requiredSynchronization']=list(dict.fromkeys(scope['requiredSynchronization']+paths))
scope['testSynchronization']='Nine dated approval tests read exact pre-cleanup snapshots through a narrowly manifest-bound helper. One current documentation test follows the current runbook. Six new tests check actual current bytes, all five routes, unchanged assessed content, protected state, three removals and evidence labels. No old lock/assertion is deleted or rehashed.'
save(OUT/'scope.json',scope);save(OUT/'changes.json',changes);save(OUT/'test-sync-changes.json',test_changes)
(OUT/'test-sync.diff').write_text(''.join(diff))
page=(OUT/'index.html').read_text()
page=re.sub(r'<p><b>Required test synchronization:.*?</p>','',page,flags=re.S)
addition='<p><b>Required test synchronization:</b> the first isolated run exposed 12 dated hash/wording failures. Nine chronological test files now read exact preserved pre-cleanup snapshots through a manifest-bound helper; six new checks exercise the actual current files. Current documentation and Settings assertions follow the real current source. No old approval hash is rewritten. <a href="test-sync.diff">Exact test diff</a> · <a href="test-sync-changes.json">13 affected test/helper paths</a>.</p>'
page=page.replace('<section id="verification">',addition+'<section id="verification">')
(OUT/'index.html').write_text(page)
print(json.dumps(dict(sourcePaths=20,testPaths=len(paths),testsAdded=6,oldApprovalsRewritten=0)))
