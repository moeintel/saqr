"""Check the editorial projection without modifying approved sources or exports."""
from pathlib import Path
from collections import Counter
import json,re,hashlib,subprocess,unicodedata
from lxml import html
from copy_edits import apply
from build import plans
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OLD=ROOT/'web/src/ai-project/assets/publication-v3.1-r2'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
norm=lambda t:re.sub(r'\s+','',unicodedata.normalize('NFKC',t))
source=json.loads((HERE/'SOURCE.json').read_text());result={};all_changes=[]
approval=json.loads((ROOT/'docs/governance/reference-v3.1/APPROVAL.json').read_text())
counts={}
for group in ['protected','approved_preview_sources','business_source_fingerprints']:
 for p,digest in approval[group].items():assert sha(ROOT/p)==digest,p
 counts[group]=len(approval[group])
assert sha(ROOT/'docs/reference/SAQR_MASTER_PROPOSAL_V3_1_2026-11-03.md')=='81a89058dd5b6afdd2ad7554f8d3232bb62ab8426dcc6bd8b4136f4320343e26'
for paper in ['proposal','assignment']:
 old=html.parse(str(OLD/f'{paper}.html')).xpath('//template')[0];expected=html.fromstring(html.tostring(old));changes=apply(expected);all_changes.extend({'paper':paper,**c} for c in changes)
 current=html.parse(str(HERE/f'{paper}.html')).xpath('//template')[0]
 expected_sections={s.get('id'):s for s in expected};sections={s.get('id'):s for s in current};assert expected_sections.keys()==sections.keys()
 ids=[]
 for sid,section in sections.items():
  assert len(section)==len(expected_sections[sid])
  for index,node in enumerate(section):
   key=f'{sid}:{index}';assert node.get('data-source-block')==key;ids.append(key)
   assert norm(node.text_content())==norm(expected_sections[sid][index].text_content()),key
  assert set(section.xpath('.//a/@href'))==set(expected_sections[sid].xpath('.//a/@href')),(paper,sid,'link custody')
 # Numbering on editorial kickers is intentionally replaced by page folios; technical values remain exact.
 def numeric(t):
  copy=html.fromstring(html.tostring(t))
  for el in copy.xpath('.//*[@class="eyebrow"]'):el.getparent().remove(el)
  # A denied, unapproved run-count aside is an editorial planning note, not a protocol.
  # Retire only this exact sentence; all operative numeric values must remain exact.
  text=copy.text_content().replace('No arbitrary extra 144-run obligation is introduced.','')
  return set(re.findall(r'\d+(?:[.,:–/-]\d+)*%?',text))
 assert numeric(old)==numeric(current),(paper,'technical numeric set',numeric(old)-numeric(current),numeric(current)-numeric(old))
 used=[];section_pages={};block_pages={}
 def walk(spec,page):
  if 'columns' in spec:
   for col in spec['columns']:
    for item in col:walk(item,page)
  else:
   sid=spec['section'];selection=spec['blocks'] if spec['blocks'] is not None else range(len(sections[sid]))
   for i in selection:used.append(f'{sid}:{i}');block_pages[f'{sid}:{i}']=page
   section_pages.setdefault(sid,[]).append(page)
 for i,page in enumerate(plans[paper],1):
  for part in page['parts']:walk(part,i)
 assert Counter(used)==Counter(ids),(paper,'missing/duplicate source block')
 images=[]
 for img in current.xpath('.//img'):
  path=(ROOT/'web'/img.get('src').removeprefix('/')).resolve();assert path.is_relative_to(ROOT) and path.is_file(),img.get('src')
  images.append({'file':str(path.relative_to(ROOT)),'sha256':sha(path)})
 assert len(images)==(4 if paper=='proposal' else 7)
 result[paper]={'pages':len(plans[paper]),'blocks_represented_once':len(ids),'proposed_editorial_changes':len(changes),'all_source_links_retained':True,'technical_numeric_set_exact':True,'images':images,'section_pages':{k:sorted(set(v)) for k,v in section_pages.items()},'block_pages':block_pages}
assert all_changes==json.loads((HERE/'WORDING_DIFF.json').read_text())
assert not list(HERE.rglob('*.pdf')),'No PDF proof or export before current design approval'
changed=subprocess.check_output(['git','diff','--name-only','628d3025'],cwd=ROOT,text=True).splitlines()+subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines()
assert all(p.startswith('docs/design/editorial-publications-2026-11-04/') for p in changed),changed
out={'status':'passed','baseline_main':source['base_main'],'canonical_Master_3_1_exact':True,'protected_counts':counts,'core_protocol_and_locked_sources_exact':True,'prior_papers_and_PDFs_unchanged':True,'no_PDF_created':True,'no_running_app_or_case_changes':True,'retired_internal_notes':[{'text':'No arbitrary extra 144-run obligation is introduced.','reason':'An excluded planning aside, not an approved run count. The exact 240-run protocol and finite serving-experiment gate are unchanged.'},{'text':'Discuss production focus and lifecycle with Prof. Manzoor before submission.','reason':'Follow-up stays in the editorial review rather than the submission paper; no contact or acceptance inferred.'}],'papers':result}
(HERE/'CHECKS.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='papers'},indent=2));print({k:{f:v[f] for f in ['pages','blocks_represented_once','proposed_editorial_changes','technical_numeric_set_exact']} for k,v in result.items()})
