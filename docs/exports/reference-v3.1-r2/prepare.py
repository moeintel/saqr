"""Publish the explicitly approved layout without rewriting earlier editions."""
from pathlib import Path
from lxml import html
import hashlib,json,shutil

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
REVIEW=ROOT/'docs/design/publication-layout-2026-11-03'
ASSETS=ROOT/'web/src/ai-project/assets/publication-v3.1-r2'
OLD=ROOT/'web/src/ai-project/assets/publication-v3.1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def prepare():
    assert json.loads((REVIEW/'APPROVAL.json').read_text())['layout_approval']=='Approve both layouts (Recommended)'
    ASSETS.mkdir(parents=True,exist_ok=True)
    for folder in ['diagrams','figures']:shutil.copytree(OLD/folder,ASSETS/folder,dirs_exist_ok=True)
    shutil.copy2(REVIEW/'assignment-cover.svg',ASSETS/'assignment-cover.svg')
    runtime=json.loads((ROOT/'docs/governance/reference-v3.1-publication-r2/SOURCE_LOCK.json').read_text())['runtimePagination']
    assert sha(ASSETS/'paginate.js')==runtime['sha256'],'Runtime paginator must match its publication lock'
    css=(REVIEW/'publication.css').read_text().replace('/src/assets/fonts/','../../../assets/fonts/').replace('/src/ai-project/assets/proposal-fonts/','../proposal-fonts/')
    # WeasyPrint 66 does not implement inset; explicit edges preserve the approved browser geometry.
    css+='\n.cover-sheet .page-content,.cover-content{top:0;right:0;bottom:0;left:0}\n'
    css+='\n.cover-content>.cover-render{position:absolute;top:0;right:0;bottom:0;left:0;width:100%;height:100%;object-fit:contain}\n'
    (ASSETS/'publication.css').write_text(css)
    source={'master':'3.1','publication_revision':'r2','approval':'docs/design/publication-layout-2026-11-03/APPROVAL.json','canonical_Master_sha256':sha(ROOT/'docs/reference/SAQR_MASTER_PROPOSAL_V3_1_2026-11-03.md'),'papers':{}}
    for name in ['proposal','assignment']:
        tree=html.parse(str(REVIEW/f'{name}.html'));template=tree.xpath('//template')[0]
        for image in template.xpath('.//img[@src]'):
            src=image.get('src')
            src=src.replace('/src/ai-project/assets/publication-v3.1/','').replace('/src/ai-project/assets/proposal-artwork/','../proposal-artwork/')
            image.set('src',src)
        content=html.tostring(template,encoding='unicode')
        title='Saqr · Project proposal' if name=='proposal' else 'Saqr · Assignment #2'
        text=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><link rel="icon" href="data:,"><link rel="stylesheet" href="publication.css"></head><body data-document="{name}"><header class="toolbar"><strong>{title}</strong><a href="{name}.pdf" download>Download PDF</a><a href="saqr-submission-v3.1-r2.zip" download>Submission bundle</a><a href="/docs/reference/SAQR_MASTER_PROPOSAL_V3_1_2026-11-03.md">Master v3.1 source</a><span id="page-count" role="status">Preparing pages…</span></header>{content}<main class="sheets" aria-label="{title}"></main><script type="module" src="paginate.js"></script></body></html>'''
        (ASSETS/f'{name}.html').write_text(text)
        source['papers'][name]={'approved_preview':str((REVIEW/f'{name}.html').relative_to(ROOT)),'approved_preview_sha256':sha(REVIEW/f'{name}.html'),'html_sha256':sha(ASSETS/f'{name}.html'),'pages':17 if name=='proposal' else 20}
    (ASSETS/'SOURCE.json').write_text(json.dumps(source,indent=2)+'\n')
    print('Approved r2 publication sources prepared; previous assets and Master remain exact.')

if __name__=='__main__':prepare()
