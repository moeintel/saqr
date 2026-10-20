"""Evaluation-only diagnostics. Existing document-cutoff scores stay unchanged."""
from statistics import mean

from hybrid_search import clustered_interval
from saqr.storage.vector_index import source_id

POOLS = ('internal_directory', 'public_index')


def delivery_diagnostics(hits, tool, context, grades, mapping, eligible):
    def suppliers(items):
        return list(dict.fromkeys(mapping[source_id(s)]['supplier_id'] for s in items))
    ranked = suppliers(hits)
    known = set(grades) & eligible
    positive = {s for s in known if grades[s] > 0}
    return {
        'documents_returned': len(hits), 'distinct_suppliers_returned': len(ranked),
        'duplicate_supplier_slots': len(hits) - len(ranked),
        'eligible_suppliers': len(eligible), 'judged_eligible_suppliers': len(known),
        'unjudged_eligible_suppliers': sorted(eligible - known),
        'collection_judgments_complete': known == eligible,
        'positive_suppliers_in_collection': len(positive),
        'tool_distinct_suppliers': suppliers(tool), 'context_distinct_suppliers': suppliers(context),
        'useful_suppliers_lost_at_tool_delivery': sorted((set(ranked) & positive) - set(suppliers(tool))),
        'useful_suppliers_lost_at_context_delivery': sorted((set(suppliers(tool)) & positive) - set(suppliers(context))),
        'recall_scope': 'judged eligible suppliers in this frozen collection; not market-wide recall',
    }


def paired(rows, left, right, metric, expected=None):
    lookup = {(r['query_id'], r['method']): r for r in rows}
    if len(lookup) != len(rows): raise ValueError('Duplicate comparison query/method rows')
    queries = {q['id']: q['family_id'] for q in expected} if expected is not None else {r['query_id']: r['family_id'] for r in rows}
    pools = {}; macro = {}; omitted = []
    for pool in POOLS:
        groups = {}
        for query, family in queries.items():
            a, b = lookup.get((query, left)), lookup.get((query, right))
            x = a['pools'][pool][metric] if a else None
            y = b['pools'][pool][metric] if b else None
            if x is None or y is None:
                omitted.append({'query_id': query, 'pool': pool}); continue
            groups.setdefault(family, []).append(y - x)
        pools[pool] = {
            'family_macro_delta': mean(mean(v) for v in groups.values()) if groups else None,
            'paired_family_interval_95': clustered_interval(groups), 'families': len(groups),
        }
    for query, family in queries.items():
        a, b = lookup.get((query, left)), lookup.get((query, right))
        if not a or not b: continue
        values = [(a['pools'][p][metric], b['pools'][p][metric]) for p in POOLS]
        # An absent/unjudged collection cannot disappear into a passing macro average.
        if all(x is not None and y is not None for x, y in values):
            macro.setdefault(family, []).append(mean(y - x for x, y in values))
    return {'base': left, 'candidate': right, 'metric': metric, 'per_pool': pools,
            'equal_pool_family_macro_delta': mean(mean(v) for v in macro.values()) if macro else None,
            'paired_family_interval_95': clustered_interval(macro), 'families': len(macro),
            'unavailable_query_pools': omitted}


def comparisons(labels, rows, receipts, unavailable, *, specs=None):
    specs = specs if specs is not None else [
        ('hybrid_vs_bm25', 'B_bm25_common', 'D_hybrid_common', 'supplier_recall_at_8', .05),
        ('hybrid_vs_window_lexical', 'W_window_lexical', 'D_hybrid_common', 'supplier_recall_at_8', .05),
        ('reranker_vs_hybrid', 'D_hybrid_common', 'E_hybrid_reranked', 'ndcg_at_8', .03),
        ('bm25_reranking_control', 'B_bm25_common', 'C_bm25_reranked', 'ndcg_at_8', .03),
    ]
    out = {}
    expected = [q for q in labels['queries'] if q['split'] == labels['split']]
    for name, left, right, metric, minimum in specs:
        result = paired(rows, left, right, metric, expected); gaps = []
        delta, interval = result['equal_pool_family_macro_delta'], result['paired_family_interval_95']
        if delta is None or delta < minimum or not interval or interval[0] <= 0:
            gaps.append('Ranking/retrieval gain and confidence target not established')
        if labels['split'] != 'test' or result['families'] < 30:
            gaps.append('Need 30 independent held-out families with both collections judged')
        if result['unavailable_query_pools']: gaps.append('Missing/zero-positive/unjudged comparison inputs')
        for pool, values in result['per_pool'].items():
            if values['family_macro_delta'] is None or values['family_macro_delta'] < 0:
                gaps.append(pool + ' has no supported non-regression result')
        for extra in ('supplier_recall_at_8', 'supplier_precision_at_8', 'ndcg_at_8'):
            detail = paired(rows, left, right, extra, expected)
            result.setdefault('secondary_metrics', {})[extra] = detail
            for pool, values in detail['per_pool'].items():
                bound = values['paired_family_interval_95']; loss = .01 if 'rerank' in right else (.02 if extra == 'supplier_precision_at_8' else 0)
                if not bound or bound[0] < -loss: gaps.append(pool + ' ' + extra + ' non-inferiority uncertain or failed')
        lookup = {(r['query_id'], r['method']): r for r in rows}
        for q in (q for q in labels['queries'] if q['split'] == labels['split']):
            a, b = lookup.get((q['id'], left)), lookup.get((q['id'], right))
            if not a or not b:
                gaps.append('Comparison unavailable for ' + q['id']); continue
            for item in (a, b):
                if any(item['pools'][p]['unjudged_suppliers'] or not item['diagnostics'][p]['collection_judgments_complete'] for p in POOLS):
                    gaps.append('Unjudged suppliers remain; recall denominator is incomplete')
            if a['context_evidence_recall'] is None or b['context_evidence_recall'] is None:
                gaps.append('Exact evidence judgments missing')
            elif b['context_evidence_recall'] < a['context_evidence_recall']:
                gaps.append('Exact evidence delivery regression: ' + q['id'])
            if b.get('critical_evidence_misses'): gaps.append('Critical evidence missing: ' + q['id'])
        if unavailable: gaps.append('Unavailable inputs remain')
        if any(r['receipt']['actual_stage'] == 'fallback' and
               r.get('method', 'C_bm25_reranked' if r['base']=='bm25' else 'E_hybrid_reranked') in (left,right)
               for r in receipts):
            gaps.append('Scoring fallbacks remain in this comparison; inspect retained receipts')
        result.update({'minimum_absolute_gain': minimum, 'gaps': sorted(set(gaps)), 'promoted': False})
        out[name] = result
    return {'comparisons': out, 'unavailable': unavailable,
            'fallback_collections': sum(r['receipt']['actual_stage'] == 'fallback' for r in receipts),
            'judgment_provenance_verified': False, 'promoted': False,
            'remaining_external_gates': ['Independent label custody and review', 'Target latency and full costs',
                                         'Critical access/freshness challenges', 'Separate promotion approval']}
