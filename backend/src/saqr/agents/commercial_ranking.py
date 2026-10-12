"""Declared, inspectable preference scoring and undiscounted lifecycle cost."""
from decimal import Decimal

from saqr.agents.qualification import evidence_gates, expired
from saqr.controls.budget import amount


def preference_scores(requirements, supplier_id, evidence, quote):
    preferences = [r for r in requirements if r.get('mandatory') is False]
    gates, _ = evidence_gates([{**r, 'mandatory':True} for r in preferences], supplier_id, evidence, quote)
    scores, unknowns = [], []
    for requirement, gate in zip(preferences, gates):
        if requirement.get('weight') is None:
            unknowns.append('Buyer preferences have not been evaluated. Set an explicit positive weight for ' + requirement['label'])
            continue
        if gate.status.value == 'unknown':
            unknowns.append('Preference needs current evidence: ' + requirement['label'])
        scores.append({'key':gate.key, 'label':gate.label, 'actual':gate.actual, 'target':gate.expected,
                       'status':gate.status.value, 'evidence_id':gate.evidence_id,
                       'method':'Target met = 1; target not met = 0',
                       'utility':'1' if gate.status.value == 'pass' else '0', 'weight':str(requirement['weight'])})
    return scores, unknowns


def lifecycle_cost(scope, supplier_id, evidence, total, currency):
    if not scope:
        return None, []
    current = {}
    for row in reversed(evidence):
        if row.get('supplier_id') == supplier_id and row['evidence_status'] != 'superseded':
            current[row['claim_key']] = row
    components, unknowns, addition = [], [], Decimal(0)
    for component in scope['components']:
        source = current.get(component['key'])
        value = source.get('value') if source else None
        try:
            if not source or source['evidence_status'] not in {'supported','supplier_stated'} or expired(source.get('valid_until')):
                raise ValueError('current source required')
            if not isinstance(value, dict) or value.get('currency') != currency or value.get('period') != component['period'] or not isinstance(value.get('included_in_offer'), bool):
                raise ValueError('currency, period and inclusion must be explicit')
            cost = amount(value.get('amount'))
            multiplier = Decimal(str(scope['years'])) if component['period'] == 'annual' else Decimal(1)
            increment = Decimal(0) if value['included_in_offer'] else cost * multiplier
            addition += increment
            components.append({**component, 'amount':str(cost), 'multiplier':str(multiplier),
                               'included_in_offer':value['included_in_offer'], 'addition':str(increment), 'evidence_id':source['id']})
        except ValueError as exc:
            unknowns.append(f"TCO component {component['label']} needs reviewed evidence ({exc})")
    return {'years':scope['years'], 'method':'Undiscounted; no inflation or discount rate assumed',
            'currency':currency, 'offer_total':str(total) if total is not None else None,
            'components':components, 'total':str(total + addition) if total is not None and not unknowns else None}, unknowns


def rank(rows, metrics, price_weight):
    eligible = [row for row in rows if row.eligible and row.total is not None]
    if not eligible or len({row.currency for row in eligible}) != 1:
        return eligible
    minimum = min(metrics[row.supplier_id]['cost'] for row in eligible)
    for row in eligible:
        details = metrics[row.supplier_id]
        cost = details['cost']
        utility = Decimal(1) if cost == 0 else minimum / cost
        contributions = [{'key':'commercial_cost', 'label':'Lifecycle cost' if details['tco'] else 'Offer total',
                          'utility':str(utility), 'weight':str(price_weight), 'evidence_id':None,
                          'method':'Lowest comparable cost / this cost; zero cost scores 1'}] + details['preferences']
        total_weight = sum((Decimal(item['weight']) for item in contributions), Decimal(0))
        score = Decimal(0)
        for item in contributions:
            contribution = Decimal(item['utility']) * Decimal(item['weight']) / total_weight
            item['contribution'] = str(contribution)
            score += contribution
        details['ranking'] = {'score':str(score), 'criteria':contributions,
                              'cost_basis':str(cost), 'currency':row.currency}
    return sorted(eligible, key=lambda row:(-Decimal(metrics[row.supplier_id]['ranking']['score']),metrics[row.supplier_id]['cost'],row.supplier_id))
