"""Verify this documentation revision without model calls, data access or PDF export."""
from pathlib import Path
from urllib.parse import urlsplit,unquote
import difflib,hashlib,json,re,subprocess,zipfile
import xml.etree.ElementTree as ET
from lxml import html

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def body(name):return html.fromstring((HERE/f'{name}.html').read_bytes())
def appendix(text,name):return re.search(r'^## '+name+r'\.[\s\S]*?(?=^## [A-J]\.|\Z)',text,re.M).group(0)

def main():
 source=json.loads((HERE/'SOURCE.json').read_text())
 for path,digest in source['protected'].items():assert sha(ROOT/path)==digest,path
 for path,digest in source['style']['pinned_authorities'].items():assert sha(ROOT/path)==digest,path
 for path,digest in source['protected_previews'].items():assert sha(ROOT/path)==digest,path
 for path,digest in source['rubrics'].items():assert sha(HERE.parent/'manzoor-rubric-previews/rubrics'/path)==digest,path
 assert not list(HERE.rglob('*.pdf'))
 assert not list(HERE.rglob('.env*'))
 # Every previously tracked file is exact: this revision only adds review artifacts and a successor.
 assert subprocess.check_output(['git','diff','--name-only',source['source_commit'],'--', '.',':(exclude)docs/design/manzoor-feedback-2026-11-03',':(exclude)docs/reference/SAQR_MASTER_PROPOSAL_V3_1_2026-11-03.md'],cwd=ROOT,text=True)==''
 master_path=ROOT/source['successor']['path'];master=master_path.read_text()
 assert sha(master_path)==source['successor']['sha256']
 old_path=ROOT/'docs/reference/SAQR_MASTER_PROPOSAL_V3_0_2026-10-31.md';old=old_path.read_text()
 projection=json.loads((HERE/'master-source.json').read_text())
 assert projection['sourceMarkdown']==master and projection['sha256']==sha(master_path)
 expected=''.join(difflib.unified_diff(old.splitlines(True),master.splitlines(True),fromfile=old_path.relative_to(ROOT).as_posix(),tofile=master_path.relative_to(ROOT).as_posix(),n=0))
 assert (HERE/'master-source.diff').read_text()==expected
 for name in ['A','B','D','E','F']:assert appendix(old,name)==appendix(master,name),f'Changed core appendix {name}'
 for label in ['AI in Production question','ACC question']:
  value=re.search(r'\*\*'+label+r':\*\* ([^\n]+)',old).group(1)
  assert value in master and value in (HERE/'proposal-content.html').read_text()
 docs={}
 for name,count in [('proposal',14),('assignment',18)]:
  d=body(name);pages=d.xpath('//main//article[contains(concat(" ",@class," ")," sheet ")]')
  assert len(pages)==count
  assert len(d.xpath('//@id'))==len(set(d.xpath('//@id')))
  text=' '.join(p.text_content() for p in pages)
  assert not re.search(r'\b(?:CPA|CFE)\b',text)
  assert not re.search(r'\{\{[A-Z_]+\}\}',text)
  assert 'Review draft' not in text and 'Master basis:' not in text
  for term in ['Supplier Intelligence','Qualification','Model Service','buyer','240','MoVA','16,384']:
   assert term in text,(name,term)
  assert len(d.xpath('//*[@data-editable]'))>200
  assert len(d.xpath('//button[@data-edit or @data-save or @data-reset or @data-download]'))==4
  docs[name]={'reading_sheets':count,'body_words':len(text.split()),'editable_blocks':len(d.xpath('//*[@data-editable]')),'figures':len(d.xpath('//main//figure'))}
 assert docs['proposal']['figures']==3 and docs['assignment']['figures']==6
 figures=body('assignment').xpath('//main//figure//img/@src')
 assert len(set(figures))==6
 with zipfile.ZipFile(ROOT/'web/src/ai-project/assets/assignment-2/saqr-assignment-2-submission.zip') as z:
  names=[n for n in z.namelist() if n.startswith('diagrams/')]
  assert len(names)==6
  for name in names:assert (HERE/'figures/assignment'/Path(name).name).read_bytes()==z.read(name)
 # Local link/source targets, including CSS fonts, are checked against the real tree.
 links=0
 for page in ['index','proposal','assignment','master']:
  path=HERE/f'{page}.html';d=body(page)
  ids=d.xpath('//@id');assert len(ids)==len(set(ids)),page
  for value in d.xpath('//@href|//@src'):
   u=urlsplit(value)
   if u.scheme or u.netloc:continue
   target=(ROOT/unquote(u.path).lstrip('/')) if u.path.startswith('/') else (path.parent/unquote(u.path)).resolve() if u.path else path
   assert target.is_file(),(page,value,str(target))
   app_route=target==ROOT/'web/src/ai-project/index.html' and u.fragment.startswith('view=')
   if u.fragment and target.suffix=='.html' and not app_route:assert u.fragment in html.fromstring(target.read_bytes()).xpath('//@id'),(page,value)
   links+=1
 for value in re.findall(r'url\([\"\']?([^\)\"\']+)',(HERE/'publication.css').read_text()):assert (HERE/value).resolve().is_file(),value
 index=body('index')
 rows=[index.xpath('//table[@id="proposal-rubric"]/tbody/tr'),index.xpath('//table[@id="earlier-proposal-rubric"]/tbody/tr'),index.xpath('//section[@id="assignment-rubric"]/table[1]/tbody/tr')]
 assert list(map(len,rows))==[18,8,12]
 for group in rows:assert sum(int(re.search(r'/(\d+)\s*$',r[0].text_content()).group(1)) for r in group)==100
 feedback=json.loads((HERE/'FEEDBACK.json').read_text())['coverage'];assert len(feedback)==12
 assert len(index.xpath('//table[@id="feedback-map"]/tbody/tr'))==12
 for f in feedback:
  for name in ['proposal','assignment']:
   ids=body(name).xpath('//@id');assert all(i in ids for i in f[name]),f['id']
 ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
 with zipfile.ZipFile(HERE.parent/'manzoor-rubric-previews/rubrics/proposal-evaluation.xlsx') as z:
  tree=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
  points=[int(c.find('s:v',ns).text) for c in tree.findall('.//s:c',ns) if re.fullmatch(r'E(?:[6-9]|1\d|2[0-3])',c.get('r','')) and c.find('s:v',ns) is not None]
  assert len(points)==18 and sum(points)==100
 assert 120*2*1.79==429.6 and round(24*1.3+429.6,2)==460.8
 evidence=json.loads((HERE.parent/'manzoor-rubric-previews/evidence/current/MANIFEST.json').read_text())
 assert evidence['status']=='passed' and [r['passed'] for r in evidence['runs']]==[3,3]
 report={'status':'passed','documents':docs,'feedback_points':12,'rubric_rows':[18,8,12],'each_rubric_total':100,'core_crosswalk_rows':len(index.xpath('//section[@id="core"]/table/tbody/tr')),'local_links_checked':links,'protected_source_hashes':len(source['protected']),'protected_prior_preview_files':len(source['protected_previews']),'core_appendices_byte_exact':['A','B','D','E','F'],'research_questions_exact':True,'successor_source_projection_and_diff_exact':True,'all_tracked_predecessors_unchanged':True,'assignment_diagrams_byte_exact':6,'previous_software_checks_reused_not_rerun':6,'runtime_changes':0,'model_GPU_calls':0,'new_PDFs':0}
 (HERE/'STATIC_CHECKS.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(report,indent=2))

if __name__=='__main__':main()
