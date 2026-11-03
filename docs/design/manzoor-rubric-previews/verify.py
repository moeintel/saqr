"""Read-only checks for these draft artifacts, links, rubric totals and source custody."""
from pathlib import Path
import hashlib,json,re,subprocess,zipfile,xml.etree.ElementTree as ET
from urllib.parse import urlsplit,unquote
from lxml import html

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 source=json.loads((HERE/'SOURCE.json').read_text())
 for path,digest in source['protected'].items():assert sha(ROOT/path)==digest,path
 for name,digest in source['rubrics'].items():assert sha(HERE/'rubrics'/name)==digest,name
 assert not list(HERE.rglob('*.pdf')), 'No new PDF belongs in this review'
 # Every tracked predecessor remains byte-identical; only this new review folder is added.
 review_path=HERE.relative_to(ROOT).as_posix()
 assert subprocess.check_output(['git','diff','--name-only',source['source_commit'],'--','.',f':(exclude){review_path}'],cwd=ROOT,text=True)=='', 'A predecessor outside the review was changed'
 results={}
 for name,count in [('proposal',14),('assignment',18)]:
  d=html.fromstring((HERE/f'{name}.html').read_bytes())
  pages=d.xpath('//article[contains(concat(" ",normalize-space(@class)," ")," sheet ")]')
  assert len(pages)==count
  ids=d.xpath('//@id');assert len(ids)==len(set(ids))
  assert len(d.xpath('//*[@data-editable]'))>200
  assert not re.search(r'\{\{[A-Z_]+\}\}',d.text_content())
  text=' '.join(' '.join(page.xpath('./div[@class="page-body"]//text()')) for page in pages)
  assert not re.search(r'\b(?:CPA|CFE)\b',text)
  for phrase in ['Supplier Intelligence','Qualification','Model Service','buyer','Master v3.0']:
   assert phrase.casefold() in text.casefold(),(name,phrase)
  results[name]={'reading_pages':count,'body_words':len(text.split()),'editable_blocks':len(d.xpath('//*[@data-editable]')),'figures':len(d.xpath('//main//figure'))}
 for page in ['index.html','proposal.html','assignment.html']:
  path=HERE/page;d=html.fromstring(path.read_bytes())
  for value in d.xpath('//@href|//@src'):
   url=urlsplit(value)
   if url.scheme or url.netloc:continue
   target=(path.parent/unquote(url.path)).resolve() if url.path else path
   assert target.is_file(),(page,value)
   if url.fragment and target.suffix=='.html':
    target_dom=html.fromstring(target.read_bytes());assert url.fragment in target_dom.xpath('//@id'),(page,value)
 with zipfile.ZipFile(ROOT/'web/src/ai-project/assets/assignment-2/saqr-assignment-2-submission.zip') as z:
  diagrams=[n for n in z.namelist() if n.startswith('diagrams/')]
  assert len(diagrams)==6
  for name in diagrams:assert (HERE/'figures/assignment'/Path(name).name).read_bytes()==z.read(name),name
 d=html.fromstring((HERE/'index.html').read_bytes())
 proposal_rows=d.xpath('//table[@id="proposal-rubric"]/tbody/tr')
 assignment_rows=d.xpath('//section[@id="assignment-rubric"]/table[1]/tbody/tr')
 earlier_rows=d.xpath('//table[@id="earlier-proposal-rubric"]/tbody/tr')
 assert len(proposal_rows)==18 and len(assignment_rows)==12
 assert len(earlier_rows)==8
 for rows in [proposal_rows,assignment_rows,earlier_rows]:assert sum(int(re.search(r'/(\d+)\s*$',r[0].text_content()).group(1)) for r in rows)==100
 # The exact workbook has the same eighteen point-bearing criteria and total.
 ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
 with zipfile.ZipFile(HERE/'rubrics/proposal-evaluation.xlsx') as z:
  tree=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
  points=[int(c.find('s:v',ns).text) for c in tree.findall('.//s:c',ns) if re.fullmatch(r'E(?:[6-9]|1\d|2[0-3])',c.get('r','')) and c.find('s:v',ns) is not None]
  assert len(points)==18 and sum(points)==100
 manifest=json.loads((HERE/'evidence/current/MANIFEST.json').read_text());assert manifest['status']=='passed'
 assert [r['passed'] for r in manifest['runs']]==[3,3]
 assert 'forty' in (HERE/'assignment-content.html').read_text().lower()
 out={'status':'passed','documents':results,'proposal_rubric_items':18,'earlier_proposal_requirements':11,'earlier_proposal_rubric_items':8,'assignment_rubric_items':12,'each_rubric_points':100,'core_crosswalk_rows':len(d.xpath('//section[@id="core"]/table/tbody/tr')),'protected_predecessors_exact':len(source['protected']),'all_tracked_predecessors_unchanged':True,'assignment_SVGs_exact':6,'local_links_and_anchors':'passed','fresh_disposable_checks':6,'PDFs_generated':0}
 print(json.dumps(out,indent=2))

if __name__=='__main__':main()
