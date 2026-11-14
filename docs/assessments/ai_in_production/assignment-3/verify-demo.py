"""Repeat the pinned photography test and save sanitized, observed stage results."""
import argparse
import json
import os
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest


class Capture:
    def __init__(self, snapshots):
        self.stages = []
        self.finished = False
        self.snapshots = snapshots

    def snapshot(self, stage):
        if self.snapshots is None:
            return
        folder = self.snapshots / stage
        folder.mkdir(parents=True)
        with sqlite3.connect(self.repo.database.path) as original, sqlite3.connect(folder / 'saqr.db') as copy:
            original.backup(copy)
        shutil.copytree(Path(self.repo.database.path).parent / 'documents', folder / 'documents')
        (folder / 'case-id.txt').write_text(self.case_id, encoding='utf-8')

    def pytest_runtest_setup(self, item):
        import test_commercial_source_journeys as journey

        original = journey.analyse

        def capture(*args, **kwargs):
            repo, case_id, base, response = original(*args, **kwargs)
            if not self.stages and not hasattr(self, 'repo'):
                self.repo, self.case_id = repo, case_id
                client = args[0]
                post = client.post

                def observe(url, *arguments, **options):
                    result = post(url, *arguments, **options)
                    if url == base + '/compare':
                        data = result.json()
                        assert result.status_code == 200
                        offer = data['comparison'][0]
                        self.stages.append({
                            'offer_revision': len(self.stages) + 1,
                            'status': data['status'],
                            'coverage': next(g['status'] for g in offer['gates'] if g['key'] == 'coverage_hours'),
                            'total_aed': offer.get('total'),
                            'comparable_offers': data['completion']['comparable_offer_count'],
                        })
                        self.snapshot(str(len(self.stages)))
                    return result

                client.post = observe
            return repo, case_id, base, response

        journey.analyse = capture

    def pytest_runtest_logreport(self, report):
        if report.when == 'call':
            self.finished = report.passed
            if report.passed:
                self.snapshot('4')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--snapshots', type=Path)
    args = parser.parse_args()
    source, output = args.source.resolve(), args.output.resolve()
    os.chdir(source / 'backend')
    for key in list(os.environ):
        if key.startswith('SAQR_'):
            del os.environ[key]
    sys.path.insert(0, str(source / 'backend/src'))
    capture = Capture(args.snapshots.resolve() if args.snapshots else None)
    test = '../tests/integration/test_commercial_source_journeys.py::test_master_photography_revisions_restart_and_current_requirements'
    code = pytest.main(['-q', '-p', 'no:cacheprovider', test], plugins=[capture])
    if code or not capture.finished:
        raise SystemExit(code or 1)
    assert [s['status'] for s in capture.stages] == ['incomplete', 'incomplete', 'decision_ready']
    result = {
        'fixture': 'Authored Abu Dhabi photography quotes and buyer review',
        'test': test.removeprefix('../'),
        'revisions': capture.stages,
        'assertions_passed': [
            'Reopened storage preserved decision-ready state.',
            'Revising the requirement to six hours made the stored package stale.',
            'Fresh comparison after the change returned incomplete.',
            'Outbox remained empty.',
        ],
        'model': 'Deterministic replay of authored extraction responses',
        'provider_calls': 0,
        'supplier_messages_sent': 0,
    }
    checkout = subprocess.run(['git', '-C', str(source), 'rev-parse', 'HEAD'],
                              capture_output=True, text=True, check=False)
    result['git_commit'] = checkout.stdout.strip() if checkout.returncode == 0 else None
    with output.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, indent=2)
        stream.write('\n')


if __name__ == '__main__':
    main()
