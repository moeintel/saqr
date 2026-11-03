"""Export the approved v3.1 page allocation; never rewrites older exports."""
from pathlib import Path
import hashlib,json,zipfile,re
from urllib.parse import urlsplit
from weasyprint import HTML,Attachment

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ASSETS=ROOT/'web/src/ai-project/assets/publication-v3.1'

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def export():
 bundle=ASSETS/'saqr-submission-v3.1.zip'
 files={}
 for name in ['proposal.html','assignment.html','publication.css','paginate.js','SOURCE.json']:
  files[name]=(ASSETS/name).read_bytes()
 for name in ['proposal.html','assignment.html']:
  text=files[name].decode()
  for target in re.findall(r'href="/api/documentation/([^"]+)"',text):
   name=urlsplit(target).path;path=ROOT/name;assert path.is_file();files[name]=path.read_bytes()
  text=text.replace('href="/api/documentation/','href="').replace('href="/docs/reference/','href="docs/reference/')
  text=re.sub(r'<a href="(?:proposal|assignment)\.pdf" download>Download PDF</a>','<span>PDF supplied separately</span>',text)
  files[name]=text.encode()
 for filename in ['Inter-Regular.ttf','Inter-SemiBold.ttf','Cinzel-Variable.ttf']:
  files['fonts/'+filename]=(ROOT/'web/src/assets/fonts'/filename).read_bytes()
 files['fonts/SourceSerif4-It.ttf']=(ROOT/'web/src/ai-project/assets/proposal-fonts/SourceSerif4-It.ttf').read_bytes()
 files['publication.css']=re.sub(r"url\('[^']*/([^/']+\.ttf)'\)",lambda m:"url('fonts/"+m[1]+"')",files['publication.css'].decode()).encode()
 for directory in ['diagrams','figures']:
  for p in (ASSETS/directory).glob('*.svg'):files[p.relative_to(ASSETS).as_posix()]=p.read_bytes()
 files['Master-v3.1.md']=(ROOT/'docs/reference/SAQR_MASTER_PROPOSAL_V3_1_2026-11-03.md').read_bytes()
 files['history/assignment-2-original.zip']=(ROOT/'web/src/ai-project/assets/assignment-2/saqr-assignment-2-submission.zip').read_bytes()
 files['README.txt']=b'Approved Saqr v3.1 papers and exact historical evidence. No new model/GPU experiment or faculty acceptance is claimed. The full repository retains referenced source contracts and protocols.\n'
 with zipfile.ZipFile(bundle,'w',compression=zipfile.ZIP_DEFLATED) as z:
  for name,data in sorted(files.items()):
   info=zipfile.ZipInfo(name,date_time=(2026,11,3,12,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o644<<16;z.writestr(info,data)
 record={'version':'3.1','approval':'docs/governance/reference-v3.1/APPROVAL.json','engine':'WeasyPrint 66.0','bundle':{'path':bundle.relative_to(ROOT).as_posix(),'sha256':sha(bundle)},'papers':{}}
 for name,title in [('proposal','Saqr Project Proposal'),('assignment','Saqr Assignment #2')]:
  pages=(HERE/f'{name}-pages.html').read_text()
  document=f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{title}</title><link rel="stylesheet" href="publication.css"><body data-document="{name}"><main class="sheets">{pages}</main></body></html>'
  (ASSETS/f'{name}-print.html').write_text(document)
  rendered=HTML(string=document,base_url=str(ASSETS)+'/').render()
  # The page count must match the approved browser allocation, not an assumed target.
  expected=pages.count('class="sheet"');assert len(rendered.pages)==expected,(name,len(rendered.pages),expected)
  overflows=[]
  def inspect(box,bounds=None):
   if box.element is not None and 'page-content' in box.element.get('class','').split():bounds=(box.position_x,box.position_y,box.width,box.height)
   if bounds and (getattr(box,'text','') or box.element_tag=='img'):
    x,y,w,h=bounds
    if box.position_x<x-.75 or box.position_y<y-.75 or box.position_x+box.width>x+w+.75 or box.position_y+box.height>y+h+.75:overflows.append(getattr(box,'text',box.element_tag)[:80])
   for child in box.children if hasattr(box,'children') else []:inspect(child,bounds)
  for page in rendered.pages:inspect(page._page_box)
  assert not overflows,(name,'PDF content outside page body',overflows)
  pdf=ASSETS/f'{name}.pdf'
  rendered.write_pdf(pdf,pdf_tags=True,attachments=[Attachment(filename=str(bundle),name='saqr-submission-v3.1.zip',description='Approved editable papers, full Master and retained original evidence')])
  record['papers'][name]={'pages':expected,'pdf':{'path':pdf.relative_to(ROOT).as_posix(),'sha256':sha(pdf)},'frozen_pages_sha256':sha(HERE/f'{name}-pages.html'),'PDF_text_and_image_bounds':'inside page body'}
 (HERE/'EXPORT.json').write_text(json.dumps(record,indent=2)+'\n')
 print(json.dumps(record,indent=2))

if __name__=='__main__':export()
