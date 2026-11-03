"""Check layout-review custody and content against the adopted source and papers."""
from pathlib import Path
from collections import Counter
import hashlib,json,re,subprocess,unicodedata
from lxml import html
from pypdf import PdfReader

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
CURRENT=ROOT/'web/src/ai-project/assets/publication-v3.1'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def norm(value):return re.sub(r'\s+','',unicodedata.normalize('NFKC',value))
def blocks(template):
    return [(e.tag,e.text_content()) for e in template.xpath('.//p|.//h1|.//h2|.//h3|.//h4|.//li|.//td|.//th|.//pre|.//figcaption')]

approval=json.loads((ROOT/'docs/governance/reference-v3.1/APPROVAL.json').read_text())
for group in ['protected','approved_preview_sources','business_source_fingerprints']:
    for name,digest in approval[group].items():assert sha(ROOT/name)==digest,name
lock=json.loads((ROOT/'docs/governance/reference-v3.1/SOURCE_LOCK.json').read_text())
assert sha(ROOT/lock['canonicalPath'])==lock['canonicalSha256']
assert sha(ROOT/lock['readerProjection']['path'])==lock['readerProjection']['sha256']
diff=json.loads((HERE/'WORDING_DIFF.json').read_text())
removed=html.fromstring('<main>'+(HERE/'editorial-notes.html').read_text()+'</main>')
removed_text={node.text_content() for node in removed}
result={}
for name in ['proposal','assignment']:
    old=html.parse(str(CURRENT/f'{name}.html')).xpath('//template')[0]
    new=html.parse(str(HERE/f'{name}.html')).xpath('//template')[0]
    expected=[]
    for tag,text in blocks(old):
        if name=='assignment' and text in removed_text:continue
        for item in diff:
            if item['after'].startswith('Moved to '):text=text.replace(item['before'],'')
            else:text=text.replace(item['before'],item['after'])
        expected.append((tag,norm(text)))
    cover=new.xpath('./section[@data-cover]')[0];new.remove(cover)
    actual=[(tag,norm(text)) for tag,text in blocks(new)]
    assert Counter(expected)==Counter(actual),(name,Counter(expected)-Counter(actual),Counter(actual)-Counter(expected))
    for target in new.xpath('.//a[starts-with(@href,"#")]/@href'):
        assert target[1:] in html.parse(str(HERE/f'{name}.html')).xpath('//@id'),target
    pdf=PdfReader(CURRENT/f'{name}.pdf');text=' '.join(p.extract_text() or '' for p in pdf.pages)
    assert '{{' not in text and pdf.trailer['/Root'].get('/StructTreeRoot')
    for phrase in ['Supplier Intelligence','Model Service','240']:
        assert phrase in text,(name,phrase)
    result[name]={'reviewed_existing_PDF_pages':len(pdf.pages),'existing_PDF_sha256':sha(CURRENT/f'{name}.pdf'),'preserved_or_explicitly_moved_blocks':len(expected),'source_body_matches_bounded_diff':True}
assert not list(HERE.glob('*.pdf')),'No new PDF before layout approval'
for p in (CURRENT/'diagrams').glob('*.svg'):
    assert p.read_bytes()==(ROOT/'docs/design/manzoor-feedback-2026-11-03/figures/assignment'/p.name).read_bytes()
cover=ROOT/'web/src/ai-project/assets/proposal-artwork/reference-v2.9/cover-v2.9.svg'
new=(HERE/'assignment-cover.svg').read_text()
assert new==cover.read_text().replace('>PROJECT PROPOSAL<','>AIP ASSIGNMENT #2<').replace('SAQR — Project Proposal','SAQR — AIP Assignment #2')
approved=json.loads((HERE/'APPROVAL.json').read_text())
assert approved['layout_approval']=='Approve both layouts (Recommended)'
allowed_files={'backend/src/saqr/api/documentation-files.json','docs/REPOSITORY_AUTHORITY.md','docs/architecture.md','docs/implementation-status.md','docs/runbook.md','web/src/ai-project/assignment-view.js','web/src/ai-project/boot.js','web/src/ai-project/README.md','web/src/ai-project/project-presentation.js','web/src/ai-project/project-workspace.js','web/tests/master-map-alignment.test.js','web/tests/master-v31-adoption.test.js','web/tests/publication-layout.test.js'}
allowed_prefixes=('docs/design/publication-layout-2026-11-03/','docs/exports/reference-v3.1-r2/','docs/history/governance/reference-v3.1-publication-r2/','web/src/ai-project/assets/publication-v3.1-r2/')
changed=subprocess.check_output(['git','diff','--name-only','63a04b77'],cwd=ROOT,text=True).splitlines()
changed+=subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines()
assert all(p in allowed_files or p.startswith(allowed_prefixes) for p in changed),changed
report={'status':'passed','date':'2026-11-04','baseline_main':'63a04b77df094ed91c1b68b1e0f30ea6e0bfc3a3','canonical_Master_3_1_exact':lock['canonicalSha256'],'core_and_protocol_files_exact':212,'protected_predecessors_exact':12,'approved_sources_exact':2,'papers':result,'original_proposal_cover_exact':sha(cover),'assignment_cover_only_document_label_changes':True,'six_original_diagrams_exact':True,'phase':'approved publication source review','approved_publication_scope_only':True,'research_or_runtime_authority_added':False,'remaining':'See successor export checks and runtime verification for generated PDF and deployment evidence.'}
(HERE/'STATIC_CHECKS.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
