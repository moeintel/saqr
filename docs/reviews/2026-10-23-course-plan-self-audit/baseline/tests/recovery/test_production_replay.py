"""Exercise the real evaluator against the current runtime contracts."""
import json
import os
from pathlib import Path
import subprocess
import sys


def test_production_replay_completes_and_preserves_published_results(tmp_path):
    root = Path(__file__).parents[2]
    published = root / 'evaluations/system/results/local_replay_results.json'
    original = published.read_bytes()
    output = tmp_path / 'fresh-replay.json'
    result = subprocess.run(
        [sys.executable, str(root / 'evaluations/system/run.py'), '--output', str(output)],
        cwd=root, env={**os.environ, 'PYTHONPATH': str(root / 'backend/src')},
        capture_output=True, text=True, timeout=60,
    )
    assert result.returncode == 0, result.stderr
    data = json.loads(output.read_text())
    assert data['data_label'] == 'development_fixture'
    assert data['declared_load']['cases'] == 25
    assert data['reliability'] == {
        'duplicate_events_ignored': 25, 'restart_case_count': 25,
        'backup_restored_case_count': 25, 'rollback_preserved_cases': True,
        'uncertain_sends_remaining': 0,
    }
    assert data['queue']['initial_depth'] == 25
    assert data['queue']['depth_after_each_batch'][-1] == 0
    assert data['cost']['model_calls'] == 0
    assert published.read_bytes() == original
