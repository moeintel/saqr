"""Export the approved fixed 14-page layout. Requires WeasyPrint 66.0.

Run only with explicit approval to regenerate this edition. Original exports
and the original evidence archive are inputs and are never rewritten.
"""
from pathlib import Path
import hashlib
import json
import zipfile
from weasyprint import HTML, Attachment

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ASSETS = ROOT / 'web/src/ai-project/assets/assignment-2'
PDF = ASSETS / 'saqr-aip-assignment-2-2026-11-03.pdf'
BUNDLE = ASSETS / 'saqr-assignment-2-submission-v10.zip'
ORIGINAL = ASSETS / 'saqr-assignment-2-submission.zip'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def export():
    original = ORIGINAL.read_bytes()
    with zipfile.ZipFile(ORIGINAL) as archive:
        files = {name: archive.read(name) for name in archive.namelist()}
    for name in ('index.html', 'submission-manifest.json', 'READ-ME.txt'):
        files['history/v7/' + name] = files.pop(name)
    current = (ASSETS / 'index.html').read_text()
    current = current.replace('href="saqr-assignment-2-submission-v10.zip" download="saqr-assignment-2-submission.zip"',
                              'href="#validation"')
    files['index.html'] = current.encode()
    for name in ('compact.css', 'paginate.js', 'fonts/Inter-Regular.ttf',
                 'fonts/Cinzel-Variable.ttf'):
        files[name] = (ASSETS / name).read_bytes()
    files['approved-print.html'] = (HERE / 'print.html').read_bytes()
    files['READ-ME.txt'] = (
        'Saqr AIP Assignment #2 · approved 14-page v10 edition · 3 November 2026\n'
        'Serve this folder locally to open index.html (module pagination).\n'
        'approved-print.html preserves the approved physical-page allocation.\n'
        'Original v7 evidence, source records, six SVGs and annex remain exact;\n'
        'original index, manifest and README are under history/v7.\n'
        'This export adds no experiment, independent result or faculty approval.\n'
        'The PDF embeds this archive under the promised original attachment name.\n'
    ).encode()
    manifest = {
        'edition': 'Approved14-page v10 export',
        'original_bundle_sha256': sha(original),
        'evidence_status': 'Original measurements only; no new experiment',
        'files': {name: sha(data) for name, data in sorted(files.items())},
    }
    files['submission-manifest.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    with zipfile.ZipFile(BUNDLE, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(files.items()):
            entry = zipfile.ZipInfo(name, date_time=(2026, 11, 3, 12, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o644 << 16
            archive.writestr(entry, data)
    document = HTML(filename=str(HERE / 'print.html'), base_url=str(ASSETS) + '/').render()
    assert len(document.pages) == 14, 'Do not accept a changed page allocation'
    document.write_pdf(PDF, pdf_tags=True, attachments=[Attachment(
        filename=str(BUNDLE), name='saqr-assignment-2-submission.zip',
        description='Original technical evidence with approved v10 editable sources')])
    assert ORIGINAL.read_bytes() == original
    record = {
        'date': '2026-11-03', 'pages': 14, 'engine': 'WeasyPrint66.0',
        'approval': 'docs/history/governance/assignment-pdf-controls-2026-11-03/APPROVAL.json',
        'pdf': {'path': str(PDF.relative_to(ROOT)), 'sha256': sha(PDF.read_bytes())},
        'bundle': {'path': str(BUNDLE.relative_to(ROOT)), 'sha256': sha(BUNDLE.read_bytes())},
        'source': {name: sha((HERE / name).read_bytes()) for name in ('print.html', 'export.py')},
        'original_bundle_sha256': sha(original),
        'status': 'Exported approved design; submission and faculty acceptance unconfirmed',
    }
    (HERE / 'EXPORT.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({'pages': 14, 'pdf_bytes': PDF.stat().st_size,
                      'bundle_bytes': BUNDLE.stat().st_size}))


if __name__ == '__main__':
    export()
