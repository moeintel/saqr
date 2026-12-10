"""Engineering checks with injected scorers; never independent/model evidence."""
from copy import deepcopy
from datetime import datetime, timezone
import json
from math import log2
from pathlib import Path
import socket
from time import monotonic

import pytest

from evaluations.nlp import diagnostic_pilot as pilot


class Encoder:
    def __init__(self, *args, **kwargs):
        pass

    def windows(self, text):
        return [{'text': text}]

    def embed(self, windows):
        return [[1.0] + [0.0] * 383 for _ in windows]


class Scorer:
    def __init__(self, *args, **kwargs):
        pass

    def score(self, pairs, *, deadline):
        assert len(pairs) <= 8
        return [0.0] * len(pairs)


def completed_mock_review():
    """Schema-only test data, explicitly not an actual AI audit."""
    review = pilot.review_template()
    review.update(reviewer_identity='injected engineering test; no actual review',
                  review_prompt='Engineering schema test only; no reviewer was queried.',
                  review_response='Constructed source-bound test declarations, not actual AI judgments.',
                  completed_before_neural_run=True,
                  review_completed_at=datetime.now(timezone.utc).isoformat())
    _, corpus, quotes, _ = pilot.inputs()
    texts = {d['id']: d['text'] for d in corpus['documents']}
    quote_texts = {c['id']: c['text'] for c in quotes}
    for row in review['relevance']:
        row.update(reference_supported=True, reason='Schema-only engineering fixture',
                   source_quote=texts[row['document_id']])
    for row in review['quotation']:
        row.update(reference_supported=True, prediction_supported=True,
                   reason='Schema-only engineering fixture', source_quote=quote_texts[row['case_id']])
    return review


def validate(review):
    protocol, corpus, quotes, identity = pilot.inputs()
    pilot.validate_review(review, protocol, corpus, quotes, identity)


def fake_process(monkeypatch, *, stuck=False):
    created = []

    class Process:
        exitcode = None
        alive = False
        terminated = False

        def __init__(self, *, target, args):
            self.target, self.args = target, args
            created.append(self)

        def start(self):
            if stuck:
                self.alive = True
            else:
                self.target(*self.args)
                self.exitcode = 0

        def join(self, seconds):
            pass

        def is_alive(self):
            return self.alive

        def terminate(self):
            self.alive = False
            self.terminated = True
            self.exitcode = -15

        def kill(self):
            self.terminate()

    class Context:
        pass

    Context.Process = Process
    monkeypatch.setattr(pilot.multiprocessing, 'get_context', lambda _: Context)
    monkeypatch.setattr(pilot, 'model_factories', lambda: (Encoder, Scorer))
    return created


def run_mock(tmp_path, monkeypatch, review=None):
    fake_process(monkeypatch)
    review = review or completed_mock_review()
    p = tmp_path / 'review.json'
    p.write_text(json.dumps(review))
    return pilot.run(p, tmp_path / 'result', tmp_path, tmp_path)


def test_ranking_metrics_cutoff_mrr_and_multiple_positives():
    m = pilot.ranking_metrics(['x', 'a', 'y', 'b'], ['a', 'b'])
    assert m['document_recall_at_3'] == .5
    assert m['mrr'] == .5
    assert m['binary_ndcg_at_3'] == pytest.approx((1 / log2(3)) / (1 + 1 / log2(3)))
    assert pilot.ranking_metrics([], ['a']) == dict.fromkeys(pilot.METRICS, 0.0)
    with pytest.raises(ValueError):
        pilot.ranking_metrics(['a', 'a'], ['a'])


@pytest.mark.parametrize('change', ['missing', 'duplicate', 'unknown', 'human', 'blind', 'reference', 'excerpt', 'date', 'trace'])
def test_incomplete_misleading_or_changed_audit_rejected(change):
    r = completed_mock_review()
    if change == 'missing':
        r['relevance'].pop()
    elif change == 'duplicate':
        r['quotation'].append(deepcopy(r['quotation'][0]))
    elif change == 'unknown':
        r['relevance'][0]['document_id'] = 'invented'
    elif change == 'human':
        r['independent_human_review'] = True
    elif change == 'blind':
        r['blinded'] = True
    elif change == 'reference':
        r['relevance'][0]['reference_relevant'] = not r['relevance'][0]['reference_relevant']
    elif change == 'excerpt':
        r['quotation'][0]['source_quote'] = 'invented source evidence'
    elif change == 'trace':
        r['review_prompt'] = ''
    else:
        r['review_completed_at'] = '2099-01-01T00:00:00+00:00'
    with pytest.raises(ValueError):
        validate(r)


