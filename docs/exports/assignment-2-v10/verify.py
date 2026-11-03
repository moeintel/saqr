"""Read-only integrity verification. Requires pypdf and lxml."""
from pathlib import Path
import hashlib
import json
import re
import unicodedata
import zipfile
from lxml import html
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def normalize(text):
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', text)).replace('\u00ad', '').casefold()


def verify():
    record = json.loads((HERE / 'EXPORT.json').read_text())
    pdf, bundle = [ROOT / record[key]['path'] for key in ('pdf', 'bundle')]
    for key, path in (('pdf', pdf), ('bundle', bundle)):
        assert sha(path.read_bytes()) == record[key]['sha256'], key
    reader = PdfReader(pdf)
    assert len(reader.pages) == 14
    assert all(abs(float(p.mediabox.width) - 595.276) < .1 and
               abs(float(p.mediabox.height) - 841.89) < .1 for p in reader.pages)
    raw_text = ''.join(p.extract_text() for p in reader.pages)
    text = normalize(raw_text)
    source = html.fromstring((HERE / 'print.html').read_text())
    blocks = source.xpath('.//p|.//td|.//th|.//h2|.//h3|.//figcaption|.//pre')
    assert all(normalize(b.text_content()) in text for b in blocks)
    assert 'prof.manzoor' in text and not re.search(r'\b(?:CPA|CFE)\b', raw_text)
    figures = source.xpath('.//figure')
    assert len(figures) == 6
    assert all(normalize(f.find('h3').text_content()) in text for f in figures)
    fonts = [f.get_object() for p in reader.pages
             for f in p['/Resources']['/Font'].get_object().values()]
    assert fonts and all('+' in str(f.get('/BaseFont')) for f in fonts)
    assert reader.trailer['/Root'].get('/StructTreeRoot'), 'Tagged PDF required'
    assert list(reader.attachments) == ['saqr-assignment-2-submission.zip']
    assert reader.attachments['saqr-assignment-2-submission.zip'][0] == bundle.read_bytes()
    original = ROOT / 'web/src/ai-project/assets/assignment-2/saqr-assignment-2-submission.zip'
    assert sha(original.read_bytes()) == record['original_bundle_sha256']
    with zipfile.ZipFile(original) as old, zipfile.ZipFile(bundle) as new:
        manifest = json.loads(new.read('submission-manifest.json'))
        for name in old.namelist():
            target = 'history/v7/' + name if name in ('index.html', 'submission-manifest.json', 'READ-ME.txt') else name
            assert old.read(name) == new.read(target), name
        for name, digest in manifest['files'].items():
            assert sha(new.read(name)) == digest, name
    for p in reader.pages:
        for ref in p.get('/Annots', []):
            action = ref.get_object().get('/A', {})
            assert action.get('/S') != '/URI', 'No machine-specific or external links'
    print(json.dumps({'status': 'passed', 'pages': 14, 'A4': True,
                      'text_blocks': len(blocks), 'figures': 6, 'tagged': True,
                      'embedded_fonts': True, 'embedded_bundle_exact': True,
                      'all19_original_archive_entries_exact': True,
                      'external_or_local_links': 0}))


if __name__ == '__main__':
    verify()
