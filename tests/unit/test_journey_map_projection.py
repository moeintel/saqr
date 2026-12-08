"""The professor projection must explain current code without replacing frozen authority."""
from hashlib import sha256
from pathlib import Path
import importlib.util
import json
import subprocess
import sys
import tarfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).parents[2]
JOURNEY = ROOT / 'docs/journey-map'


def builder():
    spec = importlib.util.spec_from_file_location('journey_builder', JOURNEY / 'build.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_current_projection_and_every_original_stale_source_have_reviewed_identities():
    output = builder().outputs()
    assert all((JOURNEY / name).read_text() == text for name, text in output.items())
    manifest = json.loads(output['SOURCE.json'])
    assert manifest['version'] == 2 and manifest['edition'] == 'source-update-r3'
    assert manifest['publication']['pages'] == 26
    assert manifest['original_frozen_proposal']['pages'] == 19
    review = json.loads((JOURNEY / 'SEMANTIC_REVIEW.json').read_text())
    assert len(review['stale_references_reviewed']) == 23
    for row in review['stale_references_reviewed']:
        text = (ROOT / row['path']).read_text()
        assert sha256(text.encode()).hexdigest() == row['successor_source_sha256']
        assert row['decision']
        for ref in row['reviewed_functions']:
            assert 'def ' + ref['function'] + '(' in text.splitlines()[ref['line']-1]
    page = output['index.html']
    assert 'previous 26-page v0.10 PDF' in page and 'independently frozen academic authority' in page
    assert manifest['current_reader']['mode']=='flow' and 'Previous approved' in manifest['publication_scope']
    assert 'Money screening remains Unknown with exclusion_applied=false' in page
    assert 'operating-AED policy' in page and 'unsupported precision' in page
    assert 'Current v0.11 sections' in page


def test_predecessor_archive_keeps_all_nine_original_files_and_source_manifest():
    custody = json.loads((ROOT / 'docs/history/journey-map/2026-11-03/EDITION.json').read_text())
    archive = ROOT / custody['archive']
    assert sha256(archive.read_bytes()).hexdigest() == custody['sha256']
    with tarfile.open(archive) as saved:
        assert len(saved.getmembers()) == len(custody['files']) == 9
        for path, expected in custody['files'].items():
            assert sha256(saved.extractfile(path).read()).hexdigest() == expected
        original = json.loads(saved.extractfile('docs/journey-map/SOURCE.json').read())
        assert original['version'] == 1 and original['proposal']['pages'] == 19
        review = json.loads((JOURNEY / 'SEMANTIC_REVIEW.json').read_text())
        changed = {p for p, old in original['files'].items() if sha256((ROOT / p).read_bytes()).hexdigest() != old}
        assert {r['path'] for r in review['stale_references_reviewed']} == changed
        for row in review['stale_references_reviewed']:
            assert row['predecessor_sha256'] == original['files'][row['path']]
        old_svg = ET.fromstring(saved.extractfile('docs/journey-map/map.svg').read())
        new_svg = ET.fromstring(builder().outputs()['map.svg'])
        # Financial-state labels change; diagram geometry/connectors/ownership do not.
        assert [(e.tag,e.attrib) for e in old_svg.iter()] == [(e.tag,e.attrib) for e in new_svg.iter()]
        assert saved.extractfile('docs/journey-map/VERIFICATION.json').read() == (JOURNEY / 'VERIFICATION.json').read_bytes()


def test_same_four_role_containers_nested_capabilities_and_buyer_boundary():
    tree = ET.fromstring(builder().outputs()['map.svg'])
    ns = {'s':'http://www.w3.org/2000/svg'}
    roles = tree.findall('.//s:g[@data-role-container]', ns)
    assert {x.get('data-role-container') for x in roles} == {'lead','supplier_intelligence','supplier_engagement','commercial_intelligence'}
    supplier = next(x for x in roles if x.get('data-role-container') == 'supplier_intelligence')
    assert {'research','qualification'} <= {x.get('data-select') for x in supplier.findall('.//s:g[@data-select]',ns)}
    assert tree.find('./s:g[@data-select="buyer"]',ns) is not None
    assert 'Quoted, negotiated, contracted and paid' in ''.join(tree.itertext())


def test_successor_check_rejects_unreviewed_source_change_and_role_drift(tmp_path):
    # Copy only the generator's pinned dependencies, not a runtime workspace.
    manifest = json.loads((JOURNEY / 'SOURCE.json').read_text())
    names = set(manifest['files']) | {'docs/journey-map/' + x for x in manifest['authoring']} | {'docs/journey-map/' + x for x in ('SOURCE.json','index.html','map.svg')}
    style = json.loads((ROOT / 'docs/design/architecture-style/STYLE_LOCK.json').read_text())
    names.update(x['path'] for x in style['approved_reference']['assets'].values())
    for name in names:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / name).read_bytes())
    command = [sys.executable, str(tmp_path / 'docs/journey-map/build.py'), '--check']
    assert subprocess.run(command, capture_output=True).returncode == 0
    changed = tmp_path / 'backend/src/saqr/agents/qualification.py'
    before = changed.read_bytes()
    changed.write_bytes(before + b'\n# unreviewed successor\n')
    result = subprocess.run(command, capture_output=True)
    assert result.returncode != 0 and b'Review stale:' in result.stderr
    changed.write_bytes(before)
    content = tmp_path / 'docs/journey-map/content.json'
    data = json.loads(content.read_text())
    data['nodes']['qualification']['owner'] = 'commercial_intelligence'
    content.write_text(json.dumps(data))
    assert subprocess.run(command, capture_output=True).returncode != 0