def test_preparation_requires_no_model_and_leaves_every_decision_unfinished(monkeypatch):
    monkeypatch.setattr(pilot, 'model_factories', lambda: pytest.fail('No model may load for preparation'))
    r = pilot.review_template()
    assert len(r['relevance']) == 100 and len(r['quotation']) == 40
    assert r['completed_before_neural_run'] is False
    with pytest.raises(ValueError):
        validate(r)


def test_mock_complete_comparison_retains_all_cases_and_stable_ties(tmp_path, monkeypatch):
    r = run_mock(tmp_path, monkeypatch)
    assert r['status'] == 'completed'
    assert len(r['rankings']) == 40 and len(r['quotation_outputs']) == 10
    assert len(r['paired_query_differences']) == 30
    assert r['dispatch_counts'] == {'encoder_texts': 20, 'reranker_pairs': 200, 'rule_outputs': 10}
    assert all(x['ranked'] == sorted(x['ranked']) for x in r['rankings'] if x['method'] in pilot.METHODS[2:])
    assert r['quotation_summary']['direct']['tp'] == 12
    assert r['quotation_summary']['direct']['fp'] == 4
    assert r['quotation_summary']['evidence_constrained']['fn'] == 1
    assert r['held_out_evaluation'] is False and r['independent_validation'] is False
    assert (tmp_path / 'result/result.json').stat().st_mode & 0o777 == 0o600
    before = (tmp_path / 'result/result.json').read_bytes()
    with pytest.raises(FileExistsError):
        pilot.run(tmp_path / 'review.json', tmp_path / 'result', tmp_path, tmp_path)
    assert (tmp_path / 'result/result.json').read_bytes() == before


def test_missing_model_retains_baseline_and_withholds_complete_headlines(tmp_path, monkeypatch):
    fake_process(monkeypatch)
    def missing(*args, **kwargs):
        raise FileNotFoundError('Injected missing encoder')
    monkeypatch.setattr(pilot, 'model_factories', lambda: (missing, Scorer))
    p = tmp_path / 'review.json'; p.write_text(json.dumps(completed_mock_review()))
    r = pilot.run(p, tmp_path / 'result', tmp_path, tmp_path)
    assert r['status'] == 'incomplete' and r['retrieval_summary'] is None
    assert sum(x['status'] == 'completed' for x in r['rankings']) == 10
    assert sum(x['status'] == 'unstarted' for x in r['rankings']) == 30
    assert r['dispatch_counts']['encoder_texts'] == 0


def test_changed_prediction_is_not_silently_rejudged(tmp_path, monkeypatch):
    review = completed_mock_review()
    review['quotation'][0]['reviewed_prediction'] = 'invented'
    r = run_mock(tmp_path, monkeypatch, review)
    assert r['status'] == 'incomplete' and r['quotation_summary'] is None
    assert r['dispatch_counts']['encoder_texts'] == 0


def test_long_input_is_not_truncated_or_embedded(tmp_path, monkeypatch):
    fake_process(monkeypatch)
    class Long(Encoder):
        def windows(self, text):
            return [{'text': text}, {'text': 'tail'}]
    monkeypatch.setattr(pilot, 'model_factories', lambda: (Long, Scorer))
    p = tmp_path / 'review.json'; p.write_text(json.dumps(completed_mock_review()))
    r = pilot.run(p, tmp_path / 'result', tmp_path, tmp_path)
    assert r['status'] == 'incomplete'
    assert r['dispatch_counts']['encoder_texts'] == 0


def test_nonfinite_scores_fail_without_lexical_fallback(tmp_path, monkeypatch):
    fake_process(monkeypatch)
    class Invalid(Scorer):
        def score(self, pairs, *, deadline):
            return [float('nan')] * len(pairs)
    monkeypatch.setattr(pilot, 'model_factories', lambda: (Encoder, Invalid))
    p = tmp_path / 'review.json'; p.write_text(json.dumps(completed_mock_review()))
    r = pilot.run(p, tmp_path / 'result', tmp_path, tmp_path)
    assert r['status'] == 'incomplete' and r['retrieval_summary'] is None
    assert sum(x['status'] == 'completed' for x in r['rankings']) == 20


def test_network_attempt_is_blocked_before_any_socket_connect(tmp_path, monkeypatch):
    fake_process(monkeypatch)
    def forbidden(*args, **kwargs):
        socket.create_connection(('example.invalid', 443))
        pytest.fail('A socket connection must never be attempted')
    monkeypatch.setattr(pilot, 'model_factories', lambda: (forbidden, Scorer))
    p = tmp_path / 'review.json'; p.write_text(json.dumps(completed_mock_review()))
    r = pilot.run(p, tmp_path / 'result', tmp_path, tmp_path)
    assert r['status'] == 'incomplete' and r['network_attempts_blocked'] == 1


