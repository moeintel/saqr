"""Four declared offline arms using the existing native evaluator. No activation."""
import argparse
from copy import deepcopy
from hashlib import file_digest
import math
from pathlib import Path
from unittest.mock import patch

from benchmark import load, save, private_path
from benchmark_metrics import comparisons, paired
from reranking import evaluate, implementation_digest, validate
from saqr.contracts.retrieval import RerankerManifest, EmbeddingManifest
from saqr.storage.vector_index import digest

MODELS = {'tinybert': 'Xenova/ms-marco-TinyBERT-L-2-v2',
          'minilm': 'Xenova/ms-marco-MiniLM-L-6-v2'}
ARMS = {'bm25': 'B_bm25_common', 'hybrid': 'D_hybrid_common',
        'hybrid_tinybert': 'E_hybrid_reranked', 'hybrid_minilm': 'M_hybrid_reranked'}
CALIBRATION_KEYS = ('snapshot_hash', 'label_snapshot_hash', 'manifest_digest', 'primary_base', 'scoring_protocol')


def decision_digest(calibration):
    return digest({key:calibration.get(key) for key in ('schema_version','identity','preferred_candidate','scorers')})


def manifest(raw):
    return raw.get('manifest', raw.get('reranking', {}).get('manifest', raw))


def scorer_manifests(tinybert, minilm):
    result = {name: RerankerManifest.model_validate(manifest(raw))
              for name, raw in (('tinybert', tinybert), ('minilm', minilm))}
    for name, model in result.items():
        if model.model != MODELS[name] or model.repository != MODELS[name] or model.fixture:
            raise ValueError('Use the declared pinned ' + name + ' scorer, not swapped models or fixture artifacts')
        filename = 'reranking-tinybert.example.json' if name == 'tinybert' else 'reranking.example.json'
        reviewed = RerankerManifest.model_validate(manifest(load(Path(__file__).parents[2] / 'config' / filename)))
        if model.digest != reviewed.digest:
            raise ValueError('Use the exact checked-in reviewed ' + name + ' manifest')
    tiny, mini = result.values()
    if (tiny.files['tokenizer.json'], tiny.runtime_versions, tiny.model_tokens) != (mini.files['tokenizer.json'], mini.runtime_versions, mini.model_tokens):
        raise ValueError('Four-way comparison requires identical reviewed tokenizer, packages and input limits')
    return result


def snapshot_hash(path):
    path = Path(path).expanduser().resolve(strict=True)
    wal = Path(str(path) + '-wal')
    if wal.exists() and wal.stat().st_size:
        raise ValueError('Use a checkpointed frozen snapshot, never an active WAL database')
    with path.open('rb') as handle:
        return file_digest(handle, 'sha256').hexdigest()


def identity(snapshot, labels, models, embedding, floor, case_id, actor):
    if type(floor) not in (int, float) or not math.isfinite(floor) or not -1 <= floor <= 1:
        raise ValueError('Use one finite development-reviewed similarity floor')
    if labels.get('primary_base') != 'hybrid':
        raise ValueError('The four-way protocol fixes unchanged hybrid as the reranking base')
    return {'snapshot_hash': snapshot_hash(snapshot), 'label_snapshot_hash': validate(labels),
            'case_id': case_id, 'actor': actor, 'implementation_digest': implementation_digest(),
            'scorers': {name: model.digest for name, model in models.items()},
            'embedding_manifest': digest(EmbeddingManifest.model_validate(manifest(embedding)).model_dump()),
            'floor': floor, 'arms': ARMS, 'primary_base': 'hybrid'}


