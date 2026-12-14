"""Build/check the editable report and evidence bindings; never export a PDF."""
from pathlib import Path
import argparse, hashlib, html, json, re

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
EVIDENCE=ROOT/'evaluations/nlp/results/diagnostic-pilot-2026-12-10'

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def outputs():
    data=json.loads((HERE/'report.json').read_text())
    assert data['main_pages']==4
    assert [p['kind'] for p in data['pages']]==['main']*4+['references','appendix']
    assert data['student']=='Mohammad Abu Jafar' and data['professor']=='Artem Shelmanov'
    assert data['course']=='Applied Natural Language Processing'
    assert re.fullmatch('[0-9a-f]{40}',data['assessed_code_commit'])
    assert data['repository']=='https://github.com/moeintel/saqr'
    for key in ['source','record']:
        assert digest(ROOT/data['predecessor'][key])==data['predecessor'][key+'_sha256']
    result=json.loads((EVIDENCE/'result.json').read_text())
    manifest=json.loads((EVIDENCE/'MANIFEST.json').read_text())
    assert result['status']=='completed' and len(result['rankings'])==40
    assert len(result['quotation_outputs'])==10 and len(result['paired_query_differences'])==30
    assert result['independent_validation'] is False and result['held_out_evaluation'] is False
    for name,info in manifest['published_files'].items():
        assert digest(EVIDENCE/name)==info['sha256'],name
    assert digest(EVIDENCE/'result.json')==manifest['result_sha256']
    paper=hashlib.sha256(json.dumps(data['pages'],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    download=''
    if data['pdf']:
        pdf=data['pdf'];artifact=HERE/pdf['filename']
        assert pdf['filename']=='Saqr_ANLP_Final_Report_Mohammad_Abu_Jafar_2026-12-10.pdf'
        assert pdf['paper_sha256']==paper and pdf['pages']==6
        assert digest(artifact)==pdf['sha256'] and artifact.stat().st_size==pdf['bytes']<100000000
        download=f'<a href="{pdf["filename"]}" download>Download final PDF</a>'
    pages='\n'.join(f'<article class="sheet" id="{p["id"]}" data-report-kind="{p["kind"]}" aria-label="Report page {n}"><div class="page-content">{p["html"]}</div><footer class="folio" aria-label="Page {n}">{n}</footer></article>' for n,p in enumerate(data['pages'],1))
    guide=''.join(f'<section><h3>{html.escape(s["title"])}</h3><p class="submission-state">{html.escape(s["state"])}</p><p>{html.escape(s["text"])}</p></section>' for s in data['submission'])
    document=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(data['title'])} — final submission</title><link rel="stylesheet" href="publication.css"></head><body>
<nav class="review-toolbar" aria-label="Report navigation"><a href="#report-page-1">Main report</a><a href="#report-page-5">References</a><a href="#report-page-6">Appendix</a><a href="#submission-title">Submission steps</a>{download}</nav>
<main class="sheets" data-main-pages="4" data-total-pages="6" data-assessed-commit="{data['assessed_code_commit']}">{pages}</main>
<aside class="submission-guide"><h2 id="submission-title" tabindex="-1">What to submit</h2><p>{html.escape(data['state'])}</p>{guide}<p>This guide and navigation are outside the printed report.</p></aside></body></html>\n'''
    evidence_paths=['evaluations/nlp/diagnostic_pilot.py','evaluations/nlp/diagnostic_pilot_protocol.json','evaluations/nlp/protocol.json','evaluations/research/supplier-index-fixture.json','evaluations/nlp/data/development_fixture.json','config/retrieval.example.json','config/reranking-tinybert.example.json','config/reranking.example.json']+[str(f.relative_to(ROOT)) for f in sorted(EVIDENCE.iterdir()) if f.is_file()]
    source={'state':data['state'],'student':data['student'],'course':data['course'],'professor':data['professor'],'source':str((HERE/'report.json').relative_to(ROOT)),'source_sha256':digest(HERE/'report.json'),'build_sha256':digest(Path(__file__)),'stylesheet_sha256':digest(HERE/'publication.css'),'reader':str((HERE/'report.html').relative_to(ROOT)),'reader_sha256':hashlib.sha256(document.encode()).hexdigest(),'assessed_code_commit':data['assessed_code_commit'],'repository':data['repository'],'paper_sha256':paper,'main_pages':4,'references_pages':1,'appendix_pages':1,'format':{'paper':'A4','columns':1,'margins_cm':2.5,'body_font':'Times New Roman','body_pt':12,'line_spacing':1.15,'paragraph_before_pt':0,'paragraph_after_pt':6,'first_line_indent':0,'title_pt':16,'section_pt':14,'subsection_pt':12,'heading_before_pt':12,'heading_after_pt':6,'table_pt':10.5,'code_pt':10,'page_numbers':'bottom right','separate_cover':False},'evidence':[{'path':name,'sha256':digest(ROOT/name)} for name in evidence_paths],'evidence_boundary':data['evidence_boundary'],'predecessor':data['predecessor'],'pdf_generated':bool(data['pdf']),'pdf':data['pdf'],'original_labels_proposal_protocols_master_and_previous_reports_changed':False,'native_reader':'Preserved 9 December edition; this successor is a separate submission artifact.'}
    return {HERE/'report.html':document,HERE/'SOURCE.json':json.dumps(source,indent=2,ensure_ascii=False)+'\n'}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    for path,body in outputs().items():
        if args.check:assert path.read_text()==body,str(path)+' is stale'
        else:path.write_text(body)
    print('Checked editable report/evidence bindings.' if args.check else 'Built editable report/evidence bindings; no PDF generated.')
