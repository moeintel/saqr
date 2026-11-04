"""Create portable source and submission packages from explicit public artifacts."""
from pathlib import Path
from urllib.parse import urlsplit,unquote
import hashlib,json,re,zipfile
from lxml import html

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
ASSETS=ROOT/'web/src/ai-project/assets/publication-v3.1-r3'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write_zip(path,files):
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED) as archive:
        for name,data in sorted(files.items()):
            assert not name.startswith(('/', '../')) and not any(p.startswith('.') for p in Path(name).parts)
            assert Path(name).suffix not in {'.db','.sqlite','.sqlite3'}
            info=zipfile.ZipInfo(name,date_time=(2026,11,4,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o644<<16
            archive.writestr(info,data)

def source_files():
    files={}
    for name in ['proposal.html','assignment.html']:
        dom=html.parse(str(ASSETS/name))
        for link in dom.xpath('//a[@href]'):
            href=link.get('href');path=urlsplit(href).path
            if path=='saqr-submission-v3.1-r3.zip':
                link.set('href','README.txt');link.text='Package instructions';continue
            if path.startswith('/api/documentation/'):target=unquote(path.removeprefix('/api/documentation/'))
            elif path.startswith('/docs/'):target=path.lstrip('/')
            else:continue
            src=(ROOT/target).resolve();assert src.is_relative_to(ROOT) and src.is_file(),target
            files[target]=src.read_bytes();link.set('href',target+('#'+urlsplit(href).fragment if urlsplit(href).fragment else ''))
        for image in dom.xpath('//img[@src]'):
            src=image.get('src')
            if src.startswith('../proposal-artwork/'):
                target='covers/proposal.svg';files[target]=(ASSETS/src).resolve().read_bytes();image.set('src',target)
        files[name]=html.tostring(dom,encoding='utf-8',doctype='<!doctype html>')
    for name in ['publication.css','paginate.js','assignment-cover.svg','SOURCE.json']:files[name]=(ASSETS/name).read_bytes()
    for name in ['cover-proposal.png','cover-assignment.png','COVER_RENDER.json']:files[name]=(ASSETS/name).read_bytes()
    files['publication.css']=re.sub(r"url\('[^']*/([^/']+\.ttf)'\)",lambda m:"url('fonts/"+m[1]+"')",files['publication.css'].decode()).encode()
    for name in ['Inter-Regular.ttf','Inter-SemiBold.ttf','Cinzel-Variable.ttf']:files['fonts/'+name]=(ROOT/'web/src/assets/fonts'/name).read_bytes()
    files['fonts/SourceSerif4-It.ttf']=(ROOT/'web/src/ai-project/assets/proposal-fonts/SourceSerif4-It.ttf').read_bytes()
    for directory in ['diagrams','figures']:
        for p in (ASSETS/directory).glob('*.svg'):files[p.relative_to(ASSETS).as_posix()]=p.read_bytes()
    files['editorial/WORDING_DIFF.json']=(ROOT/'docs/design/editorial-publications-2026-11-04/WORDING_DIFF.json').read_bytes()
    files['governance/APPROVAL.json']=(ROOT/'docs/governance/reference-v3.1-publication-r3/APPROVAL.json').read_bytes()
    files['history/assignment-2-original.zip']=(ROOT/'web/src/ai-project/assets/assignment-2/saqr-assignment-2-submission.zip').read_bytes()
    files['README.txt']=b'''Saqr Master v3.1 / approved publication revision r3, 4 November 2026.
Extract the full submission ZIP before opening proposal.pdf or assignment.pdf, so the relative source/evidence links can resolve beside them. Each PDF also embeds the source-evidence ZIP under its attachment panel. In that source-only attachment the PDFs are supplied separately. No credentials, runtime data or new study results are included.
The original proposal cover, all six original diagram sources, canonical Master and independent study protocols remain preserved. The required MoVA target, independent studies and faculty acceptance remain unvalidated or pending. Open proposal.html and assignment.html for the paginated source edition; browser module security may require a loopback static server. The PDF files remain directly readable without a server.
'''
    files['index.html']=b'<!doctype html><html lang="en"><meta charset="utf-8"><title>Saqr submission</title><h1>Saqr / Master v3.1 / publication r3</h1><p>Extract this package before opening its documents.</p><ul><li><a href="proposal.pdf">Project proposal PDF</a></li><li><a href="assignment.pdf">Assignment 2 PDF</a></li><li><a href="docs/reference/SAQR_MASTER_PROPOSAL_V3_1_2026-11-03.md">Exact Master v3.1</a></li><li><a href="README.txt">Source and evidence instructions</a></li></ul></html>'
    return files

def bundle(full=False):
    files=source_files()
    if full:
        for name in ['proposal.pdf','assignment.pdf','saqr-source-evidence-v3.1-r3.zip']:files[name]=(ASSETS/name).read_bytes()
        name='saqr-submission-v3.1-r3.zip'
    else:name='saqr-source-evidence-v3.1-r3.zip'
    write_zip(ASSETS/name,files)
    print(name,len(files),'explicit artifacts')

if __name__=='__main__':bundle()
