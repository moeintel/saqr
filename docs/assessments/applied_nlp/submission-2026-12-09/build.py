"""Reproduce the reviewed report reader; never run a model or export a PDF."""
from pathlib import Path
import argparse, hashlib, html, json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
ASSETS=ROOT/'web/src/ai-project/assets/anlp-submission-2026-12-09'
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def outputs():
    source=HERE/'report.json'
    data=json.loads(source.read_text())
    assert data['main_pages']==4
    assert [p['kind'] for p in data['pages']]==['main']*4+['references','appendix']
    paper_digest=hashlib.sha256(json.dumps(data['pages'],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    pdf=data.get('pdf');download=''
    if pdf:
        assert pdf['filename']=='Saqr_ANLP_Submission_Mohammad_Abu_Jafar.pdf'
        assert pdf['paper_sha256']==paper_digest and pdf['pages']==6
        artifact=ASSETS/pdf['filename']
        assert digest(artifact)==pdf['sha256'] and artifact.stat().st_size==pdf['bytes']<100000000
        download=f'<a data-report-pdf href="{pdf["filename"]}" download="{pdf["filename"]}">Download PDF</a>'
    pages='\n'.join(f'<article class="sheet" id="{p["id"]}" data-report-kind="{p["kind"]}" aria-label="Submission page {n}"><div class="page-content">{p["html"]}</div><footer class="folio" aria-label="Page {n}">{n}</footer></article>' for n,p in enumerate(data['pages'],1))
    guide='\n'.join(f'<section><h3>{html.escape(item["title"])}</h3><p class="submission-state">{html.escape(item["state"])}</p><p>{html.escape(item["text"])}</p></section>' for item in data['submission'])
    document=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(data['title'])} — Applied NLP submission</title><link rel="stylesheet" href="publication.css"></head><body>
{download}<main class="sheets" data-main-pages="4" data-total-pages="6" data-assessed-commit="{data['assessed_code_commit']}">{pages}</main>
<aside class="submission-guide" aria-labelledby="submission-title"><h2 id="submission-title" tabindex="-1">What to submit</h2><p>Applied Natural Language Processing submission · 40% of the course grade. The proposal and presentation are separate assessments.</p>{guide}<p>This guide is outside the report and is excluded from printing.</p></aside>
</body></html>\n'''
    evidence=[
        'evaluations/nlp/run.py','evaluations/nlp/data/development_fixture.json',
        'evaluations/nlp/results/development_results.json','evaluations/nlp/protocol.json',
        'evaluations/nlp/condition_study.py','evaluations/research/benchmark_compare.py',
        'backend/src/saqr/language/retrieval/baselines.py',
        'backend/src/saqr/workflows/hybrid_retrieval.py',
        'backend/src/saqr/model_service/embeddings.py',
        'backend/src/saqr/workflows/reranking.py',
        'backend/src/saqr/model_service/reranking.py',
        'config/retrieval.example.json','config/reranking.example.json',
        'config/reranking-tinybert.example.json',
    ]
    record={'status':data['state'],'document_kind':data['document_kind'],
        'student':data['student'],'professor':data['professor'],'course':data['course'],'predecessor':data['predecessor'],
        'assessed_code_commit':data['assessed_code_commit'],
        'source':str(source.relative_to(ROOT)),'source_sha256':digest(source),
        'build_sha256':digest(Path(__file__)),'requirements_path':'docs/assessments/applied_nlp/final-report-2026-12-08/requirements.txt','requirements_sha256':digest(ROOT/'docs/assessments/applied_nlp/final-report-2026-12-08/requirements.txt'),
        'reader':'web/src/ai-project/assets/anlp-submission-2026-12-09/report.html',
        'reader_sha256':hashlib.sha256(document.encode()).hexdigest(),
        'stylesheet_sha256':digest(ASSETS/'publication.css'),
        'main_pages':4,'references_pages':1,'appendix_pages':1,
        'format':{'paper':'A4','columns':1,'margins_cm':2.5,'body_font':'Times New Roman',
            'body_pt':12,'line_spacing':1.15,'paragraph_before_pt':0,'paragraph_after_pt':6,
            'first_line_indent':0,'title_pt':16,'section_pt':14,'subsection_pt':12,
            'heading_before_pt':12,'heading_after_pt':6,'table_pt':10.5,'code_pt':10,
            'page_numbers':'bottom right','separate_cover':False},
        'evidence':[{'path':p,'sha256':digest(ROOT/p)} for p in evidence],
        'evidence_boundary':data['evidence_boundary'],'paper_sha256':paper_digest,'pdf_generated':bool(pdf),'pdf':pdf,
        'original_proposal_protocols_and_master_changed':False,
        'native_destination':'#view=projects&project=anlp-final-report&section=report',
        'submission_destination':'#view=projects&project=anlp-final-report&section=submission'}
    return {ASSETS/'report.html':document,HERE/'SOURCE.json':json.dumps(record,ensure_ascii=False,indent=2)+'\n'}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    for path,text in outputs().items():
        if args.check:
            assert path.read_text()==text,str(path)+' is stale'
        else:
            path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text)
    print('Checked report reader and evidence bindings.' if args.check else 'Built report reader and evidence bindings; no PDF generated.')
