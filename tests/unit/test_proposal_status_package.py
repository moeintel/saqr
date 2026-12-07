"""The paired delivery preserves the locked PDF and contains exact public files."""
from hashlib import sha256
from html.parser import HTMLParser
import importlib.util
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

ROOT = Path(__file__).parents[2]
spec = importlib.util.spec_from_file_location('proposal_status_builder', ROOT / 'docs/proposal-status/build.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)
PDF_SHA = '87da0e5f9c5ff0eb1ac920276ee98fdd2b420b25d04e6fdf958962722f457a7a'


def digest(raw):
    return sha256(raw).hexdigest()


def test_status_render_uses_the_edition_date_and_actual_change_count():
    status = json.loads((builder.STATUS / 'status.json').read_bytes())
    status['date_label'] = '7 JANUARY 2027'
    status['repairs'] = status['repairs'][:2]
    markup = builder.render(status).decode()
    assert 'SAQR / CURRENT PROPOSAL STATUS / 7 JANUARY 2027' in markup
    assert '<h2>2 source changes</h2>' in markup
    assert 'Six repaired source defects' not in markup


def test_previous_6dec_v1_publication_is_byte_exact():
    expected = {
        "docs/reference/fall-2026-software-status-2026-12-06/index.html": "90ce53b31075061b44b4d6a8513dffea600c72d822a5e614183cf43791369691",
        "docs/reference/fall-2026-software-status-2026-12-06/ADOPTION.json": "1fe8172318fc2f3dc1b1e8d208deb68b0d6417d6d8bc66c78c670b7f135a553e",
        "docs/reference/fall-2026-software-status-2026-12-06/status.txt": "2bd1f1665e272d8bd2b1d8a19fac37bb8a413dcc5f18a207e28066cfa01e51cd",
        "docs/reference/fall-2026-software-status-2026-12-06/status.json": "d0e6459bb766c1ddcbad20c83bb4d423af0ecb1ea84e6cb4135ca1681a5faf8c",
        "docs/exports/fall-2026-status-2026-12-06/EXPORT.json": "75e3fca7ec49679936eeb0c108627cdb0214d034c8e67d4344d72cb9f48ef15a",
        "docs/exports/fall-2026-status-2026-12-06/saqr-proposal-and-current-status.zip": "050b2f4aba7908e5f9161c333f1ae8d06cbb96421df9ead197b688eae901f57f"
    }
    for relative, expected_sha in expected.items():
        assert digest((ROOT / relative).read_bytes()) == expected_sha, relative


def test_paired_package_has_seven_exact_public_members_and_complete_hashes():
    outputs = builder.outputs()
    package = outputs[builder.EXPORT / builder.PACKAGE]
    record = json.loads(outputs[builder.EXPORT / 'EXPORT.json'])
    status = json.loads((builder.STATUS / 'status.json').read_bytes())
    original = status['original_proposal']
    pdf_name = Path(original['PDF_path']).name
    expected = {'START_HERE.html', pdf_name, 'status.json', 'status.txt', 'ADOPTION.json', 'README.txt', 'MANIFEST.json'}
    assert record['sha256'] == digest(package)
    assert record['bytes'] == len(package)
    assert record['PDF_generated'] is False
    assert record['original_PDF_sha256'] == PDF_SHA
    with zipfile.ZipFile(BytesIO(package)) as archive:
        assert len(archive.infolist()) == len(expected) == 7
        assert set(archive.namelist()) == expected
        assert archive.testzip() is None
        assert archive.read(pdf_name) == (ROOT / original['PDF_path']).read_bytes()
        assert digest(archive.read(pdf_name)) == original['PDF_sha256'] == PDF_SHA
        assert archive.read('status.json') == (builder.STATUS / 'status.json').read_bytes()
        assert archive.read('status.txt') == outputs[builder.STATUS / 'status.txt']
        assert archive.read('ADOPTION.json') == outputs[builder.STATUS / 'ADOPTION.json']
        manifest = json.loads(archive.read('MANIFEST.json'))
        assert manifest['original_PDF_unchanged'] is True
        assert manifest['edition'] == status['edition']
        assert set(manifest['files']) == expected - {'MANIFEST.json'}
        for name, identity in manifest['files'].items():
            raw = archive.read(name)
            assert identity == {'sha256': digest(raw), 'bytes': len(raw)}
        for info in archive.infolist():
            assert info.filename == Path(info.filename).name
            assert info.date_time == (*map(int, status['recorded_date'].split('-')), 0, 0, 0)
            assert info.external_attr >> 16 == 0o100644
            if info.filename != pdf_name:
                text = archive.read(info.filename).decode('utf-8')
                for private_marker in ('/Users/', '/private/var/', 'BEGIN PRIVATE KEY', 'BEGIN OPENSSH PRIVATE KEY'):
                    assert private_marker not in text
        assert 'No private runtime data' in archive.read('README.txt').decode()
        assert any(text in status['deployment_boundary'].lower() for text in ('exact image', 'exact-image'))
        assert any(text in status['deployment_boundary'].lower() for text in ('open', 'unqualified'))

        class Links(HTMLParser):
            def __init__(self): super().__init__(); self.hrefs = []
            def handle_starttag(self, tag, attrs):
                if tag == 'a': self.hrefs.extend(value for key, value in attrs if key == 'href')

        links = Links()
        links.feed(archive.read('START_HERE.html').decode())
        assert set(links.hrefs) == {
            pdf_name, 'status.json',
            'https://github.com/moeintel/saqr/blob/main/' + status['all_tab_reconciliation']['path'],
        }


def test_generator_is_deterministic_and_check_preserves_all_sources():
    first = builder.outputs()
    assert builder.outputs() == first
    status = json.loads((builder.STATUS / 'status.json').read_bytes())
    originals = [ROOT / status['original_proposal']['path'], ROOT / status['original_proposal']['PDF_path']]
    watched = set(first) | set(originals) | {builder.STATUS / 'status.json'}
    before = {path: digest(path.read_bytes()) for path in watched}
    result = subprocess.run([sys.executable, str(ROOT / 'docs/proposal-status/build.py'), '--check'],
                            cwd=ROOT, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
    assert f"exact original PDF, {len(status['repairs'])} source changes, {len(status['remaining_groups'])} remaining groups" in result.stdout
    assert {path: digest(path.read_bytes()) for path in watched} == before


@pytest.mark.parametrize('changed', ['path', 'PDF_path'])
def test_generator_rejects_changed_locked_source_in_disposable_copy(tmp_path, monkeypatch, changed):
    status_raw = (builder.STATUS / 'status.json').read_bytes()
    status = json.loads(status_raw)
    status_root = tmp_path / builder.STATUS.relative_to(ROOT)
    status_root.mkdir(parents=True)
    (status_root / 'status.json').write_bytes(status_raw)
    for key in ('path', 'PDF_path'):
        relative = status['original_proposal'][key]
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / relative).read_bytes() + (b'\nchanged fixture' if key == changed else b''))
    monkeypatch.setattr(builder, 'ROOT', tmp_path)
    monkeypatch.setattr(builder, 'STATUS', status_root)
    monkeypatch.setattr(builder, 'EXPORT', tmp_path / 'not-written')
    with pytest.raises(AssertionError): builder.outputs()
    assert not builder.EXPORT.exists()


