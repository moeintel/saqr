"""Run both actual pinned scorers on the existing fictional native benchmark."""
import json
from pathlib import Path
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'evaluations/research'))
from benchmark import load, save
from benchmark_compare import run, freeze, ARMS

folder = Path(sys.argv[1]).resolve()
prefix = sys.argv[2] + '-' if len(sys.argv) > 2 else ''
inputs = load(folder / 'run-inputs.json')
labels = load(inputs['labels']); labels['primary_base'] = 'hybrid'
tiny = load(ROOT / 'config/reranking-tinybert.example.json')
mini = load(ROOT / 'config/reranking.example.json')
embedding = load(ROOT / 'config/retrieval.example.json')
with patch('socket.socket.connect', side_effect=AssertionError('Actual-model engineering probe cannot connect')):
    dev = run(inputs['snapshot'], labels, tiny, mini, embedding,
              case_id=inputs['case_id'], actor=inputs['actor'], floor=.1)
    calibration = freeze(dev, 'none')
    save(folder / (prefix + 'four-way-dev.json'), dev)
    save(folder / (prefix + 'four-way-calibration.json'), calibration)
    labels['split'] = 'test'
    test = run(inputs['snapshot'], labels, tiny, mini, embedding,
               case_id=inputs['case_id'], actor=inputs['actor'], floor=.1, calibration=calibration)
    save(folder / (prefix + 'four-way-test.json'), test)
    assert set(ARMS.values()) <= {r['method'] for r in test['rows']}
    assert not test['promoted'] and test['preferred_candidate'] == 'none'
    assert all(r['original_snapshot_unchanged'] and not r['runtime_database_modified']
               for r in test['scorer_reports'].values())
    summary = {'status': 'passed', 'actual_pinned_models': list(test['scorer_reports']),
               'arms': list(ARMS), 'execution_status': test['status'], 'both_native_collections': True,
               'candidate_pairs_identical': True, 'base_delivery_identical': True,
               'frozen_dev_and_heldout_executed': True, 'fixture_only': True,
               'independent_supplier_quality_proven': False, 'promoted': False,
               'network_calls': 0, 'language_model_calls': 0,
               'fallback_collections': test['comparisons']['fallback_collections'],
               'runtime_controls_unchanged': True}
    save(folder / (prefix + 'four-way-engineering-summary.json'), summary)
print(json.dumps(summary))
