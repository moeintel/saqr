"""Prepare an isolated layout review. No canonical source, app or PDF is written."""
from pathlib import Path
import hashlib,json,re
from lxml import html,etree

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
CURRENT=ROOT/'web/src/ai-project/assets/publication-v3.1'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

css=(CURRENT/'publication.css').read_text()
css=css.replace("../../../assets/fonts/", "/src/assets/fonts/").replace("../proposal-fonts/", "/src/ai-project/assets/proposal-fonts/")
css+='''
/* Restore the original Master typography and use it for both documents. */
:host,:root,.sheet{font-size:14.667px;line-height:1.48}
.running{font-size:10.667px;font-weight:400}.running span:first-child{font-family:ProposalTitle;font-weight:600;font-size:12px}
.folio{font-size:10.667px}.eyebrow{font-size:10px}
h1{font-size:30px;line-height:1.2}h2{font-size:23px;font-weight:600;line-height:1.22;border-bottom:0;padding:12px 0 0;margin-bottom:18px}
h3{font-family:ProposalSans;font-size:17.333px;line-height:1.3;font-weight:600;margin:21px 0 11px}
h4{font-family:ProposalSans;font-size:14.667px;font-weight:600}
table{font-size:13.333px;line-height:1.4}th{font-family:ProposalSans;font-size:inherit;font-weight:600}
td,th{padding:11px 13px}td:first-child{font-weight:500}
.compact{font-size:12px;line-height:1.38}.compact td,.compact th{padding:5px 10px}
.technical-matrix{font-size:12.5px;line-height:1.4}.technical-matrix td,.technical-matrix th{padding:6px 10px}
.comparison th:first-child,.comparison td:first-child{width:50%;font-weight:400;color:var(--ink)}
.comparison th{font-weight:600!important;color:var(--navy)!important}
.note{line-height:1.4;padding-block:6px}
figcaption{font-size:12px;line-height:1.4}.question{font-size:16px}
.cover-title{margin-top:0}.cover-title h1{font-size:30px}.cover-subtitle{font-size:20px}
.cover-grid{margin:16px 0}.cover-grid h3{font-family:ProposalSans}
.cover-sheet .running,.cover-sheet .folio{display:none}
.cover-sheet .page-content{inset:0}.cover-content{position:absolute;inset:0}
.cover-content img{width:100%;height:100%;display:block;object-fit:contain}
.cover-content h1{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.paragraph-continuation{margin-top:0}.section-heading:empty{display:none}
.toolbar{position:sticky;top:0;z-index:100;background:#f3f0e8;border-bottom:1px solid #d6d8d5;gap:12px}
.toolbar button,.toolbar a{font:inherit;padding:7px 10px;border:1px solid #d6d8d5;border-radius:2px;background:#fbf9f4;color:#173b57;text-decoration:none;cursor:pointer}
.toolbar [data-edit]{background:#742d3e;color:#fff;border-color:#742d3e}.toolbar [role=status]{color:#6d6b67}
.review-note{padding:10px 20px;border-bottom:1px solid #d6d8d5;font:12px/1.5 ProposalSans,Arial,sans-serif;color:#6d6b67}
.editor{padding:20px;border-bottom:1px solid #d6d8d5;background:#fbf9f4}.editor[hidden]{display:none}
.editor textarea{width:100%;min-height:140px;font:14px/1.5 ProposalSans,Arial,sans-serif;padding:12px;border:1px solid #d6d8d5;color:#2b2d2f;background:#fff}
.editor select{max-width:100%;padding:8px;margin-bottom:12px}.editor button{padding:8px 12px;border:1px solid #742d3e;background:#742d3e;color:white}
@media print{.review-note,.editor{display:none}}
'''
(HERE/'publication.css').write_text(css)

