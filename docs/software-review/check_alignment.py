"""Verify the separately dated current-source recheck without moving old evidence."""
from pathlib import Path
import hashlib
import json
import subprocess
from functools import lru_cache

ROOT = Path(__file__).resolve().parents[2]


INDEX = ROOT / 'web/src/software-review/evidence/supplier-intelligence-alignment.json'
KEYS = ('references','fact_checks','supporting_sources','current_repair_checks','offer_reply_checks','gap_repair_checks')


@lru_cache(None)
def prior_bytes(blob):
    assert len(blob)==40 and all(c in '0123456789abcdef' for c in blob)
    return subprocess.check_output(['git', 'cat-file', 'blob', blob], cwd=ROOT)


def verified_references(audit):
    edition = json.loads(INDEX.read_text())
    original = ROOT / 'web/src/software-review/evidence/alignment-audit.json'
    assert hashlib.sha256(original.read_bytes()).hexdigest() == edition['original_sha256'] == '1550219a84b57ad9caaf45e3cf58f8ac26e9874292f2556c007cd42da6e4bfab'
    refs = [r for group in KEYS for r in audit[group]]
    assert len(refs) == len(edition['bindings']) == 380
    result = []
    for ref, binding in zip(refs, edition['bindings'], strict=True):
        path = ROOT / ref['path']
        assert binding['path'] == ref['path'] and binding['original_line'] == ref['line']
        current = path.read_bytes()
        before = prior_bytes(binding['blob']) if 'blob' in binding else current
        assert hashlib.sha256(before).hexdigest() == ref['sha256'], ref['path'] + ': dated source changed'
        assert before.decode().splitlines()[ref['line']-1] == ref['expected_line']
        assert hashlib.sha256(current).hexdigest() == binding['sha256'], ref['path'] + ': stale source hash'
        assert binding['line'] > 0 and current.decode().splitlines()[binding['line']-1] == binding['expected_line'], ref['path']
        if binding['expected_line'] != ref['expected_line']:
            assert binding['reason']
            if ref['path'] == 'docs/software-review/README.md' and ref['line'] == 9:
                assert binding['expected_line'].startswith(
                    'Open **Fall 2026 Project → Software Review**. Choose **Refactor Journey** above Overview '
                    'or **Handoff & demo** for installation and the checklist.')
            else:
                assert (path.name,ref['line']) in {
                    ('project-workspace.js',7),('project-workspace.js',74),('project-presentation.js',37)}
        merged = {**ref, **binding}
        if 'blob' in binding:
            merged.pop('verified_blob_commit', None)
        result.append(merged)
    assert {r['decision'] for r in edition['shortlist']} == {3,15,22,24}
    for entry in edition['shortlist']:
        path = ROOT / entry['path']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry['sha256'], entry['path']
        assert entry['line'] > 0 and path.read_text().splitlines()[entry['line']-1] == entry['expected_line']
    return result[:len(audit['references'])]


def check():
    audit = json.loads((ROOT / 'web/src/software-review/evidence/alignment-audit.json').read_text())
    content = json.loads((ROOT / 'docs/software-review/content.json').read_text())
    refs = audit['references']
    assert len(refs) == audit['reference_count'] == 216
    assert len({r['path'] for r in refs}) == audit['unique_reference_files'] == 70
    assert {r['row'] for r in refs} == set(range(1, 33))
    verified_references(audit)
    for ref in audit['protected_sources'] + audit.get('preserved_prior_status_files', []):
        assert hashlib.sha256((ROOT / ref['path']).read_bytes()).hexdigest() == ref['sha256'], ref['path'] + ': protected source changed'
    rows = content['payload']['data']['rows']
    cells = [r['source_record']['locked_exact_cells'] for r in rows]
    assert len(cells) == 32 and all(len(row) == 6 for row in cells)
    digest = hashlib.sha256(json.dumps(cells, ensure_ascii=False).encode()).hexdigest()
    assert digest == content['protected_locked_cells_sha256'] == audit['original_locked_cells_sha256']
    roles = json.loads((ROOT / 'backend/src/saqr/contracts/agent_roles.json').read_text())
    assert len(roles['roles']) == 4
    assert roles['roles']['supplier_intelligence'] == ['research', 'qualification']
    status = json.loads((ROOT / 'docs/reference/fall-2026-software-status-2026-12-03/status.json').read_text())
    for code in ('F47', 'F48', 'F50'):
        item = next(x for x in status['current_software'] if x['feature'].startswith(code))
        assert item['status'].startswith('Implemented')
    return {'dated_and_current': 380, 'references': 216, 'source_files': 70, 'locked_cells': 192,
            'protected_sources': len(audit['protected_sources']), 'fact_checks': len(audit['fact_checks']), 'current_repair_checks': len(audit.get('current_repair_checks', [])),
            'offer_reply_checks': len(audit.get('offer_reply_checks', [])), 'gap_repair_checks': len(audit.get('gap_repair_checks', [])), 'preserved_prior_status_files': len(audit.get('preserved_prior_status_files', []))}


if __name__ == '__main__':
    print(json.dumps(check(), sort_keys=True))
