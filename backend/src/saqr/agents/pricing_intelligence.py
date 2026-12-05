"""Deterministic, source-linked analysis of one exact comparable history stratum.

No FX, unit conversion, supplier-identity inference, forecasting or financial
promotion. The caller owns native source/access/freshness checks before and after.
"""
from collections import defaultdict
from decimal import Decimal

from saqr.contracts.money import decimal_string, financial_context, identity, ratio


def analyse_history(rows, query):
    series = defaultdict(list)
    by_origin = {}
    for row in rows:
        body = row['record']
        # A repeated recording of the same native source/conditions is one
        # observation, not extra independent support for a trend.
        key = (body['supplier_id'], body['source']['evidence_id'], body['source_date'], identity(body['unit_price']))
        by_origin.setdefault(key, row)
    points = []
    for row in by_origin.values():
        body = row['record']
        value = decimal_string(body['unit_price'], usable=True, nonnegative=True)
        point = {'observation_id': row['id'], 'case_id': row['case_id'],
                 'supplier_id': body['supplier_id'], 'source_date': body['source_date'],
                 'unit_price': body['unit_price'], 'evidence_id': body['source']['evidence_id'],
                 'source_digest': body['source']['source_digest'], 'stage': body['stage']}
        points.append(point)
        series[body['supplier_id']].append((point, value))
    trends, latest = [], []
    for supplier, values in sorted(series.items()):
        dates = sorted({point['source_date'] for point, _ in values})
        buckets = []
        for day in dates:
            observations = [(p, v) for p, v in values if p['source_date'] == day]
            low, high = min(v for _, v in observations), max(v for _, v in observations)
            buckets.append({'source_date': day, 'minimum_unit_price': str(low), 'maximum_unit_price': str(high),
                            'observation_ids': sorted(p['observation_id'] for p, _ in observations)})
        first, last = buckets[0], buckets[-1]
        delta = percent = None
        status = 'one_source_date' if len(dates) == 1 else 'ambiguous_endpoint_prices'
        if len(dates) > 1 and all(b['minimum_unit_price'] == b['maximum_unit_price'] for b in (first, last)):
            start, end = Decimal(first['minimum_unit_price']), Decimal(last['minimum_unit_price'])
            with financial_context():
                delta = str(end - start)
                percent = str(ratio(end - start, start) * 100) if start else None
            status = 'increased' if end > start else 'decreased' if end < start else 'unchanged'
        trends.append({'supplier_id': supplier, 'status': status, 'dates': buckets,
                       'unit_price_change': delta, 'change_percent': percent,
                       'percentage_policy': 'Dimensionless ratio, 28 significant digits, half-even; undefined for zero baseline.'})
        # Multiple different prices on the latest source date cannot silently
        # become a single current supplier price.
        if last['minimum_unit_price'] == last['maximum_unit_price']:
            latest.append({'supplier_id': supplier, **last})
    opportunities = []
    if latest:
        best = min(Decimal(p['minimum_unit_price']) for p in latest)
        references = [p for p in latest if Decimal(p['minimum_unit_price']) == best]
        for point in latest:
            rate = Decimal(point['minimum_unit_price'])
            if rate <= best:
                continue
            with financial_context():
                gap = rate - best
                opportunities.append({'supplier_id': point['supplier_id'],
                    'observation_ids': point['observation_ids'], 'source_date': point['source_date'],
                    'reference_observation_ids': sorted(i for p in references for i in p['observation_ids']),
                    'reference_dates': sorted({p['source_date'] for p in references}),
                    'unit_price_gap': str(gap),
                    'quantity_price_gap': str(gap * decimal_string(query['quantity'], usable=True)),
                    'buyer_action': 'Ask whether the supplier can improve the documented price under these exact conditions.',
                    'outcome': 'Historical recorded-price opportunity; no current offer, concession, purchase or realized saving.'})
    points.sort(key=lambda p: (p['supplier_id'], p['source_date'], p['observation_id']))
    return {'status': 'analysed' if points else 'no_eligible_history',
            'scope': {key: query[key] for key in ('product_id', 'product_version', 'stage', 'quantity', 'unit', 'currency', 'terms', 'max_age_days')},
            'eligible_records': len(rows), 'distinct_native_observations': len(points),
            'supplier_records': len(series), 'observations': points, 'trends': trends,
            'negotiation_opportunities': opportunities,
            'limitations': ['Only the permitted exact product revision and recorded conditions are included.',
                           'Stages and native supplier identities are kept separate; no inferred equivalence.',
                           'Observed dates are source dates, never record-creation dates.',
                           'This is the inspected sample, not market coverage, a forecast or independent evidence of savings.']}
