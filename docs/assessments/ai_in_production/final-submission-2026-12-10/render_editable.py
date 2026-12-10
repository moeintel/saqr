"""Render editable HTML/Markdown from report.json; never produces a PDF."""
from pathlib import Path
from html import escape
import json
P=Path(__file__).resolve().parent
data=json.loads((P/'report.json').read_text())
def render(kind,body):
    if kind=='title':return '<h1>'+escape(body)+'</h1>'
    if kind in {'h2','h3','p'}:return '<'+kind+'>'+escape(body)+'</'+kind+'>'
    if kind in {'subtitle','identity'}:return '<div class="'+kind+'">'+escape(body)+'</div>'
    if kind=='code':return '<pre>'+escape(body)+'</pre>'
    if kind=='table':return '<table><thead><tr>'+''.join('<th>'+escape(x)+'</th>' for x in body['head'])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+escape(x)+'</td>' for x in row)+'</tr>' for row in body['rows'])+'</tbody></table>'
    if kind=='flow':return '<div class="flow">'+''.join('<div class="stage"><strong><span class="number">'+n+'</span>'+escape(title)+'</strong><span>'+escape(text)+'</span></div>' for n,title,text in body)+'</div>'
    raise ValueError(kind)
html=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+escape(data['title'])+'</title><link rel="stylesheet" href="report.css"><div class="review-rail"><span>Editable report source · eight A4 pages</span><a href="index.html">Submission package</a></div>']
md=['# '+data['title'],'','Mohammad Abu Jafar · '+data['course'],'',data['professor']+' · 10 December 2026','']
for page in data['pages']:
    html+=['<article class="sheet" id="page-'+str(page['number'])+'"><header class="page-head"><span>Saqr · AI in Production</span><span>Final implementation · 10 Dec 2026</span></header><div class="content">'+''.join(render(*block) for block in page['blocks'])+'</div><footer class="page-foot"><span>Mohammad Abu Jafar · Prof. Manzoor Ahmed Khan</span><span>'+str(page['number'])+' / 8</span></footer></article>']
    for kind,body in page['blocks']:
        if kind in {'h2','h3'}:md += [('## ' if kind=='h2' else '### ')+body,'']
        elif kind=='p':md += [body,'']
        elif kind=='table':md += ['| '+' | '.join(body['head'])+' |','| '+' | '.join(['---']*len(body['head']))+' |']+['| '+' | '.join(row)+' |' for row in body['rows']]+['']
        elif kind=='code':md += ['```bash',body,'```','']
        elif kind=='flow':md += [n+'. **'+title+':** '+text for n,title,text in body]+['']
(P/'report.html').write_text(''.join(html)+'<script>(()=>{const fit=()=>{const scale=Math.min(1,Math.max(.1,(document.documentElement.clientWidth-24)/(210*96/25.4)));const value=String(scale);if(document.documentElement.style.getPropertyValue("--paper-scale")!==value)document.documentElement.style.setProperty("--paper-scale",value)};fit();window.addEventListener("resize",fit);new ResizeObserver(fit).observe(document.documentElement)})();</script>'+'</html>')
(P/'report.md').write_text('\n'.join(md))
print('Editable report refreshed from one canonical content source.')
