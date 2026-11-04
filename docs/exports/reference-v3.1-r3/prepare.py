"""Prepare the approved editorial projections; preserve all earlier editions."""
from pathlib import Path
import hashlib,json,shutil
from lxml import html
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
REVIEW=ROOT/'docs/design/editorial-publications-2026-11-04';OLD=ROOT/'web/src/ai-project/assets/publication-v3.1-r2';ASSETS=ROOT/'web/src/ai-project/assets/publication-v3.1-r3'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
approval=json.loads((ROOT/'docs/governance/reference-v3.1-publication-r3/APPROVAL.json').read_text());assert approval['answer']=='Approve both editions (Recommended)'
for name,digest in approval['preview_pins'].items():assert sha(REVIEW/name)==digest,name
ASSETS.mkdir(parents=True,exist_ok=True)
for directory in ['diagrams','figures']:shutil.copytree(OLD/directory,ASSETS/directory,dirs_exist_ok=True)
for name in ['assignment-cover.svg','cover-proposal.png','cover-assignment.png','COVER_RENDER.json']:shutil.copy2(OLD/name,ASSETS/name)
css=(REVIEW/'editorial.css').read_text().replace(':root{',':host,:root{').replace('/src/assets/fonts/','../../../assets/fonts/').replace('/src/ai-project/assets/proposal-fonts/','../proposal-fonts/')
css+='''\n/* Publication framing; approved paper layout is unchanged. */
.sheets{margin-left:0;padding:24px 0}.toolbar{display:flex;gap:16px;align-items:center;padding:12px 20px;border-bottom:1px solid #d6d8d5;font:12px/1.5 Inter,sans-serif;background:#f3f0e8}.toolbar [data-layout-status]{color:#742d3e}
.cover .page-body{top:0;right:0;bottom:0;left:0}.cover .chunk{position:relative}.cover-render{position:absolute;top:0;left:0;right:0;bottom:0;width:100%;height:100%;object-fit:contain}
:host{display:block;color:#2b2d2f;background:transparent}:host .toolbar{display:none}:host .sheets{margin:0;padding:0}@media screen{:host .sheets{zoom:var(--assignment-screen-scale,1)}}@media print{.toolbar{display:none}.sheets{display:block;margin:0;padding:0}.sheet{margin:0;border:0;break-after:page}.sheet:last-child{break-after:auto}}
'''
(ASSETS/'publication.css').write_text(css)
js=(REVIEW/'layout.js').read_text()
js=js.replace('export async function mountPublication(){','export async function mountPublication(root=document){\n const owner=root.ownerDocument||document,host=root.host||owner.body;')
js=js.replace('document.querySelector','root.querySelector').replace('document.body.dataset','host.dataset').replace('document.fonts','owner.fonts').replace('document.create','owner.create').replace('document.importNode','owner.importNode')
js=js.replace('kind=host.dataset.document','kind=host.dataset.publicationKind||host.dataset.document')
old=" const nav=root.querySelector('[data-page-index]');nav.replaceChildren();plan.forEach((p,i)=>{const a=owner.createElement('a');a.href='#page-'+(i+1);const n=owner.createElement('span');n.textContent=String(i+1).padStart(2,'0');const t=owner.createElement('span');t.textContent=p.title;a.append(n,t);nav.append(a);});"
new=old.replace('nav.replaceChildren();plan.forEach','if(nav){nav.replaceChildren();plan.forEach')+'}'
assert old in js;js=js.replace(old,new)
js=js.replace(' return {pages:pages.length,overflow};'," host.dispatchEvent(new CustomEvent('assignment-ready',{bubbles:true}));\n if(overflow.length)throw new Error('Publication layout overflow');\n return {pages:pages.length,overflow};")
js+='\nif(typeof document!==\'undefined\'&&document.querySelector(\'script[type="module"][src$="paginate.js"]\'))mountPublication();\n'
(ASSETS/'paginate.js').write_text(js)
record={'master':'3.1','publication_revision':'r3','approval':'docs/governance/reference-v3.1-publication-r3/APPROVAL.json','canonical_Master_sha256':sha(ROOT/'docs/reference/SAQR_MASTER_PROPOSAL_V3_1_2026-11-03.md'),'papers':{}}
for name,count in [('proposal',13),('assignment',17)]:
 tree=html.parse(str(REVIEW/f'{name}.html'));template=tree.xpath('//template')[0];plan=tree.xpath('//script[@id="page-plan"]')[0]
 for image in template.xpath('.//img'):
  src=image.get('src');image.set('src',src.replace('/src/ai-project/assets/publication-v3.1-r2/',''))
 title='Saqr · Project proposal' if name=='proposal' else 'Saqr · Assignment #2'
 text=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><link rel="icon" href="data:,"><link rel="stylesheet" href="publication.css"></head><body data-document="{name}"><header class="toolbar"><strong>{title}</strong><a href="{name}.pdf" download>Download PDF</a><a href="saqr-submission-v3.1-r3.zip" download>Submission bundle</a><a href="/docs/reference/SAQR_MASTER_PROPOSAL_V3_1_2026-11-03.md">Master v3.1 source</a><span id="page-count" role="status">Preparing pages…</span><span data-layout-status role="status"></span></header>{html.tostring(template,encoding='unicode')}{html.tostring(plan,encoding='unicode')}<main class="sheets" aria-label="{title}"></main><script type="module" src="paginate.js"></script></body></html>'''
 (ASSETS/f'{name}.html').write_text(text)
 record['papers'][name]={'approved_preview':str((REVIEW/f'{name}.html').relative_to(ROOT)),'approved_preview_sha256':sha(REVIEW/f'{name}.html'),'html_sha256':sha(ASSETS/f'{name}.html'),'pages':count}
(ASSETS/'SOURCE.json').write_text(json.dumps(record,indent=2)+'\n');print('Approved 13/17-page editorial assets prepared.')
