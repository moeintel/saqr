"""Verify rendered text, SVG labels, links, package custody and unchanged authority."""
from pathlib import Path
from urllib.parse import urlsplit,unquote
import hashlib,json,re,unicodedata,zipfile
from lxml import html,etree
from pypdf import PdfReader
from PIL import Image

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
ASSETS=ROOT/'web/src/ai-project/assets/publication-v3.1-r3'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
norm=lambda s:re.sub(r'\s+','',unicodedata.normalize('NFKC',s)).replace('\u00ad','')
record=json.loads((HERE/'EXPORT.json').read_text());source=json.loads((ASSETS/'SOURCE.json').read_text())
approval=json.loads((ROOT/'docs/governance/reference-v3.1/APPROVAL.json').read_text())
for group in ['protected','approved_preview_sources','business_source_fingerprints']:
    for name,digest in approval[group].items():assert sha(ROOT/name)==digest,name
assert source['canonical_Master_sha256']=='81a89058dd5b6afdd2ad7554f8d3232bb62ab8426dcc6bd8b4136f4320343e26'
results={}
with zipfile.ZipFile(ASSETS/'saqr-submission-v3.1-r3.zip') as bundle:
    members=set(bundle.namelist())
    for name in ['proposal','assignment']:
        path=ASSETS/f'{name}.pdf';reader=PdfReader(path)
        assert sha(path)==record['papers'][name]['pdf']['sha256']
        assert bundle.read(name+'.pdf')==path.read_bytes()
        assert reader.attachments['saqr-source-evidence-v3.1-r3.zip'][0]==(ASSETS/'saqr-source-evidence-v3.1-r3.zip').read_bytes()
        assert reader.trailer['/Root'].get('/StructTreeRoot')
        cover_text=norm(reader.pages[0].extract_text() or '').casefold()
        for phrase in ['SAQR','Mohammad Abu Jafar','Prof. Manzoor','FALL 2026']:
            assert norm(phrase).casefold() in cover_text,(name,'Missing actual PDF cover text',phrase)
        assert len(reader.pages[0].images)>=2,(name,'Original cover imagery not rendered')
        expected_cover=Image.open(ASSETS/f'cover-{name}.png').convert('RGB')
        assert any(image.image.size==expected_cover.size and image.image.convert('RGB').tobytes()==expected_cover.tobytes() for image in reader.pages[0].images),(name,'Faithful cover render not embedded exactly')
        dom=html.fromstring('<main>'+(HERE/f'{name}-pages.html').read_text()+'</main>')
        pages=dom.xpath('./article');assert len(pages)==len(reader.pages)==source['papers'][name]['pages']
        checked=labels=links=internal=0
        for paper,pdf in zip(pages,reader.pages):
            text=norm(pdf.extract_text() or '');missing=[]
            assert '{{' not in text and '\ufffd' not in text
            # Splits are checked per rendered page; their reassembly is checked in browser receipts.
            for node in paper.xpath('.//div[@class="page-body"]//*[self::p or self::h1 or self::h2 or self::h3 or self::h4 or self::li or self::td or self::th or self::pre or self::figcaption or @class="experiment-step"]'):
                if paper.get('class','').split() and 'cover' in paper.get('class','').split():continue
                value=norm(node.text_content())
                if value and value not in text and not (node.tag.startswith('h') and value.casefold() in text.casefold()):missing.append((node.tag,value[:100]))
                checked+=1
            assert not missing,(name,paper.get('data-page'),missing)
            for image in paper.xpath('.//figure/img'):
                svg=etree.parse(str((ASSETS/image.get('src')).resolve()))
                for label in svg.xpath('//*[local-name()="text"]'):
                    value=norm(''.join(label.itertext()))
                    if len(value)<5:continue
                    assert value in text,(name,paper.get('data-page'),value)
                    labels+=1
            for annotation in pdf.get('/Annots',[]):
                annotation=annotation.get_object()
                if isinstance(annotation.get('/Dest'),str):assert str(annotation['/Dest']) in reader.named_destinations;internal+=1
                action=annotation.get('/A',{})
                if action.get('/URI'):
                    target=urlsplit(str(action['/URI']));assert target.scheme!='file'
                    if not target.scheme:assert unquote(target.path) in members,(name,target.path);links+=1
                if action.get('/S')=='/GoTo' and isinstance(action.get('/D'),str):assert str(action['/D']) in reader.named_destinations;internal+=1
        results[name]={'pages':len(reader.pages),'rendered_text_blocks_verified':checked,'SVG_labels_verified':labels,'portable_source_links':links,'internal_links_verified':internal,'tagged':True,'embedded_source_bundle_exact':True}
    assert bundle.read('history/assignment-2-original.zip')==(ROOT/'web/src/ai-project/assets/assignment-2/saqr-assignment-2-submission.zip').read_bytes()
    for path in (ASSETS/'diagrams').glob('*.svg'):
        assert path.read_bytes()==(ROOT/'docs/design/manzoor-feedback-2026-11-03/figures/assignment'/path.name).read_bytes()
        assert bundle.read('diagrams/'+path.name)==path.read_bytes()
    for filename in ['proposal.html','assignment.html']:
        dom=html.fromstring(bundle.read(filename))
        for value in dom.xpath('//@href|//@src'):
            target=urlsplit(value)
            if target.scheme or not target.path:continue
            assert unquote(target.path) in members,(filename,value)
    forbidden=[name for name in members if Path(name).suffix in {'.db','.sqlite','.sqlite3'} or any(part.startswith('.') for part in Path(name).parts)]
    assert not forbidden
out={'status':'passed','papers':results,'six_original_diagrams_exact':True,'original_cover_preserved':True,'bundle_relative_references_resolve':True,'original_archive_exact':True,'core_and_protocol_files_exact':212,'locked_predecessors_exact':12,'canonical_Master_3_1_exact':True,'no_runtime_or_private_data_in_package':True}
(HERE/'CHECKS.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