def report_rows(reports, labels):
    """A model change must not also change candidates, passages or base delivery."""
    tiny, mini = reports['tinybert'], reports['minilm']
    for field in ('snapshot_hash', 'label_snapshot_hash', 'primary_base', 'split', 'native_classes_preserved', 'candidate_inputs'):
        if tiny[field] != mini[field]:
            raise ValueError('Unmatched native comparison inputs: ' + field)
    for method in ('A_current_bm25', 'B_bm25_common', 'D_hybrid_common', 'W_window_lexical'):
        a = {r['query_id']: r for r in tiny['rows'] if r['method'] == method}
        b = {r['query_id']: r for r in mini['rows'] if r['method'] == method}
        if a != b: raise ValueError('Matched base delivery changed between scorers: ' + method)
    rows = [deepcopy(r) for r in tiny['rows'] if r['method'] in ARMS.values() or r['method'] == 'W_window_lexical']
    for row in mini['rows']:
        if row['method'] == 'E_hybrid_reranked':
            item = deepcopy(row); item['method'] = 'M_hybrid_reranked'; rows.append(item)
    expected = {q['id'] for q in labels['queries'] if q['split'] == labels['split']}
    keys = {(r['query_id'], r['method']) for r in rows}
    if len(keys) != len(rows) or any(r['query_id'] not in expected for r in rows):
        raise ValueError('Duplicate or unexpected four-way query rows')
    return rows


def run(snapshot, labels, tinybert, minilm, embedding, *, case_id, actor, floor,
        calibration=None, evaluator=None, preferred_candidate=None):
    models = scorer_manifests(tinybert, minilm)
    frozen = identity(snapshot, labels, models, embedding, floor, case_id, actor)
    if not any(q['split'] == labels['split'] for q in labels['queries']):
        raise ValueError('The selected split has no requests')
    if preferred_candidate not in (None, 'none', 'tinybert', 'minilm'):
        raise ValueError('Declare none, tinybert or minilm using development evidence')
    if labels['split'] == 'test':
        if not calibration or calibration.get('schema_version') != 'four-way-calibration-v2' or calibration.get('identity') != frozen:
            raise ValueError('Freeze both scorer protocols on development data before held-out evaluation')
        if calibration.get('decision_digest') != decision_digest(calibration):
            raise ValueError('Freeze both scorer protocols and the candidate decision again; calibration changed')
        if preferred_candidate is not None or set(calibration.get('scorers', {})) != set(MODELS):
            raise ValueError('Use both frozen scorers and the development candidate decision unchanged')
        preferred_candidate = calibration.get('preferred_candidate')
        if preferred_candidate not in ('none', 'tinybert', 'minilm'):
            raise ValueError('Freeze the development candidate decision before test access')
    elif calibration is not None:
        raise ValueError('Calibration is used only for held-out evaluation')
    evaluator = evaluator or evaluate
    reports = {}
    # No reuse of scorer processes for latency claims. These runs measure quality only.
    with patch('socket.socket.connect', side_effect=AssertionError('Offline comparison cannot connect')):
        for name, model in models.items():
            if identity(snapshot, labels, models, embedding, floor, case_id, actor) != frozen:
                raise ValueError('Frozen comparison inputs changed before scorer execution')
            report = evaluator(snapshot, labels, model.model_dump(), case_id=case_id, actor=actor,
                embedding_manifest=manifest(embedding), floor=floor,
                calibration=calibration['scorers'][name] if calibration else None)
            if (report['snapshot_hash'], report['label_snapshot_hash'], report['manifest_digest']) != (
                    frozen['snapshot_hash'], frozen['label_snapshot_hash'], model.digest):
                raise ValueError('Scorer report does not match the frozen input identity')
            if report['runtime_database_modified'] or not report['original_snapshot_unchanged'] or report['network_calls'] or report['language_model_calls'] or report['promoted']:
                raise ValueError('Offline native evaluation boundary violated')
            reports[name] = report
        if identity(snapshot, labels, models, embedding, floor, case_id, actor) != frozen:
            raise ValueError('Frozen comparison inputs changed before publication')
    rows = report_rows(reports, labels)
    receipts = [dict(r, scorer=name, method=('C_bm25_reranked' if r['base']=='bm25' else
                ('E_hybrid_reranked' if name=='tinybert' else 'M_hybrid_reranked')))
                for name, report in reports.items() for r in report['receipts']]
    unavailable = {name: r['unavailable'] for name, r in reports.items() if r['unavailable']}
    assessment = comparisons(labels, rows, receipts, unavailable, specs=[
        ('hybrid_vs_bm25', 'B_bm25_common', 'D_hybrid_common', 'supplier_recall_at_8', .05),
        ('hybrid_vs_window_lexical', 'W_window_lexical', 'D_hybrid_common', 'supplier_recall_at_8', .05),
        ('tinybert_vs_hybrid', 'D_hybrid_common', 'E_hybrid_reranked', 'ndcg_at_8', .03),
        ('minilm_vs_hybrid', 'D_hybrid_common', 'M_hybrid_reranked', 'ndcg_at_8', .03)])
    expected = [q for q in labels['queries'] if q['split'] == labels['split']]
    head_to_head = {metric: paired(rows, 'E_hybrid_reranked', 'M_hybrid_reranked', metric, expected)
                    for metric in ('ndcg_at_8', 'supplier_recall_at_8', 'supplier_precision_at_8')}
    gaps = sorted(set(g for r in reports.values() for g in r['assessment']['gaps']))
    if any(r['preparation_fallbacks'] for r in reports.values()): gaps.append('Matched passage preparation fallback remains')
    expected_keys = {(q['id'], method) for q in expected for method in ARMS.values()}
    complete = expected_keys <= {(r['query_id'], r['method']) for r in rows}
    degraded = unavailable or any(r['preparation_fallbacks'] for r in reports.values()) or any(r['receipt']['actual_stage'] == 'fallback' for r in receipts)
    return {'schema_version': 'supplier-four-way-benchmark-v1', 'status': 'completed' if complete and not degraded else 'partial',
            'execution_only_not_quality_pass': True, 'identity': frozen, 'split': labels['split'],
            'preferred_candidate': preferred_candidate, 'arms': ARMS, 'rows': rows,
            'comparisons': assessment, 'minilm_minus_tinybert': head_to_head,
            'scorer_reports': reports, 'gaps': gaps, 'promoted': False,
            'runtime_controls': {'bm25_default': True, 'reranking': 'off', 'live_operations': 'disabled'},
            'limitations': ['Quality-run wall time is not isolated per-arm latency; run benchmark_timing.py separately.',
                'Head-to-head results are reported for both models; freeze the preferred candidate on development data.',
                'Independent label custody, target-host performance, complete costs and release approval remain separate gates.']}


