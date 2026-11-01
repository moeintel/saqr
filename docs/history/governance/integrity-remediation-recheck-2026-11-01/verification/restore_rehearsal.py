"""Offline disposable restore rehearsal; publishes only counts and hashes."""
from contextlib import closing
from pathlib import Path
import hashlib
import json
import sqlite3
import tempfile

from saqr.controls.access import AccessService
from saqr.controls.operations import RuntimeControl, acting_as, AdmissionDenied
from saqr.storage.database import Database
from saqr.storage.repository import CaseRepository
from saqr.workflows.case_flow import CaseFlow


def inventory(db):
    with closing(db.connect()) as con:
        result = {}
        for name, in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
            quoted = '"' + name.replace('"', '""') + '"'
            rows = sorted(json.dumps(tuple(row), sort_keys=True, default=str) for row in con.execute('SELECT * FROM '+quoted))
            result[name] = {'rows': len(rows), 'sha256': hashlib.sha256('\n'.join(rows).encode()).hexdigest()}
        return result


def backup(db, path):
    with closing(db.connect()) as source, closing(sqlite3.connect(path)) as target:
        source.backup(target)


with tempfile.TemporaryDirectory(prefix='saqr-integrity-restore-') as folder:
    folder = Path(folder)
    db = Database(folder/'source.db'); db.migrate()
    repo = CaseRepository(db)
    actor = AccessService(db).ensure_development_principal().id
    with acting_as(actor):
        case = CaseFlow(repo).create_development_scenario()
    # Retain an explicitly labelled historical fingerprint, without changing its verdict.
    db.execute("UPDATE decision_packages SET context_fingerprint='synthetic-earlier-controls'")
    db.execute("UPDATE suppliers SET qualification_fingerprint='synthetic-earlier-controls' WHERE case_id=?", (case,))
    db.execute("INSERT INTO budget_reservations(id,case_id,operation_key,kind,status,reserved_aed,charged_aed,created_at) VALUES ('old-uncertain',?,'old-uncertain','model','uncertain','1.2500','0','2026-11-01T00:00:00+00:00')",(case,))
    backup(db,folder/'older-diagnostic.db')
    # A later held reservation must survive: never replace source with the older backup.
    db.execute("INSERT INTO budget_reservations(id,case_id,operation_key,kind,status,reserved_aed,charged_aed,created_at) VALUES ('later-uncertain',?,'later-uncertain','model','uncertain','2.7500','0','2026-11-01T00:01:00+00:00')",(case,))
    control=RuntimeControl(db)
    control.set_draining(actor=actor,reason='Disposable integrity restore rehearsal',expected_version=control.control()['version'])
    assert control.snapshot()['in_flight']==0
    before=inventory(db)
    backup(db,folder/'restored.db')
    restored=Database(folder/'restored.db'); restored.migrate()
    assert inventory(restored)==before
    with closing(restored.connect()) as con:
        assert con.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        assert list(con.execute('PRAGMA foreign_key_check'))==[]
    reopened=CaseRepository(restored)
    view=reopened.get_case_view(case)
    assert view['latest_decision_package']['is_stale']
    assert all(s['qualification_is_stale'] for s in view['suppliers'])
    for action in ('qualify_case','compare_case'):
        with acting_as(actor):
            try: getattr(CaseFlow(reopened),action)(case)
            except AdmissionDenied: pass
            else: raise AssertionError('Restored drain failed to hold '+action)
    assert inventory(restored)==before
    assert inventory(db)==before
    holds=reopened.database.fetch_all('SELECT status,reserved_aed,charged_aed FROM budget_reservations ORDER BY id')
    assert {h['reserved_aed'] for h in holds}=={'1.2500','2.7500'}
    assert all(h['status']=='uncertain' and h['charged_aed']=='0' for h in holds)
    result={'status':'passed','fixture_only':True,'tables_verified':len(before),
            'rows_verified':sum(t['rows'] for t in before.values()),'integrity_check':'ok','foreign_key_violations':0,
            'schema_migration_added':False,'every_original_row_preserved':True,
            'old_and_later_uncertain_reservations_preserved':True,'held_aed_exact':'4.0000',
            'source_database_never_replaced':True,'historical_results_stale_after_restore':True,
            'drain_blocks_qualification_and_comparison':True,'external_calls':0,
            'owner_proof_scope':'Single synchronous disposable process; no service owner or in-flight worker. No target-host claim.',
            'rollback_scope':'Older source remains retained for diagnosis; it was not reopened for operational verdicts.',
            'table_inventory_sha256':hashlib.sha256(json.dumps(before,sort_keys=True).encode()).hexdigest()}
    Path(__file__).with_name('restore-result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
