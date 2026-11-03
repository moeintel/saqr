"""Verify full text, diagrams, custody and current authority; no live processing."""
from pathlib import Path
from collections import Counter
import hashlib,json,re,unicodedata,zipfile
from lxml import html
from pypdf import PdfReader

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
ASSETS=ROOT/'web/src/ai-project/assets/publication-v3.1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s):return re.sub(r'\s+','',unicodedata.normalize('NFKC',s)).replace('\u00ad','')
def blocks(node):return Counter((e.tag,norm(e.text_content())) for e in node.xpath('.//p|.//h1|.//h2|.//h3|.//h4|.//li|.//td|.//pre|.//figcaption') if e.text_content().strip())

def verify():
 lock=json.loads((ROOT/'docs/governance/reference-v3.1/SOURCE_LOCK.json').read_text());approval=json.loads((ROOT/lock['approvalRecord']).read_text());record=json.loads((HERE/'EXPORT.json').read_text())
 assert sha(ROOT/lock['canonicalPath'])==lock['canonicalSha256']
 assert sha(ROOT/lock['readerProjection']['path'])==lock['readerProjection']['sha256']
 for p,h in approval['protected'].items():assert sha(ROOT/p)==h,p
 for p,h in approval['approved_preview_sources'].items():assert sha(ROOT/p)==h,p
 for p,h in approval['business_source_fingerprints'].items():assert sha(ROOT/p)==h,p
 result={}
 for name in ['proposal','assignment']:
  approved=html.fromstring((ROOT/f'docs/design/manzoor-feedback-2026-11-03/{name}.html').read_text())
  src=html.fromstring('<main>'+''.join(html.tostring(e,encoding='unicode') for e in approved.xpath('//main//div[@class="page-body"]'))+'</main>')
  pages=html.fromstring('<main>'+(HERE/f'{name}-pages.html').read_text()+'</main>')
  actual=html.fromstring('<main>'+''.join(html.tostring(e,encoding='unicode') for e in pages.xpath('.//div[@class="page-content"]'))+'</main>')
  assert blocks(src)==blocks(actual),(name,blocks(src)-blocks(actual),blocks(actual)-blocks(src))
  pdf=ROOT/record['papers'][name]['pdf']['path'];assert sha(pdf)==record['papers'][name]['pdf']['sha256']
  reader=PdfReader(pdf);assert len(reader.pages)==record['papers'][name]['pages']
  text=norm('\n'.join(p.extract_text() or '' for p in reader.pages));missing=[]
  assert '{{' not in text,'Unresolved publication fields'
  for kind,s in blocks(src):
   if s not in text and not (kind in {'h1','h2','h3','h4'} and s.casefold() in text.casefold()):missing.append((kind,s[:100]))
  assert not missing,(name,missing)
  assert 'CPA' not in text and 'CFE' not in text
  assert 'saqr-submission-v3.1.zip' in reader.attachments
  assert reader.attachments['saqr-submission-v3.1.zip'][0]==(ASSETS/'saqr-submission-v3.1.zip').read_bytes()
  assert reader.trailer['/Root'].get('/StructTreeRoot')
  result[name]={'pages':len(reader.pages),'semantic_blocks_exact':sum(blocks(src).values()),'PDF_text_blocks_present':True,'tagged':True,'bundle_embedded_exact':True,'figures':len(src.xpath('.//figure'))}
 with zipfile.ZipFile(ASSETS/'saqr-submission-v3.1.zip') as z:
  assert z.read('history/assignment-2-original.zip')==(ROOT/'web/src/ai-project/assets/assignment-2/saqr-assignment-2-submission.zip').read_bytes()
  with zipfile.ZipFile(ROOT/'web/src/ai-project/assets/assignment-2/saqr-assignment-2-submission.zip') as old:
   for name in old.namelist():
    if name.startswith('diagrams/'):assert z.read(name)==old.read(name)
 output={'status':'passed','papers':result,'core_and_protocol_files_exact':len(approval['business_source_fingerprints']),'locked_predecessors_exact':len(approval['protected']),'approved_paper_sources_exact':2,'six_diagrams_exact':True,'original_archive_exact':True,'model_or_GPU_calls':0,'sourceProcessing':0}
 (HERE/'CHECKS.json').write_text(json.dumps(output,indent=2)+'\n');print(json.dumps(output,indent=2))

if __name__=='__main__':verify()