def freeze(report, candidate):
    if report['split'] != 'dev' or candidate not in ('none', 'tinybert', 'minilm'):
        raise ValueError('Freeze an explicit development-only candidate decision')
    result = {'schema_version': 'four-way-calibration-v2', 'identity': report['identity'],
            'preferred_candidate': candidate,
            'scorers': {name: {k: source[k] for k in CALIBRATION_KEYS}
                        for name, source in report['scorer_reports'].items()},
            'custody_notice': 'Hashes bind inputs; a human custodian must independently verify that test answers stayed sealed.',
            'promoted': False}
    result['decision_digest']=decision_digest(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('snapshot', 'labels', 'tinybert-manifest', 'minilm-manifest', 'embedding-manifest', 'case-id', 'actor', 'output'):
        parser.add_argument('--' + key, required=True)
    parser.add_argument('--floor', type=float, required=True)
    parser.add_argument('--calibration'); parser.add_argument('--calibrate', action='store_true')
    parser.add_argument('--preferred-candidate', choices=('none', 'tinybert', 'minilm'))
    args = parser.parse_args()
    target = private_path(args.output)
    if target.exists(): parser.error('Use a new private output; never overwrite an earlier report')
    labels = load(args.labels)
    if args.calibrate and (labels.get('split') != 'dev' or args.preferred_candidate is None):
        parser.error('--calibrate requires development data and an explicit --preferred-candidate')
    if args.calibration and (args.calibrate or args.preferred_candidate is not None):
        parser.error('Held-out runs use the frozen calibration decision')
    output = run(args.snapshot, labels, load(args.tinybert_manifest), load(args.minilm_manifest),
        load(args.embedding_manifest), case_id=args.case_id, actor=args.actor, floor=args.floor,
        calibration=load(args.calibration) if args.calibration else None, preferred_candidate=args.preferred_candidate)
    save(target, freeze(output, args.preferred_candidate) if args.calibrate else output)
    print(__import__('json').dumps({'output': str(Path(args.output).resolve()), 'split': labels['split'], 'promoted': False}))


if __name__ == '__main__': main()