def test_previous_6dec_v2_publication_is_byte_exact():
    expected = {'docs/reference/fall-2026-software-status-2026-12-06-v2/status.json': 'e2e83c720c8e6818cc638e75b64145a42817221082c85797579bcbc7080a6c82', 'docs/reference/fall-2026-software-status-2026-12-06-v2/status.txt': '2b1653f667406a329f9ca0c4905dbaf9886182c5701adbd9d83e4b0449e5a5cf', 'docs/reference/fall-2026-software-status-2026-12-06-v2/index.html': '0739f9b903516836943208804a06fd71e3b30e3b294da45818d9fd0bd5d5e852', 'docs/reference/fall-2026-software-status-2026-12-06-v2/ADOPTION.json': '15e1ce0572541175885d7c057ee0503625e1f0091f623aa7f67ebefee4601fc9', 'docs/exports/fall-2026-status-2026-12-06-v2/EXPORT.json': '590545ab798e80e778086afaf29cc16255361f8ce900e6bb39954d7c25491fa1', 'docs/exports/fall-2026-status-2026-12-06-v2/saqr-proposal-and-current-status.zip': 'a61643c8d14d7b3f3e6960fc4b213910a7a18512c53147f82ef08a4001b03bfd'}
    for relative, expected_sha in expected.items():
        assert digest((ROOT / relative).read_bytes()) == expected_sha, relative


def test_unadopted_draft_cannot_generate_an_approved_package(tmp_path, monkeypatch):
    status = json.loads((builder.STATUS / "status.json").read_bytes())
    status["publication_state"] = "DRAFT_PENDING_VERIFICATION"
    draft_root = tmp_path / "draft"
    draft_root.mkdir()
    (draft_root / "status.json").write_text(json.dumps(status))
    monkeypatch.setattr(builder, "STATUS", draft_root)
    monkeypatch.setattr(builder, "EXPORT", tmp_path / "not-written")
    with pytest.raises(AssertionError, match="Draft status cannot generate"):
        builder.outputs()
    assert not builder.EXPORT.exists()


