"""Declared, inspectable preference scoring and undiscounted lifecycle cost."""
from decimal import Decimal

from saqr.agents.qualification import evidence_gates, expired
from saqr.controls.budget import amount
from saqr.agents.commercial_analysis import lifecycle_observation


def preference_scores(requirements, supplier_id, evidence, quote, **context):
    preferences = [r for r in requirements if r.get('mandatory') is False]
    gates, _ = evidence_gates([{**r, 'mandatory':True} for r in preferences], supplier_id, evidence, quote, **context)
    scores, unknowns = [], []
    for requirement, gate in zip(preferences, gates):
        if requirement.get('weight') is None:
            unknowns.append('Buyer preferences have not been evaluated. Set an explicit positive weight for ' + requirement['label'])
            continue
        if gate.status.value == 'unknown':
            unknowns.append('Preference needs current evidence: ' + requirement['label'])
        scores.append({'key':gate.key, 'label':gate.label, 'actual':gate.actual, 'target':gate.expected,
                       'status':gate.status.value, 'evidence_id':gate.evidence_id,
                       'evidence_ids':gate.evidence_ids, 'resolution_reason':gate.resolution_reason,
                       'method':'Target met = 1; target not met = 0',
                       'utility':'1' if gate.status.value == 'pass' else '0', 'weight':str(requirement['weight'])})
    return scores, unknowns


def lifecycle_cost(scope, supplier_id, evidence, total, currency, *, as_of=None, financial_source_contexts=None):
    if not scope:
        return None, []
    from saqr.language.matching.facts import value_signature
    components, unknowns, unresolved, addition = [], [], [], Decimal(0)
    for component in scope['components']:
        candidates = [row for row in evidence if row.get('supplier_id') == supplier_id
                      and row['claim_key'] == component['key'] and row['evidence_status'] != 'superseded'
                      and not expired(row.get('valid_until'), as_of=as_of)]
        source = candidates[0] if candidates else None
        value = source.get('value') if source else None
        try:
            if not candidates or any(row['evidence_status'] not in {'supported','supplier_stated'} for row in candidates):
                raise ValueError('current source required')
            if any(row.get('scope') != 'offer:'+((financial_source_contexts or {}).get(row['id'], {}).get('subject_quotation_id') or '') for row in candidates):
                raise ValueError('explicit current offer-bound cost scope required')
            signatures = set()
            for row in candidates:
                fact = row.get('value')
                if not isinstance(fact, dict):
                    raise ValueError('a structured cost fact is required')
                verified = lifecycle_observation(row, financial_source_contexts, component, years=scope['years'], as_of=as_of)
                normalized = {**fact, 'amount': str(amount(verified).normalize())}
                signatures.add(value_signature(normalized))
            if len(signatures) != 1:
                raise ValueError('current cost evidence conflicts; review or explicitly supersede it')
            if not isinstance(value, dict) or value.get('currency') != currency or value.get('period') != component['period'] or not isinstance(value.get('included_in_offer'), bool):
                raise ValueError('currency, period and inclusion must be explicit')
            cost = amount(lifecycle_observation(source, financial_source_contexts, component, years=scope['years'], as_of=as_of))
            multiplier = Decimal(str(scope['years'])) if component['period'] == 'annual' else Decimal(1)
            increment = Decimal(0) if value['included_in_offer'] else cost * multiplier
            addition += increment
            components.append({**component, 'amount':str(cost), 'multiplier':str(multiplier),
                               'included_in_offer':value['included_in_offer'], 'addition':str(increment), 'evidence_id':source['id'],
                               'evidence_ids':[row['id'] for row in candidates]})
        except ValueError as exc:
            unknowns.append(f"TCO component {component['label']} needs reviewed evidence ({exc})")
            unresolved.append({**component, 'evidence_ids':[row['id'] for row in candidates], 'reason':str(exc)})
    return {'years':scope['years'], 'method':'Undiscounted; no inflation or discount rate assumed',
            'currency':currency, 'offer_total':str(total) if total is not None else None,
            'components':components, 'unresolved_components':unresolved,
            'total':str(total + addition) if total is not None and not unknowns else None}, unknowns


def price_utility(minimum, cost):
    """Shared price component. Eligibility and authority remain with the caller."""
    return Decimal(1) if cost == 0 else minimum / cost


def rank(rows, metrics, price_weight):
    eligible = [row for row in rows if row.eligible and row.total is not None]
    if not eligible or len({row.currency for row in eligible}) != 1:
        return eligible
    minimum = min(metrics[row.supplier_id]['cost'] for row in eligible)
    for row in eligible:
        details = metrics[row.supplier_id]
        cost = details['cost']
        utility = price_utility(minimum, cost)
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


def rank_tender(rows, metrics, policy):
    """Price normalization uses only mandatory- and technical-eligible offers."""
    eligible = [row for row in rows if row.eligible and metrics[row.supplier_id]['cost'] is not None]
    if not eligible or len({row.currency for row in eligible}) != 1:
        return eligible
    minimum = min(metrics[row.supplier_id]['cost'] for row in eligible)
    for row in eligible:
        details = metrics[row.supplier_id]
        cost = details['cost']
        technical = Decimal(details['tender']['technical_score'])
        commercial = Decimal(100) if cost == 0 else minimum / cost * 100
        tech_contribution = technical * policy['technical_weight'] / 100
        cost_contribution = commercial * policy['commercial_weight'] / 100
        details['ranking'] = {'score': str(tech_contribution + cost_contribution), 'scale': 100,
            'cost_basis': str(cost), 'currency': row.currency,
            'criteria': [
                {'key': 'technical', 'label': 'Technical assessment', 'utility': str(technical / 100),
                 'weight': str(policy['technical_weight']), 'contribution': str(tech_contribution),
                 'method': 'Weighted technical score × technical share'},
                {'key': 'commercial_cost', 'label': 'Commercial assessment', 'utility': str(commercial / 100),
                 'weight': str(policy['commercial_weight']), 'contribution': str(cost_contribution),
                 'method': 'Lowest eligible comparable cost / this cost × 100 × commercial share; zero cost scores 100'}]}
        details['tender']['commercial_score'] = str(commercial)
        details['tender']['overall_score'] = details['ranking']['score']
    return sorted(eligible, key=lambda row: (-Decimal(metrics[row.supplier_id]['ranking']['score']), row.supplier_id))
