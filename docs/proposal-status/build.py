"""Pair the preserved proposal PDF with its approved current-status companion.

No PDF is rendered or modified. The ZIP is deterministic and contains public
source documents only, never runtime cases, credentials or study answers.
"""
from pathlib import Path
from html import escape
import argparse
import hashlib
import io
import json
import zipfile

ROOT = Path(__file__).resolve().parents[2]
STATUS = ROOT / 'docs/reference/fall-2026-software-status-2026-12-06-v3'
EXPORT = ROOT / 'docs/exports/fall-2026-status-2026-12-06-v3'
PACKAGE = 'saqr-proposal-and-current-status.zip'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


def render(data, *, bundle=False):
    h = escape
    pdf = Path(data['original_proposal']['PDF_path']).name
    pdf_href = pdf if bundle else '/api/documentation/' + data['original_proposal']['PDF_path']
    actions = ('' if bundle else '<a href="/api/documentation/' + EXPORT.relative_to(ROOT).as_posix() + '/' + PACKAGE + '" download>Download proposal + current status</a> · ')
    actions += '<a href="' + pdf_href + '">Preserved v0.10 / Architecture r1 PDF</a> · <a href="status.json">Structured status</a>'
    reconciliation_href=('https://github.com/moeintel/saqr/blob/main/docs/history/reviews/2026-12-06-priority2-fall2026-reconciliation/all-tab-reconciliation.json' if bundle else '/api/documentation/docs/history/reviews/2026-12-06-priority2-fall2026-reconciliation/all-tab-reconciliation.json')
    actions += ' · <a href="' + reconciliation_href + '">All-tab reconciliation · 12 findings</a>'
    repaired = ''.join('<tr><td><strong>' + h(r['id']) + '</strong><br>' + h(r['title']) + '</td><td>' + h(r['behavior']) + '</td><td>' + h(r['remaining']) + '</td></tr>' for r in data['repairs'])
    missing = ''.join('<section><h3>' + h(r['title']) + '</h3><p>' + h(r['missing']) + '</p><p><strong>Business impact.</strong> ' + h(r['impact']) + '</p><p><strong>Next action.</strong> ' + h(r['next_action']) + '</p></section>' for r in data['remaining_groups'])
    quality = '<h2>Known development limitations</h2><ul>' + ''.join('<li>' + h(x) + '</li>' for x in data.get('known_development_limits', [])) + '</ul>'
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="data:,"><title>Saqr · Current proposal status</title><style>'
        ':root{--cream:#f3f0e8;--ivory:#fbf9f4;--navy:#173b57;--burgundy:#742d3e;--ink:#2b2d2f;--muted:#6d6b67;--rule:#d6d8d5}*{box-sizing:border-box}body{margin:0;background:var(--cream);color:var(--ink);font:14px/1.55 system-ui,sans-serif}main{max-width:1040px;margin:auto;padding:24px}h1,h2,h3{color:var(--navy);line-height:1.25}h1{font-size:28px;margin:7px 0}h2{font-size:21px;margin-top:24px}h3{font-size:16px}a{color:var(--burgundy);text-underline-offset:3px}p{margin:8px 0}.meta{font:11px ui-monospace,monospace;color:var(--muted)}.notice{background:var(--ivory);border:1px solid var(--rule);border-left:3px solid var(--burgundy);padding:12px 15px;margin:16px 0}.scroll{overflow-x:auto}table{width:100%;border-collapse:collapse;background:var(--ivory);font-size:12px}td,th{text-align:left;vertical-align:top;padding:10px;border:1px solid var(--rule)}th{color:var(--navy)}section{border-top:1px solid var(--rule);padding:10px 0}code{font-size:11px;overflow-wrap:anywhere}li{margin:5px 0}</style></head><body><main>'
        '<p class="meta">SAQR / CURRENT PROPOSAL STATUS / ' + h(data['date_label']) + '</p><h1>Read this status with the preserved proposal</h1><p>' + actions + '</p><div class="notice"><strong>Architecture preserved. Full project not complete.</strong><p>' + h(data['relationship']) + '</p><p>' + h(data['verification']) + '</p></div>'
        '<h2>Current software and operating limits</h2><ul>' + ''.join('<li>' + h(x) + '</li>' for x in data['current_software']) + '</ul><h2>' + str(len(data['repairs'])) + ' source changes</h2><p>These are source changes within the existing architecture. Target-image and independent quality acceptance remain separate.</p><div class="scroll"><table><thead><tr><th>Change</th><th>Source behavior</th><th>Still separate</th></tr></thead><tbody>' + repaired + '</tbody></table></div>'
        + quality + '<h2>Exactly what is still missing</h2>' + missing + '<h2>Evidence and delivery boundaries</h2><p>' + h(data['quality_boundary']) + '</p><p>' + h(data['receiving_machine']) + '</p><p>' + h(data['deployment_boundary']) + '</p><p>' + h(data['PDF_and_submission']) + '</p><h2>Locked architecture</h2><ul>' + ''.join('<li>' + h(x) + '</li>' for x in data['unchanged_architecture']) + '</ul><p class="meta">Original PDF SHA-256: <code>' + data['original_proposal']['PDF_sha256'] + '</code></p></main></body></html>\n').encode()


