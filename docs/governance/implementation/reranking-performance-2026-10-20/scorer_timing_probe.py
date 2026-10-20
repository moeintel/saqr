"""Offline prototype timing only; never loads case data or changes application config.

Pass an explicit local folder, reviewed configuration and report destination. This
independent ONNX probe can measure a proposed artifact without accepting that model
family in the application. It provisions nothing; all inference sockets are blocked.
"""
from pathlib import Path
from unittest.mock import patch
from importlib.metadata import version
import argparse
import hashlib
import json
import math
import platform
import time

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--config', type=Path, required=True)
parser.add_argument('--folder', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
manifest = json.loads(args.config.read_text())['reranking']['manifest']
folder = args.folder.resolve()
for name, expected in manifest['files'].items():
    path = (folder / name).resolve()
    assert path.is_relative_to(folder) and path.is_file(), name
    with path.open('rb') as stream:
        assert hashlib.file_digest(stream, 'sha256').hexdigest() == expected, name
for package, expected in manifest['runtime_versions'].items():
    assert version(package) == expected, package

with patch('socket.socket.connect', side_effect=AssertionError('Offline prototype cannot connect')):
    started = time.perf_counter()
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer
    tokenizer = Tokenizer.from_file(str(folder / 'tokenizer.json'))
    tokenizer.no_truncation()
    tokenizer.no_padding()
    batch_tokenizer = Tokenizer.from_file(str(folder / 'tokenizer.json'))
    batch_tokenizer.no_truncation()
    batch_tokenizer.enable_padding(pad_id=tokenizer.token_to_id('[PAD]'), pad_token='[PAD]')
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 2
    options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    session = ort.InferenceSession(str(folder / 'onnx/model.onnx'), sess_options=options, providers=['CPUExecutionProvider'])
    setup_ms = (time.perf_counter() - started) * 1000

    words = ['lighting', 'corporate', 'conference', 'photography', 'services', 'Dubai', 'delivery', 'equipment', 'meeting', 'editing', 'coverage', 'capture', 'planning', 'commercial', 'capacity', 'conditions']
    query = 'event photography and camera crew in Dubai'
    pairs = []
    for i in range(80):
        text = ' '.join(words[(n * 7 + i) % len(words)] for n in range(400))
        encoded = tokenizer.encode(text, add_special_tokens=False)
        passage = text[:encoded.offsets[319][1]]
        assert len(tokenizer.encode(passage, add_special_tokens=False).ids) == 320
        pairs.append((query, passage))

    def score(batch):
        checked = [tokenizer.encode(q, p, add_special_tokens=True).ids for q, p in batch]
        actual = batch_tokenizer.encode_batch(batch)
        assert all(len(ids) <= 512 for ids in checked)
        assert all([i for i, mask in zip(e.ids, e.attention_mask, strict=True) if mask] == ids for e, ids in zip(actual, checked, strict=True))
        inputs = {name: np.array([getattr(e, field) for e in actual], dtype=np.int64) for name, field in [('input_ids', 'ids'), ('attention_mask', 'attention_mask'), ('token_type_ids', 'type_ids')]}
        result = session.run(None, inputs)[0]
        assert result.shape == (len(batch), 1) and result.dtype == np.float32 and np.isfinite(result).all()

    samples = []
    for _ in range(20):
        started = time.perf_counter()
        for offset in range(0, 80, 8):
            score(pairs[offset:offset + 8])
        samples.append((time.perf_counter() - started) * 1000)

report = {'status': 'offline_prototype_only', 'model': manifest['model'], 'revision': manifest['revision'], 'files': manifest['files'], 'hardware': platform.platform(), 'threads': 2, 'pairs': 80, 'passage_content_tokens': 320, 'batch': 8, 'samples': 20, 'setup_ms_including_runtime_imports_excluding_hash_verification': setup_ms, 'samples_ms': samples, 'p95_ms': sorted(samples)[math.ceil(.95 * len(samples)) - 1], 'max_ms': max(samples), 'network_calls': 0, 'quality_proven': False, 'application_integration_or_promotion': False, 'runtime_database_written': False, 'limitations': 'Synthetic direct scorer only. Does not include native retrieval, durable usage, leases, model-service full preflight, target deployment or independent relevance.'}
args.output.parent.mkdir(parents=True, exist_ok=True)
args.output.write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps({k: v for k, v in report.items() if k not in {'samples_ms', 'files'}}))
