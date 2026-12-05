"""Verify the separately dated current-source recheck without moving old evidence."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]


def check():
    audit = json.loads((ROOT / 'web/src/software-review/evidence/alignment-audit.json').read_text())
    content = json.loads((ROOT / 'docs/software-review/content.json').read_text())
    refs = audit['references']
    assert len(refs) == audit['reference_count'] == 216
    assert len({r['path'] for r in refs}) == audit['unique_reference_files'] == 70
    assert {r['row'] for r in refs} == set(range(1, 33))
    for ref in refs + audit['fact_checks'] + audit['supporting_sources'] + audit.get('current_repair_checks', []) + audit.get('offer_reply_checks', []) + audit.get('gap_repair_checks', []):
        path = ROOT / ref['path']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == ref['sha256'], ref['path'] + ': stale source hash'
        assert path.read_text().splitlines()[ref['line'] - 1] == ref['expected_line'], ref['path'] + ': moved or changed evidence'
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
    return {'references': 216, 'source_files': 70, 'locked_cells': 192,
            'protected_sources': len(audit['protected_sources']), 'fact_checks': len(audit['fact_checks']), 'current_repair_checks': len(audit.get('current_repair_checks', [])),
            'offer_reply_checks': len(audit.get('offer_reply_checks', [])), 'gap_repair_checks': len(audit.get('gap_repair_checks', [])), 'preserved_prior_status_files': len(audit.get('preserved_prior_status_files', []))}


if __name__ == '__main__':
    print(json.dumps(check(), sort_keys=True))