def outputs():
    raw = (STATUS / 'status.json').read_bytes()
    data = json.loads(raw)
    assert data.get('publication_state', 'APPROVED') == 'APPROVED', 'Draft status cannot generate an approved adoption or reading package'
    original = data['original_proposal']
    assert sha((ROOT / original['path']).read_bytes()) == original['sha256']
    pdf = (ROOT / original['PDF_path']).read_bytes()
    assert sha(pdf) == original['PDF_sha256'] == '87da0e5f9c5ff0eb1ac920276ee98fdd2b420b25d04e6fdf958962722f457a7a'
    assert len({item['id'] for item in data['repairs']}) == len(data['repairs'])
    assert len({item['id'] for item in data['remaining_groups']}) == len(data['remaining_groups'])
    adoption = {'status':'APPROVED IMPLEMENTATION-STATUS COMPANION', 'recorded_date':data['recorded_date'],
        'authorization':data['approval_scope'], 'exact_user_timestamp':'not exposed; not invented',
        'scope':data['receipt_scope'],
        'source_sha256':sha(raw), 'predecessor':data['predecessor_adoption'],
        'original_proposal_sha256':original['sha256'], 'PDF_generated':False, 'faculty_acceptance':'unconfirmed'}
    text = 'SAQR — CURRENT PROPOSAL STATUS · ' + data['date_label'] + '\n\n' + data['relationship'] + '\n\nVERIFICATION STATUS\n' + data['verification'] + '\n\nCURRENT SOFTWARE\n' + '\n'.join('- ' + x for x in data['current_software'])
    text += '\n\nSOURCE REPAIRS\n' + '\n'.join(r['id'] + ': ' + r['behavior'] for r in data['repairs'])
    text += '\n\nEXACT REMAINING WORK\n' + '\n\n'.join(r['title'] + '\n' + r['missing'] + '\nNext: ' + r['next_action'] for r in data['remaining_groups'])
    text += '\n\nKNOWN DEVELOPMENT LIMITATIONS\n' + '\n'.join('- '+x for x in data.get('known_development_limits', []))
    text += '\n\n' + data['quality_boundary'] + '\n' + data['receiving_machine'] + '\n' + data['deployment_boundary'] + '\n' + data['PDF_and_submission'] + '\n'
    members = {'START_HERE.html':render(data, bundle=True), Path(original['PDF_path']).name:pdf,
        'status.json':raw, 'status.txt':text.encode(), 'ADOPTION.json':encoded(adoption),
        'README.txt':b'Read START_HERE.html first. The approved original PDF retains historical status statements. status.json/status.txt describe current source and remaining work. No PDF was generated or modified. No private runtime data, credentials, labels or model weights are included.\n'}
    members['MANIFEST.json'] = encoded({'edition':data['edition'], 'original_PDF_unchanged':True,
        'files':{name:{'sha256':sha(blob),'bytes':len(blob)} for name,blob in sorted(members.items())}})
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for name,blob in sorted(members.items()):
            info=zipfile.ZipInfo(name, (*map(int,data['recorded_date'].split('-')),0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o100644 << 16;archive.writestr(info,blob)
    package = stream.getvalue()
    return {STATUS/'index.html':render(data), STATUS/'status.txt':text.encode(), STATUS/'ADOPTION.json':encoded(adoption),
        EXPORT/PACKAGE:package, EXPORT/'EXPORT.json':encoded({'edition':data['edition'], 'package':PACKAGE,
            'sha256':sha(package), 'bytes':len(package), 'original_PDF_sha256':sha(pdf), 'PDF_generated':False,
            'scope':'Preserved approved PDF plus current status companion. Exact original publication identities remain separate.'})}


if __name__ == '__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check', action='store_true');args=parser.parse_args()
    for path,blob in outputs().items():
        if args.check: assert path.read_bytes()==blob, str(path)+' differs from its source'
        else: path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(blob)
    status = json.loads((STATUS / 'status.json').read_text())
    print('Proposal/status package '+('checked' if args.check else 'built')+
          f": exact original PDF, {len(status['repairs'])} source changes, {len(status['remaining_groups'])} remaining groups.")