def test_previous_6dec_v3_publication_is_byte_exact():
    expected = {'docs/reference/fall-2026-software-status-2026-12-06-v3/status.json': 'd6aab8f30afdc085b6623b9b40760a53a44a07249fbed8d2efd58922fbeda6d7', 'docs/reference/fall-2026-software-status-2026-12-06-v3/status.txt': 'c238bf485c5a6e4c4c73df11b766a9cfa4c5e1ce000b9df6ccc3a8be04bdd2cf', 'docs/reference/fall-2026-software-status-2026-12-06-v3/index.html': '1528a13e7b8196a4a55dfc0a9b442fcc042c6dd45297ac2887d976e9fc95f4da', 'docs/reference/fall-2026-software-status-2026-12-06-v3/ADOPTION.json': 'dcf21af443c568ae38c10bd86481322296939d7c11a628f6da2765148e3c44a3', 'docs/exports/fall-2026-status-2026-12-06-v3/EXPORT.json': '030d8a4c9dc1d548c82648c6d56320abb62b7d8369bb86ab6fef2610a2fe73ec', 'docs/exports/fall-2026-status-2026-12-06-v3/saqr-proposal-and-current-status.zip': '1504e98b280c2a0454c7c69d1f7210a26a8f7972f2ef5e32c75cd79c6611f088'}
    for path, expected_sha in expected.items():
        assert digest((ROOT / path).read_bytes()) == expected_sha, path


def test_previous_6dec_v5_publication_is_byte_exact():
    expected = {'docs/reference/fall-2026-software-status-2026-12-06-v5/status.json': 'd0363a95c34d08312a16920e10943d13e7faeb9f2429ee9824b147a76655fbe8', 'docs/reference/fall-2026-software-status-2026-12-06-v5/index.html': 'd496bc2529b474435a6eea8d8d4116a2adb3ff0278467b85ceb2c3686f12a05f', 'docs/reference/fall-2026-software-status-2026-12-06-v5/status.txt': 'fa82512ecb0d55cf7de89b47d2eeedf2fc2834a9db2d9669bd7078d0ed3ff4fe', 'docs/reference/fall-2026-software-status-2026-12-06-v5/ADOPTION.json': '629c958f6cdcf00a8ac514d5b994c370560ca5a129fb04c491dbe1699c4eea4f', 'docs/exports/fall-2026-status-2026-12-06-v5/EXPORT.json': '3a05e467295f85d230a1fee50dc2a68440704f8ce167a28df179815cbf6a1e72', 'docs/exports/fall-2026-status-2026-12-06-v5/saqr-proposal-and-current-status.zip': '7b962e973b37956d4ecf66efa9799dd96aff37f1206edbe0c422b1b42d6bdee6'}
    for path, expected_sha in expected.items():
        assert digest((ROOT / path).read_bytes()) == expected_sha, path


def test_previous_6dec_v6_publication_is_byte_exact():
    expected = {'docs/reference/fall-2026-software-status-2026-12-06-v6/status.json': '0d13e5166ae2887b8a99ee2a0ddd1b44c03fb696b86c0c96966ec1bdc57394f3', 'docs/reference/fall-2026-software-status-2026-12-06-v6/status.txt': 'b30d17ef4e3492a3ba6a6a9195937f8b0335e908ba893e6c6e5a431be56d085f', 'docs/reference/fall-2026-software-status-2026-12-06-v6/index.html': 'bb07f5227bcfff36e681640055cc0863da6aa615d80fa57e5f2fd97f4a049348', 'docs/reference/fall-2026-software-status-2026-12-06-v6/ADOPTION.json': '1798f89fb1ac0565b8286af86c483685401f10041587076a3ed90997b070ddf8', 'docs/exports/fall-2026-status-2026-12-06-v6/EXPORT.json': 'd46ba5e6b1296708a1fa856e8b456a631931b543f9a477f8753d5271950a1309', 'docs/exports/fall-2026-status-2026-12-06-v6/saqr-proposal-and-current-status.zip': '6d401c2b36751688dddd8adee1ca7186add3e9a0133e40f38e4c5cdfd39e3c7b'}
    for relative, expected_sha in expected.items():
        assert digest((ROOT / relative).read_bytes()) == expected_sha, relative
