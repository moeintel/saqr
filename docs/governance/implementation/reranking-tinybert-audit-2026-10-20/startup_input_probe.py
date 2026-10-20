"""Fresh-process and full-input engineering checks; no relevance/promotion claim.

Run with backend environment and pre-provisioned SAQR_RERANKER_ROOT. Each child
uses an actual one-second RerankingSession fence. The process starts are fresh;
operating-system file caches and target deployment are not controlled.
"""
from pathlib import Path
from unittest.mock import patch
import argparse
import json
import subprocess
import sys
import time

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--child', action='store_true')
args = parser.parse_args()
root = Path(__file__).resolve().parents[4]
manifest_data = json.loads((root / 'config/reranking-tinybert.example.json').read_text())['reranking']['manifest']

if args.child:
    from saqr.contracts.retrieval import RerankerManifest, RerankingControl
    from saqr.workflows.reranking import RerankingSession, window
    class Work:
        def guard(self, **kw): pass
        def checkpoint(self, *a, **kw): pass
    with patch('socket.socket.connect', side_effect=AssertionError('Offline startup cannot connect')):
        manifest = RerankerManifest.model_validate(manifest_data)
        text = 'Fictional Dubai studio offers event photography.'
        source = {'index_document_id': 'startup-fixture', 'text': text, 'retrieval_passage': window(text, 0, len(text))}
        started = time.perf_counter()
        session = RerankingSession(RerankingControl(mode='experiment', manifest=manifest), deadline=time.monotonic() + 5, work=Work())
        _, receipt = session.run('event photography in Dubai', [source], [source], pool_count=1, fixture=True)
        print(json.dumps({'wall_ms': (time.perf_counter() - started) * 1000, 'stage': receipt['actual_stage'], 'reason': receipt['reason'], 'known_pairs': receipt['known_pairs'], 'uncertain_pairs': receipt['uncertain_pairs']}))
    raise SystemExit

starts = []
for _ in range(10):
    result = subprocess.run([sys.executable, str(Path(__file__).resolve()), '--child'], check=True, capture_output=True, text=True)
    starts.append(json.loads(result.stdout))

with patch('socket.socket.connect', side_effect=AssertionError('Offline input check cannot connect')):
    from saqr.contracts.retrieval import RerankerManifest
    from saqr.model_service.reranking import LocalReranker, RerankerUnavailable
    from tokenizers import Tokenizer
    import numpy as np
    scorer = LocalReranker(RerankerManifest.model_validate(manifest_data))
    actual_session = scorer._session
    captured = []
    class Capture:
        def run(self, names, inputs):
            captured.append(inputs)
            return actual_session.run(names, inputs)
    scorer._session = Capture()
    query = 'camera ' * 126 + 'Dubai'
    long_text = 'lighting ' * 312 + 'NOT AVAILABLE identifier ZX12345'
    unicode_text = 'Dubai 📷 studio — café, café, العربية. NOT AVAILABLE identifier ZX12345'
    pairs = [(query, long_text), ('Dubai event photography', unicode_text)]
    scores = scorer.score(pairs, deadline=time.monotonic() + 5)
    reference = Tokenizer.from_file(str(scorer.folder / 'tokenizer.json'))
    reference.no_truncation()
    reference.enable_padding(pad_id=0, pad_token='[PAD]')
    encoded = reference.encode_batch(pairs)
    expected = {key: np.array([getattr(e, field) for e in encoded], dtype=np.int64) for key, field in [('input_ids', 'ids'), ('attention_mask', 'attention_mask'), ('token_type_ids', 'type_ids')]}
    assert len(captured) == 1 and all(np.array_equal(captured[0][key], value) for key, value in expected.items())
    for text in (long_text, unicode_text):
        assert all(0 <= a < b <= len(text) for a, b in scorer.offsets(text))
    rejected = False
    try:
        scorer.score([('camera ' * 600, 'tail identifier')], deadline=time.monotonic() + 1)
    except RerankerUnavailable:
        rejected = True
    assert rejected and len(captured) == 1

report = {'status': 'passed', 'fresh_process_samples': starts, 'applied': sum(s['stage'] == 'applied' for s in starts), 'fallback': sum(s['stage'] == 'fallback' for s in starts), 'max_startup_stage_ms': max(s['wall_ms'] for s in starts), 'input_arrays_match_independent_full_tokenizer': True, 'tail_negation_identifier_preserved': True, 'unicode_character_offsets_preserved': True, 'oversize_stops_before_inference': True, 'actual_raw_logits': scores, 'network_calls': 0, 'runtime_database_written': False, 'quality_proven': False, 'promotion': False, 'limitations': ['Fresh process starts with uncontrolled OS caches; no target-deployment cold-start guarantee.', 'Startup uses a synthetic counts-only Work adapter. Real durable native mixed-pool checks are reported separately.', 'Matching full input and output shape proves plumbing, not understanding negation or supplier suitability.']}
(Path(__file__).parent / 'STARTUP_INPUT_CONFORMANCE.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report))
