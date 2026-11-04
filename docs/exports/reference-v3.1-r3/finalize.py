"""Make source links portable, preserve tagged PDF structure, then seal the ZIP."""
from pathlib import Path
from pypdf import PdfReader,PdfWriter
from pypdf.generic import TextStringObject,NameObject
from urllib.parse import urlsplit,unquote
import hashlib,json
from bundle import bundle,source_files

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
ASSETS=ROOT/'web/src/ai-project/assets/publication-v3.1-r3'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sources=source_files();record={'master':'3.1','publication_revision':'r3','approval':'docs/governance/reference-v3.1-publication-r3/APPROVAL.json','engine':'WeasyPrint 66.0','papers':{}}
for name in ['proposal','assignment']:
    path=ASSETS/f'{name}.pdf';writer=PdfWriter(clone_from=path);fixed=0
    for page in writer.pages:
        for annotation in page.get('/Annots',[]):
            action=annotation.get_object().get('/A',{});uri=action.get('/URI')
            if not uri:continue
            url=urlsplit(str(uri))
            if url.scheme!='file':continue
            raw=unquote(url.path)
            if raw.startswith('/api/documentation/'):target=raw.removeprefix('/api/documentation/')
            elif raw.startswith('/docs/'):target=raw.lstrip('/')
            else:raise AssertionError(('Unexpected local PDF link',uri))
            assert target in sources,target
            action[NameObject('/URI')]=TextStringObject(target+('#'+url.fragment if url.fragment else ''));fixed+=1
    temp=path.with_suffix('.portable.pdf');writer.write(temp);writer.close();temp.replace(path)
    reader=PdfReader(path);assert reader.trailer['/Root'].get('/StructTreeRoot')
    assert reader.attachments['saqr-source-evidence-v3.1-r3.zip'][0]==(ASSETS/'saqr-source-evidence-v3.1-r3.zip').read_bytes()
    record['papers'][name]={'pages':len(reader.pages),'pdf':{'path':path.relative_to(ROOT).as_posix(),'sha256':sha(path)},'portable_source_links':fixed,'frozen_pages_sha256':sha(HERE/f'{name}-pages.html')}
bundle(full=True)
for key,name in [('source_bundle','saqr-source-evidence-v3.1-r3.zip'),('bundle','saqr-submission-v3.1-r3.zip')]:record[key]={'path':(ASSETS/name).relative_to(ROOT).as_posix(),'sha256':sha(ASSETS/name)}
(HERE/'EXPORT.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2))
