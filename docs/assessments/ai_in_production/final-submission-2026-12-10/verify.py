"""Check artifact completeness and preserved evidence; CI pass is an explicit option."""
from pathlib import Path
from html.parser import HTMLParser
import argparse, csv, hashlib, json, re, subprocess, xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--source-root',type=Path,default=HERE.parents[3]);parser.add_argument('--require-ci-pass',action='store_true');args=parser.parse_args();root=args.source_root
    report=json.loads((HERE/'report.json').read_text());assert report['student']=='Mohammad Abu Jafar';assert report['professor']=='Prof. Manzoor Ahmed Khan';assert report['course']=='Artificial Intelligence in Production (MAAI7501-001)';assert len(report['pages'])==report['main_pages']==8
    assert [p['number'] for p in report['pages']]==list(range(1,9))
    headings=[block[1] for page in report['pages'] for block in page['blocks'] if block[0]=='h2'];assert [int(h.split('.',1)[0]) for h in headings]==list(range(1,10))
    body='\n'.join(str(block[1]) for page in report['pages'] for block in page['blocks']);assert not re.search(r'\[TO.?DO\]|\[to be supplied|INSERT HERE',body,re.I)
    class Pages(HTMLParser):
        def __init__(self):super().__init__();self.ids=[]
        def handle_starttag(self,tag,attrs):
            a=dict(attrs)
            if tag=='article' and a.get('class')=='sheet':self.ids.append(a.get('id'))
    html=Pages();html.feed((HERE/'report.html').read_text());assert html.ids==['page-'+str(n) for n in range(1,9)]
    predecessor=json.loads((HERE/'PREDECESSOR_PRESERVATION.json').read_text());assert len(predecessor['files'])==44
    for item in predecessor['files']:assert sha(root/item['path'])==item['sha256'],item['path']
    old=root/'docs/assessments/ai_in_production/final-submission-2026-12-09'
    assert sha(HERE/'references/current-proposal-v0.12-cover-r3.pdf')==sha(old/'references/current-proposal-v0.12-cover-r3.pdf')
    assert sha(HERE/'references/LMS_REQUIREMENTS.txt')==sha(old/'LMS_REQUIREMENTS.txt')
    for p in (old/'evidence').iterdir():assert sha(HERE/'evidence/local'/p.name)==sha(p)
    for name in ['Inter-Regular.ttf','Inter-SemiBold.ttf','OFL.txt']:assert sha(HERE/'fonts'/name)==sha(root/'web/src/assets/fonts'/name)
    matrix=json.loads((HERE/'traceability.json').read_text());rows=list(csv.DictReader((HERE/'traceability.csv').open()));assert len(matrix['rows'])==len(rows)==40;assert len({r['id'] for r in rows})==40
    anchors=0
    for item,row in zip(matrix['rows'],rows,strict=True):
        assert row['id']==item['id'] and row['proposed_status']==item['proposed_status'] and row['requirement']==item['component']
        assert row['justification']==item['gap_or_qualification']
        for anchor in item['current_anchors']:
            if not anchor['resolved']:continue
            raw=subprocess.check_output(['git','show',report['source_commit']+':'+anchor['path']],cwd=root)
            assert hashlib.sha256(raw).hexdigest()==anchor['sha256'],anchor['path']
            assert anchor['needle'] in raw.decode().splitlines()[anchor['line']-1]
            anchors+=1
    assert anchors==139
    targets=json.loads((HERE/'targets-and-results.json').read_text());assert len(targets['rows'])==11
    original=json.loads((root/'docs/assessments/ai_in_production/final-submission-2026-12-09/targets-and-results.json').read_text());assert targets==original,'Do not silently revise proposal targets or promote unmeasured results'
    owner=json.loads((HERE/'owner-confirmations.json').read_text());assert owner['faculty_document_attached'] is False;assert 'User states' in owner['AI_written_report_permission'];assert owner['initial_feedback']
    assert not any(p.name=='.env' or p.suffix in {'.db','.sqlite','.sqlite3','.mp4','.mov'} for p in HERE.rglob('*'))
    source=json.loads((HERE/'SOURCE.json').read_text());assert source['master_done']==14 and source['master_remaining']==8
    assert source['master_ledger_sha256']=='7478d2e5aae2ffa560d61d5bd37f76cf53385d4685e04397cfdaa8ea73ed5c40'
    old_figure=(old/'architecture.svg').read_text()
    expected_figure=old_figure.replace('AS-BUILT LOCAL DEPLOYMENT / EDITABLE REVIEW','AS-BUILT LOCAL DEPLOYMENT / 10 DECEMBER 2026').replace('Published runtime code 0df1d7f8 · separate from the proposal diagram','Assessed source '+report['source_commit'][:8]+' · observed Mac application; Linux repair recorded separately').replace('SOURCE: architecture.json · exact code/configuration hashes · no proposal, method or master-ledger revision','SOURCE: assessed release '+report['source_commit'][:8]+' · editable SVG · report and traceability provide the evidence links')
    assert (HERE/'architecture.svg').read_text()==expected_figure,'Only three explicit source/date captions may differ from the preserved original figure'
    repair=json.loads((HERE/'evidence/linux-collection-monitor/REPAIR.json').read_text())
    assert repair['reader_after_sha256']==hashlib.sha256(subprocess.check_output(['git','show',report['source_commit']+':backend/src/saqr/integrations/search/reader.py'],cwd=root)).hexdigest()
    for name,digest in repair['files'].items():assert sha(HERE/'evidence/linux-collection-monitor'/name)==digest,name

    ci_path=HERE/'hosted-ci.json'
    ci=json.loads(ci_path.read_text()) if ci_path.exists() else {'complete_success':False}
    folders={48536295273:'initial',48538619358:'second',48553577772:'third',48566716653:'fourth',48569988981:'fifth',48576628391:'sixth'}
    for attempt in ci.get('attempts',[]):
        assert attempt['run_id'] in folders
        for item in attempt['files']:assert sha(HERE/'evidence/hosted'/folders[attempt['run_id']]/item['path'])==item['sha256']
    assert source['source_commit']==report['source_commit']==json.loads((HERE/'submission.json').read_text())['source_commit']
    if args.require_ci_pass:
        assert ci['complete_success'],'A completed hosted CI pass is required for strict finalization'
        passed=ci['latest_pass'];assert passed['run_id']==48576628391 and passed['conclusion']=='success'
        assert passed['source_commit']==report['source_commit']
        assert passed['frontend']=={'passed':1645,'failed':0}
        for stage in ['syntax','static_build','verification_image_build','test_environment_build']:assert passed[stage]=='passed'
        suite=ET.parse(HERE/'evidence/hosted/sixth/backend.xml').getroot().find('testsuite')
        counts={key:int(suite.get(key)) for key in ['tests','failures','errors','skipped']}
        assert counts['tests']==5670 and counts['failures']==counts['errors']==0
        assert counts['skipped']==2,'Unexpected skipped cases must be reviewed rather than silently accepted'
        assert passed['backend']=={'passed':5668,'failed':0,'skipped':2,'errors':0,'collected':5670}
        cases=list(suite.iter('testcase'));assert len(cases)==5670
        identities=[(t.get('classname'),t.get('name')) for t in cases];assert len(set(identities))==5670
        skips=[t for t in cases if t.find('skipped') is not None]
        assert all(t.get('classname')=='unit.test_provider_effort' and 'test_new_versions_preserve_exact_wire_and_old_declared_effort' in t.get('name') for t in skips)

    print(json.dumps({'result':'Final candidate structure/source checks passed','report_pages':8,'required_headings':9,'traceability_rows':40,'code_anchors':anchors,'proposal_targets':11,'predecessor_files_exact':44,'master':'14 Done / 8 Remaining','CI_pass_claimed':ci['complete_success'],'new_PDFs':len(list((HERE/'exports').glob('*.pdf'))) if (HERE/'exports').exists() else 0}))
if __name__=='__main__':main()
