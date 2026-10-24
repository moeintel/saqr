"""Render the controlled Markdown candidates for review, without new dependencies."""
from pathlib import Path
from html import escape
import json
import re
import urllib.parse

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
P=OUT/'proposed-files'
changes=json.loads((OUT/'changes.json').read_text())
docs=[c['path'] for c in changes if c['after'] and c['path'].endswith('.md') and not c['path'].startswith('docs/archive/') and c['path']!='AGENTS.md']
def inline(text,origin):
    links=[]
    def a(m):
        label,url=m.groups()
        if '://' not in url and not url.startswith('#'):
            parsed=urllib.parse.urlsplit(url)
            path=(ROOT/'web'/parsed.path.lstrip('/')) if parsed.path.startswith('/src/') else ((ROOT/origin).parent/parsed.path).resolve()
            if path.is_relative_to(ROOT):
                relative=str(path.relative_to(ROOT));url=('proposed-files/' if (P/relative).exists() else '../../../')+relative
                if parsed.fragment:url+='#'+parsed.fragment
        links.append('<a href="'+escape(url,quote=True)+'">'+escape(label)+'</a>')
        return 'LINKTOKEN'+str(len(links)-1)+'ENDTOKEN'
    text=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',a,text)
    text=escape(text)
    text=re.sub(r'`([^`]+)`',r'<code>\1</code>',text)
    text=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',text)
    for n,link in enumerate(links):text=text.replace('LINKTOKEN'+str(n)+'ENDTOKEN',link)
    return text
def render(text,origin):
    lines=text.splitlines();out=[];i=0
    while i<len(lines):
        line=lines[i]
        if not line.strip():i+=1;continue
        if line.startswith('```'):
            code=[];i+=1
            while i<len(lines) and not lines[i].startswith('```'):code.append(lines[i]);i+=1
            out.append('<pre><code>'+escape('\n'.join(code))+'</code></pre>');i+=1;continue
        if line.startswith('#'):
            m=re.match(r'(#+) (.*)',line);level=min(len(m[1])+1,6)
            out.append(f'<h{level}>'+inline(m[2],origin)+f'</h{level}>');i+=1;continue
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].startswith('|'):
                fields=[x.strip() for x in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?',x) for x in fields):rows.append(fields)
                i+=1
            out.append('<div class="table-scroll"><table>'+''.join('<tr>'+''.join(('<th>' if n==0 else '<td>')+inline(x,origin)+('</th>' if n==0 else '</td>') for x in row)+'</tr>' for n,row in enumerate(rows))+'</table></div>');continue
        if re.match(r'^(?:- |\d+\. )',line):
            ordered=bool(re.match(r'^\d+\.',line));tag='ol' if ordered else 'ul';items=[]
            while i<len(lines) and re.match(r'^(?:- |\d+\. )',lines[i]):items.append(re.sub(r'^(?:- |\d+\. )','',lines[i]));i+=1
            out.append('<'+tag+'>'+''.join('<li>'+inline(x,origin)+'</li>' for x in items)+'</'+tag+'>');continue
        paragraph=[line];i+=1
        while i<len(lines) and lines[i].strip() and not re.match(r'^(?:#|\||```|- |\d+\. )',lines[i]):paragraph.append(lines[i]);i+=1
        out.append('<p>'+inline(' '.join(paragraph),origin)+'</p>')
    return ''.join(out)
nav=''.join(f'<a href="#doc-{n}">{escape(p)}</a>' for n,p in enumerate(docs))
sections=''.join(f'<section class="document-preview" id="doc-{n}"><p class="eyebrow">PROPOSED / {escape(path)}</p>{render((P/path).read_text(),path)}<p class="small"><a href="proposed-files/{escape(path)}">Exact Markdown source</a></p></section>' for n,path in enumerate(docs))
page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · Proposed current guides</title><link rel="stylesheet" href="audit.css"><style>.document-preview{background:#fbf9f4;padding:30px;max-width:960px;border:1px solid #d6d8d5}.document-preview h2{font-size:30px}.document-preview h3{font-size:21px;margin-top:28px}.document-preview p,.document-preview li{font-size:15px}.document-preview code{overflow-wrap:anywhere}.document-preview table{table-layout:auto}.document-preview th:first-child{width:auto}.document-preview pre{overflow:auto;background:#f3f0e8;border:1px solid #d6d8d5;padding:16px}.document-nav{display:grid;gap:6px;max-width:850px;font-size:13px}.table-scroll{overflow:auto}</style><body><header class="mast"><p class="eyebrow">SAQR / EXACT CANDIDATE WORDING</p><h1>Current guides, without the repair diary</h1><p class="lead">Read the proposed wording. Original sources and dated evidence remain preserved. These files have not replaced the active guides.</p><p><a href="index.html#diff">Back to scope and complete diff</a></p><nav class="document-nav">'''+nav+'</nav></header><main>'+sections+'</main></body></html>'
(OUT/'documents.html').write_text(page)
page=(OUT/'index.html').read_text()
label='<a class="button" href="documents.html">Read proposed current guides</a> '
if label not in page:page=page.replace('<a class="button" href="cleanup.diff">',label+'<a class="button" href="cleanup.diff">')
(OUT/'index.html').write_text(page)
print(json.dumps({'guides':len(docs),'preview':'documents.html'}))
