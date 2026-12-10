"""Assemble and verify the final upload ZIP after design/export approval and CI."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,subprocess,zipfile

HERE=Path(__file__).resolve().parent
NAME='Saqr_AI_In_Production_Final_Submission_Mohammad_Abu_Jafar'
def sha(data):return hashlib.sha256(data).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--approval',type=Path);parser.add_argument('--source-root',type=Path,default=HERE.parents[3]);args=parser.parse_args()
    report=json.loads((HERE/'report.json').read_text());ci=json.loads((HERE/'hosted-ci.json').read_text())
    planned={'archive':NAME+'.zip','source_repository':'https://github.com/moeintel/saqr','source_commit':report['source_commit'],'required_artifacts':8,'report_main_pages':8,'video':'Owner-reported waiver; no video file','PDF_names':['Saqr_AI_In_Production_Final_Report_Mohammad_Abu_Jafar.pdf','Saqr_As_Built_Architecture.pdf'],'excluded':['Private runtime data, credentials and mailbox','Uncommitted ANLP work','Git metadata','Unprovided feedback or invented faculty signatures'],'CI_complete_success':ci['complete_success'],'PDF_exported':(HERE/'exports/PDF_EXPORT.json').exists()}
    if not args.approval:
        print(json.dumps({'state':'Archive plan only; no ZIP/PDF generated',**planned},indent=2));return
    approval=json.loads(args.approval.read_text());assert approval['design_approved'] and approval['pdf_export_authorized'] and approval['package_assembly_authorized']
    assert approval['report_json_sha256']==sha((HERE/'report.json').read_bytes())
    assert approval['report_css_sha256']==sha((HERE/'report.css').read_bytes())
    assert approval['architecture_svg_sha256']==sha((HERE/'architecture.svg').read_bytes())
    assert ci['complete_success'],'Do not present incomplete CI as a completed final package'
    subprocess.run(['python3','-B',str(HERE/'verify.py'),'--source-root',str(args.source_root),'--require-ci-pass'],check=True)
    exported=json.loads((HERE/'exports/PDF_EXPORT.json').read_text());assert exported['report']['pages']==8 and exported['report']['all_source_text_verified']
    for kind in ['report','architecture']:
        item=exported[kind];assert sha((HERE/'exports'/item['filename']).read_bytes())==item['sha256']
    output=HERE/'exports'/(NAME+'.zip');assert not output.exists(),'Preserve an already assembled edition'
    entries={}
    for p in sorted(HERE.rglob('*')):
        if not p.is_file():continue
        rel=str(p.relative_to(HERE))
        if '__pycache__' in p.parts or p.suffix=='.pyc' or rel in {'exports/'+NAME+'.zip','exports/PACKAGE.json'}:continue
        assert not p.is_symlink() and p.name not in {'.env','case.db'} and p.suffix not in {'.db','.sqlite','.sqlite3'}
        assert '.git' not in p.parts
        entries[rel]=p.read_bytes()
    manifest={'edition':'10 December 2026','student':'Mohammad Abu Jafar','course':'Artificial Intelligence in Production (MAAI7501-001)','professor':'Prof. Manzoor Ahmed Khan','source_commit':report['source_commit'],'source_repository':'https://github.com/moeintel/saqr','hosted_CI':ci['latest_pass'],'report':exported['report'],'architecture':exported['architecture'],'owner_confirmations_sha256':sha((HERE/'owner-confirmations.json').read_bytes()),'master':'14 Done / 8 Remaining; external programme gates open','member_hashes':{n:sha(raw) for n,raw in entries.items()},'integrity_self_exclusions':['MANIFEST.json','SHA256SUMS.txt'],'requirements':[
        {'artifact':1,'file':'repository-and-release.md','delivery':'Repository link with Git history'},
        {'artifact':2,'file':'exports/'+exported['report']['filename'],'delivery':'Eight-page PDF and editable source'},
        {'artifact':3,'file':'exports/'+exported['architecture']['filename'],'delivery':'As-built PDF and SVG'},
        {'artifact':4,'file':'traceability.html','delivery':'40-row matrix plus feedback disclosure'},
        {'artifact':5,'file':'setup-and-operations.md','delivery':'Configuration, demonstration, tests and recovery'},
        {'artifact':6,'file':'evidence.html','delivery':'Exact local/hosted outcomes, failures and target limitations'},
        {'artifact':7,'file':'video-waiver.md','delivery':'Waived according to owner confirmation'},
        {'artifact':8,'file':'contribution-and-AI-use.md','delivery':'Contribution and AI-use declaration for student responsibility'},
    ]}
    for item in manifest['requirements']:assert item['file'] in entries,item
    entries['MANIFEST.json']=(json.dumps(manifest,indent=2)+'\n').encode()
    entries['SHA256SUMS.txt']=''.join(sha(raw)+'  '+name+'\n' for name,raw in sorted(entries.items())).encode()
    # Canonical member times identify the packaging edition, not evidence creation.
    with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,raw in sorted(entries.items()):
            item=zipfile.ZipInfo(NAME+'/'+name,date_time=(2026,12,10,0,0,0));item.compress_type=zipfile.ZIP_DEFLATED;item.external_attr=0o100644<<16;z.writestr(item,raw)
    with zipfile.ZipFile(output) as z:
        assert len(z.namelist())==len(set(z.namelist()))==len(entries)
        for name,raw in entries.items():assert z.read(NAME+'/'+name)==raw,name
        assert z.testzip() is None
    receipt={'state':'Final upload archive assembled and verified','created_at_utc':datetime.now(timezone.utc).isoformat(),'filename':output.name,'sha256':sha(output.read_bytes()),'bytes':output.stat().st_size,'members':len(entries),'source_commit':report['source_commit'],'hosted_CI':ci['latest_pass'],'report_sha256':exported['report']['sha256'],'report_pages':8,'all_eight_artifacts_accounted_for':True,'video_waiver_recorded':True,'approval_sha256':sha(args.approval.read_bytes()),'integrity':'ZIP round-trip, member hashes and CRC checks passed','master':'14 Done / 8 Remaining','uploaded_to_LMS':False}
    (HERE/'exports/PACKAGE.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
if __name__=='__main__':main()