def test_timeout_terminates_child_and_retains_unstarted_rows(tmp_path, monkeypatch):
    processes = fake_process(monkeypatch, stuck=True)
    p = tmp_path / 'review.json'; p.write_text(json.dumps(completed_mock_review()))
    r = pilot.run(p, tmp_path / 'result', tmp_path, tmp_path, seconds=1)
    assert processes[0].terminated
    assert r['status'] == 'incomplete'
    assert len(r['rankings']) == 40 and all(x['status'] == 'unstarted' for x in r['rankings'])
    assert r['retrieval_summary'] is None


def test_private_path_rejects_source_git_symlinks_and_duplicate_json(tmp_path):
    with pytest.raises(ValueError):
        pilot.private_path(pilot.ROOT / 'result')
    checkout = tmp_path / 'checkout'; checkout.mkdir(); (checkout / '.git').write_text('gitdir: elsewhere')
    with pytest.raises(ValueError):
        pilot.private_path(checkout / 'output')
    link = tmp_path / 'alias'; link.symlink_to(tmp_path, target_is_directory=True)
    with pytest.raises(ValueError):
        pilot.private_path(link / 'output')
    p = tmp_path / 'duplicates.json'; p.write_text('{"a":1,"a":2}')
    with pytest.raises(ValueError):
        pilot.read_json(p)


def test_audit_source_identity_drift_blocks_before_process(tmp_path, monkeypatch):
    review = completed_mock_review(); review['identity']['driver_sha256'] = 'stale'
    monkeypatch.setattr(pilot.multiprocessing, 'get_context', lambda _: pytest.fail('No dispatch on stale review'))
    p = tmp_path / 'review.json'; p.write_text(json.dumps(review))
    with pytest.raises(ValueError):
        pilot.run(p, tmp_path / 'result', tmp_path, tmp_path)
    assert not (tmp_path / 'result').exists()


def test_changed_pinned_input_rejected_before_model_work(tmp_path, monkeypatch):
    protocol = json.loads((pilot.ROOT / pilot.PROTOCOL).read_text())
    p = tmp_path / pilot.PROTOCOL; p.parent.mkdir(parents=True); p.write_text(json.dumps(protocol))
    corpus_path = tmp_path / protocol['data']['retrieval']['path']
    corpus_path.parent.mkdir(parents=True, exist_ok=True); corpus_path.write_text('{}')
    monkeypatch.setattr(pilot, 'ROOT', tmp_path)
    with pytest.raises(ValueError, match='changed pinned source'):
        pilot.inputs()


def test_post_run_source_error_preserves_outputs_but_withholds_headline(tmp_path, monkeypatch):
    review = completed_mock_review()
    original = pilot.inputs; calls = []
    def changed_late():
        calls.append(True)
        if len(calls) == 4:
            raise ValueError('Injected source change after child completed')
        return original()
    monkeypatch.setattr(pilot, 'inputs', changed_late)
    r = run_mock(tmp_path, monkeypatch, review)
    assert r['status'] == 'incomplete' and r['retrieval_summary'] is None
    assert len(r['rankings']) == 40
    assert 'verification failed' in r['stop_reason']


def test_deadline_checked_after_fsync_before_success_publication(tmp_path, monkeypatch):
    original = pilot.write_new
    def delayed(path, value):
        original(path, value)
        if path.name == 'result.pending.json' and value['status'] == 'completed':
            monkeypatch.setattr(pilot, 'monotonic', lambda: 11)
    monkeypatch.setattr(pilot, 'write_new', delayed)
    report = {'status': 'completed', 'retrieval_summary': {'fake': 1},
              'paired_query_differences': [1], 'quotation_summary': {'fake': 1}}
    result = pilot.publish_report(tmp_path, report, deadline=10)
    assert result['status'] == 'incomplete' and result['retrieval_summary'] is None
    assert json.loads((tmp_path / 'result.json').read_text())['status'] == 'incomplete'
    assert not (tmp_path / 'result.pending.json').exists()


def test_dispatched_failed_work_is_incomplete_not_unstarted(tmp_path, monkeypatch):
    fake_process(monkeypatch)
    class Interrupted(Scorer):
        def score(self, pairs, *, deadline):
            raise TimeoutError('Injected interruption after dispatch')
    monkeypatch.setattr(pilot, 'model_factories', lambda: (Encoder, Interrupted))
    p = tmp_path / 'review.json'; p.write_text(json.dumps(completed_mock_review()))
    r = pilot.run(p, tmp_path / 'result', tmp_path, tmp_path)
    failed = [x for x in r['rankings'] if x['method'] == 'hybrid_tinybert']
    assert failed[0]['status'] == 'incomplete'
    assert all(x['status'] == 'unstarted' for x in failed[1:])
    assert r['dispatch_counts']['reranker_pairs'] == 8
    assert r['retrieval_summary'] is None
