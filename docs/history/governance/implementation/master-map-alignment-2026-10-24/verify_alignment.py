"""Verify the approved source and preservation scope without running the product."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote,urlsplit
import hashlib,json,re,subprocess

RECORD=Path(__file__).resolve().parent
ROOT=RECORD.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text())
scope=load(RECORD/'SCOPE.json')
protected=load(RECORD/'PROTECTED.json')
for n,e in scope['files'].items():
 assert sha(ROOT/n)==e['after'],n+' current successor'
 assert sha(RECORD/'before'/n)==e['before'],n+' exact predecessor'
for n,h in scope['new_files'].items():assert sha(ROOT/n)==h,n+' new source'
for n,h in protected.items():assert sha(ROOT/n)==h,n+' protected original'

lock=load(ROOT/'docs/governance/reference-v2.7/SOURCE_LOCK.json')
master=ROOT/lock['canonicalPath']
reader=load(ROOT/lock['readerProjection']['path'])
assert sha(master)==lock['canonicalSha256']
assert sha(ROOT/lock['readerProjection']['path'])==lock['readerProjection']['sha256']
assert reader['sourceHash']==sha(master)
assert len(reader['sections'])==13 and len(reader['technicalNotes'])==6
archive=ROOT/'docs/reference/archive/v2.6'
old_lock_path=ROOT/'docs/governance/reference-v2.6/SOURCE_LOCK.json'
old_lock=load(old_lock_path)
assert (archive/Path(old_lock['canonicalPath']).name).read_bytes()==(ROOT/old_lock['canonicalPath']).read_bytes()
assert (archive/Path(old_lock['readerProjection']['path']).name).read_bytes()==(ROOT/old_lock['readerProjection']['path']).read_bytes()
assert (archive/'SOURCE_LOCK.json').read_bytes()==old_lock_path.read_bytes()
assert (ROOT/'docs/course-map/history/2026-10-24-before-master-map-alignment/course-map.html').read_bytes()==(RECORD/'before/course-map.html').read_bytes()

def names(text):
 text=re.sub(r'\bMoe\b','Abu Jafar',text)
 text=re.sub(r'\b(?:(?:Professor|Prof\.?)\s+)?Manzoor\b','Prof. Manzoor',text)
 return re.sub(r'\b(?:(?:Professor|Prof\.?)\s+)?Artem\b','Prof. Artem',text)

mapping=load(ROOT/'docs/course-map/2026-10-24/map.json')
original=load(ROOT/'docs/reviews/2026-10-22-combined-course-plan/combined-map.json')
review_changes=load(RECORD/'MAP_CHANGES.json')
approved={(c['id'],c['field']):c['after'] for c in review_changes}
assert len(mapping['rows'])==98
assert sum(r['course']=='nlp' for r in mapping['rows'])==47
assert sum(r['course']=='production' for r in mapping['rows'])==51
for row,prior in zip(mapping['rows'],original['rows']):
 for key in ['id','anchor','ai','choice','rowCoverage','recordedFields']:
  assert row[key]==prior[key],(row['id'],key)
 for field,value in row['fields'].items():
  expected=names(approved.get((row['id'],field),prior['fields'][field]))
  assert value==expected,(row['id'],field,'only reviewed wording and approved names')
assert mapping['master']['path']==lock['canonicalPath']
assert mapping['master']['sha256']==lock['canonicalSha256']
for n,h in mapping['sourceFingerprints'].items():assert sha(ROOT/n)==h,n+' current map fingerprint'

class Fields(HTMLParser):
 def __init__(self):
  super().__init__();self.row=None;self.field=None;self.depth=0;self.text=[];self.values={};self.links=[];self.ids=set()
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if 'id' in d:self.ids.add(d['id'])
  if tag=='a' and 'href' in d:self.links.append(d['href'])
  if tag=='tr' and 'data-concept' in d:self.row=d['data-concept']
  if self.field:self.depth+=1
  elif self.row and 'data-field' in d:self.field=d['data-field'];self.depth=1;self.text=[]
 def handle_data(self,text):
  if self.field:self.text.append(text)
 def handle_endtag(self,tag):
  if self.field:
   self.depth-=1
   if self.depth==0:self.values[(self.row,self.field)]=''.join(self.text);self.field=None
  if tag=='tr':self.row=None
parser=Fields();parser.feed((ROOT/'course-map.html').read_text())
normalize=lambda s:' '.join(s.split())
for row in mapping['rows']:
 assert row['anchor'] in parser.ids
 for field,value in row['fields'].items():
  if field=='choice':value={'use':'My next step','class':'Try in class','later':'Later'}[row['choice']]
  assert normalize(value)==normalize(parser.values[(row['id'],field)]),(row['id'],field,'rendered text')
assert len(parser.values)==1274
for href in parser.links:
 url=urlsplit(href)
 if url.scheme or not url.path:continue
 name=unquote(url.path).lstrip('/')
 if name.startswith('src/'):name='web/'+name
 assert (ROOT/name).is_file(),href

workspace='web/src/ai-project/project-workspace.js'
before=(RECORD/'before'/workspace).read_text();after=(ROOT/workspace).read_text()
for pattern in [r'const implementationPdf=.*;',r'href="http://127\.0\.0\.1:51283/course-map[^"\s]*"']:
 assert re.search(pattern,before).group()==re.search(pattern,after).group(),'Excluded optional navigation'
changed=set(subprocess.check_output(['git','diff','HEAD','--name-only'],cwd=ROOT,text=True).splitlines())
assert changed==set(scope['files']),('Tracked change outside scope',changed^set(scope['files']))
prefix=str(RECORD.relative_to(ROOT))+'/'
for n in filter(None,subprocess.check_output(['git','ls-files','--others','--exclude-standard','-z'],cwd=ROOT).decode().split('\0')):
 assert n in scope['new_files'] or n.startswith(prefix),n+' untracked outside approved scope'
subprocess.run(['git','diff','--check'],cwd=ROOT,check=True)
report=dict(status='pass',approved_existing_files=len(scope['files']),new_source_and_preservation_files=len(scope['new_files']),protected_originals=len(protected),master_sections=13,technical_notes=6,topic_rows=98,rendered_fields=1274,local_map_links=len(parser.links),choices_relationships_percentages_and_recorded_fields='exact',only_reviewed_map_changes_and_name_amendment=True,source_hashes_current=True,archive_copies='exact',optional_navigation='unchanged',tracked_and_untracked_scope='pass')
(RECORD/'SCOPE_VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
