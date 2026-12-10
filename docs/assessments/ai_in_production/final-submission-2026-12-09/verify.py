"""Verify the supporting-material review; missing owner/CI results stay explicit."""
from pathlib import Path
import argparse, csv, hashlib, json, re, subprocess

HERE=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(root):
    source=json.loads((HERE/'SOURCE.json').read_text())
    checked=0
    for item in source['sources']:
        path=(root/item['path']).resolve()
        assert path.is_relative_to(root.resolve()),'Source escapes repository'
        # Evidence keeps its published source identity even while unrelated
        # documentation work is present in the operator's checkout.
        frozen=subprocess.run(['git','show',source['source_commit']+':'+item['path']],cwd=root,capture_output=True)
        raw=frozen.stdout if frozen.returncode==0 else path.read_bytes()
        assert hashlib.sha256(raw).hexdigest()==item['sha256'],item['path']
        if item['path'].startswith(('backend/src/','web/src/','deploy/','config/')):
            assert path.is_file() and digest(path)==item['sha256'],'Current runtime source drift: '+item['path']
        checked+=1
    submission=json.loads((HERE/'submission.json').read_text())
    assert submission['source_commit']==source['source_commit']
    assert [x['id'] for x in submission['artifacts']]==list(range(1,9))
    assert submission['state'].startswith('REVIEW CANDIDATE')
    assert not submission['self_written_report_received'] and not submission['current_demo_received']
    assert not submission['feedback_received'] and not submission['CI_pass']
    matrix=json.loads((HERE/'traceability.json').read_text())
    assert len(matrix['rows'])==40 and len({r['id'] for r in matrix['rows']})==40
    assert all(x['proposed_status'] in matrix['allowed_statuses'] for x in matrix['rows'])
    assert all(x['student_review_required'] for x in matrix['rows'])
    assert len(list(csv.DictReader((HERE/'traceability.csv').open())))==40
    assert len(list(csv.DictReader((HERE/'feedback-response.csv').open())))==0
    for row in json.loads((HERE/'code-anchor-checks.json').read_text())['anchors']:
        if row['resolved']:
            raw=subprocess.check_output(['git','show',source['source_commit']+':'+row['path']],cwd=root,text=True)
            assert row['needle'] in raw.splitlines()[row['line']-1]
    export=json.loads((root/'docs/exports/fall-2026-v0.12-cover-r3/EXPORT.json').read_text())
    assert digest(HERE/'references/current-proposal-v0.12-cover-r3.pdf')==export['pdf']['sha256']
    assert len(list(HERE.rglob('*.pdf')))==1,'Only the already approved reference PDF is included'
    master=json.loads((HERE/'master-checklist-reference.json').read_text())
    assert len(master['done'])==14 and len(master['remaining'])==8
    assert master['canonical_ledger_sha256']=='7478d2e5aae2ffa560d61d5bd37f76cf53385d4685e04397cfdaa8ea73ed5c40'
    assert not any(p.suffix in {'.db','.sqlite','.sqlite3'} or p.name=='.env' for p in HERE.rglob('*'))
    assert not list(HERE.glob('*REFERENCE_DRAFT*')),'AI-written reference must remain outside the submission package'
    ci=json.loads((HERE/'ci-plan.json').read_text());assert ci['trigger'].startswith('Manual') and ci['runtime_network']=='none'
    for action in ci['actions']:assert re.fullmatch('[0-9a-f]{40}',action['sha'])
    architecture=json.loads((HERE/'architecture.json').read_text());assert not architecture['proposal_diagram_reused'] and not architecture['diagram_PDF_generated']
    for item in architecture['sources']:assert digest(root/item['path'])==item['sha256']
    targets=json.loads((HERE/'targets-and-results.json').read_text())
    assert len(targets['rows'])==11
    proposal=subprocess.check_output(['git','show',source['source_commit']+':'+targets['proposal_path']],cwd=root,text=True).splitlines()
    for row in targets['rows']:
        assert proposal[row['source_line']-1]==row['metric']+' | '+row['proposal_target']
    for item in json.loads((HERE/'PREDECESSOR_PRESERVATION.json').read_text())['files']:
        assert digest(root/item['path'])==item['sha256'],'Historical Assignment#3 changed'
    print(json.dumps({'status':'supporting review verified; owner/CI gates remain open','source_files_checked':checked,'matrix_rows':40,'required_artifacts':8,'master':'14 Done /8 Remaining','AI_reference_excluded':True,'new_PDF_generated':False}))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--source-root',type=Path,default=HERE.parents[3]);args=parser.parse_args();verify(args.source_root)
