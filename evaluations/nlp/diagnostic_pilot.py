"""Exposed synthetic diagnostic only. No provider, native store or promotion.

prepare-review writes an unfinished AI-audit template without loading models.
run requires its completed source-linked audit and an explicitly approved run.
"""
from __future__ import annotations

import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
from hashlib import sha256
import json
from math import isfinite, log2
import multiprocessing
import os
from pathlib import Path
import re
import sqlite3
from statistics import mean
from time import monotonic
from unittest.mock import patch

from evaluations.nlp import run as rules
from evaluations.nlp.condition_study import implementation as implementation_digest
from evaluations.research.index_benchmark import fusion

ROOT = Path(__file__).resolve().parents[2]
PROTOCOL = 'evaluations/nlp/diagnostic_pilot_protocol.json'
HISTORICAL = 'evaluations/nlp/results/development_results.json'
METHODS = ('bm25', 'hybrid', 'hybrid_tinybert', 'hybrid_minilm')
RULES = {'direct': rules.direct_extract,
         'evidence_constrained': rules.evidence_constrained_extract}
METRICS = ('document_recall_at_3', 'binary_ndcg_at_3', 'mrr')


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                             separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def read_json(path):
    def unique(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError('Duplicate JSON key: ' + key)
            out[key] = value
        return out
    raw = Path(path).read_bytes()
    if len(raw) > 2_000_000:
        raise ValueError('Diagnostic JSON exceeds its finite input bound')
    def reject_constant(value):
        raise ValueError('Nonfinite JSON: ' + value)
    return json.loads(raw, object_pairs_hook=unique, parse_constant=reject_constant)


def private_path(value):
    path = Path(value).expanduser().absolute()
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError('Private output/review must not use a symlink')
    if path.is_relative_to(ROOT) or any((p / '.git').exists() for p in (path, *path.parents)):
        raise ValueError('Use private paths outside every source checkout')
    return path


def new_directory(value):
    path = private_path(value)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.mkdir(mode=0o700, exist_ok=False)
    return path


def write_new(path, value):
    raw = (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode()
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'wb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def inputs():
    protocol = read_json(ROOT / PROTOCOL)
    if protocol['schema_version'] != 'saqr-ai-reviewed-diagnostic-pilot-v1':
        raise ValueError('Use the separately adopted diagnostic protocol')
    bound = [protocol['data']['retrieval'], protocol['data']['quotation'],
             *protocol['retrieval']['manifests'], protocol['relationship']['preserved_protocol']]
    for row in bound:
        path = (ROOT / row['path']).resolve(strict=True)
        if not path.is_relative_to(ROOT) or sha256(path.read_bytes()).hexdigest() != row['sha256']:
            raise ValueError('Missing or changed pinned source: ' + row['path'])
    corpus = read_json(ROOT / bound[0]['path'])
    quotes = read_json(ROOT / bound[1]['path'])['extraction']
    docs, queries = corpus['documents'], corpus['queries']
    ids = {d['id'] for d in docs}
    if (len(docs) != 10 or len(ids) != 10 or len(queries) != 10
            or len({q['id'] for q in queries}) != 10 or len(quotes) != 5
            or len({q['id'] for q in quotes}) != 5):
        raise ValueError('Use every exact record in the adopted task subsets')
    for q in queries:
        if (not q['relevant'] or len(set(q['relevant'])) != len(q['relevant'])
                or not set(q['relevant']) <= ids):
            raise ValueError('Unknown, empty or duplicate relevance reference')
    if any(set(q['expected']) != set(rules.FIELDS) for q in quotes):
        raise ValueError('Quotation fields differ from the adopted four-field task')
    identity = {'protocol_sha256': sha256((ROOT / PROTOCOL).read_bytes()).hexdigest(),
                'implementation_digest': implementation_digest(),
                'driver_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
                'historical_results_sha256': sha256((ROOT / HISTORICAL).read_bytes()).hexdigest()}
    return protocol, corpus, quotes, identity


def review_template():
    protocol, corpus, quotes, identity = inputs()
    historical = read_json(ROOT / HISTORICAL)['extraction']
    predictions = {arm: {c['id']: c['predicted'] for c in historical[arm]['cases']} for arm in RULES}
    return {'schema_version': 'saqr-diagnostic-ai-audit-v1', 'identity': identity,
            'reviewer_type': 'AI', 'reviewer_identity': None, 'reviewer_model_revision': None,
            'review_prompt': '', 'review_response': '',
            'independent_human_review': False, 'blinded': False,
            'completed_before_neural_run': False, 'review_completed_at': None,
            'disclosure': protocol['review']['disclosure'],
            'relevance': [{'query_id': q['id'], 'document_id': d['id'],
                           'reference_relevant': d['id'] in q['relevant'],
                           'reference_supported': None, 'reason': '', 'source_quote': ''}
                          for q in corpus['queries'] for d in corpus['documents']],
            'quotation': [{'case_id': c['id'], 'arm': arm, 'field': field,
                           'reference_value': c['expected'][field],
                           'reviewed_prediction': predictions[arm][c['id']][field],
                           'reference_supported': None, 'prediction_supported': None,
                           'reason': '', 'source_quote': ''}
                          for c in quotes for arm in RULES for field in rules.FIELDS]}


def validate_review(review, protocol, corpus, quotes, identity):
    if (review.get('schema_version') != 'saqr-diagnostic-ai-audit-v1'
            or review.get('identity') != identity or review.get('reviewer_type') != 'AI'
            or review.get('independent_human_review') is not False
            or review.get('blinded') is not False
            or review.get('completed_before_neural_run') is not True
            or not isinstance(review.get('reviewer_identity'), str) or not review['reviewer_identity'].strip()
            or review.get('disclosure') != protocol['review']['disclosure']
            or any(not isinstance(review.get(k), str) or not review[k].strip()
                   for k in ('review_prompt', 'review_response'))):
        raise ValueError('Incomplete, stale or misleading AI-review provenance')
    at = datetime.fromisoformat(review.get('review_completed_at') or '')
    if at.tzinfo is None or at > datetime.now(timezone.utc):
        raise ValueError('Record the actual timezone-aware pre-run review date')
    documents = {d['id']: d for d in corpus['documents']}
    queries = {q['id']: q for q in corpus['queries']}
    cases = {c['id']: c for c in quotes}
    for name, keys, expected in (
        ('relevance', ('query_id', 'document_id'), {(q, d) for q in queries for d in documents}),
        ('quotation', ('case_id', 'arm', 'field'), {(c, a, f) for c in cases for a in RULES for f in rules.FIELDS}),
    ):
        rows = review.get(name, [])
        actual = [tuple(r.get(k) for k in keys) for r in rows]
        if len(set(actual)) != len(actual) or set(actual) != expected:
            raise ValueError('Missing, duplicate or unknown ' + name + ' audit records')
        for r in rows:
            text = documents[r['document_id']]['text'] if name == 'relevance' else cases[r['case_id']]['text']
            if (type(r.get('reference_supported')) is not bool
                    or not isinstance(r.get('reason'), str) or not r['reason'].strip()
                    or not isinstance(r.get('source_quote'), str) or not r['source_quote'].strip()
                    or r['source_quote'] not in text):
                raise ValueError('Retain an explicit decision, reason and exact source quotation')
            if name == 'relevance':
                value = r['document_id'] in queries[r['query_id']]['relevant']
                if type(r.get('reference_relevant')) is not bool or r['reference_relevant'] != value:
                    raise ValueError('Original primary relevance reference changed')
            elif (r.get('reference_value') != cases[r['case_id']]['expected'][r['field']]
                  or type(r.get('prediction_supported')) is not bool or 'reviewed_prediction' not in r):
                raise ValueError('Quotation reference or AI support decision missing/changed')
    # These checks retain declarations. They do not certify review truth or independence.


def ranking_metrics(ranked, relevant):
    if len(set(ranked)) != len(ranked) or not relevant:
        raise ValueError('Rankings need unique IDs and a nonempty known reference')
    relevant = set(relevant)
    dcg = sum(1 / log2(i + 1) for i, d in enumerate(ranked[:3], 1) if d in relevant)
    ideal = sum(1 / log2(i + 1) for i in range(1, min(3, len(relevant)) + 1))
    first = next((i for i, d in enumerate(ranked, 1) if d in relevant), None)
    return {'document_recall_at_3': len(set(ranked[:3]) & relevant) / len(relevant),
            'binary_ndcg_at_3': dcg / ideal, 'mrr': 1 / first if first else 0.0}


def lexical_rankings(corpus):
    # Same token/query rule and FTS5 BM25 ordering as index_benchmark.py.
    with sqlite3.connect(':memory:') as db:
        db.execute('CREATE VIRTUAL TABLE passages USING fts5(id UNINDEXED,text)')
        db.executemany('INSERT INTO passages VALUES (?,?)', [(d['id'], d['text']) for d in corpus['documents']])
        result = {}
        for q in corpus['queries']:
            terms = list(dict.fromkeys(re.findall(r'[^\W_]{3,}', q['text'].casefold())))[:32]
            sql = ' OR '.join('"' + term + '"' for term in terms)
            result[q['id']] = [r[0] for r in db.execute(
                'SELECT id FROM passages WHERE passages MATCH ? ORDER BY bm25(passages),id LIMIT 20', (sql,)
            )] if terms else []
    return result


def model_factories():
    from saqr.model_service.embeddings import LocalEncoder
    from saqr.model_service.reranking import LocalReranker
    return LocalEncoder, LocalReranker


def work(corpus, quotes, review, protocol, deadline, emit, embedding_root, reranker_root,
         factories=None):
    from saqr.contracts.retrieval import EmbeddingManifest, RerankerManifest
    from saqr.model_service.embeddings import vector_bytes
    def check():
        if monotonic() >= deadline:
            raise TimeoutError('Original diagnostic deadline exhausted')
    def row(method, query, ranked):
        check()
        if not set(ranked) <= {d['id'] for d in corpus['documents']}:
            raise ValueError('Scorer returned an unknown document')
        emit({'type': 'ranking', 'method': method, 'query_id': query['id'],
              'status': 'completed', 'ranked': ranked, **ranking_metrics(ranked, query['relevant'])})
    audited = {(r['case_id'], r['arm'], r['field']): r for r in review['quotation']}
    for case in quotes:
        for arm, extract in RULES.items():
            check(); emit({'type': 'dispatch', 'kind': 'rule_outputs', 'count': 1, 'case_id': case['id'], 'arm': arm})
            predicted = extract(case['text'])
            fields = []
            for field in rules.FIELDS:
                a = audited[(case['id'], arm, field)]
                if predicted[field] != a['reviewed_prediction']:
                    raise ValueError('Rule prediction changed since its source-linked AI audit')
                fields.append({'field': field, 'reference': case['expected'][field],
                               'predicted': predicted[field], 'audit': a})
            check(); emit({'type': 'quotation', 'case_id': case['id'], 'arm': arm,
                           'status': 'completed', 'fields': fields})
    emit({'type': 'ranking_started', 'method': 'bm25', 'query_id': None})
    lexical = lexical_rankings(corpus)
    for q in corpus['queries']:
        row('bm25', q, lexical[q['id']])
    encoder_class, reranker_class = factories or model_factories()
    raw = [read_json(ROOT / m['path']) for m in protocol['retrieval']['manifests']]
    check(); encoder = encoder_class(EmbeddingManifest.model_validate(raw[0]['manifest']), root=embedding_root)
    documents, queries = corpus['documents'], corpus['queries']
    windows = []
    for item in [*documents, *queries]:
        check(); parts = encoder.windows(item['text'])
        if len(parts) != 1 or parts[0]['text'] != item['text']:
            raise ValueError('Pilot requires one complete untruncated window per text')
        windows.extend(parts)
    if len(windows) > 20:
        raise ValueError('Diagnostic encoder allowance exceeded')
    check(); emit({'type': 'dispatch', 'kind': 'encoder_texts', 'count': len(windows)})
    vectors = list(encoder.embed(windows)); check()
    if len(vectors) != len(windows):
        raise ValueError('Incomplete encoder output')
    for v in vectors:
        vector_bytes(v, 384)
    hybrids = {}
    for q, vector in zip(queries, vectors[len(documents):], strict=True):
        emit({'type': 'ranking_started', 'method': 'hybrid', 'query_id': q['id']})
        scores = [(sum(a * b for a, b in zip(v, vector, strict=True)), d['id'])
                  for d, v in zip(documents, vectors[:len(documents)], strict=True)]
        dense = [d for _, d in sorted(scores, key=lambda x: (-x[0], x[1]))]
        hybrids[q['id']] = fusion(lexical[q['id']], dense, k=60)
        row('hybrid', q, hybrids[q['id']])
    docs = {d['id']: d['text'] for d in documents}
    for method, cfg in zip(METHODS[2:], raw[1:], strict=True):
        check(); manifest = RerankerManifest.model_validate(cfg['reranking']['manifest'])
        scorer = reranker_class(manifest, root=reranker_root, deadline=deadline)
        for q in queries:
            ids = hybrids[q['id']]
            if set(ids) != set(docs) or len(ids) != 10:
                raise ValueError('Rerankers need the same complete ten-document candidate set')
            scores = []
            for start in range(0, len(ids), 8):
                check(); batch = ids[start:start + 8]
                emit({'type': 'dispatch', 'kind': 'reranker_pairs', 'count': len(batch), 'method': method, 'query_id': q['id']})
                values = list(scorer.score([(q['text'], docs[d]) for d in batch], deadline=deadline))
                check()
                if len(values) != len(batch) or any(not isfinite(float(v)) for v in values):
                    raise ValueError('Incomplete or nonfinite reranker output')
                scores.extend(values)
            ranked = [d for _, d in sorted(zip(scores, ids, strict=True), key=lambda x: (-x[0], x[1]))]
            row(method, q, ranked)


def worker(output, review, identity, deadline, embedding_root, reranker_root):
    event_path = Path(output) / 'events.jsonl'
    def emit(event):
        event['monotonic_time'] = monotonic()
        with event_path.open('a') as stream:
            stream.write(json.dumps(event, ensure_ascii=False, allow_nan=False) + '\n')
            stream.flush(); os.fsync(stream.fileno())
    def deny(*args, **kwargs):
        emit({'type': 'blocked_network_attempt'})
        raise PermissionError('Diagnostic networking is disabled')
    try:
        with ExitStack() as stack:
            for name in ('socket.socket.connect', 'socket.socket.connect_ex', 'socket.create_connection', 'socket.getaddrinfo', 'socket.socket.sendto'):
                stack.enter_context(patch(name, side_effect=deny))
            protocol, corpus, quotes, current = inputs()
            if current != identity:
                raise ValueError('Source changed before child dispatch')
            validate_review(review, protocol, corpus, quotes, identity)
            work(corpus, quotes, review, protocol, deadline, emit, embedding_root, reranker_root)
            if monotonic() >= deadline or inputs()[3] != identity:
                raise ValueError('Late output or changed source cannot complete the pilot')
            emit({'type': 'finished'})
    except Exception as exc:
        emit({'type': 'failure', 'error_type': type(exc).__name__, 'reason': str(exc)})


def result(events, corpus, quotes, review, identity, complete, reason):
    rows = {(e['query_id'], e['method']): e for e in events if e['type'] == 'ranking'}
    quotation = {(e['case_id'], e['arm']): e for e in events if e['type'] == 'quotation'}
    if (len(rows) != sum(e['type'] == 'ranking' for e in events)
            or len(quotation) != sum(e['type'] == 'quotation' for e in events)):
        raise ValueError('Duplicate retained result rows')
    def ranking_started(query, method):
        return any((e['type'] == 'ranking_started' and e.get('method') == method
                    and e.get('query_id') in (None, query))
                   or (e['type'] == 'dispatch' and e.get('kind') == 'reranker_pairs'
                       and e.get('method') == method and e.get('query_id') == query)
                   or (method == 'hybrid' and e['type'] == 'dispatch' and e.get('kind') == 'encoder_texts')
                   for e in events)
    rankings = [rows.get((q['id'], m), {'query_id': q['id'], 'method': m,
                 'status': 'incomplete' if ranking_started(q['id'], m) else 'unstarted', 'reason': reason})
                for q in corpus['queries'] for m in METHODS]
    outputs = [quotation.get((q['id'], a), {'case_id': q['id'], 'arm': a,
               'status': 'incomplete' if any(e['type'] == 'dispatch' and e.get('kind') == 'rule_outputs'
                   and e.get('case_id') == q['id'] and e.get('arm') == a for e in events) else 'unstarted',
               'reason': reason}) for q in quotes for a in RULES]
    complete = complete and len(rows) == 40 and len(quotation) == 10
    summary = paired = quotation_summary = None
    if complete:
        summary = {m: {k: mean(r[k] for r in rankings if r['method'] == m) for k in METRICS} for m in METHODS}
        paired = [{'query_id': q['id'], 'base': base, 'candidate': candidate,
                   **{k: rows[(q['id'], candidate)][k] - rows[(q['id'], base)][k] for k in METRICS}}
                  for q in corpus['queries'] for base, candidate in
                  [('bm25', 'hybrid'), ('hybrid', 'hybrid_tinybert'), ('hybrid', 'hybrid_minilm')]]
        quotation_summary = {}
        for arm in RULES:
            fields = [f for r in outputs if r['arm'] == arm for f in r['fields']]
            tp = sum(f['predicted'] is not None and f['predicted'] == f['reference'] for f in fields)
            fp = sum(f['predicted'] is not None and f['predicted'] != f['reference'] for f in fields)
            fn = sum(f['reference'] is not None and f['predicted'] != f['reference'] for f in fields)
            quotation_summary[arm] = {'field_accuracy': mean(f['predicted'] == f['reference'] for f in fields),
                'correct_nulls': sum(f['reference'] is None and f['predicted'] is None for f in fields),
                'null_reference_slots': sum(f['reference'] is None for f in fields), 'tp': tp, 'fp': fp, 'fn': fn,
                'precision': tp / (tp + fp) if tp + fp else None, 'recall': tp / (tp + fn) if tp + fn else None,
                'unsupported_values_in_null_slots': sum(f['reference'] is None and f['predicted'] is not None for f in fields),
                'ai_unsupported_non_null_values': sum(f['predicted'] is not None and not f['audit']['prediction_supported'] for f in fields)}
    usage = {k: sum(e['count'] for e in events if e['type'] == 'dispatch' and e['kind'] == k)
             for k in ('encoder_texts', 'reranker_pairs', 'rule_outputs')}
    return {'schema_version': 'saqr-diagnostic-pilot-result-v1', 'status': 'completed' if complete else 'incomplete',
            'stop_reason': reason, 'identity': identity, 'review_sha256': digest(review),
            'ai_review': review, 'rankings': rankings, 'quotation_outputs': outputs,
            'retrieval_summary': summary, 'paired_query_differences': paired, 'quotation_summary': quotation_summary,
            'dispatch_counts': usage, 'network_attempts_blocked': sum(e['type'] == 'blocked_network_attempt' for e in events),
            'events': events, 'external_model_api_calls': 0, 'model_downloads': 0,
            'local_compute_and_review_cost': None, 'latency_scope': 'Single diagnostic pass; not a p95 or target-host result.',
            'independent_validation': False, 'held_out_evaluation': False, 'formal_RES_02_closed': False,
            'promoted': False, 'disclosure': review['disclosure']}


def run(review_path, output, embedding_root, reranker_root, *, seconds=600):
    if type(seconds) is not int or not 1 <= seconds <= 600:
        raise ValueError('Use an original finite allowance of at most 600 seconds')
    started = monotonic(); deadline = started + seconds
    protocol, corpus, quotes, identity = inputs()
    review = read_json(private_path(review_path))
    validate_review(review, protocol, corpus, quotes, identity)
    output = new_directory(output)
    write_new(output / 'review.json', review)
    write_new(output / 'protocol.json', protocol)
    fd = os.open(output / 'events.jsonl', os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    os.close(fd)
    context = multiprocessing.get_context('spawn')
    process = context.Process(target=worker, args=(str(output), review, identity, deadline,
                              str(embedding_root), str(reranker_root)))
    reason = None
    try:
        if monotonic() >= deadline:
            raise TimeoutError('Preflight exhausted original allowance')
        process.start(); process.join(max(0, deadline - monotonic()))
        if process.is_alive():
            reason = 'Original wall-clock allowance exhausted; dispatched work may be uncertain'
    except BaseException as exc:
        reason = type(exc).__name__ + ': ' + str(exc)
    finally:
        if process.is_alive():
            process.terminate(); process.join(1)
            if process.is_alive():
                process.kill(); process.join(1)
    events = []
    try:
        for line in (output / 'events.jsonl').read_text().splitlines():
            events.append(json.loads(line))
    except (json.JSONDecodeError, UnicodeDecodeError):
        reason = 'Interrupted or malformed event journal retained; comparison incomplete'
    failures = [e for e in events if e['type'] == 'failure']
    reason = reason or (failures[0]['reason'] if failures else None)
    complete = (not reason and process.exitcode == 0 and monotonic() < deadline
                and any(e['type'] == 'finished' for e in events))
    try:
        if inputs()[3] != identity:
            raise ValueError('Source identity changed during execution')
    except (ValueError, OSError) as exc:
        complete = False; reason = 'Source verification failed after execution: ' + str(exc)
    if not complete and reason is None:
        reason = 'Child exit, missing completion or late publication'
    report = result(events, corpus, quotes, review, identity, complete, reason)
    report.update({'original_allowance_seconds': seconds, 'elapsed_seconds': monotonic() - started,
                   'child_exitcode': process.exitcode, 'review_custody_verified_by_code': False})
    return publish_report(output, report, deadline)



def publish_report(output, report, deadline):
    # Flush a private candidate first. Check time immediately before publication.
    pending = output / 'result.pending.json'
    write_new(pending, report)
    if report['status'] == 'completed' and monotonic() >= deadline:
        pending.unlink()
        report.update(status='incomplete', stop_reason='Late publication withheld',
                      retrieval_summary=None, paired_query_differences=None, quotation_summary=None)
        write_new(pending, report)
    os.link(pending, output / 'result.json')  # Atomic and refuses any existing result.
    pending.unlink()
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    prepare = commands.add_parser('prepare-review'); prepare.add_argument('--output-dir', required=True)
    execute = commands.add_parser('run')
    for name in ('review', 'output-dir', 'embedding-root', 'reranker-root'):
        execute.add_argument('--' + name, required=True)
    execute.add_argument('--seconds', type=int, default=600)
    args = parser.parse_args()
    if args.action == 'prepare-review':
        out = new_directory(args.output_dir); write_new(out / 'review.json', review_template())
        print(json.dumps({'review': str(out / 'review.json'), 'completed': False, 'model_calls': 0}))
    else:
        report = run(args.review, args.output_dir, args.embedding_root, args.reranker_root, seconds=args.seconds)
        print(json.dumps({'status': report['status'], 'stop_reason': report['stop_reason']}))
        if report['status'] != 'completed':
            raise SystemExit(1)


if __name__ == '__main__':
    main()
