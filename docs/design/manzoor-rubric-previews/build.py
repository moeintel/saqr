"""Build the two review documents. Never writes a PDF or an active source."""
from pathlib import Path
import argparse,hashlib,json,re
from html import escape
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]

def build(name,title,short):
    body=(HERE/f'{name}-content.html').read_text()
    if name=='assignment':
        evidence=json.loads((HERE/'evidence/current/MANIFEST.json').read_text())
        assert evidence['status']=='passed'
        for row in evidence['runs']:
            prefix=row['experiment'].upper()
            body=body.replace('{{'+prefix+'_PYTEST}}',str(row['pytest_seconds']))
            body=body.replace('{{'+prefix+'_WALL}}',str(row['wall_seconds']))
        env=evidence['environment']
        body=body.replace('{{VALIDATION_ENV}}',escape(f"Python {env['python']}; SQLite {env['sqlite']}; pytest {env['pytest']}; {env['platform']}"))
    assert not re.search(r'\{\{[A-Z_]+\}\}',body), 'Unfilled evidence placeholder'
    sections=re.findall(r'<article class="sheet(?: [^"]*)?" id="([^"]+)" data-title="([^"]+)">',body)
    assert sections, name
    total=len(sections)
    counter=iter(range(1,total+1))
    body=re.sub(r'<article class="sheet([^"]*)" id="([^"]+)" data-title="([^"]+)">',lambda m:f'<article class="sheet{m[1]}" id="{m[2]}" data-title="{m[3]}"><div class="running"><span>SAQR / {escape(short)}</span><span>Review draft · 3 November 2026</span></div><div class="page-body">',body)
    def footer(_):
        number=next(counter)
        return f'</div><footer class="folio"><span>Master v3.0 unchanged · draft for author review</span><span>{number:02d} / {total:02d}</span></footer></article>'
    body=re.sub(r'</article>',footer,body)
    # Text blocks can be edited; diagrams, navigation and source records stay outside the editor.
    ids=iter(range(1,10000))
    body=re.sub(r'<(p|h1|h2|h3|h4|li|td|th)(\s[^>]*|)>',lambda m:f'<{m[1]}{m[2]} data-editable="{next(ids)}">',body)
    revision=hashlib.sha256(body.encode()).hexdigest()[:12]
    toc=''.join(f'<a href="#{ident}">{i:02d} · {label}</a>' for i,(ident,label) in enumerate(sections,1))
    navigation=''.join(f'<a class="button" href="{page}.html"'+(' aria-current="page"' if name==page else '')+f'>{label}</a>' for page,label in [('proposal','Short proposal'),('assignment','Assignment #2'),('index','Review & rubric map')])
    result=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)} · Saqr review</title><link rel="icon" href="data:,"><link rel="stylesheet" href="review.css"></head><body data-document="{name}" data-draft-revision="{revision}"><header class="toolbar"><span class="brand">Saqr</span><nav aria-label="Review documents">{navigation}</nav><button type="button" data-edit aria-pressed="false">Edit text</button><button type="button" data-save>Save edits</button><button type="button" data-reset>Restore draft</button><button type="button" data-download>Download HTML</button><span class="edit-status" role="status" data-edit-status>Editable preview · no new PDF</span></header><p class="edit-instructions">Use Edit text, then Save edits. Changes stay in this browser; they do not update Master v3.0 or the running app. HTML copies keep linked preview assets. {total} planned reading pages; long pages grow rather than clipping text.</p><div class="document-layout"><main class="pages" aria-label="{escape(title)}">{body}</main><aside class="contents"><h2>Contents</h2>{toc}<div class="meta">Source & review</div><a href="index.html#changes">What changes / what stays</a><a href="index.html#rubrics">Rubric crosswalk</a><a href="../../reference/SAQR_MASTER_PROPOSAL_V3_0_2026-10-31.md">Full Master v3.0 source</a><a href="SOURCE.json">Pinned source record</a><p class="small">Review draft. Submission and faculty acceptance unconfirmed. This preview grants no operating authority.</p></aside></div><script src="edit.js"></script></body></html>'''
    return result,total

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    manifest=json.loads((HERE/'SOURCE.json').read_text())
    for name,digest in manifest['protected'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    for name,title,short in [('proposal','Condensed project proposal','CONDENSED PROPOSAL'),('assignment','Assignment #2 · Technical architecture','AIP ASSIGNMENT 2')]:
        result,pages=build(name,title,short);path=HERE/f'{name}.html'
        if args.check:assert path.read_text()==result,f'Rebuild {path.name}'
        else:path.write_text(result)
        print(json.dumps({'document':name,'pages':pages,'mode':'checked' if args.check else 'built','PDF_generated':False}))

if __name__=='__main__':main()