changes=[]
for name in ['proposal','assignment']:
    tree=html.parse(str(CURRENT/f'{name}.html'))
    template=tree.xpath('//template[@id="document-source"]')[0]
    for section in template:
        section.attrib.pop('data-cover',None)
    # Keep all existing proposal introduction text after the restored illustrated cover.
    for wrap in template.xpath('.//div[@class="cover-title"]'):
        parent=wrap.getparent();position=parent.index(wrap)
        for child in list(wrap):parent.insert(position,child);position+=1
        parent.remove(wrap)
    cover=etree.Element('section',{'id':name+'-cover','data-cover':'true','data-title':'Original Saqr cover'})
    etree.SubElement(cover,'h1').text='Saqr · '+('Project proposal' if name=='proposal' else 'AIP Assignment #2')
    original='/src/ai-project/assets/proposal-artwork/reference-v2.9/cover-v2.9.svg'
    if name=='assignment':
        raw=(ROOT/'web/src/ai-project/assets/proposal-artwork/reference-v2.9/cover-v2.9.svg').read_text()
        assert raw.count('>PROJECT PROPOSAL<')==1
        raw=raw.replace('>PROJECT PROPOSAL<','>AIP ASSIGNMENT #2<').replace('SAQR — Project Proposal','SAQR — AIP Assignment #2')
        (HERE/'assignment-cover.svg').write_text(raw)
        original='assignment-cover.svg'
    etree.SubElement(cover,'img',{'src':original,'alt':'Original Saqr illustrated cover: falcon wordmark, sourcing artwork, five capability symbols, author and professors.'})
    template.insert(0,cover)
    for image in template.xpath('.//img[@src]'):
        if image.get('src').startswith(('diagrams/','figures/')):image.set('src','/src/ai-project/assets/publication-v3.1/'+image.get('src'))
    if name=='proposal':
        for heading in template.xpath('.//section[@id="p14"]/h3'):
            if heading.text_content()=='References':heading.set('data-page-start','true')
        for note in template.xpath('.//section[@id="p14"]/p[@class="small"]'):
            sentence='Sections on production focus and lifecycle should be discussed with Prof. Manzoor before submission.'
            if sentence in note.text_content():
                note.text=note.text.replace(sentence,'').rstrip()
                changes.append({'before':sentence,'after':'Moved to the review checklist outside the submission.'})
    if name=='assignment':
        for table in template.xpath('.//table'):
            if not 'compact' in table.get('class','').split():table.set('class',table.get('class','')+' technical-matrix')
            if table.xpath('.//thead/th|.//thead/tr/th') and table.xpath('string(.//thead/tr/th[1])').startswith('Experiment 1'):
                table.set('class',table.get('class','')+' comparison')
        editorial=[]
        for node in template.xpath('.//p'):
            if node.text_content().startswith(('The six diagrams cover','This draft is organized')):
                editorial.append(html.tostring(node,encoding='unicode'));node.getparent().remove(node)
        assert len(editorial)==2
        (HERE/'editorial-notes.html').write_text('\n'.join(editorial))
        replacements={
            'full current-view shapes are summarized on page 12.':'full current-view shapes are summarized in the persistence and response-shape section.',
            'the resource limits on page 3':'the resource limits in the component and resource section',
            'Pages 1–8:':'Requirements, interfaces, harness and state:',
            'Pages 2–10,13:':'Components, AI execution, parallelism, serving and deployment:',
            'Pages 4–5,11–15:':'Interfaces, data, lifecycle and security:',
            'Pages 1,10,16–17:':'Requirements, cost, validation and reproducibility:',
        }
        for before,after in replacements.items():
            found=False
            for node in template.iter():
                for field in ['text','tail']:
                    value=getattr(node,field)
                    if value and before in value:setattr(node,field,value.replace(before,after));found=True
            assert found,before
            changes.append({'before':before,'after':after})
    for e in template.xpath('.//p|.//td|.//th|.//h1|.//h2|.//h3|.//h4|.//li|.//figcaption'):
        if not e.xpath('.//p|.//td|.//th|.//li'):e.set('data-edit-id',str(len(template.xpath('.//*[@data-edit-id]'))))
    title='Project proposal' if name=='proposal' else 'Assignment #2'
    content=html.tostring(template,encoding='unicode')
    if name=='assignment':
        for before,after in {
            'in the persistence and response-shape section':'in the <a href="#a12">persistence and response-shape section</a>',
            'the resource limits in the component and resource section':'the resource limits in the <a href="#a03">component and resource section</a>',
            'Requirements, interfaces, harness and state:':'<a href="#a01">Requirements</a>, <a href="#a04">interfaces</a>, <a href="#a07">harness</a> and <a href="#a08">state</a>:',
            'Components, AI execution, parallelism, serving and deployment:':'<a href="#a03">Components</a>, <a href="#a06">AI execution</a>, <a href="#a09">parallelism</a>, <a href="#a10">serving</a> and <a href="#a13">deployment</a>:',
            'Interfaces, data, lifecycle and security:':'<a href="#a04">Interfaces</a>, <a href="#a11">data</a>, <a href="#a14">lifecycle</a> and <a href="#a15">security</a>:',
            'Requirements, cost, validation and reproducibility:':'<a href="#a01">Requirements</a>, <a href="#a10">cost</a>, <a href="#a16">validation</a> and <a href="#a17">reproducibility</a>:'
        }.items():content=content.replace(before,after)
    document=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Saqr · {title} layout review</title><link rel="icon" href="data:,"><link rel="stylesheet" href="publication.css"></head><body data-document="{name}"><header class="toolbar"><strong>Saqr · {title}</strong><a href="index.html">Review and audit</a><a href="{'assignment' if name=='proposal' else 'proposal'}.html">{'Assignment #2' if name=='proposal' else 'Proposal'}</a><button type="button" data-edit aria-expanded="false">Edit text</button><button type="button" data-save>Save locally</button><button type="button" data-reset>Restore supplied preview</button><a href="/src/ai-project/assets/publication-v3.1/{name}.pdf">Previously approved PDF</a><span id="page-count" role="status">Preparing pages…</span></header><p class="review-note">Editable layout preview. Original cover and Master typography restored. Canonical Master v3.1, core, protocols, main, running app and existing PDFs are unchanged. New PDF export waits for approval of this layout.</p><section class="editor" hidden><label>Choose a text block <select data-blocks></select></label><textarea data-text aria-label="Edit selected text"></textarea><button type="button" data-apply>Apply and repaginate</button><span data-edit-status role="status"></span></section>{content}<main class="sheets" aria-label="{title}"></main><script type="module" src="edit.js"></script></body></html>'''
    (HERE/f'{name}.html').write_text(document)
(HERE/'WORDING_DIFF.json').write_text(json.dumps(changes,indent=2)+'\n')
print('Two isolated editable previews prepared; no PDFs or active files changed.')
